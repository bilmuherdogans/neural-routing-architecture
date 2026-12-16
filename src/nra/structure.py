"""Yapısal değişikliklerin ortak yardımcıları (tek sayım, atama taşıma, kavram ekleme)."""
from __future__ import annotations

from .envelope import Envelope
from .graph import ConceptNode, LinkCounter, State, sorted_ids
from .indexing import insert_record, propagate_envelopes
from .messages import Cost
from .model import Prior
from .stats import SuffStats


def union_stats(state: State, ids: list[str]) -> SuffStats:
    """∪ alt ağların istatistiği, her torun bir kez (Bölüm 8.2, tek sayım)."""
    nodes = set()
    for i in ids:
        nodes.add(i)
        nodes |= state.descendants(i)
    tot = SuffStats(state.D)
    for n in sorted_ids(nodes):
        tot.add_stats(state.concept(n).exclusive_stats)
    return tot


def recompute_subtree(state: State, cid: str) -> None:
    c = state.concept(cid)
    c.aggregate_stats = union_stats(state, [cid])
    c._pred = None


def update_set(state: State, node_id: str) -> set[str]:
    """Kanonik sahibin güncelleme kümesi: kendisi ve bütün anlamsal ataları (8.2)."""
    if node_id == state.entry.id:
        return set()
    return state.ancestors(node_id) | {node_id}


def move_assignment(state: State, oid: int, old: str, new: str, xq, mask, cost: Cost) -> list[str]:
    """Bir karşılaşmanın sahipliğini yeni kanonik sahibe taşır; ikinci kez eklemez
    (Bölüm 8.2). Değişen kavramları döndürür."""
    old_set, new_set = update_set(state, old), update_set(state, new)
    for c in sorted_ids(old_set - new_set):
        state.concept(c).aggregate_stats.sub(xq, mask)
        state.concept(c)._pred = None
    for c in sorted_ids(new_set - old_set):
        state.concept(c).aggregate_stats.add(xq, mask)
        state.concept(c)._pred = None
    if old != state.entry.id:
        state.concept(old).exclusive_stats.sub(xq, mask)
    if new != state.entry.id:
        state.concept(new).exclusive_stats.add(xq, mask)
    state.audit.move(oid, new)
    cost["assignment_moves"] += 1
    return sorted_ids((old_set ^ new_set) | ({old, new} - {state.entry.id}))


def new_concept(state: State, cid: str, birth_prior: Prior, parents: list[str]) -> ConceptNode:
    c = ConceptNode(cid, state.D, state.dc, state.db, birth_prior, state.cfg)
    c.created_at = state.seq
    c.last_struct_op = state.seq
    state.nodes[cid] = c
    for p in parents:
        c.semantic_parents[p] = None
        P = state.concept(p)
        P.semantic_children[cid] = None
        P.spec_out.setdefault(cid, LinkCounter())
    return c


def place_in_routing(state: State, cid: str, cost: Cost) -> None:
    """Yeni kavramın kaydını bütün anlamsal ebeveynlerinin (kök ise ENTRY'nin)
    yönlendirme yapısına ekler ve zarfları yayımlar."""
    c = state.concept(cid)
    c._pred = None
    c.envelope = state.compute_envelope(c)
    owners = sorted_ids(c.semantic_parents) if c.semantic_parents else [state.entry.id]
    for o in owners:
        insert_record(state, o, cid, c.envelope, cost)
    propagate_envelopes(state, [cid], cost)


def recompute_aggregate_scene_count(state: State, cid: str) -> None:
    """Yapısal değişiklikten sonra alt ağın sahne sayısı, sahiplerin KMV özetlerinin
    birleşiminden yeniden türetilir; özet kesildiyse değer yaklaşıktır ve işaretlenir."""
    from .memory import SceneSketch
    nodes = sorted_ids(state.descendants(cid) | {cid})
    k = state.cfg.impl.subtree_sketch_k
    u = SceneSketch.union([state.concept(n).scene_sketch for n in nodes], k)
    c = state.concept(cid)
    c.aggregate_scene_count = int(round(u.estimate_size()))
    c.aggregate_scene_approx = bool(u.truncated)
