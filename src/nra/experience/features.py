"""Kavrama özgü ayırt edici özellik ağırlıkları (ilke 7; yerel metrik öğrenme).

Her kimlik için boyut başına: W = kendi izleri arasındaki değişim, B = en yakın
rakiplerden ayrım, R = B / (W + ε)  (Fisher ölçütünden esinlenir).

    ρ = n_eff / (n_eff + k)          w = (1 − ρ) + ρ · R~        (R~: sınırlı, ortalaması 1)

Yeni kimlik bütün boyutlara eşit davranır; doğrulanmış deneyim arttıkça ağırlıklar ayrışır.
Ağırlıklar yalnızca katmanın benzerlik hesabında (bağlama, aday bulma, soru seçimi)
kullanılır; çekirdeğin kanıt formülüne, T_tanı'ya ve budamaya girmez.
Kirli kimlikten yanlış önem öğrenmemek için yalnızca GÜVENİLİR izler sayılır.
"""
from __future__ import annotations

import numpy as np

from .config import ExpConfig


def weights(own: np.ndarray, rivals: list, bg_var: np.ndarray, cfg: ExpConfig) -> np.ndarray | None:
    """``own``: kimliğin güvenilir iz ortalamaları (n×D). ``rivals``: rakip kimlik ortalamaları.
    Yeterli kanıt yoksa None (eşit ağırlık)."""
    n = 0 if own is None else len(own)
    if n < cfg.feat_min_traces or not rivals:
        return None
    mu = own.mean(0)
    W = own.var(0) + 1e-3 * bg_var + 1e-12
    R_ = np.stack(rivals)
    d = ((R_ - mu) ** 2).sum(1)
    near = R_[np.argsort(d, kind="stable")[: cfg.feat_rivals]]
    B = ((near - mu) ** 2).mean(0)
    R = B / W
    m = float(R.mean())
    if not np.isfinite(m) or m <= 0:
        return None
    lo, hi = cfg.feat_clip
    Rt = np.clip(R / m, lo, hi)
    Rt = Rt / Rt.mean()
    rho = (n - 1) / ((n - 1) + cfg.feat_shrink_k)
    w = (1.0 - rho) + rho * Rt
    return w / w.mean()


def wcos(a: np.ndarray, b: np.ndarray, w: np.ndarray | None = None) -> float:
    """Ağırlıklı kosinüs. ``w`` None ise olağan kosinüs."""
    if w is None:
        na, nb = np.linalg.norm(a), np.linalg.norm(b)
        return float(a @ b / (na * nb)) if na > 1e-12 and nb > 1e-12 else 0.0
    aw = a * w
    na, nb = np.sqrt(aw @ a), np.sqrt((b * w) @ b)
    return float(aw @ b / (na * nb)) if na > 1e-12 and nb > 1e-12 else 0.0
