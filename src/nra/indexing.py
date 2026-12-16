"""Yönlendirme tabloları, INDEX kurulması (Bölüm 9.4) ve zarf yayını (7.2, 8.4).

Uygulama seçimi (Bölüm 17, "INDEX gruplama sezgiseli"): R-ağacı benzeri yapı.
Bir sahibin (kavram ya da ENTRY) tablosu taşınca kayıtlar iki gruba ayrılır ve
her grup yeni bir INDEX'in altına alınır; bir INDEX taşınca ikiye bölünür ve
yeni kardeş aynı tutucuya eklenir. Gruplama, toplam zarf büyüklüğünü en aza
indirmeye çalışan ikinci dereceden bölmedir (Guttman). INDEX anlamsal olarak
saydamdır: üyelerin semantic_parents'ı değişmez.
"""
from __future__ import annotations

import numpy as np

from .envelope import Envelope, hull_of
from .graph import ConceptNode, EntryNode, IndexNode, State, sorted_ids
from .ids import id_key, is_index_id
from .messages import Cost


# ---------------------------------------------------------------------------
# Zarf büyüklüğü (gruplama ölçütü)
# ---------------------------------------------------------------------------
def env_size(env: Envelope, ref_scale: np.ndarray) -> float:
    return float(np.sum((env.mu_hi - env.mu_lo) / ref_scale)
                 + np.sum(np.log(env.s_hi / env.s_lo))
                 + 0.25 * np.sum(np.log(env.nu_hi / env.nu_lo))
                 + np.sum(env.q_hi - env.q_lo))


def _ref_scale(state: State) -> np.ndarray:
    return state.background.predictive(state.schema).scale


def table_cap(state: State, node) -> int:
    p = state.cfg.params
    if isinstance(node, EntryNode):
        return p.index_capacity - p.shortcut_quota
    return p.index_capacity


def _structural_ids(node) -> list[str]:
    """Tablonun kapasiteye tabi kayıtları (ENTRY'de kısayollar hariç)."""
    if isinstance(node, EntryNode):
        return [i for i in node.routing_table.ids if i in node.mandatory]
    return list(node.routing_table.ids)


def quadratic_split(records: list[tuple[str, Envelope]], ref: np.ndarray, min_fill: int):
    recs = sorted(records, key=lambda r: id_key(r[0]))
    n = len(recs)
    sizes = [env_size(e, ref) for _, e in recs]
    best, seeds = -np.inf, (0, 1)
    for i in range(n):
        for j in range(i + 1, n):
            waste = env_size(hull_of([recs[i][1], recs[j][1]]), ref) - sizes[i] - sizes[j]
            if waste > best:
                best, seeds = waste, (i, j)
    groups = [[seeds[0]], [seeds[1]]]
    hulls = [recs[seeds[0]][1].copy(), recs[seeds[1]][1].copy()]
    rest = [k for k in range(n) if k not in seeds]
    while rest:
        for g in (0, 1):
            if len(groups[g]) + len(rest) <= min_fill:
                groups[g].extend(rest)
                for k in rest:
                    hulls[g].hull_inplace(recs[k][1])
                rest = []
                break
        if not rest:
            break
        best_k, best_diff, best_g = None, -np.inf, 0
        for k in rest:
            d = []
            for g in (0, 1):
                d.append(env_size(hull_of([hulls[g], recs[k][1]]), ref) - env_size(hulls[g], ref))
            diff = abs(d[0] - d[1])
            if diff > best_diff:
                best_k, best_diff, best_g = k, diff, (0 if d[0] < d[1] or (d[0] == d[1] and len(groups[0]) <= len(groups[1])) else 1)
        groups[best_g].append(best_k)
        hulls[best_g].hull_inplace(recs[best_k][1])
        rest.remove(best_k)
    return [[recs[k][0] for k in g] for g in groups]


# ---------------------------------------------------------------------------
# Tablo işlemleri
# ---------------------------------------------------------------------------
def _attach(state: State, holder, child_id: str, env: Envelope) -> None:
    holder.routing_table.set(child_id, env)
    state.node(child_id).routing_parents[holder.id] = None


def _detach(state: State, holder, child_id: str) -> None:
    holder.routing_table.remove(child_id)
    state.node(child_id).routing_parents.pop(holder.id, None)


def _new_index(state: State, owner_id: str, members: list[str], source, holder, cost: Cost) -> IndexNode:
    """members kayıtlarını source tablosundan alıp yeni bir INDEX altına koyar ve
    INDEX'i holder tablosuna ekler."""
    iid = state.ids.new_index_id(f"owner={owner_id}")
    idx = IndexNode(iid, state.dc, state.db, state.cfg, owner_id)
    idx.created_at = state.seq
    state.nodes[iid] = idx
    for m in members:
        env = source.routing_table.get(m)
        _detach(state, source, m)
        if isinstance(source, EntryNode):
            source.mandatory.pop(m, None)
        _attach(state, idx, m, env)
        cost.add("PROTOTYPE_UPDATE")
    idx.envelope = state.compute_envelope(idx)
    _attach(state, holder, iid, idx.envelope)
    if isinstance(holder, EntryNode):
        holder.mandatory[iid] = None
    cost.add("PROTOTYPE_UPDATE")
    cost["index_created"] += 1
    return idx


def _fix_overflow(state: State, node, cost: Cost) -> None:
    ids = _structural_ids(node)
    if len(ids) <= table_cap(state, node):
        return
    ref = _ref_scale(state)
    recs = [(i, node.routing_table.get(i)) for i in ids]
    cap = table_cap(state, node)
    min_fill = max(1, min(cap // 2, len(recs) // 2) - 1)
    g1, g2 = quadratic_split(recs, ref, min_fill)
    if isinstance(node, IndexNode):
        holder = state.node(next(iter(node.routing_parents)))
        _new_index(state, node.owner, g2, node, holder, cost)
        node.envelope = state.compute_envelope(node)
        holder.routing_table.set(node.id, node.envelope)
        cost.add("PROTOTYPE_UPDATE")
        cost["index_split"] += 1
        _fix_overflow(state, holder, cost)
    else:
        _new_index(state, node.id, g1, node, node, cost)
        _new_index(state, node.id, g2, node, node, cost)


def _index_children(state: State, node) -> list[str]:
    return [i for i in _structural_ids(node) if is_index_id(i)]


def insert_record(state: State, owner_id: str, child_id: str, env: Envelope, cost: Cost) -> None:
    """Çocuk kaydını sahibin yönlendirme yapısına ekler (gerekirse INDEX kurar)."""
    node = state.node(owner_id)
    ref = _ref_scale(state)
    while True:
        sids = _structural_ids(node)
        idx_children = [i for i in sids if is_index_id(i)]
        if sids and len(idx_children) == len(sids):
            best = min(idx_children, key=lambda i: (
                env_size(hull_of([node.routing_table.get(i), env]), ref)
                - env_size(node.routing_table.get(i), ref), id_key(i)))
            node = state.node(best)
            continue
        break
    _attach(state, node, child_id, env)
    if isinstance(node, EntryNode):
        node.mandatory[child_id] = None
    cost.add("PROTOTYPE_UPDATE")
    _fix_overflow(state, node, cost)
    # Ekleme yolundaki tutucuların zarfı bu sürümde güncellenir (Bölüm 7.2).
    propagate_envelopes(state, [child_id], cost)


def holder_under(state: State, child_id: str, owner_id: str) -> str:
    """child_id kaydını owner_id'nin yapısında tutan düğüm (sahip ya da INDEX)."""
    child = state.node(child_id)
    for h in child.routing_parents:
        if h == owner_id:
            return h
        hn = state.nodes.get(h)
        if isinstance(hn, IndexNode) and hn.owner == owner_id:
            return h
    raise KeyError(f"{child_id} kaydı {owner_id} altında bulunamadı")


def remove_record(state: State, holder_id: str, child_id: str, cost: Cost) -> list[str]:
    """Kaydı kaldırır; boşalan INDEX'leri siler, tek kayıtlı INDEX'i daraltır.
    Zarfı değişebilecek düğümleri döndürür."""
    holder = state.node(holder_id)
    _detach(state, holder, child_id)
    if isinstance(holder, EntryNode):
        holder.mandatory.pop(child_id, None)
    touched = [holder_id]
    cur = holder
    while isinstance(cur, IndexNode) and len(cur.routing_table) <= 1:
        parent = state.node(next(iter(cur.routing_parents)))
        if len(cur.routing_table) == 1:
            only = cur.routing_table.ids[0]
            env = cur.routing_table.get(only)
            _detach(state, cur, only)
            _attach(state, parent, only, env)
            if isinstance(parent, EntryNode):
                parent.mandatory[only] = None
            cost.add("PROTOTYPE_UPDATE")
        _detach(state, parent, cur.id)
        if isinstance(parent, EntryNode):
            parent.mandatory.pop(cur.id, None)
        del state.nodes[cur.id]
        state.ids.remove_index(cur.id, "boşaldı")
        cost["index_removed"] += 1
        touched = [t for t in touched if t != cur.id] + [parent.id]
        cur = parent
    propagate_envelopes(state, [t for t in touched if t in state.nodes], cost)
    return touched


# ---------------------------------------------------------------------------
# Zarf yayını
# ---------------------------------------------------------------------------
def routing_ancestors(state: State, start: list[str]) -> set[str]:
    out, stack = set(), list(start)
    entry_id = state.entry.id
    while stack:
        n = stack.pop()
        if n in out or n == entry_id or n not in state.nodes:
            continue
        out.add(n)
        stack.extend(state.nodes[n].routing_parents)
    return out


def propagate_envelopes(state: State, changed: list[str], cost: Cost) -> None:
    """Zarfları çocuklardan ebeveynlere doğru yeniden hesaplar; değişen zarfı
    bütün tutuculara PROTOTYPE_UPDATE ile yayımlar (her mesaj maliyete sayılır)."""
    S = routing_ancestors(state, changed)
    if not S:
        return
    indeg = {n: 0 for n in S}
    for n in S:
        for h in state.nodes[n].routing_parents:
            if h in indeg:
                indeg[h] += 1
    ready = sorted((n for n, d in indeg.items() if d == 0), key=id_key)
    shrink = state.cfg.impl.envelope_shrink
    while ready:
        n = ready.pop(0)
        node = state.nodes[n]
        new = state.compute_envelope(node)
        if not shrink and node.envelope is not None:
            new.hull_inplace(node.envelope)
        if node.envelope is None or not node.envelope.equals(new):
            node.envelope = new
            for h in sorted_ids(node.routing_parents):
                state.node(h).routing_table.set(n, new)
                cost.add("PROTOTYPE_UPDATE")
        for h in node.routing_parents:
            if h in indeg:
                indeg[h] -= 1
                if indeg[h] == 0:
                    ready.append(h)
        ready.sort(key=id_key)
