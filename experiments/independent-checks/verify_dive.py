"""Hibrit "önce dalış, sonra düzey düzey" kolunun (dive_then_level) bağımsız denetimi.

Her sorguda: kesinlik (en iyi aday, ayrı kodla hesaplanan en iyiyle aynı mı) ve ziyaret/atlama
ortalamalarının saklanan results/search_arm/test_rows_dive.json ile karşılaştırılması.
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
from nra.search_arm import FunctionalEnv, arm_recognize
from nra.selection import NO_MATCH
from nra.world import WorldConfig, make_world
from verify_envelope2 import contribs
from verify_nra import Indep

ARMS = (("box", "dive_then_level"), ("functional", "dive_then_level"))


def find_mean(arm, field):
    stack = [arm]
    while stack:
        cur = stack.pop()
        if isinstance(cur, dict):
            if field in cur:
                v = cur[field]
                return v.get("mean") if isinstance(v, dict) else v
            stack.extend(cur.values())
    return None


def run(N, seed, n_queries=300, G=128):
    t0 = time.time()
    w = make_world(WorldConfig(n_categories=N), seed=seed)
    cfg = Config(seed=seed).with_impl(verify_structural="off")
    s, _ = build_constructed(w, cfg, seed=seed + 1, extra_parents_frac=0.05)
    st = s.state
    T = cfg.params.T_recog
    recs = query_set(w, seed + 2, n_queries, novel_frac=0.1)
    ind = Indep(st)
    fenv = FunctionalEnv(st, G)
    acc = {a: {"V": 0.0, "hops": 0.0, "bad": 0} for a in ARMS}
    for rec in recs:
        obs = s.observation(rec)
        Evec = contribs(ind, obs).sum(1)
        j = int(np.argmax(Evec))
        gbest, gE = ind.ids[j], float(Evec[j])
        for a in ARMS:
            env, order = a
            r = arm_recognize(st, obs, env, order, math.inf, 1, fenv if env == "functional" else None)
            acc[a]["V"] += r.cost.V_total
            acc[a]["hops"] += r.cost.hops
            if gE >= T + 1e-9:
                if r.best != gbest:
                    acc[a]["bad"] += 1
            elif gE < T - 1e-9 and r.status != NO_MATCH:
                acc[a]["bad"] += 1
    q = len(recs)
    stored = json.load(open(os.path.join(ROOT, "results", "search_arm", "test_rows_dive.json"), encoding="utf-8"))
    row = [x for x in stored if x.get("N") == N and x.get("seed") == seed]
    out = {"N": N, "seed": seed, "queries": q, "arms": {}, "seconds": None}
    for (env, order), v in acc.items():
        name = f"{env}+{order}"
        sv = sh = None
        if row:
            for k, arm in row[0]["arms"].items():
                if k.replace(" ", "") == name:
                    sv, sh = find_mean(arm, "V_total"), find_mean(arm, "hops")
        out["arms"][name] = {"V_mine": round(v["V"] / q, 2), "V_stored": None if sv is None else round(sv, 2),
                             "hops_mine": round(v["hops"] / q, 1), "hops_stored": None if sh is None else round(sh, 1),
                             "exactness_errors": v["bad"]}
    out["seconds"] = round(time.time() - t0, 1)
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    run(int(sys.argv[1]), int(sys.argv[2]))
