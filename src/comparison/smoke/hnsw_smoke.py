"""Duman denemesi: HNSW'nin kavram kümeleri üzerinde çalıştığını ve süresini görmek için.

2. aşamanın uygulaması DEĞİLDİR. Yalnızca duman tohumlarıyla (801–803) koşar.

    python src/comparison/smoke/hnsw_smoke.py 1000 801
    python src/comparison/smoke/hnsw_smoke.py 10000 801

Algoritma: Malkov ve Yashunin (2020), Algoritma 1 (ekleme), 2 (katman araması), 4 (sezgisel
komşu seçimi; extendCandidates = false, keepPrunedConnections = true), 5 (arama).
mL = 1/ln(M), Mmax0 = 2M.

Hızlandırma: inşa uzaklıkları ve sorgu kanıtları önceden toplu hesaplanır; algoritma yalnızca
istediği değerleri okur. "Değerlendirme sayısı", algoritmanın İSTEDİĞİ farklı kavram sayısıdır
(sorgu başına her kavram en çok bir kez sayılır).
"""
from __future__ import annotations

import heapq
import math
import sys
import time

import numpy as np

from common import KOK, tohum_denetle  # noqa: F401  (sys.path ayarı)

from nra.config import Config
from nra.harness import build_constructed, query_set
from nra.ids import id_key
from nra.model import evidence_matrix, stack_predictives
from nra.recognition import Snapshot
from nra.search_arm import FunctionalEnv, arm_recognize
from nra.world import WorldConfig, make_world


class HNSW:
    def __init__(self, n: int, M: int, efc: int, D: np.ndarray, seed: int,
                 extend: bool = False, keep_pruned: bool = True):
        self.M, self.M0, self.efc = M, 2 * M, efc
        self.mL = 1.0 / math.log(M)
        self.D = D                      # D[a, b]: a tabanından b'nin uzaklığı (asimetrik olabilir)
        self.rng = np.random.default_rng(seed)
        self.links: list = [None] * n
        self.entry, self.maxl = -1, -1
        self.n_build = 0
        self.n_exp = 0                  # komşu listesi okunan düğüm sayısı ("açılan düğüm")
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
        D = self.D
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
                cands = sorted(cands + list(zip(D[base, extra].tolist(), extra)))
        R, Rn, Wd = [], [], []
        for d, e in cands:
            if len(R) >= M:
                break
            if Rn:
                self.n_build += len(Rn)
                if not (d < D[e, Rn]).all():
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
        Dq = self.D[q]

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
                    c2 = sorted(zip(self.D[e, le].tolist(), le))
                    self.links[e][lc] = [x for _, x in self._select(e, c2, mmax, lc)]
            ep = W
        if lvl > self.maxl:
            self.maxl, self.entry = lvl, q

    # -- Algoritma 5 -------------------------------------------------------------
    def search(self, dvec: np.ndarray, ef: int) -> tuple:
        """dvec[j]: sorgunun j kavramına uzaklığı (önceden hesaplı). Döner: (sıralı liste,
        istenen farklı kavram sayısı)."""
        seen = set()

        def dist(js):
            seen.update(js)
            return dvec[js].tolist()
        ep = [(dist([self.entry])[0], self.entry)]
        for lc in range(self.maxl, 0, -1):
            ep = self._search_layer(dist, ep, 1, lc)
        W = self._search_layer(dist, ep, ef, 0)
        return W, len(seen)

    def link_count(self) -> int:
        return sum(len(l) for ls in self.links for l in ls)


# ---------------------------------------------------------------------------
# İnşa uzaklıkları (kavramdan kavrama)
# ---------------------------------------------------------------------------
def gauss_params(S: dict) -> tuple:
    nu = S["nu"]
    var = S["scale"] ** 2 * nu / np.maximum(nu - 2.0, 1e-9)       # ν > 2 (κ = 4 ve üstü)
    return S["loc"], var, np.exp(S["logq"])


def kl_matrix(S: dict, chunk: int = 128) -> np.ndarray:
    """D[i, j] = KL(p_i || p_j); sürekli boyutlar moment eşlemeli Gauss, ikili boyutlar Bernoulli."""
    mu, var, q = gauss_params(S)
    N = len(mu)
    lv = np.log(var)
    lq, l1q = np.log(q), np.log1p(-q)
    D = np.empty((N, N), dtype=np.float32)
    for a in range(0, N, chunk):
        b = min(N, a + chunk)
        dm = mu[a:b, None, :] - mu[None, :, :]
        t = 0.5 * (lv[None, :, :] - lv[a:b, None, :]) + (var[a:b, None, :] + dm * dm) / (2.0 * var[None, :, :]) - 0.5
        kb = q[a:b, None, :] * (lq[a:b, None, :] - lq[None, :, :]) \
            + (1.0 - q[a:b, None, :]) * (l1q[a:b, None, :] - l1q[None, :, :])
        D[a:b] = (t.sum(axis=2) + kb.sum(axis=2)).astype(np.float32)
    return D


def l2_matrix(S: dict, bg) -> np.ndarray:
    """Ölçekli merkez vektörleri arasında kare Öklid uzaklığı."""
    mu, _, q = gauss_params(S)
    q0 = bg.q
    V = np.concatenate([(mu - bg.loc) / bg.scale, (q - q0) / np.sqrt(q0 * (1.0 - q0))], axis=1)
    g = (V * V).sum(axis=1)
    D = g[:, None] + g[None, :] - 2.0 * V @ V.T
    return np.maximum(D, 0.0).astype(np.float32), V


def main(N: int, seed: int, n_queries: int = 200) -> None:
    tohum_denetle(seed)
    t0 = time.time()
    w = make_world(WorldConfig(n_categories=N), seed=seed)
    cfg = Config(seed=seed).with_impl(verify_structural="off")
    s, _ = build_constructed(w, cfg, seed=seed + 1, extra_parents_frac=0.05)
    st = s.state
    print(f"N={N} tohum={seed} graf kuruldu: {time.time() - t0:.1f} sn; kavram {s.n_concepts()}, INDEX {len(st.indexes())}")
    concepts = sorted(st.concepts(), key=lambda c: id_key(c.id))
    ids = [c.id for c in concepts]
    S = stack_predictives([st.predictive(c) for c in concepts])
    bg = st.background.predictive(st.schema)
    recs = query_set(w, seed + 2, n_queries, novel_frac=0.1)
    obs = [s.observation(r) for r in recs]

    # Sorgu kanıtları (tam arama): her sorgu için bütün kavramların kanıtı.
    t1 = time.time()
    E = np.empty((len(obs), N))
    for i, o in enumerate(obs):
        snap = Snapshot(st, o)
        E[i] = evidence_matrix(S, snap.ov, snap.logp0_c, snap.logp0_b)
    best = E.argmax(axis=1)
    known = E.max(axis=1) >= cfg.params.T_recog
    print(f"tam arama (toplu): {time.time() - t1:.2f} sn; bilinen sorgu {int(known.sum())}/{len(obs)}")
    # NRA'nın tam aramasıyla aynı mı (ilk 20 sorgu)?
    for i in range(min(20, len(obs))):
        e = s.exhaustive(obs[i])
        assert e.best == ids[best[i]], (e.best, ids[best[i]])

    # NRA kolları (aynı sorgular)
    t2 = time.time()
    fenv = FunctionalEnv(st, 128)
    for name, env, order, batch, fe in (("NRA üretim (kutu + düzey düzey)", "box", "level", 1, None),
                                        ("NRA deney kolu (sıkı zarf + b=8)", "functional", "best_first", 8, fenv)):
        V, Vc, R, ok = [], [], [], 0
        for i, o in enumerate(obs):
            r = arm_recognize(st, o, env, order, math.inf, batch, fe)
            V.append(r.cost["V_concept"] + r.cost["V_index"])
            Vc.append(r.cost["V_concept"])
            R.append(r.records)
            ok += int((not known[i]) or r.best == ids[best[i]])
        print(f"  {name}: V_toplam {np.mean(V):.1f}, V_kavram {np.mean(Vc):.1f}, sınır hesabı {np.mean(R):.1f}, "
              f"toplam skor hesabı {np.mean(Vc) + np.mean(R):.1f}; tam aramayla aynı {ok}/{len(obs)}")
    print(f"NRA kolları: {time.time() - t2:.1f} sn")

    # İnşa uzaklıkları
    t3 = time.time()
    KL = kl_matrix(S)
    L2, V = l2_matrix(S, bg)
    print(f"uzaklık matrisleri: {time.time() - t3:.1f} sn")
    spaces = {"KL-ileri": lambda: KL, "KL-geri": lambda: KL.T.copy(), "Jeffreys": lambda: KL + KL.T,
              "L2-merkez": lambda: L2}
    efs = (1, 2, 4, 8, 16, 32, 64, 128)
    order = np.random.default_rng([seed, 505]).permutation(N)
    for name in VARYANTLAR:
        Dm = spaces[name]()
        for M in M_DEGERLERI:
            tb = time.time()
            h = HNSW(N, M, 200, Dm, seed)
            for q in order:
                h.insert(int(q))
            tbuild = time.time() - tb
            tq = time.time()
            row = []
            for ef in efs:
                ok, ev = 0, []
                h.n_exp = 0
                for i in range(len(obs)):
                    Wl, nev = h.search(-E[i], ef)
                    ev.append(nev)
                    if known[i]:
                        ok += int(Wl[0][1] == best[i])
                row.append((ef, ok / max(int(known.sum()), 1), float(np.mean(ev)), h.n_exp / len(obs)))
            print(f"  {name:10s} M={M:2d}: inşa {tbuild:5.1f} sn, inşa uzaklık hesabı {h.n_build / N:7.0f}/kavram, "
                  f"bağlantı {h.link_count() / N:5.1f}/kavram, sorgu {time.time() - tq:5.1f} sn", flush=True)
            print("     ef: Recall@1 / skor hesabı / açılan düğüm →  "
                  + "  ".join(f"{ef}: {r:.3f}/{c:.0f}/{x:.0f}" for ef, r, c, x in row), flush=True)
        del Dm
    # Vektör + yeniden sıralama: L2 grafında maskeli L2 ile ara, ilk k adayı kanıtla sırala
    h = HNSW(N, 16 if N > 100 else 8, 200, L2, seed)
    for q in order:
        h.insert(int(q))
    q0 = bg.q
    sch = st.schema
    for k in (5, 20):
        row = []
        for ef in (16, 32, 64, 128):
            ok, ev = 0, []
            for i, o in enumerate(obs):
                x = np.concatenate([(o.x[sch.cont_idx] - bg.loc) / bg.scale,
                                    (o.x[sch.bin_idx] - q0) / np.sqrt(q0 * (1.0 - q0))])
                m = np.concatenate([o.mask[sch.cont_idx], o.mask[sch.bin_idx]])
                dv = (((V - x[None, :]) ** 2) * m[None, :]).sum(axis=1)
                Wl, nev = h.search(dv, max(ef, k))
                top = [n for _, n in Wl[:k]]
                ev.append(nev + len(top))
                if known[i]:
                    ok += int(top[int(np.argmax(E[i, top]))] == best[i])
            row.append((ef, ok / max(int(known.sum()), 1), float(np.mean(ev))))
        print(f"  L2 + yeniden sıralama (k={k}): " + "  ".join(f"{ef}: {r:.3f}/{c:.0f}" for ef, r, c in row))
    print(f"toplam: {time.time() - t0:.1f} sn")


VARYANTLAR = ("KL-ileri", "KL-geri", "Jeffreys", "L2-merkez")
M_DEGERLERI = (8, 16)

if __name__ == "__main__":
    if len(sys.argv) > 3:
        VARYANTLAR = tuple(sys.argv[3].split(","))
    if len(sys.argv) > 4:
        M_DEGERLERI = tuple(int(x) for x in sys.argv[4].split(","))
    main(int(sys.argv[1]), int(sys.argv[2]))
