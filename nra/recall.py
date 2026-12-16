"""Hatırlama (Bölüm 11; şartname 0.1.0).

RECALL bir kavram düğümünden başlar; v0.1'de tek tetikleyici tanımadır.

Çağrışım hatırlamasının iki modu vardır (11.2):

* ``DIRECT``  — üyelik: A'nın doğrudan sahip olduğu karşılaşmalar. n_A = scene_count,
  n_AB = A→B çağrışım sayacı (A ile B'nin SAHİP olarak birlikte bulunduğu sahneler).
* ``SUBTREE`` — üyelik: A ile bütün benzersiz torunlarının karşılaşmaları.
  n_A = aggregate_scene_count, n_AB = iki alt ağdan da en az bir sahip bulunan
  benzersiz sahneler. Çift sayaçları toplanmaz; sahne tekilleştirmesi sahiplerin
  birleştirilebilir KMV özetleriyle yapılır (Bölüm 17). Özet kesildiyse sonuç
  "yaklaşık" işaretlenir.

Bir lift hesabındaki n_A, n_B, n_AB aynı modun üyelik tanımıyla ölçülür; A ile B
arasında ata-torun ilişkisi varsa çağrışım hesaplanmaz; yanıt modunu belirtir.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from .config import LIFT_Z
from .graph import State, sorted_ids
from .ids import id_key
from .memory import SceneSketch, intersection_size
from .messages import Cost


def lift_lcb(n_ab: float, n_a: float, n_b: float, N: float, rule: str = "two_by_two_0.1.0",
             half: float = 0.5) -> tuple[float, float, bool]:
    """(L, LCB, karekök içi kırpıldı mı).

    0.1.0 (11.2): a = n_AB + 0.5, b = n_A − n_AB + 0.5, c = n_B − n_AB + 0.5,
    d = N − n_A − n_B + n_AB + 0.5, N' = a + b + c + d, L = a·N'/((a+b)(a+c)),
    SE = sqrt(1/a − 1/(a+b) − 1/(a+c) + (2·L − 1)/N'), LCB = exp(ln L − 1.645·SE).
    Güven düzeyi parametre değildir (13); başka formül yoktur."""
    if rule != "two_by_two_0.1.0":
        raise NotImplementedError(f"lift formülü '{rule}' tanımlı değil; 0.1.0'da tek formül vardır (11.2)")
    a = n_ab + half
    b = max(n_a - n_ab, 0.0) + half
    c = max(n_b - n_ab, 0.0) + half
    d = max(N - n_a - n_b + n_ab, 0.0) + half
    Np = a + b + c + d
    L = a * Np / ((a + b) * (a + c))
    v = 1.0 / a - 1.0 / (a + b) - 1.0 / (a + c) + (2.0 * L - 1.0) / Np
    se = math.sqrt(max(v, 0.0))
    return L, math.exp(math.log(L) - LIFT_Z * se), v < 0


@dataclass
class AssociationHit:
    concept_id: str
    lift: float
    lcb: float
    n_ab: float
    n_a: int
    n_b: int
    p_b_given_a: float | None   # yönlü sayaçtan (Beta önseliyle); yalnızca DIRECT
    ring: int
    mode: str
    approximate: bool
    se_clipped: bool


def _related(state: State, a: str, b: str) -> bool:
    return b in state.ancestors(a) or a in state.ancestors(b)


def _direct(state: State, cid: str, cost: Cost, rings: int) -> list[AssociationHit]:
    p, rules = state.cfg.params, state.cfg.rules
    N = state.background.N_scenes            # BACKGROUND anlık görüntüsünden, pakette taşınır
    answered, frontier, hits = {cid}, [cid], []
    for ring in range(1, rings + 1):
        nxt = []
        for a in frontier:
            A = state.concept(a)
            for b in sorted(A.association_out, key=id_key):
                if b in answered or b not in state.nodes or _related(state, cid, b):
                    continue
                answered.add(b)
                cost.add("RECALL_ASSOCIATIONS", 1)            # çağrışım bağlantısı: 1 atlama
                n_b = state.concept(b).scene_count             # B yanıtına ekler
                cost.add("RECALL_ASSOCIATIONS_REPLY", 1)
                link = A.association_out[b]
                L, lcb, clipped = lift_lcb(link.successes, A.scene_count, n_b, N, rules.lift_interval,
                                           rules.lift_pseudocount)
                hits.append(AssociationHit(b, L, lcb, link.successes, A.scene_count, n_b,
                                           link.mean(p.link_alpha, p.link_beta), ring, "DIRECT", False,
                                           clipped))
                nxt.append(b)
        frontier = nxt
    return hits


def _subtree_sketch(state: State, cid: str, cost: Cost) -> SceneSketch:
    """Alt ağdaki sahiplerin özetlerini anlamsal çocuk bağlantılarıyla toplar."""
    k = state.cfg.impl.subtree_sketch_k
    dist = {cid: 0}
    frontier = [cid]
    while frontier:
        nxt = []
        for n in frontier:
            for ch in sorted_ids(state.concept(n).semantic_children):
                if ch not in dist:
                    dist[ch] = dist[n] + 1
                    nxt.append(ch)
        frontier = nxt
    for n, d in dist.items():
        if n != cid:
            cost.add("RECALL_SUBTREE_COLLECT", d)
            cost.add("RECALL_SUBTREE_REPLY", d)
    return SceneSketch.union([state.concept(n).scene_sketch for n in dist], k)


def _subtree(state: State, cid: str, cost: Cost) -> list[AssociationHit]:
    rules = state.cfg.rules
    k = state.cfg.impl.subtree_sketch_k
    N = state.background.N_scenes
    A = state.concept(cid)
    sub_a = sorted_ids(state.descendants(cid) | {cid})
    S_a = _subtree_sketch(state, cid, cost)
    cands = set()
    for o in sub_a:
        for j in state.concept(o).association_out:
            if j in state.nodes:
                cands.add(j)
                cands |= state.ancestors(j)
    excluded = set(sub_a) | state.ancestors(cid)
    hits = []
    for b in sorted_ids(cands - excluded):
        if _related(state, cid, b):
            continue
        B = state.concept(b)
        cost.add("RECALL_ASSOCIATIONS", 1)
        S_b = _subtree_sketch(state, b, cost)
        cost.add("RECALL_ASSOCIATIONS_REPLY", 1)
        n_ab, exact = intersection_size(S_a, S_b, k)
        if n_ab <= 0:
            continue
        approx = (not exact) or A.aggregate_scene_approx or B.aggregate_scene_approx
        L, lcb, clipped = lift_lcb(n_ab, A.aggregate_scene_count, B.aggregate_scene_count, N,
                                   rules.lift_interval, rules.lift_pseudocount)
        hits.append(AssociationHit(b, L, lcb, n_ab, A.aggregate_scene_count, B.aggregate_scene_count,
                                   None, 1, "SUBTREE", approx, clipped))
    return hits


def recall_associations(state: State, cid: str, cost: Cost, rings: int = 1,
                        mode: str = "DIRECT") -> dict:
    """RECALL_ASSOCIATIONS. Yanıt hangi modla hesaplandığını belirtir; DIRECT modu
    genel bir kavramda alt kavramların sahnelerini içermediğini açıkça söyler."""
    cid = state.ids.resolve(cid)
    if mode == "DIRECT":
        hits = _direct(state, cid, cost, rings)
    elif mode == "SUBTREE":
        hits = _subtree(state, cid, cost)
    else:
        raise ValueError("mod DIRECT ya da SUBTREE olmalı")
    hits.sort(key=lambda h: (-h.lcb, id_key(h.concept_id)))
    has_desc = bool(state.concept(cid).semantic_children)
    return {"concept_id": cid, "mode": mode, "hits": hits,
            "approximate": any(h.approximate for h in hits),
            "subtree_included": mode == "SUBTREE",
            "note": ("DIRECT modu yalnızca bu kavramın doğrudan sahip olduğu karşılaşmaları kapsar; "
                     "alt kavramların sahneleri dahil değildir.") if (mode == "DIRECT" and has_desc) else ""}


def recall_episodes(state: State, cid: str, cost: Cost) -> dict:
    """RECALL_EPISODES: olay belleğindeki kayıtlar; eksiksizlik iddia edilmez (11.3).
    Birleşmiş bir kimlik istenirse kalan kavramın kayıtları ile eski kimliğin arşivdeki
    ilk olay kayıtları birlikte döner."""
    requested = cid
    archived = state.ids.archive.get(requested)
    cid = state.ids.resolve(cid)
    c = state.concept(cid)
    cost.add("RECALL_EPISODES", 0)            # yerel
    cost.add("RECALL_EPISODES_REPLY", 0)
    eps = sorted(c.episodes.episodes, key=lambda e: (e.timestamp, e.observation_id))

    def fmt(e):
        return {"observation_id": e.observation_id, "scene_id": e.scene_id, "timestamp": e.timestamp,
                "kind": e.kind, "evidence": e.evidence, "priority": e.priority,
                "model_version": e.model_version}
    out = {
        "requested_id": requested,
        "concept_id": cid,
        "total_encounters": c.aggregate_stats.count,
        "exclusive_encounters": c.exclusive_stats.count,
        "stored_episodes": len(eps),
        "complete_history": False,   # sınırlı örnek belleği eksiksiz geçmiş değildir
        "episodes": [fmt(e) for e in eps],
    }
    if archived is not None:
        out["archived_first_episodes"] = [fmt(e) for e in archived["first_episodes"]]
        out["merged_into"] = archived["merged_into"]
    return out
