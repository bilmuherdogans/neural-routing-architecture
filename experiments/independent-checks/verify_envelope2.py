"""Boyutları ayrı ayrı sınırlayan bir zarf en iyi durumda ne kazandırır?

  F : boyut başına kahin. U_F(u) = sum_k max_{i in T_u} [ log p_i(x_k) - log p_0(x_k) ].
      Boyutları bağımsız ele alan her güvenli zarfın (kutu, parçalı işlev, vb.) ulaşabileceği
      en sıkı sınır budur: gerçek üyelerin boyut başına en iyisi. Kutu zarfı bundan gevşektir.
  ORACLE : alt ağdaki gerçek en yüksek kanıt (boyutlar birlikte).
  HULL   : şimdiki kutu sınırı (denetim için; nra'nın gerçek ziyaret sayısıyla aynı olmalı).
F ile ORACLE arasındaki fark, "her boyutta başka bir üyenin en iyi olması" gevşekliğidir.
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
from scipy import stats as sps

from nra import Config
from nra.harness import build_constructed, query_set
from nra.ids import id_key
from nra.recognition import Snapshot, node_bounds
from nra.world import WorldConfig, make_world
from verify_nra import Indep


def contribs(ind, obs):
    x, m = obs.x, obs.mask
    xc, mc = x[ind.ci], m[ind.ci]
    xb, mb = x[ind.bi], m[ind.bi]
    lc = sps.t.logpdf(xc[None, :], df=ind.nu, loc=ind.mu, scale=ind.scale)
    lb = np.where(xb[None, :] == 1.0, np.log(ind.q), np.log1p(-ind.q))
    nu0, mu0, s0, q0 = ind.bg
    lc0 = sps.t.logpdf(xc, df=nu0, loc=mu0, scale=s0)
    lb0 = np.where(xb == 1.0, np.log(q0), np.log1p(-q0))
    return np.concatenate([np.where(mc[None, :], lc - lc0[None, :], 0.0),
                           np.where(mb[None, :], lb - lb0[None, :], 0.0)], axis=1)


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
    tot = {k: {"V": 0, "bad": 0} for k in ("HULL", "F", "ORACLE")}
    Dk = None
    for rec in recs:
        obs = s.observation(rec)
        C = contribs(ind, obs)
        Dk = C.shape[1]
        Evec = C.sum(1)
        E = dict(zip(ind.ids, Evec.tolist()))
        j = int(np.argmax(Evec))
        gbest, gE = ind.ids[j], float(Evec[j])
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

        kinds = {"HULL": lambda h: list(table(h).items()),
                 "F": lambda h: [(c, float(fmax(c).sum())) for c in h.routing_table.ids],
                 "ORACLE": lambda h: [(c, orc(c)) for c in h.routing_table.ids]}
        for name, bf in kinds.items():
            visited, S, V = set(), None, 0
            branches = bf(entry)
            while True:
                thr = T if S is None else max(T, S - smin)
                sel, sched = [], set()
                for child, b in sorted(branches, key=lambda t: (-t[1], id_key(t[0]))):
                    if b < thr or child in visited or child in sched:
                        continue
                    sel.append(child)
                    sched.add(child)
                if not sel:
                    break
                nxt = []
                for u in sel:
                    visited.add(u)
                    V += 1
                    nxt.extend(bf(st.nodes[u]))
                for u in sel:
                    if u in E and (S is None or E[u] > S):
                        S = E[u]
                branches = nxt
            if gE >= T + 1e-9:
                if gbest not in visited:
                    tot[name]["bad"] += 1
            elif gE < T - 1e-9 and S is not None and S >= T:
                tot[name]["bad"] += 1
            tot[name]["V"] += V
    q = len(recs)
    out = {"N": N, "seed": seed, "queries": q, **{f"V_{k}": v["V"] / q for k, v in tot.items()},
           **{f"bad_{k}": v["bad"] for k, v in tot.items()}, "seconds": round(time.time() - t0, 1)}
    json.dump(out, open(os.path.join(HERE, f"out_env2_{N}_{seed}.json"), "w"), indent=1)
    print(json.dumps(out))


def alpha():
    rows = {}
    for N in (100, 1000, 10000):
        for seed in (2000, 2001, 2002):
            p = os.path.join(HERE, f"out_env2_{N}_{seed}.json")
            if os.path.exists(p):
                rows[(N, seed)] = json.load(open(p))
    res = {}
    for key in ("V_HULL", "V_F", "V_ORACLE"):
        per = []
        for seed in (2000, 2001, 2002):
            if all((N, seed) in rows for N in (100, 1000, 10000)):
                per.append(float(np.polyfit(np.log([100, 1000, 10000]),
                                            np.log([rows[(N, seed)][key] for N in (100, 1000, 10000)]), 1)[0]))
        means = {N: float(np.mean([rows[(N, s_)][key] for s_ in (2000, 2001, 2002) if (N, s_) in rows]))
                 for N in (100, 1000, 10000)}
        res[key] = {"means": {str(k): round(v, 1) for k, v in means.items()},
                    "alpha": round(float(np.mean(per)), 3) if per else None,
                    "alpha_per_seed": [round(a, 3) for a in per]}
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "alpha":
        alpha()
    else:
        run(int(sys.argv[1]), int(sys.argv[2]))
