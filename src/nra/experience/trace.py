"""Geçici iz belleği ve fiziksel süreklilik (ilke 2 ve 3).

İz: nesne kesintisiz görünürken gelen karelerin tek kaydı. Kimlik kararına iz
ortalaması girer; aynı izin kareleri birbirinden bağımsız kanıt sayılmaz.

Süreklilik güveni ``Ct`` yalnızca ardışık kareler arasındaki ölçümden gelir
(zaman aralığı, vektör benzerliği, varsa kutu örtüşmesi). Kimlik tahmini değildir.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field

import numpy as np

from .config import ExpConfig


def unit(v) -> np.ndarray:
    v = np.asarray(v, dtype=np.float64).ravel()
    n = float(np.linalg.norm(v))
    return v / n if n > 1e-12 else v


def iou(a, b) -> float:
    """Kutu = (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    inter = max(0.0, x1 - x0) * max(0.0, y1 - y0)
    ua = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / ua if ua > 0 else 0.0


@dataclass
class Trace:
    id: int
    session: int
    start: float
    end: float
    obs_ids: list = field(default_factory=list)       # çekirdeğe giden gözlem numaraları (hepsi)
    n: int = 0
    _sum: np.ndarray | None = None                    # birim kare vektörlerinin toplamı
    _ctx: np.ndarray | None = None
    _ctx_n: int = 0
    steps: list = field(default_factory=list)         # ardışık kare süreklilik güvenleri
    last: np.ndarray | None = None
    last_box: tuple | None = None
    quality: float = 1.0
    anchor: str = "continuity"                        # izi kapatan şey: continuity | button | timeout | limit
    closed: bool = False
    identity: str | None = None
    name: str | None = None                           # kullanıcı bu iz sırasında ad yazdıysa

    @property
    def mean(self) -> np.ndarray:
        return unit(self._sum) if self._sum is not None else np.zeros(0)

    @property
    def ctx(self) -> np.ndarray | None:
        return unit(self._ctx) if self._ctx is not None else None

    @property
    def coherence(self) -> float:
        """Cs: karelerin iz ortalamasına ortalama benzerliği = |toplam| / n (birim vektörlerde)."""
        if self.n <= 1 or self._sum is None:
            return 1.0 if self.n == 1 else 0.0
        return float(np.clip(np.linalg.norm(self._sum) / self.n, 0.0, 1.0))

    @property
    def continuity(self) -> float:
        """Ct: izin en zayıf halkası. Tek karelik izde süreklilik kanıtı yoktur."""
        return float(min(self.steps)) if self.steps else 0.0


class TraceMemory:
    """Açık iz + kapanmış son izlerin sınırlı belleği (kısa ömürlü)."""

    def __init__(self, cfg: ExpConfig):
        self.cfg = cfg
        self.open: Trace | None = None
        self.recent: deque = deque(maxlen=cfg.recent_traces)
        self.next_id = 1
        self.session = 1

    def new_session(self) -> None:
        self.session += 1

    def step_confidence(self, tr: Trace, v: np.ndarray, t: float, box) -> float:
        cfg = self.cfg
        gap = max(0.0, t - tr.end)
        c_time = float(np.clip(1.0 - gap / cfg.trace_gap_s, 0.0, 1.0))
        cos = float(v @ tr.last) if tr.last is not None and len(tr.last) == len(v) else 0.0
        c_vec = float(np.clip((cos - cfg.trace_break_cos) / max(1e-9, 1.0 - cfg.trace_break_cos), 0.0, 1.0))
        c = min(c_time, c_vec)
        if box is not None and tr.last_box is not None:
            o = iou(box, tr.last_box)
            c = min(c, float(np.clip(o / max(cfg.box_iou_min, 1e-9), 0.0, 1.0)))
        return c

    def add(self, vec, obs_id: int, t: float, ctx=None, box=None, quality: float = 1.0,
            name: str | None = None) -> tuple[Trace, Trace | None]:
        """Kareyi açık ize ekler. Süreklilik koptuysa önceki iz kapanır ve ikinci değer olarak döner."""
        v = unit(vec)
        closed = None
        tr = self.open
        if tr is not None:
            c = self.step_confidence(tr, v, t, box)
            if c <= 0.0 or tr.n >= self.cfg.trace_max_frames:
                closed = self.close("limit" if tr.n >= self.cfg.trace_max_frames else "continuity")
                tr = None
        if tr is None:
            tr = self.open = Trace(self.next_id, self.session, t, t)
            self.next_id += 1
        else:
            tr.steps.append(c)
        tr.obs_ids.append(int(obs_id))
        tr.n += 1
        tr._sum = v.copy() if tr._sum is None else tr._sum + v
        if ctx is not None:
            cv = unit(ctx)
            tr._ctx = cv.copy() if tr._ctx is None else tr._ctx + cv
            tr._ctx_n += 1
        tr.quality = min(tr.quality, float(quality))
        tr.last, tr.last_box, tr.end = v, box, t
        if name:
            tr.name = name
        return tr, closed

    def close(self, anchor: str = "button") -> Trace | None:
        tr = self.open
        if tr is None:
            return None
        tr.closed, tr.anchor = True, anchor
        self.open = None
        self.recent.append(tr)
        return tr

    def expire(self, now: float) -> None:
        ttl = self.cfg.recent_ttl_s
        while self.recent and now - self.recent[0].end > ttl:
            self.recent.popleft()
