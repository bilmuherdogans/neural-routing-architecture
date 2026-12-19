"""Deneyim katmanı (``nra.experience``) için birim testleri.

Katman çekirdeğin dışındadır ve varsayılan kapalıdır; çekirdeğin değişmediğini mevcut
testler (``test_reproducibility``, ``test_exact_equivalence``, ``test_invariants``) sınar.
Buradakiler katmanın kendi kurallarını sınar. Sayısal başarı iddiası içermez.
"""
import copy
import math
import pickle

import numpy as np
import pytest

from nra.config import Config
from nra.experience import ExpConfig, ExperienceLayer, apply_ops
from nra.experience import features as F
from nra.experience import infovalue as IV
from nra.experience import salience as S
from nra.experience import surprise as SP
from nra.experience.hypotheses import NEW, SAME, VIEW, Comp, HypSet
from nra.experience.metrics import compare_orders, partition, summary
from nra.experience.reliability import ReliabilityMemory
from nra.experience.strategy import A_HYP, A_LINK, A_NEW, Context, Strategy, eligible
from nra.experience.trace import TraceMemory
from nra.invariants import check_structural
from nra.schema import EncounterRecord, FeatureSchema
from nra.system import System

D = 48


class World:
    """K nesne, E ortam: gözlem = ortak kayma + nesne + ortam + gürültü."""

    def __init__(self, k=6, e=3, seed=0, noise=0.15, env=0.4):
        r = np.random.default_rng(seed)
        self.rng = r
        self.common = r.normal(size=D) * 3
        self.protos = r.normal(size=(k, D))
        self.envs = r.normal(size=(e, D)) * env
        self.noise = noise

    def frames(self, o, e, n=4):
        base = self.common + self.protos[o] + self.envs[e]
        return [base + self.rng.normal(size=D) * self.noise for _ in range(n)]


class Driver:
    def __init__(self, layer):
        self.L, self.obs, self.t, self.truth = layer, 1, 0.0, {}

    def show(self, world, o, e, name=None, n=4):
        for f in world.frames(o, e, n):
            self.L.frame(f, self.obs, self.t, name=name, gap_break=False)
            self.obs += 1
            self.t += 0.3
        tid = self.L.traces.open.id
        self.truth[tid] = o
        ops = self.L.close_trace()
        self.t += 5
        return tid, ops

    def groups(self):
        out = {}
        for tid, i in partition(self.L).items():
            out.setdefault(i, set()).add(self.truth[tid])
        return out


def run_world(cfg=None, k=6, e=3, seed=0, names=False):
    w = World(k, e, seed)
    d = Driver(ExperienceLayer(cfg or ExpConfig()))
    for env in range(e):
        d.L.new_session()
        for o in range(k):
            d.show(w, o, env, name=f"n{o}" if names else None)
    return w, d


# --------------------------------------------------------------------------- iz belleği
def test_trace_breaks_on_gap_and_on_dissimilar_frame():
    tm = TraceMemory(ExpConfig())
    a, b = np.eye(D)[0], np.eye(D)[1]
    t1, closed = tm.add(a, 1, 0.0)
    assert closed is None
    _, closed = tm.add(a, 2, 0.5)
    assert closed is None and t1.n == 2 and t1.continuity > 0.5
    _, closed = tm.add(a, 3, 10.0)                      # süre aşımı
    assert closed is t1 and closed.closed and closed.anchor == "continuity"
    _, closed = tm.add(b, 4, 10.2)                      # bambaşka görüntü
    assert closed is not None and closed.obs_ids == [3]
    assert tm.open.obs_ids == [4]


def test_trace_coherence_and_single_frame_has_no_continuity_evidence():
    tm = TraceMemory(ExpConfig())
    tr, _ = tm.add(np.ones(D), 1, 0.0)
    assert tr.continuity == 0.0 and tr.coherence == 1.0
    tm.add(np.ones(D), 2, 0.1)
    assert tr.coherence == pytest.approx(1.0)


def test_recent_memory_is_bounded_and_expires():
    cfg = ExpConfig(recent_traces=3, recent_ttl_s=10.0)
    tm = TraceMemory(cfg)
    for i in range(6):
        tm.add(np.eye(D)[i], i, float(i))
        tm.close()
    assert len(tm.recent) == 3
    tm.expire(100.0)
    assert len(tm.recent) == 0


# --------------------------------------------------------------------------- katman: genel
def test_disabled_layer_does_nothing():
    L = ExperienceLayer(ExpConfig(enabled=False))
    assert L.frame(np.ones(D), 1, 0.0) == [] and L.close_trace() == []
    assert L.seq == 0 and not L.ids and not L.journal


def test_short_trace_makes_no_identity():
    L = ExperienceLayer(ExpConfig())
    L.frame(np.ones(D), 1, 0.0)
    L.close_trace()
    assert not L.ids and L.journal[-1]["kind"] == "short"


def test_objects_are_linked_across_sessions_without_mixing():
    _, d = run_world()
    groups = d.groups()
    assert all(len(v) == 1 for v in groups.values())            # hiçbir kimlik iki nesneyi karıştırmadı
    multi = [i for i in d.L.ids.values() if len(i.traces) >= 2]
    assert multi, "hiç bağ kurulmadı"


def test_same_session_never_links_automatically():
    w = World()
    d = Driver(ExperienceLayer(ExpConfig()))
    d.show(w, 0, 0)
    d.show(w, 0, 0)                                             # aynı oturumda aynı nesne ikinci kez
    assert not [e for e in d.L.journal if e["kind"] == "link"]
    assert len(d.L.ids) == 2


def test_layer_survives_pickle_and_deepcopy():
    _, d = run_world()
    L2 = pickle.loads(pickle.dumps(d.L))
    L3 = copy.deepcopy(d.L)
    assert partition(L2) == partition(d.L) == partition(L3)
    assert L2.status()["identities"] == len(d.L.ids)


def test_each_frame_reported_to_core_at_most_once():
    _, d = run_world(names=False)
    seen = []
    for e in d.L.journal:
        if e["kind"] == "commit":
            pass
    for i in d.L.ids.values():
        for r in i.traces.values():
            seen += r.obs_ids
    assert len(seen) == len(set(seen))                          # bir gözlem tek kimlikte, bir kez


# --------------------------------------------------------------------------- ad = güvenilir çapa
def test_names_make_verified_identities_and_trusted_feedback():
    _, d = run_world(names=True)
    L = d.L
    assert len(L.ids) == 6 and all(i.verified and i.name for i in L.ids.values())
    assert all(len(v) == 1 for v in d.groups().values())
    checks = [e for e in L.journal if e["kind"] == "name_check"]
    assert checks and all(e["correct"] for e in checks)
    keys = {r["key"] for r in L.memory.table()}
    assert any(isinstance(k, str) and k.startswith("visual") for k in keys)


def test_untrusted_sources_never_change_reliability():
    m = ReliabilityMemory({"user_confirm": 1.0})
    assert m.update("visual", None, True, "self") is False
    assert m.update("visual", None, True, "silence") is False
    assert m.expect("visual") == 0.5 and m.ignored == 2 and not m.all
    assert m.update("visual", None, True, "user_confirm") is True
    assert m.expect("visual") > 0.5


def test_frozen_memory_does_not_learn():
    m = ReliabilityMemory({"user_confirm": 1.0}, frozen=True)
    assert m.update("visual", None, True, "user_confirm") is False and not m.all


def test_audit_sample_takes_precedence_once_large_enough():
    m = ReliabilityMemory({"user_confirm": 1.0}, min_bucket=3)
    for _ in range(10):
        m.update("r", None, True, "user_confirm")              # yanlı örneklem: hep başarı
    for _ in range(4):
        m.update("r", None, False, "user_confirm", audit=True)  # yansız örneklem: hep hata
    assert m.expect("r") < 0.5


# --------------------------------------------------------------------------- hipotezler
def _hs(prior=None):
    a = Comp.of([np.eye(D)[0] + 0.05 * np.eye(D)[2]])
    b = Comp.of([np.eye(D)[0] + 0.05 * np.eye(D)[3]])
    hs = HypSet(1, 7, "ID_B", "ID_A", 0, a, b, a.plus(b), prior or {SAME: 0.0, NEW: 0.0, VIEW: 0.0})
    hs.freeze(np.zeros(D))
    return hs


def test_founder_trace_is_never_its_own_evidence():
    hs, cfg = _hs(), ExpConfig()
    x = np.eye(D)[0]
    assert hs.observe(7, x, 1.0, np.zeros(D), np.full(D, 1.0 / D), cfg) is False
    assert hs.n_ev == 0 and hs.W == 0


def test_repeated_image_is_not_independent_evidence():
    hs, cfg = _hs(), ExpConfig()
    bg = (np.zeros(D), np.full(D, 1.0 / D))
    x = np.eye(D)[0] + 0.1 * np.eye(D)[5]
    assert hs.observe(10, x, 1.0, *bg, cfg) is True
    assert hs.observe(11, x * 1.0001, 1.0, *bg, cfg) is False   # aynı görüntünün tekrarı
    assert hs.observe(10, x, 1.0, *bg, cfg) is False            # aynı iz ikinci kez
    assert hs.n_ev == 1


def test_trace_nearest_to_a_third_identity_is_not_evidence():
    hs, cfg = _hs(), ExpConfig()
    x = np.eye(D)[0]
    assert hs.observe(10, x, 1.0, np.zeros(D), np.full(D, 1.0 / D), cfg, nearest="ID_C") is False
    assert hs.observe(10, x, 1.0, np.zeros(D), np.full(D, 1.0 / D), cfg, nearest="ID_A") is True


def test_no_decision_without_anchor_by_default():
    hs, cfg = _hs(), ExpConfig()
    bg = (np.zeros(D), np.full(D, 1.0 / D))
    r = np.random.default_rng(0)
    for i in range(12):
        hs.observe(20 + i, np.eye(D)[0] + 0.2 * r.normal(size=D), 1.0, *bg, cfg)
    assert hs.n_ev >= cfg.hyp_min_evidence
    assert hs.decide(cfg) is None                               # çapasız karar varsayılan kapalı
    assert hs.scores(cfg)[VIEW] == -math.inf                    # çapa olmadan "görünüm" kanıtlanamaz


def test_trusted_answer_decides_and_conflict_keeps_structure():
    cfg = ExpConfig()
    hs = _hs()
    hs.anchor_same = 1
    assert hs.decide(cfg) in (SAME, VIEW)
    hs2 = _hs()
    hs2.anchor_diff = 1
    assert hs2.decide(cfg) == NEW
    hs3 = _hs()
    hs3.anchor_same = hs3.anchor_diff = 1                       # çelişen iki çapa: birleştirme yok
    assert hs3.decide(cfg) == NEW


def _uncertain_layer(**kw):
    """İkinci oturumda aynı nesneler: bağ yerine hipotez açılsın diye bağ eşiği yüksek tutulur."""
    cfg = ExpConfig(link_high=0.999, **kw)
    w = World(k=4, e=3, seed=1)
    d = Driver(ExperienceLayer(cfg))
    for env in range(2):
        d.L.new_session()
        for o in range(4):
            d.show(w, o, env)
    return w, d


def test_hypothesis_sets_keep_founder_separate_until_decided():
    _, d = _uncertain_layer()
    L = d.L
    assert L.sets, "hiç hipotez kümesi açılmadı"
    for hs in L.sets.values():
        b = L.ids[hs.b_identity]
        assert b.tentative and len(b.traces) == 1 and hs.target in L.ids
        assert all(not r.tagged for r in b.traces.values())     # geçici kimlik çekirdeğe bildirilmez


def test_answer_yes_merges_no_separates_none_changes_nothing():
    _, d = _uncertain_layer()
    L = d.L
    qs = L.open_questions()
    assert len(qs) >= 2
    before = copy.deepcopy(L.memory.all)
    n_ids = len(L.ids)
    L.answer(qs[0]["id"], None)                                 # sessizlik
    assert {k: (v.a, v.b) for k, v in L.memory.all.items()} == {k: (v.a, v.b) for k, v in before.items()}
    assert len(L.ids) == n_ids
    q = L.open_questions()[0]
    b, a = q["identity"], q["target"]
    same = d.truth[next(iter(L.ids[b].traces))] in {d.truth[t] for t in L.ids[a].traces}
    L.answer(q["id"], same)
    if same:
        assert b not in L.ids and len(L.ids[a].traces) >= 2 and L.ids[a].verified
    else:
        assert b in L.ids and frozenset((a, b)) in L.cannot
    assert L.memory.all, "güvenilir yanıt öğrenme belleğine yazılmadı"


def test_hypothesis_quota_and_ttl_are_enforced():
    cfg = dict(hyp_quota=2, hyp_ttl_traces=3, question_budget=0)
    w, d = _uncertain_layer(**cfg)
    L = d.L
    assert len(L.sets) <= 2
    d.L.new_session()
    for o in range(4):
        d.show(w, o, 2)
    assert all(L.seq - hs.created < 3 for hs in L.sets.values())
    assert any(e["kind"] == "hyp_expire" for e in L.journal)
    assert not any(k[0] == ("action", A_HYP) for k in L.memory.all)   # süre dolması başarı ya da hata sayılmaz


def test_question_budget_is_respected():
    _, d = _uncertain_layer(question_budget=1)
    assert d.L.counters.get("question", 0) == 1 and d.L.budget == 0


# --------------------------------------------------------------------------- geri alma
def test_undo_restores_identity_exactly_and_records_correction():
    w = World(k=3, e=2, seed=3)
    d = Driver(ExperienceLayer(ExpConfig(question_budget=0, u_low=0.95, link_high=0.4)))   # bağ kesin kurulsun
    d.L.new_session()
    for o in range(3):
        d.show(w, o, 0)
    snap = {i.id: i.all().s.copy() for i in d.L.ids.values()}
    d.L.new_session()
    tid, _ = d.show(w, 0, 1)
    link = next(e for e in d.L.journal if e["kind"] == "link" and e["trace"] == tid)
    target = link["identity"]
    assert not np.allclose(d.L.ids[target].all().s, snap[target])
    d.L.drain()
    ops = d.L.undo(link["id"])
    assert np.allclose(d.L.ids[target].all().s, snap[target])   # tam geri dönüş
    assert any(op[0] == "untag" and op[2] == f"exp:{target}" for op in ops)
    moved = next(i for i in d.L.ids.values() if tid in i.traces)
    assert moved.id != target and frozenset((target, moved.id)) in d.L.cannot
    assert d.L.undo(link["id"]) == []                           # ikinci kez geri alınmaz
    refuted = [r for r in d.L.memory.table() if r["refuted"] > 0]
    assert refuted, "geri alma düzeltme olarak kaydedilmedi"
    assert summary(d.L)["error_correction"]["undone"] == 1


# --------------------------------------------------------------------------- strateji ve güvenilirlik
def test_guards_block_link_without_target_and_in_same_session():
    cfg = ExpConfig()
    assert A_LINK not in eligible(Context(has_target=False), cfg)
    assert A_LINK not in eligible(Context(has_target=True, s1=0.9, same_session=True), cfg)
    assert A_LINK in eligible(Context(has_target=True, s1=0.9), cfg)
    assert A_HYP not in eligible(Context(has_target=True, s1=0.9, hyp_free=False), cfg)


def test_refuted_links_make_the_strategy_stop_linking():
    cfg = ExpConfig()
    mem = ReliabilityMemory(dict(cfg.feedback_weight), cfg.rel_min_bucket)
    st = Strategy(cfg, mem)
    c = Context(s1=0.9, ds=0.3, ct=1.0, cb=1.0, n=3, r=0.5, u=0.1, has_target=True)
    assert st.choose(c)[0] == A_LINK
    for _ in range(12):
        st.feedback(A_LINK, c.bucket(cfg), False, "user_correct")
    assert st.choose(c)[0] != A_LINK


def test_frozen_strategy_is_a_control_arm():
    cfg = ExpConfig(strategy_frozen=True)
    L = ExperienceLayer(cfg)
    c = Context(s1=0.9, ds=0.3, ct=1.0, cb=1.0, n=3, r=0.5, u=0.1, has_target=True)
    for _ in range(12):
        L.strategy.feedback(A_LINK, c.bucket(cfg), False, "user_correct")
    assert L.strategy.choose(c)[0] == A_LINK and not L.memory.all


def test_no_target_means_new():
    cfg = ExpConfig()
    st = Strategy(cfg, ReliabilityMemory(dict(cfg.feedback_weight)))
    assert st.choose(Context())[0] == A_NEW


# --------------------------------------------------------------------------- özellik ağırlıkları
def test_feature_weights_need_evidence_and_favor_discriminative_dims():
    cfg = ExpConfig()
    r = np.random.default_rng(0)
    own = r.normal(size=(8, D)) * 0.1
    own[:, 0] += 1.0                                           # kararlı, ama rakipte de aynı
    own[:, 1] = r.normal(size=8) * 2.0                         # kendi içinde çok oynak
    rival = np.zeros(D)
    rival[0] = 1.0
    rival[2] = 3.0                                             # rakipten ayıran boyut
    bg = np.full(D, 0.1)
    assert F.weights(own[:2], [rival], bg, cfg) is None        # az kanıt: eşit ağırlık
    w = F.weights(own, [rival], bg, cfg)
    assert w.mean() == pytest.approx(1.0)
    assert w[2] > w[0] and w[2] > w[1] and w[2] == w.max()
    few = F.weights(own[:3], [rival], bg, cfg)
    assert few[2] < w[2]                                       # az deneyimde ağırlıklar eşite yakın
    assert F.wcos(np.eye(D)[0], np.eye(D)[0], w) == pytest.approx(1.0)


def test_untrusted_traces_do_not_teach_feature_weights():
    _, d = run_world()
    assert all(d.L._weights(i) is None for i in d.L.ids.values())   # hiçbir iz güvenilir değil
    _, d2 = run_world(names=True)
    assert any(d2.L._weights(i) is not None for i in d2.L.ids.values())


# --------------------------------------------------------------------------- bilgi değeri, beklenti hatası
def test_information_value_is_not_monotone_in_novelty():
    cfg = ExpConfig()
    assert IV.bump(0.0, cfg) == 0.0 and IV.bump(cfg.nov_peak, cfg) == pytest.approx(1.0)
    assert IV.bump(cfg.nov_max, cfg) == 0.0 and IV.bump(1.0, cfg) == 0.0
    assert IV.classify(0.001, 1.0, 1.0, cfg) == IV.DUPLICATE
    assert IV.classify(cfg.nov_peak, 1.0, 1.0, cfg) == IV.NEW_VIEW
    assert IV.classify(0.9, 1.0, 0.2, cfg) == IV.DIVERGENT
    assert IV.classify(cfg.nov_peak, 0.1, 1.0, cfg) == IV.POOR
    assert IV.value(cfg.nov_peak, 1.0, 0.0, cfg) == 0.0        # kimlik güveni yoksa değer yok


def test_question_gain_is_entropy_reduction():
    assert IV.question_gain({SAME: 0.5, NEW: 0.5}, {SAME}) == pytest.approx(1.0)
    assert IV.question_gain({SAME: 1.0, NEW: 0.0}, {SAME}) == pytest.approx(0.0)
    assert IV.question_gain({SAME: 0.5, NEW: 0.5}, {SAME}, 0.5) == pytest.approx(0.0)   # güvenilmez yanıt
    hi = IV.question_gain({SAME: 0.5, NEW: 0.5}, {SAME}, 0.9)
    assert 0.0 < hi < 1.0


def test_surprise_prior_depends_on_context_change():
    cfg = ExpConfig()
    same_ctx = SP.prior(3.0, 0.0, 5, cfg)
    new_ctx = SP.prior(3.0, 1.0, 5, cfg)
    assert same_ctx[NEW] > same_ctx[SAME]                      # bağlam aynı, görünüm farklı → yeni nesne
    assert new_ctx[VIEW] > same_ctx[VIEW] and new_ctx[NEW] < same_ctx[NEW]
    assert sum(same_ctx.values()) == pytest.approx(0.0)
    assert SP.context_change(None, None, 1, 2, 0.0, cfg) == 1.0
    assert SP.context_change(None, None, None, 2, 0.0, cfg) == 0.0


# --------------------------------------------------------------------------- belirginlik
def test_motion_box_finds_the_changed_region():
    a = np.zeros((120, 160), dtype=np.float32)
    b = a.copy()
    b[30:70, 90:130] = 1.0
    box = S.motion_box(a, b)
    assert box is not None
    x0, y0, x1, y1 = box
    assert x0 <= 92 and x1 >= 128 and y0 <= 32 and y1 >= 68 and (x1 - x0) == (y1 - y0)
    assert S.motion_box(a, a) is None                          # hareket yok
    assert S.motion_box(a, a + 1.0) is None                    # her şey değişti: kamera oynadı
    assert S.center_crop_box(160, 120, 0.6) == (44, 24, 116, 96)
    assert S.crop(b, box).shape[0] == y1 - y0


# --------------------------------------------------------------------------- ölçüler
def test_order_comparison_is_rand_index():
    assert compare_orders({1: "a", 2: "a", 3: "b"}, {1: "x", 2: "x", 3: "y"}) == 1.0
    assert compare_orders({1: "a", 2: "a", 3: "b"}, {1: "x", 2: "y", 3: "y"}) == pytest.approx(1 / 3)


def test_summary_reports_the_seven_measures():
    _, d = run_world()
    m = summary(d.L)
    assert set(m) >= {"learning_efficiency", "error_correction", "order_robustness", "retention", "user_load",
                      "memory", "strategy_learning"}
    assert m["memory"]["dim"] == D and m["learning_efficiency"]["learned"] >= 1


# --------------------------------------------------------------------------- çekirdeğe bağlama
PARAMS = dict(kappa=0.05, n_candidate=6, n_min=8, consolidation_trigger=4, trial_window=80, cooldown=20,
              unresolved_timeout=200, candidate_quota=16)
IMPL = dict(cluster_min_new=2, verify_structural="full", verify_probes=4)
EXT = dict(links=True, provisional=True, cand_global_timeout=200, cand_quota_dynamic=True, entry_pool_quota=256,
           cluster_k_dynamic=True, cluster_method="agglo")
CD = 6


def _system(ext=True):
    cfg = Config(seed=1).with_params(**PARAMS).with_impl(**IMPL)
    if ext:
        cfg = cfg.with_ext(**EXT)
    return System(FeatureSchema.make(CD, 0), cfg)


def _feed(system, layer, n_obj=3, n_env=4, per=3, seed=0):
    r = np.random.default_rng(seed)
    centers = r.normal(0, 5.0, (n_obj, CD))
    shifts = r.normal(0, 0.3, (n_env, CD))
    obs, t, scene, n_ops = 1, 0.0, 1, {"tagged": 0, "requeued": 0, "skipped": 0}
    for e in range(n_env):
        layer.new_session()
        for o in range(n_obj):
            for _ in range(per):
                x = np.round((centers[o] + shifts[e] + r.normal(0, 0.2, CD)) * 256) / 256
                system.observe(EncounterRecord(obs, obs, scene, t, x, np.ones(CD, dtype=bool)))
                done = apply_ops(system, layer.frame(x, obs, t, gap_break=False))
                for k in n_ops:
                    n_ops[k] += done.get(k, 0)
                obs += 1
                t += 0.3
            done = apply_ops(system, layer.close_trace())
            for k in n_ops:
                n_ops[k] += done.get(k, 0)
            system.close_scene(scene)
            scene += 1
            t += 5
    return obs - 1, n_ops


def test_core_sees_every_observation_exactly_once_and_invariants_hold():
    system, layer = _system(), ExperienceLayer(ExpConfig())
    n, _ = _feed(system, layer)
    st = system.state
    assert st.audit.n == n and len(set(int(o) for o in st.audit.obs[: st.audit.n])) == n
    assert int(st.background.stats.count) == n                   # katman hiçbir kareyi yeniden saydırmadı
    assert check_structural(st, "full", system._probes(4)) == []


def test_ops_are_skipped_when_core_links_are_off():
    system, layer = _system(ext=False), ExperienceLayer(ExpConfig())
    _, n_ops = _feed(system, layer)
    assert n_ops["tagged"] == 0
    assert all(getattr(it, "link", None) is None for it in system.state.entry.pool.items)


def test_layer_off_leaves_core_bit_identical():
    a, b = _system(), _system()
    _feed(a, ExperienceLayer(ExpConfig(enabled=False)))
    r = np.random.default_rng(0)
    centers = r.normal(0, 5.0, (3, CD))
    shifts = r.normal(0, 0.3, (4, CD))
    obs, t, scene = 1, 0.0, 1
    for e in range(4):
        for o in range(3):
            for _ in range(3):
                x = np.round((centers[o] + shifts[e] + r.normal(0, 0.2, CD)) * 256) / 256
                b.observe(EncounterRecord(obs, obs, scene, t, x, np.ones(CD, dtype=bool)))
                obs += 1
                t += 0.3
            b.close_scene(scene)
            scene += 1
            t += 5
    assert a.state.decisions == b.state.decisions
    assert list(a.state.audit.assign[: a.state.audit.n]) == list(b.state.audit.assign[: b.state.audit.n])


def test_bind_and_untag_only_touch_pool_tags():
    system, layer = _system(), ExperienceLayer(ExpConfig())
    n, _ = _feed(system, layer, n_env=2)
    st = system.state
    count0 = int(st.background.stats.count)
    tags = sorted({it.link for it in st.entry.pool.items if getattr(it, "link", None)})
    if len(tags) >= 2:
        apply_ops(system, [("bind", tags[0], tags[1])])
        assert tags[1] not in {getattr(it, "link", None) for it in system.state.entry.pool.items}
    ids = [it.observation_id for it in system.state.entry.pool.items if getattr(it, "link", None)]
    if ids:
        tok = next(it.link for it in system.state.entry.pool.items if it.observation_id == ids[0])
        apply_ops(system, [("untag", ids, tok)])
    assert int(system.state.background.stats.count) == count0 and system.state.audit.n == n
    assert check_structural(system.state, "full", system._probes(4)) == []


# --------------------------------------------------------------------------- bağımsız denetimden sonra eklenenler
def test_undo_restores_similarity_history_and_exemplars():
    w = World(k=3, e=2, seed=3)
    d = Driver(ExperienceLayer(ExpConfig(question_budget=0, u_low=0.95, link_high=0.4)))
    d.L.new_session()
    for o in range(3):
        d.show(w, o, 0)
    d.L.new_session()
    tid, _ = d.show(w, 0, 1)
    link = next(e for e in d.L.journal if e["kind"] == "link" and e["trace"] == tid)
    t = d.L.ids[link["identity"]]
    assert t.sim_n == 1
    d.L.undo(link["id"])
    assert (t.sim_n, t.sim_s, t.sim_ss) == (0, 0.0, 0.0) and len(t.exemplars) == 1 and t.links == 0


def test_naming_cannot_be_undone_from_the_layer():
    _, d = run_world(names=True)
    for e in list(d.L.journal):
        assert d.L.undo(e["id"]) == [] and not e.get("undone")


def test_identity_count_is_bounded():
    cfg = ExpConfig(max_identities=5, question_budget=0, link_floor=0.99, link_high=0.999)   # hiç bağ yok
    w = World(k=12, e=1, seed=2)
    d = Driver(ExperienceLayer(cfg))
    for o in range(12):
        d.show(w, o, 0)
    assert len(d.L.ids) <= 5 and d.L.counters["identity_evicted"] == 7


def test_named_and_unnamed_frames_never_share_a_trace():
    L = ExperienceLayer(ExpConfig())
    x = np.ones(D)
    for i in range(3):
        L.frame(x, i + 1, i * 0.1, gap_break=False)
    L.frame(x, 4, 0.4, name="kupa", gap_break=False)
    L.frame(x, 5, 0.5, name="kupa", gap_break=False)
    L.close_trace()
    recs = [r for i in L.ids.values() for r in i.traces.values()]
    assert sorted(tuple(r.obs_ids) for r in recs) == [(1, 2, 3), (4, 5)]
    assert [r.tagged for r in sorted(recs, key=lambda r: r.id)] == [False, True]


def test_separated_identities_are_not_merged_again_without_the_user():
    _, d = _uncertain_layer()
    L = d.L
    hs = next(iter(L.sets.values()))
    L.cannot.add(frozenset((hs.target, hs.b_identity)))
    hs.n_ev, hs.W = 99, 99.0
    hs.S[SAME] = 99.0
    object.__setattr__(L, "cfg", L.cfg.with_(hyp_unanchored=True))
    L._resolve()
    assert hs.b_identity in L.ids and hs.id not in L.sets          # "aynı" kazansa da birleştirilmedi


def test_merging_two_named_identities_keeps_both_names_resolvable():
    _, d = run_world(names=True, k=3, e=1)
    L = d.L
    a, b = L.by_name["n0"], L.by_name["n1"]
    L.confirm(a, b, True)
    assert L.by_name["n0"] in L.ids and L.by_name["n1"] in L.ids
    assert L.by_name["n0"] == L.by_name["n1"]


def test_bind_of_two_pending_candidates_leaves_no_twin():
    system, layer = _system(), ExperienceLayer(ExpConfig(enabled=False))
    r = np.random.default_rng(5)
    obs = 1
    for token, c in (("t1", r.normal(0, 5, CD)), ("t2", r.normal(0, 5, CD))):
        for scene in range(2):
            for _ in range(2):
                x = np.round((c + r.normal(0, 0.2, CD)) * 256) / 256
                system.observe(EncounterRecord(obs, obs, 100 + obs, 0.0, x, np.ones(CD, dtype=bool), same_as=token))
                obs += 1
    apply_ops(system, [("bind", "t1", "t2")])
    st = system.state
    assert len([c for c in st.candidates.values() if getattr(c, "link", None) == "t1"]) <= 1
    assert "t2" not in {getattr(it, "link", None) for it in st.entry.pool.items}
    assert check_structural(st, "full", system._probes(4)) == []
    del layer
