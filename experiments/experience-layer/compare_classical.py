"""Gelişmiş NRA ile klasik yöntemlerin aynı karelerde kıyası.

    python -I compare_classical.py                      (iki küme, iki sıra)

Girdi: CORe50 ve OpenLORIS kareleri (50 nesne; nesne-ortam çifti başına üç öğretim, üç soru karesi), düzeneğin
kendi gözünün (ResNet-50, %60 orta kesme) 2048 sayılık kayıtlı gömmeleri. ESKİ KARELER: Gelişmiş NRA'nın
eşikleri bu öğretim karelerine bakılarak seçildi; bağımsız doğrulama değildir.

Herkes aynı akışı alır: aynı sıra, üçer karelik gösterim grupları (bir nesnenin kesintisiz gösterimi).
Adsız yöntemler nesne adını GÖRMEZ; ad yalnızca puanlamada kullanılır. Adlı yöntemler (tavan) her karenin adını görür.

Puanlama (hepsi için aynı): bir küme / kimlik / kavram, öğretim karelerinin çoğunluk nesnesine eşlenir.
  nesne     : en az altı karesi olan ve çoğunluğu (>%50) tek nesne olan kümelerin ayrı nesne sayısı
  doğru %   : soru karesinin düştüğü kümenin nesnesi doğru
  yanlış %  : başka nesne
  sustu %   : yanıt yok (eşik altı ya da eşlenmemiş küme)

Eşikli klasik yöntemlerde eşik ÖTEKİ kümede (aynı sırada) en yüksek "doğru − yanlış" veren değerdir; aynı
kümede en iyisi de ayrıca yazılır (klasik yöntemin lehine üst sınır).
"""
import collections
import json
import sys
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "src"), str(ROOT / "apps" / "webcam-demo")]
import rig_real_data as rig  # noqa: E402

GRID = [round(x, 2) for x in np.arange(0.40, 0.981, 0.02)]


def unit(a):
    a = np.asarray(a, dtype=np.float64)
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)


def stream(tab, order, seed=1):
    envs, objs = sorted({e for e, _ in tab}), sorted({o for _, o in tab})
    items = [(e, o) for e in envs for o in objs]
    if order == "mixed":
        items = [items[i] for i in np.random.default_rng(seed).permutation(len(items))]
    groups = [(o, unit(tab[(e, o)][0])) for e, o in items]              # (nesne, 3 × 2048)
    Q = np.concatenate([unit(tab[k][1]) for k in sorted(tab)])
    qy = np.concatenate([[k[1]] * len(tab[k][1]) for k in sorted(tab)])
    return groups, Q, qy, len(objs)


def score(assign, labels, pred, qy, n_clusters):
    """assign: öğretim karesi → küme; pred: soru karesi → küme ya da None."""
    per = collections.defaultdict(list)
    for c, y in zip(assign, labels):
        per[c].append(y)
    maj = {c: collections.Counter(g).most_common(1)[0] for c, g in per.items()}
    owned = {o for c, (o, n) in maj.items() if len(per[c]) >= 6 and 2 * n > len(per[c])}
    r = collections.Counter("silent" if p is None or p not in maj else ("right" if maj[p][0] == y else "wrong")
                            for p, y in zip(pred, qy))
    n = len(qy)
    big = sum(1 for p, y in zip(pred, qy) if p in maj and maj[p][0] == y and len(per[p]) >= 6)
    return {"clusters": n_clusters, "objects": len(owned), "right_learned%": round(100 * big / n, 1), "right%": round(100 * r["right"] / n, 1),
            "wrong%": round(100 * r["wrong"] / n, 1), "silent%": round(100 * r["silent"] / n, 1)}


def nearest(C, Q, thr):
    S = Q @ unit(C).T
    k = S.argmax(1)
    return [int(j) if thr is None or S[i, j] >= thr else None for i, j in enumerate(k)]


# ------------------------------------------------------------------ adsız, çevrimiçi
def leader(groups, Q, qy, thr):
    """Lider-izleyici (ardışık eşikli kümeleme; ART'ın dikkat eşiğiyle aynı fikir)."""
    sums, assign, labels = [], [], []
    for o, X in groups:
        m = unit(X.mean(0))
        k = -1
        if sums:
            s = unit(np.array(sums)) @ m
            k = int(s.argmax()) if s.max() >= thr else -1
        if k < 0:
            sums.append(np.zeros_like(m)); k = len(sums) - 1
        sums[k] = sums[k] + X.sum(0)
        assign += [k] * len(X); labels += [o] * len(X)
    return score(assign, labels, nearest(np.array(sums), Q, thr), qy, len(sums))


def dp_means(groups, Q, qy, thr, passes=5):
    """DP-means (Kulis ve Jordan 2012): eşikten uzak nokta yeni küme açar; birkaç geçiş (çevrimiçi değil)."""
    M = np.array([unit(X.mean(0)) for _, X in groups])
    C = [M[0].copy()]
    z = np.zeros(len(M), dtype=int)
    for _ in range(passes):
        for i, m in enumerate(M):
            s = unit(np.array(C)) @ m
            if s.max() < thr:
                C.append(m.copy()); z[i] = len(C) - 1
            else:
                z[i] = int(s.argmax())
        keep = sorted(set(z.tolist()))
        C = [M[z == k].mean(0) for k in keep]
        z = np.array([keep.index(k) for k in z])
    assign = [int(k) for k, (_, X) in zip(z, groups) for _ in X]
    labels = [o for o, X in groups for _ in X]
    return score(assign, labels, nearest(np.array(C), Q, thr), qy, len(C))


def seq_kmeans(groups, Q, qy, K):
    """Ardışık k-ortalamalar (MacQueen 1967); küme sayısı ÖNCEDEN verilir (ayrıcalıklı bilgi). Hiç susmaz."""
    C, n, assign, labels = [], [], [], []
    for o, X in groups:
        m = unit(X.mean(0))
        if len(C) < K:
            C.append(m.copy()); n.append(0); k = len(C) - 1
        else:
            k = int((unit(np.array(C)) @ m).argmax())
        n[k] += 1
        C[k] = C[k] + (m - C[k]) / n[k]
        assign += [k] * len(X); labels += [o] * len(X)
    return score(assign, labels, nearest(np.array(C), Q, None), qy, len(C))


# ------------------------------------------------------------------ adsız, toplu (bütün veriyi birden görür)
def agglomerative(groups, Q, qy, thr=None, K=None):
    """Ortalama bağlantılı hiyerarşik kümeleme, kosinüs uzaklığı. Çevrimiçi değil: üst başvuru."""
    M = np.array([unit(X.mean(0)) for _, X in groups])
    Z = linkage(M, method="average", metric="cosine")
    z = fcluster(Z, t=K, criterion="maxclust") if K else fcluster(Z, t=1.0 - thr, criterion="distance")
    ks = sorted(set(z.tolist()))
    C = np.array([M[z == k].mean(0) for k in ks])
    assign = [ks.index(k) for k, (_, X) in zip(z, groups) for _ in X]
    labels = [o for o, X in groups for _ in X]
    return score(assign, labels, nearest(C, Q, None if K else thr), qy, len(ks))


def cobweb(tab, order, setting):
    """COBWEB/CLASSIT (depodaki uygulama, src/comparison/cobweb.py), NRA'nın gördüğü 64 sayıyla, kare kare."""
    from comparison.cobweb import Cobweb
    from eye import CALIB
    from eye_core import GozBrain
    with np.load(CALIB) as c:
        R, center, scale, cid = c["R"], c["center"], c["scale"], str(c["id"])
    b = GozBrain(64, cid)
    red = lambda v: b._scale((R @ unit(v) - center) / scale) / b.schema.resolution       # nicemlenmiş birim
    envs, objs = sorted({e for e, _ in tab}), sorted({o for _, o in tab})
    items = [(e, o) for e in envs for o in objs]
    if order == "mixed":
        items = [items[i] for i in np.random.default_rng(1).permutation(len(items))]
    tree = Cobweb(b.schema, **setting)
    mask = np.ones(64, dtype=bool)
    i = 0
    for e, o in items:
        for f in tab[(e, o)][0]:
            tree.insert(i, red(f), mask, o); i += 1
    r, n, big = collections.Counter(), 0, 0
    for (e, o) in sorted(tab):
        for f in tab[(e, o)][1]:
            d = tree.categorize(red(f), mask)
            big += int(bool(d.cats) and d.cats.most_common(1)[0][0] == o and sum(d.cats.values()) >= 6)
            r["silent" if not d.cats else ("right" if d.cats.most_common(1)[0][0] == o else "wrong")] += 1; n += 1
    leaves = [d for d in tree.nodes() if not d.children and d.cats]
    owned = {d.cats.most_common(1)[0][0] for d in leaves
             if sum(d.cats.values()) >= 6 and 2 * d.cats.most_common(1)[0][1] > sum(d.cats.values())}
    return {"clusters": len(leaves), "objects": len(owned), "right_learned%": round(100 * big / n, 1), "right%": round(100 * r["right"] / n, 1),
            "wrong%": round(100 * r["wrong"] / n, 1), "silent%": round(100 * r["silent"] / n, 1)}


# ------------------------------------------------------------------ adlı (tavan: her karenin adı verilir)
def supervised(groups, Q, qy):
    X = np.concatenate([g for _, g in groups]); y = np.concatenate([[o] * len(g) for o, g in groups])
    cls = np.array(sorted(set(y.tolist())))
    n = len(qy)
    acc = lambda p: {"clusters": len(cls), "objects": len(cls), "right_learned%": round(100 * float(np.mean(p == qy)), 1), "right%": round(100 * float(np.mean(p == qy)), 1),
                     "wrong%": round(100 * float(np.mean(p != qy)), 1), "silent%": 0.0}
    mu = np.array([X[y == c].mean(0) for c in cls])
    out = {"NCM (adlı)": acc(cls[(Q @ unit(mu).T).argmax(1)])}
    S = Q @ X.T
    out["1-NN (adlı)"] = acc(y[S.argmax(1)])
    top = np.argsort(-S, axis=1)[:, :5]
    out["5-NN (adlı)"] = acc(np.array([collections.Counter(y[t].tolist()).most_common(1)[0][0] for t in top]))
    var = np.array([X[y == c].var(0) for c in cls]) + 1e-4 * X.var(0).mean() + 1e-9      # Gauss naive Bayes, düzgün önsel
    ll = -0.5 * (((Q[:, None, :] - mu[None]) ** 2) / var[None] + np.log(var)[None]).sum(2)
    out["Gauss naive Bayes (adlı)"] = acc(cls[ll.argmax(1)])
    Xc = X - mu[np.searchsorted(cls, y)]                                               # SLDA: ortak kovaryans, küçültmeli
    cov = Xc.T @ Xc / max(len(X) - len(cls), 1)
    lam = 1e-2 * np.trace(cov) / cov.shape[0]
    P = np.linalg.solve(cov + lam * np.eye(cov.shape[0]), mu.T)                         # 2048 × sınıf
    out["SLDA (adlı)"] = acc(cls[(Q @ P - 0.5 * np.einsum("cd,dc->c", mu, P)).argmax(1)])
    return out


def nra_rows(tab, order):
    from visual_memory import VisualMemory
    VisualMemory.MARGIN, VisualMemory.MAX_OBJECTS = -1.0, 10 ** 6      # düzeneğin örnek belleği kare reddetmesin
    off = rig.run(tab, order, "off")
    on = rig.run(tab, order, "auto")
    ora = rig.run(tab, order, "oracle")
    old = lambda r: {"clusters": r["concepts"], "objects": r["owned_objects"], "right_learned%": r["q_right_learned%"], "right%": r["q_right%"],
                     "wrong%": r["q_wrong%"], "silent%": r["q_silent%"]}
    adv = lambda r: {"clusters": r["adv_identities"], "objects": r["adv_owned_objects"], "right_learned%": r["adv_q_right_learned%"], "right%": r["adv_q_right%"],
                     "wrong%": r["adv_q_wrong%"], "silent%": r["adv_q_silent%"]}
    return {"Gelişmemiş NRA": old(off), "Gelişmiş NRA": adv(on), "Gelişmiş NRA + 40 doğru yanıt": adv(ora)}


def main():
    names = ["core50", "openloris"]
    tabs = {n: rig.load(n) for n in names}
    out = {}
    sweeps = {}
    for n in names:
        for order in ("blocked", "mixed"):
            groups, Q, qy, K = stream(tabs[n], order)
            rows = nra_rows(tabs[n], order)
            sweeps[(n, order)] = {m: {t: f(groups, Q, qy, t) for t in GRID}
                                  for m, f in (("Lider-izleyici", leader), ("DP-means", dp_means),
                                               ("Hiyerarşik, eşikli (toplu)", lambda g, q, y, t: agglomerative(g, q, y, thr=t)))}
            rows[f"Ardışık k-ortalamalar (K={K} verilir)"] = seq_kmeans(groups, Q, qy, K)
            rows[f"Hiyerarşik, K={K} verilir (toplu)"] = agglomerative(groups, Q, qy, K=K)
            for tag, st in (("COBWEB/CLASSIT (dondurulmuş K1 ayarı)", {"acuity": 0.15, "cutoff": 0.01, "cut_mode": "kapat"}),
                            ("COBWEB/CLASSIT (dondurulmuş K2 ayarı)", {"acuity": 0.05, "cutoff": 0.05})):
                rows[tag] = cobweb(tabs[n], order, st)
            rows.update(supervised(groups, Q, qy))
            out[f"{n}/{order}"] = rows
            print(n, order, "done", flush=True)
    gain = lambda r: r["right_learned%"]
    for (n, order), sw in sweeps.items():
        other = [x for x in names if x != n][0]
        for m, res in sw.items():
            t_x = max(GRID, key=lambda t: gain(sweeps[(other, order)][m][t]))
            t_in = max(GRID, key=lambda t: gain(res[t]))
            out[f"{n}/{order}"][f"{m} (eşik öteki kümeden: {t_x})"] = res[t_x]
            out[f"{n}/{order}"][f"{m} (aynı kümede en iyi eşik: {t_in})"] = res[t_in]
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "compare_classical.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf8")
    for k, rows in out.items():
        print("\n" + k)
        for m, r in rows.items():
            print(f"  {m:58s} küme {r['clusters']:4d}  nesne {r['objects']:2d}  öğrenilmiş kümeyle doğru {r['right_learned%']:5.1f}  doğru {r['right%']:5.1f}  yanlış {r['wrong%']:5.1f}  sustu {r['silent%']:5.1f}")


if __name__ == "__main__":
    main()
