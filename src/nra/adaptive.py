"""Optional supervised readout for named NRA families. No image embeddings."""
from dataclasses import dataclass, field

import numpy as np


@dataclass
class Profile:
    mass: float = 0.
    mean: np.ndarray | None = None
    scatter: np.ndarray | None = None
    scene: int | None = None
    anchors: list = field(default_factory=list)
    scene_mass: float = 0.
    scenes: int = 0

    def add(self, x, scene, novelty):
        if self.scene != scene:
            self.scene, self.scene_mass = scene, 0.
            self.scenes += 1
            self.anchors.clear()
        w = 1.
        if novelty:
            if self.anchors:
                # Distances use calibrated, standardised feature units.
                d = min(float(np.mean((x - a) ** 2)) for a in self.anchors)
                w = min(d / (d + .25), max(0., 3. - self.scene_mass))
            if not w:
                return 0.
            if len(self.anchors) < 4:
                self.anchors.append(x.copy())
        self.mass += w
        self.scene_mass += w
        if self.mean is None:
            self.mean, self.scatter = x.copy(), np.zeros_like(x)
        else:
            delta = x - self.mean
            self.mean += (w / self.mass) * delta
            self.scatter += w * delta * (x - self.mean)
        return w

    def variance(self):
        # Shrink small-sample diagonal estimates towards unit variance.
        return (self.scatter + 3.) / (self.mass + 3.)


class AdaptiveReadout:
    """Use stable object IDs. Only explicit teachings update supervised profiles."""

    def __init__(self, features=True, novelty=True, competition=True):
        self.features = features
        self.novelty = novelty
        self.competition = competition
        self.profiles = {}

    def learn(self, oid, vector, scene):
        x = np.asarray(vector, dtype=float)
        if x.ndim != 1 or not x.size or not np.isfinite(x).all():
            raise ValueError("invalid learning vector")
        return self.profiles.setdefault(oid, Profile()).add(x, scene, self.novelty)

    def assess(self, oid, vector, active):
        """Return a conservative veto, never create a label for unknown input."""
        ids = sorted(i for i in active if i in self.profiles and self.profiles[i].scenes >= 2)
        if oid not in ids or len(ids) < 2:
            return None
        ps = [self.profiles[i] for i in ids]
        means = np.stack([p.mean for p in ps])
        within = np.mean([p.variance() for p in ps], axis=0)
        weights = np.ones_like(within)
        if self.features:
            between = means.var(axis=0)
            weights = .25 + between / (between + within)
            weights /= weights.mean()
        own = ids.index(oid)
        distances = ((means - vector) ** 2 * weights / within).mean(axis=1)
        radius = float(distances[own])
        distances[own] = np.inf
        rival = int(distances.argmin())
        other = float(distances[rival])
        margin = (other - radius) / max(other + radius, 1e-12)
        return dict(distance=radius, margin=margin, rival=ids[rival],
                    veto=bool(radius > 4. or (self.competition and margin < .05)))
