"""Bölüm 12: her değişmez için otomatik sınama (INV-1 … INV-15)."""
import copy
import math

import numpy as np
import pytest

from conftest import fingerprint
from nra import Config
from nra import merge as merge_mod
from nra.graph import ConceptNode, IndexNode
from nra.harness import build_constructed, equivalent, query_set
from nra.ids import is_concept_id, is_index_id
from nra.invariants import (COUNTER_REGISTRY, InvariantViolation, check_envelopes, check_inv1,
                            check_inv2, check_inv3, check_inv4, check_inv5_probes, check_inv7,
                            check_inv8_result, check_inv13, check_inv14_result, check_inv14_state,
                            check_inv15, routing_subtree_concepts)
from nra.recognition import Snapshot, node_evidence
from nra.selection import NO_MATCH
from nra.world import WorldConfig, make_world


def _queries(system, world, n, seed=5):
    return [system.observation(r) for r in query_set(world, seed, n)]


def _forced_merge(system):
    """İki akraba olmayan kavramı (deneme olmadan) birleştirir — yalnızca sınama için."""
    st = system.state
    cs = sorted(st.concepts(), key=lambda c: c.id)
    for a in cs:
        for b in cs:
            if a.id < b.id and merge_mod.eligible_now(st, a.id, b.id):
                surv = system.transaction("forced-merge", lambda s: merge_mod.apply_merge(
                    s, a.id, b.id, system.cost_consolidation, lambda cand, why: None))
                return a.id, b.id, surv
    pytest.skip("birleştirilebilir çift yok")


# INV-1 ------------------------------------------------------------------------
def test_inv1_ids_once_meaningless_never_reused(learned, fresh_copy):
    s, w = learned
    assert check_inv1(s.state) == []
    st = s.state
    allocated = [e.node_id for e in st.ids.log if e.event == "ALLOCATE"]
    assert len(allocated) == len(set(allocated))
    retired = [n for n, v in st.ids.status.items() if v == "RETIRED"]
    for r in retired:
        assert r not in st.nodes and r not in st.candidates
    # birleştirme sonrası MERGED_INTO çözümlenir, eski kimlik yeniden verilmez
    s2 = fresh_copy(s)
    a, b, surv = _forced_merge(s2)
    gone = b if surv == a else a
    assert s2.state.ids.status[gone] == f"MERGED_INTO:{surv}"
    assert s2.state.ids.resolve(gone) == surv
    new_id = s2.state.ids.new_concept_id("test")
    assert new_id not in allocated
    assert check_inv1(s2.state) == []


# INV-2 ------------------------------------------------------------------------
def test_inv2_recognition_graph_acyclic(learned, constructed_dag):
    for s, _ in (learned, constructed_dag):
        assert check_inv2(s.state) == []
    st = copy.deepcopy(constructed_dag[0].state)
    c = next(n for n in st.concepts() if n.semantic_parents)
    p = next(iter(c.semantic_parents))
    c.semantic_children[p] = None                 # negatif kontrol: döngü eklenir
    assert check_inv2(st) != []


# INV-3 ------------------------------------------------------------------------
def test_inv3_every_active_concept_reachable(learned, constructed_dag):
    for s, _ in (learned, constructed_dag):
        assert check_inv3(s.state) == []
    st = copy.deepcopy(learned[0].state)
    leaf = next(c for c in st.concepts() if not c.routing_table.ids and c.semantic_parents)
    for h in list(leaf.routing_parents):
        st.node(h).routing_table.remove(leaf.id)
    assert any(leaf.id in e for e in check_inv3(st))


# INV-4 ------------------------------------------------------------------------
def test_inv4_table_capacity_respected():
    w = make_world(WorldConfig(n_categories=400, branching=6.0), seed=3004)
    cfg = Config(seed=4).with_params(index_capacity=5, shortcut_quota=1).with_impl(verify_structural="off")
    s, _ = build_constructed(w, cfg, seed=4, extra_parents_frac=0.05)
    assert len(s.state.indexes()) > 10
    assert check_inv4(s.state) == []


# INV-5 ------------------------------------------------------------------------
def test_inv5_upper_bound_safe_property(learned, constructed_dag):
    for s, w in (learned, constructed_dag):
        assert check_envelopes(s.state) == []
        probes = s._probes(40) + _queries(s, w, 40, seed=55)
        assert check_inv5_probes(s.state, probes) == []


# INV-6 ------------------------------------------------------------------------
def test_inv6_evidence_path_independent_single_snapshot(learned, constructed_dag):
    for s, w in (learned, constructed_dag):
        for obs in _queries(s, w, 60, seed=66):
            r_exact = s.recognize(obs, count_cost=False)
            r_budget = s.recognize(obs, budget=3, count_cost=False)
            ex = s.exhaustive(obs)
            for res in (r_exact, r_budget):
                assert res.graph_version == s.state.version
                for cid, E in res.evidences.items():
                    assert E == ex.evidences[cid]       # aynı kavram, farklı yol → aynı kanıt
    # Kısayol üzerinden gelinen kavramın kanıtı, kısayolsuz yoldakiyle aynıdır.
    s, w = constructed_dag
    s2 = copy.deepcopy(s)
    st = s2.state
    deep = max(st.concepts(), key=lambda c: len(st.ancestors(c.id)))
    st.entry.routing_table.set(deep.id, deep.envelope)
    deep.routing_parents[st.entry.id] = None
    from nra.graph import LinkCounter
    st.entry.shortcuts[deep.id] = LinkCounter()
    for obs in _queries(s, w, 30, seed=67):
        a, b = s.recognize(obs, count_cost=False), s2.recognize(obs, count_cost=False)
        common = set(a.evidences) & set(b.evidences)
        assert all(a.evidences[c] == b.evidences[c] for c in common)
    # Sorgu sırasında sürüm değişirse motor reddeder (tek anlık görüntü).
    obs = _queries(s, w, 1, seed=68)[0]
    from nra import recognition as rec_mod
    orig = rec_mod.handle_recognize

    def bump(state, node, msg, ids):
        state.version += 1
        return orig(state, node, msg, ids)
    rec_mod.handle_recognize = bump
    try:
        with pytest.raises(RuntimeError):
            rec_mod.run_query(copy.deepcopy(s.state), obs, math.inf, s.msg_ids)
    finally:
        rec_mod.handle_recognize = orig


# INV-7 ------------------------------------------------------------------------
def test_inv7_single_assignment_single_count(learned, fresh_copy):
    s, w = learned
    assert check_inv7(s.state, full=True) == []
    assert s.state.audit.n == s.state.background.stats.count
    s2 = fresh_copy(s)
    _forced_merge(s2)
    assert check_inv7(s2.state, full=True) == []


def test_inv7_multi_parent_single_count(constructed_dag):
    s, _ = constructed_dag
    multi = [c for c in s.state.concepts() if len(c.semantic_parents) > 1]
    assert multi, "DAG sınaması çok ebeveynli kavram gerektirir"
    assert check_inv7(s.state, full=True) == []


# INV-8 ------------------------------------------------------------------------
@pytest.mark.parametrize("dedup", [True, False])
def test_inv8_every_request_answered_and_terminates(constructed_dag, dedup):
    s, w = constructed_dag
    s2 = copy.deepcopy(s)
    s2.cfg = s2.cfg.with_impl(collector_dedup=dedup)
    s2.state.cfg = s2.cfg
    already = 0
    for obs in _queries(s2, w, 80, seed=88):
        for budget in (None, 4):
            r = s2.recognize(obs, budget=budget, count_cost=False)
            assert check_inv8_result(r) == []
            c = r.cost
            assert c["RECOGNIZE"] == c["REPORT"] + c["ALREADY_VISITED"]
            assert c["EVALUATE"] == c["REPORT_EVAL"]
            already += c["ALREADY_VISITED"]
    if not dedup:
        assert already > 0, "tekilleştirme kapalıyken ALREADY_VISITED görülmeli"


# INV-9 ------------------------------------------------------------------------
def test_inv9_exact_regime_pruning_safe(constructed_dag, learned):
    for s, w in (constructed_dag, learned):
        T, smin = s.cfg.params.T_recog, s.cfg.params.s_min
        for obs in _queries(s, w, 120, seed=99):
            r = s.recognize(obs, count_cost=False)
            ex = s.exhaustive(obs)
            assert equivalent(r, ex)
            if ex.status == NO_MATCH:
                assert max(ex.evidences.values()) < T
            limit = max(T, ex.evidence_score - smin)
            for node_id, bound, thr, parent in r.pruned:
                sub = routing_subtree_concepts(s.state, node_id)
                if sub:
                    assert max(ex.evidences[c] for c in sub) < limit


# INV-10 -----------------------------------------------------------------------
def test_inv10_candidates_do_not_affect_answers(learned):
    s, w = learned
    s1 = copy.deepcopy(s)
    s1.structural_enabled = False
    from nra.world import Stream
    stream = Stream(w, 4010, 600, obs_start=10 ** 6, scene_start=10 ** 6, t_start=10 ** 6)
    recs = [r for _, rs in stream.scenes() for r in rs]
    # aday oluşana kadar ilerlet
    i = 0
    while not s1.state.candidates and i < len(recs):
        s1.observe(recs[i]); i += 1
        if i % 50 == 0:
            s1.consolidate()
    assert s1.state.candidates, "sınama için etkin aday gerekli"
    s2 = copy.deepcopy(s1)
    s2.state.candidates.clear()
    for rec in recs[i:i + 150]:
        r1, o1 = s1.observe(rec)
        r2, o2 = s2.observe(rec)
        assert r1.comparable() == r2.comparable() and o1.zone == o2.zone and o1.canonical_owner == o2.canonical_owner
    assert fingerprint(s1.state) == fingerprint(s2.state)
    # Kazanç yalnızca adaydan sonra gelen karşılaşmalarda ölçülür.
    for cand in s1.state.candidates.values():
        member_ids = {m.observation_id for m in cand.members}
        for oid in cand.used:
            assert oid not in member_ids
            assert s1.state.audit.row[oid] >= cand.created_at


# INV-11 -----------------------------------------------------------------------
def test_inv11_replay_does_not_increment(learned):
    s, w = learned
    s2 = copy.deepcopy(s)
    before = fingerprint(s2.state)
    au = s2.state.audit
    from nra.schema import Observation, dequantize
    for i in range(0, au.n, 7):
        xq, mask = au.xq[i].copy(), au.mask[i].copy()
        obs = Observation(int(au.obs[i]), int(au.obs[i]), -1, 0.0, xq, mask, dequantize(s2.schema, xq))
        s2.recognize(obs, count_cost=False)
        s2.exhaustive(obs)
    assert fingerprint(s2.state) == before
    # Denetim araması (yeniden arama) yalnızca taşır; toplam sayım değişmez.
    tot_before = sum(c.exclusive_stats.count for c in s2.state.concepts())
    n_before = s2.state.background.stats.count
    s2.audit_unresolved()
    assert s2.state.background.stats.count == n_before
    entry_assigned = sum(1 for a in s2.state.audit.assign if a == s2.state.entry.id)
    assert sum(c.exclusive_stats.count for c in s2.state.concepts()) + entry_assigned == n_before
    assert check_inv7(s2.state, full=True) == []


# INV-12 -----------------------------------------------------------------------
def test_inv12_structural_change_atomic_and_verified(learned):
    s, w = learned
    assert s.rejected_changes == []
    assert any(d["op"] == "birth" for d in s.state.decisions)
    s2 = copy.deepcopy(s)
    before_state, before_version = s2.state, s2.state.version

    def corrupt(st):
        c = st.concepts()[0]
        c.exclusive_stats.add(np.ones(st.D, dtype=np.int64), np.ones(st.D, dtype=bool))  # kayıtsız sayım
    with pytest.raises(InvariantViolation):
        s2.transaction("corrupt", corrupt)
    assert s2.state is before_state and s2.state.version == before_version
    assert check_inv7(s2.state, full=True) == []


# INV-13 -----------------------------------------------------------------------
def test_inv13_no_central_index_bounded_local_state(learned, constructed_dag):
    for s, w in (learned, constructed_dag):
        assert check_inv13(s.state) == []
        for obs in _queries(s, w, 5, seed=131):
            s.recognize(obs, count_cost=False)
        # Toplayıcının sorgu durumu düğümlerde kalmaz; düğümde yalnızca son sorgunun
        # (kimlik, kanıt) çifti tutulur.
        for n in list(s.state.nodes.values()) + [s.state.entry]:
            for name, val in vars(n).items():
                assert type(val).__name__ != "QueryState"
            sq = getattr(n, "_seen_query", None)
            assert sq is None or (isinstance(sq, tuple) and len(sq) == 2)


# INV-14 -----------------------------------------------------------------------
def test_inv14_index_never_answer_not_specialization(constructed_dag, learned):
    s, w = constructed_dag
    assert s.state.indexes(), "INDEX düğümü olan graf gerekli"
    for sys_, w_ in (constructed_dag, learned):
        assert check_inv14_state(sys_.state) == []
        for obs in _queries(sys_, w_, 80, seed=141):
            for budget in (None, 5):
                r = sys_.recognize(obs, budget=budget, count_cost=False)
                assert check_inv14_result(r) == []
    for idx in s.state.indexes():
        for m in idx.routing_table.ids:
            node = s.state.nodes[m]
            if isinstance(node, ConceptNode):
                assert idx.id not in node.semantic_parents


# INV-15 -----------------------------------------------------------------------
def test_inv15_every_stored_number_has_event_and_reader(learned):
    s, _ = learned
    assert check_inv15(s.state) == []
    for key, (event, reader) in COUNTER_REGISTRY.items():
        assert event.strip() and reader.strip(), key


# INV-12 ek: terfi yapısal işlemi tam denetimle yayımlanır ---------------------
def test_index_promotion_passes_full_verification():
    from nra import promotion as promo_mod
    w = make_world(WorldConfig(n_categories=120, branching=5.0), seed=3005)
    cfg = Config(seed=5).with_params(index_capacity=4, shortcut_quota=1).with_impl(
        verify_structural="full", verify_probes=6)
    s, _ = build_constructed(w, cfg.with_impl(verify_structural="off"), seed=5)
    s.cfg = cfg
    s.state.cfg = cfg
    s.state.seq += cfg.params.cooldown          # bekleme süresi dolmuş say
    promo_mod.propose_promotions(s.state, s.cost_consolidation)
    idx = next(n for n in s.state.indexes() if n.promotion is not None)
    iid, owner = idx.id, idx.owner
    members = list(idx.promotion.members)
    cid = s.transaction("promote", lambda st: promo_mod.apply_promotion(st, iid, s.cost_consolidation))
    st = s.state
    assert st.ids.resolve(iid) == cid and iid not in st.nodes
    for m in members:
        assert cid in st.concept(m).semantic_parents
        if owner != st.entry.id:
            assert owner not in st.concept(m).semantic_parents
    assert check_inv1(st) == [] and check_inv7(st, full=True) == [] and check_inv3(st) == []
