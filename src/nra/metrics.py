"""Bölüm 15.2 ölçümleri. Gerçek kategoriler yalnızca deney düzeneğinde bilinir;
burada kullanılan ``truth`` sözlüğü (observation_id → kategori) NRA'ya verilmez."""
from __future__ import annotations

from collections import Counter, defaultdict

import numpy as np

from .harness import equivalent
from .ids import id_key
from .selection import NO_MATCH


def concept_majority(state, truth: dict) -> dict:
    """Her kavramın alt ağına atanmış karşılaşmaların çoğunluk kategorisi."""
    own = defaultdict(Counter)
    au = state.audit
    for i in range(au.n):
        a = au.assign[i]
        if a in state.nodes:
            own[a][truth[int(au.obs[i])]] += 1
    out = {}
    for c in state.concepts():
        cnt = Counter(own[c.id])
        for d in state.descendants(c.id):
            cnt.update(own[d])
        if cnt:
            out[c.id] = cnt.most_common(1)[0][0]
    return out


def own_majority(state, truth: dict) -> dict:
    own = defaultdict(Counter)
    au = state.audit
    for i in range(au.n):
        a = au.assign[i]
        if a in state.nodes:
            own[a][truth[int(au.obs[i])]] += 1
    return {c: cnt.most_common(1)[0][0] for c, cnt in own.items() if cnt}


def dcr(state, truth: dict) -> dict:
    """DCR = gereksiz oluşturulmuş kavram kimlikleri / toplam yeni kavram oluşturma.
    Doğumda üyelerin çoğunluk kategorisi, o anda etkin başka bir kavramın doğum
    kategorisiyle aynıysa oluşturma gereksiz sayılır (yaklaşım; raporda belirtilir)."""
    births = [d for d in state.decisions if d["op"] == "birth"]
    active_cat: dict = {}
    merged_into = {}
    for e in state.ids.log:
        if e.event == "MERGED_INTO":
            merged_into[e.node_id] = e.seq
    unnecessary = 0
    seen_cats = Counter()
    for d in births:
        cats = Counter(truth[o] for o in d["members"])
        cat = cats.most_common(1)[0][0]
        if seen_cats[cat] > 0:
            unnecessary += 1
        seen_cats[cat] += 1
    final = Counter(own_majority(state, truth).values())
    dup_final = sum(v - 1 for v in final.values() if v > 1)
    return {"births": len(births), "unnecessary_at_birth": unnecessary,
            "DCR": unnecessary / len(births) if births else 0.0,
            "duplicate_concepts_final": dup_final,
            "categories_with_concept": len(final)}


def true_accuracy(system, world, records, mapping: dict) -> dict:
    """Gerçek kategori doğruluğu, tam aramaya göre doğruluktan ayrı (Bölüm 15.2)."""
    strict = lenient = n = 0
    strict_ex = 0
    for rec in records:
        if rec.true_category is None or rec.true_category < 0:
            continue
        obs = system.observation(rec)
        r = system.recognize(obs, count_cost=False)
        e = system.exhaustive(obs)
        k = rec.true_category
        n += 1
        anc = set(world.ancestors(k)) | {k}
        if r.best is not None and r.status != NO_MATCH and mapping.get(r.best) == k:
            strict += 1
        if e.best is not None and e.status != NO_MATCH and mapping.get(e.best) == k:
            strict_ex += 1
        rep = r.reported if r.reported is not None else None
        if rep is not None and mapping.get(rep) in anc:
            lenient += 1
    return {"n": n, "acc_best_strict": strict / max(n, 1), "acc_exhaustive_strict": strict_ex / max(n, 1),
            "acc_reported_lenient": lenient / max(n, 1)}


def wrong_existing(system, world, truth: dict, mapping: dict) -> dict:
    """Yanlış mevcut kavram: gerçek kategorisi için kavram yokken, kategori ya da
    atası olmayan bir kavrama güçlü bölgede eklenen karşılaşmaların oranı (son
    durumdaki eşlemeyle yaklaşık)."""
    have = set(mapping.values())
    bad = tot = 0
    for h in system.history:
        k = truth[h["obs"]]
        if k in have or h["zone"] != "strong":
            continue
        tot += 1
        anc = set(world.ancestors(k)) | {k}
        if mapping.get(h["canonical_owner"]) not in anc:
            bad += 1
    return {"novel_strong": tot, "wrong_existing": bad, "rate": bad / max(tot, 1)}


def recall_at_1(system, records, budget) -> dict:
    """Recall@1 = doğru ilk aday / değerlendirilen bilinen kavram sorguları (tam aramaya göre)."""
    ok = n = 0
    V, M, H, att = [], [], [], []
    for rec in records:
        obs = system.observation(rec)
        e = system.exhaustive(obs)
        if e.status == NO_MATCH:
            continue
        r = system.recognize(obs, budget=budget, count_cost=False)
        n += 1
        ok += int(r.best == e.best)
        V.append(r.cost.V_total)
        M.append(r.cost.messages)
        H.append(r.cost.hops)
        att.append(r.attempts)
    return {"n": n, "recall@1": ok / max(n, 1), "V_mean": float(np.mean(V)) if V else 0.0,
            "msg_mean": float(np.mean(M)) if M else 0.0, "hops_mean": float(np.mean(H)) if H else 0.0,
            "attempts_mean": float(np.mean(att)) if att else 0.0}


def memory_report(state) -> dict:
    concepts = state.concepts()
    return {
        "pool_items": sum(len(c.active_sample) for c in concepts) + len(state.entry.pool),
        "unresolved_items": sum(len(c.unresolved) for c in concepts) + len(state.entry.unresolved),
        "episodes": sum(len(c.episodes) for c in concepts) + len(state.entry.episodes),
        "association_links": sum(len(c.association_out) for c in concepts),
        "routing_records": sum(len(n.routing_table) for n in state.nodes.values()) + len(state.entry.routing_table),
        "loss": dict(state.loss),
    }


def structure_report(state) -> dict:
    ops = Counter(d["op"] for d in state.decisions)
    concepts = state.concepts()
    depth = {}

    def d(cid):
        if cid not in depth:
            ps = state.concept(cid).semantic_parents
            depth[cid] = 0 if not ps else 1 + max(d(p) for p in ps)
        return depth[cid]
    weak = sum(1 for c in concepts for b, l in c.spec_out.items()
               if l.trials >= 20 and l.successes / l.trials < 0.5)
    return {"concepts": len(concepts), "index_nodes": len(state.indexes()),
            "roots": len(state.roots()), "max_depth": max((d(c.id) for c in concepts), default=0),
            "multi_parent": sum(1 for c in concepts if len(c.semantic_parents) > 1),
            "ops": dict(ops), "candidates_active": len(state.candidates),
            "retired_ids": sum(1 for v in state.ids.status.values() if v == "RETIRED"),
            "weak_specialization_links": weak}
