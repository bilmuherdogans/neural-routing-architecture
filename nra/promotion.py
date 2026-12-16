"""INDEX'in kavrama terfisi (Bölüm 9.5).

Uygulama kararları: yalnızca bütün kayıtları kavram olan INDEX'ler sınanır;
üye kümesi değişirse sınama düşer. p_{−j} öneri anında diğer üyelerin
birleşik (tek sayımlı) verisinden, sahibin öngörüsünden alınan κ önseliyle
kurulur; p_ref,j sahibin (yoksa p_0'ın) öneri anındaki modelidir. İkisi de
eş koşulla j'nin yeni karşılaşmalarıyla sıralı güncellenir. Terfide üyelerin
sahibe bağlı özelleşme bağlantısı yeni kavrama taşınır (P→j yerine P→C→j).
"""
from __future__ import annotations

from .graph import ConceptNode, IndexNode, LinkCounter, State, sorted_ids
from .ids import id_key, is_concept_id
from .indexing import propagate_envelopes
from .messages import Cost
from .model import ObsView, SeqModel, prior_from_predictive
from .structure import recompute_aggregate_scene_count, union_stats


class PromotionTrial:
    def __init__(self, index_id: str, owner: str, members: list[str], created_at: int):
        self.index_id = index_id
        self.owner = owner
        self.members = members
        self.created_at = created_at
        self.m_model: dict[str, SeqModel] = {}
        self.r_model: dict[str, SeqModel] = {}
        self.G_sum = {m: 0.0 for m in members}
        self.N = {m: 0 for m in members}
        self.succ = {m: 0 for m in members}
        self.used: list[int] = []

    def G(self, m: str) -> float:
        return self.G_sum[m] / self.N[m] if self.N[m] else 0.0


def _owner_model(state: State, owner: str):
    if owner == state.entry.id:
        bg = state.background
        return bg.predictive(state.schema), bg.base_prior, bg.stats
    c = state.concept(owner)
    return state.predictive(c), c.birth_prior, c.aggregate_stats


def propose_promotions(state: State, cost: Cost) -> list[str]:
    p = state.cfg.params
    out = []
    for idx in sorted(state.indexes(), key=lambda n: id_key(n.id)):
        if idx.promotion is not None or state.seq - idx.last_struct_op < p.cooldown:
            continue
        members = sorted(idx.routing_table.ids, key=id_key)
        if len(members) < 2 or not all(is_concept_id(m) for m in members):
            continue
        tr = PromotionTrial(idx.id, idx.owner, members, state.seq)
        o_pred, o_prior, o_stats = _owner_model(state, idx.owner)
        birth = prior_from_predictive(o_pred, p.kappa, state.D)
        for j in members:
            others = [m for m in members if m != j]
            tr.m_model[j] = SeqModel(state.schema, birth.copy(), union_stats(state, others))
            tr.r_model[j] = SeqModel(state.schema, o_prior.copy(), o_stats.copy())
        idx.promotion = tr
        idx.last_struct_op = state.seq
        cost["promotion_trials_created"] += 1
        out.append(idx.id)
    return out


def observe_promotions(state: State, ov: ObsView, xq, mask, oid: int, update_set: list[str], cost: Cost) -> None:
    for j in update_set:
        node = state.nodes.get(j)
        if node is None:
            continue
        for h in node.routing_parents:
            idx = state.nodes.get(h)
            if not isinstance(idx, IndexNode) or idx.promotion is None:
                continue
            tr = idx.promotion
            if j not in tr.m_model:
                continue
            lm = tr.m_model[j].logpdf(ov)
            lr = tr.r_model[j].logpdf(ov)
            tr.G_sum[j] += lm - lr
            tr.N[j] += 1
            tr.succ[j] += int(lm > lr)
            tr.used.append(oid)
            tr.m_model[j].update(xq, mask)
            tr.r_model[j].update(xq, mask)
            cost["shadow_evals"] += 1


def decide_promotions(state: State) -> tuple[list[str], list[str]]:
    p = state.cfg.params
    do, drop = [], []
    for idx in sorted(state.indexes(), key=lambda n: id_key(n.id)):
        tr = idx.promotion
        if tr is None:
            continue
        if sorted(idx.routing_table.ids, key=id_key) != tr.members:
            drop.append(idx.id)
        elif all(tr.N[m] >= p.n_min and tr.G(m) > p.delta_split for m in tr.members):
            do.append(idx.id)
        elif max(tr.N.values()) >= p.trial_window:
            drop.append(idx.id)
    return do, drop


def apply_promotion(state: State, index_id: str, cost: Cost) -> str:
    idx: IndexNode = state.nodes[index_id]
    tr: PromotionTrial = idx.promotion
    p = state.cfg.params
    owner = idx.owner
    entry = state.entry
    o_pred, _, _ = _owner_model(state, owner)
    cid = state.ids.new_concept_id(f"promotion of {index_id}")
    state.ids.activate(cid, f"promoted from {index_id}")
    state.ids.promote(index_id, cid)
    C = ConceptNode(cid, state.D, state.dc, state.db, prior_from_predictive(o_pred, p.kappa, state.D), state.cfg)
    C.created_at = state.seq
    C.last_struct_op = state.seq
    # Yönlendirme: INDEX'in yerini alır.
    holder_id = next(iter(idx.routing_parents))
    holder = state.node(holder_id)
    for m, env in idx.routing_table.items():
        C.routing_table.set(m, env)
        mn = state.nodes[m]
        mn.routing_parents.pop(index_id, None)
        mn.routing_parents[cid] = None
    holder.routing_table.remove(index_id)
    del state.nodes[index_id]
    state.nodes[cid] = C
    # Anlamsal bağlantılar: P→j yerine P→C→j; sayaçlar geçen sınamalarla başlar.
    n_tot = sum(tr.N.values())
    s_tot = sum(tr.succ.values())
    for m in tr.members:
        M = state.concept(m)
        if owner != entry.id:
            P = state.concept(owner)
            M.semantic_parents.pop(owner, None)
            P.semantic_children.pop(m, None)
            P.spec_out.pop(m, None)
        M.semantic_parents[cid] = None
        C.semantic_children[m] = None
        C.spec_out[m] = LinkCounter(tr.N[m], tr.succ[m])
    if owner != entry.id:
        P = state.concept(owner)
        P.semantic_children[cid] = None
        P.spec_out[cid] = LinkCounter(n_tot, s_tot)
        C.semantic_parents[owner] = None
    C.aggregate_stats = union_stats(state, [cid])
    recompute_aggregate_scene_count(state, cid)
    C.envelope = state.compute_envelope(C)
    holder.routing_table.set(cid, C.envelope)
    C.routing_parents[holder_id] = None
    if holder_id == entry.id:
        entry.mandatory.pop(index_id, None)
        entry.mandatory[cid] = None
    propagate_envelopes(state, [cid], cost)
    state.decisions.append({"op": "promotion", "index": index_id, "concept": cid,
                            "G": {m: tr.G(m) for m in tr.members}, "N": dict(tr.N),
                            "seq": state.seq, "encounters": list(tr.used)})
    cost["promotions"] += 1
    return cid
