"""Beklenti hatası ve bağlam değişimi (ilke 8).

"Yeni aç" ile "eskisini genişlet" arasındaki önsel eğilimi iki girdi belirler:
tekrar sayısı ve bağlam değişiminin aniliği.

* Bağlam aynı, görünüm beklenenden farklı  → "yeni nesne" lehine.
* Bağlam ani değişmiş, fark orta düzeyde   → "aynı nesne, yeni görünüm" lehine
  (farkı bağlam açıklıyor olabilir); ama bu yalnızca önseldir, kanıt değildir.
* Kimlik çok kez görülmüşse beklentisi dardır; aynı hata daha çok şey söyler.

Çıktı hipotezlerin log-önselidir; tek başına karar vermez.
"""
from __future__ import annotations

import math

import numpy as np

from .config import ExpConfig


def context_change(prev_ctx, ctx, prev_session: int | None, session: int, gap_s: float, cfg: ExpConfig) -> float:
    """Cb ∈ [0, 1]. Bağlam vektörü varsa 1 − kosinüs; yoksa oturum değişimi ve süre vekildir."""
    if prev_ctx is not None and ctx is not None and len(prev_ctx) == len(ctx):
        return float(np.clip(1.0 - float(prev_ctx @ ctx), 0.0, 1.0))
    if prev_session is None:
        return 0.0
    if prev_session != session:
        return 1.0
    return float(np.clip(gap_s / max(cfg.recent_ttl_s, 1e-9), 0.0, 1.0))


def error(s1: float, typical: float, spread: float) -> float:
    """Beklenti hatası: benzerliğin kimliğin kendi geçmişine göre z-puanı (≥ 0)."""
    return float(max(0.0, (typical - s1) / max(spread, 0.05)))


def prior(err: float, cb: float, recurrences: int, cfg: ExpConfig) -> dict:
    """{'same', 'new', 'view'} için log-önsel (toplamı sıfıra ortalanır)."""
    g = cfg.surprise_gain
    sure = 1.0 - math.exp(-max(recurrences, 0) / 4.0)       # tekrar arttıkça beklenti daralır
    abrupt = 1.0 if cb >= cfg.ctx_abrupt else cb / max(cfg.ctx_abrupt, 1e-9)
    e = min(err, 4.0) / 4.0
    new = g * e * (1.0 - abrupt) * (0.5 + 0.5 * sure)
    view = g * e * abrupt * 0.5
    same = g * (1.0 - e) * (0.5 + 0.5 * abrupt)
    m = (new + view + same) / 3.0
    return {"same": same - m, "new": new - m, "view": view - m}
