"""HNSW birim sınamaları (PROTOKOL 8.6). Tohumlar: 810–829."""
import numpy as np

from karsilastirma.hnsw import HNSW, MatrisUzayi, l2_matrisi


def _veri(seed, n, d=16, nq=100):
    rng = np.random.default_rng(seed)
    V = rng.normal(0, 1, (n, d))
    Q = rng.normal(0, 1, (nq, d))
    return V, Q


def _sorgu_uzakliklari(V, Q):
    return ((Q[:, None, :] - V[None, :, :]) ** 2).sum(axis=2)


def _kur(V, seed, M=8, efc=100, **kw):
    n = len(V)
    h = HNSW(n, M, efc, MatrisUzayi(l2_matrisi(V)), seed, **kw)
    return h.build(np.random.default_rng([seed, 505]).permutation(n))


def test_ef_kavram_sayisi_iken_tam_arama():
    V, Q = _veri(815, 300)
    h = _kur(V, 815)
    DQ = _sorgu_uzakliklari(V, Q)
    for i in range(len(Q)):
        W, nev, nexp = h.search(DQ[i], len(V))
        assert W[0][1] == int(np.argmin(DQ[i]))
        assert nev == len(V)                     # çizge bağlı: bütün kavramlara ulaşılır
        assert [d for d, _ in W] == sorted(d for d, _ in W)


def test_baglanti_sinirlari():
    V, _ = _veri(816, 500)
    for kw in ({}, {"extend": True}, {"keep_pruned": False}):
        h = _kur(V, 816, M=6, **kw)
        for i, ls in enumerate(h.links):
            for lc, l in enumerate(ls):
                assert len(l) <= (h.M0 if lc == 0 else h.M)
                assert i not in l and len(set(l)) == len(l)
                assert all(len(h.links[e]) > lc for e in l)      # komşu o katmanda var
        assert h.entry >= 0 and len(h.links[h.entry]) == h.maxl + 1


def test_ayni_tohum_ayni_dizin():
    V, _ = _veri(817, 400)
    a, b = _kur(V, 817), _kur(V, 817)
    assert a.links == b.links and a.entry == b.entry and a.n_build == b.n_build


def test_l2_dogruluk_ve_sayaclar():
    V, Q = _veri(818, 2000, nq=200)
    h = _kur(V, 818, M=16, efc=200)
    DQ = _sorgu_uzakliklari(V, Q)
    ok, ev, ex = 0, [], []
    for i in range(len(Q)):
        W, nev, nexp = h.search(DQ[i], 50)
        ok += int(W[0][1] == int(np.argmin(DQ[i])))
        ev.append(nev)
        ex.append(nexp)
        assert 50 <= nev <= len(V) and 1 <= nexp <= nev
    assert ok / len(Q) >= 0.95
    assert np.mean(ev) < 0.6 * len(V)            # tam aramadan belirgin biçimde az


def test_asimetrik_uzay_kipleri():
    rng = np.random.default_rng(819)
    Mx = rng.random((20, 20)).astype(np.float32)
    js = [3, 7, 11]
    d, t, s = MatrisUzayi(Mx), MatrisUzayi(Mx, "devrik"), MatrisUzayi(Mx, "toplam")
    assert np.allclose(d.pair(5, js), Mx[5, js]) and np.allclose(d.row(5), Mx[5])
    assert np.allclose(t.pair(5, js), Mx[js, 5]) and np.allclose(t.row(5), Mx[:, 5])
    assert np.allclose(s.pair(5, js), Mx[5, js] + Mx[js, 5]) and np.allclose(s.row(5), Mx[5] + Mx[:, 5])


def test_asimetrik_uzayla_kurulur_ve_arar():
    rng = np.random.default_rng(820)
    V, Q = _veri(820, 300)
    D = l2_matrisi(V) * (1.0 + 0.3 * rng.random((300, 300))).astype(np.float32)   # simetrik değil
    h = HNSW(300, 8, 100, MatrisUzayi(D, "devrik"), 820).build(range(300))
    DQ = _sorgu_uzakliklari(V, Q)
    W, nev, _ = h.search(DQ[0], 300)
    assert W[0][1] == int(np.argmin(DQ[0]))
