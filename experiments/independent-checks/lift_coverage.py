"""11.2: lift alt güven sınırının kapsama başarısı (Monte Carlo, ön denetim).

Tek taraflı %95 sınır için beklenen: P(LCB <= gerçek lift) >= 0.95.
İki biçim karşılaştırılır: 0.1.0 hükmü (son terim (2L-1)/N') ve incelemedeki biçim (son terim 1/N').
Projenin kendi lift_lcb işlevi de aynı tablolarla çağrılır (kod = hüküm denetimi).
"""
import sys

sys.path.insert(0, __import__("os").path.abspath(__import__("os").path.join(__import__("os").path.dirname(__file__), *[".."] * 2, "src")))

import numpy as np

from nra.recall import lift_lcb

rng = np.random.default_rng(20261115)
Z = 1.645
REPS = 40000
rows = []
code_mismatch = 0
for N in (50, 200, 1000, 5000):
    for pA, pB in ((0.3, 0.3), (0.1, 0.2), (0.1, 0.1), (0.05, 0.05), (0.02, 0.05)):
        for lift in (1.0, 2.0, 5.0):
            pAB = lift * pA * pB
            if pAB > min(pA, pB) or 1 - pA - pB + pAB < 0:
                continue
            p = np.array([pAB, pA - pAB, pB - pAB, 1 - pA - pB + pAB])
            T = rng.multinomial(N, p, size=REPS).astype(float)
            a, b, c, d = (T[:, i] + 0.5 for i in range(4))
            Np = a + b + c + d
            L = a * Np / ((a + b) * (a + c))
            base = 1 / a - 1 / (a + b) - 1 / (a + c)
            v_new = base + (2 * L - 1) / Np
            v_old = base + 1 / Np
            lcb_new = np.exp(np.log(L) - Z * np.sqrt(np.maximum(v_new, 0)))
            lcb_old = np.exp(np.log(L) - Z * np.sqrt(np.maximum(v_old, 0)))
            # projenin işlevi, ilk 200 tabloda aynı sonucu veriyor mu?
            for i in range(200):
                n_ab, n_a, n_b = T[i, 0], T[i, 0] + T[i, 1], T[i, 0] + T[i, 2]
                Lc, lc, _ = lift_lcb(n_ab, n_a, n_b, N)
                if abs(Lc - L[i]) > 1e-9 * max(1, L[i]) or abs(lc - lcb_new[i]) > 1e-9 * max(1, lcb_new[i]):
                    code_mismatch += 1
            rows.append({"N": N, "pA": pA, "pB": pB, "lift": lift, "E_nAB": N * pAB,
                         "cov_new": float(np.mean(lcb_new <= lift)), "cov_old": float(np.mean(lcb_old <= lift)),
                         "neg_new": float(np.mean(v_new < 0)), "neg_old": float(np.mean(v_old < 0))})

print(f"{'N':>5} {'pA':>5} {'pB':>5} {'lift':>4} {'E[nAB]':>7} | {'kapsama 0.1.0':>13} {'kapsama 1/N':>11} | {'neg 0.1.0':>9} {'neg 1/N':>8}")
for r in rows:
    print(f"{r['N']:>5} {r['pA']:>5} {r['pB']:>5} {r['lift']:>4} {r['E_nAB']:>7.1f} | {r['cov_new']:>13.3f} {r['cov_old']:>11.3f} | "
          f"{r['neg_new']:>9.3f} {r['neg_old']:>8.3f}")
cn = np.array([r["cov_new"] for r in rows]); co = np.array([r["cov_old"] for r in rows])
print()
print(f"durum sayisi: {len(rows)}")
print(f"0.1.0 bicimi : en dusuk kapsama {cn.min():.3f}, ortanca {np.median(cn):.3f}, 0.95 altinda kalan durum {int((cn < 0.95).sum())}")
print(f"1/N' bicimi  : en dusuk kapsama {co.min():.3f}, ortanca {np.median(co):.3f}, 0.95 altinda kalan durum {int((co < 0.95).sum())}")
print(f"karekok ici negatif (en kotu durum): 0.1.0 {max(r['neg_new'] for r in rows):.3f}, 1/N' {max(r['neg_old'] for r in rows):.3f}")
print(f"proje lift_lcb ile uyusmayan tablo: {code_mismatch}")
