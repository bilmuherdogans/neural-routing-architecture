"""COBWEB/CLASSIT birim sınamaları (PROTOKOL 8.6). Tohumlar: 810–829."""
import math

import numpy as np

from karsilastirma.cobweb import NORMAL, Cobweb, dcr, yansiz_std
from nra.schema import FeatureSchema


def _kume_verisi(seed, n_per=40, dc=8, db=8, sigma=0.3, spread=6.0):
    rng = np.random.default_rng(seed)
    sch = FeatureSchema.make(dc, db)
    mus = rng.normal(0, spread, (3, dc))
    pb = np.array([[0.05] * db, [0.95] * db, [0.05, 0.95] * (db // 2)])
    rows = []
    for k in range(3):
        for _ in range(n_per):
            xc = np.round(rng.normal(mus[k], sigma) / sch.resolution) * sch.resolution
            xb = (rng.random(db) < pb[k]).astype(float)
            x = np.concatenate([xc, xb])
            m = np.ones(dc + db, dtype=bool)
            rows.append((sch.quantize(x, m).astype(np.float64), m, k))
    order = rng.permutation(len(rows))
    return sch, [rows[i] for i in order]


def _kur(sch, rows, **kw):
    t = Cobweb(sch, **kw)
    for i, (xq, m, k) in enumerate(rows):
        t.insert(i, xq, m, k)
    return t


def test_iyi_ayrisan_kumeler_bulunur():
    sch, rows = _kume_verisi(810)
    t = _kur(sch, rows)
    nodes = t.nodes()
    for k in range(3):
        # Her küme için: o kümenin bütün örneklerini içeren ve yalnızca onları içeren bir düğüm var.
        assert any(d.cats.get(k, 0) == 40 and d.count == 40 for d in nodes), f"küme {k} saf bir düğümde toplanmadı"


def test_classit_dikdortgen_ornegi():
    """CLASSIT makalesindeki örnek: küçük (12,5 × 6,5), orta (30 × 14) ve büyük (41 × 35)
    dikdörtgenler; doku özelliği 5–40 arasında, sınıftan bağımsız. acuity = 1 (kırpma), ölçekleme yok."""
    rng = np.random.default_rng(811)
    sch = FeatureSchema.make(3, 0)
    cls = [(12.5, 6.5), (30.0, 14.0), (41.0, 35.0)]
    rows = []
    for k, (h, w) in enumerate(cls):
        for _ in range(30):
            x = np.array([rng.normal(h, 1.0), rng.normal(w, 1.0), rng.uniform(5, 40)])
            x = np.round(x / sch.resolution) * sch.resolution
            m = np.ones(3, dtype=bool)
            rows.append((sch.quantize(x, m).astype(np.float64), m, k))
    order = rng.permutation(len(rows))
    t = _kur(sch, [rows[i] for i in order], acuity=1.0, acu_mode="kirpma", scaling=None, cutoff=0.0)
    for k in range(3):
        assert any(d.cats.get(k, 0) == 30 and d.count == 30 for d in t.nodes())


def test_istatistik_degismezi():
    sch, rows = _kume_verisi(812)
    for kw in ({}, {"cutoff": 0.02, "acuity": 0.1}, {"cutoff": 0.02, "acuity": 0.1, "cut_mode": "kapat"}):
        t = _kur(sch, rows, **kw)
        xq = {i: r[0] for i, r in enumerate(rows)}
        seen = []
        for d in t.nodes():
            cnt = sum(c.count for c in d.children) + len(d.owned)
            assert d.count == cnt
            s1 = sum((c.s1 for c in d.children), np.zeros(sch.D)) + sum((xq[o] for o in d.owned), np.zeros(sch.D))
            assert np.array_equal(d.s1, s1)
            seen.extend(d.owned)
            for c in d.children:
                assert c.parent is d
        assert sorted(seen) == list(range(len(rows)))        # her karşılaşmanın tek sahibi var
        assert t.root.count == len(rows)


def test_ayni_sira_ayni_agac():
    sch, rows = _kume_verisi(813)

    def imza(t):
        return sorted((d.id, d.count, tuple(sorted(c.id for c in d.children))) for d in t.nodes())
    assert imza(_kur(sch, rows, cutoff=0.01, acuity=0.1)) == imza(_kur(sch, rows, cutoff=0.01, acuity=0.1))


def test_kategori_yarari_elle():
    """Elle hesap: iki sürekli, bir ikili boyut; iki çocuk."""
    sch = FeatureSchema.make(2, 1)
    A = [(0.0, 0.0, 1), (1.0, 0.0, 1), (2.0, 0.0, 1)]
    B = [(10.0, 4.0, 0), (12.0, 8.0, 0)]
    t = Cobweb(sch, acuity=0.25, acu_mode="karesel", scaling=None)
    from karsilastirma.cobweb import Dugum

    def dugum(items, nid):
        d = Dugum(nid, 3)
        for it in items:
            x = np.array(it, dtype=float)
            xq = sch.quantize(x, np.ones(3, dtype=bool)).astype(np.float64)
            d.add(np.ones(3), xq, xq * xq, None)
        return d
    a, b, p = dugum(A, 1), dugum(B, 2), dugum(A + B, 0)
    p.children = [a, b]

    def std_unb(v):
        n = len(v)
        if n < 2:
            return 0.0
        c4 = math.sqrt(2.0 / (n - 1)) * math.gamma(n / 2.0) / math.gamma((n - 1) / 2.0)
        return float(np.std(v, ddof=1)) / c4

    def ecg(items):
        tot = 0.0
        for k in (0, 1):
            sd = math.sqrt(std_unb([it[k] for it in items]) ** 2 + 0.25 ** 2)
            tot += NORMAL / sd
        p1 = sum(it[2] for it in items) / len(items)
        tot += p1 * p1 + (1 - p1) * (1 - p1)
        return tot / 3.0
    beklenen = ((3 / 5) * ecg(A) + (2 / 5) * ecg(B) - ecg(A + B)) / 2.0
    assert abs(t.category_utility(p) - beklenen) < 1e-12


def test_yansiz_std_c4():
    v = np.array([1.0, 2.0, 4.0, 7.0])
    n = np.array([4.0])
    got = yansiz_std(n, np.array([v.sum()]), np.array([(v * v).sum()]))[0]
    c4 = math.sqrt(2.0 / 3.0) * math.gamma(2.0) / math.gamma(1.5)
    assert abs(got - np.std(v, ddof=1) / c4) < 1e-12
    assert yansiz_std(np.array([1.0]), np.array([3.0]), np.array([9.0]))[0] == 0.0


def test_cutoff_agaci_kucultur_ve_sifirda_her_ornek_yaprak():
    sch, rows = _kume_verisi(814)
    t0 = _kur(sch, rows, cutoff=0.0, acuity=0.1)
    yaprak = [d for d in t0.nodes() if not d.children]
    assert sum(len(d.owned) for d in yaprak) == len(rows)          # cutoff = 0: iç düğümde karşılaşma durmaz
    assert all(len(d.owned) == d.count for d in yaprak)
    t1 = _kur(sch, rows, cutoff=0.05, acuity=0.1)
    assert t1.ozet()["dugum"] < t0.ozet()["dugum"]
    t2 = _kur(sch, rows, cutoff=0.05, acuity=0.1, cut_mode="kapat")
    assert t2.ozet()["dugum"] <= t1.ozet()["dugum"]


def test_eksik_ozellik_sifir_sayilmaz():
    sch = FeatureSchema.make(2, 2)
    t = Cobweb(sch)
    x = np.array([1.0, 2.0, 1.0, 0.0])
    m = np.array([True, False, True, False])
    t.insert(0, sch.quantize(x, m).astype(np.float64), m, None)
    assert t.root.n.tolist() == [1.0, 0.0, 1.0, 0.0]
    assert t.root.s1[1] == 0.0 and t.root.s1[3] == 0.0


def test_dcr_tanimi():
    assert dcr([(1, "a"), (2, "b"), (3, "a"), (4, "a")]) == {"births": 4, "unnecessary_at_birth": 2, "DCR": 0.5}
