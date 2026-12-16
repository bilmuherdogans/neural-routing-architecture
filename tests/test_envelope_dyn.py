"""Öğrenme sırasında fonksiyonel zarf güncellemesi (ayrı deney kolu, gölge).

Sınananlar: yayımlanmış zarf her sürümde gerçek zarfın üstünde (üç politika, iki yük türü);
yapısal değişikliklerden (doğum, terfi, INDEX bölünmesi, birleşme) sonra güvenlik; denetim
noktalarında kesinlik; gölge tutmanın üretim cevaplarını ve sayaçlarını değiştirmediği.
Dünyalar birim sınama tohumlarındadır (geliştirme ve sınama tohumları kullanılmaz).
"""
import math
from collections import Counter

import numpy as np
import pytest
from conftest import fingerprint

from nra import Config
from nra import merge as merge_mod
from nra import promotion as promo_mod
from nra.envelope_dyn import (ByteModel, DynShadow, Policy, ShadowSystem, errors_by_policy, make_probes, metered,
                              standard_policies)
from nra.envelope_dyn_exp import _checkpoint, choose_policy, job_s1, job_s2, verdict
from nra.graph import ConceptNode
from nra.harness import build_constructed, equivalent, query_set
from nra.model import prior_from_predictive
from nra.schema import EncounterRecord, Observation
from nra.search_arm import FunctionalEnv, arm_recognize
from nra.structure import new_concept, place_in_routing
from nra.system import System
from nra.world import Stream, WorldConfig, make_world, sample_features

KINDS = {"P1": ("eager", 0.0), "P2": ("lazy", 0.0), "P3": ("lazy", 0.05)}
COMBOS = [(n, pl) for n in KINDS for pl in ("full", "delta")]
PROD_KEYS = ("V_concept", "V_index", "RECOGNIZE", "REPORT", "EXPAND", "EVALUATE", "REPORT_EVAL",
             "hops:RECOGNIZE", "hops:REPORT", "hops:EXPAND", "hops:EVALUATE", "hops:REPORT_EVAL")


def _six():
    return tuple(Policy(f"{n}|{pl}", KINDS[n][0], KINDS[n][1], pl) for n, pl in COMBOS)


def _three():
    return tuple(Policy(n, KINDS[n][0], KINDS[n][1], "delta") for n in KINDS)


def _check_all(s, w, seed, n=20):
    """Bölme koşulu, INV-5 sondaları ve her politikada iki arama sırasıyla kesinlik."""
    sh = s.shadow
    assert sh.check_safety(s.state) == []
    obs = [s.observation(r) for r in query_set(w, seed, n)]
    rng = np.random.default_rng(seed)
    assert sh.check_probes(s.state, make_probes(s.state, rng, 5) + obs[:5]) == []
    for o in obs:
        ex = s.exhaustive(o)
        for p in sh.ps:
            for order, b in (("best_first", 8), ("level", 1)):
                assert equivalent(arm_recognize(s.state, o, "functional", order, math.inf, b, p), ex), (p.name, order)


# ---------------------------------------------------------------------------
# Yayımlanmış zarf her sürümde gerçek zarfın üstünde (üç politika × iki yük türü)
# ---------------------------------------------------------------------------
@pytest.fixture(scope="module")
def s1_run():
    w = make_world(WorldConfig(n_categories=150), seed=7501)
    cfg = Config(seed=75).with_impl(verify_structural="off")
    s0, _ = build_constructed(w, cfg, seed=76, extra_parents_frac=0.1)
    s = ShadowSystem.adopt(s0)
    s.structural_enabled = False
    s.shadow = DynShadow(s.state, _six(), G=32)
    sh = s.shadow
    names = [p.name for p in sh.ps]
    rec = {"errors": {n: 0 for n in names}, "global": 0, "versions": Counter(), "stale": {n: 0 for n in names},
           "pair_diff": 0, "examples": []}

    def on_version(cause):
        errs = sh.check_safety(s.state)
        per, glob = errors_by_policy(errs, names)
        for n, v in per.items():
            rec["errors"][n] += v
        rec["global"] += glob
        rec["examples"] += errs[:2]
        rec["versions"][cause] += 1
        for n, v in sh.slack(s.state).items():
            rec["stale"][n] += int(v["max"] > 0)
        for n in KINDS:                       # yük türü yalnızca kodlama: iki yolun tabloları aynı
            a, b = sh.policy(f"{n}|full").tables, sh.policy(f"{n}|delta").tables
            rec["pair_diff"] += int(any(a[h].ids != b[h].ids or not np.array_equal(a[h].arr, b[h].arr) for h in a))
    s.on_version = on_version
    for sid, recs in Stream(w, 77, 260, obs_start=10 ** 6).scenes():
        for r in recs:
            s.observe(r)
        s.close_scene(sid)
    return s, w, rec


@pytest.mark.parametrize("policy,payload", COMBOS)
def test_published_envelope_above_true_every_version(s1_run, policy, payload):
    s, w, rec = s1_run
    name = f"{policy}|{payload}"
    assert rec["versions"]["learn"] >= 250 and rec["versions"]["refresh"] >= 5
    assert rec["global"] == 0 and rec["errors"][name] == 0, rec["examples"]
    if policy == "P1":
        assert rec["stale"][name] == 0       # hevesli: yayımlanan her sürümde gerçek zarfa eşit
    else:
        assert rec["stale"][name] > 0        # tembel: bayat ama güvenli sürümler gerçekten oluştu
    assert rec["pair_diff"] == 0             # tam ve fark yükü aynı tabloyu verir
    c = s.shadow.policy(name).c
    assert c["learn:bytes_delta"] <= c["learn:bytes_full"] + c["learn:msgs"]   # fark ≤ tam + işaret baytı


def test_refresh_restores_margin_band_and_height_bound(s1_run):
    """Daralma adımından hemen sonra: her düğümde yayımlanan − hesaplanan ≤ 2δ ve yayımlanan −
    gerçek ≤ 2δ·(yükseklik + 1) (pay yükseklikle birikir)."""
    s, w, rec = s1_run
    sh = s.shadow
    sh.refresh(s.state)
    assert sh.check_safety(s.state) == []
    T = sh.true_envelopes(s.state)
    height = {}
    for n in sh._topo(list(s.state.nodes)):
        height[n] = 1 + max((height[c] for c in sh.kids[n]), default=-1)
    assert max(height.values()) >= 3
    for p in sh.ps:
        d = p.policy.delta
        for n in s.state.nodes:
            pub, comp = sh._pub(p, n), sh._comp(p, n)
            assert np.all(pub - comp <= 2 * d + 1e-12), (p.name, n)
            assert np.all(pub - T[n] <= 2 * d * (height[n] + 1) + 1e-9), (p.name, n)
        assert not p.loose


def test_p1_equals_static_functional_envelope_at_creation():
    w = make_world(WorldConfig(n_categories=200), seed=7502)
    s, _ = build_constructed(w, Config(seed=78).with_impl(verify_structural="off"), seed=79, extra_parents_frac=0.1)
    sh = DynShadow(s.state, standard_policies(), G=24)
    fe = FunctionalEnv(s.state, 24)
    p1, lay = sh.policy("P1"), sh.lay
    assert lay.record_bytes == fe.bytes_per_record(s.schema)
    for hid, tab in fe.tables.items():
        t = p1.tables[hid]
        assert t.ids == tab.ids
        if tab.ids:
            assert np.array_equal(t.arr[:, :lay.nc].reshape(len(tab.ids), lay.dc, lay.W), tab.g)
            assert np.allclose(t.arr[:, lay.nc:lay.nc + lay.db], tab.logq_hi, rtol=0, atol=1e-14)
            assert np.allclose(t.arr[:, lay.nc + lay.db:], tab.log1m_qlo, rtol=0, atol=1e-14)
    for rec in query_set(w, 80, 60):
        o = s.observation(rec)
        a = arm_recognize(s.state, o, "functional", "best_first", math.inf, 8, fe)
        b = arm_recognize(s.state, o, "functional", "best_first", math.inf, 8, p1)
        assert a.comparable() == b.comparable() and a.cost == b.cost
    assert all(not p.c for p in sh.ps) and not sh.box        # kuruluş güncelleme maliyetine sayılmaz


# ---------------------------------------------------------------------------
# Yapısal değişikliklerden sonra güvenlik
# ---------------------------------------------------------------------------
def _small_cap_system(world_seed, build_seed, n_categories, branching=3.0):
    w = make_world(WorldConfig(n_categories=n_categories, branching=branching), seed=world_seed)
    cfg = Config(seed=5).with_params(index_capacity=4, shortcut_quota=1).with_impl(
        verify_structural="full", verify_probes=4)
    s0, _ = build_constructed(w, cfg.with_impl(verify_structural="off"), seed=build_seed)
    s0.cfg = cfg
    s0.state.cfg = cfg
    s = ShadowSystem.adopt(s0)
    s.shadow = DynShadow(s.state, _three(), G=32)
    seen = {"errors": [], "versions": 0}

    def on_version(cause):
        seen["versions"] += 1
        seen["errors"] += s.shadow.check_safety(s.state)
    s.on_version = on_version
    return s, w, seen


def test_safety_after_promotion():
    s, w, seen = _small_cap_system(3005, 5, 120, branching=5.0)
    s.state.seq += s.cfg.params.cooldown          # bekleme süresi dolmuş say
    promo_mod.propose_promotions(s.state, s.cost_consolidation)
    idx = next(n for n in s.state.indexes() if n.promotion is not None)
    iid = idx.id
    msgs0 = {p.name: p.c["struct:msgs"] for p in s.shadow.ps}
    cid = s.transaction("promote", lambda st: promo_mod.apply_promotion(st, iid, s.cost_consolidation))
    sh = s.shadow
    assert seen["versions"] == 1 and seen["errors"] == []
    assert cid in sh.holders and sh.is_concept[cid] and iid not in sh.holders
    assert all(p.c["struct:msgs"] > msgs0[p.name] for p in sh.ps)   # terfi yeni kayıtlar yayımlattı
    _check_all(s, w, 7506)
    # terfiden sonra hızlı öğrenme sürer; güvenlik korunur
    s.structural_enabled = False
    for sid, recs in Stream(w, 7507, 60, obs_start=10 ** 6).scenes():
        for r in recs:
            s.observe(r)
        s.close_scene(sid)
    assert seen["errors"] == []
    _check_all(s, w, 7508)


def _birth(st, world, cat, rng, parents, obs_id0, cost, n=12):
    """Sınama için doğum: n gözlemli yeni kavram (tek sayım ve sahiplik kaydıyla) yönlendirmeye eklenir."""
    cid = st.ids.new_concept_id("sınama doğumu")
    st.ids.activate(cid, "sınama")
    host_pred = st.predictive(st.concept(parents[0])) if parents else st.background.predictive(st.schema)
    c = new_concept(st, cid, prior_from_predictive(host_pred, st.cfg.params.kappa, st.D), parents)
    anc = set()
    for p in parents:
        anc |= st.ancestors(p) | {p}
    for i in range(n):
        x, m = sample_features(world, cat, rng)
        ob = Observation.from_record(st.schema, EncounterRecord(obs_id0 + i, obs_id0 + i, -1, 0.0, x, m))
        c.exclusive_stats.add(ob.xq, ob.mask)
        c.aggregate_stats.add(ob.xq, ob.mask)
        for a in anc:
            st.concept(a).aggregate_stats.add(ob.xq, ob.mask)
            st.concept(a)._pred = None
        st.background.update(ob.xq, ob.mask)
        st.audit.append(ob.observation_id, ob.xq, ob.mask, cid)
    place_in_routing(st, cid, cost)
    if anc:
        from nra.indexing import propagate_envelopes
        propagate_envelopes(st, sorted(anc), cost)
    return cid


def test_safety_after_births_index_splits_and_merge():
    s, w, seen = _small_cap_system(7509, 9, 60)
    cost = s.cost_consolidation
    rng = np.random.default_rng(10)
    born, k = [], 0
    concepts = sorted(c.id for c in s.state.concepts())
    while (cost["index_split"] < 2 or cost["index_created"] < 2 or k < 8) and k < 60:
        parents = [] if k % 2 == 0 else [concepts[int(rng.integers(0, len(concepts)))]]
        cat = int(rng.integers(0, w.K))
        born.append(s.transaction("birth", lambda st, parents=parents, cat=cat, k=k: _birth(
            st, w, cat, rng, parents, 5 * 10 ** 6 + 100 * k, cost)))
        k += 1
        assert seen["errors"] == [], (k, seen["errors"][:3])
    assert cost["index_split"] >= 2 and cost["index_created"] >= 2      # INDEX kuruldu ve bölündü
    assert all(b in s.shadow.holders for b in born)
    assert seen["versions"] == k
    _check_all(s, w, 7510)
    # birleşme (deneme olmadan zorlanır; yalnızca sınama için)
    st = s.state
    cs = sorted(c.id for c in st.concepts())
    pair = next(((a, b) for a in cs for b in cs if a < b and merge_mod.eligible_now(st, a, b)), None)
    assert pair is not None
    surv = s.transaction("forced-merge", lambda x: merge_mod.apply_merge(x, pair[0], pair[1], cost,
                                                                         lambda cand, why: None))
    gone = pair[1] if surv == pair[0] else pair[0]
    assert gone not in s.shadow.holders and surv in s.shadow.holders
    assert seen["errors"] == []
    _check_all(s, w, 7511)


def test_learned_run_safe_at_every_version_and_exact_at_checkpoints():
    """S2 düzeninin küçüğü: sıfırdan öğrenme, yapısal değişiklik açık; bölme koşulu her sürümde."""
    names = [p.name for p in standard_policies()]
    r = job_s2(7512, names, "unit", n_cat=20, n_enc=1800, G=32, check_every=300)
    ver, ops = r["version_checks"], r["structural_ops"]
    assert ver["checked"] > r["encounters_measured"] and ver["errors"] == 0, ver["examples"]
    assert ver["by_cause"].get("struct", 0) >= ops["birth"] >= 3          # doğumlar ayrı sürümler olarak denetlendi
    assert ops["index_created"] >= 1
    assert r["rejected_changes"] == 0
    assert all(v == [0, 0] for v in r["violations"].values())
    assert len(r["checkpoints"]) >= 5
    for arm in ["box"] + names:
        assert r["exact"][arm][0] == r["exact"][arm][1] > 0               # denetim noktalarında kesinlik
    for nm in names:
        assert r["audit"][nm]["answer"] == 0 and r["audit"][nm]["decision"] == 0
    assert r["box_arm_vs_production_mismatch"] == 0
    assert r["update"]["P1"]["struct:msgs"] > 0 and r["update"]["box"]["struct:msgs"] > 0


def test_constructed_run_exact_at_checkpoints_and_counts_match_production():
    """S1 düzeninin küçüğü: kesinlik, öğrenme kararının aynılığı ve fark sayımının üretim sayacıyla eşitliği."""
    names = [p.name for p in standard_policies()]
    r = job_s1(300, 7513, names, "unit", n_enc=300, G=32, check_every=100)
    assert len(r["checkpoints"]) == 3 and all(v == [0, 0] for v in r["violations"].values())
    for arm in ["box"] + names:
        assert r["exact"][arm] == [300, 300]
    for nm in names:
        assert r["audit"][nm] == {"answer": 0, "decision": 0, "s_best": r["audit"][nm]["s_best"], "shortcut": 0}
    assert r["box_arm_vs_production_mismatch"] == 0
    assert r["production_pu_counter"] == r["box_diff_pu_messages"] > 0
    # hevesli politika en çok baytı yollar; tembel politikalarda değişen girdi azalır
    assert r["update"]["P1"]["entries"] > r["update"]["P3-0.10"]["entries"]
    assert r["search"]["P1"]["V_total"] <= r["search"]["P3-0.10"]["V_total"]
    t = r["totals"]["P1"]
    assert math.isclose(t["link_delta"], r["search"]["P1"]["bytes_link"] + r["update"]["P1"]["bytes_delta"])
    assert math.isclose(t["hops"], r["search"]["P1"]["hops"] + r["update"]["P1"]["msgs"])


# ---------------------------------------------------------------------------
# Gölge üretimi değiştirmez
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("setup", ["S1", "S2"])
def test_shadow_does_not_change_production(setup):
    def run(shadowed):
        if setup == "S1":
            w = make_world(WorldConfig(n_categories=150), seed=7521)
            s, _ = build_constructed(w, Config(seed=21).with_impl(verify_structural="off"), seed=22,
                                     extra_parents_frac=0.1)
            s.structural_enabled = False
            stream, seed = Stream(w, 23, 240, obs_start=10 ** 6), 7521
        else:
            w = make_world(WorldConfig(n_categories=20), seed=7522)
            s = System(w.schema, Config(seed=24).with_impl(verify_structural="cheap", verify_probes=2))
            stream, seed = Stream(w, 7522, 1200), 7522
        model = ByteModel(w.schema.D)
        if shadowed:
            s = ShadowSystem.adopt(s)
            if setup == "S1":
                s.shadow = DynShadow(s.state, standard_policies(), G=32, model=model)
            else:
                s.shadow_factory = lambda st: DynShadow(st, standard_policies(), G=32, model=model)
        rng = np.random.default_rng(1)
        trace, n = [], 0
        for sid, recs in stream.scenes():
            for rec in recs:
                if shadowed and s.shadow is not None:       # iki kolun ölçüm aramaları ve denetimler
                    obs = s.observation(rec)
                    metered(s.state, obs, "box", "level", 1, None, model)
                    for p in s.shadow.ps:
                        metered(s.state, obs, "functional", "best_first", 8, p, model)
                    if n % 150 == 0:
                        _checkpoint(s, w, seed, n, 8, rng)
                res, out = s.observe(rec)
                trace.append((res.comparable(), res.status, dict(res.cost), res.S_best, out.zone,
                              out.canonical_owner, tuple(out.update_set)))
                n += 1
            s.close_scene(sid)
        return s, trace
    a, ta = run(False)
    b, tb = run(True)
    assert b.shadow is not None and b.shadow.versions > 100
    assert ta == tb                                                   # cevaplar ve sorgu sayaçları
    assert fingerprint(a.state) == fingerprint(b.state)               # bütün istatistik ve bağlantı sayaçları
    for name in ("cost_recognition", "cost_learning", "cost_consolidation"):
        assert dict(getattr(a, name)) == dict(getattr(b, name)), name
    assert a.state.decisions == b.state.decisions
    ia, ib = a.state.msg_ids, b.state.msg_ids
    assert (ia.next_query, ia.next_message, ia.next_branch) == (ib.next_query, ib.next_message, ib.next_branch)
    assert (a.state.version, a.state.seq) == (b.state.version, b.state.seq)
    assert sorted(a.state.nodes) == sorted(b.state.nodes)
    for nid, n in a.state.nodes.items():
        assert n.routing_table.ids == b.state.nodes[nid].routing_table.ids
        assert n.envelope.equals(b.state.nodes[nid].envelope)


# ---------------------------------------------------------------------------
# Yük modeli, sayım motoru, seçim kuralı, tohum disiplini
# ---------------------------------------------------------------------------
def test_byte_model_sizes():
    m = ByteModel(16)
    assert m.snapshot == 266 and m.recognize == 330 and m.evaluate == 330
    assert m.report(1, 8) == 89 + 8 + 128 and m.report(0, 0) == 89
    assert m.expand(3) == 64 + 48
    assert m.report_eval(2) == 88 + 16
    assert m.update_full(512) == 584 and m.update_full(8448) == 8520
    assert m.update_delta(8448, 10, 2) == 73 + 2 + 100
    assert m.update_delta(8448, 5000, 2) == 73 + 8448          # fark kaydı aşarsa kaydın tamamı yollanır
    assert m.update_delta(512, 64, 1) == 73 + 512
    assert m.update_delta(512, 3, 1) == 73 + 2 + 27


def test_metered_box_level_equals_production_and_independent_recount():
    w = make_world(WorldConfig(n_categories=300), seed=7514)
    s, _ = build_constructed(w, Config(seed=14).with_impl(verify_structural="off"), seed=15, extra_parents_frac=0.1)
    m = ByteModel(s.state.D)
    eid = s.state.entry.id
    plain = 0
    for rec in query_set(w, 16, 60):
        obs = s.observation(rec)
        p = s.recognize(obs, count_cost=False)
        r = metered(s.state, obs, "box", "level", 1, None, m)
        assert all(p.cost[k] == r.cost[k] for k in PROD_KEYS) and p.comparable() == r.comparable()
        if r.cost["evaluations"]:
            continue
        plain += 1
        msg = link = 0
        per = Counter()
        for lvl, parent, node in r.execution_path:       # düzey düzey: düzey ℓ'deki düğümün derinliği ℓ + 1
            n = s.state.node(node)
            rep = m.report(len(n.semantic_parents) if isinstance(n, ConceptNode) else 0, len(n.routing_table))
            msg += m.recognize + rep
            link += m.recognize + rep * (lvl + 1)
            if parent != eid:
                per[(lvl, parent)] += 1
        for (lvl, _), k in per.items():
            msg += m.expand(k)
            link += m.expand(k) * lvl
        assert (msg, link) == (r.bytes_msg, r.bytes_link)
    assert plain >= 40


def _row(N, vals):
    """Seçim kuralı sınaması için yapay satır: vals = {politika: (V, link_delta, link_full, ihlal)}."""
    names = list(vals)
    return {"setup": "S1", "N": N, "policies": names,
            "violations": {**{n: [vals[n][3], 0] for n in names}, "*": [0, 0]},
            "exact": {n: [10, 10] for n in names}, "audit": {n: {"answer": 0, "decision": 0} for n in names},
            "safety_errors": 0, "probe_errors": 0,
            "search": {n: {"V_total": vals[n][0]} for n in names},
            "totals": {n: {"hops": 10.0, "link_delta": vals[n][1], "link_full": vals[n][2],
                           "msg_delta": vals[n][1], "msg_full": vals[n][2]} for n in names}}


def test_choose_policy_follows_preregistered_rule():
    # A: en ucuz ama ziyareti 1.000 kavramda %10'dan fazla artırıyor → elenir.
    # B: en ucuz ikinci ama güvenlik ihlali var → elenir. C ile P1 kalır; 10.000'de C ucuz.
    big = _row(10000, {"P1": (100.0, 900.0, 950.0, 0), "A": (105.0, 300.0, 600.0, 0),
                       "B": (101.0, 400.0, 700.0, 1), "C": (104.0, 500.0, 800.0, 0)})
    small = _row(1000, {"P1": (20.0, 90.0, 95.0, 0), "A": (22.5, 30.0, 60.0, 0),
                        "B": (20.0, 40.0, 70.0, 0), "C": (21.0, 50.0, 80.0, 0)})
    ch = choose_policy([big, small])
    assert (ch["policy"], ch["payload"]) == ("C", "delta")
    assert set(ch["log"]["eliminated"]) == {"A", "B"}
    # eşitlikte 1.000 kavramdaki değer belirler
    big2 = _row(10000, {"P1": (100.0, 500.0, 950.0, 0), "C": (100.0, 500.0, 800.0, 0)})
    small2 = _row(1000, {"P1": (20.0, 90.0, 95.0, 0), "C": (20.0, 50.0, 80.0, 0)})
    assert choose_policy([big2, small2])["policy"] == "C"


def test_verdict_requires_hops_link_bytes_and_message_bytes():
    def row(N, f, b):
        r = _row(N, {"box": (0, 0, 0, 0), "P1": (0, 0, 0, 0), "C": (0, 0, 0, 0)})
        r["totals"]["C"] = {"hops": f[0], "link_delta": f[1], "link_full": f[1] * 2, "msg_delta": f[2], "msg_full": f[2] * 2}
        r["totals"]["box"] = {"hops": b[0], "link_delta": b[1], "link_full": b[1] + 1, "msg_delta": b[2], "msg_full": b[2] + 1}
        r["exact"]["box"] = [10, 10]
        return r
    frozen = {"policy": "C", "payload": "delta"}
    ok = verdict([row(1000, (5, 50, 40), (9, 60, 45)), row(10000, (50, 500, 400), (90, 600, 450))], frozen)
    assert ok["passed"] and ok["i"] and ok["ii_ok"]
    bad = verdict([row(1000, (5, 50, 46), (9, 60, 45)), row(10000, (50, 500, 400), (90, 600, 450))], frozen)
    assert not bad["passed"] and bad["i"] and not bad["ii"]["1000"]["ok"] and bad["ii"]["10000"]["ok"]
    unsafe = row(1000, (5, 50, 40), (9, 60, 45))
    unsafe["violations"]["C"] = [1, 0]
    v = verdict([unsafe, row(10000, (50, 500, 400), (90, 600, 450))], frozen)
    assert not v["passed"] and not v["i"] and v["ii_ok"]


def test_experiment_refuses_reserved_seeds():
    with pytest.raises(ValueError):
        job_s1(100, 4000, ["P1"], "dev")          # sınama tohumu geliştirme aşamasında koşulamaz
    with pytest.raises(ValueError):
        job_s1(100, 1000, ["P1"], "test")         # geliştirme tohumu sınama aşamasında koşulamaz
    with pytest.raises(ValueError):
        job_s2(4001, ["P1"], "unit")              # birim sınaması ayrılmış tohumu kullanamaz
    with pytest.raises(ValueError):
        job_s2(2000, ["P1"], "test")              # görülmüş tohumlar bu işte kullanılmaz
    with pytest.raises(ValueError):
        job_s1(100, 3002, ["P1"], "unit")
