"""Değişmezlerin (Bölüm 12) durum düzeyindeki denetimleri.

Sorgu düzeyindeki değişmezler (INV-6, 8, 9, 10, 11, 14'ün sonuç kısmı) için
yardımcılar da buradadır; ``tests/test_invariants.py`` her birini sınar.
"""
from __future__ import annotations

import re

import numpy as np

from .envelope import Envelope
from .graph import (AuditLog, Background, ConceptNode, EntryNode, IndexNode, LinkCounter,
                    RunningMean, State, sorted_ids)
from .ids import id_key, is_concept_id, is_index_id
from .memory import EpisodeMemory, Reservoir, UnresolvedStore
from .model import ObsView, background_logp, evidence
from .stats import SuffStats


class InvariantViolation(AssertionError):
    pass


# ---------------------------------------------------------------------------
# INV-15: saklanan her sayının sayılan olayı ve okuyan kuralı
# ---------------------------------------------------------------------------
COUNTER_REGISTRY = {
    ("CONCEPT", "exclusive_stats"): ("kanonik sahibi bu düğüm olan onaylı karşılaşma (8.2)", "INV-7; etkinleşmede ve çözülmede sahiplik taşıma; birleştirme"),
    ("CONCEPT", "aggregate_stats"): ("sahip ya da sahibin atası olarak güncelleme kümesine giren karşılaşma (8.2)", "kanonik öngörü p_c (5.1); zarf; deterministik sıralama (7.5)"),
    ("CONCEPT", "spec_out"): ("B'nin alt ağına atanan yeni karşılaşma / A∖B modelinin p_0'dan iyi açıklaması (4)", "bağlantı güveni; yapısal inceleme raporu"),
    ("CONCEPT", "association_out"): ("A'nın sahip olarak bulunduğu sahne / A ile B'nin sahip olarak birlikte bulunduğu sahne (4, 8.3)", "DIRECT modunda hatırlama sıralaması (lift LCB, 11.2)"),
    ("CONCEPT", "scene_count"): ("A'nın kanonik sahip olarak bulunduğu benzersiz sahne (8.3)", "DIRECT modunda n_A (11.2)"),
    ("CONCEPT", "aggregate_scene_count"): ("A'nın alt ağında en az bir sahip bulunan benzersiz sahne (8.3)", "SUBTREE modunda n_A (11.2)"),
    ("CONCEPT", "scene_sketch"): ("A'nın sahip olarak bulunduğu sahnenin karması (KMV özeti)", "SUBTREE modunda n_AB tekilleştirmesi (11.2, 17)"),
    ("CONCEPT", "typical_evidence"): ("güçlü bölgede sahibi olduğu karşılaşmanın kanıtı", "olay belleği şaşırtıcılık önceliği (11.3)"),
    ("CONCEPT", "active_sample"): ("bu düğümde duran karşılaşma", "aday üretimi (9.2)"),
    ("CONCEPT", "unresolved"): ("belirsiz bölgede bu düğüme yazılan karşılaşma", "denetim araması; süre aşımı"),
    ("CONCEPT", "episodes"): ("dikkate değer karşılaşma (11.3)", "RECALL_EPISODES"),
    ("CONCEPT", "last_struct_op"): ("yapısal işlem", "bekleme süresi (9.1)"),
    ("CONCEPT", "created_at"): ("doğum", "rapor"),
    ("ENTRY", "shortcuts"): ("kısayolun kullanımı / aramanın alt ağında sonuçlanması (8.3)", "kısayolu tutma ya da atma"),
    ("ENTRY", "pool"): ("açıklanamayan karşılaşma", "kök adayı üretimi (9.2)"),
    ("ENTRY", "unresolved"): ("ortak atası olmayan belirsiz / kısmi ve eşik altı karşılaşma", "denetim araması"),
    ("ENTRY", "episodes"): ("açıklanamayan ya da ortak atasız karşılaşma", "rapor"),
    ("ENTRY", "hit_tracker"): ("T_tanı üstü sorgunun en iyi adayı", "kısayol seçimi"),
    ("ENTRY", "rival_pairs"): ("iki kavramın rakip kalması", "birleştirme önerisi (9.3)"),
    ("ENTRY", "shortcut_banned"): ("kısayolun düşük başarıyla atılması", "kısayol seçimi"),
    ("ENTRY", "last_struct_op"): ("yapısal işlem", "bekleme süresi"),
    ("INDEX", "last_struct_op"): ("yapısal işlem / terfi önerisi", "bekleme süresi"),
    ("INDEX", "created_at"): ("kuruluş", "rapor"),
    ("BACKGROUND", "stats"): ("her karşılaşma (3.6)", "p_0; kanıt referansı"),
    ("BACKGROUND", "N_scenes"): ("kapanan benzersiz sahne", "lift'te N"),
}
_COUNTER_TYPES = (int, float, SuffStats, LinkCounter, RunningMean, Reservoir, UnresolvedStore, EpisodeMemory)


def check_inv15(state: State) -> list[str]:
    errs = []
    objs = [("ENTRY", state.entry), ("BACKGROUND", state.background)]
    objs += [(n.kind, n) for n in state.nodes.values()]
    for kind, obj in objs:
        for name, val in vars(obj).items():
            if name.startswith("_") or name in ("id", "status", "kind", "owner", "quota"):
                continue
            is_counter = isinstance(val, _COUNTER_TYPES) and not isinstance(val, bool)
            if isinstance(val, dict) and val and isinstance(next(iter(val.values())), (int, LinkCounter)):
                is_counter = True
            if is_counter and (kind, name) not in COUNTER_REGISTRY:
                errs.append(f"INV-15: {kind}.{name} için sayılan olay/okuyan kural tanımlı değil")
    return errs


# ---------------------------------------------------------------------------
# Yapısal değişmezler
# ---------------------------------------------------------------------------
def check_inv1(state: State) -> list[str]:
    errs = []
    ids = state.ids
    allocated = [e.node_id for e in ids.log if e.event == "ALLOCATE"]
    if len(allocated) != len(set(allocated)):
        errs.append("INV-1: bir kimlik birden çok kez verilmiş")
    pat = re.compile(r"^(CONCEPT_\d+|INDEX_\d+|ENTRY-\d+)$")
    for a in allocated:
        if not pat.match(a):
            errs.append(f"INV-1: kimlik biçimi anlam taşıyor olabilir: {a}")
    for ns, prefix in (("CONCEPT", "CONCEPT_"), ("INDEX", "INDEX_")):
        nums = sorted(int(a[len(prefix):]) for a in allocated if a.startswith(prefix))
        if nums != list(range(1, len(nums) + 1)):
            errs.append(f"INV-1: {ns} numaraları ardışık değil (yeniden kullanım şüphesi)")
    for nid, node in state.nodes.items():
        st = ids.status.get(nid)
        if st != "ACTIVE":
            errs.append(f"INV-1: grafta {nid} statüsü {st}")
    for cid in state.candidates:
        if ids.status.get(cid) != "ALLOCATED":
            errs.append(f"INV-1: aday {cid} statüsü {ids.status.get(cid)}")
    for nid, st in ids.status.items():
        if st.startswith("MERGED_INTO") or st.startswith("PROMOTED_TO"):
            r = ids.resolve(nid)
            if r not in state.nodes:
                errs.append(f"INV-1: {nid} çözümlenemedi ({r})")
        if st in ("RETIRED", "REMOVED") and (nid in state.nodes or nid in state.candidates):
            errs.append(f"INV-1: emekli/silinmiş kimlik {nid} hâlâ kullanılıyor")
    return errs


def _routing_edges(state: State, with_shortcuts: bool = True):
    edges = {}
    entry = state.entry
    edges[entry.id] = [i for i in entry.routing_table.ids if with_shortcuts or i in entry.mandatory]
    for nid, n in state.nodes.items():
        edges[nid] = list(n.routing_table.ids)
    return edges


def _has_cycle(adj: dict) -> bool:
    WHITE, GRAY, BLACK = 0, 1, 2
    color = {n: WHITE for n in adj}
    for s in adj:
        if color[s] != WHITE:
            continue
        stack = [(s, iter(adj[s]))]
        color[s] = GRAY
        while stack:
            n, it = stack[-1]
            nxt = next(it, None)
            if nxt is None:
                color[n] = BLACK
                stack.pop()
                continue
            c = color.get(nxt, WHITE)
            if c == GRAY:
                return True
            if c == WHITE and nxt in adj:
                color[nxt] = GRAY
                stack.append((nxt, iter(adj[nxt])))
    return False


def check_inv2(state: State) -> list[str]:
    errs = []
    if _has_cycle(_routing_edges(state)):
        errs.append("INV-2: yönlendirme (dizin) grafında döngü")
    sem = {c.id: list(c.semantic_children) for c in state.concepts()}
    if _has_cycle(sem):
        errs.append("INV-2: özelleşme grafında döngü")
    return errs


def check_inv3(state: State) -> list[str]:
    edges = _routing_edges(state, with_shortcuts=False)
    seen, stack = set(), [state.entry.id]
    while stack:
        n = stack.pop()
        if n in seen:
            continue
        seen.add(n)
        stack.extend(edges.get(n, ()))
    return [f"INV-3: {c.id} ENTRY'den erişilemiyor" for c in state.concepts() if c.id not in seen]


def check_inv4(state: State) -> list[str]:
    p = state.cfg.params
    errs = []
    e = state.entry
    if len(e.routing_table) > p.index_capacity:
        errs.append("INV-4: ENTRY tablosu kapasiteyi aşıyor")
    if len(e.mandatory) > p.index_capacity - p.shortcut_quota or len(e.shortcuts) > p.shortcut_quota:
        errs.append("INV-4: ENTRY zorunlu/kısayol bölümü sınırı aşıyor")
    for n in state.nodes.values():
        if len(n.routing_table) > p.index_capacity:
            errs.append(f"INV-4: {n.id} tablosu {len(n.routing_table)} > {p.index_capacity}")
    return errs


def routing_subtree_concepts(state: State, nid: str) -> set[str]:
    out, stack = set(), [nid]
    while stack:
        n = stack.pop()
        node = state.nodes[n]
        if isinstance(node, ConceptNode):
            if n in out:
                continue
            out.add(n)
        stack.extend(node.routing_table.ids)
    return out


def check_envelopes(state: State) -> list[str]:
    """Zarf kopyaları güncel ve parametre düzeyinde kapsayıcı mı (INV-5'in
    parametre biçimi; bayat zarfla kesinlik iddia edilmez)."""
    errs = []
    for nid, n in state.nodes.items():
        if n.envelope is None:
            errs.append(f"INV-5: {nid} zarfı yok")
            continue
        for h in n.routing_parents:
            if not state.node(h).routing_table.get(nid).equals(n.envelope) and \
                    not state.node(h).routing_table.get(nid).contains(n.envelope):
                errs.append(f"INV-5: {h} tablosundaki {nid} zarf kopyası bayat")
        for c in routing_subtree_concepts(state, nid):
            if not n.envelope.contains_pred(state.predictive(state.concept(c))):
                errs.append(f"INV-5: {nid} zarfı {c} parametrelerini kapsamıyor")
                break
    return errs


def check_inv5_probes(state: State, observations: list) -> list[str]:
    """Rastgele gözlemlerle U_u(x) ≥ max_{c∈T_u} E(c, x)."""
    errs = []
    sch = state.schema
    pred0 = state.background.reference(sch, state.cfg)
    tol = 1e-7
    for obs in observations:
        ov = ObsView(sch, obs.x, obs.xq, obs.mask)
        lc, lb = background_logp(pred0, ov)
        E = {c.id: evidence(state.predictive(c), ov, lc, lb) for c in state.concepts()}
        holders = [state.entry] + list(state.nodes.values())
        for h in holders:
            if len(h.routing_table) == 0:
                continue
            U = h.routing_table.bounds(ov.xc, ov.mc, ov.xb, ov.mb, lc, lb, state.cfg.impl.bound_eps)
            for nid, u in zip(h.routing_table.ids, U):
                sub = routing_subtree_concepts(state, nid)
                if sub:
                    m = max(E[c] for c in sub)
                    if u < m - tol:
                        errs.append(f"INV-5: U({nid})={u:.6f} < max E={m:.6f} (tutucu {h.id})")
    return errs


def check_inv7(state: State, full: bool = True) -> list[str]:
    errs = []
    concepts = {c.id: c for c in state.concepts()}
    if full:
        au: AuditLog = state.audit
        own = {cid: SuffStats(state.D) for cid in concepts}
        valid = set(concepts) | {state.entry.id}
        for i in range(au.n):
            a = au.assign[i]
            if a not in valid:
                errs.append(f"INV-7: karşılaşma {au.obs[i]} geçersiz kanonik sahibe yazılı: {a}")
                continue
            if a in own:
                own[a].add(au.xq[i], au.mask[i])
        for cid, c in concepts.items():
            if not c.exclusive_stats.equals(own[cid]):
                errs.append(f"INV-7: {cid} exclusive_stats sahiplik kayıtlarıyla uyuşmuyor")
        tot = SuffStats(state.D)
        for i in range(au.n):
            tot.add(au.xq[i], au.mask[i])
        if not state.background.stats.equals(tot):
            errs.append("INV-7: BACKGROUND istatistiği karşılaşma kaydıyla uyuşmuyor")
    for cid, c in concepts.items():
        nodes = state.descendants(cid) | {cid}
        s = SuffStats(state.D)
        for n in sorted_ids(nodes):
            s.add_stats(concepts[n].exclusive_stats)
        if not c.aggregate_stats.equals(s):
            errs.append(f"INV-7: subtree({cid}) farklı torunların own toplamına eşit değil")
    return errs


def check_inv13(state: State) -> list[str]:
    p, im = state.cfg.params, state.cfg.impl
    errs = []
    node_types = (ConceptNode, IndexNode, EntryNode)
    for n in [state.entry] + list(state.nodes.values()):
        for name, val in vars(n).items():
            vals = val.values() if isinstance(val, dict) else (val if isinstance(val, (list, set, tuple)) else [val])
            for v in vals:
                if isinstance(v, node_types):
                    errs.append(f"INV-13: {n.id}.{name} başka bir düğüm nesnesine başvuruyor")
        if len(n.routing_table) > p.index_capacity:
            errs.append(f"INV-13: {n.id} tablosu sınırsız")
    e = state.entry
    if len(e.hit_tracker) > im.shortcut_tracker_size or len(e.rival_pairs) > im.rival_table_size:
        errs.append("INV-13: ENTRY sayaç tabloları sınırı aşıyor")
    if len(e.open_scenes) > 64:
        errs.append("INV-13: ENTRY açık sahne durumu sınırsız büyüyor")
    if len(e.pool) > p.reservoir_quota or len(e.unresolved) > p.unresolved_quota:
        errs.append("INV-13: ENTRY depoları kotayı aşıyor")
    for c in state.concepts():
        if len(c.active_sample) > p.reservoir_quota or len(c.unresolved) > p.unresolved_quota:
            errs.append(f"INV-13: {c.id} depoları kotayı aşıyor")
        if len(c.episodes) > max(p.episode_capacity, p.first_encounters_reserved):
            errs.append(f"INV-13: {c.id} olay belleği kotayı aşıyor")
        if len(c.scene_sketch.h) > c.scene_sketch.k:
            errs.append(f"INV-13: {c.id} sahne özeti sınırı aşıyor")
    return errs


def check_inv14_state(state: State) -> list[str]:
    errs = []
    for c in state.concepts():
        for x in list(c.semantic_parents) + list(c.semantic_children) + list(c.spec_out):
            if is_index_id(x):
                errs.append(f"INV-14: {c.id} özelleşme bağlantısı INDEX'e: {x}")
    return errs


def check_inv14_result(res) -> list[str]:
    errs = []
    fields = [res.best, res.reported, res.canonical_owner] + list(res.alternatives) + list(res.rivals) + list(res.Q) + list(res.M)
    for f in fields:
        if f is not None and not (is_concept_id(f) or f.startswith("ENTRY-")):
            errs.append(f"INV-14: sonuçta kavram olmayan düğüm: {f}")
        if f is not None and is_index_id(f):
            errs.append(f"INV-14: INDEX cevap olarak döndü: {f}")
    return errs


def check_inv8_result(res) -> list[str]:
    req, rep = list(res.request_ids), list(res.reply_to)
    if sorted(req) != sorted(rep):
        return [f"INV-8: istek/yanıt eşleşmiyor ({len(req)} istek, {len(rep)} yanıt)"]
    return []


def check_structural(state: State, mode: str = "full", probes: list | None = None) -> list[str]:
    """INV-12: yayından önce INV-1..INV-7 denetimi (INV-6 sorgu düzeyindedir;
    düğüm kanıtının saf fonksiyon olması yapısal olarak sağlanır)."""
    if mode == "off":
        return []
    errs = check_inv1(state) + check_inv2(state) + check_inv3(state) + check_inv4(state)
    errs += check_envelopes(state)
    if probes:
        errs += check_inv5_probes(state, probes)
    errs += check_inv7(state, full=(mode == "full"))
    errs += check_inv14_state(state)
    return errs
