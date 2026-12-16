"""Kesin rejim (Bölüm 7.7): best_evidence_concept her sorguda tam aramayla aynı.

* 100 ve 1.000 kavramlık sentetik dünyalardan KURULMUŞ graflar (çok ebeveynli
  bağlantılarla) — arama kesinliği öğrenmeden ayrı sınanır.
* 100 kavramlık dünyadan ÖĞRENİLMİŞ graf.
* T_tanı = −∞ ile her sorguda tanımlı b; NO_MATCH durumları dahil b aynı.
"""
import math

import numpy as np
import pytest

from nra import Config
from nra.harness import build_constructed, equivalent, query_set, run_queries
from nra.selection import NO_MATCH
from nra.system import System
from nra.world import Stream, WorldConfig, make_world, run_stream


def _check_all(system, world, n_queries, seed):
    recs = query_set(world, seed, n_queries)
    n_rec = 0
    for rec in recs:
        obs = system.observation(rec)
        r = system.recognize(obs, count_cost=False)
        e = system.exhaustive(obs)
        assert equivalent(r, e), (rec.observation_id, r.comparable(), e.comparable())
        if e.status != NO_MATCH:
            n_rec += 1
            assert r.best == e.best
            assert r.cost.V_total <= system.n_concepts() + len(system.state.indexes())
    return n_rec


@pytest.mark.parametrize("N", [100, 1000])
def test_exact_equals_exhaustive_constructed(N):
    w = make_world(WorldConfig(n_categories=N), seed=5000 + N)
    cfg = Config(seed=50).with_impl(verify_structural="off")
    s, _ = build_constructed(w, cfg, seed=51, extra_parents_frac=0.05)
    assert s.n_concepts() == N
    assert any(len(c.semantic_parents) > 1 for c in s.state.concepts())
    n_rec = _check_all(s, w, 300, seed=52)
    assert n_rec > 200


@pytest.mark.parametrize("N", [100, 1000])
def test_exact_best_equal_every_query_without_threshold(N):
    """T_tanı = −∞: her sorguda b tanımlıdır ve tam aramayla aynıdır."""
    w = make_world(WorldConfig(n_categories=N), seed=5100 + N)
    cfg = Config(seed=53).with_params(T_recog=-math.inf).with_impl(verify_structural="off")
    s, _ = build_constructed(w, cfg, seed=54, extra_parents_frac=0.05)
    for rec in query_set(w, 55, 200, novel_frac=0.3):
        obs = s.observation(rec)
        r, e = s.recognize(obs, count_cost=False), s.exhaustive(obs)
        assert r.best == e.best
        assert r.comparable() == e.comparable()


def test_exact_equals_exhaustive_learned_100():
    w = make_world(WorldConfig(n_categories=100), seed=5200)
    cfg = Config(seed=56).with_impl(verify_structural="cheap")
    s = System(w.schema, cfg)
    run_stream(s, Stream(w, 5201, 6000))
    assert s.n_concepts() >= 10
    _check_all(s, w, 300, seed=57)


def test_exact_visits_fewer_than_exhaustive_at_1000():
    w = make_world(WorldConfig(n_categories=1000), seed=5300)
    cfg = Config(seed=58).with_impl(verify_structural="off")
    s, _ = build_constructed(w, cfg, seed=59)
    out = run_queries(s, query_set(w, 60, 150))
    assert all(out["equal"])
    assert np.mean(out["V_concept"]) < 0.5 * s.n_concepts()


def test_shared_state_query_ids_never_collide():
    """Regresyon: aynı grafı kullanan iki sistem (ör. kesin ve bütçeli) sorgu
    kimliklerini paylaşır; düğümün 'bu sorguyu gördüm' denetimi yanlış
    ALREADY_VISITED üretmez. Bütçe gereken ziyaretten büyükse sonuç kesinle aynıdır."""
    w = make_world(WorldConfig(n_categories=100), seed=5400)
    cfg = Config(seed=61).with_impl(verify_structural="off")
    s, _ = build_constructed(w, cfg, seed=62)
    recs = query_set(w, 63, 120)
    exact = [s.recognize(s.observation(r), count_cost=False) for r in recs]
    s2 = System(w.schema, cfg.budgeted(500, 500))
    s2.state = s.state
    for r, e in zip(recs, exact):
        b = s2.recognize(s2.observation(r), count_cost=False)
        assert b.comparable() == e.comparable()
        assert b.cost["ALREADY_VISITED"] == 0
    qids = [e.query_id for e in exact]
    assert len(set(qids)) == len(qids)
