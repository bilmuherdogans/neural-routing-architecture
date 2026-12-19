"""Öğrenme stratejisi seçimi (ilke 11).

Altı eylem; her biri yalnızca kendi geçerlilik koşulu sağlanınca seçilebilir.
Her (bağlam kovası, eylem) için Beta dağılımıyla doğrulanmış başarı tutulur:

    V(a, c) = P̂(başarı | a, c) − λ₁·bellek − λ₂·hata − λ₃·kullanıcı

Keşif yoktur: seçim belirlenimcidir. Alternatifler gerçek bellekte değil, hipotez
kümelerinde (gölgede) sınanır. ``frozen`` iken sayaçlar değişmez (kontrol kolu).
"""
from __future__ import annotations

from dataclasses import dataclass

from .config import ExpConfig
from .reliability import ReliabilityMemory

A_LINK, A_NEW, A_VIEW, A_ASK, A_WAIT, A_HYP = "link", "new", "view", "ask", "wait", "hypothesize"
ACTIONS = (A_LINK, A_NEW, A_VIEW, A_ASK, A_WAIT, A_HYP)
# (bellek, hata riski, kullanıcı) birim maliyetleri
COSTS = {A_LINK: (0.0, 1.0, 0.0), A_NEW: (1.0, 0.3, 0.0), A_VIEW: (1.0, 0.6, 0.0),
         A_ASK: (1.0, 0.0, 1.0), A_WAIT: (0.0, 0.1, 0.0), A_HYP: (2.0, 0.1, 0.0)}


@dataclass
class Context:
    s1: float = 0.0          # en güçlü benzerlik
    ds: float = 0.0          # ilk iki aday arasındaki fark
    ct: float = 0.0          # süreklilik güveni
    cb: float = 0.0          # bağlam değişimi
    n: int = 0               # hedef kimliğin bağımsız iz sayısı
    r: float = 0.5           # geçmiş güvenilirlik
    u: float = 1.0           # belirsizlik
    q: int = 0               # kalan soru bütçesi
    same_session: bool = False
    has_target: bool = False
    trusted_same: bool = False
    ig: float = 0.0          # sorunun beklenen bilgi kazancı (bit)
    hyp_free: bool = True

    def bucket(self, cfg: ExpConfig) -> tuple:
        return (0 if self.s1 < cfg.link_floor else 1 if self.s1 < cfg.link_high else 2,
                int(self.ds >= cfg.margin_ref * 0.5),
                int(self.cb >= cfg.ctx_abrupt),
                0 if self.n <= 1 else 1 if self.n <= 4 else 2,
                int(self.same_session))


def eligible(c: Context, cfg: ExpConfig) -> list:
    out = [A_NEW, A_WAIT]
    if c.has_target and c.s1 >= cfg.link_floor:
        if c.trusted_same:
            out += [A_LINK, A_VIEW]
        elif not c.same_session or cfg.same_session_auto_link:
            out.append(A_LINK)
        if c.hyp_free:
            out.append(A_HYP)
            if c.q > 0 and c.ig >= cfg.ig_min:
                out.append(A_ASK)
    return out


def default_prior(a: str, c: Context, cfg: ExpConfig) -> float:
    """Deneyim yokken geçerli olan başlangıç politikası (sözde başarı olasılığı)."""
    if a == A_LINK:
        if c.trusted_same:
            return 0.95
        p = 0.85 if (c.u < cfg.u_low and c.s1 >= cfg.link_high) else 0.30
        return p * min(1.0, c.r / 0.5)            # gerekçenin doğrulanmış güveni 0,5'in altına indiyse bağ geri çekilir
    if a == A_NEW:
        return 0.80 if (not c.has_target or c.s1 < cfg.link_floor) else 0.35
    if a == A_VIEW:
        return 0.40
    if a == A_HYP:
        return 0.70
    if a == A_ASK:
        return 0.5 + 0.4 * min(max(c.ig, 0.0), 1.0)   # soru, yanıtı kararı en çok değiştirecek yerde değerlidir
    return 0.20                                   # wait


class Strategy:
    def __init__(self, cfg: ExpConfig, memory: ReliabilityMemory):
        self.cfg, self.memory = cfg, memory
        self.prior_weight = 6.0                   # başlangıç politikasının sözde gözlem ağırlığı

    def p_success(self, a: str, c: Context) -> float:
        b = self.memory.all.get((("action", a), c.bucket(self.cfg)))
        p0 = default_prior(a, c, self.cfg)
        if b is None:
            return p0
        n = b.n
        return (self.prior_weight * p0 + (b.a - 1.0)) / (self.prior_weight + n)

    def value(self, a: str, c: Context) -> float:
        cfg = self.cfg
        p = self.p_success(a, c)
        mem, err, usr = COSTS[a]
        return p - cfg.lam_memory * mem - cfg.lam_error * err * (1.0 - p) - cfg.lam_user * usr

    def choose(self, c: Context) -> tuple[str, dict]:
        vals = {a: self.value(a, c) for a in eligible(c, self.cfg)}
        best = max(sorted(vals), key=lambda a: vals[a])
        return best, vals

    def feedback(self, a: str, bucket: tuple, success: bool, source: str, audit: bool = False) -> bool:
        return self.memory.update(("action", a), bucket, success, source, audit)
