"""Alternatif hipotezler ve karşılaştırmalı sınama (ilke 4; karşıolgusal öğrenme).

Belirsiz bir iz (B) ile en yakın kimlik (A) için üç açıklama birlikte yaşatılır:

    same : B, A'nın kendisidir (tek model, A ∪ B)
    new  : B başka bir nesnedir (iki ayrı model)
    view : B, A'nın başka bir görünümüdür (tek kimlik, iki bileşen)

Ağ kopyalanmaz: küme yalnızca etkilenen iki bileşenin yeterli istatistiklerini tutar.
Sonradan gelen BAĞIMSIZ izlerde her açıklama önce tahmin eder, sonra güncellenir
(çekirdekteki gölge sınavının, Bölüm 9.1–9.2, aynı düzeni):

    S_h = Σ_t q_t · log P(x_t | H_h, D_<t) − λ·K_h

"new" ile "view" aynı yoğunluğu verir (ikisi de iki bileşenli karışım); aralarındaki
farkı yalnızca güvenilir bir kimlik çapası (kullanıcı onayı, süreklilik) belirler.

Dört kural:
  1. Kurucu iz (B) ve A'nın o andaki izleri kanıt sayılmaz.
  2. Daha önce sayılmış bir kanıta çok benzeyen iz bağımsız sayılmaz.
  3. Küme üretim istatistiğine yazmaz; karar verilene kadar B ayrı durur.
  4. Küme sayısı ve ömrü sınırlıdır.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from .config import ExpConfig

SAME, NEW, VIEW = "same", "new", "view"
K_COST = {SAME: 0.0, NEW: 1.0, VIEW: 1.0}
LOG2PI = math.log(2.0 * math.pi)


class Comp:
    """Köşegen Gauss bileşeni: iz ortalamaları üzerinde yeterli istatistik."""
    __slots__ = ("n", "s", "ss")

    def __init__(self, D: int = 0):
        self.n = 0
        self.s = np.zeros(D)
        self.ss = np.zeros(D)

    @classmethod
    def of(cls, rows) -> "Comp":
        c = cls(0)
        rows = [np.asarray(r, dtype=np.float64) for r in rows]
        if rows:
            X = np.stack(rows)
            c.n, c.s, c.ss = len(rows), X.sum(0), (X * X).sum(0)
        return c

    def copy(self) -> "Comp":
        c = Comp(0)
        c.n, c.s, c.ss = self.n, self.s.copy(), self.ss.copy()
        return c

    def add(self, x) -> None:
        if self.n == 0 and len(self.s) != len(x):
            self.s, self.ss = np.zeros(len(x)), np.zeros(len(x))
        self.n += 1
        self.s += x
        self.ss += x * x

    def plus(self, other: "Comp") -> "Comp":
        c = self.copy()
        if other.n:
            if c.n == 0:
                return other.copy()
            c.n += other.n
            c.s += other.s
            c.ss += other.ss
        return c

    @property
    def mean(self) -> np.ndarray:
        return self.s / max(self.n, 1)

    def loglik(self, x, bg_mean, bg_var, kappa: float) -> float:
        """Sonraki izin öngörü log-yoğunluğu (boyutlar üzerinden toplam). Boş bileşen arka plandır."""
        if self.n == 0:
            mu, var = bg_mean, bg_var * 2.0
        else:
            mu = self.s / self.n
            sq = np.maximum(self.ss - self.n * mu * mu, 0.0)
            var = (kappa * bg_var + sq) / (kappa + self.n) * (1.0 + 1.0 / self.n)
        d = x - mu
        return float(-0.5 * np.sum(LOG2PI + np.log(var) + d * d / var))


@dataclass
class HypSet:
    id: int
    trace_id: int                       # kurucu iz (B)
    b_identity: str                     # B'nin geçici kimliği
    target: str                         # A
    created: int                        # iz sayacı
    A: Comp
    B: Comp
    AB: Comp
    prior: dict
    action: str = "hypothesize"
    bucket: tuple = ()
    reason: str = ""
    S: dict = field(default_factory=lambda: {SAME: 0.0, NEW: 0.0, VIEW: 0.0})
    W: float = 0.0
    n_ev: int = 0
    seen: list = field(default_factory=list)       # sayılmış kanıtların birim vektörleri (sınırlı)
    used: list = field(default_factory=list)       # kanıt olarak kullanılan iz numaraları (kayıt için)
    anchor_same: float = 0.0
    anchor_diff: float = 0.0
    probed: bool = False
    question: int | None = None
    a0: np.ndarray | None = None        # kurucu bileşenlerin merkezlenmiş birim ortalamaları (dondurulmuş)
    b0: np.ndarray | None = None
    gap: float = 0.0
    gap_n: int = 0

    def freeze(self, bg_mean) -> None:
        for name, comp in (("a0", self.A), ("b0", self.B)):
            m = comp.mean - bg_mean
            n = np.linalg.norm(m)
            setattr(self, name, m / n if n > 1e-12 else None)
        if self.a0 is None or self.b0 is None:
            self.a0 = self.b0 = None

    @property
    def separation(self) -> float | None:
        return self.gap / self.gap_n if self.gap_n else None

    def relevant(self, xc: np.ndarray, bg_mean: np.ndarray, floor: float) -> bool:
        """İz bu iki bileşenden birine yakınsa kanıttır; değilse iki açıklamayı ayırt etmez."""
        for comp in (self.A, self.B):
            if comp.n:
                m = comp.mean - bg_mean
                na, nb = np.linalg.norm(xc), np.linalg.norm(m)
                if na > 1e-12 and nb > 1e-12 and float(xc @ m) / (na * nb) >= floor:
                    return True
        return False

    def observe(self, trace_id: int, x: np.ndarray, q: float, bg_mean, bg_var, cfg: ExpConfig,
                nearest: str | None = None) -> bool:
        """Önce tahmin, sonra güncelleme. Kanıt sayıldıysa True.

        ``nearest``: izin bütün kimlikler içindeki en yakını. Verilmişse iz yalnızca en yakını
        A ya da B ise kanıttır: üçüncü bir nesnenin izi geniş (birleşik) modele rastlantıyla
        daha iyi uyar ve "aynı" açıklamasını haksız yere güçlendirir.
        """
        if trace_id == self.trace_id or trace_id in self.used:
            return False
        if nearest is not None and nearest not in (self.target, self.b_identity):
            return False
        if not self.relevant(x - bg_mean, bg_mean, cfg.link_floor):
            return False
        n = np.linalg.norm(x)
        u = x / n if n > 1e-12 else x
        if any(float(u @ v) >= cfg.hyp_dup_cos for v in self.seen):
            return False                                    # aynı görüntünün tekrarı bağımsız doğrulama değildir
        # Ayrışma istatistiği: iz, KURUCU iki bileşene ne kadar farklı benziyor? Aynı nesnenin iki
        # örneğine benzerlikler yakındır; iki ayrı nesnede iz birine belirgin biçimde daha yakındır.
        xc = x - bg_mean
        nx = np.linalg.norm(xc)
        if nx > 1e-12 and self.a0 is not None:
            self.gap += abs(float(xc @ self.a0) - float(xc @ self.b0)) / nx
            self.gap_n += 1
        k = cfg.prior_kappa
        la = self.A.loglik(x, bg_mean, bg_var, k)
        lb = self.B.loglik(x, bg_mean, bg_var, k)
        lab = self.AB.loglik(x, bg_mean, bg_var, k)
        na, nb = max(self.A.n, 1), max(self.B.n, 1)
        pa, pb = math.log(na / (na + nb)), math.log(nb / (na + nb))
        m = max(pa + la, pb + lb)
        lsep = m + math.log(math.exp(pa + la - m) + math.exp(pb + lb - m))   # etiket bedavaya bilinmez: karışım
        D = len(x)
        self.S[SAME] += q * lab / D
        self.S[NEW] += q * lsep / D
        self.S[VIEW] += q * lsep / D
        self.W += q
        self.n_ev += 1
        self.used.append(trace_id)
        self.seen.append(u)
        self.seen = self.seen[:1] + self.seen[1:][-31:]     # ilk kayıt kurucudur; hiç düşmez
        self.AB.add(x)                                      # güncelleme tahminden SONRA
        (self.A if pa + la >= pb + lb else self.B).add(x)
        return True

    def scores(self, cfg: ExpConfig) -> dict:
        w = max(self.W, 1e-9)
        out = {}
        for h in (SAME, NEW, VIEW):
            base = self.S[h] / w if self.W > 0 else 0.0
            out[h] = base + self.prior.get(h, 0.0) * cfg.hyp_margin / (1.0 + self.W) - cfg.hyp_lambda * K_COST[h]
        if self.anchor_diff > 0:                            # güvenilir "hayır"
            out[SAME] = out[VIEW] = -math.inf
        if self.anchor_same > 0:                            # güvenilir "evet"
            out[NEW] = -math.inf
        else:
            out[VIEW] = -math.inf                           # çapa olmadan "görünüm" kanıtlanamaz
        if self.anchor_same > 0 and self.anchor_diff > 0:   # çelişen çapalar: sonuncusu değil, hiçbiri
            out = {SAME: -math.inf, NEW: 0.0, VIEW: -math.inf}
        return out

    def decide(self, cfg: ExpConfig) -> str | None:
        """Kazanan açıklama ya da None (beklenir). Güvenilir çapa varsa yeni kanıt beklenmez."""
        sc = self.scores(cfg)
        live = sorted(((v, h) for h, v in sc.items() if v > -math.inf), reverse=True)
        if not live:
            return None
        if self.anchor_same > 0 or self.anchor_diff > 0:
            return live[0][1]
        if not cfg.hyp_unanchored or self.n_ev < cfg.hyp_min_evidence or len(live) < 2:
            return None
        return live[0][1] if live[0][0] - live[1][0] >= cfg.hyp_margin else None
