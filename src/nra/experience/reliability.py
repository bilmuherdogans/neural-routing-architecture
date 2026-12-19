"""Öğrenme deneyimi belleği: bağ gerekçelerinin doğrulanmış başarı geçmişi (ilke 9).

Kural: ağın kendi tahmini doğruluk kanıtı DEĞİLDİR, sessizlik başarı DEĞİLDİR.
Yalnızca ``TRUSTED`` içindeki kaynaklar sayaç değiştirir. Öğrenilen güven tanıma
kanıtına girmez (INV-6); yalnızca bağlama, hipotez açma ve soru sorma kararlarında
kullanılır.
"""
from __future__ import annotations

USER_CONFIRM, USER_CORRECT, CONTINUITY, PREDICTION = "user_confirm", "user_correct", "continuity", "prediction"
TRUSTED = (USER_CONFIRM, USER_CORRECT, CONTINUITY, PREDICTION)
REJECTED = ("self", "silence")

# Bağ gerekçeleri
R_NAME = "name"                              # kullanıcının yazdığı ad
R_CONTINUITY = "continuity"                  # kesintisiz izleme
R_VISUAL_CROSS = "visual_cross_context"      # farklı bağlamda aynı görünüm
R_VISUAL_SAME = "visual_same_context"        # aynı bağlamda benzer görünüm
R_VISUAL_SESSION = "visual_same_session"     # aynı oturumda benzer görünüm
R_HYPOTHESIS = "hypothesis"                  # karşılaştırmalı sınamayı kazanan bağ
REASONS = (R_NAME, R_CONTINUITY, R_VISUAL_CROSS, R_VISUAL_SAME, R_VISUAL_SESSION, R_HYPOTHESIS)


class Beta:
    __slots__ = ("a", "b")

    def __init__(self, a: float = 1.0, b: float = 1.0):
        self.a, self.b = float(a), float(b)

    @property
    def mean(self) -> float:
        return self.a / (self.a + self.b)

    @property
    def n(self) -> float:
        return self.a + self.b - 2.0

    def add(self, success: bool, q: float) -> None:
        if success:
            self.a += q
        else:
            self.b += q

    def __getstate__(self):
        return (self.a, self.b)

    def __setstate__(self, s):
        self.a, self.b = s


class ReliabilityMemory:
    """Anahtar: (gerekçe ya da eylem, bağlam kovası). İki sayım tutulur:
    ``all`` (her güvenilir geri bildirim) ve ``audit`` (belirsizlikten bağımsız seçilmiş
    küçük doğrulama örneklemi; yalnızca belirsiz durumlarda soru sorulursa ``all`` yanlı olur)."""

    def __init__(self, weights: dict, min_bucket: float = 6.0, frozen: bool = False):
        self.weights = dict(weights)
        self.min_bucket = float(min_bucket)
        self.frozen = bool(frozen)
        self.all: dict = {}
        self.audit: dict = {}
        self.ignored = 0                       # güvenilmeyen kaynaktan gelen ve sayılmayan bildirimler

    def update(self, key, bucket, success: bool, source: str, audit: bool = False, q: float | None = None) -> bool:
        if source not in self.weights:
            self.ignored += 1
            return False
        if self.frozen:
            return False
        w = self.weights[source] if q is None else min(float(q), self.weights[source])
        for table in ((self.all, self.audit) if audit else (self.all,)):
            table.setdefault((key, bucket), Beta()).add(success, w)
            table.setdefault((key, None), Beta()).add(success, w)
        return True

    def expect(self, key, bucket=None) -> float:
        """Beklenen başarı. Önce denetim örneklemi, sonra bütün sayım; kovada kanıt azsa
        gerekçe düzeyine, o da yoksa 0,5'e (bilgisiz önsel) çekilir."""
        for table in (self.audit, self.all):
            for k in ((key, bucket), (key, None)):
                b = table.get(k)
                if b is not None and b.n >= self.min_bucket:
                    return b.mean
        b = self.all.get((key, None))
        return b.mean if b is not None else 0.5

    def table(self) -> list:
        out = []
        for (key, bucket), b in sorted(self.all.items(), key=lambda kv: (str(kv[0][0]), str(kv[0][1]))):
            if bucket is None:
                out.append({"key": key, "confirmed": round(b.a - 1, 2), "refuted": round(b.b - 1, 2),
                            "confidence": round(b.mean, 3)})
        return out
