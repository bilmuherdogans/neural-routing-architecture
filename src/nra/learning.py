"""Hızlı öğrenme (Bölüm 8): üç bölgeli kural, tek sayım, sayaç güncellemeleri.

Sorgu bittikten sonra, sorgunun anlık görüntüsüyle çalışır. İstatistik
güncellemesi ve gerektirdiği zarf yayını aynı sürümde görünür olur (8.4).
"""
from __future__ import annotations

from dataclasses import dataclass

from .graph import ConceptNode, LinkCounter, State, sorted_ids
from .ids import id_key
from .indexing import propagate_envelopes
from .memory import Episode, PoolItem, UnresolvedItem
from .messages import Cost
from .model import evidence, posterior_predictive
from .recognition import Snapshot
from .schema import Observation
from .selection import COMPLETED, NO_MATCH, QueryResult, ancestors_known, order_key

STRONG, UNCERTAIN, UNEXPLAINED, UNRESOLVED_BELOW = "strong", "uncertain", "unexplained", "unresolved_below_T"


@dataclass
class LearnOutcome:
    zone: str
    canonical_owner: str       # kavram kimliği; sahip yoksa ENTRY kimliği (8.2)
    update_set: list
    cost: Cost


def zone_of(res: QueryResult, T: float) -> str:
    if res.status == NO_MATCH:
        return UNEXPLAINED
    if res.best is not None and res.evidence_score >= T:
        if res.status == COMPLETED and not res.rivals:
            return STRONG
        return UNCERTAIN
    return UNRESOLVED_BELOW


def common_ancestor(res: QueryResult, others_out: list | None = None) -> str | None:
    """Belirsiz bölge (8.1, 8.2): kanonik sahip = b, rakipler ve eşik üstü açılamayan
    dalların ortak atalarından en özgülü; tekil değilse deterministik sıralama (7.5).
    ``others_out`` verilirse sahibin atası olmayan diğer ortak atalar ona eklenir
    (8.2: güncellenmezler; kaç kez oluştuğu sayaçla raporlanır)."""
    parents = res.parents

    def anc_self(c):
        return ancestors_known(parents, c) | {c}

    sets = [anc_self(res.best)] + [anc_self(c) for c in res.rivals]
    for u in res.unopened_above:
        sets.append(anc_self(u.anchor) if u.anchor is not None else set())
    common = set.intersection(*sets) if sets else set()
    common = {c for c in common if c in res.evidences}
    if not common:
        return None
    most_specific = [c for c in common
                     if not any(c in ancestors_known(parents, d) for d in common if d != c)]
    most_specific.sort(key=order_key(res.evidences, res.counts))
    owner = most_specific[0]
    if others_out is not None:
        covered = ancestors_known(parents, owner) | {owner}
        others_out.extend(sorted_ids(common - covered))
    return owner


def semantic_distances(parents: dict, start: str | None) -> dict:
    """start'tan bilinen anlamsal ebeveyn bağlantıları boyunca atlama uzaklıkları."""
    if start is None:
        return {}
    dist = {start: 0}
    frontier = [start]
    while frontier:
        nxt = []
        for n in frontier:
            for par in parents.get(n, ()):
                if par not in dist:
                    dist[par] = dist[n] + 1
                    nxt.append(par)
        frontier = nxt
    return dist


def update_set_of(res: QueryResult, node: str) -> list[str]:
    return sorted_ids(ancestors_known(res.parents, node) | {node})


def _spec_success(state: State, A: ConceptNode, B: ConceptNode, snap: Snapshot) -> bool:
    """Özelleşme A→B denemesinin başarısı: A'nın B dışındaki istatistiklerinden
    kurulan model gözlemi referanstan (p_0) iyi açıklar mı (Bölüm 4)."""
    stats = A.aggregate_stats.minus(B.aggregate_stats)
    pred = posterior_predictive(state.schema, A.birth_prior, stats)
    return evidence(pred, snap.ov, snap.logp0_c, snap.logp0_b) > 0.0


def _space_saving(table: dict, key, cap: int) -> None:
    if key in table:
        table[key] += 1
    elif len(table) < cap:
        table[key] = 1
    else:
        victim = min(table, key=lambda k: (table[k], str(k)))
        c = table.pop(victim)
        table[key] = c + 1


def apply_stats(state: State, update_set: list[str], assignment: str | None, xq, mask) -> None:
    for cid in update_set:
        c = state.concept(cid)
        c.aggregate_stats.add(xq, mask)
        c._pred = None
    if assignment is not None:
        state.concept(assignment).exclusive_stats.add(xq, mask)


def learn(state: State, obs: Observation, res: QueryResult, snap: Snapshot, rng, shadow_hook=None) -> LearnOutcome:
    cfg = state.cfg
    p, im = cfg.params, cfg.impl
    cost = Cost()
    entry = state.entry
    zone = zone_of(res, p.T_recog)
    ev = res.evidences
    if zone == STRONG:
        assignment = res.canonical_owner
        U = update_set_of(res, assignment)
    elif zone == UNCERTAIN:
        others: list = []
        msca = common_ancestor(res, others)
        assignment = msca if msca is not None else entry.id
        U = update_set_of(res, msca) if msca is not None else []
        if others:
            cost["uncertain_non_owner_common_ancestor_events"] += 1
            cost["uncertain_non_owner_common_ancestor_nodes"] += len(others)
    else:
        assignment = entry.id
        U = []

    # 0.2 (P2): "aynı şey" işareti. Bağlıysa gözlem o kavramın üyesidir; bağlı değilse ve
    # tanıma işaretsiz bir kavramı güçlü bölgede bulduysa işaret ona bağlanır; aksi halde
    # gözlem işaretiyle birlikte havuza gider (kendi kümesini kurar).
    from .config import ext_of
    link = getattr(obs, "link", None) if ext_of(cfg).links else None
    if link is not None:
        from .extensions import link_free, links_of, resolve_link
        bound = resolve_link(state, link)
        if bound is None and zone == STRONG and link_free(state, assignment):
            links_of(state)[link] = assignment
            bound = assignment
        if bound is not None:
            zone, assignment = STRONG, bound
            U = sorted_ids(state.ancestors(bound) | {bound})
            if bound not in ev:
                from .recognition import node_evidence
                ev = dict(ev)
                ev[bound] = node_evidence(state, state.concept(bound), snap)
            cost["link_forced"] += 1
        else:
            zone, assignment, U = UNEXPLAINED, entry.id, []

    # Gölge değerlendirmeler: modeller güncellenmeden önce ölçülür (9.1).
    if shadow_hook is not None:
        shadow_hook(state, obs, snap, U, assignment, zone)

    # Özelleşme sayaçları: B'nin alt ağına atanan yeni karşılaşma (anlık görüntüyle).
    Uset = set(U)
    for bid in U:
        B = state.concept(bid)
        for aid in sorted_ids(B.semantic_parents):
            if aid not in Uset:
                continue
            A = state.concept(aid)
            counter = A.spec_out.setdefault(bid, LinkCounter())
            counter.trials += 1
            if _spec_success(state, A, B, snap):
                counter.successes += 1

    # Kısayol sayaçları: kullanımda deneme, arama alt ağında sonuçlandıysa başarı.
    for sc in res.shortcut_uses:
        if sc in entry.shortcuts:
            counter = entry.shortcuts[sc]  # not "link": that name holds the observation's 0.2 token
            counter.trials += 1
            if res.best is not None and (res.best == sc or sc in res.ancestors_best):
                counter.successes += 1
    if res.best is not None and res.evidence_score is not None and res.evidence_score >= p.T_recog:
        _space_saving(entry.hit_tracker, res.best, im.shortcut_tracker_size)

    # Episodik öncelikler güncellemeden önceki tipik kanıtla hesaplanır.
    item_kw = dict(observation_id=obs.observation_id, encounter_id=obs.encounter_id,
                   scene_id=obs.scene_id, timestamp=obs.timestamp)
    if zone == STRONG:
        c = state.concept(assignment)
        Ea = ev[assignment]
        if c.episodes.wants_first():
            c.episodes.add(Episode(**item_kw, evidence=Ea, priority=float("inf"), kind="first",
                                   permanent=True, model_version=state.version), state.loss)
        elif c.typical_evidence.n > 0:
            surprise = c.typical_evidence.mean - Ea
            if surprise > im.episode_surprise_margin:
                c.episodes.add(Episode(**item_kw, evidence=Ea, priority=surprise, kind="surprise",
                                       permanent=False, model_version=state.version), state.loss)
        c.typical_evidence.add(Ea)
        c.active_sample.add(PoolItem(obs.observation_id, obs.encounter_id, obs.scene_id,
                                     obs.xq.copy(), obs.mask.copy()), rng, state.loss)
    elif zone == UNCERTAIN:
        for r in res.rivals:
            pair = tuple(sorted((res.best, r), key=id_key))
            _space_saving(entry_rivals(entry), pair, im.rival_table_size)
        target = state.concept(assignment) if assignment != entry.id else entry
        Ea = ev.get(assignment)
        if isinstance(target, ConceptNode) and target.typical_evidence.n > 0 and Ea is not None:
            prio = target.typical_evidence.mean - Ea
        else:
            prio = -(res.S_best if res.S_best is not None else 0.0)
        target.episodes.add(Episode(**item_kw, evidence=Ea, priority=prio, kind="uncertain",
                                    permanent=False, model_version=state.version), state.loss)
        reason = "uncertain" if assignment != entry.id else "no_common_ancestor"
        target.unresolved.add(UnresolvedItem(**item_kw, xq=obs.xq.copy(), mask=obs.mask.copy(),
                                             x=obs.x.copy(), assigned_to=assignment,
                                             created_at=state.seq, reason=reason), state.loss)
    elif zone == UNEXPLAINED:
        entry.pool.add(PoolItem(obs.observation_id, obs.encounter_id, obs.scene_id,
                                obs.xq.copy(), obs.mask.copy(), link), rng, state.loss)
        prio = -(res.S_best if res.S_best is not None else -1e9)
        entry.episodes.add(Episode(**item_kw, evidence=res.S_best, priority=prio, kind="unexplained",
                                   permanent=False, model_version=state.version), state.loss)
    else:  # kısmi arama ve kanıt T_tanı'nın altında: çözülmemiş, havuza girmez
        entry.unresolved.add(UnresolvedItem(**item_kw, xq=obs.xq.copy(), mask=obs.mask.copy(),
                                            x=obs.x.copy(), assigned_to=entry.id,
                                            created_at=state.seq, reason="partial_below_T"), state.loss)

    # 8.2: exclusive yalnızca kanonik sahipte, aggregate sahip ve bütün atalarında birer kez.
    apply_stats(state, U, assignment if assignment != entry.id else None, obs.xq, obs.mask)
    if U:
        # 6.3: CONFIRM anlamsal bağlantılar üzerinden taşınır: toplayıcıdan aramanın en
        # iyi adayına yürütme yolu, oradan anlamsal ebeveyn bağlantılarıyla hedefe.
        dist = semantic_distances(res.parents, res.entry_best)
        hops = sum(res.entry_route + dist.get(x, 1) for x in U)
        cost.add("CONFIRM", hops, n=len(U))
    state.background.update(obs.xq, obs.mask)
    state.audit.append(obs.observation_id, obs.xq, obs.mask, assignment)
    if U:
        propagate_envelopes(state, U, cost)
    # Çağrışım ve sahne sayaçları: sahnedeki kanonik sahipler (8.3).
    if assignment != entry.id:
        entry_scene(entry, obs.scene_id)[assignment] = None
    state.seq += 1
    state.version += 1
    return LearnOutcome(zone, assignment, U, cost)


def entry_rivals(entry) -> dict:
    return entry.rival_pairs


def entry_scene(entry, scene_id: int) -> dict:
    return entry.open_scenes.setdefault(scene_id, {})


def close_scene(state: State, scene_id: int, cost: Cost) -> list[str]:
    """Sahne kapandığında çağrışım ve sahne sayaçları (8.3). Sayaçlar yalnızca
    kanonik sahipler arasında tutulur; aynı kavramın bir sahnedeki birden çok
    karşılaşması bir kez sayılır."""
    entry = state.entry
    members = entry.open_scenes.pop(scene_id, {})
    state.background.N_scenes += 1
    resolved = {state.ids.resolve(m) for m in members}
    present = sorted_ids(m for m in resolved if m in state.nodes)
    # 8.3: scene_count sahnedeki her sahip için bir kez; aggregate_scene_count, sahiplerin
    # ata kümelerinin birleşimindeki (sahipler dahil) her düğüm için bir kez.
    agg = set()
    for a in present:
        agg.add(a)
        agg |= state.ancestors(a)
    for u in sorted_ids(agg):
        state.concept(u).aggregate_scene_count += 1
    for a in present:
        A = state.concept(a)
        A.scene_count += 1
        A.scene_sketch.add_scene(scene_id)
        for link in A.association_out.values():
            link.trials += 1
        for b in present:
            if b == a:
                continue
            link = A.association_out.get(b)
            if link is None:
                # Bağlantı ilk birlikte görülmede açılır; A'nın önceki sahneleri deneme sayılır.
                link = LinkCounter(trials=A.scene_count, successes=0)
                A.association_out[b] = link
            link.successes += 1
        cost["association_updates"] += 1
    state.version += 1
    return present
