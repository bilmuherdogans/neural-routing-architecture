"""Düğümler, bağlantılar ve sayaçlar (Bölüm 3–4).

Düğümler birbirine yalnızca KİMLİKLE başvurur (nesne referansı tutmaz); bir
düğüm işleyicisi başka bir düğümün durumuna erişemez (INV-13). ``State``
simülasyonun "ağ dokusudur": mesajları kimliğe göre teslim eder.
"""
from __future__ import annotations

import numpy as np

from .envelope import Envelope, EnvTable, hull_of
from .ids import IdRegistry, id_key, is_concept_id, is_index_id
from .memory import EpisodeMemory, LossCounters, Reservoir, SceneSketch, UnresolvedStore
from .messages import MessageIds
from .model import Predictive, Prior, background_base_prior, posterior_predictive
from .schema import FeatureSchema
from .stats import SuffStats


class LinkCounter:
    """Tipine özgü tek olasılığın iki sayacı (Bölüm 4)."""
    __slots__ = ("trials", "successes")

    def __init__(self, trials: int = 0, successes: int = 0):
        self.trials = trials
        self.successes = successes

    def mean(self, alpha: float, beta: float) -> float:
        return (self.successes + alpha) / (self.trials + alpha + beta)

    def __repr__(self) -> str:
        return f"Link({self.successes}/{self.trials})"


class RunningMean:
    __slots__ = ("n", "mean")

    def __init__(self):
        self.n = 0
        self.mean = 0.0

    def add(self, v: float) -> None:
        self.n += 1
        self.mean += (v - self.mean) / self.n


def sorted_ids(ids) -> list[str]:
    return sorted(ids, key=id_key)


class ConceptNode:
    kind = "CONCEPT"

    def __init__(self, node_id: str, D: int, dc: int, db: int, birth_prior: Prior, cfg):
        p, im = cfg.params, cfg.impl
        self.id = node_id
        self.status = "ACTIVE"
        self.birth_prior = birth_prior
        self.exclusive_stats = SuffStats(D)
        self.aggregate_stats = SuffStats(D)
        self.semantic_parents: dict[str, None] = {}
        self.semantic_children: dict[str, None] = {}
        self.spec_out: dict[str, LinkCounter] = {}       # özelleşme A→B sayaçları (A'da)
        self.association_out: dict[str, LinkCounter] = {}
        self.routing_table = EnvTable(dc, db, im.nu_pieces)
        self.routing_parents: dict[str, None] = {}       # zarf kopyasını tutan düğümler
        self.envelope: Envelope | None = None
        self.active_sample = Reservoir(p.reservoir_quota)
        self.unresolved = UnresolvedStore(p.unresolved_quota)
        self.episodes = EpisodeMemory(p.episode_capacity, p.first_encounters_reserved)
        self.scene_count = 0                 # sahip olarak bulunduğu benzersiz sahne (DIRECT n_A)
        self.aggregate_scene_count = 0       # alt ağında en az bir sahip bulunan sahne (SUBTREE n_A)
        self.aggregate_scene_approx = False  # yapısal değişiklikten sonra özetle kestirildiyse
        self.scene_sketch = SceneSketch(cfg.impl.subtree_sketch_k)
        self.typical_evidence = RunningMean()
        self.rival_counts: dict[str, int] = {}
        self.last_scene: int | None = None
        self.last_struct_op = -10 ** 12
        self.created_at = 0
        self._pred: Predictive | None = None
        self._seen_query: tuple | None = None  # (query_id, evidence): sorgu başına tek hesap

    @property
    def prototypes(self) -> list:
        """v0.1'de tek bileşen; aggregate_stats ve birth_prior'dan türer (3.3)."""
        return [("aggregate_stats+birth_prior", self.id)]


class IndexNode:
    kind = "INDEX"

    def __init__(self, node_id: str, dc: int, db: int, cfg, owner: str):
        self.id = node_id
        self.routing_table = EnvTable(dc, db, cfg.impl.nu_pieces)
        self.routing_parents: dict[str, None] = {}
        self.envelope: Envelope | None = None
        self.owner = owner                     # en yakın kavram sahibi ya da ENTRY
        self.promotion = None                  # PromotionTrial
        self.last_struct_op = -10 ** 12
        self.created_at = 0
        self._seen_query: tuple | None = None


class EntryNode:
    kind = "ENTRY"

    def __init__(self, node_id: str, dc: int, db: int, cfg):
        p, im = cfg.params, cfg.impl
        self.id = node_id
        self.routing_table = EnvTable(dc, db, im.nu_pieces)   # zorunlu + kısayol
        self.mandatory: dict[str, None] = {}
        self.shortcuts: dict[str, LinkCounter] = {}
        self.pool = Reservoir(p.reservoir_quota)
        self.unresolved = UnresolvedStore(p.unresolved_quota)
        self.episodes = EpisodeMemory(p.episode_capacity, 0)
        self.hit_tracker: dict[str, int] = {}                  # space-saving sayacı
        self.shortcut_banned: dict[str, int] = {}
        self.rival_pairs: dict[tuple, int] = {}                # sınırlı rakip çifti sayacı
        self.open_scenes: dict[int, dict] = {}                 # açık sahnelerin atama düğümleri
        self.last_struct_op = -10 ** 12


class Background:
    """Bütün karşılaşmaların öngörü dağılımı (p_0) ve benzersiz sahne sayısı N."""

    def __init__(self, schema: FeatureSchema, cfg):
        self.base_prior = background_base_prior(schema, cfg.impl)
        self.stats = SuffStats(schema.D)
        self.N_scenes = 0
        self._pred: Predictive | None = None

    def predictive(self, schema: FeatureSchema) -> Predictive:
        if self._pred is None:
            self._pred = posterior_predictive(schema, self.base_prior, self.stats)
        return self._pred

    def update(self, xq, mask) -> None:
        self.stats.add(xq, mask)
        self._pred = None

    def reference(self, schema: FeatureSchema, cfg) -> Predictive:
        """Kanıtın referansı p_0. 0.2 (P6) açıksa taban önselin kendi öngörüsüdür
        (öğrenilmez); kapalıyken ``predictive`` ile aynıdır."""
        from .config import ext_of
        if not ext_of(cfg).bg_fixed:
            return self.predictive(schema)
        fx = getattr(self, "_fixed", None)
        if fx is None:
            fx = posterior_predictive(schema, self.base_prior, SuffStats(schema.D))
            self._fixed = fx
        return fx


class AuditLog:
    """Deney düzeneğinin eksiksiz karşılaşma kaydı (Bölüm 15.2). Modelin dışındadır;
    tanıma, öğrenme ve hatırlama tarafından OKUNMAZ; yalnızca INV-7 gibi
    sınamalarda istatistikleri yeniden hesaplamak için kullanılır."""

    def __init__(self, D: int):
        self.D = D
        self.n = 0
        self.obs = np.zeros(1024, dtype=np.int64)
        self.xq = np.zeros((1024, D), dtype=np.int64)
        self.mask = np.zeros((1024, D), dtype=bool)
        self.assign: list[str] = []
        self.row: dict[int, int] = {}

    def append(self, oid: int, xq, mask, assigned: str) -> None:
        if self.n == len(self.obs):
            cap = 2 * len(self.obs)
            self.obs = np.resize(self.obs, cap)
            self.xq = np.resize(self.xq, (cap, self.D))
            self.mask = np.resize(self.mask, (cap, self.D))
        i = self.n
        self.obs[i], self.xq[i], self.mask[i] = oid, xq, mask
        self.assign.append(assigned)
        self.row[oid] = i
        self.n += 1

    def move(self, oid: int, new_node: str) -> None:
        self.assign[self.row[oid]] = new_node

    def get(self, oid: int):
        i = self.row[oid]
        return self.xq[i], self.mask[i], self.assign[i]


class State:
    """Bir graf sürümünün bütün değişebilir durumu (yapısal değişiklikte kopyalanır)."""

    def __init__(self, schema: FeatureSchema, cfg):
        self.schema = schema
        self.cfg = cfg
        self.D = schema.D
        self.dc = len(schema.cont_idx)
        self.db = len(schema.bin_idx)
        self.ids = IdRegistry()
        self.entry = EntryNode(self.ids.new_entry_id(), self.dc, self.db, cfg)
        self.background = Background(schema, cfg)
        self.nodes: dict[str, object] = {}          # CONCEPT ve INDEX düğümleri (etkin)
        self.candidates: dict[str, object] = {}     # CANDIDATE (üretim grafının dışında)
        self.merge_trials: dict[tuple, object] = {}
        self.version = 0
        self.seq = 0
        self.audit = AuditLog(schema.D)
        self.loss = LossCounters()
        self.decisions: list[dict] = []             # yapısal karar günlüğü (Bölüm 9.1)
        # Sorgu/mesaj kimlikleri graf durumuna bağlıdır: aynı grafı kullanan her
        # sorgu benzersiz query_id alır (düğümün "bu sorguyu gördüm" denetimi buna dayanır).
        self.msg_ids = MessageIds()
        # 0.2 (P2): "aynı şey" işareti → kavram kimliği. (P4): ENTRY havuz kotası.
        self.links: dict[str, str] = {}
        from .config import ext_of
        q = ext_of(cfg).entry_pool_quota
        if q:
            self.entry.pool.quota = int(q)

    # -- erişim ------------------------------------------------------------------
    def node(self, node_id: str):
        if node_id == self.entry.id:
            return self.entry
        return self.nodes[node_id]

    def concept(self, cid: str) -> ConceptNode:
        n = self.nodes[cid]
        assert isinstance(n, ConceptNode)
        return n

    def concepts(self) -> list[ConceptNode]:
        return [n for n in self.nodes.values() if isinstance(n, ConceptNode)]

    def indexes(self) -> list[IndexNode]:
        return [n for n in self.nodes.values() if isinstance(n, IndexNode)]

    def n_concepts(self) -> int:
        return sum(1 for n in self.nodes.values() if isinstance(n, ConceptNode))

    def predictive(self, c: ConceptNode) -> Predictive:
        if c._pred is None:
            bg = None
            if not c.birth_prior.covered.all():
                bg = self.background.predictive(self.schema)
            c._pred = posterior_predictive(self.schema, c.birth_prior, c.aggregate_stats, bg, self.cfg.params.kappa)
        return c._pred

    # -- anlamsal ilişkiler ----------------------------------------------------------
    def ancestors(self, cid: str) -> set[str]:
        out, stack = set(), list(self.concept(cid).semantic_parents)
        while stack:
            a = stack.pop()
            if a not in out:
                out.add(a)
                stack.extend(self.concept(a).semantic_parents)
        return out

    def descendants(self, cid: str) -> set[str]:
        out, stack = set(), list(self.concept(cid).semantic_children)
        while stack:
            a = stack.pop()
            if a not in out:
                out.add(a)
                stack.extend(self.concept(a).semantic_children)
        return out

    def roots(self) -> list[str]:
        return sorted_ids(c.id for c in self.concepts() if not c.semantic_parents)

    # -- zarf ------------------------------------------------------------------------
    def compute_envelope(self, node) -> Envelope:
        parts = [e for _, e in node.routing_table.items()]
        if isinstance(node, ConceptNode):
            parts.append(Envelope.point(self.predictive(node)))
        if not parts:
            raise ValueError(f"{node.id}: boş zarf (boş INDEX olmamalı)")
        return hull_of(parts)
