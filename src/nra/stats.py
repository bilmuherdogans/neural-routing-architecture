"""Yeterli istatistikler (Bölüm 3.3, 8.2).

Boyut başına üç tam sayı sayaç tutulur: ``n`` (boyutun ölçüldüğü karşılaşma
sayısı), ``s1`` (nicemlenmiş değerlerin toplamı), ``s2`` (karelerinin toplamı).
İkili boyutta ``s1`` birlerin sayısıdır. ``count`` karşılaşma sayısıdır.
Bütün işlemler tam sayı olduğu için ekleme/çıkarma sırası sonucu değiştirmez.
"""
from __future__ import annotations

import numpy as np


class SuffStats:
    __slots__ = ("n", "s1", "s2", "count")

    def __init__(self, D: int):
        self.n = np.zeros(D, dtype=np.int64)
        self.s1 = np.zeros(D, dtype=np.int64)
        self.s2 = np.zeros(D, dtype=np.int64)
        self.count = 0

    # -- tekil karşılaşma ------------------------------------------------------
    def add(self, xq: np.ndarray, mask: np.ndarray) -> None:
        m = mask.astype(np.int64)
        self.n += m
        self.s1 += xq * m
        self.s2 += xq * xq * m
        self.count += 1

    def sub(self, xq: np.ndarray, mask: np.ndarray) -> None:
        m = mask.astype(np.int64)
        self.n -= m
        self.s1 -= xq * m
        self.s2 -= xq * xq * m
        self.count -= 1
        if self.count < 0 or np.any(self.n < 0):
            raise ValueError("istatistik negatife düştü")

    # -- toplu ----------------------------------------------------------------
    def add_stats(self, other: "SuffStats") -> None:
        self.n += other.n
        self.s1 += other.s1
        self.s2 += other.s2
        self.count += other.count

    def sub_stats(self, other: "SuffStats") -> None:
        self.n -= other.n
        self.s1 -= other.s1
        self.s2 -= other.s2
        self.count -= other.count
        if self.count < 0 or np.any(self.n < 0):
            raise ValueError("istatistik negatife düştü")

    def copy(self) -> "SuffStats":
        c = SuffStats.__new__(SuffStats)
        c.n = self.n.copy()
        c.s1 = self.s1.copy()
        c.s2 = self.s2.copy()
        c.count = self.count
        return c

    def minus(self, other: "SuffStats") -> "SuffStats":
        c = self.copy()
        c.sub_stats(other)
        return c

    def plus(self, other: "SuffStats") -> "SuffStats":
        c = self.copy()
        c.add_stats(other)
        return c

    def equals(self, other: "SuffStats") -> bool:
        return (self.count == other.count and np.array_equal(self.n, other.n)
                and np.array_equal(self.s1, other.s1) and np.array_equal(self.s2, other.s2))

    @staticmethod
    def zeros_like(other: "SuffStats") -> "SuffStats":
        return SuffStats(len(other.n))

    def __repr__(self) -> str:
        return f"SuffStats(count={self.count})"
