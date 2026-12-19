"""Local example memory for the fixed ResNet encoder; independent of NRA evidence.

Cosine scores are similarities, not probabilities. Three supporting examples and
a margin over competing objects are required before reporting a known object.
"""
from __future__ import annotations

import numpy as np


class VisualMemory:
    DIM = 2048
    MIN_SAMPLES = 3
    MAX_SAMPLES = 48
    MAX_OBJECTS = 64
    MIN_SIMILARITY = 0.80
    MIN_SUPPORT = 0.76
    MARGIN = 0.04

    def __init__(self):
        self.objects = {}
        self.next_id = 1

    @classmethod
    def normalize(cls, embedding):
        v = np.asarray(embedding, dtype=np.float32)
        if v.shape != (cls.DIM,) or not np.isfinite(v).all():
            raise ValueError("2048 sonlu görüntü özelliği bekleniyor")
        norm = float(np.linalg.norm(v))
        if norm < 1e-8:
            raise ValueError("Görüntü özellikleri boş")
        return v / norm

    @staticmethod
    def clean_name(name):
        if not isinstance(name, str) or len(name.strip()) > 40:
            raise ValueError("Nesne adı en fazla 40 karakter olmalı")
        return name.strip()

    def ranked(self, embedding):
        v = self.normalize(embedding)
        ranked = []
        for oid, obj in self.objects.items():
            scores = np.sort(np.stack(obj["vectors"]) @ v)[::-1]
            ranked.append((float(scores[0]), float(np.mean(scores[:3])), oid))
        return sorted(ranked, key=lambda row: (-row[0], row[2]))

    def match(self, embedding, *, ranked=None):
        if ranked is None:
            ranked = self.ranked(embedding)
        if not ranked or ranked[0][0] < self.MIN_SIMILARITY:
            return {"tone": "unknown", "object": None, "similarity": None}
        score, support, oid = ranked[0]
        obj = self.objects[oid]
        ambiguous = len(ranked) > 1 and score - ranked[1][0] < self.MARGIN
        ready = len(obj["vectors"]) >= self.MIN_SAMPLES and support >= self.MIN_SUPPORT
        tone = "known" if ready and not ambiguous else "unsure"
        if not ambiguous and len(obj["vectors"]) < self.MIN_SAMPLES:
            tone = "unknown"
        return {"tone": tone,
                "object": oid, "similarity": round(score, 4)}

    def learn(self, embedding, obs, name="", concept=None):
        name = self.clean_name(name)
        v = self.normalize(embedding)
        target = next((oid for oid, o in self.objects.items()
                       if name and o["name"].casefold() == name.casefold()), None)
        if target is None and concept:
            target = next((oid for oid, o in self.objects.items() if o.get("concept") == concept), None)
        if target is None and name and not concept:
            ranked = self.ranked(v)
            if (ranked and ranked[0][0] >= self.MIN_SIMILARITY
                    and not self.objects[ranked[0][2]]["name"]
                    and (len(ranked) == 1 or ranked[0][0] - ranked[1][0] >= self.MARGIN)):
                target = ranked[0][2]
                self.objects[target]["name"] = name
        if target is None and not name:
            ranked = self.ranked(v)
            if ranked and ranked[0][0] >= self.MIN_SIMILARITY:
                if len(ranked) > 1 and ranked[0][0] - ranked[1][0] < self.MARGIN:
                    raise ValueError("İki nesne birbirine yakın; nesnenin adını yazarak öğretin.")
                target = ranked[0][2]
        if target is None:
            if len(self.objects) >= self.MAX_OBJECTS:
                raise ValueError("Nesne belleği dolu; mevcut nesnenin adını seçerek öğretin.")
            target = f"OBJECT_{self.next_id}"
            self.next_id += 1
            self.objects[target] = {"name": name, "concept": concept, "vectors": [], "observations": [], "count": 0}
        obj = self.objects[target]
        obj.setdefault("all_obs", list(obj["observations"])).append(int(obs))
        obj["vectors"].append(v)
        obj["observations"].append(int(obs))
        obj["count"] += 1
        # Preserve the first views as anchors; rotate the remaining views.
        if len(obj["vectors"]) > self.MAX_SAMPLES:
            del obj["vectors"][self.MIN_SAMPLES]
            del obj["observations"][self.MIN_SAMPLES]
        return target

    def rename(self, oid, name):
        name = self.clean_name(name)
        if oid not in self.objects:
            raise ValueError("Böyle bir nesne yok")
        if name and any(k != oid and o["name"].casefold() == name.casefold() for k, o in self.objects.items()):
            raise ValueError("Bu ad başka bir nesnede kullanılıyor")
        self.objects[oid]["name"] = name

    def forget(self, oid):
        """Removes one object and returns its record (vectors, observations) so callers can clean up after it."""
        if oid not in self.objects:
            raise ValueError("Böyle bir nesne yok")
        return self.objects.pop(oid)

    def label(self, oid):
        return self.objects[oid]["name"] or oid.replace("OBJECT_", "nesne ")

    def status(self):
        return [{"id": oid, "name": obj["name"], "label": self.label(oid),
                 "samples": len(obj["vectors"]), "encounters": obj["count"],
                 "ready": len(obj["vectors"]) >= self.MIN_SAMPLES,
                 "thumbs": obj["observations"][-4:]}
                for oid, obj in self.objects.items()]
