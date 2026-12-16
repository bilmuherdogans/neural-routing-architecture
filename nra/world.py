"""Sentetik dünya üreteci (Bölüm 17: uygulama seçimi).

Hiyerarşik kategori ağacı: kökler geniş ve birbirinden uzak; çocuklar
ebeveynin bölgesinde daha dar ve kaydırılmış dağılımlardır. İç kategoriler de
(daha düşük ağırlıkla) karşılaşma üretebilir. Sahneler "tema"lardan örneklenir;
böylece çağrışım yapısı oluşur. Gerçek kategori kimlikleri yalnızca deney
düzeneğinde bilinir (``EncounterRecord.true_category``) ve NRA'ya verilmez.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .schema import EncounterRecord, FeatureSchema


@dataclass(frozen=True)
class WorldConfig:
    n_categories: int = 100
    n_roots: int = 0                    # 0 → otomatik
    branching: float = 3.0
    max_depth: int = 6
    d_cont: int = 8
    d_bin: int = 8
    root_spread: float = 4.0
    root_sigma: tuple = (0.6, 1.2)
    child_shift: float = 2.5            # ebeveyn σ birimiyle kayma
    child_dims_frac: float = 0.5
    sigma_shrink: tuple = (0.45, 0.8)
    bin_flip_frac: float = 0.25
    p_unknown: float = 0.05
    internal_emit: bool = True
    internal_weight: float = 0.3
    n_themes: int = 0                   # 0 → otomatik
    theme_size: int = 12
    scene_size: tuple = (3, 6)
    intro_fraction: float = 0.0         # >0: kategoriler akışın bu kesrine yayılarak tanıtılır
    resolution: float = 1.0 / 256.0
    clip: float = 15.0


@dataclass
class World:
    cfg: WorldConfig
    schema: FeatureSchema
    parent: list            # kategori → ebeveyn (kök için -1)
    depth: list
    mu: np.ndarray          # (K, d_cont)
    sigma: np.ndarray       # (K, d_cont)
    pbin: np.ndarray        # (K, d_bin)
    weight: np.ndarray      # (K,) yayım ağırlığı
    themes: list            # [(kategori dizisi, olasılıklar)]
    order: list             # tanıtım sırası (BFS)
    children: list = field(default_factory=list)

    @property
    def K(self) -> int:
        return len(self.parent)

    def ancestors(self, k: int) -> list:
        out = []
        while self.parent[k] >= 0:
            k = self.parent[k]
            out.append(k)
        return out

    def is_leaf(self, k: int) -> bool:
        return not self.children[k]


def make_world(wc: WorldConfig, seed: int) -> World:
    rng = np.random.default_rng([seed, 101])
    K = wc.n_categories
    R = wc.n_roots or max(2, int(round(np.sqrt(K) / 2)))
    R = min(R, K)
    dc, db = wc.d_cont, wc.d_bin
    parent, depth = [], []
    mu = np.zeros((K, dc)); sigma = np.zeros((K, dc)); pbin = np.zeros((K, db))
    for r in range(R):
        parent.append(-1); depth.append(0)
        mu[r] = rng.normal(0.0, wc.root_spread, dc)
        sigma[r] = rng.uniform(*wc.root_sigma, dc)
        pbin[r] = np.where(rng.random(db) < 0.5, rng.uniform(0.03, 0.2, db), rng.uniform(0.8, 0.97, db))
    queue = list(range(R))
    qi = 0
    k = R
    while k < K:
        if qi >= len(queue):
            queue.append(int(rng.integers(0, k)))
        par = queue[qi]; qi += 1
        if depth[par] >= wc.max_depth:
            continue
        n_ch = 1 + int(rng.poisson(max(wc.branching - 1.0, 0.0)))
        for _ in range(n_ch):
            if k >= K:
                break
            parent.append(par); depth.append(depth[par] + 1)
            dims = rng.random(dc) < wc.child_dims_frac
            if not dims.any():
                dims[int(rng.integers(0, dc))] = True
            mu[k] = mu[par] + np.where(dims, rng.normal(0.0, wc.child_shift, dc) * sigma[par], 0.0)
            sigma[k] = sigma[par] * rng.uniform(*wc.sigma_shrink, dc)
            flips = rng.random(db) < wc.bin_flip_frac
            pbin[k] = np.where(flips, 1.0 - pbin[par], pbin[par])
            queue.append(k)
            k += 1
    children = [[] for _ in range(K)]
    for c, p in enumerate(parent):
        if p >= 0:
            children[p].append(c)
    weight = np.array([1.0 if not children[c] else (wc.internal_weight if wc.internal_emit else 0.0)
                       for c in range(K)])
    T = wc.n_themes or max(3, K // 10)
    emit = np.flatnonzero(weight > 0)
    themes = []
    for _ in range(T):
        size = min(wc.theme_size, len(emit))
        cats = np.sort(rng.choice(emit, size=size, replace=False))
        probs = rng.dirichlet(np.ones(size)) * weight[cats]
        themes.append((cats, probs / probs.sum()))
    order = sorted(range(K), key=lambda c: (depth[c], c))
    schema = FeatureSchema.make(dc, db, resolution=wc.resolution)
    return World(wc, schema, parent, depth, mu, sigma, pbin, weight, themes, order, children)


def sample_features(world: World, k: int, rng) -> tuple[np.ndarray, np.ndarray]:
    wc = world.cfg
    res = wc.resolution
    xc = rng.normal(world.mu[k], world.sigma[k])
    xc = np.clip(np.round(xc / res) * res, -wc.clip, wc.clip)
    xb = (rng.random(wc.d_bin) < world.pbin[k]).astype(np.float64)
    x = np.concatenate([xc, xb])
    mask = rng.random(len(x)) >= wc.p_unknown
    if not mask.any():
        mask[int(rng.integers(0, len(x)))] = True
    return x, mask


class Stream:
    """Sahne sahne karşılaşma akışı (deterministik, tohumlu)."""

    def __init__(self, world: World, seed: int, n_encounters: int, categories=None,
                 obs_start: int = 0, scene_start: int = 0, t_start: float = 0.0):
        self.world = world
        self.rng = np.random.default_rng([seed, 202])
        self.n = n_encounters
        self.allowed = None if categories is None else np.array(sorted(categories))
        self.obs_id = obs_start
        self.scene_id = scene_start
        self.t = t_start

    def _available(self, produced: int) -> np.ndarray:
        w = self.world
        avail = np.zeros(w.K, dtype=bool)
        if w.cfg.intro_fraction > 0:
            frac = min(1.0, produced / max(1.0, w.cfg.intro_fraction * self.n))
            m = max(1, int(np.ceil(frac * w.K)))
            avail[np.array(w.order[:m])] = True
        else:
            avail[:] = True
        if self.allowed is not None:
            mask = np.zeros(w.K, dtype=bool)
            mask[self.allowed] = True
            avail &= mask
        return avail & (w.weight > 0)

    def scenes(self):
        w = self.world
        produced = 0
        while produced < self.n:
            avail = self._available(produced)
            cats, probs = w.themes[int(self.rng.integers(0, len(w.themes)))]
            ok = avail[cats]
            if ok.any():
                pr = probs * ok
                cats_s, pr = cats, pr / pr.sum()
            else:
                cats_s = np.flatnonzero(avail)
                pr = w.weight[cats_s] / w.weight[cats_s].sum()
            size = int(self.rng.integers(w.cfg.scene_size[0], w.cfg.scene_size[1] + 1))
            size = min(size, self.n - produced)
            sid = self.scene_id
            self.scene_id += 1
            recs = []
            for _ in range(size):
                k = int(self.rng.choice(cats_s, p=pr))
                x, m = sample_features(w, k, self.rng)
                self.t += 1.0
                recs.append(EncounterRecord(self.obs_id, self.obs_id, sid, self.t, x, m,
                                            schema_version=w.schema.version, true_category=k))
                self.obs_id += 1
            produced += size
            yield sid, recs


def run_stream(system, stream: Stream, on_encounter=None):
    """Akışı sisteme verir; her sahneden sonra sahne kapanışını bildirir."""
    for sid, recs in stream.scenes():
        for rec in recs:
            res, out = system.observe(rec)
            if on_encounter is not None:
                on_encounter(rec, res, out)
        system.close_scene(sid)
