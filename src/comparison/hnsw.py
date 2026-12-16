"""HNSW (PROTOKOL 6.2): Malkov ve Yashunin (2020), Algoritma 1 (ekleme), 2 (katman araması),
4 (sezgisel komşu seçimi) ve 5 (arama). mL = 1/ln(M); taban katmanda en çok 2M, üst katmanlarda
M bağlantı.

Uzaklıklar önceden toplu hesaplanır; algoritma yalnızca İSTEDİĞİ değerleri okur ve sayaçlar
istenen değerleri sayar. Bu yalnızca bir hızlandırmadır: gezilen yol ve sayılar, uzaklıklar
istendikçe hesaplansaydı çıkacak olanla aynıdır.

Uzaklık asimetrik olabilir: ``d(a, b)`` "a tabanından b'nin uzaklığı"dır. Eklemede eklenen
kavram tabandır; komşu seçiminde aday tabandır (Algoritma 4, satır 11).
"""
from __future__ import annotations

import heapq
import math

import numpy as np


# ---------------------------------------------------------------------------
# Kavramdan kavrama uzaklıklar (PROTOKOL 3)
# ---------------------------------------------------------------------------
def gauss_parametreleri(S: dict) -> tuple:
    """Student-t öngörüsünün aynı ortalama ve varyanslı Gauss karşılığı; ikili boyutta olasılık."""
    nu = S["nu"]
    var = S["scale"] ** 2 * nu / np.maximum(nu - 2.0, 1e-9)        # ν > 2 (κ = 4 ve üstü)
    # Derin hiyerarşilerde olasılık kayan noktada tam 0 ya da 1'e yuvarlanabilir; KL'de 0 × ∞ çıkmasın
    # diye kurulum uzaklığında kırpılır. Arama skoru (kanıt) kırpılmaz.
    return S["loc"], var, np.clip(np.exp(S["logq"]), 1e-12, 1.0 - 1e-12)


def kl_matrisi(S: dict, chunk: int = 128, out: np.ndarray | None = None) -> np.ndarray:
    """D[i, j] = KL(p_i || p_j)."""
    mu, var, q = gauss_parametreleri(S)
    N = len(mu)
    lv = np.log(var)
    lq, l1q = np.log(q), np.log1p(-q)
    D = np.empty((N, N), dtype=np.float32) if out is None else out
    for a in range(0, N, chunk):
        b = min(N, a + chunk)
        dm = mu[a:b, None, :] - mu[None, :, :]
        t = 0.5 * (lv[None, :, :] - lv[a:b, None, :]) + (var[a:b, None, :] + dm * dm) / (2.0 * var[None, :, :]) - 0.5
        kb = (q[a:b, None, :] * (lq[a:b, None, :] - lq[None, :, :])
              + (1.0 - q[a:b, None, :]) * (l1q[a:b, None, :] - l1q[None, :, :]))
        D[a:b] = (t.sum(axis=2) + kb.sum(axis=2)).astype(np.float32)
    return D


def merkez_vektorleri(S: dict, bg) -> np.ndarray:
    """Ölçekli merkezler: sürekli boyutta (konum − arka plan konumu) / arka plan ölçeği; ikili
    boyutta (olasılık − arka plan olasılığı) / arka planın Bernoulli standart sapması."""
    mu, _, q = gauss_parametreleri(S)
    q0 = bg.q
    return np.concatenate([(mu - bg.loc) / bg.scale, (q - q0) / np.sqrt(q0 * (1.0 - q0))], axis=1)


def sorgu_vektoru(schema, obs, bg) -> tuple:
    """Sorgunun aynı ölçekteki vektörü ve maskesi (bilinmeyen boyut uzaklığa girmez)."""
    q0 = bg.q
    x = np.concatenate([(obs.x[schema.cont_idx] - bg.loc) / bg.scale,
                        (obs.x[schema.bin_idx] - q0) / np.sqrt(q0 * (1.0 - q0))])
    m = np.concatenate([obs.mask[schema.cont_idx], obs.mask[schema.bin_idx]])
    return x, m


def l2_matrisi(V: np.ndarray, out: np.ndarray | None = None) -> np.ndarray:
    g = (V * V).sum(axis=1)
    D = g[:, None] + g[None, :] - 2.0 * V @ V.T
    np.maximum(D, 0.0, out=D)
    if out is None:
        return D.astype(np.float32)
    out[:] = D
    return out


class MatrisUzayi:
    """Önceden hesaplı uzaklık matrisi üzerinde uzay. kip: 'dogrudan' d(a,b) = M[a,b];
    'devrik' d(a,b) = M[b,a]; 'toplam' d(a,b) = M[a,b] + M[b,a]."""

    def __init__(self, M: np.ndarray, kip: str = "dogrudan"):
        if kip not in ("dogrudan", "devrik", "toplam"):
            raise ValueError(kip)
        self.M, self.kip = M, kip

    def row(self, a: int) -> np.ndarray:
        if self.kip == "dogrudan":
            return self.M[a]
        if self.kip == "devrik":
            return np.ascontiguousarray(self.M[:, a])
        return self.M[a] + self.M[:, a]

    def pair(self, a: int, js) -> np.ndarray:
        if self.kip == "dogrudan":
            return self.M[a, js]
        if self.kip == "devrik":
            return self.M[js, a]
        return self.M[a, js] + self.M[js, a]


# ---------------------------------------------------------------------------
class HNSW:
    def __init__(self, n: int, M: int, efc: int, uzay, seed, extend: bool = False, keep_pruned: bool = True):
        if M < 2:
            raise ValueError("M >= 2 olmalı")
        self.n, self.M, self.M0, self.efc = n, M, 2 * M, efc
        self.mL = 1.0 / math.log(M)
        self.uzay = uzay
        self.rng = np.random.default_rng(seed)
        self.links: list = [None] * n          # links[i][katman] = komşu listesi
        self.entry, self.maxl = -1, -1
        self.n_build = 0                       # kurulumda istenen uzaklık sayısı
        self.n_exp = 0                         # komşu listesi okunan düğüm sayısı
        self.extend, self.keep_pruned = extend, keep_pruned

    # -- Algoritma 2 -------------------------------------------------------------
    def _search_layer(self, dist, eps: list, ef: int, lc: int) -> list:
        visited = {n for _, n in eps}
        cand = list(eps)
        heapq.heapify(cand)
        res = [(-d, n) for d, n in eps]
        heapq.heapify(res)
        links = self.links
        while cand:
            d, c = heapq.heappop(cand)
            if d > -res[0][0] and len(res) >= ef:
                break
            self.n_exp += 1
            nb = [e for e in links[c][lc] if e not in visited]
            if not nb:
                continue
            visited.update(nb)
            ds = dist(nb)
            for dd, e in zip(ds, nb):
                if len(res) < ef or dd < -res[0][0]:
                    heapq.heappush(cand, (dd, e))
                    heapq.heappush(res, (-dd, e))
                    if len(res) > ef:
                        heapq.heappop(res)
        return sorted((-nd, n) for nd, n in res)

    # -- Algoritma 4 -------------------------------------------------------------
    def _select(self, base: int, cands: list, M: int, lc: int) -> list:
        uz = self.uzay
        if self.extend:
            have = {e for _, e in cands}
            extra = []
            for _, e in cands:
                for a in self.links[e][lc]:
                    if a not in have and a != base:
                        have.add(a)
                        extra.append(a)
            if extra:
                self.n_build += len(extra)
                cands = sorted(cands + list(zip(uz.pair(base, extra).tolist(), extra)))
        R, Rn, Wd = [], [], []
        for d, e in cands:
            if len(R) >= M:
                break
            if Rn:
                self.n_build += len(Rn)
                if not (d < uz.pair(e, Rn)).all():
                    Wd.append((d, e))
                    continue
            R.append((d, e))
            Rn.append(e)
        if self.keep_pruned:
            for d, e in Wd:
                if len(R) >= M:
                    break
                R.append((d, e))
        return R

    # -- Algoritma 1 -------------------------------------------------------------
    def insert(self, q: int) -> None:
        lvl = int(-math.log(1.0 - self.rng.random()) * self.mL)
        self.links[q] = [[] for _ in range(lvl + 1)]
        if self.entry < 0:
            self.entry, self.maxl = q, lvl
            return
        Dq = self.uzay.row(q)

        def dist(js):
            self.n_build += len(js)
            return Dq[js].tolist()
        ep = [(dist([self.entry])[0], self.entry)]
        for lc in range(self.maxl, lvl, -1):
            ep = self._search_layer(dist, ep, 1, lc)
        for lc in range(min(self.maxl, lvl), -1, -1):
            W = self._search_layer(dist, ep, self.efc, lc)
            neigh = self._select(q, W, self.M, lc)
            self.links[q][lc] = [e for _, e in neigh]
            mmax = self.M0 if lc == 0 else self.M
            for _, e in neigh:
                le = self.links[e][lc]
                le.append(q)
                if len(le) > mmax:
                    self.n_build += len(le)
                    c2 = sorted(zip(self.uzay.pair(e, le).tolist(), le))
                    self.links[e][lc] = [x for _, x in self._select(e, c2, mmax, lc)]
            ep = W
        if lvl > self.maxl:
            self.maxl, self.entry = lvl, q

    def build(self, order) -> "HNSW":
        for q in order:
            self.insert(int(q))
        return self

    # -- Algoritma 5 -------------------------------------------------------------
    def search(self, dvec: np.ndarray, ef: int) -> tuple:
        """dvec[j]: sorgunun j kavramına uzaklığı. Döner: (uzaklığa göre sıralı [(d, j)], uzaklığı
        istenen farklı kavram sayısı, komşu listesi okunan düğüm sayısı)."""
        seen = set()
        self.n_exp = 0

        def dist(js):
            seen.update(js)
            return dvec[js].tolist()
        ep = [(dist([self.entry])[0], self.entry)]
        for lc in range(self.maxl, 0, -1):
            ep = self._search_layer(dist, ep, 1, lc)
        W = self._search_layer(dist, ep, ef, 0)
        return W, len(seen), self.n_exp

    # -- ölçüler ----------------------------------------------------------------
    def link_count(self) -> int:
        return sum(len(l) for ls in self.links for l in ls)

    def bellek(self, kopya_sayi: int = 0) -> dict:
        """Saklanan sayı: bağlantı başına 1, düğüm başına 1 (düzey); kopya tanınırsa bağlantı
        başına kopya_sayi daha (PROTOKOL 4.3, 4.4)."""
        L = self.link_count()
        return {"baglanti": L, "toplam": L + self.n, "kavram_basina": (L + self.n) / self.n,
                "kopyali_kavram_basina": (L * (1 + kopya_sayi) + self.n) / self.n,
                "en_cok_taban": max(len(ls[0]) for ls in self.links), "ust_katman": self.maxl}
