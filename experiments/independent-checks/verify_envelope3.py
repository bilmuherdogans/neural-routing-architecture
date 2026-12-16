"""Arama SIRASININ payı: aynı sınırla, en iyi dal önce (best-first) aranırsa kaç ziyaret gerekir?

Tekdüze (alt ağ küçüldükçe artmayan) bir sınırda en iyi dal önce arama, sınırı son eşiğin
(max(T, E_en_iyi - s_min)) üstünde olan düğümleri ve yalnızca onları ziyaret eder; bu, o sınır
işleviyle ulaşılabilecek en az ziyarettir. Düzey düzey arama erken düzeylerde eşik düşük olduğu
için daha fazlasını açar. İkisinin farkı, sıranın payıdır.

  HULL : şimdiki kutu sınırı      F : boyut başına kahin      ORACLE : gerçek alt ağ en iyisi
"""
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
from nra.recognition import Snapshot, node_bounds
from nra.world import WorldConfig, make_world
from verify_envelope2 import contribs
from verify_nra import Indep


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
    tot = {"HULL": 0, "F": 0, "ORACLE": 0}
    depth_best = []
    for rec in recs:
        obs = s.observation(rec)
        C = contribs(ind, obs)
        Dk = C.shape[1]
        Evec = C.sum(1)
        E = dict(zip(ind.ids, Evec.tolist()))
        gE = float(Evec.max())
        thr = max(T, gE - smin) if gE >= T else T
        snap = Snapshot(st, obs)
        T0, MF, MO = {}, {}, {}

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

        def orc(u):
            if u not in MO:
                m = E.get(u, -math.inf)
                for ch in st.nodes[u].routing_table.ids:
                    m = max(m, orc(ch))
                MO[u] = m
            return MO[u]

        kinds = {"HULL": lambda h: table(h).items(),
                 "F": lambda h: ((c, float(fmax(c).sum())) for c in h.routing_table.ids),
                 "ORACLE": lambda h: ((c, orc(c)) for c in h.routing_table.ids)}
        for name, bf in kinds.items():
            visited, stack = set(), [entry]
            while stack:
                h = stack.pop()
                for c, b in bf(h):
                    if b >= thr and c not in visited:
                        visited.add(c)
                        stack.append(st.nodes[c])
            tot[name] += len(visited)
    q = len(recs)
    out = {"N": N, "seed": seed, **{f"Vbf_{k}": v / q for k, v in tot.items()}, "seconds": round(time.time() - t0, 1)}
    p = os.path.join(HERE, f"out_env2_{N}_{seed}.json")
    if os.path.exists(p):
        lv = json.load(open(p))
        out.update({"Vlevel_HULL": lv["V_HULL"], "Vlevel_F": lv["V_F"], "Vlevel_ORACLE": lv["V_ORACLE"]})
    json.dump(out, open(os.path.join(HERE, f"out_env3_{N}_{seed}.json"), "w"), indent=1)
    print(json.dumps(out))


def alpha():
    rows = {}
    for N in (100, 1000, 10000):
        for seed in (2000, 2001, 2002):
            p = os.path.join(HERE, f"out_env3_{N}_{seed}.json")
            if os.path.exists(p):
                rows[(N, seed)] = json.load(open(p))
    res = {}
    for key in ("Vlevel_HULL", "Vbf_HULL", "Vlevel_F", "Vbf_F", "Vlevel_ORACLE", "Vbf_ORACLE"):
        per = [float(np.polyfit(np.log([100, 1000, 10000]),
                                np.log([rows[(N, seed)][key] for N in (100, 1000, 10000)]), 1)[0])
               for seed in (2000, 2001, 2002) if all((N, seed) in rows for N in (100, 1000, 10000))]
        means = {N: float(np.mean([rows[(N, s_)][key] for s_ in (2000, 2001, 2002) if (N, s_) in rows]))
                 for N in (100, 1000, 10000)}
        res[key] = {"means": {str(k): round(v, 1) for k, v in means.items()},
                    "alpha": round(float(np.mean(per)), 3) if per else None}
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "alpha":
        alpha()
    else:
        run(int(sys.argv[1]), int(sys.argv[2]))
