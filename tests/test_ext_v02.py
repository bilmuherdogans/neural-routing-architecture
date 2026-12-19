"""0.2 önerileri (P1–P6) için birim testleri — ``NRA_Iyilestirme_Onerisi.md``.

Bayraklar kapalıyken davranışın 0.1.0 ile aynı kaldığını mevcut testler (özellikle
``test_reproducibility`` ve ``test_exact_equivalence``) sınar; buradakiler yeni davranışı sınar.
"""
import copy
import pickle

import numpy as np
import pytest

from nra import extensions as X
from nra.config import Config, Ext, ext_of
from nra.invariants import check_structural
from nra.recognition import Snapshot
from nra.schema import EncounterRecord, FeatureSchema
from nra.system import System

D = 6
PARAMS = dict(kappa=0.05, n_candidate=6, n_min=8, consolidation_trigger=4, trial_window=80, cooldown=20,
              unresolved_timeout=200, candidate_quota=16)
IMPL = dict(cluster_min_new=2, verify_structural="full", verify_probes=4)
P4 = dict(cand_global_timeout=200, cand_quota_dynamic=True, entry_pool_quota=256, cluster_k_dynamic=True,
          cluster_method="agglo")


def make(ext=None, impl=None, seed=1):
    cfg = Config(seed=seed).with_params(**PARAMS).with_impl(**dict(IMPL, **(impl or {}))).with_ext(**(ext or {}))
    return System(FeatureSchema.make(D, 0), cfg)


class Feed:
    """K ayrık kümeden gözlem üretir; sahneler üçer gözlemlik, kümeler dönüşümlü."""

    def __init__(self, sysm, k=2, seed=0, noise=0.25, spread=5.0):
        self.s, self.rng, self.noise = sysm, np.random.default_rng(seed), noise
        self.centers = np.random.default_rng(100 + seed).normal(0, spread, (k, D))
        self.n, self.scene = 1, 0

    def point(self, c):
        return self.centers[c] + self.noise * self.rng.standard_normal(D)

    def rec(self, x, scene=-1, link=None, oid=None):
        sch = self.s.schema
        z = np.round(np.clip(x, -15, 15) / sch.resolution) * sch.resolution
        oid = self.n if oid is None else oid
        return EncounterRecord(oid, oid, scene, 0.0, z, np.ones(D, dtype=bool), same_as=link)

    def scene_of(self, c, link=None, n=3):
        out = []
        self.scene += 1
        for _ in range(n):
            out.append(self.s.observe(self.rec(self.point(c), self.scene, link)))
            self.n += 1
        self.s.close_scene(self.scene)
        return out

    def ask(self, x):
        return self.s.recognize(self.s.observation(self.rec(x, oid=-1)), count_cost=False)


def test_varsayilan_kapali_ve_eski_kayit_uyumu():
    cfg = Config()
    assert cfg.ext == Ext() and not cfg.ext.any_post()
    del cfg.__dict__["ext"]                       # 0.1.0 ile yazılmış kayıttan yüklenen yapılandırma
    assert ext_of(cfg) == Ext()
    s = System(FeatureSchema.make(D, 0), cfg)
    f = Feed(s)
    for _ in range(4):
        f.scene_of(0)
    assert s.state.seq == 12


def test_bayraksiz_ve_bos_ext_ayni_gecmisi_verir():
    a, b = make(), make(ext={})
    fa, fb = Feed(a), Feed(b)
    for i in range(12):
        fa.scene_of(i % 2)
        fb.scene_of(i % 2)
    assert a.history == b.history
    assert [d["op"] for d in a.state.decisions] == [d["op"] for d in b.state.decisions]


def test_p4_kuresel_sure_asimi_adayi_emekli_eder():
    # deneme koşulu hiç sağlanamasın: aday yalnızca küresel süre aşımıyla ayrılabilir
    def run(timeout):
        s = make(ext=dict(provisional=True, cand_global_timeout=timeout))
        s.cfg = s.state.cfg = s.cfg.with_params(n_min=10 ** 6, trial_window=10 ** 6)
        f = Feed(s, k=1)
        for _ in range(4):
            f.scene_of(0, n=2)
        born = set(s.state.candidates)
        assert born
        for _ in range(8):
            f.scene_of(0, n=2)
        retired = {d["candidate"] for d in s.state.decisions if d["op"] == "retire"}
        return born, retired
    born, retired = run(6)
    assert born <= retired
    born, retired = run(None)                      # 0.1.0: süre aşımı yok, aday yuvada kalır
    assert not (born & retired)


def test_p4_kota_havuzla_buyur_ve_havuz_kotasi():
    s = make(ext=P4)
    assert s.state.entry.pool.quota == 256
    base = X.candidate_quota(s.state)
    f = Feed(s, k=8, noise=3.0)
    for i in range(10):
        f.scene_of(i % 8, n=3)
    assert X.candidate_quota(s.state) >= base
    assert X.host_cap(s.state, s.state.entry.id) >= s.cfg.impl.max_candidates_per_host
    assert X.candidate_quota(make().state) == PARAMS["candidate_quota"]


def test_p3_gecici_kavram_once_bildirilir_sonra_kalici_olur():
    s = make(ext=dict(P4, provisional=True), impl=dict(bg_lam0=50.0, bg_a0=50.0, bg_b0=50.0))
    f = Feed(s, k=1)
    first_prov = first_perm = None
    for i in range(12):
        r = f.ask(f.point(0))
        if first_prov is None and r.provisional is not None:
            first_prov = (i, r.provisional)
            assert r.reported is None and s.n_concepts() == 0     # grafa girmedi
        if first_perm is None and r.reported is not None:
            first_perm = (i, r.reported)
        f.scene_of(0, n=2)
    assert first_prov is not None and first_prov[0] <= 3          # en geç 6. gözlemden sonra
    assert first_perm is not None and first_perm[0] > first_prov[0]
    assert first_perm[1] == first_prov[1]                         # aday kimliği kavram kimliği olur
    assert not s.rejected_changes


def test_p2_isaret_tek_kavramda_toplar_ve_karistirmaz():
    s = make(ext=dict(P4, links=True, provisional=True))
    f = Feed(s, k=2, noise=0.6)
    for i in range(10):
        f.scene_of(i % 2, link=("a", "b")[i % 2])
    st = s.state
    ca, cb = X.resolve_link(st, "a"), X.resolve_link(st, "b")
    assert ca is not None and cb is not None and ca != cb
    # bağlandıktan sonra gelen işaretli gözlemlerin hepsi o kavramda
    before = st.concept(ca).exclusive_stats.count
    outs = f.scene_of(0, link="a")
    assert all(o.canonical_owner == ca and o.zone == "strong" for _, o in outs)
    assert st.concept(ca).exclusive_stats.count == before + 3
    # kümelerin ortasındaki bir gözlem bile "a" denirse a'ya gider (eşitliği kullanıcı bildirir)
    mid = 0.5 * (f.centers[0] + f.centers[1])
    _, o = s.observe(f.rec(mid, 999, "a"))
    assert o.canonical_owner == ca
    assert not s.rejected_changes
    assert check_structural(s.state, "full", s._probes(4)) == []


def test_p2_bind_link_iki_kavrami_birlestirir():
    s = make(ext=dict(P4, links=True, provisional=True))
    f = Feed(s, k=2, noise=0.6)
    for i in range(10):
        f.scene_of(i % 2, link=("a", "b")[i % 2])
    st = s.state
    ca, cb = X.resolve_link(st, "a"), X.resolve_link(st, "b")
    total = st.concept(ca).aggregate_stats.count + st.concept(cb).aggregate_stats.count
    kept = s.bind_link("a", cb)                    # kullanıcı: "b dediğim de a"
    st = s.state
    assert s.n_concepts() == 1 and kept in st.nodes
    assert X.resolve_link(st, "a") == kept
    assert st.concept(kept).aggregate_stats.count == total
    assert check_structural(st, "full", s._probes(4)) == []


def test_p1_ornek_kaniti_kurtarir_ve_uzagi_kurtarmaz():
    s = make(ext=dict(P4))
    f = Feed(s, k=2, noise=0.4)
    for i in range(16):
        f.scene_of(i % 2)
    st = s.state
    assert s.n_concepts() >= 1
    c = max(st.concepts(), key=lambda n: len(n.active_sample.items))
    assert len(c.active_sample.items) >= 3
    it = c.active_sample.items[0]
    x = it.xq[st.schema.cont_idx] * st.schema.resolution
    m = it.mask[st.schema.cont_idx]
    sp = X.exemplar_spread(st, c)
    assert sp > 0 and X.exemplar_distance(st, c, x, m) <= sp
    far = x + 60.0
    assert X.exemplar_distance(st, c, far, m) > sp
    # kurtarma: modelin eşiğini aşılmaz yapıp örnek kanıtını aç
    cfg = st.cfg.with_params(T_recog=1e9).with_ext(exemplar=True)
    s.cfg = st.cfg = cfg
    r = f.ask(x)
    assert r.status == "COMPLETED" and r.reported == c.id and r.via == "exemplar"
    assert f.ask(far).status == "NO_MATCH"


def test_p1_veto_uzak_gozlemde_sonucu_geri_ceker():
    s = make(ext=dict(P4))
    f = Feed(s, k=1, noise=0.4)
    for _ in range(10):
        f.scene_of(0)
    st = s.state
    s.cfg = st.cfg = st.cfg.with_params(T_recog=-1e9).with_ext(exemplar=True, ex_veto=True)
    near, far = f.point(0), f.point(0) + 500.0
    assert f.ask(near).reported in st.nodes        # yakın gözlemde model sonucu kalır
    r = f.ask(far)                                 # model (eşik yokken) kabul eder, örnekler çok uzak
    assert r.status == "NO_MATCH" and r.via == "exemplar_veto"


def test_p5a_boyut_agirliklari():
    s = make(ext=dict(P4))
    f = Feed(s, k=2, noise=0.4)
    for i in range(16):
        f.scene_of(i % 2)
    st = s.state
    c = st.concepts()[0]
    w = X.dim_weights(st, c, st.background.reference(st.schema, st.cfg))
    assert w.shape == (D,) and np.all(w > 0) and np.all(w < 1)
    s.cfg = st.cfg = st.cfg.with_ext(dim_weights=True)
    r = f.ask(f.point(0))
    assert r.via == "dim_weights" and np.isfinite(list(r.evidences.values())).all()


def test_p6_sabit_referans_ogrenmez():
    fixed, learned = make(ext=dict(bg_fixed=True)), make()
    out = {}
    for name, s in (("fixed", fixed), ("learned", learned)):
        f = Feed(s, k=1)
        probe = s.observation(f.rec(f.point(0), oid=-1))
        a = Snapshot(s.state, probe).logp0_c.copy()
        for _ in range(4):
            f.scene_of(0)
        out[name] = (a, Snapshot(s.state, probe).logp0_c.copy())
    assert np.array_equal(*out["fixed"])
    assert not np.array_equal(*out["learned"])


def test_hepsi_acikken_degismezler_ve_kayit():
    ext = dict(P4, links=True, provisional=True, exemplar=True, ex_veto=True)
    s = make(ext=ext, impl=dict(bg_lam0=50.0, bg_a0=50.0, bg_b0=50.0))
    f = Feed(s, k=4, noise=0.5)
    for i in range(40):
        c = i % 4
        f.scene_of(c, link=("a", "b", None, None)[c])
    assert not s.rejected_changes
    assert check_structural(s.state, "full", s._probes(4)) == []
    s2 = pickle.loads(pickle.dumps(s))
    f2 = copy.copy(f)
    f2.s = s2
    f2.rng = copy.deepcopy(f.rng)
    assert [o.zone for _, o in f.scene_of(0, "a")] == [o.zone for _, o in f2.scene_of(0, "a")]
    assert s.n_concepts() == s2.n_concepts() >= 2


def test_p2_isaret_sayac_degiskeniyle_ezilmez(monkeypatch):
    """Kısayol sayacı gözlemin "aynı şey" işaretinin yerine geçmemeli.

    Eskiden ``learning.learn`` aynı ``link`` adını sayaçlar için de kullanıyordu: kısayolun kullanıldığı
    bir adımda açıklanamayan, henüz bağlanmamış işaretli gözlem havuza işaret yerine sayaçla giriyor,
    o havuzdan doğan kavram ``state.links`` tablosuna sayacı anahtar olarak yazıyordu (CORe50
    kıyaslamasında Göz'ü yaklaşık 9 bin gözlemden sonra çökerten hata).
    """
    import nra.system as system_mod
    s = make(ext=dict(P4, links=True, provisional=True))
    f = Feed(s, k=8, noise=0.6, spread=3.0)
    rng = np.random.default_rng(7)
    for _ in range(150):
        c = int(rng.integers(8))
        f.scene_of(c, link=f"n{c}")
    st = s.state
    assert st.entry.shortcuts                 # kısayol oluştu; yoksa test hiçbir şey sınamaz
    real = system_mod.learn

    def with_shortcut(state, obs, res, *a, **k):
        res.shortcut_uses = list(res.shortcut_uses) + [next(iter(state.entry.shortcuts))]
        return real(state, obs, res, *a, **k)

    monkeypatch.setattr(system_mod, "learn", with_shortcut)
    far = f.centers.mean(0) + 40.0
    for j in range(12):
        s.observe(f.rec(far + 0.3 * rng.standard_normal(D), 9000 + j // 3, "yeni"))
        f.n += 1
    st = s.state
    assert all(isinstance(it.link, (str, type(None))) for it in st.entry.pool.items)
    assert all(isinstance(getattr(c, "link", None), (str, type(None))) for c in st.candidates.values())
    assert all(isinstance(t, str) for t in X.links_of(st))


@pytest.mark.parametrize("exclusive", [False, True])
def test_p2_yeni_ad_baska_nesnenin_alt_kavramina_baglanmaz(exclusive):
    """Yeni bir nesnenin ilk gösterimi, adlı bir kavramın adsız alt kavramı diye tanınırsa yeni ad oraya
    bağlanmamalı (CORe50 NC'de 50 addan 42'si böyle yanlış dala bağlanmıştı)."""
    from nra.structure import new_concept, place_in_routing
    from nra.messages import Cost
    s = make(ext=dict(P4, links=True, provisional=True, link_exclusive=exclusive))
    f = Feed(s, k=1, noise=0.4)
    for _ in range(10):
        f.scene_of(0, link="kupa")
    st = s.state
    kupa = X.resolve_link(st, "kupa")
    cid = st.ids.new_concept_id("test")
    st.ids.activate(cid, "test")
    child = new_concept(st, cid, st.concept(kupa).birth_prior.copy(), [kupa])
    x = f.centers[0] + 0.5
    for j in range(8):                                     # kupanın dar bir alt görünümü
        r = s.observation(f.rec(x + 0.05 * f.rng.standard_normal(D), oid=-1))
        child.exclusive_stats.add(r.xq, r.mask)
        child.aggregate_stats.add(r.xq, r.mask)
    place_in_routing(st, cid, Cost())
    res, _ = s.observe(f.rec(x, 999, "bardak"))
    assert res.best == cid and not res.rivals              # senaryo gerçekten kuruldu
    assert X.resolve_link(s.state, "bardak") == (None if exclusive else cid)
    assert X.resolve_link(s.state, "kupa") == kupa
