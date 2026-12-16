"""Bütçeli hedef (15.1: en az %95 Recall@1, daha düşük maliyet) en iyi dal önce aramayla tutar mı?

Her sorguda en iyi dal önce arama (öncelik: üst sınır) yürütülür ve gerçek en iyi adayın KAÇINCI
ziyarette bulunduğu kaydedilir. Bundan her bütçe için Recall@1 okunur.
  HULL : şimdiki kutu sınırı      F : boyut başına kahin sınır
"""
import heapq
import json
import math
import os
import sys
import time

ROOT = __import__("os").path.abspath(__import__("os").path.join(__import__("os").path.dirname(__file__), *[".."] * 2))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, HERE)

import numpy as np

from nra import Config
from nra.harness import build_constructed, query_set
from nra.ids import id_key
from nra.recognition import Snapshot, node_bounds
from nra.world import WorldConfig, make_world
from verify_envelope2 import contribs
from verify_nra import Indep

BUDGETS = (8, 16, 32, 64, 128, 256)


def run(N, seed, n_queries=150):
    t0 = time.time()
    w = make_world(WorldConfig(n_categories=N), seed=seed)
    cfg = Config(seed=seed).with_impl(verify_structural="off")
    s, _ = build_constructed(w, cfg, seed=seed + 1, extra_parents_frac=0.05)
    st = s.state
    T, smin = cfg.params.T_recog, cfg.params.s_min
    recs = query_set(w, seed + 2, n_queries, novel_frac=0.1)
    ind = Indep(st)
    idx = {cid: i for i, cid in enumerate(ind.ids)}
    entry = st.entry
    res = {k: {"rank": [], "V": []} for k in ("HULL", "F")}
    for rec in recs:
        obs = s.observation(rec)
        C = contribs(ind, obs)
        Dk = C.shape[1]
        Evec = C.sum(1)
        E = dict(zip(ind.ids, Evec.tolist()))
        j = int(np.argmax(Evec))
        gbest, gE = ind.ids[j], float(Evec[j])
        if gE < T:
            continue                       # Recall@1 yalnızca tanınan sorgularda tanımlı
        snap = Snapshot(st, obs)
        T0, MF = {}, {}

        def table(node):
            if node.id not in T0:
                T0[node.id] = dict(node_bounds(st, node, snap))
            return T0[node.id]

        def fmax(u):
            if u not in MF:
                v = C[idx[u]].copy() if u in idx else np.full(Dk, -math.inf)
                for ch in st.nodes[u].routing_table.ids:
                    v = np.maximum(v, fmax(ch))
                MF[u] = v
            return MF[u]

        kinds = {"HULL": lambda h: table(h).items(),
                 "F": lambda h: ((c, float(fmax(c).sum())) for c in h.routing_table.ids)}
        for name, bf in kinds.items():
            heap, seen, S, V, rank = [], set(), None, 0, None
            for c, b in bf(entry):
                heapq.heappush(heap, (-b, id_key(c), c))
            while heap:
                nb, _, u = heapq.heappop(heap)
                if u in seen:
                    continue
                thr = T if S is None else max(T, S - smin)
                if -nb < thr:
                    break
                seen.add(u)
                V += 1
                if u == gbest and rank is None:
                    rank = V
                if u in E and (S is None or E[u] > S):
                    S = E[u]
                for c, b in bf(st.nodes[u]):
                    if c not in seen:
                        heapq.heappush(heap, (-b, id_key(c), c))
            res[name]["rank"].append(rank if rank is not None else 10 ** 9)
            res[name]["V"].append(V)
    out = {"N": N, "seed": seed, "recognized_queries": len(res["HULL"]["rank"])}
    for name, d in res.items():
        r, V = np.array(d["rank"]), np.array(d["V"])
        out[name] = {"V_exact_bestfirst": float(V.mean()), "rank_median": float(np.median(r)),
                     "rank_p95": float(np.quantile(r, 0.95)),
                     "recall_at_budget": {str(b): float(np.mean(r <= b)) for b in BUDGETS},
                     "visits_at_budget": {str(b): float(np.mean(np.minimum(V, b))) for b in BUDGETS}}
    out["seconds"] = round(time.time() - t0, 1)
    json.dump(out, open(os.path.join(HERE, f"out_bf_{N}_{seed}.json"), "w"), indent=1)
    print(json.dumps(out))


if __name__ == "__main__":
    run(int(sys.argv[1]), int(sys.argv[2]))
