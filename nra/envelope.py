"""Zarf ve üst sınır (Bölüm 7.2).

Zarf, alt ağdaki bütün kavramların öngörü parametrelerini boyut boyut kapsayan
aralıklardır: sürekli boyutta (μ, s, ν) kutusu, ikili boyutta q aralığı.

Üst sınır (uygulama seçimi, Bölüm 17 "sup teriminin hesabı"):

* μ: x'e en yakın nokta → d = uzaklık(x, [μ_lo, μ_hi]).
* s: log t yoğunluğu s'de tek tepelidir ve tepe s = d'dedir (ν'den bağımsız);
  s* = kırp(d, s_lo, s_hi).
* ν: [ν_lo, ν_hi] geometrik parçalara bölünür. [a, b] parçasında
  C(ν) ≤ C(b) (C artandır) ve φ(ν) = ((ν+1)/2)·ln(1 + r²/ν) için iki güvenli alt
  sınırın büyüğü alınır: (i) A(a)·B(b) (A artan, B azalan, ikisi de pozitif),
  (ii) ln(1+u) ≥ u/(1+u) ile elde edilen ve ν'de tekdüze olan fonksiyonun uç
  değerlerinin küçüğü. Böylece sınır her zaman güvenlidir; parça sayısı arttıkça
  sıkılaşır.
* İkili: x=1 → ln q_hi; x=0 → ln(1 − q_lo) (kesin).
"""
from __future__ import annotations

import numpy as np

from .model import Predictive, t_const


class Envelope:
    __slots__ = ("mu_lo", "mu_hi", "s_lo", "s_hi", "nu_lo", "nu_hi", "q_lo", "q_hi")

    def __init__(self, mu_lo, mu_hi, s_lo, s_hi, nu_lo, nu_hi, q_lo, q_hi):
        self.mu_lo, self.mu_hi = mu_lo, mu_hi
        self.s_lo, self.s_hi = s_lo, s_hi
        self.nu_lo, self.nu_hi = nu_lo, nu_hi
        self.q_lo, self.q_hi = q_lo, q_hi

    @staticmethod
    def point(pred: Predictive) -> "Envelope":
        return Envelope(pred.loc.copy(), pred.loc.copy(), pred.scale.copy(), pred.scale.copy(),
                        pred.nu.copy(), pred.nu.copy(), pred.q.copy(), pred.q.copy())

    def copy(self) -> "Envelope":
        return Envelope(self.mu_lo.copy(), self.mu_hi.copy(), self.s_lo.copy(), self.s_hi.copy(),
                        self.nu_lo.copy(), self.nu_hi.copy(), self.q_lo.copy(), self.q_hi.copy())

    def hull_inplace(self, o: "Envelope") -> None:
        np.minimum(self.mu_lo, o.mu_lo, out=self.mu_lo)
        np.maximum(self.mu_hi, o.mu_hi, out=self.mu_hi)
        np.minimum(self.s_lo, o.s_lo, out=self.s_lo)
        np.maximum(self.s_hi, o.s_hi, out=self.s_hi)
        np.minimum(self.nu_lo, o.nu_lo, out=self.nu_lo)
        np.maximum(self.nu_hi, o.nu_hi, out=self.nu_hi)
        np.minimum(self.q_lo, o.q_lo, out=self.q_lo)
        np.maximum(self.q_hi, o.q_hi, out=self.q_hi)

    def contains_pred(self, p: Predictive) -> bool:
        return bool(np.all(self.mu_lo <= p.loc) and np.all(p.loc <= self.mu_hi)
                    and np.all(self.s_lo <= p.scale) and np.all(p.scale <= self.s_hi)
                    and np.all(self.nu_lo <= p.nu) and np.all(p.nu <= self.nu_hi)
                    and np.all(self.q_lo <= p.q) and np.all(p.q <= self.q_hi))

    def contains(self, o: "Envelope") -> bool:
        return bool(np.all(self.mu_lo <= o.mu_lo) and np.all(o.mu_hi <= self.mu_hi)
                    and np.all(self.s_lo <= o.s_lo) and np.all(o.s_hi <= self.s_hi)
                    and np.all(self.nu_lo <= o.nu_lo) and np.all(o.nu_hi <= self.nu_hi)
                    and np.all(self.q_lo <= o.q_lo) and np.all(o.q_hi <= self.q_hi))

    def equals(self, o: "Envelope") -> bool:
        return (np.array_equal(self.mu_lo, o.mu_lo) and np.array_equal(self.mu_hi, o.mu_hi)
                and np.array_equal(self.s_lo, o.s_lo) and np.array_equal(self.s_hi, o.s_hi)
                and np.array_equal(self.nu_lo, o.nu_lo) and np.array_equal(self.nu_hi, o.nu_hi)
                and np.array_equal(self.q_lo, o.q_lo) and np.array_equal(self.q_hi, o.q_hi))


def hull_of(envs: list[Envelope]) -> Envelope:
    h = envs[0].copy()
    for e in envs[1:]:
        h.hull_inplace(e)
    return h


class EnvTable:
    """Bir yönlendirme tablosundaki zarf kopyalarının yığılmış gösterimi; üst
    sınırlar bütün kayıtlar için tek seferde hesaplanır."""

    def __init__(self, dc: int, db: int, pieces: int):
        self.dc, self.db, self.G = dc, db, pieces
        self.ids: list[str] = []
        self.row: dict[str, int] = {}
        self.envs: dict[str, Envelope] = {}
        self._dirty = True
        self._arr = None

    def __len__(self) -> int:
        return len(self.ids)

    def __contains__(self, node_id: str) -> bool:
        return node_id in self.row

    def set(self, node_id: str, env: Envelope) -> None:
        if node_id not in self.row:
            self.row[node_id] = len(self.ids)
            self.ids.append(node_id)
        self.envs[node_id] = env.copy()
        self._dirty = True

    def remove(self, node_id: str) -> None:
        i = self.row.pop(node_id)
        last = self.ids.pop()
        if last != node_id:
            self.ids[i] = last
            self.row[last] = i
        del self.envs[node_id]
        self._dirty = True

    def get(self, node_id: str) -> Envelope:
        return self.envs[node_id]

    def items(self):
        return [(i, self.envs[i]) for i in self.ids]

    def _build(self) -> None:
        R, G = len(self.ids), self.G
        E = [self.envs[i] for i in self.ids]
        if R == 0:
            self._arr = None
            self._dirty = False
            return
        mu_lo = np.stack([e.mu_lo for e in E]); mu_hi = np.stack([e.mu_hi for e in E])
        s_lo = np.stack([e.s_lo for e in E]); s_hi = np.stack([e.s_hi for e in E])
        nu_lo = np.stack([e.nu_lo for e in E]); nu_hi = np.stack([e.nu_hi for e in E])
        q_lo = np.stack([e.q_lo for e in E]); q_hi = np.stack([e.q_hi for e in E])
        # ν parçaları: geometrik ızgara, uçlar dahil.
        t = np.linspace(0.0, 1.0, G + 1)
        ratio = nu_hi / nu_lo
        grid = nu_lo[..., None] * ratio[..., None] ** t[None, None, :]
        grid[..., 0] = nu_lo
        grid[..., -1] = nu_hi
        a = grid[..., :-1]
        b = grid[..., 1:]
        self._arr = {
            "mu_lo": mu_lo, "mu_hi": mu_hi, "s_lo": s_lo, "s_hi": s_hi,
            "a": a, "b": b, "Ca": None, "Cb": t_const(b), "Aa": 0.5 * (a + 1.0),
            "logq_hi": np.log(q_hi), "log1m_qlo": np.log1p(-q_lo),
        }
        self._dirty = False

    def bounds(self, xc, mc, xb, mb, logp0_c, logp0_b, eps: float) -> np.ndarray:
        """Her kayıt için U(x) (Bölüm 7.2)."""
        if self._dirty:
            self._build()
        if self._arr is None:
            return np.zeros(0)
        A = self._arr
        d = np.maximum(np.maximum(A["mu_lo"] - xc[None, :], xc[None, :] - A["mu_hi"]), 0.0)
        s_star = np.clip(d, A["s_lo"], A["s_hi"])
        r2 = (d / s_star) ** 2
        r2g = r2[..., None]
        b, a = A["b"], A["a"]
        lb1 = A["Aa"] * np.log1p(r2g / b)
        # ln(1+u) ≥ u/(1+u)  ⇒  φ(ν) ≥ (ν+1) r² / (2(ν + r²)), ν'de tekdüze → uçların küçüğü
        g_a = (a + 1.0) * r2g / (2.0 * (a + r2g))
        g_b = (b + 1.0) * r2g / (2.0 * (b + r2g))
        lb2 = np.minimum(g_a, g_b)
        phi_lb = np.maximum(lb1, lb2)
        sup_c = (A["Cb"] - phi_lb).max(axis=-1) - np.log(s_star)
        sup_c = np.where(mc[None, :], sup_c - logp0_c[None, :] + eps, 0.0)
        sup_b = np.where(xb[None, :], A["logq_hi"], A["log1m_qlo"])
        sup_b = np.where(mb[None, :], sup_b - logp0_b[None, :] + eps, 0.0)
        return sup_c.sum(axis=1) + sup_b.sum(axis=1)


def single_bound(env: Envelope, xc, mc, xb, mb, logp0_c, logp0_b, pieces: int, eps: float) -> float:
    t = EnvTable(len(env.mu_lo), len(env.q_lo), pieces)
    t.set("_", env)
    return float(t.bounds(xc, mc, xb, mb, logp0_c, logp0_b, eps)[0])
