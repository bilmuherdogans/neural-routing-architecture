"""Üç lift alt sınırının yapay 2x2 tablolarda ön karşılaştırması (durağan, bağımsız sahneler).

Yöntemler:
  CUR  : 0.1.0 hükmü (hücrelere +0.5, log-lift normal yaklaşımı, son terim (2L-1)/N', z = 1.645)
  CP   : Clopper-Pearson birleşik sınır  L- = CPlower(n_AB, n_A, 0.025) / CPupper(n_B, N, 0.025)
  BOOT : sahne düzeyinde bootstrap, %5 yüzdelik (B = 300)

Ölçülenler (tek taraflı %95 için beklenen kapsama >= 0.95):
  tum   : önceden belirlenmiş çift (bütün tablolar)
  secili: yalnızca n_AB >= 1 olan tablolar (sistemin bağlantı kurduğu çiftler)
  sik   : seçili tablolarda ortanca LCB / gerçek lift (1'e yakın = sıkı; 0'a yakın = aşırı tutucu)
  gurultulu referans: CUR için, gerçek lift yerine 19 kat uzun bağımsız örneklemden kestirilen lift
"""
import numpy as np
from scipy.stats import beta

rng = np.random.default_rng(20261116)
Z = 1.645
REPS = 20000
REPS_BOOT = 1200
B = 300


def cur(T, N):
    a, b, c, d = (T[:, i] + 0.5 for i in range(4))
    Np = a + b + c + d
    L = a * Np / ((a + b) * (a + c))
    v = 1 / a - 1 / (a + b) - 1 / (a + c) + (2 * L - 1) / Np
    return np.exp(np.log(L) - Z * np.sqrt(np.maximum(v, 0)))


def cp(T, N):
    n_ab = T[:, 0]
    n_a = T[:, 0] + T[:, 1]
    n_b = T[:, 0] + T[:, 2]
    with np.errstate(invalid="ignore"):
        lo = np.where(n_ab > 0, beta.ppf(0.025, np.maximum(n_ab, 1e-9), n_a - n_ab + 1), 0.0)
        up = np.where(n_b < N, beta.ppf(0.975, n_b + 1, np.maximum(N - n_b, 1e-9)), 1.0)
    return lo / up


def boot(T, N):
    out = np.zeros(len(T))
    for i in range(len(T)):
        D = rng.multinomial(N, T[i] / N, size=B).astype(float)
        na, nb = D[:, 0] + D[:, 1], D[:, 0] + D[:, 2]
        with np.errstate(divide="ignore", invalid="ignore"):
            lifts = np.where((na > 0) & (nb > 0), D[:, 0] * N / (na * nb), 0.0)
        out[i] = np.percentile(lifts, 5)
    return out


rows = []
for N in (200, 1000):
    for pA, pB in ((0.3, 0.3), (0.1, 0.1), (0.05, 0.05), (0.02, 0.05)):
        for lift in (1.0, 2.0, 5.0):
            pAB = lift * pA * pB
            if pAB > min(pA, pB) or 1 - pA - pB + pAB < 0:
                continue
            p = np.array([pAB, pA - pAB, pB - pAB, 1 - pA - pB + pAB])
            T = rng.multinomial(N, p, size=REPS).astype(float)
            sel = T[:, 0] >= 1
            r = {"N": N, "pA": pA, "pB": pB, "lift": lift, "E": N * pAB, "psel": float(sel.mean())}
            for name, fn, Tm in (("CUR", cur, T), ("CP", cp, T), ("BOOT", boot, T[:REPS_BOOT])):
                lcb = fn(Tm, N)
                s = Tm[:, 0] >= 1
                r[name + "_all"] = float(np.mean(lcb <= lift))
                r[name + "_sel"] = float(np.mean(lcb[s] <= lift)) if s.any() else float("nan")
                r[name + "_tight"] = float(np.median(lcb[s] / lift)) if s.any() else float("nan")
            # gürültülü referans (19 kat uzun bağımsız örneklem), yalnızca CUR, seçili tablolar
            R = rng.multinomial(19 * N, p, size=REPS).astype(float)
            ra, rb = R[:, 0] + R[:, 1], R[:, 0] + R[:, 2]
            ok = sel & (ra > 0) & (rb > 0)
            Lref = np.where(ok, R[:, 0] * (19 * N) / np.maximum(ra * rb, 1), 0.0)
            lc = cur(T, N)
            r["CUR_sel_noisyref"] = float(np.mean(lc[ok] <= Lref[ok])) if ok.any() else float("nan")
            rows.append(r)

hdr = (f"{'N':>5} {'pA':>5} {'pB':>5} {'lift':>4} {'E[nAB]':>7} {'P(sec)':>6} | "
       f"{'CUR tum':>7} {'CUR sec':>7} {'sik':>5} {'gur.ref':>7} | {'CP tum':>6} {'CP sec':>6} {'sik':>5} | "
       f"{'BT tum':>6} {'BT sec':>6} {'sik':>5}")
print(hdr)
for r in rows:
    print(f"{r['N']:>5} {r['pA']:>5} {r['pB']:>5} {r['lift']:>4} {r['E']:>7.1f} {r['psel']:>6.2f} | "
          f"{r['CUR_all']:>7.3f} {r['CUR_sel']:>7.3f} {r['CUR_tight']:>5.2f} {r['CUR_sel_noisyref']:>7.3f} | "
          f"{r['CP_all']:>6.3f} {r['CP_sel']:>6.3f} {r['CP_tight']:>5.2f} | "
          f"{r['BOOT_all']:>6.3f} {r['BOOT_sel']:>6.3f} {r['BOOT_tight']:>5.2f}")


def rng_of(key, cond=lambda r: True):
    v = np.array([r[key] for r in rows if cond(r) and not np.isnan(r[key])])
    return f"en dusuk {v.min():.3f}, ortanca {np.median(v):.3f}, en yuksek {v.max():.3f} ({len(v)} durum)"


sparse = lambda r: r["E"] < 2          # noqa: E731
dense = lambda r: r["E"] >= 10         # noqa: E731
print()
for name in ("CUR", "CP", "BOOT"):
    print(f"{name:>4} tum   : {rng_of(name + '_all')}")
    print(f"{name:>4} secili: {rng_of(name + '_sel')}")
    print(f"{name:>4} secili, seyrek (E<2): {rng_of(name + '_sel', sparse)}")
    print(f"{name:>4} secili, yogun (E>=10): {rng_of(name + '_sel', dense)}")
    print(f"{name:>4} sikilik (ortanca LCB/gercek): seyrek {rng_of(name + '_tight', sparse)}")
    print(f"{name:>4} sikilik (ortanca LCB/gercek): yogun  {rng_of(name + '_tight', dense)}")
print(f" CUR secili, gercek lifte gore      : {rng_of('CUR_sel')}")
print(f" CUR secili, gurultulu referansa gore: {rng_of('CUR_sel_noisyref')}")
print(f" CUR secili yogun, gercek / gurultulu: {rng_of('CUR_sel', dense)}  //  {rng_of('CUR_sel_noisyref', dense)}")
print(f" CUR secili seyrek, gercek / gurultulu: {rng_of('CUR_sel', sparse)}  //  {rng_of('CUR_sel_noisyref', sparse)}")
