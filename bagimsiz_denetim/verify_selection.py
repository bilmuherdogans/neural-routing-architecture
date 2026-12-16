"""Bağlantı seçiminin etkisi, geliştirme dünyasında (durağan "gerçek kategori" süreci).

Aynı gerçek (referans) lift aralığındaki çiftler için şimdiki formülün kapsaması:
  tum    : önceden belirlenmiş bütün çiftler
  secili : denetim noktasında en az bir kez birlikte görülmüş çiftler (n_AB >= 1)
İkisi arasındaki fark, aynı gerçek lift için seçimin payıdır. NRA çalıştırılmaz; yalnızca üreteç.
"""
import json
import sys

import numpy as np

from verify_lift_bounds import my_cp, my_cur, truth_counts

BINS = (("0", -1.0, 0.0), ("(0, 1]", 0.0, 1.0), ("(1, 3]", 1.0, 3.0), ("(3, 10]", 3.0, 10.0), ("> 10", 10.0, 1e18))


def run(seeds=(1000, 1001, 1002, 1003)):
    acc = {}
    for seed in seeds:
        K, related, snaps, (Nf, fA, fAB) = truth_counts(seed)
        pairs = [(a, b) for a in range(K) for b in range(K) if a != b and not related(a, b)]
        for mode in ("DIRECT", "SUBTREE"):
            for cpt, (N, sA, sAB) in snaps.items():
                for a, b in pairs:
                    key = (a, b) if a < b else (b, a)
                    n_ab, n_a, n_b = sAB[mode][key], sA[mode][a], sA[mode][b]
                    r_a, r_b = fA[mode][a] - n_a, fA[mode][b] - n_b
                    if not (r_a > 0 and r_b > 0):
                        continue
                    ref = (fAB[mode][key] - n_ab) * (Nf - N) / (r_a * r_b)
                    for name, lo, hi in BINS:
                        if lo < ref <= hi:
                            break
                    for meth, fn in (("CUR", my_cur), ("CP", my_cp)):
                        cov = fn(n_ab, n_a, n_b, N) <= ref
                        d = acc.setdefault((mode, cpt, meth, name), [0, 0, 0, 0])
                        d[0] += 1
                        d[1] += int(cov)
                        if n_ab >= 1:
                            d[2] += 1
                            d[3] += int(cov)
    print(f"{'mod':<8}{'sahne':>6} {'yontem':<5} {'gercek lift':<10} | {'tum cift':>8} {'kapsama':>8} | {'secili':>7} {'kapsama':>8} | {'P(secili)':>9} {'fark':>6}")
    for mode in ("DIRECT", "SUBTREE"):
        for cpt in (200, 1000):
            for meth in ("CUR", "CP"):
                for name, _, _ in BINS:
                    d = acc.get((mode, cpt, meth, name))
                    if not d or d[0] == 0:
                        continue
                    ca = d[1] / d[0]
                    cs = d[3] / d[2] if d[2] else float("nan")
                    print(f"{mode:<8}{cpt:>6} {meth:<5} {name:<10} | {d[0]:>8} {ca:>8.3f} | {d[2]:>7} {cs:>8.3f} | {d[2] / d[0]:>9.2f} {ca - cs:>6.3f}")
    json.dump({f"{k[0]}|{k[1]}|{k[2]}|{k[3]}": v for k, v in acc.items()}, open("out_selection.json", "w"))


if __name__ == "__main__":
    run()
