"""Hibrit arama sırası: önce tek bir dalış, sonra düzey düzey tarama.

  1. Dalış: ENTRY'den başlayıp her adımda üst sınırı en yüksek çocuğa inilir (tek yol). Bulunan en
     yüksek kanıt S_best'in başlangıç değeri olur.
  2. Tarama: şartnamedeki düzey düzey arama, ama S_best dalıştan gelen değerle başlar.
Sonuç yine kesindir (budama kuralı aynı). Ölçülen: ziyaret ve tur sayısı; düzey düzey (şimdiki) ve
en iyi dal önce aramayla karşılaştırma.  HULL: şimdiki kutu sınırı.  F: boyut başına en sıkı sınır.
"""
import json
import math
import os
import sys
import time

ROOT = __import__("os").path.abspath(__import__("os").path.join(__import__("os").path.dirname(__file__), *[".."] * 1))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

import numpy as np

from nra import Config
from nra.harness import build_constructed, query_set
from nra.ids import id_key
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
    acc = {k: {"V": 0, "rounds": 0, "bad": 0, "V_level": 0, "rounds_level": 0} for k in ("HULL", "F")}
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

        kinds = {"HULL": lambda h: list(table(h).items()),
                 "F": lambda h: [(c, float(fmax(c).sum())) for c in h.routing_table.ids]}
        for name, bf in kinds.items():
            def sweep(S0, pre):
                visited, S, V, rounds = set(pre), S0, 0, 0
                branches = bf(entry)
                while True:
                    thr = T if S is None else max(T, S - smin)
                    sel, sched, passthrough = [], set(), []
                    for child, b in sorted(branches, key=lambda t: (-t[1], id_key(t[0]))):
                        if b < thr or child in sched:
                            continue
                        sched.add(child)
                        (passthrough if child in visited else sel).append(child)
                    if not sel and not passthrough:
                        break
                    if sel:
                        rounds += 1
                    nxt = []
                    for u in sel:
                        visited.add(u)
                        V += 1
                    for u in sel + passthrough:
                        nxt.extend(bf(st.nodes[u]))
                    for u in sel:
                        if u in E and (S is None or E[u] > S):
                            S = E[u]
                    branches = nxt
                return V, rounds, visited, S

            # şimdiki: düzey düzey
            Vl, Rl, _, _ = sweep(None, ())
            # hibrit: dalış + tarama
            dive, S, node = [], None, entry
            while True:
                cand = [(c, b) for c, b in bf(node) if c not in dive]
                if not cand:
                    break
                c, b = max(cand, key=lambda t: (t[1], tuple(-x if isinstance(x, int) else 0 for x in ())))
                thr = T if S is None else max(T, S - smin)
                if b < thr:
                    break
                dive.append(c)
                if c in E and (S is None or E[c] > S):
                    S = E[c]
                node = st.nodes[c]
            Vs, Rs, visited, Sfin = sweep(S, dive)
            V, rounds = len(dive) + Vs, len(dive) + Rs
            if gE >= T + 1e-9:
                if gbest not in visited:
                    acc[name]["bad"] += 1
            elif gE < T - 1e-9 and Sfin is not None and Sfin >= T:
                acc[name]["bad"] += 1
            acc[name]["V"] += V
            acc[name]["rounds"] += rounds
            acc[name]["V_level"] += Vl
            acc[name]["rounds_level"] += Rl
    q = len(recs)
    out = {"N": N, "seed": seed}
    for name, d in acc.items():
        out[name] = {"V_level": d["V_level"] / q, "rounds_level": d["rounds_level"] / q,
                     "V_hybrid": d["V"] / q, "rounds_hybrid": d["rounds"] / q, "bad": d["bad"]}
    p = os.path.join(os.path.dirname(HERE), "bagimsiz_denetim", f"out_env3_{N}_{seed}.json")
    out["seconds"] = round(time.time() - t0, 1)
    json.dump(out, open(os.path.join(HERE, f"out_hybrid_{N}_{seed}.json"), "w"), indent=1)
    print(json.dumps(out))


if __name__ == "__main__":
    run(int(sys.argv[1]), int(sys.argv[2]))
