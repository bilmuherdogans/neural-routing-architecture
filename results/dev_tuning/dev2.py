import sys, time, json
sys.path.insert(0, __import__("os").path.abspath(__import__("os").path.join(__import__("os").path.dirname(__file__), *[".."] * 2, "src")))
import numpy as np
from collections import Counter
from nra import Config
from nra.system import System
from nra.world import WorldConfig, make_world, Stream, run_stream
from nra.harness import query_set
from nra import metrics as M
seed = int(sys.argv[1]); N = int(sys.argv[2]); n_enc = int(sys.argv[3]); name=sys.argv[4]
over = json.loads(sys.argv[5]); impl = json.loads(sys.argv[6])
cfg = Config(seed=seed).with_impl(verify_structural="off", **impl).with_params(**over)
w = make_world(WorldConfig(n_categories=N), seed=seed)
s = System(w.schema, cfg)
truth = {}
def cb(rec, res, out): truth[rec.observation_id] = rec.true_category
t = time.time()
run_stream(s, Stream(w, seed, n_enc), cb)
mp = M.concept_majority(s.state, truth)
probes = query_set(w, seed + 7, 300, novel_frac=0.0)
acc = M.true_accuracy(s, w, probes, mp); d = M.dcr(s.state, truth)
print(json.dumps({"name": name, "seed": seed, "time": round(time.time()-t,1), "concepts": s.n_concepts(),
  "DCR": round(d["DCR"],3), "dup_final": d["duplicate_concepts_final"], "cats": d["categories_with_concept"],
  "acc": round(acc["acc_best_strict"],3), "acc_len": round(acc["acc_reported_lenient"],3),
  "ops": M.structure_report(s.state)["ops"],
  "V": float(np.mean([h["V"] for h in s.history[-1000:]]))}))
