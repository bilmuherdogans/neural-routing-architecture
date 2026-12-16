import sys, json
sys.path.insert(0, __import__("os").path.abspath(__import__("os").path.join(__import__("os").path.dirname(__file__), *[".."] * 2, "src")))
import numpy as np
from nra import Config
from nra.world import WorldConfig, make_world
from nra.harness import build_constructed, query_set, oracle_bound_visits
N=int(sys.argv[1]); seed=int(sys.argv[2])
w = make_world(WorldConfig(n_categories=N), seed=seed)
cfg = Config(seed=seed).with_impl(verify_structural="off")
s, _ = build_constructed(w, cfg, seed=seed + 1, extra_parents_frac=0.05)
recs = query_set(w, seed + 2, 150, novel_frac=0.1)
vo, vn = [], []
for r in recs:
    obs = s.observation(r)
    vo.append(oracle_bound_visits(s, obs)["V_oracle"])
    vn.append(s.recognize(obs, count_cost=False).cost.V_total)
print(json.dumps({"N": N, "seed": seed, "V_nra": float(np.mean(vn)), "V_oracle": float(np.mean(vo))}))
