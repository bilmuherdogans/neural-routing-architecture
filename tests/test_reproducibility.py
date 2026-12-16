"""Sonuçlar tohum verilerek yeniden üretilebilir (Bölüm 6.1: rastgelelik tohumludur)."""
from conftest import fingerprint
from nra import Config
from nra.harness import build_constructed, query_set, run_queries
from nra.system import System
from nra.world import Stream, WorldConfig, make_world, run_stream


def _run(seed_world, seed_cfg, n=1200):
    w = make_world(WorldConfig(n_categories=25), seed=seed_world)
    s = System(w.schema, Config(seed=seed_cfg).with_impl(verify_structural="off"))
    run_stream(s, Stream(w, seed_world, n))
    return s


def test_same_seed_same_learning_trajectory():
    a, b = _run(6001, 61), _run(6001, 61)
    assert a.history == b.history
    assert fingerprint(a.state) == fingerprint(b.state)
    assert [d["op"] for d in a.state.decisions] == [d["op"] for d in b.state.decisions]
    assert dict(a.cost_recognition) == dict(b.cost_recognition)
    assert dict(a.cost_learning) == dict(b.cost_learning)


def test_different_seed_changes_world():
    a, c = _run(6001, 61, 400), _run(6002, 61, 400)
    assert a.history != c.history


def test_same_seed_same_query_costs():
    def once():
        w = make_world(WorldConfig(n_categories=200), seed=6003)
        s, _ = build_constructed(w, Config(seed=62).with_impl(verify_structural="off"), seed=63)
        out = run_queries(s, query_set(w, 64, 80))
        return out["V_total"], out["messages"], out["status"]
    assert once() == once()
