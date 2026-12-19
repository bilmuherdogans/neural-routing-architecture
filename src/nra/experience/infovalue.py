"""Bilgi değeri (ilke 5) ve soru seçimi için bilgi kazancı.

Bilgi değeri çekirdeğin sahiplik sayaçlarına DOKUNMAZ (INV-7, INV-11): yalnızca
katmanın hangi görünümü saklayacağını ve hangi soruyu soracağını belirler.
"""
from __future__ import annotations

import math

import numpy as np

from .config import ExpConfig

DUPLICATE, REINFORCE, NEW_VIEW, DIVERGENT, POOR = "duplicate", "reinforce", "new_view", "divergent", "poor"


def novelty(x: np.ndarray, views: list) -> float:
    """1 − (saklı görünümlere en yüksek kosinüs). Görünüm yoksa 1."""
    if not views:
        return 1.0
    return float(1.0 - max(float(x @ v) for v in views))


def bump(nov: float, cfg: ExpConfig) -> float:
    """f(yenilik): sürekli artmaz. nov_peak'te 1, nov_max'ta 0."""
    if nov <= 0.0:
        return 0.0
    if nov <= cfg.nov_peak:
        return nov / cfg.nov_peak
    if nov >= cfg.nov_max:
        return 0.0
    return (cfg.nov_max - nov) / (cfg.nov_max - cfg.nov_peak)


def value(nov: float, quality: float, identity_conf: float, cfg: ExpConfig) -> float:
    """I(x) = Q_kalite · Q_kimlik · f(yenilik), 0–1."""
    return float(np.clip(quality, 0, 1) * np.clip(identity_conf, 0, 1) * bump(nov, cfg))


def classify(nov: float, quality: float, identity_conf: float, cfg: ExpConfig) -> str:
    if quality < 0.3:
        return POOR
    if nov < cfg.nov_dup:
        return DUPLICATE
    if nov >= cfg.nov_max or (nov > cfg.nov_peak and identity_conf < 0.5):
        return DIVERGENT
    if nov >= cfg.nov_peak * 0.5 and identity_conf >= 0.5:
        return NEW_VIEW
    return REINFORCE


def entropy(p) -> float:
    """Bit cinsinden."""
    return float(-sum(q * math.log2(q) for q in p if q > 1e-12))


def posterior(scores: dict) -> dict:
    """Hipotez puanlarından (log) olasılıklar."""
    if not scores:
        return {}
    m = max(scores.values())
    w = {k: math.exp(min(50.0, v - m)) for k, v in scores.items()}
    z = sum(w.values())
    return {k: v / z for k, v in w.items()}


def question_gain(post: dict, yes_set: set, answer_reliability: float = 1.0) -> float:
    """IG(x) = H(ℋ) − E_y[H(ℋ | x, y)] : "aynı nesne mi?" sorusu için.

    ``yes_set``: yanıt "evet" olursa doğru kalan hipotezler. Yanıt ``r`` olasılıkla doğrudur.
    """
    if not post:
        return 0.0
    r = float(np.clip(answer_reliability, 0.5, 1.0))
    h0 = entropy(post.values())
    p_yes_true = sum(v for k, v in post.items() if k in yes_set)
    out = 0.0
    for said_yes in (True, False):
        like = {k: (r if (k in yes_set) == said_yes else 1.0 - r) for k in post}
        py = sum(post[k] * like[k] for k in post)
        if py <= 1e-12:
            continue
        out += py * entropy([post[k] * like[k] / py for k in post])
    del p_yes_true
    return max(0.0, h0 - out)
