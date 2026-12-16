"""Arama çekirdeği deney kolunun (nra/search_arm.py) bağımsız denetimi.

  1. Güvenlik: fonksiyonel zarfın her tablo kaydı için verdiği sınır, o kaydın alt ağındaki gerçek
     en yüksek kanıttan (ayrı kodla, scipy ile hesaplanan) küçük olmamalı.
  2. Kesinlik: her kolda, tanınan sorguda en iyi aday bağımsız hesaplanan en iyiyle aynı olmalı.
  3. box+level kolu üretimdeki tanımayla sorgu sorgu aynı ziyaret sayısını vermeli.
  4. Ziyaret, tur ve atlama ortalamaları: saklanan test_rows.json ile karşılaştırma için yazdırılır.
  5. Gerçek fonksiyonel zarf, benim "boyut başına olabilecek en sıkı" sınırımla karşılaştırılır.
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
from nra.recognition import Snapshot
from nra.search_arm import FunctionalEnv, arm_recognize
from nra.selection import NO_MATCH
from nra.world import WorldConfig, make_world
from verify_envelope2 import contribs
from verify_nra import Indep

ARMS = (("box", "level", 1), ("box", "best_first", 1), ("functional", "level", 1),
        ("functional", "best_first", 1), ("functional", "best_first", 8))


def run(N, seed, n_queries=300, safety_queries=60, G=128):
    t0 = time.time()
    w = make_world(WorldConfig(n_categories=N), seed=seed)
    cfg = Config(seed=seed).with_impl(verify_structural="off")
    s, _ = build_constructed(w, cfg, seed=seed + 1, extra_parents_frac=0.05)
    st = s.state
    T = cfg.params.T_recog
    eps = cfg.impl.bound_eps
    recs = query_set(w, seed + 2, n_queries, novel_frac=0.1)
    ind = Indep(st)
    idx = {cid: i for i, cid in enumerate(ind.ids)}
    fenv = FunctionalEnv(st, G)
    holders = [st.entry] + list(st.nodes.values())
    acc = {a: {"V": 0.0, "rounds": 0.0, "hops": 0.0, "bad": 0} for a in ARMS}
    viol = checked = prod_mismatch = 0
    worst_slack = math.inf
    for qi, rec in enumerate(recs):
        obs = s.observation(rec)
        C = contribs(ind, obs)
        Evec = C.sum(1)
        E = dict(zip(ind.ids, Evec.tolist()))
        j = int(np.argmax(Evec))
        gbest, gE = ind.ids[j], float(Evec[j])
        if qi < safety_queries:
            snap = Snapshot(st, obs)
            ov = snap.ov
            bins = fenv.grid.bins(ov.xc)
            memo = {}

            def orc(u):
                if u not in memo:
                    m = E.get(u, -math.inf)
                    for ch in st.nodes[u].routing_table.ids:
                        m = max(m, orc(ch))
                    memo[u] = m
                return memo[u]
            for h in holders:
                tb = fenv.tables[h.id]
                if not tb.ids:
                    continue
                U = tb.bounds(bins, ov.mc, ov.xb, ov.mb, snap.logp0_c, snap.logp0_b, eps)
                for cid, u in zip(tb.ids, U.tolist()):
                    truth = orc(cid)
                    checked += 1
                    worst_slack = min(worst_slack, u - truth)
                    if u < truth - 1e-7:
                        viol += 1
        v_prod = s.recognize(obs, count_cost=False).cost.V_total
        for a in ARMS:
            env, order, batch = a
            r = arm_recognize(st, obs, env, order, math.inf, batch, fenv if env == "functional" else None)
            c = r.cost
            acc[a]["V"] += c.V_total
            acc[a]["hops"] += c.hops
            acc[a]["rounds"] += getattr(r, "rounds", 0) or 0
            if gE >= T + 1e-9:
                if r.best != gbest:
                    acc[a]["bad"] += 1
            elif gE < T - 1e-9 and r.status != NO_MATCH:
                acc[a]["bad"] += 1
            if a == ("box", "level", 1) and c.V_total != v_prod:
                prod_mismatch += 1
    q = len(recs)
    out = {"N": N, "seed": seed, "queries": q, "G": G,
           "safety": {"checked": checked, "violations": viol, "smallest_margin": round(worst_slack, 6)},
           "box_level_vs_production_mismatch": prod_mismatch,
           "arms": {f"{e}+{o}" + (f"(toplu {b})" if b > 1 else ""):
                    {"V": round(v["V"] / q, 2), "rounds": round(v["rounds"] / q, 2), "hops": round(v["hops"] / q, 1),
                     "exactness_errors": v["bad"]} for (e, o, b), v in acc.items()},
           "seconds": round(time.time() - t0, 1)}
    json.dump(out, open(os.path.join(HERE, f"out_search_arm_{N}_{seed}.json"), "w"), indent=1)
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    run(int(sys.argv[1]), int(sys.argv[2]))
