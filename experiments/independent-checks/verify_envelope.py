"""Zarf sıkılığının arama maliyetine etkisi (ana oturumun bağımsız ölçümü).

Aynı düzey düzey protokol ve aynı budama kuralı, dört farklı GÜVENLİ üst sınırla çalıştırılır:
  HULL   : şimdiki sınır (alt ağın tek kutusu; nra'nın kendi tablo sınırı)
  U1     : max( E(çocuk), çocuğun tablo kayıtlarının HULL sınırları )        -> kayıt başına 1 + 8 kutu
  U2     : max( E(çocuk), torunların U1 sınırları )                          -> iki düzey
  ORACLE : alt ağdaki gerçek en yüksek kanıt (ulaşılamaz alt sınır; raporun "kahin" tanısı)
Hepsi güvenlidir: alt ağdaki hiçbir kavramın kanıtı sınırı aşamaz. Her biri için kesinlik de sınanır.

Çıktı: sorgu başına ziyaret (V) ve kutu değerlendirmesi (yerel hesap), ayrıca HULL benzetiminin
nra'nın gerçek V_total değeriyle aynı olup olmadığı.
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
from nra.graph import ConceptNode
from nra.harness import build_constructed, query_set
from nra.ids import id_key
from nra.recognition import Snapshot, node_bounds
from nra.world import WorldConfig, make_world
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
    entry = st.entry
    tot = {k: {"V": 0, "evals": 0, "bad": 0} for k in ("HULL", "U1", "U2", "ORACLE")}
    emu_mismatch = 0
    v_nra = 0
    for rec in recs:
        obs = s.observation(rec)
        Evec = ind.evidences(obs)
        E = dict(zip(ind.ids, Evec.tolist()))
        j = int(np.argmax(Evec))
        gbest, gE = ind.ids[j], float(Evec[j])
        snap = Snapshot(st, obs)
        T0, M1, MO = {}, {}, {}

        def table(node):
            if node.id not in T0:
                T0[node.id] = dict(node_bounds(st, node, snap))
            return T0[node.id]

        def e_of(cid):
            return E.get(cid, -math.inf)

        def u1(cid):
            if cid not in M1:
                t = table(st.nodes[cid])
                M1[cid] = max(e_of(cid), max(t.values())) if t else e_of(cid)
            return M1[cid]

        def u2(cid):
            b = e_of(cid)
            for g in table(st.nodes[cid]):
                b = max(b, u1(g))
            return b

        def orc(cid):
            if cid not in MO:
                m = e_of(cid)
                for ch in st.nodes[cid].routing_table.ids:
                    m = max(m, orc(ch))
                MO[cid] = m
            return MO[cid]

        def cost1(h):       # h tablosundaki her kayıt için 1 nokta + kaydın kendi tablosu
            return sum(1 + len(st.nodes[c].routing_table) for c in h.routing_table.ids)

        def cost2(h):
            return sum(1 + sum(1 + len(st.nodes[g].routing_table) for g in st.nodes[c].routing_table.ids)
                       for c in h.routing_table.ids)

        kinds = {
            "HULL": (lambda h: list(table(h).items()), lambda h: len(h.routing_table)),
            "U1": (lambda h: [(c, u1(c)) for c in h.routing_table.ids], cost1),
            "U2": (lambda h: [(c, u2(c)) for c in h.routing_table.ids], cost2),
            "ORACLE": (lambda h: [(c, orc(c)) for c in h.routing_table.ids], lambda h: 0),
        }
        for name, (bf, cf) in kinds.items():
            visited, S, V = set(), None, 0
            evals = cf(entry)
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
                    node = st.nodes[u]
                    evals += cf(node)
                    nxt.extend(bf(node))
                for u in sel:
                    if u in E and (S is None or E[u] > S):
                        S = E[u]
                branches = nxt
            # kesinlik: tanınan sorguda en iyi aday aynı; tanınmayanda kimse eşiği geçmemeli
            if gE >= T + 1e-9:
                if gbest not in visited:
                    tot[name]["bad"] += 1
            elif gE < T - 1e-9 and S is not None and S >= T:
                tot[name]["bad"] += 1
            tot[name]["V"] += V
            tot[name]["evals"] += evals
            if name == "HULL":
                r = s.recognize(obs, count_cost=False)
                v_nra += r.cost.V_total
                if r.cost.V_total != V:
                    emu_mismatch += 1
    q = len(recs)
    out = {"N": N, "seed": seed, "queries": q, "V_nra": v_nra / q, "hull_emulation_mismatch": emu_mismatch,
           **{f"V_{k}": v["V"] / q for k, v in tot.items()},
           **{f"evals_{k}": v["evals"] / q for k, v in tot.items()},
           **{f"bad_{k}": v["bad"] for k, v in tot.items()},
           "seconds": round(time.time() - t0, 1)}
    p = os.path.join(ROOT, "results", "oracle", f"oracle_{N}_{seed}.json")
    if os.path.exists(p):
        ref = json.load(open(p, encoding="utf-8"))
        out["stored_V_nra"], out["stored_V_oracle"] = ref["V_nra"], ref["V_oracle"]
    json.dump(out, open(os.path.join(HERE, f"out_env_{N}_{seed}.json"), "w"), indent=1)
    print(json.dumps(out))


def alpha():
    rows = {}
    for N in (100, 1000, 10000):
        for seed in (2000, 2001, 2002):
            p = os.path.join(HERE, f"out_env_{N}_{seed}.json")
            if os.path.exists(p):
                rows[(N, seed)] = json.load(open(p))
    res = {}
    for key in ("V_HULL", "V_U1", "V_U2", "V_ORACLE", "evals_HULL", "evals_U1", "evals_U2"):
        per = []
        for seed in (2000, 2001, 2002):
            if all((N, seed) in rows for N in (100, 1000, 10000)):
                x = np.log([100, 1000, 10000])
                y = np.log([rows[(N, seed)][key] for N in (100, 1000, 10000)])
                per.append(float(np.polyfit(x, y, 1)[0]))
        means = {N: float(np.mean([rows[(N, s_)][key] for s_ in (2000, 2001, 2002) if (N, s_) in rows]))
                 for N in (100, 1000, 10000) if any((N, s_) in rows for s_ in (2000, 2001, 2002))}
        res[key] = {"means": {str(k): round(v, 1) for k, v in means.items()},
                    "alpha": round(float(np.mean(per)), 3) if per else None,
                    "alpha_per_seed": [round(a, 3) for a in per]}
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "alpha":
        alpha()
    else:
        run(int(sys.argv[1]), int(sys.argv[2]))
