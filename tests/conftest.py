"""Ortak sınama düzenekleri. Sınama dünyaları geliştirme tohumlarından (1000–1009)
ayrı tohumlar kullanır."""
import copy
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from nra import Config  # noqa: E402
from nra.harness import build_constructed, query_set  # noqa: E402
from nra.system import System  # noqa: E402
from nra.world import Stream, WorldConfig, make_world, run_stream  # noqa: E402


def fingerprint(state):
    """Bütün sayaç ve istatistiklerin karşılaştırılabilir özeti (INV-11, yeniden üretim)."""
    out = {"bg": (state.background.stats.count, state.background.stats.s1.tolist(),
                  state.background.stats.s2.tolist(), state.background.N_scenes)}
    for c in sorted(state.concepts(), key=lambda n: n.id):
        out[c.id] = (c.exclusive_stats.count, c.exclusive_stats.s1.tolist(), c.aggregate_stats.count, c.aggregate_stats.s1.tolist(),
                     c.aggregate_stats.s2.tolist(), c.scene_count,
                     sorted((k, v.trials, v.successes) for k, v in c.spec_out.items()),
                     sorted((k, v.trials, v.successes) for k, v in c.association_out.items()),
                     round(c.typical_evidence.mean, 12), c.typical_evidence.n)
    e = state.entry
    out["entry"] = (sorted((k, v.trials, v.successes) for k, v in e.shortcuts.items()),
                    sorted(e.hit_tracker.items()), sorted(e.rival_pairs.items()))
    return out


@pytest.fixture(scope="session")
def learned():
    """Küçük dünyadan öğrenilmiş sistem; her yapısal değişiklik tam denetimle yayımlanmış."""
    w = make_world(WorldConfig(n_categories=20), seed=3001)
    cfg = Config(seed=31).with_impl(verify_structural="full", verify_probes=4)
    s = System(w.schema, cfg)
    run_stream(s, Stream(w, 3001, 2500))
    return s, w


@pytest.fixture(scope="session")
def constructed_dag():
    w = make_world(WorldConfig(n_categories=300), seed=3002)
    cfg = Config(seed=32).with_impl(verify_structural="off")
    s, info = build_constructed(w, cfg, seed=33, extra_parents_frac=0.1)
    return s, w


@pytest.fixture
def fresh_copy():
    def _copy(system):
        return copy.deepcopy(system)
    return _copy
