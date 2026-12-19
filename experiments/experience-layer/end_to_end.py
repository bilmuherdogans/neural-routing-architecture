"""Uçtan uca: katman açık/kapalı iken çekirdekte kaç kavram doğuyor (yapay veri)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
import numpy as np
from nra.config import Config
from nra.experience import ExpConfig, ExperienceLayer, apply_ops
from nra.extensions import links_of, resolve_link
from nra.invariants import check_structural
from nra.schema import EncounterRecord, FeatureSchema
from nra.system import System

PARAMS = dict(kappa=0.05, n_candidate=6, n_min=8, consolidation_trigger=4, trial_window=80, cooldown=20,
              unresolved_timeout=200, candidate_quota=64)
IMPL = dict(cluster_min_new=2, verify_structural="full", verify_probes=4)
EXT = dict(links=True, provisional=True, cand_global_timeout=200, cand_quota_dynamic=True, entry_pool_quota=512,
           cluster_k_dynamic=True, cluster_method="agglo")
CD = 16


def run(on, n_obj=10, n_env=6, per=3, seed=0, env_scale=1.5):
    cfg = Config(seed=1).with_params(**PARAMS).with_impl(**IMPL).with_ext(**EXT)
    system = System(FeatureSchema.make(CD, 0), cfg)
    layer = ExperienceLayer(ExpConfig(enabled=on))
    r = np.random.default_rng(seed)
    centers = r.normal(0, 3.0, (n_obj, CD))
    shifts = r.normal(0, env_scale, (n_env, CD))
    obs, t, scene, tot = 1, 0.0, 1, {}
    truth = {}
    for e in range(n_env):
        layer.new_session()
        for o in range(n_obj):
            for _ in range(per):
                x = np.round((centers[o] + shifts[e] + r.normal(0, 0.3, CD)) * 256) / 256
                truth[obs] = o
                system.observe(EncounterRecord(obs, obs, scene, t, x, np.ones(CD, dtype=bool)))
                d = apply_ops(system, layer.frame(x, obs, t, gap_break=False))
                for k, v in d.items(): tot[k] = tot.get(k, 0) + v
                obs += 1; t += 0.3
            d = apply_ops(system, layer.close_trace())
            for k, v in d.items(): tot[k] = tot.get(k, 0) + v
            system.close_scene(scene); scene += 1; t += 5
    st = system.state
    aud = st.audit
    per_c = {}
    for i in range(aud.n):
        cid = aud.assign[i]
        if cid in st.nodes and cid != st.entry.id:
            per_c.setdefault(cid, []).append(truth[int(aud.obs[i])])
    owned = set()
    for cid, g in per_c.items():
        if len(g) >= 6:
            vals, cnt = np.unique(g, return_counts=True)
            if 2 * cnt.max() > len(g):
                owned.add(int(vals[cnt.argmax()]))
    bound = sum(1 for tk in list(links_of(st)) if resolve_link(st, tk) is not None)
    errs = check_structural(st, "full", system._probes(4))
    print("layer", "ON " if on else "OFF", "concepts", st.n_concepts(), "owned", len(owned), "/", n_obj,
          "bound tokens", bound, "ops", tot, "inv_errors", len(errs), "audit", aud.n,
          "identities", len(layer.ids), "links", layer.counters.get("link", 0))


for sc in (0.3, 1.5):
    print("env shift", sc)
    for on in (False, True):
        run(on, env_scale=sc)
