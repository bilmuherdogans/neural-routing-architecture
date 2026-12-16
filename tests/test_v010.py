"""Şartname 0.1.0'a özgü hükümlerin sınamaları: kanonik sahip ve tek sayım (8.2),
mesaj ve atlama sayıları (6.3), sahne sayaçları ve iki hatırlama modu (8.3, 11.2),
olay belleği (11.3)."""
import copy

import numpy as np
import pytest

from nra import Config
from nra import merge as merge_mod
from nra.harness import build_constructed, query_set
from nra.invariants import check_inv7
from nra.learning import apply_stats, close_scene
from nra.messages import Cost
from nra.model import prior_from_predictive
from nra.schema import EncounterRecord, FeatureSchema
from nra.structure import new_concept, place_in_routing, union_stats
from nra.system import System
from nra.world import WorldConfig, make_world


def _manual_system(edges: dict) -> System:
    """edges: kavram adı → ebeveyn adları. Kimlikler sırayla CONCEPT_1, 2, ... olur."""
    sch = FeatureSchema.make(2, 2)
    s = System(sch, Config(seed=1).with_impl(verify_structural="full"))
    st = s.state
    names = {}
    for name, parents in edges.items():
        cid = st.ids.new_concept_id(name)
        st.ids.activate(cid, name)
        pred = st.background.predictive(sch)
        new_concept(st, cid, prior_from_predictive(pred, 4.0, sch.D), [names[p] for p in parents])
        names[name] = cid
    cost = Cost()
    for name in reversed(list(edges)):
        place_in_routing(st, names[name], cost)
    return s, names


def _own_encounter(s: System, owner: str, oid: int):
    st = s.state
    x = np.array([0.5, -0.25, 1.0, 0.0])
    m = np.ones(4, bool)
    xq = st.schema.quantize(x, m)
    U = sorted(st.ancestors(owner) | {owner})
    apply_stats(st, U, owner, xq, m)
    st.background.update(xq, m)
    st.audit.append(oid, xq, m, owner)
    return U


def test_single_count_root_ab_common_child():
    """8.2 örneği: ROOT'un çocukları A ve B, ortak çocukları C; karşılaşma C'ye ait.
    ROOT'ta 1 sayılmalı, 2 değil (çocukların aggregate toplamı kullanılmaz)."""
    s, n = _manual_system({"ROOT": [], "A": ["ROOT"], "B": ["ROOT"], "C": ["A", "B"]})
    st = s.state
    U = _own_encounter(s, n["C"], 1)
    assert sorted(U) == sorted(n.values())                  # sahip ve bütün ataları, birer kez
    ex = {k: st.concept(v).exclusive_stats.count for k, v in n.items()}
    ag = {k: st.concept(v).aggregate_stats.count for k, v in n.items()}
    assert ex == {"ROOT": 0, "A": 0, "B": 0, "C": 1}
    assert ag == {"ROOT": 1, "A": 1, "B": 1, "C": 1}
    assert ag["A"] + ag["B"] == 2 != ag["ROOT"]               # kör toplam yanlış olurdu
    assert union_stats(st, [n["ROOT"]]).count == 1             # benzersiz torunların exclusive toplamı
    assert check_inv7(st, full=True) == []


def test_canonical_owner_reported_and_used():
    w = make_world(WorldConfig(n_categories=60), seed=7001)
    s, _ = build_constructed(w, Config(seed=71).with_impl(verify_structural="off"), seed=72)
    for rec in query_set(w, 73, 40):
        r = s.recognize(s.observation(rec), count_cost=False)
        if r.reported is not None and len(r.M) == 1:
            assert r.canonical_owner == r.reported
        assert r.comparable()[-1] == r.canonical_owner


def test_messages_and_hops_reported_separately():
    """6.3: RECOGNIZE 1 atlama; REPORT yürütme yolu boyunca röleyle (derinlik kadar);
    EXPAND ebeveynin derinliği kadar; mesaj ve atlama sayıları ayrı."""
    w = make_world(WorldConfig(n_categories=300), seed=7002)
    s, _ = build_constructed(w, Config(seed=74).with_impl(verify_structural="off"), seed=75)
    deep = 0
    for rec in query_set(w, 76, 60):
        r = s.recognize(s.observation(rec), count_cost=False)
        c = r.cost
        assert c["hops:RECOGNIZE"] == c["RECOGNIZE"]
        assert c["hops:REPORT"] == sum(level + 1 for level, parent, node in r.execution_path)
        assert c["hops:EXPAND"] >= c["EXPAND"]
        assert c.hops == sum(v for k, v in c.items() if k.startswith("hops:"))
        deep = max(deep, max((lvl for lvl, _, _ in r.execution_path), default=0))
    assert deep >= 2, "atlama sınaması derin bir yürütme yolu gerektirir"


def test_budgeted_evaluate_hops_follow_semantic_links():
    """EVALUATE, b'nin ziyaret edilmemiş anlamsal atası olduğunda gerekir (çok ebeveynli
    DAG + yinelemesiz bütçe). Atlama: b'ye yürütme yolu + anlamsal uzaklık; yanıt aynı yol."""
    w = make_world(WorldConfig(n_categories=300), seed=7003)
    cfg = Config(seed=77).with_impl(verify_structural="off")
    base, _ = build_constructed(w, cfg, seed=78, extra_parents_frac=0.3)
    s = System(w.schema, cfg.budgeted(64, 64))
    s.state = base.state
    s.state.cfg = s.cfg
    seen = 0
    for rec in query_set(w, 79, 80):
        r = s.recognize(s.observation(rec), count_cost=False)
        c = r.cost
        if c["EVALUATE"]:
            seen += 1
            assert c["hops:EVALUATE"] >= c["EVALUATE"] * (r.entry_route + 1)
            assert c["hops:REPORT_EVAL"] == c["hops:EVALUATE"]
    assert seen > 0


def test_confirm_hops_counted(learned):
    s, _ = learned
    assert s.cost_learning["CONFIRM"] > 0
    assert s.cost_learning["hops:CONFIRM"] >= s.cost_learning["CONFIRM"]
    assert s.cost_learning["hops:PROTOTYPE_UPDATE"] == s.cost_learning["PROTOTYPE_UPDATE"]


def test_scene_counters_and_subtree_dedup():
    """8.3 ve 11.2: aynı sahnede iki kardeş sahip + X. P'nin aggregate_scene_count'u 1,
    SUBTREE modunda n_AB(P, X) = 1 (çift sayaçların düz toplamı 2 olurdu)."""
    s, n = _manual_system({"P": [], "C1": ["P"], "C2": ["P"], "X": []})
    st = s.state
    st.entry.open_scenes[10] = {n["C1"]: None, n["C2"]: None, n["X"]: None}
    close_scene(st, 10, Cost())
    P, C1, C2, X = (st.concept(n[k]) for k in ("P", "C1", "C2", "X"))
    assert (C1.scene_count, C2.scene_count, X.scene_count, P.scene_count) == (1, 1, 1, 0)
    assert (P.aggregate_scene_count, C1.aggregate_scene_count, X.aggregate_scene_count) == (1, 1, 1)
    assert C1.association_out[n["X"]].successes + C2.association_out[n["X"]].successes == 2
    sub = s.recall_associations(n["P"], mode="SUBTREE")
    assert sub["mode"] == "SUBTREE" and not sub["approximate"]
    hit = {h.concept_id: h for h in sub["hits"]}[n["X"]]
    assert hit.n_ab == 1 and hit.n_a == 1 and hit.n_b == 1
    direct = s.recall_associations(n["P"], mode="DIRECT")
    assert direct["mode"] == "DIRECT" and direct["hits"] == [] and direct["note"]
    # ata-torun çifti için çağrışım hesaplanmaz
    d1 = s.recall_associations(n["C1"], mode="DIRECT")
    assert n["P"] not in {h.concept_id for h in d1["hits"]}


def test_modes_membership_consistent(learned):
    s, _ = learned
    st = s.state
    for c in st.concepts():
        assert c.aggregate_scene_count >= c.scene_count
        for d in st.descendants(c.id):
            assert c.aggregate_scene_count >= st.concept(d).aggregate_scene_count or c.aggregate_scene_approx
    top = max(st.concepts(), key=lambda c: c.aggregate_stats.count)
    for mode in ("DIRECT", "SUBTREE"):
        out = s.recall_associations(top.id, mode=mode)
        rel = st.ancestors(top.id) | st.descendants(top.id)
        assert all(h.mode == mode and h.concept_id not in rel for h in out["hits"])


def test_episode_model_version_and_merge_archive(learned):
    s, _ = learned
    s2 = copy.deepcopy(s)
    st = s2.state
    eps = [e for c in st.concepts() for e in c.episodes.episodes]
    assert eps and all(e.model_version is not None for e in eps)
    cs = sorted(st.concepts(), key=lambda c: -len([e for e in c.episodes.episodes if e.permanent]))
    pair = next((a.id, b.id) for a in cs for b in cs
                if a.id != b.id and merge_mod.eligible_now(st, a.id, b.id)
                and any(e.permanent for e in a.episodes.episodes)
                and any(e.permanent for e in b.episodes.episodes))
    surv = s2.transaction("forced-merge", lambda x: merge_mod.apply_merge(
        x, pair[0], pair[1], s2.cost_consolidation, lambda cand, why: None))
    gone = pair[1] if surv == pair[0] else pair[0]
    out = s2.recall_episodes(gone)
    assert out["concept_id"] == surv and out["requested_id"] == gone
    assert out["merged_into"] == surv and out["archived_first_episodes"]


# ---------------------------------------------------------------------------
# 8.2 / 7.5: M birden çok elemanlıyken kanonik sahip (elle verilmiş kanıtlarla)
# ---------------------------------------------------------------------------
from nra.selection import COMPLETED, QueryResult, select_result  # noqa: E402


def _select(E: dict, parents: dict, counts: dict):
    res = QueryResult(1, 0, COMPLETED, None, None, None)
    res.evidences = dict(E)
    res.parents = {k: tuple(parents.get(k, ())) for k in E}
    res.counts = dict(counts)
    res.S_best = max(E.values())
    return select_result(res, Config().with_params(T_recog=6.0, delta_descend=1.0))


ROOT, A, B, C, D = "CONCEPT_1", "CONCEPT_2", "CONCEPT_3", "CONCEPT_4", "CONCEPT_5"
DAG = {A: (ROOT,), B: (ROOT,), C: (A, B), D: (C,)}


def test_multi_M_a_reported_and_owner():
    """a) ROOT → A, B → ortak C: best = C, M = {A, B}, reported = B, alternatif A, sahip C."""
    r = _select({ROOT: 2.0, A: 9.5, B: 9.6, C: 10.0}, DAG, {ROOT: 10, A: 10, B: 10, C: 10})
    assert r.best == C and set(r.M) == {A, B}
    assert r.reported == B and r.alternatives == [A]
    assert r.canonical_owner == C


def test_multi_M_b_tie_on_evidence_more_confirmed_wins():
    """b) A ile B'nin kanıtı eşit → onaylanmış karşılaşması çok olan raporlanır."""
    E = {ROOT: 2.0, A: 9.5, B: 9.5, C: 10.0}
    r = _select(E, DAG, {ROOT: 10, A: 50, B: 80, C: 10})
    assert r.reported == B and r.alternatives == [A] and r.canonical_owner == C
    r2 = _select(E, DAG, {ROOT: 10, A: 80, B: 50, C: 10})
    assert r2.reported == A and r2.alternatives == [B]


def test_multi_M_c_tie_on_evidence_and_count_smaller_numeric_id():
    """c) Kanıt ve sayım eşit → sayısal kimliği küçük olan (CONCEPT_2, CONCEPT_10'dan önce;
    sözlük sırasında CONCEPT_10 önce gelirdi)."""
    a10, b2 = "CONCEPT_10", "CONCEPT_2"
    parents = {a10: (ROOT,), b2: (ROOT,), C: (a10, b2)}
    r = _select({ROOT: 2.0, a10: 9.5, b2: 9.5, C: 10.0}, parents, {ROOT: 10, a10: 10, b2: 10, C: 10})
    assert sorted([a10, b2]) == [a10, b2]          # sözlük sırası yanıltıcı olurdu
    assert r.reported == b2 and r.alternatives == [a10]


def test_multi_M_d_owner_is_most_general_qualified_below_all_M():
    """d) C'nin altında D (best = D), C de nitelikli → sahip C."""
    r = _select({ROOT: 2.0, A: 9.5, B: 9.6, C: 10.0, D: 10.2}, DAG,
                {ROOT: 10, A: 10, B: 10, C: 10, D: 10})
    assert r.best == D and set(r.M) == {A, B} and C in r.Q and D in r.Q
    assert r.canonical_owner == C


def test_multi_M_e_ancestor_below_threshold_not_reported():
    """e) Eşiğin altındaki ata raporlanmaz: E(A) = 5.5, E(B) = 6.2, B A'nın çocuğu."""
    r = _select({"CONCEPT_1": 5.5, "CONCEPT_2": 6.2}, {"CONCEPT_2": ("CONCEPT_1",)},
                {"CONCEPT_1": 10, "CONCEPT_2": 10})
    assert r.best == "CONCEPT_2" and r.M == ["CONCEPT_2"]
    assert r.reported == "CONCEPT_2" and r.canonical_owner == "CONCEPT_2"


def test_online_learning_on_multi_parent_graph_keeps_single_count():
    """Çevrimiçi `learn` yolu çok ebeveynli grafta: observe ile öğret, sonra INV-7 (tam)."""
    from nra.world import Stream
    w = make_world(WorldConfig(n_categories=150), seed=7004)
    cfg = Config(seed=81).with_impl(verify_structural="off")
    s, _ = build_constructed(w, cfg, seed=82, extra_parents_frac=0.25)
    s.cfg = cfg.with_impl(verify_structural="full", verify_probes=2)
    s.state.cfg = s.cfg
    multi = {c.id for c in s.state.concepts() if len(c.semantic_parents) > 1}
    assert len(multi) >= 10
    touched = 0
    stream = Stream(w, 7005, 500, obs_start=10 ** 6, scene_start=10 ** 6, t_start=10 ** 6)
    for sid, recs in stream.scenes():
        for rec in recs:
            res, out = s.observe(rec)
            st = s.state
            owner = out.canonical_owner
            if owner in st.nodes:
                chain = st.ancestors(owner) | {owner}
                if any(len(st.concept(x).semantic_parents) > 1 for x in chain):
                    touched += 1
        s.close_scene(sid)
    assert touched > 50, "karşılaşmaların bir kısmı çok ebeveynli bir zincirden sayılmalı"
    assert s.rejected_changes == []
    assert check_inv7(s.state, full=True) == []


def test_merged_hops_second_count():
    """Bölüm 17 seçeneği yalnızca ikinci sayım olarak: her düzeyde her yürütme yolu kenarı en
    çok bir REPORT rölesi taşır. Birleştirmesiz (varsayılan) sayım ve cevaplar değişmez."""
    w = make_world(WorldConfig(n_categories=300), seed=7006)
    s, _ = build_constructed(w, Config(seed=83).with_impl(verify_structural="off"), seed=84)
    for rec in query_set(w, 85, 60):
        r = s.recognize(s.observation(rec), count_cost=False)
        c = r.cost
        parent, level = {}, {}
        for lvl, par, node in r.execution_path:
            parent.setdefault(node, par)
            level.setdefault(node, lvl)
        expect = 0
        for lvl in set(level.values()):
            seen = set()
            for u in (n for n, l in level.items() if l == lvl):
                v = u
                while v in parent and v not in seen:
                    seen.add(v)
                    v = parent[v]
            expect += len(seen)
        assert c["hops_merged:REPORT"] == expect
        assert c["hops_merged:REPORT"] <= c["hops:REPORT"]
        assert c["hops_merged:EXPAND"] <= c["hops:EXPAND"]
        assert c.hops_merged <= c.hops
