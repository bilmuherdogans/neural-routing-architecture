"""Lift sınırı karşılaştırma deneyinin bağımsız denetimi (ana oturum).

  A : oturumun CP ve BOOT yardımcıları, benim ayrı uygulamamla aynı sonucu veriyor mu
  B : "gerçek kategori" satırlarını NRA'yı hiç çalıştırmadan, yalnızca dünya üretecinden yeniden kur;
      CUR ve CP için dilim sayıları saklanan JSON ile birebir aynı olmalı (BOOT yaklaşık)
  C : sıralama ölçülerinin tohumlar arası yayılımı (saklanan JSON'lardan)
  D : run_seed(tohum) yeniden koşulunca saklanan JSON ile aynı mı (tohumlu bootstrap dahil)
"""
import json
import os
import sys
import time
from collections import Counter
from itertools import combinations

ROOT = __import__("os").path.abspath(__import__("os").path.join(__import__("os").path.dirname(__file__), *[".."] * 2))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "src"))

import numpy as np
from scipy.stats import beta

from nra.world import Stream, WorldConfig, make_world

SLICES = (("0", 0, 0), ("1", 1, 1), ("2", 2, 2), ("3", 3, 3), ("4–5", 4, 5), ("6–10", 6, 10), ("≥11", 11, 10 ** 9))
Z = 1.645


def my_cur(n_ab, n_a, n_b, N):
    a, b, c, d = n_ab + 0.5, n_a - n_ab + 0.5, n_b - n_ab + 0.5, N - n_a - n_b + n_ab + 0.5
    Np = a + b + c + d
    L = a * Np / ((a + b) * (a + c))
    v = 1 / a - 1 / (a + b) - 1 / (a + c) + (2 * L - 1) / Np
    return float(np.exp(np.log(L) - Z * np.sqrt(max(v, 0.0))))


def my_cp(n_ab, n_a, n_b, N):
    lo = float(beta.ppf(0.025, n_ab, n_a - n_ab + 1)) if n_ab > 0 else 0.0
    up = float(beta.ppf(0.975, n_b + 1, N - n_b)) if n_b < N else 1.0
    return lo / up


def my_boot(n_ab, n_a, n_b, N, rng, B=1000):
    if n_ab <= 0:
        return 0.0
    p = np.array([n_ab, n_a - n_ab, n_b - n_ab, N - n_a - n_b + n_ab], float) / N
    X = rng.multinomial(N, p, size=B).astype(float)
    na, nb = X[:, 0] + X[:, 1], X[:, 0] + X[:, 2]
    with np.errstate(divide="ignore", invalid="ignore"):
        lift = np.where((na > 0) & (nb > 0), X[:, 0] * N / (na * nb), 0.0)
    return float(np.quantile(lift, 0.05))


def part_a():
    from nra import lift_bounds as LB
    rng = np.random.default_rng(7)
    worst_cp = worst_cur = 0.0
    for _ in range(4000):
        N = int(rng.integers(5, 3000))
        n_a = int(rng.integers(0, N + 1))
        n_b = int(rng.integers(0, N + 1))
        lo, hi = max(0, n_a + n_b - N), min(n_a, n_b)
        n_ab = int(rng.integers(lo, hi + 1))
        worst_cp = max(worst_cp, abs(LB.cp_lift_lcb(n_ab, n_a, n_b, N) - my_cp(n_ab, n_a, n_b, N)))
        c1, c2 = LB.cur_lift_lcb(n_ab, n_a, n_b, N), my_cur(n_ab, n_a, n_b, N)
        worst_cur = max(worst_cur, abs(c1 - c2) / max(1.0, abs(c2)))
    # BOOT: farklı RNG ile, aynı tablo için iki uygulamanın %5 yüzdeliği Monte Carlo hatası içinde mi
    diffs, zeros_ok = [], True
    for tup in ((1, 20, 30, 1000), (2, 20, 30, 1000), (3, 20, 30, 1000), (5, 40, 40, 1000), (12, 60, 80, 1000),
                (40, 150, 200, 1000), (4, 10, 12, 200), (30, 60, 70, 200)):
        theirs = np.mean([LB.boot_lift_lcb(*tup, np.random.default_rng([1, i]), B=1000) for i in range(40)])
        mine = np.mean([my_boot(*tup, np.random.default_rng([2, i]), B=1000) for i in range(40)])
        diffs.append((tup, round(float(theirs), 4), round(float(mine), 4)))
    zeros_ok = LB.boot_lift_lcb(0, 20, 30, 1000, np.random.default_rng(1)) == 0.0
    return {"cp_max_abs_diff": worst_cp, "cur_max_rel_diff": worst_cur, "boot_mean_lcb_theirs_vs_mine": diffs,
            "boot_zero_when_nab0": bool(zeros_ok)}


def truth_counts(seed, n_scenes=20000, checkpoints=(200, 1000)):
    w = make_world(WorldConfig(n_categories=100), seed=seed)
    K = w.K
    anc = {k: set(w.ancestors(k)) for k in range(K)}
    related = lambda a, b: a in anc[b] or b in anc[a]  # noqa: E731
    stream = Stream(w, seed + 5, n_scenes * 6, obs_start=10 ** 6)
    N = 0
    nA = {"DIRECT": Counter(), "SUBTREE": Counter()}
    nAB = {"DIRECT": Counter(), "SUBTREE": Counter()}
    snaps = {}
    for i, (sid, recs) in enumerate(stream.scenes()):
        if i >= n_scenes:
            break
        cats = {rec.true_category for rec in recs}
        N += 1
        for a in cats:
            nA["DIRECT"][a] += 1
        for a, b in combinations(sorted(cats), 2):
            nAB["DIRECT"][(a, b)] += 1
        U = set(cats)
        for c in cats:
            U |= anc[c]
        for a in U:
            nA["SUBTREE"][a] += 1
        for a, b in combinations(sorted(U), 2):
            if not related(a, b):
                nAB["SUBTREE"][(a, b)] += 1
        if N in checkpoints:
            snaps[N] = (N, {m: Counter(nA[m]) for m in nA}, {m: Counter(nAB[m]) for m in nAB})
    return K, related, snaps, (N, nA, nAB)


def part_b(seed):
    K, related, snaps, (Nf, fA, fAB) = truth_counts(seed)
    pairs = [(a, b) for a in range(K) for b in range(K) if a != b and not related(a, b)]
    stored = json.load(open(os.path.join(ROOT, "results", "lift_bounds", f"lift_bounds_{seed}.json"), encoding="utf-8"))
    report = {"seed": seed, "ordered_pairs_mine": len(pairs), "ordered_pairs_stored": stored["ordered_pairs"],
              "mismatches": [], "checked_cells": 0, "boot": {}}
    for mode in ("DIRECT", "SUBTREE"):
        for cpt, (N, sA, sAB) in snaps.items():
            rows = []
            rng = np.random.default_rng([seed, 99, cpt, 0 if mode == "DIRECT" else 1])
            for a, b in pairs:
                key = (a, b) if a < b else (b, a)
                n_ab, n_a, n_b = sAB[mode][key], sA[mode][a], sA[mode][b]
                r_ab = fAB[mode][key] - n_ab
                r_a, r_b, r_N = fA[mode][a] - n_a, fA[mode][b] - n_b, Nf - N
                if not (r_a > 0 and r_b > 0):
                    continue
                ref = r_ab * r_N / (r_a * r_b)
                rows.append((n_ab, ref, my_cur(n_ab, n_a, n_b, N), my_cp(n_ab, n_a, n_b, N),
                             my_boot(n_ab, n_a, n_b, N, rng)))
            A = np.array(rows, float)
            nab, ref = A[:, 0], A[:, 1]
            st = stored["results"][f"gerçek kategori|{mode}|{cpt}"]
            for sel in ("önceden", "sistem"):
                keep = np.ones(len(A), bool) if sel == "önceden" else nab >= 1
                if int(keep.sum()) != st[sel]["pairs"]:
                    report["mismatches"].append(f"{mode}|{cpt}|{sel}: çift {int(keep.sum())} != {st[sel]['pairs']}")
                for mi, m in ((2, "CUR"), (3, "CP")):
                    lcb = A[:, mi]
                    cov = lcb <= ref
                    for name, lo, hi in SLICES:
                        msk = keep & (nab >= lo) & (nab <= hi)
                        mine = (int(msk.sum()), int(cov[msk].sum()))
                        th = st[sel][m]["slices"][name]
                        report["checked_cells"] += 1
                        if mine != (th["n"], th["covered"]):
                            report["mismatches"].append(f"{mode}|{cpt}|{sel}|{m}|{name}: {mine} != {(th['n'], th['covered'])}")
                    k = keep
                    claim, null, pos = lcb > 1, ref <= 1, ref > 0
                    mine_vals = {"coverage": float(cov[k].mean()),
                                 "coverage_refpos": float(cov[k & pos].mean()),
                                 "FDR": float(null[k & claim].mean()) if (k & claim).any() else None,
                                 "tightness_median": float(np.median(lcb[k & pos] / ref[k & pos]))}
                    for f, v in mine_vals.items():
                        t = st[sel][m][f]
                        report["checked_cells"] += 1
                        if (v is None) != (t is None) or (v is not None and abs(v - t) > 1e-9):
                            report["mismatches"].append(f"{mode}|{cpt}|{sel}|{m}|{f}: {v} != {t}")
                # BOOT: farklı RNG; dilim kapsaması yaklaşık karşılaştırma
                lcb = A[:, 4]
                cov = lcb <= ref
                d = []
                for name, lo, hi in SLICES:
                    msk = keep & (nab >= lo) & (nab <= hi)
                    th = st[sel]["BOOT"]["slices"][name]
                    if th["n"]:
                        d.append(abs(cov[msk].mean() - th["covered"] / th["n"]))
                report["boot"][f"{mode}|{cpt}|{sel}"] = round(float(max(d)), 4)
    return report


def part_c():
    out = {}
    rows = [json.load(open(os.path.join(ROOT, "results", "lift_bounds", f"lift_bounds_{s}.json"), encoding="utf-8"))
            for s in (1000, 1001, 1002, 1003)]
    for key in ("NRA|DIRECT|1000", "NRA|SUBTREE|1000"):
        for m in ("CUR", "CP", "BOOT"):
            rk = [r["results"][key]["sistem"][m]["ranking"] for r in rows]
            out[f"{key}|{m}"] = {
                "overlap_at5": [round(x["overlap_at5"], 3) for x in rk],
                "related_share": [round(x["recall_related_share"], 3) for x in rk],
                "coverage": [round(r["results"][key]["sistem"][m]["coverage"], 3) for r in rows],
                "FDR": [None if r["results"][key]["sistem"][m]["FDR"] is None
                        else round(r["results"][key]["sistem"][m]["FDR"], 3) for r in rows],
                "A_count": [x["A_count"] for x in rk]}
    out["seconds_per_seed"] = [round(r["seconds"]) for r in rows]
    return out


def _diff(a, b, path="", out=None, tol=1e-9):
    out = [] if out is None else out
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if "second" in str(k):
                continue
            if k not in a or k not in b:
                out.append(f"{path}/{k}: yalniz birinde var")
                continue
            _diff(a[k], b[k], f"{path}/{k}", out, tol)
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        if not (abs(a - b) <= tol * max(1.0, abs(a), abs(b))):
            out.append(f"{path}: {a} != {b}")
    elif a != b:
        out.append(f"{path}: {a!r} != {b!r}")
    return out


def part_d(seed):
    from nra.lift_bounds import run_seed
    t0 = time.time()
    new = json.loads(json.dumps(run_seed(seed), ensure_ascii=False))
    ref = json.load(open(os.path.join(ROOT, "results", "lift_bounds", f"lift_bounds_{seed}.json"), encoding="utf-8"))
    d = _diff(ref, new)
    return {"seed": seed, "differences": len(d), "first": d[:8], "seconds": round(time.time() - t0, 1)}


if __name__ == "__main__":
    sec = sys.argv[1]
    if sec == "abc":
        res = {"A": part_a(), "B": [part_b(1000), part_b(1002)], "C": part_c()}
    else:
        res = {"D": part_d(int(sys.argv[2]))}
    print(json.dumps(res, ensure_ascii=False, indent=1))
