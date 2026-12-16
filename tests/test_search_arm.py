"""Arama çekirdeği deney kolu: fonksiyonel zarfın güvenliği, dört kolda kesinlik,
box + level kolunun üretimle aynılığı, best_first'te istek–yanıt eşleşmesi ve sonlanma."""
import math

import numpy as np
import pytest

from nra import Config
from nra.harness import build_constructed, equivalent, query_set
from nra.invariants import routing_subtree_concepts
from nra.model import ObsView, Predictive, background_logp, evidence, logpdf_parts
from nra.schema import FeatureSchema
from nra.search_arm import FunctionalEnv, Grid, arm_recognize, bin_max_logpdf
from nra.selection import COMPLETED, NO_MATCH, PARTIAL_BUDGET, PARTIAL_TTL
from nra.world import WorldConfig, make_world

ARMS = [("box", "level", 1), ("box", "best_first", 1), ("box", "best_first", 4),
        ("functional", "level", 1), ("functional", "best_first", 1), ("functional", "best_first", 4)]


@pytest.fixture(scope="module")
def dag():
    w = make_world(WorldConfig(n_categories=300), seed=7101)
    s, _ = build_constructed(w, Config(seed=91).with_impl(verify_structural="off"), seed=92,
                             extra_parents_frac=0.1)
    return s, w, FunctionalEnv(s.state, G=24)


def test_functional_bound_safe_random_parameters():
    """Özellik sınaması: rastgele Student-t parametreleri ve gözlemlerle, bölmeli üst zarf
    her zaman alt ağdaki en yüksek log yoğunluğun üstünde (ızgara dışı dahil)."""
    rng = np.random.default_rng(0)
    for trial in range(200):
        dc = 3
        M = int(rng.integers(1, 6))
        nus = rng.uniform(1.0, 500.0, (M, dc))
        locs = rng.normal(0, 3, (M, dc))
        scales = rng.uniform(0.05, 3.0, (M, dc))
        grid = Grid(np.zeros(dc), np.full(dc, 2.0), G=int(rng.integers(2, 40)), width=float(rng.uniform(1, 5)))
        g = np.max(np.stack([bin_max_logpdf(nus[i], locs[i], scales[i], grid) for i in range(M)]), axis=0)
        for _ in range(50):
            x = rng.normal(0, 8, dc)
            bins = grid.bins(x)
            U = g[np.arange(dc), bins]
            for i in range(M):
                P = Predictive(nus[i], locs[i], scales[i], np.array([0.5]))
                ov = ObsView(FeatureSchema.make(dc, 1), np.concatenate([x, [0.0]]),
                             np.concatenate([np.zeros(dc, int), [0]]), np.ones(dc + 1, bool))
                lc, _ = logpdf_parts(P, ov)
                assert np.all(U >= lc - 1e-9)


def test_functional_bound_safe_on_graph(dag):
    s, w, fenv = dag
    sch = s.schema
    pred0 = s.state.background.predictive(sch)
    for obs in s._probes(25) + [s.observation(r) for r in query_set(w, 93, 25)]:
        ov = ObsView(sch, obs.x, obs.xq, obs.mask)
        lc, lb = background_logp(pred0, ov)
        E = {c.id: evidence(s.state.predictive(c), ov, lc, lb) for c in s.state.concepts()}
        bins = fenv.grid.bins(ov.xc)
        for hid, tab in fenv.tables.items():
            U = tab.bounds(bins, ov.mc, ov.xb, ov.mb, lc, lb, s.cfg.impl.bound_eps)
            for nid, u in zip(tab.ids, U):
                sub = routing_subtree_concepts(s.state, nid)
                if sub:
                    assert u >= max(E[c] for c in sub) - 1e-7


def test_all_arms_exact_on_multi_parent_graph(dag):
    s, w, fenv = dag
    assert any(len(c.semantic_parents) > 1 for c in s.state.concepts())
    for rec in query_set(w, 94, 80, novel_frac=0.2):
        obs = s.observation(rec)
        ex = s.exhaustive(obs)
        for env, order, b in ARMS:
            r = arm_recognize(s.state, obs, env, order, math.inf, b, fenv)
            assert equivalent(r, ex), (env, order, b)


def test_box_level_arm_matches_production_counts(dag):
    s, w, fenv = dag
    keys = ("V_concept", "V_index", "RECOGNIZE", "REPORT", "EXPAND", "EVALUATE", "REPORT_EVAL",
            "hops:RECOGNIZE", "hops:REPORT", "hops:EXPAND", "hops:EVALUATE", "hops:REPORT_EVAL")
    for rec in query_set(w, 95, 80):
        obs = s.observation(rec)
        p = s.recognize(obs, count_cost=False)
        a = arm_recognize(s.state, obs, "box", "level")
        assert all(p.cost[k] == a.cost[k] for k in keys)
        assert p.comparable() == a.comparable()
        assert a.rounds_search == 1 + max((lvl for lvl, _, _ in a.execution_path), default=-1)


@pytest.mark.parametrize("budget", [math.inf, 3, 8, 30])
def test_best_first_requests_answered_and_terminates(dag, budget):
    s, w, fenv = dag
    for rec in query_set(w, 96, 50):
        obs = s.observation(rec)
        for env, order, b in ARMS[1:3] + ARMS[4:]:
            r = arm_recognize(s.state, obs, env, order, budget, b, fenv)
            assert sorted(r.request_ids) == sorted(r.reply_to)
            assert r.cost["RECOGNIZE"] == r.cost["REPORT"] and r.cost["EVALUATE"] == r.cost["REPORT_EVAL"]
            assert r.status in (COMPLETED, NO_MATCH, PARTIAL_BUDGET, PARTIAL_TTL)
            V = r.cost["V_concept"] + r.cost["V_index"] - r.cost["evaluations"]
            assert V <= budget
            if b == 1:
                assert r.rounds_search == V          # katı tür: tur başına bir dal


@pytest.mark.parametrize("env", ["box", "functional"])
def test_dive_then_level_exact_no_revisit_and_answered(dag, env):
    """Hibrit sıra: dalış + düzey düzey tarama; kesinlik, dalış düğümleri yeniden ziyaret
    edilmez, istek–yanıt eşleşir ve bütçe aşılmaz."""
    s, w, fenv = dag
    for rec in query_set(w, 97, 60, novel_frac=0.2):
        obs = s.observation(rec)
        ex = s.exhaustive(obs)
        r = arm_recognize(s.state, obs, env, "dive_then_level", math.inf, 1, fenv)
        assert equivalent(r, ex)
        nodes = [n for _, _, n in r.execution_path]
        assert len(nodes) == len(set(nodes))
        assert r.rounds_dive <= r.rounds_search
        for budget in (4, 20):
            rb = arm_recognize(s.state, obs, env, "dive_then_level", budget, 1, fenv)
            assert sorted(rb.request_ids) == sorted(rb.reply_to)
            assert rb.cost["V_concept"] + rb.cost["V_index"] - rb.cost["evaluations"] <= budget
