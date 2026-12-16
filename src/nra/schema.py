"""Algılama arayüzü: özellik şeması ve karşılaşma kaydı (Bölüm 2).

Sürekli boyutlar şemada yazılı bir çözünürlükte (``resolution``) nicemlenmiş
olarak gelir; bu, algılayıcı tarafındaki özetleme kuralının parçasıdır
(Bölüm 17: "karşılaşmanın tek vektöre özetlenmesi"). NRA içeride değerleri
tam sayı birimlerine çevirir; böylece yeterli istatistikler tam sayı sayaçlardır
ve INV-7 / INV-11 sınamaları kayan nokta hatası olmadan kesin yapılabilir.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

BINARY = "binary"
CONTINUOUS = "continuous"


@dataclass(frozen=True)
class FeatureSchema:
    version: int
    kinds: tuple                      # her boyut için BINARY ya da CONTINUOUS
    resolution: float = 1.0 / 256.0   # sürekli boyutların nicemleme adımı
    normalization: str = "standardized (algılayıcı sözleşmesi)"

    @property
    def D(self) -> int:
        return len(self.kinds)

    @property
    def cont_idx(self) -> np.ndarray:
        return np.array([i for i, k in enumerate(self.kinds) if k == CONTINUOUS], dtype=np.int64)

    @property
    def bin_idx(self) -> np.ndarray:
        return np.array([i for i, k in enumerate(self.kinds) if k == BINARY], dtype=np.int64)

    @staticmethod
    def make(n_cont: int, n_bin: int, version: int = 1, resolution: float = 1.0 / 256.0):
        return FeatureSchema(version, tuple([CONTINUOUS] * n_cont + [BINARY] * n_bin), resolution)

    def quantize(self, features: np.ndarray, known_mask: np.ndarray) -> np.ndarray:
        """Özellik vektörünü tam sayı birimlerine çevirir; bilinmeyen boyut 0 olur
        ama maske ile dışlanır (bilinmeyen ≠ sıfır, Bölüm 2.3)."""
        x = np.asarray(features, dtype=np.float64)
        m = np.asarray(known_mask, dtype=bool)
        if x.shape != (self.D,) or m.shape != (self.D,):
            raise ValueError("özellik vektörü şema uzunluğunda olmalı")
        q = np.zeros(self.D, dtype=np.int64)
        ci, bi = self.cont_idx, self.bin_idx
        if len(ci):
            v = x[ci] / self.resolution
            r = np.rint(v)
            known_c = m[ci]
            if np.any(np.abs(v[known_c] - r[known_c]) > 1e-6):
                raise ValueError("sürekli özellik şema çözünürlüğünde nicemlenmemiş")
            q[ci] = np.where(known_c, r, 0).astype(np.int64)
        if len(bi):
            vb = x[bi]
            known_b = m[bi]
            if np.any((vb[known_b] != 0) & (vb[known_b] != 1)):
                raise ValueError("ikili özellik 0 ya da 1 olmalı")
            q[bi] = np.where(known_b, vb, 0).astype(np.int64)
        return q


@dataclass(frozen=True)
class EncounterRecord:
    observation_id: int
    encounter_id: int
    scene_id: int
    timestamp: float
    features: np.ndarray
    known_mask: np.ndarray
    sensor_type: str = "VISION"
    schema_version: int = 1
    # Deney düzeneğinin puanlama alanı: NRA'ya VERİLMEZ (Bölüm 15.2); System bu
    # alanı okumaz, yalnızca harness günlüğüne yazılır.
    true_category: int | None = field(default=None, compare=False)
    # 0.2 (P2): isteğe bağlı "aynı şey" işareti. Dil değil, eşitlik bildirimidir; yalnızca
    # Ext.links açıkken okunur.
    same_as: str | None = field(default=None, compare=False)


@dataclass
class Observation:
    """NRA içindeki nicemlenmiş gözlem (sorgu yükü)."""
    observation_id: int
    encounter_id: int
    scene_id: int
    timestamp: float
    xq: np.ndarray          # int64[D]
    mask: np.ndarray        # bool[D]
    x: np.ndarray           # float64[D] (gerçek birimler; bilinmeyen = 0)
    link: str | None = None  # 0.2 (P2)

    @staticmethod
    def from_record(schema: FeatureSchema, rec: EncounterRecord) -> "Observation":
        if rec.sensor_type != "VISION":
            raise ValueError("v0.1 yalnızca VISION duyusunu kabul eder")
        if rec.schema_version != schema.version:
            raise ValueError("şema sürümü uyuşmuyor; dönüştürme v0.1'de tanımlı değil")
        xq = schema.quantize(rec.features, rec.known_mask)
        x = dequantize(schema, xq)
        return Observation(rec.observation_id, rec.encounter_id, rec.scene_id,
                           float(rec.timestamp), xq, np.asarray(rec.known_mask, dtype=bool), x,
                           getattr(rec, "same_as", None))


def dequantize(schema: FeatureSchema, xq: np.ndarray) -> np.ndarray:
    x = xq.astype(np.float64)
    ci = schema.cont_idx
    if len(ci):
        x[ci] = x[ci] * schema.resolution
    return x
