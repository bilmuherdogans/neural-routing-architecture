"""Bölüm 15 deneyleri (sınama dünyaları, tohum ≥ 2000; parametreler dondurulmuş).

Kullanım:
    python -m nra.experiments --out results            # tam takım
    python -m nra.experiments --out results --quick    # hızlı duman koşusu

Her iş bir JSON dosyası yazar; ``nra.report`` bunları tablolara dönüştürür.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import asdict

import numpy as np

from . import metrics as M
from .config import SPEC_VERSION, Config
from .harness import build_constructed, query_set, run_queries
from .system import System
from .world import Stream, WorldConfig, make_world, run_stream

BUDGETS = [(32, 32), (64, 64), (128, 128), (8, 64), (16, 256), (32, 1024)]   # (ilk bütçe, üst sınır)
TEST_SEEDS = [2000, 2001, 2002, 2003, 2004]


def _summ(xs) -> dict:
    a = np.asarray(xs, dtype=float)
    if a.size == 0:
        return {}
    return {"mean": float(a.mean()), "median": float(np.median(a)), "p90": float(np.quantile(a, 0.9)),
            "max": float(a.max())}


def _query_block(sysm, recs, budget=None) -> dict:
    out = run_queries(sysm, recs, budget=budget, compare=True)
    rec = np.array(out["recognized"])
    mt = {k: v / len(recs) for k, v in out["msg_types"].items()}
    return {"n": len(recs), "equivalent_rate": float(np.mean(out["equal"])),
            "best_equal_rate_recognized": float(np.mean(np.array(out["best_equal"])[rec])) if rec.any() else None,
            "best_equal_rate_all": float(np.mean(out["best_equal"])),
            "recognized_frac": float(rec.mean()),
            "V_concept": _summ(out["V_concept"]), "V_index": _summ(out["V_index"]),
            "V_total": _summ(out["V_total"]), "messages": _summ(out["messages"]), "hops": _summ(out["hops"]),
            "hops_merged": _summ(out["hops_merged"]),
            "msg_per_query": mt, "status": {s: out["status"].count(s) for s in set(out["status"])}}


def exp_constructed(N: int, seed: int, n_queries: int = 300) -> dict:
    t0 = time.time()
    w = make_world(WorldConfig(n_categories=N), seed=seed)
    cfg = Config(seed=seed).with_impl(verify_structural="off")
    sysm, info = build_constructed(w, cfg, seed=seed + 1, extra_parents_frac=0.05)
    t_build = time.time() - t0
    recs = query_set(w, seed + 2, n_queries, novel_frac=0.1)
    res = {"kind": "constructed", "N": N, "seed": seed, "concepts": sysm.n_concepts(),
           "index_nodes": len(sysm.state.indexes()), "build_seconds": t_build,
           "build_cost": dict(info["build_cost"]), "structure": M.structure_report(sysm.state)}
    t1 = time.time()
    res["exact"] = _query_block(sysm, recs)
    res["exact"]["seconds"] = time.time() - t1
    res["exhaustive_V"] = sysm.n_concepts()
    res["budgeted"] = {}
    for b0, bmax in BUDGETS:
        s2 = System(w.schema, cfg.budgeted(b0, bmax))
        s2.state = sysm.state
        s2.state.cfg = s2.cfg
        r = M.recall_at_1(s2, recs, None)
        res["budgeted"][f"{b0}->{bmax}"] = r
    sysm.state.cfg = cfg
    inv = {v: k for k, v in info["cat2cid"].items()}
    acc = M.true_accuracy(sysm, w, recs, {cid: k for cid, k in inv.items()})
    res["oracle_accuracy"] = acc
    # Bileşen çıkarma (kesin rejim): ayrışma payı olmadan, INDEX olmadan.
    abl = {}
    s_nomin = System(w.schema, cfg.with_params(s_min=0.0))
    s_nomin.state = sysm.state
    s_nomin.state.cfg = s_nomin.cfg
    o = run_queries(s_nomin, recs[:150], compare=True)
    abl["s_min=0"] = {"V_total": _summ(o["V_total"]), "best_equal_rate_all": float(np.mean(o["best_equal"]))}
    sysm.state.cfg = cfg
    cfg_noidx = cfg.with_params(index_capacity=10 ** 6)
    s_noidx, _ = build_constructed(w, cfg_noidx, seed=seed + 1, extra_parents_frac=0.05)
    o = run_queries(s_noidx, recs[:150], compare=True)
    abl["no_INDEX"] = {"V_total": _summ(o["V_total"]), "messages": _summ(o["messages"]), "hops": _summ(o["hops"]),
                       "equivalent_rate": float(np.mean(o["equal"])),
                       "entry_table": len(s_noidx.state.entry.routing_table)}
    res["ablations"] = abl
    res["seconds"] = time.time() - t0
    return res


def exp_learned(N_true: int, seed: int, n_enc: int, checkpoint: int = 2000) -> dict:
    t0 = time.time()
    w = make_world(WorldConfig(n_categories=N_true), seed=seed)
    cfg = Config(seed=seed).with_impl(verify_structural="cheap", verify_probes=2)
    sysm = System(w.schema, cfg)
    truth = {}
    curve = []
    zones = {}
    state = {"V": [], "M": []}

    def cb(rec, r, out):
        truth[rec.observation_id] = rec.true_category
        zones[out.zone] = zones.get(out.zone, 0) + 1
        state["V"].append(r.cost.V_total)
        state["M"].append(r.cost.messages)
        n = len(truth)
        if n % checkpoint == 0:
            curve.append({"encounters": n, "concepts": sysm.n_concepts(),
                          "index_nodes": len(sysm.state.indexes()),
                          "V_mean_window": float(np.mean(state["V"][-checkpoint:])),
                          "msg_mean_window": float(np.mean(state["M"][-checkpoint:])),
                          "seconds": time.time() - t0})
    run_stream(sysm, Stream(w, seed, n_enc), cb)
    t_learn = time.time() - t0
    mp = M.concept_majority(sysm.state, truth)
    probes = query_set(w, seed + 7, 300, novel_frac=0.0)
    res = {"kind": "learned", "N_true": N_true, "seed": seed, "encounters": n_enc,
           "learn_seconds": t_learn, "zones": zones, "curve": curve,
           "structure": M.structure_report(sysm.state), "dcr": M.dcr(sysm.state, truth),
           "accuracy": M.true_accuracy(sysm, w, probes, mp),
           "wrong_existing": M.wrong_existing(sysm, w, truth, mp),
           "memory": M.memory_report(sysm.state),
           "cost_recognition": dict(sysm.cost_recognition), "cost_learning": dict(sysm.cost_learning),
           "cost_consolidation": dict(sysm.cost_consolidation),
           "rejected_changes": len(sysm.rejected_changes)}
    qrecs = query_set(w, seed + 8, 200, novel_frac=0.1)
    res["exact"] = _query_block(sysm, qrecs)
    s2 = System(w.schema, cfg.budgeted(16, 256))
    s2.state = sysm.state
    s2.state.cfg = s2.cfg
    res["budgeted_16_256"] = M.recall_at_1(s2, qrecs, None)
    sysm.state.cfg = cfg
    ops = res["structure"]["ops"]
    created = res["cost_consolidation"].get("index_created", 0) + res["cost_learning"].get("index_created", 0)
    res["promotion_rate"] = {"promotions": ops.get("promotion", 0),
                             "trials": res["cost_consolidation"].get("promotion_trials_created", 0),
                             "index_created": created}
    # Hatırlama örneği: en çok karşılaşmalı kavram
    top = max(sysm.state.concepts(), key=lambda c: c.aggregate_stats.count)
    rd = sysm.recall_associations(top.id, mode="DIRECT")
    rs = sysm.recall_associations(top.id, mode="SUBTREE")
    res["recall_example"] = {
        "concept": top.id,
        "DIRECT": {"hits": [asdict(h) for h in rd["hits"][:5]], "note": rd["note"]},
        "SUBTREE": {"hits": [asdict(h) for h in rs["hits"][:5]], "approximate": rs["approximate"]},
        "episodes": {k: v for k, v in sysm.recall_episodes(top.id).items() if k != "episodes"}}
    res["cost_recall"] = dict(sysm.cost_recall)
    res["seconds"] = time.time() - t0
    return res


def exp_retention(seed: int, N_true: int = 100, n_enc: int = 12000) -> dict:
    """Eski bilginin korunması: erken tanıtılan kategorilerin doğruluğu, yeni
    kategoriler geldikçe izlenir (intro_fraction=0.5)."""
    w = make_world(WorldConfig(n_categories=N_true, intro_fraction=0.5), seed=seed)
    cfg = Config(seed=seed).with_impl(verify_structural="off")
    sysm = System(w.schema, cfg)
    early = set(w.order[: int(0.3 * w.K)])
    probes = [r for r in query_set(w, seed + 9, 1500, novel_frac=0.0) if r.true_category in early][:250]
    truth, out = {}, []
    stream = Stream(w, seed, n_enc)
    n = 0
    for sid, recs in stream.scenes():
        for rec in recs:
            truth[rec.observation_id] = rec.true_category
            sysm.observe(rec)
            n += 1
            if n % 3000 == 0:
                mp = M.concept_majority(sysm.state, truth)
                acc = M.true_accuracy(sysm, w, probes, mp)
                out.append({"encounters": n, "concepts": sysm.n_concepts(), **acc})
        sysm.close_scene(sid)
    return {"kind": "retention", "seed": seed, "N_true": N_true, "early_categories": len(early),
            "checkpoints": out}


def exp_hops(N: int, seed: int, n_queries: int = 300) -> dict:
    """Atlama sayılarının iki biçimi (birleştirmesiz varsayılan ve tam birleştirmeli),
    exp_constructed ile aynı dünya, graf ve sorgularla; yalnızca kesin rejim sayımı."""
    t0 = time.time()
    w = make_world(WorldConfig(n_categories=N), seed=seed)
    cfg = Config(seed=seed).with_impl(verify_structural="off")
    sysm, _ = build_constructed(w, cfg, seed=seed + 1, extra_parents_frac=0.05)
    recs = query_set(w, seed + 2, n_queries, novel_frac=0.1)
    out = run_queries(sysm, recs, compare=False)
    mt = {k: v / len(recs) for k, v in out["msg_types"].items()}
    return {"kind": "hops", "N": N, "seed": seed, "n": len(recs),
            "V_total": _summ(out["V_total"]), "messages": _summ(out["messages"]),
            "hops": _summ(out["hops"]), "hops_merged": _summ(out["hops_merged"]),
            "msg_per_query": mt, "seconds": time.time() - t0}


def _job(spec):
    kind = spec[0]
    if kind == "hops":
        return exp_hops(spec[1], spec[2])
    if kind == "constructed":
        return exp_constructed(spec[1], spec[2])
    if kind == "learned":
        return exp_learned(spec[1], spec[2], spec[3])
    if kind == "retention":
        return exp_retention(spec[1])
    raise ValueError(kind)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results")
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 2))
    ap.add_argument("--only", default="")
    ap.add_argument("--suite", default="", help="hops: yalnızca iki atlama sayımı (kurulmuş graflar)")
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    if a.suite == "hops":
        jobs = [("hops", N, s) for N in (100, 1000, 10000) for s in TEST_SEEDS]
    elif a.quick:
        jobs = [("constructed", 100, 2000), ("constructed", 1000, 2000), ("learned", 100, 2000, 3000),
                ("retention", 2000)]
    else:
        jobs = [("constructed", N, s) for N in (100, 1000, 10000) for s in TEST_SEEDS]
        jobs += [("learned", 100, s, 10000) for s in TEST_SEEDS]
        jobs += [("learned", 1000, s, 40000) for s in TEST_SEEDS[:3]]
        jobs += [("retention", s) for s in TEST_SEEDS[:3]]
    if a.only:
        jobs = [j for j in jobs if j[0] in a.only.split(",")]
    meta = {"spec_version": SPEC_VERSION, "config": repr(Config()), "jobs": jobs, "started": time.time()}
    with open(os.path.join(a.out, "meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=1, default=str)
    # Ağır işler önce başlasın.
    jobs.sort(key=lambda j: -(j[1] if j[0] != "retention" else 100) * (4 if j[0] == "learned" else 1))
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        futs = {ex.submit(_job, j): j for j in jobs}
        for fu in as_completed(futs):
            j = futs[fu]
            name = "_".join(str(x) for x in j)
            try:
                r = fu.result()
            except Exception as e:  # başarısızlık da raporlanır
                r = {"kind": j[0], "job": list(j), "error": repr(e)}
            with open(os.path.join(a.out, f"{name}.json"), "w", encoding="utf-8") as f:
                json.dump(r, f, indent=1, default=str)
            print("bitti:", name, "hata" if "error" in r else "", flush=True)


if __name__ == "__main__":
    main()
