"""Sonuç seçimi (Bölüm 7.5, 8.2) ve tam arama tabanı (Bölüm 15.3).

Aynı ``select_result`` hem NRA sorgusuna hem tam aramaya uygulanır.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .ids import id_key

COMPLETED = "COMPLETED"
PARTIAL_TTL = "PARTIAL_TTL"
PARTIAL_BUDGET = "PARTIAL_BUDGET"
NO_MATCH = "NO_MATCH"


@dataclass
class Known:
    """Toplayıcının bir düğüm hakkında öğrendikleri (yalnızca bu sorgu için)."""
    kind: str
    evidence: float | None = None
    parents: tuple = ()
    count: int = 0
    ttl: int = 0
    via: str | None = None          # execution_parent
    level: int = -1
    route: int = 0                  # toplayıcıdan bu düğüme atlama sayısı (6.3)


@dataclass
class Unopened:
    node_id: str
    bound: float
    reason: str                     # "ttl" | "budget"
    parent: str
    anchor: str | None              # dalın altında kaldığı bilinen en yakın kavram


@dataclass
class QueryResult:
    query_id: int
    graph_version: int
    status: str
    best: str | None                         # best_evidence_concept
    evidence_score: float | None
    reported: str | None                     # reported_concept
    alternatives: list = field(default_factory=list)
    rivals: list = field(default_factory=list)
    canonical_owner: str | None = None    # 0.1.0: karşılaşmanın sayıldığı tek düğüm
    Q: list = field(default_factory=list)
    M: list = field(default_factory=list)
    evidences: dict = field(default_factory=dict)
    parents: dict = field(default_factory=dict)
    counts: dict = field(default_factory=dict)
    ancestors_best: set = field(default_factory=set)
    unopened: list = field(default_factory=list)
    unopened_above: list = field(default_factory=list)
    pruned: list = field(default_factory=list)
    execution_path: list = field(default_factory=list)
    valid_semantic_paths: list = field(default_factory=list)
    visited_concepts: list = field(default_factory=list)
    shortcut_uses: list = field(default_factory=list)
    S_best: float | None = None
    threshold_final: float | None = None
    cost: object = None
    attempts: int = 1
    request_ids: list = field(default_factory=list)
    reply_to: list = field(default_factory=list)
    entry_best: str | None = None    # aramanın en iyi adayı (EVALUATE/CONFIRM anlamsal yol girişi)
    entry_route: int = 0             # toplayıcıdan entry_best'e yürütme yolu atlaması
    via: str = "model"               # 0.2: "model" | "exemplar" | "exemplar_veto" | "dim_weights"
    provisional: str | None = None   # 0.2 (P3): eşiği geçen geçici kavramın (adayın) kimliği
    provisional_evidence: float | None = None

    def comparable(self) -> tuple:
        """Tam aramayla karşılaştırılan çıktı alanları."""
        return (self.best, self.reported, tuple(self.alternatives), tuple(self.rivals),
                self.status, self.canonical_owner)


def ancestors_known(parents: dict, node: str) -> set:
    """Bilinen ebeveyn kayıtlarından ata kümesi (bilinmeyen ebeveyn kimliği kümeye
    girer ama ötesine gidilemez)."""
    out, stack = set(), list(parents.get(node, ()))
    while stack:
        a = stack.pop()
        if a in out:
            continue
        out.add(a)
        stack.extend(parents.get(a, ()))
    return out


def order_key(evidences: dict, counts: dict):
    """7.5 deterministik sıralama: önce kanıtı yüksek, sonra onaylanmış karşılaşması
    (aggregate) çok, sonra kimliği küçük."""
    return lambda c: (-evidences[c], -counts.get(c, 0), id_key(c))


def select_result(res: QueryResult, cfg) -> QueryResult:
    """res.evidences / parents / counts / status / S_best doldurulmuş olmalı."""
    p = cfg.params
    T = p.T_recog
    ev, parents, counts = res.evidences, res.parents, res.counts
    concepts = [c for c in ev]
    if not concepts:
        res.best = None
        res.evidence_score = None
        return res
    b = min(concepts, key=lambda c: (-ev[c], id_key(c)))
    Eb = ev[b]
    res.best, res.evidence_score = b, Eb
    anc_b = ancestors_known(parents, b)
    res.ancestors_best = anc_b
    # valid_semantic_paths: b'nin ata alt çizgesinin kenarları
    sub = anc_b | {b}
    res.valid_semantic_paths = sorted(
        ((a, c) for c in sub for a in parents.get(c, ()) if a in sub),
        key=lambda e: (id_key(e[0]), id_key(e[1])))
    # Nitelikli atalar
    q_thr = max(T, Eb - p.delta_descend)
    Q = [a for a in sub if a in ev and ev[a] >= q_thr]
    anc_of = {a: ancestors_known(parents, a) for a in Q}
    Qset = set(Q)
    M = [a for a in Q if not (anc_of[a] & Qset)]
    key = order_key(ev, counts)
    M.sort(key=key)
    res.Q = sorted(Q, key=key)
    res.M = M
    if M:
        res.reported = M[0]
        res.alternatives = M[1:]
    # Rakipler: b'nin atası ya da torunu olmayan, kanıtı max(T, Eb − s_min) üstünde
    r_thr = max(T, Eb - p.s_min)
    rivals = []
    for c in concepts:
        if c == b or c in anc_b or ev[c] <= r_thr:
            continue
        if b in ancestors_known(parents, c):
            continue
        rivals.append(c)
    res.rivals = sorted(rivals, key=key)
    # Kanonik sahip (8.2)
    if len(M) == 1:
        res.canonical_owner = M[0]
    elif len(M) > 1:
        Mset = set(M)
        cands = [q for q in Q if q not in Mset and Mset <= anc_of[q]]
        cset = set(cands)
        most_general = [q for q in cands if not (anc_of[q] & cset)]
        most_general.sort(key=key)
        res.canonical_owner = most_general[0]
    return res


def status_from(S_best, unopened: list, cfg) -> tuple[str, float, list]:
    """Bölüm 7.6: durumların belirlenmesi (son S_best ile)."""
    p = cfg.params
    thr = p.T_recog if S_best is None else max(p.T_recog, S_best - p.s_min)
    above = [u for u in unopened if u.bound >= thr]
    if any(u.reason == "budget" for u in above):
        st = PARTIAL_BUDGET
    elif above:
        st = PARTIAL_TTL
    elif S_best is None or S_best < p.T_recog:
        st = NO_MATCH
    else:
        st = COMPLETED
    return st, thr, above
