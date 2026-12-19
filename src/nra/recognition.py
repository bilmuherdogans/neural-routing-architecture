"""Mesajlaşma ve tanıma (Bölüm 6–7; şartname 0.1.0).

Sorgu bir olay kuyruğunda işlenir. Toplayıcı ENTRY'de yaşar ve yalnızca kendi
sorgusunun durumunu tutar (``QueryState``). Düğüm işleyicileri yalnızca kendi
düğümlerinin durumunu ve mesajın yükünü (anlık görüntü) okur.
"""
from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass

import numpy as np

from .graph import ConceptNode, IndexNode, State, sorted_ids
from .ids import id_key, is_concept_id
from .messages import Cost, Message, MessageIds
from .model import ObsView, background_logp, evidence
from .schema import Observation
from .selection import (COMPLETED, NO_MATCH, PARTIAL_BUDGET, Known, QueryResult,
                        Unopened, select_result, status_from)


class Snapshot:
    """Sorgunun anlık görüntüsü: graf sürümü, gözlem ve BACKGROUND değerleri."""
    __slots__ = ("version", "schema_version", "ov", "logp0_c", "logp0_b", "N", "obs")

    def __init__(self, state: State, obs: Observation):
        self.version = state.version
        self.schema_version = state.schema.version
        self.obs = obs
        self.ov = ObsView(state.schema, obs.x, obs.xq, obs.mask)
        pred0 = state.background.reference(state.schema, state.cfg)
        self.logp0_c, self.logp0_b = background_logp(pred0, self.ov)
        self.N = state.background.N_scenes


def node_evidence(state: State, node: ConceptNode, snap: Snapshot) -> float:
    """Kanıt yoldan bağımsızdır: yalnızca düğümün kanonik dağılımına bağlıdır."""
    return evidence(state.predictive(node), snap.ov, snap.logp0_c, snap.logp0_b)


def node_bounds(state: State, node, snap: Snapshot) -> list[tuple[str, float]]:
    eps = state.cfg.impl.bound_eps
    ov = snap.ov
    U = node.routing_table.bounds(ov.xc, ov.mc, ov.xb, ov.mb, snap.logp0_c, snap.logp0_b, eps)
    return list(zip(node.routing_table.ids, U.tolist()))


# ---------------------------------------------------------------------------
# Düğüm işleyicileri
# ---------------------------------------------------------------------------
def _reply(msg: Message, mtype: str, payload: dict, ids: MessageIds, hops: int) -> Message:
    return Message(msg.query_id, ids.message(), msg.branch_id, mtype, msg.source_id,
                   msg.source_id, msg.ttl, msg.priority, msg.schema_version, msg.graph_version,
                   payload, sender_id=msg.destination_id, in_reply_to=msg.message_id, hops=hops)


def exec_depth(msg: Message) -> int:
    """Alıcının yürütme derinliği: sorgu ttl0 ile açılır, her RECOGNIZE bir azaltır."""
    return msg.payload["ttl0"] - msg.ttl


def handle_recognize(state: State, node, msg: Message, ids: MessageIds) -> Message:
    snap: Snapshot = msg.payload["snapshot"]
    if node._seen_query is not None and node._seen_query[0] == msg.query_id:
        # 6.3: gönderene geldiği bağlantıdan döner (1 atlama); gönderen yürütme yolundan
        # toplayıcıya röleler (derinlik − 1 atlama).
        return _reply(msg, "ALREADY_VISITED", {"id": node.id, "evidence": node._seen_query[1]}, ids,
                      exec_depth(msg))
    if isinstance(node, ConceptNode):
        E = node_evidence(state, node, snap)
        node._seen_query = (msg.query_id, E)
        payload = {"id": node.id, "kind": "CONCEPT", "evidence": E,
                   "parents": tuple(sorted_ids(node.semantic_parents)),
                   "count": node.aggregate_stats.count, "ttl": msg.ttl,
                   "children": node_bounds(state, node, snap)}
    else:
        node._seen_query = (msg.query_id, None)
        payload = {"id": node.id, "kind": "INDEX", "evidence": None, "parents": (),
                   "count": 0, "ttl": msg.ttl, "children": node_bounds(state, node, snap)}
    # 6.3: REPORT yürütme yolu üzerinden röleyle toplayıcıya gider (derinlik kadar atlama).
    return _reply(msg, "REPORT", payload, ids, exec_depth(msg))


def handle_evaluate(state: State, node: ConceptNode, msg: Message, ids: MessageIds) -> Message:
    snap: Snapshot = msg.payload["snapshot"]
    if node._seen_query is not None and node._seen_query[0] == msg.query_id:
        E = node._seen_query[1]
    else:
        E = node_evidence(state, node, snap)
        node._seen_query = (msg.query_id, E)
    return _reply(msg, "REPORT_EVAL", {"id": node.id, "evidence": E,
                                       "parents": tuple(sorted_ids(node.semantic_parents)),
                                       "count": node.aggregate_stats.count}, ids, msg.hops)


def handle_expand(state: State, node, msg: Message, ids: MessageIds) -> list[Message]:
    out = []
    for child, branch_id, ttl in msg.payload["children"]:
        out.append(Message(msg.query_id, ids.message(), branch_id, "RECOGNIZE", msg.source_id,
                           child, ttl, msg.priority, msg.schema_version, msg.graph_version,
                           {"snapshot": msg.payload["snapshot"], "ttl0": msg.payload["ttl0"]},
                           sender_id=node.id, hops=1))
    return out


def semantic_distances(known: dict, start: str | None) -> dict:
    """start'tan bilinen anlamsal ebeveyn bağlantıları boyunca atlama uzaklıkları
    (start için 0). Kanıtı henüz bilinmeyen düğümler sınırda kalır (ötesine gidilmez)."""
    if start is None:
        return {}
    dist = {start: 0}
    frontier = [start]
    while frontier:
        nxt = []
        for n in sorted(frontier, key=id_key):
            k = known.get(n)
            if k is None or (k.evidence is None and n != start):
                continue
            for par in k.parents:
                if par not in dist:
                    dist[par] = dist[n] + 1
                    nxt.append(par)
        frontier = nxt
    return dist


# ---------------------------------------------------------------------------
# Toplayıcı
# ---------------------------------------------------------------------------
@dataclass
class Branch:
    node: str
    bound: float
    parent: str
    ttl: int
    shortcut: bool = False


class QueryState:
    """Toplayıcının sorgu durumu; sorgu bitince atılır (INV-13)."""

    def __init__(self, state: State, snap: Snapshot, qid: int, budget: float, ids: MessageIds, cost: Cost):
        self.state = state          # yalnızca ENTRY düğümüne erişmek için
        self.cfg = state.cfg
        self.entry_id = state.entry.id
        self.snap = snap
        self.qid = qid
        self.budget = budget
        self.ids = ids
        self.cost = cost
        self.known: dict[str, Known] = {}
        # Inactive nodes may still route messages, but cannot win or prune active branches.
        self.inactive = getattr(state, "inactive_concepts", ())
        self.S_best: float | None = None
        self.visits = 0
        self.outstanding = 0
        self.level = 0
        self.phase = "search"
        self.next_branches: list[Branch] = []
        self.unopened: list[Unopened] = []
        self.pruned: list[tuple] = []
        self.execution_path: list[tuple] = []
        self.shortcut_uses: list[str] = []
        self.exec_parent: dict[str, str] = {}
        self.requests: list[int] = []
        self.replies: list[int] = []
        self.best: str | None = None
        self.ttl0 = self.cfg.params.ttl
        self.entry_best: str | None = None     # aramanın en iyi adayı (anlamsal yolun girişi)
        self.entry_route = 0

    # -- yardımcılar -------------------------------------------------------------
    def _msg(self, mtype: str, dest: str, ttl: int, payload: dict, branch_id: int = 0,
             hops: int = 1) -> Message:
        payload.setdefault("ttl0", self.ttl0)
        return Message(self.qid, self.ids.message(), branch_id, mtype, self.entry_id, dest, ttl,
                       0.0, self.snap.schema_version, self.snap.version, payload,
                       sender_id=self.entry_id, hops=hops)

    def _threshold(self) -> float:
        p = self.cfg.params
        return p.T_recog if self.S_best is None else max(p.T_recog, self.S_best - p.s_min)

    def _anchor(self, parent: str) -> str | None:
        cur = parent
        while cur is not None and cur != self.entry_id:
            k = self.known.get(cur)
            if k is None:
                return None
            if k.kind == "CONCEPT":
                return cur
            cur = k.via
        return None

    def _select(self, branches: list[Branch]) -> list[Branch]:
        """Budama (7.4), tekilleştirme, TTL ve bütçe."""
        thr = self._threshold()
        dedup = self.cfg.impl.collector_dedup
        scheduled: set[str] = set()
        cands: list[Branch] = []
        for br in sorted(branches, key=lambda b: (-b.bound, id_key(b.node), id_key(b.parent))):
            if br.bound < thr:
                self.pruned.append((br.node, br.bound, thr, br.parent))
                continue
            if dedup and (br.node in self.known or br.node in scheduled):
                continue
            if br.ttl < 0:
                self.unopened.append(Unopened(br.node, br.bound, "ttl", br.parent, self._anchor(br.parent)))
                continue
            cands.append(br)
            scheduled.add(br.node)
        remaining = self.budget - self.visits
        if len(cands) > remaining:
            r = int(max(remaining, 0))
            for br in cands[r:]:
                self.unopened.append(Unopened(br.node, br.bound, "budget", br.parent, self._anchor(br.parent)))
            cands = cands[:r]
        return cands

    def _path_union(self, nodes) -> int:
        """Yürütme ağacında ENTRY'den verilen düğümlere giden yolların kenar birleşimi."""
        seen: set[str] = set()
        for u in nodes:
            v = u
            while v != self.entry_id and v not in seen:
                seen.add(v)
                v = self.exec_parent[v]
        return len(seen)

    def _open(self, to_open: list[Branch]) -> list[Message]:
        out = []
        by_parent: dict[str, list] = {}
        for br in to_open:
            bid = self.ids.branch()
            self.execution_path.append((self.level, br.parent, br.node))
            self.exec_parent.setdefault(br.node, br.parent)
            if br.shortcut:
                self.shortcut_uses.append(br.node)
            if br.parent == self.entry_id:
                m = self._msg("RECOGNIZE", br.node, br.ttl, {"snapshot": self.snap}, bid)
                self.requests.append(m.message_id)
                out.append(m)
            else:
                by_parent.setdefault(br.parent, []).append((br.node, bid, br.ttl))
        # Tam birleştirmeli sayım (yalnızca ikinci ölçü): bu düzeyin EXPAND röleleri.
        self.cost["hops_merged:EXPAND"] += self._path_union(by_parent)
        for parent in sorted(by_parent, key=id_key):
            # 6.3: EXPAND yürütme yolu üzerinden röleyle ebeveyne gider.
            out.append(self._msg("EXPAND", parent, by_parent[parent][0][2] + 1,
                                 {"children": by_parent[parent], "snapshot": self.snap},
                                 hops=self.known[parent].route))
        self.outstanding = len(to_open)
        return out

    # -- başlangıç ve mesajlar ---------------------------------------------------------
    def start(self) -> list[Message]:
        entry = self.state.entry
        ttl0 = self.cfg.params.ttl
        branches = [Branch(nid, U, self.entry_id, ttl0 - 1, nid in entry.shortcuts)
                    for nid, U in node_bounds(self.state, entry, self.snap)]
        to_open = self._select(branches)
        if not to_open:
            return self._finish_search()
        return self._open(to_open)

    def on_message(self, msg: Message) -> list[Message]:
        t = msg.message_type
        if t in ("REPORT", "ALREADY_VISITED", "REPORT_EVAL"):
            self.replies.append(msg.in_reply_to)
        if t == "REPORT":
            pl = msg.payload
            self.known[pl["id"]] = Known(pl["kind"], pl["evidence"], pl["parents"], pl["count"],
                                         pl["ttl"], self.exec_parent.get(pl["id"], self.entry_id), self.level,
                                         route=self.ttl0 - pl["ttl"])
            self.visits += 1
            self.cost["V_concept" if pl["kind"] == "CONCEPT" else "V_index"] += 1
            for child, U in pl["children"]:
                self.next_branches.append(Branch(child, U, pl["id"], pl["ttl"] - 1))
            self.outstanding -= 1
        elif t == "ALREADY_VISITED":
            self.outstanding -= 1
        elif t == "REPORT_EVAL":
            pl = msg.payload
            self.known[pl["id"]] = Known("CONCEPT", pl["evidence"], pl["parents"], pl["count"], 0, None, -1,
                                         route=msg.hops)
            self.cost["V_concept"] += 1
            self.cost["evaluations"] += 1
            self.outstanding -= 1
        else:
            raise ValueError(f"toplayıcı beklenmeyen mesaj aldı: {t}")
        if self.outstanding > 0:
            return []
        if self.phase == "search":
            # Tam birleştirmeli sayım (yalnızca ikinci ölçü): bu düzeyin REPORT röleleri.
            self.cost["hops_merged:REPORT"] += self._path_union(
                n for n, k in self.known.items() if k.level == self.level)
            return self._end_level()
        return self._evaluate_step()

    def _end_level(self) -> list[Message]:
        for nid, k in self.known.items():
            if k.kind == "CONCEPT" and k.evidence is not None and nid not in self.inactive:
                if self.S_best is None or k.evidence > self.S_best:
                    self.S_best = k.evidence
        branches, self.next_branches = self.next_branches, []
        self.level += 1
        to_open = self._select(branches)
        if not to_open:
            return self._finish_search()
        return self._open(to_open)

    def _finish_search(self) -> list[Message]:
        self.phase = "evaluate"
        concepts = [n for n, k in self.known.items() if k.kind == "CONCEPT" and n not in self.inactive]
        if concepts:
            self.best = min(concepts, key=lambda c: (-self.known[c].evidence, id_key(c)))
            self.entry_best = self.best
            self.entry_route = self.known[self.best].route
        return self._evaluate_step()

    def _evaluate_step(self) -> list[Message]:
        if self.best is None:
            self.phase = "done"
            return []
        # 6.3: EVALUATE anlamsal bağlantılar üzerinden taşınır: toplayıcıdan aramanın en
        # iyi adayına yürütme yolu, oradan anlamsal ebeveyn bağlantılarıyla hedefe.
        dist = semantic_distances(self.known, self.entry_best)
        need = sorted((a for a in dist if a not in self.known or self.known[a].evidence is None),
                      key=id_key)
        if not need:
            self.phase = "done"
            return []
        out = []
        for a in need:
            m = self._msg("EVALUATE", a, 0, {"snapshot": self.snap}, hops=self.entry_route + dist[a])
            self.requests.append(m.message_id)
            out.append(m)
        self.outstanding = len(out)
        return out

    def result(self) -> QueryResult:
        st, thr, above = status_from(self.S_best, self.unopened, self.cfg)
        ev = {n: k.evidence for n, k in self.known.items() if k.kind == "CONCEPT" and n not in self.inactive}
        res = QueryResult(self.qid, self.snap.version, st, None, None, None)
        res.evidences = ev
        res.parents = {n: k.parents for n, k in self.known.items() if k.kind == "CONCEPT"}
        res.counts = {n: k.count for n, k in self.known.items() if k.kind == "CONCEPT"}
        res.unopened = self.unopened
        res.unopened_above = above
        res.pruned = self.pruned
        res.execution_path = self.execution_path
        res.visited_concepts = sorted((n for n, k in self.known.items()
                                       if k.kind == "CONCEPT" and k.level >= 0), key=id_key)
        res.shortcut_uses = self.shortcut_uses
        res.S_best = self.S_best
        res.threshold_final = thr
        res.request_ids = self.requests
        res.reply_to = self.replies
        res.entry_best = self.entry_best
        res.entry_route = self.entry_route
        return select_result(res, self.cfg)


# ---------------------------------------------------------------------------
# Sorgu yürütme
# ---------------------------------------------------------------------------
def run_query(state: State, obs: Observation, budget: float, ids: MessageIds) -> QueryResult:
    snap = Snapshot(state, obs)
    cost = Cost()
    qs = QueryState(state, snap, ids.query(), budget, ids, cost)
    queue = deque(qs.start())
    entry_id = state.entry.id
    requests, replies = [], []
    while queue:
        msg = queue.popleft()
        if msg.graph_version != state.version or state.version != snap.version:
            raise RuntimeError("sorgu tek anlık görüntüde çalışmalı (INV-6)")
        cost.add(msg.message_type, msg.hops)
        if msg.message_type in ("RECOGNIZE", "EVALUATE"):
            requests.append(msg.message_id)
        elif msg.message_type in ("REPORT", "ALREADY_VISITED", "REPORT_EVAL"):
            replies.append(msg.in_reply_to)
        dest = msg.destination_id
        if dest == entry_id:
            queue.extend(qs.on_message(msg))
            continue
        node = state.node(dest)
        t = msg.message_type
        if t == "RECOGNIZE":
            queue.append(handle_recognize(state, node, msg, ids))
        elif t == "EXPAND":
            queue.extend(handle_expand(state, node, msg, ids))
        elif t == "EVALUATE":
            queue.append(handle_evaluate(state, node, msg, ids))
        else:
            raise ValueError(f"beklenmeyen mesaj tipi: {t}")
    if qs.phase != "done" or qs.outstanding != 0:
        raise RuntimeError("sorgu sonlanmadı (INV-8)")
    res = qs.result()
    res.request_ids = requests
    res.reply_to = replies
    res.cost = cost
    return res


def recognize(state: State, obs: Observation, ids: MessageIds, budget: float | None = None) -> QueryResult:
    """Kısmi kalan sorgu bütçe artırılarak üst sınıra kadar yinelenir (7.6);
    yinelemelerin maliyeti toplanır."""
    p = state.cfg.params
    b = p.query_budget if budget is None else budget
    total = Cost()
    attempts = 0
    while True:
        res = run_query(state, obs, b, ids)
        total.update(res.cost)
        attempts += 1
        if res.status == PARTIAL_BUDGET and b < p.budget_max:
            b = min(b * p.budget_growth, p.budget_max)
            continue
        break
    total["attempts"] += attempts
    res.cost = total
    res.attempts = attempts
    return res


def exhaustive(state: State, obs: Observation) -> QueryResult:
    """Tam arama: aynı prototipler, aynı kanıt formülü, aynı sonuç seçimi; tek fark
    bütün grafın aranması."""
    snap = Snapshot(state, obs)
    cfg = state.cfg
    res = QueryResult(-1, state.version, COMPLETED, None, None, None)
    concepts = [c for c in state.concepts() if c.id not in getattr(state, "inactive_concepts", ())]
    res.evidences = {c.id: node_evidence(state, c, snap) for c in concepts}
    res.parents = {c.id: tuple(sorted_ids(c.semantic_parents)) for c in concepts}
    res.counts = {c.id: c.aggregate_stats.count for c in concepts}
    S = max(res.evidences.values()) if concepts else None
    res.S_best = S
    res.status = COMPLETED if (S is not None and S >= cfg.params.T_recog) else NO_MATCH
    res.visited_concepts = sorted(res.evidences, key=id_key)
    cost = Cost()
    cost["V_concept"] = len(concepts)
    res.cost = cost
    return select_result(res, cfg)
