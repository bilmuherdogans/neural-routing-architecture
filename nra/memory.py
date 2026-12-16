"""Bellek parçaları (Bölüm 10) ve olay belleği eleme politikası (Bölüm 11.3).

* Etkin örnek (``Reservoir``): yalnızca o düğümde duran karşılaşmalar;
  düğüm başına kota, rezervuar örneklemesi (Vitter, algoritma R).
* Korunan kanıt deposu (``UnresolvedStore``): çözülmemiş karşılaşmalar; düğüm
  başına kota ve süre aşımı. Adayların deneme verisi aday nesnesinde tutulur.
* Olay belleği (``EpisodeMemory``): ilk ``k_ilk`` karşılaşma kalıcı; kalan
  yuvalar şaşırtıcılığa göre; eşitlikte küçük ``observation_id`` silinir.
* Her sınır kaybı ``LossCounters``'a yazılır.
"""
from __future__ import annotations

from bisect import bisect_left
from collections import Counter
from dataclasses import dataclass

import numpy as np


class LossCounters(Counter):
    """Bellek baskısıyla silinen kayıtların sayacı (Bölüm 10.2)."""


@dataclass
class PoolItem:
    observation_id: int
    encounter_id: int
    scene_id: int
    xq: np.ndarray
    mask: np.ndarray
    link: str | None = None   # 0.2 (P2)


class Reservoir:
    """Evren: bu düğümün kanonik sahibi olduğu (güçlü bölge) karşılaşmalar; ENTRY
    için açıklanamayan karşılaşmalar."""
    __slots__ = ("quota", "items", "seen", "new_since_cluster")

    def __init__(self, quota: int):
        self.quota = quota
        self.items: list[PoolItem] = []
        self.seen = 0
        self.new_since_cluster = 0

    def add(self, item: PoolItem, rng: np.random.Generator, loss: LossCounters) -> None:
        self.seen += 1
        self.new_since_cluster += 1
        if len(self.items) < self.quota:
            self.items.append(item)
            return
        j = int(rng.integers(0, self.seen))
        if j < self.quota:
            self.items[j] = item
            loss["reservoir_evicted"] += 1
        else:
            loss["reservoir_not_stored"] += 1

    def remove_ids(self, obs_ids: set) -> list[PoolItem]:
        keep, removed = [], []
        for it in self.items:
            (removed if it.observation_id in obs_ids else keep).append(it)
        self.items = keep
        self.seen = max(self.seen - len(removed), len(self.items))
        return removed

    def __len__(self) -> int:
        return len(self.items)


@dataclass
class UnresolvedItem:
    observation_id: int
    encounter_id: int
    scene_id: int
    timestamp: float
    xq: np.ndarray
    mask: np.ndarray
    x: np.ndarray
    assigned_to: str          # şu anki kanonik sahip (kavram; sahip yoksa ENTRY)
    created_at: int           # karşılaşma sırası
    reason: str               # "uncertain" | "partial_below_T" | "no_common_ancestor"


class UnresolvedStore:
    """Evren: kanonik sahibi bu düğüm olan ve "çözülmemiş" işaretli karşılaşmalar."""
    __slots__ = ("quota", "items")

    def __init__(self, quota: int):
        self.quota = quota
        self.items: dict[int, UnresolvedItem] = {}

    def add(self, item: UnresolvedItem, loss: LossCounters) -> None:
        self.items[item.observation_id] = item
        while len(self.items) > self.quota:
            oldest = min(self.items.values(), key=lambda it: (it.created_at, it.observation_id))
            del self.items[oldest.observation_id]
            loss["unresolved_quota"] += 1

    def expire(self, now: int, timeout: int, loss: LossCounters) -> None:
        for oid in [o for o, it in self.items.items() if now - it.created_at > timeout]:
            del self.items[oid]
            loss["unresolved_timeout"] += 1

    def pop(self, oid: int) -> UnresolvedItem:
        return self.items.pop(oid)

    def __len__(self) -> int:
        return len(self.items)


@dataclass
class Episode:
    observation_id: int
    encounter_id: int
    scene_id: int
    timestamp: float
    evidence: float | None
    priority: float
    kind: str                 # first | surprise | uncertain | unexplained
    permanent: bool
    model_version: int | None = None   # 11.3: şaşırtıcılığın hesaplandığı model sürümü


class EpisodeMemory:
    """Evren: bu kavrama (ya da ENTRY'ye) yazılan dikkate değer karşılaşmalar."""
    __slots__ = ("quota", "k_first", "episodes", "written_first")

    def __init__(self, quota: int, k_first: int):
        self.quota = quota
        self.k_first = k_first
        self.episodes: list[Episode] = []
        self.written_first = 0

    def wants_first(self) -> bool:
        return self.written_first < self.k_first

    def add(self, ep: Episode, loss: LossCounters) -> None:
        if ep.permanent:
            self.written_first += 1
            self.episodes.append(ep)
            return
        self.episodes.append(ep)
        n_perm = sum(1 for e in self.episodes if e.permanent)
        while len(self.episodes) > max(self.quota, n_perm):
            cands = [e for e in self.episodes if not e.permanent]
            victim = min(cands, key=lambda e: (e.priority, e.observation_id))
            self.episodes.remove(victim)
            loss["episode_evicted"] += 1

    def __len__(self) -> int:
        return len(self.episodes)


# ---------------------------------------------------------------------------
# SUBTREE modunda sahne tekilleştirmesi (Bölüm 17: "birleştirilebilir bir özet")
# ---------------------------------------------------------------------------
_MASK64 = (1 << 64) - 1


def scene_hash(scene_id: int) -> float:
    """splitmix64 ile (0, 1] aralığına deterministik karma."""
    z = (int(scene_id) + 0x9E3779B97F4A7C15) & _MASK64
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & _MASK64
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & _MASK64
    z ^= z >> 31
    return (z + 1) / float(1 << 64)


class SceneSketch:
    """KMV özeti: sahip olunan sahnelerin karmalarından en küçük k tanesi.
    Evren: bu düğümün kanonik sahip olarak bulunduğu benzersiz sahneler. Düğüm
    başına sabit bellek; alt ağ özetleri birleştirilerek elde edilir. Kesilme
    olmadıkça küme kesindir; kesildiyse kestirim "yaklaşık" işaretlenir."""
    __slots__ = ("k", "h", "truncated")

    def __init__(self, k: int):
        self.k = k
        self.h: list[float] = []
        self.truncated = False

    def add_hash(self, x: float) -> None:
        i = bisect_left(self.h, x)
        if i < len(self.h) and self.h[i] == x:
            return
        if len(self.h) < self.k:
            self.h.insert(i, x)
            return
        self.truncated = True
        if x < self.h[-1]:
            self.h.insert(i, x)
            self.h.pop()

    def add_scene(self, scene_id: int) -> None:
        self.add_hash(scene_hash(scene_id))

    @staticmethod
    def union(sketches: list, k: int) -> "SceneSketch":
        out = SceneSketch(k)
        allh = sorted({x for sk in sketches for x in sk.h})
        out.truncated = any(sk.truncated for sk in sketches) or len(allh) > k
        out.h = allh[:k]
        return out

    def estimate_size(self) -> float:
        if not self.truncated:
            return float(len(self.h))
        return (len(self.h) - 1) / self.h[-1]


def intersection_size(sa: SceneSketch, sb: SceneSketch, k: int) -> tuple[float, bool]:
    """|A ∩ B| kestirimi ve kesin olup olmadığı. Kesilme yoksa küme kesişimi kesindir;
    varsa KMV Jaccard kestirimi × birleşim büyüklüğü."""
    if not sa.truncated and not sb.truncated:
        return float(len(set(sa.h) & set(sb.h))), True
    u = SceneSketch.union([sa, sb], k)
    A, B = set(sa.h), set(sb.h)
    both = sum(1 for x in u.h if x in A and x in B)
    J = both / max(len(u.h), 1)
    return J * u.estimate_size(), False
