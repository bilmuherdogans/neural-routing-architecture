"""A/B kararı için ölçüm: şimdiki davranışın (sahne kapanışındaki sahiplik + KMV özeti) sahne ve
çağrışım sayaçları, ŞİMDİKİ kanonik sahipliğe göre kesin değerlerden ne kadar sapıyor?

Yalnızca geliştirme dünyaları (tohum 1000-1003, 100 kategori, 10.000 karşılaşma). Kesin değerler,
deney düzeneğinin eksiksiz karşılaşma kaydından (modelin dışında) ve akıştaki sahne kimliklerinden kurulur.
"""
import json
import os
import sys
import time
from collections import Counter, defaultdict

ROOT = __import__("os").path.abspath(__import__("os").path.join(__import__("os").path.dirname(__file__), *[".."] * 2))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "src"))

import numpy as np

from nra import Config
from nra.recall import lift_lcb
from nra.system import System
from nra.world import Stream, WorldConfig, make_world


def summarize(pairs):
    """pairs: [(model, kesin)]"""
    if not pairs:
        return {"n": 0}
    m = np.array([p[0] for p in pairs], float)
    e = np.array([p[1] for p in pairs], float)
    d = np.abs(m - e)
    return {"n": len(pairs), "exact_match_frac": round(float(np.mean(d == 0)), 4),
            "sum_model": float(m.sum()), "sum_exact": float(e.sum()),
            "weighted_rel_err": round(float(d.sum() / max(e.sum(), 1.0)), 4),
            "mean_rel_err": round(float(np.mean(d / np.maximum(e, 1.0))), 4),
            "max_abs_err": float(d.max()),
            "model_gt_exact_frac": round(float(np.mean(m > e)), 4),
            "model_lt_exact_frac": round(float(np.mean(m < e)), 4)}


def run(seed, n_enc=10000, N=100):
    t0 = time.time()
    w = make_world(WorldConfig(n_categories=N), seed=seed)
    cfg = Config(seed=seed).with_impl(verify_structural="cheap", verify_probes=2)
    s = System(w.schema, cfg)
    scene_of = {}
    n_scenes = 0
    for sid, recs in Stream(w, seed, n_enc).scenes():
        for rec in recs:
            scene_of[rec.observation_id] = sid
            s.observe(rec)
        s.close_scene(sid)
        n_scenes += 1
    st = s.state
    au = st.audit
    owned = defaultdict(set)
    for i in range(au.n):
        a = au.assign[i]
        if a in st.nodes:
            owned[a].add(scene_of[int(au.obs[i])])
    concepts = st.concepts()
    ids = [c.id for c in concepts]
    direct, agg, agg_flagged, assoc = [], [], 0, []
    for c in concepts:
        direct.append((c.scene_count, len(owned[c.id])))
        u = set(owned[c.id])
        for d in st.descendants(c.id):
            u |= owned[d]
        agg.append((c.aggregate_scene_count, len(u)))
        agg_flagged += int(c.aggregate_scene_approx)
    links = 0
    for a in concepts:
        for b, link in a.association_out.items():
            if b in st.nodes:
                links += 1
                assoc.append((link.successes, len(owned[a.id] & owned[b])))
    missing = 0
    for a in ids:
        A = st.concept(a)
        for b in ids:
            if a != b and b not in A.association_out and (owned[a] & owned[b]):
                missing += 1
    # Hatırlama sıralamasına etkisi: en çok sahneli 10 kavramda DIRECT ilk 5
    N_sc = st.background.N_scenes
    top = sorted(concepts, key=lambda c: -len(owned[c.id]))[:10]
    overlaps = []
    for A in top:
        cand = [b for b in A.association_out if b in st.nodes
                and b not in st.ancestors(A.id) and A.id not in st.ancestors(b)]
        if len(cand) < 5:
            continue
        mod = sorted(cand, key=lambda b: -lift_lcb(A.association_out[b].successes, A.scene_count,
                                                   st.concept(b).scene_count, N_sc)[1])[:5]
        ex = sorted(cand, key=lambda b: -lift_lcb(len(owned[A.id] & owned[b]), len(owned[A.id]),
                                                  len(owned[b]), n_scenes)[1])[:5]
        overlaps.append(len(set(mod) & set(ex)) / 5.0)
    ops = Counter(d["op"] for d in st.decisions)
    moved_at_birth = sum(len(d.get("members", [])) for d in st.decisions if d["op"] == "birth")
    out = {"seed": seed, "encounters": au.n, "scenes": n_scenes, "N_scenes_model": N_sc,
           "concepts": len(concepts), "ops": dict(ops),
           "ownership_moved_at_birth": moved_at_birth,
           "ownership_moved_by_audit": int(s.cost_consolidation.get("assignment_moves", 0)),
           "scene_count": summarize(direct),
           "aggregate_scene_count": {**summarize(agg), "flagged_approx": agg_flagged},
           "association_n_ab": {**summarize(assoc), "links": links, "pairs_missing_link": missing},
           "recall_top5_overlap_mean": round(float(np.mean(overlaps)), 3) if overlaps else None,
           "recall_top5_cases": len(overlaps), "seconds": round(time.time() - t0, 1)}
    json.dump(out, open(os.path.join(HERE, f"out_scene_{seed}.json"), "w"), indent=1)
    print(json.dumps(out))


if __name__ == "__main__":
    run(int(sys.argv[1]))
