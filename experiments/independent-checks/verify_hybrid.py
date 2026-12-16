"""Hibrit arama: düzey düzey ile en iyi dal önce arasında, tur başına en iyi k dalı açan arama.

Toplayıcı her turda, o ana kadar açılmamış bütün dallar içinden üst sınırı en yüksek k tanesini
açar; raporlar gelince S_best güncellenir. k = 1 en iyi dal önce aramadır; k = sonsuz şimdiki
düzey düzey aramayla aynıdır (denetim: ziyaret sayısı birebir aynı çıkmalı).

Ölçülenler (sorgu başına ortalama): ziyaret, tur (gecikme vekili) ve birleştirmesiz atlama.
Atlama: RECOGNIZE 1 + REPORT derinlik + tur başına her ebeveyne bir EXPAND (ebeveynin derinliği).
  HULL : şimdiki kutu sınırı      F : boyut başına olabilecek en sıkı sınır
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

KS = (1, 2, 4, 8, 16, 32, 64, math.inf)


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
    acc = {(b, k): [0, 0, 0, 0] for b in ("HULL", "F") for k in KS}     # V, tur, atlama, hata
    level_check = 0
    for rec in recs:
        obs = s.observation(rec)
        C = contribs(ind, obs)
        Dk = C.shape[1]
        Evec = C.sum(1)
        E = dict(zip(ind.ids, Evec.tolist()))
        j = int(np.argmax(Evec))
        gbest, gE = ind.ids[j], float(Evec[j])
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
        v_nra = s.recognize(obs, count_cost=False).cost.V_total
        for bname, bf in kinds.items():
            for k in KS:
                heap, visited, depth, par = [], set(), {entry.id: 0}, {}
                for c, b in bf(entry):
                    heapq.heappush(heap, (-b, id_key(c), c, entry.id))
                S, V, rounds, hops = None, 0, 0, 0
                while True:
                    thr = T if S is None else max(T, S - smin)
                    batch = []
                    while heap and len(batch) < k:
                        nb, _, u, h = heapq.heappop(heap)
                        if -nb < thr:
                            heap = []          # kalanların hepsi eşiğin altında; eşik yalnızca artar
                            break
                        if u in visited or u in par:
                            continue
                        par[u] = h
                        batch.append(u)
                    if not batch:
                        break
                    rounds += 1
                    parents = set()
                    for u in batch:
                        visited.add(u)
                        depth[u] = depth[par[u]] + 1
                        V += 1
                        hops += 1 + depth[u]
                        if par[u] != entry.id:
                            parents.add(par[u])
                        for c, b in bf(st.nodes[u]):
                            if c not in visited and c not in par:
                                heapq.heappush(heap, (-b, id_key(c), c, u))
                    hops += sum(depth[p] for p in parents)
                    for u in batch:
                        if u in E and (S is None or E[u] > S):
                            S = E[u]
                bad = int((gE >= T + 1e-9 and gbest not in visited) or
                          (gE < T - 1e-9 and S is not None and S >= T))
                a = acc[(bname, k)]
                a[0] += V; a[1] += rounds; a[2] += hops; a[3] += bad
                if bname == "HULL" and k == math.inf and V != v_nra:
                    level_check += 1
    q = len(recs)
    out = {"N": N, "seed": seed, "queries": q, "level_sync_mismatch": level_check,
           "rows": [{"bound": b, "k": ("inf" if k == math.inf else int(k)), "V": a[0] / q, "rounds": a[1] / q,
                     "hops": a[2] / q, "bad": a[3]} for (b, k), a in acc.items()],
           "seconds": round(time.time() - t0, 1)}
    json.dump(out, open(os.path.join(HERE, f"out_hybrid_{N}_{seed}.json"), "w"), indent=1)
    print(json.dumps({"N": N, "seed": seed, "level_sync_mismatch": level_check, "seconds": out["seconds"]}))


def table():
    for N in (1000, 10000):
        rows = []
        for seed in (2000, 2001, 2002):
            p = os.path.join(HERE, f"out_hybrid_{N}_{seed}.json")
            if os.path.exists(p):
                rows.append(json.load(open(p)))
        if not rows:
            continue
        print(f"\nN = {N}  ({len(rows)} tohum; hata toplamı = {sum(r['bad'] for x in rows for r in x['rows'])}; "
              f"duzey duzey denetimi uyusmazlik = {sum(x['level_sync_mismatch'] for x in rows)})")
        print(f"{'k':>4} | {'HULL ziyaret':>12} {'tur':>7} {'atlama':>8} | {'F ziyaret':>9} {'tur':>7} {'atlama':>8}")
        for k in ("1", "2", "4", "8", "16", "32", "64", "inf"):
            cells = {}
            for b in ("HULL", "F"):
                sel = [r for x in rows for r in x["rows"] if r["bound"] == b and str(r["k"]) == k]
                cells[b] = tuple(float(np.mean([r[f] for r in sel])) for f in ("V", "rounds", "hops"))
            print(f"{k:>4} | {cells['HULL'][0]:>12.1f} {cells['HULL'][1]:>7.1f} {cells['HULL'][2]:>8.0f} | "
                  f"{cells['F'][0]:>9.1f} {cells['F'][1]:>7.1f} {cells['F'][2]:>8.0f}")


if __name__ == "__main__":
    if sys.argv[1] == "table":
        table()
    else:
        run(int(sys.argv[1]), int(sys.argv[2]))
