"""Olasılık modeli ve kanıt (Bölüm 5).

* Sürekli boyut: Normal-Inverse-Gamma önseli → Student-t öngörü.
* İkili boyut: Beta önseli → Beta-Bernoulli öngörü.
* Boyutlar koşullu bağımsızdır (açık varsayım, Bölüm 5.1).
* ``birth_prior``: doğduğu ebeveynin o andaki öngörü dağılımı, κ sözde-sayaç
  ağırlığıyla (uygulama: öngörünün konum/ölçek/olasılık değerleri κ sözde
  gözlemmiş gibi NIG/Beta hiperparametrelerine çevrilir; bkz. ``prior_from_predictive``).
"""
from __future__ import annotations

import math

import numpy as np
from scipy.special import gammaln

from .schema import FeatureSchema
from .stats import SuffStats

LOG_PI = math.log(math.pi)


def t_const(nu: np.ndarray) -> np.ndarray:
    """C(ν) = lnΓ((ν+1)/2) − lnΓ(ν/2) − ½ ln(νπ); ν'de artandır."""
    nu = np.asarray(nu, dtype=np.float64)
    return gammaln((nu + 1.0) / 2.0) - gammaln(nu / 2.0) - 0.5 * (np.log(nu) + LOG_PI)


class Prior:
    """Boyut başına hiperparametreler. ``covered`` False olan boyutta önsel o
    boyutu kapsamaz; kavram o boyutu hiç gözlemediyse arka plan kullanılır."""
    __slots__ = ("mu0", "lam0", "a0", "b0", "al0", "be0", "covered")

    def __init__(self, mu0, lam0, a0, b0, al0, be0, covered):
        self.mu0 = np.asarray(mu0, dtype=np.float64)
        self.lam0 = np.asarray(lam0, dtype=np.float64)
        self.a0 = np.asarray(a0, dtype=np.float64)
        self.b0 = np.asarray(b0, dtype=np.float64)
        self.al0 = np.asarray(al0, dtype=np.float64)
        self.be0 = np.asarray(be0, dtype=np.float64)
        self.covered = np.asarray(covered, dtype=bool)

    def copy(self) -> "Prior":
        return Prior(self.mu0.copy(), self.lam0.copy(), self.a0.copy(), self.b0.copy(),
                     self.al0.copy(), self.be0.copy(), self.covered.copy())


class Predictive:
    """Öngörü parametreleri ve önbellekli türevleri."""
    __slots__ = ("nu", "loc", "scale", "q", "cnu", "logscale", "logq", "log1mq")

    def __init__(self, nu, loc, scale, q):
        self.nu = nu
        self.loc = loc
        self.scale = scale
        self.q = q
        self.cnu = t_const(nu)
        self.logscale = np.log(scale)
        self.logq = np.log(q)
        self.log1mq = np.log1p(-q)


def background_base_prior(schema: FeatureSchema, impl) -> Prior:
    dc, db = len(schema.cont_idx), len(schema.bin_idx)
    return Prior(np.full(dc, impl.bg_mu0), np.full(dc, impl.bg_lam0), np.full(dc, impl.bg_a0),
                 np.full(dc, impl.bg_b0), np.full(db, impl.bg_alpha0), np.full(db, impl.bg_beta0),
                 np.ones(schema.D, dtype=bool))


def prior_from_predictive(pred: Predictive, kappa: float, D: int) -> Prior:
    """Doğum önseli: öngörü dağılımının κ ağırlıklı kopyası.

    Sürekli: μ0 = konum, λ0 = κ, a0 = κ/2, b0 = κ·ölçek²/2 (önselin kendi
    öngörüsü: ν = κ, konum aynı, ölçek² = ölçek²·(κ+1)/κ). İkili: Beta(κq, κ(1−q)).
    """
    return Prior(pred.loc.copy(), np.full_like(pred.loc, kappa), np.full_like(pred.loc, kappa / 2.0),
                 kappa * pred.scale ** 2 / 2.0, kappa * pred.q, kappa * (1.0 - pred.q),
                 np.ones(D, dtype=bool))


def posterior_predictive(schema: FeatureSchema, prior: Prior, stats: SuffStats,
                         bg_pred: Predictive | None = None, kappa: float | None = None) -> Predictive:
    ci, bi = schema.cont_idx, schema.bin_idx
    r = schema.resolution
    # -- sürekli boyutlar --------------------------------------------------------
    n = stats.n[ci].astype(np.float64)
    S1 = stats.s1[ci].astype(np.float64) * r
    S2 = stats.s2[ci].astype(np.float64) * (r * r)
    mu0, lam0, a0, b0 = prior.mu0, prior.lam0, prior.a0, prior.b0
    if not prior.covered.all():
        mu0, lam0, a0, b0 = mu0.copy(), lam0.copy(), a0.copy(), b0.copy()
        unc = ~prior.covered[ci]
        if np.any(unc):
            if bg_pred is None or kappa is None:
                raise ValueError("kapsanmayan boyut için arka plan öngörüsü gerekli")
            bgp = prior_from_predictive(bg_pred, kappa, schema.D)
            mu0[unc], lam0[unc], a0[unc], b0[unc] = bgp.mu0[unc], bgp.lam0[unc], bgp.a0[unc], bgp.b0[unc]
    lam_n = lam0 + n
    mu_n = (lam0 * mu0 + S1) / lam_n
    a_n = a0 + 0.5 * n
    with np.errstate(invalid="ignore", divide="ignore"):
        xbar = np.where(n > 0, S1 / np.maximum(n, 1.0), 0.0)
        ss = np.maximum(S2 - S1 * xbar, 0.0)
    b_n = b0 + 0.5 * ss + 0.5 * lam0 * n * (xbar - mu0) ** 2 / lam_n
    nu = 2.0 * a_n
    scale = np.sqrt(b_n * (lam_n + 1.0) / (a_n * lam_n))
    # -- ikili boyutlar ------------------------------------------------------------
    nb = stats.n[bi].astype(np.float64)
    ones = stats.s1[bi].astype(np.float64)
    al0, be0 = prior.al0, prior.be0
    if not prior.covered.all():
        unc_b = ~prior.covered[bi]
        if np.any(unc_b):
            bgp = prior_from_predictive(bg_pred, kappa, schema.D)
            al0, be0 = al0.copy(), be0.copy()
            al0[unc_b], be0[unc_b] = bgp.al0[unc_b], bgp.be0[unc_b]
    q = (al0 + ones) / (al0 + be0 + nb)
    return Predictive(nu, mu_n, scale, q)


class ObsView:
    """Bir gözlemin kanıt hesabında kullanılan sıkıştırılmış görünümü."""
    __slots__ = ("xc", "mc", "xb", "mb", "known")

    def __init__(self, schema: FeatureSchema, x: np.ndarray, xq: np.ndarray, mask: np.ndarray):
        ci, bi = schema.cont_idx, schema.bin_idx
        self.xc = x[ci]
        self.mc = mask[ci]
        self.xb = xq[bi].astype(bool)
        self.mb = mask[bi]
        self.known = mask


def logpdf_parts(pred: Predictive, ov: ObsView) -> tuple[np.ndarray, np.ndarray]:
    """Sürekli ve ikili boyutlar için boyut başına log p (bilinmeyen boyut = 0)."""
    z = (ov.xc - pred.loc) / pred.scale
    lc = pred.cnu - pred.logscale - 0.5 * (pred.nu + 1.0) * np.log1p(z * z / pred.nu)
    lc = np.where(ov.mc, lc, 0.0)
    lb = np.where(ov.xb, pred.logq, pred.log1mq)
    lb = np.where(ov.mb, lb, 0.0)
    return lc, lb


def logpdf(pred: Predictive, ov: ObsView) -> float:
    lc, lb = logpdf_parts(pred, ov)
    return float(lc.sum() + lb.sum())


def evidence(pred: Predictive, ov: ObsView, logp0_c: np.ndarray, logp0_b: np.ndarray) -> float:
    """E(c, x) = Σ_{k∈K_x} [log p_c(x_k) − log p_0(x_k)] (Bölüm 5.2)."""
    lc, lb = logpdf_parts(pred, ov)
    return float((lc - logp0_c).sum() + (lb - logp0_b).sum())


def background_logp(pred0: Predictive, ov: ObsView) -> tuple[np.ndarray, np.ndarray]:
    """Arka planın boyut başına log p_0(x_k) değerleri (bilinmeyen = 0)."""
    return logpdf_parts(pred0, ov)


class SeqModel:
    """Gölge değerlendirme için sıralı model: önce tahmin, sonra güncelleme
    (Bölüm 9.1, eş koşul)."""
    __slots__ = ("schema", "prior", "stats", "_pred")

    def __init__(self, schema: FeatureSchema, prior: Prior, stats: SuffStats):
        self.schema = schema
        self.prior = prior
        self.stats = stats
        self._pred = None

    @property
    def pred(self) -> Predictive:
        if self._pred is None:
            self._pred = posterior_predictive(self.schema, self.prior, self.stats)
        return self._pred

    def logpdf(self, ov: ObsView) -> float:
        return logpdf(self.pred, ov)

    def update(self, xq: np.ndarray, mask: np.ndarray) -> None:
        self.stats.add(xq, mask)
        self._pred = None


def stack_predictives(preds: list[Predictive]) -> dict:
    return {
        "nu": np.stack([p.nu for p in preds]), "loc": np.stack([p.loc for p in preds]),
        "scale": np.stack([p.scale for p in preds]), "cnu": np.stack([p.cnu for p in preds]),
        "logscale": np.stack([p.logscale for p in preds]), "logq": np.stack([p.logq for p in preds]),
        "log1mq": np.stack([p.log1mq for p in preds]),
    }


def evidence_matrix(st: dict, ov: ObsView, logp0_c: np.ndarray, logp0_b: np.ndarray) -> np.ndarray:
    """Çok kavramın kanıtı tek seferde (tam arama tabanı için). Tekil
    ``evidence`` ile aynı formül; boyut sırası ve toplama sırası aynıdır."""
    z = (ov.xc[None, :] - st["loc"]) / st["scale"]
    lc = st["cnu"] - st["logscale"] - 0.5 * (st["nu"] + 1.0) * np.log1p(z * z / st["nu"])
    lc = np.where(ov.mc[None, :], lc, 0.0)
    lb = np.where(ov.xb[None, :], st["logq"], st["log1mq"])
    lb = np.where(ov.mb[None, :], lb, 0.0)
    return (lc - logp0_c[None, :]).sum(axis=1) + (lb - logp0_b[None, :]).sum(axis=1)
