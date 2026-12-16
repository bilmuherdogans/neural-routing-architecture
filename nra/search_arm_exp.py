"""Arama çekirdeği deney kolunun yürütücüsü (kurulmuş, durağan graflar).

Aşamalar (Bölüm 15.5):
1. ``dev``  — YALNIZCA geliştirme tohumlarında (1000–1003; 100, 1.000, 10.000 kavram) iki
   uygulama seçimi yapılır ve dondurulur:
   * Izgara bölme sayısı G ∈ {8, 16, 32, 64, 128}: functional + level, kesin rejim, 10.000
     kavramda geliştirme ortalaması V_toplam bir sonraki G'ye geçince %5'ten fazla düşmüyorsa
     o G seçilir (azalan getiri ölçütü; önceden yazıldı).
   * Toplu tür boyutu b ∈ {2, 4, 8} (8 = index_capacity): iki zarfta da 10.000 kavramda
     V_toplam katı sıranın (b = 1) en çok %10 üstünde kalan en büyük b.
2. ``test`` — donmuş seçimlerle YENİ sınama tohumlarında (3000–3004) ölçüm. ``seen`` aynı
   ölçümü daha önce görülmüş tohumlarda (2000–2004) yalnızca eski tablolarla karşılaştırma için
   yapar.

    python -m nra.search_arm_exp dev  --out results/search_arm
    python -m nra.search_arm_exp test --out results/search_arm
    python -m nra.search_arm_exp seen --out results/search_arm
"""
from __future__ import annotations

import argparse
import json
import math
import os
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

from .config import Config
from .harness import build_constructed, equivalent, fit_alpha, query_set
from .search_arm import FunctionalEnv, arm_recognize, box_bytes_per_record
from .selection import NO_MATCH
from .world import WorldConfig, make_world

DEV_SEEDS = (1000, 1001, 1002, 1003)
TEST_SEEDS = (3000, 3001, 3002, 3003, 3004)
SEEN_SEEDS = (2000, 2001, 2002, 2003, 2004)
SIZES = (100, 1000, 10000)
G_CANDIDATES = (8, 16, 32, 64, 128)
BATCH_CANDIDATES = (2, 4, 8)
BUDGETS = (8, 16, 32, 64, 128, 256, 512, 1024)
PROD_KEYS = ("V_concept", "V_index", "RECOGNIZE", "REPORT", "EXPAND", "EVALUATE", "REPORT_EVAL",
             "hops:RECOGNIZE", "hops:REPORT", "hops:EXPAND", "hops:EVALUATE", "hops:REPORT_EVAL")


def _arm_name(env, order, batch):
    if order == "level":
        return f"{env}+level"
    if order == "dive_then_level":
        return f"{env}+dive_then_level"
    return f"{env}+best_first" + ("" if batch == 1 else f"(toplu {batch})")


def _setup(N: int, seed: int, n_queries: int):
    w = make_world(WorldConfig(n_categories=N), seed=seed)
    cfg = Config(seed=seed).with_impl(verify_structural="off")
    s, _ = build_constructed(w, cfg, seed=seed + 1, extra_parents_frac=0.05)
    recs = query_set(w, seed + 2, n_queries, novel_frac=0.1)
    obs = [s.observation(r) for r in recs]
    ex = [s.exhaustive(o) for o in obs]
    return s, obs, ex


def _exact_block(s, obs, ex, env, order, batch, fenv, check_prod=False):
    keys = ("V_concept", "V_index", "messages", "hops", "rounds_search", "rounds_eval", "evaluations",
            "local_ops", "records")
    acc = {k: [] for k in keys + ("V_total",)}
    exact_ok = prod_mismatch = 0
    for o, e in zip(obs, ex):
        r = arm_recognize(s.state, o, env, order, math.inf, batch, fenv)
        c = r.cost
        acc["V_concept"].append(c["V_concept"])
        acc["V_index"].append(c["V_index"])
        acc["V_total"].append(c["V_concept"] + c["V_index"])
        acc["messages"].append(c.messages)
        acc["hops"].append(c.hops)
        acc["rounds_search"].append(r.rounds_search)
        acc["rounds_eval"].append(r.rounds_eval)
        acc["evaluations"].append(c["evaluations"])
        acc["local_ops"].append(r.local_ops)
        acc["records"].append(r.records)
        exact_ok += int(equivalent(r, e))
        if check_prod:
            p = s.recognize(o, count_cost=False)
            if any(p.cost[k] != c[k] for k in PROD_KEYS) or p.comparable() != r.comparable():
                prod_mismatch += 1
    out = {k: float(np.mean(v)) for k, v in acc.items()}
    out["exact_rate"] = exact_ok / len(obs)
    if check_prod:
        out["prod_mismatch"] = prod_mismatch
    return out


def _budget_block(s, obs, ex, env, order, batch, fenv):
    known = [i for i, e in enumerate(ex) if e.status != NO_MATCH]
    rows = {}
    for B in BUDGETS:
        ok, V, evals = 0, [], []
        for i in known:
            r = arm_recognize(s.state, obs[i], env, order, B, batch, fenv)
            ok += int(r.best == ex[i].best)
            V.append(r.cost["V_concept"] + r.cost["V_index"])
            evals.append(r.cost["evaluations"])
        rows[str(B)] = {"recall@1": ok / max(len(known), 1), "V_mean": float(np.mean(V)),
                        "evaluations_mean": float(np.mean(evals))}
    reach = [B for B in BUDGETS if rows[str(B)]["recall@1"] >= 0.95]
    return {"n_known": len(known), "by_budget": rows, "min_budget_95": reach[0] if reach else None}


def job_dev(N: int, seed: int, n_queries: int = 300) -> dict:
    assert seed in DEV_SEEDS
    t0 = time.time()
    s, obs, ex = _setup(N, seed, n_queries)
    out = {"phase": "dev", "N": N, "seed": seed, "G": {}, "batch": {}}
    fenvs = {G: FunctionalEnv(s.state, G) for G in G_CANDIDATES}
    out["box+level"] = _exact_block(s, obs, ex, "box", "level", 1, None)
    for G in G_CANDIDATES:
        out["G"][str(G)] = _exact_block(s, obs, ex, "functional", "level", 1, fenvs[G])
        out["G"][str(G)]["bytes_per_record"] = fenvs[G].bytes_per_record(s.schema)
    out["seconds"] = time.time() - t0
    return out


def job_dev_batch(N: int, seed: int, G: int, n_queries: int = 300) -> dict:
    assert seed in DEV_SEEDS
    s, obs, ex = _setup(N, seed, n_queries)
    fenv = FunctionalEnv(s.state, G)
    out = {"phase": "dev_batch", "N": N, "seed": seed, "G": G, "batch": {}}
    for env in ("box", "functional"):
        for b in (1,) + BATCH_CANDIDATES:
            out["batch"][f"{env}|{b}"] = _exact_block(s, obs, ex, env, "best_first", b,
                                                     fenv if env == "functional" else None)
    return out


def job_test(N: int, seed: int, G: int, batch: int, phase: str, n_queries: int = 300, arm_set: str = "main") -> dict:
    allowed = TEST_SEEDS if phase == "test" else SEEN_SEEDS
    assert seed in allowed
    t0 = time.time()
    s, obs, ex = _setup(N, seed, n_queries)
    t1 = time.time()
    fenv = FunctionalEnv(s.state, G)
    t_f = time.time() - t1
    if arm_set == "dive":
        arms = [(e, "dive_then_level", 1) for e in ("box", "functional")]
    else:
        arms = [(e, o, b) for e in ("box", "functional")
                for o, b in (("level", 1), ("best_first", 1), ("best_first", batch))]
    out = {"phase": phase, "N": N, "seed": seed, "G": G, "batch": batch, "concepts": s.n_concepts(),
           "index_nodes": len(s.state.indexes()), "functional_build_seconds": t_f,
           "bytes_per_record": {"box": box_bytes_per_record(s.schema), "functional": fenv.bytes_per_record(s.schema)},
           "records_total": sum(len(n.routing_table) for n in s.state.nodes.values()) + len(s.state.entry.routing_table),
           "arms": {}}
    for env, order, b in arms:
        name = _arm_name(env, order, b)
        fe = fenv if env == "functional" else None
        blk = _exact_block(s, obs, ex, env, order, b, fe, check_prod=(env == "box" and order == "level"))
        if order == "dive_then_level":
            blk["rounds_dive"] = float(np.mean([arm_recognize(s.state, o, env, order, math.inf, b, fe).rounds_dive
                                                for o in obs]))
        blk["budget"] = _budget_block(s, obs, ex, env, order, b, fe)
        out["arms"][name] = blk
    out["seconds"] = time.time() - t0
    return out


# ---------------------------------------------------------------------------
def choose_G(rows: list) -> tuple[int, dict]:
    big = [r for r in rows if r["N"] == max(SIZES)]
    means = {G: float(np.mean([r["G"][str(G)]["V_total"] for r in big])) for G in G_CANDIDATES}
    chosen = G_CANDIDATES[-1]
    for i, G in enumerate(G_CANDIDATES[:-1]):
        nxt = G_CANDIDATES[i + 1]
        if means[nxt] >= 0.95 * means[G]:
            chosen = G
            break
    return chosen, means


def choose_batch(rows: list) -> tuple[int, dict]:
    big = [r for r in rows if r["N"] == max(SIZES)]
    means = {}
    for env in ("box", "functional"):
        for b in (1,) + BATCH_CANDIDATES:
            means[f"{env}|{b}"] = float(np.mean([r["batch"][f"{env}|{b}"]["V_total"] for r in big]))
    ok = [b for b in BATCH_CANDIDATES
          if all(means[f"{env}|{b}"] <= 1.10 * means[f"{env}|1"] for env in ("box", "functional"))]
    return (max(ok) if ok else BATCH_CANDIDATES[0]), means


def _run(fn, jobs, workers):
    out = []
    with ProcessPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(fn, *j) for j in jobs]
        for fu in as_completed(futs):
            out.append(fu.result())
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["dev", "test", "seen"])
    ap.add_argument("--out", default="results/search_arm")
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--arms", default="main", choices=["main", "dive"])
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    frozen_path = os.path.join(a.out, "frozen_choices.json")
    if a.phase == "dev":
        rows = _run(job_dev, [(N, s) for N in SIZES for s in DEV_SEEDS], a.workers)
        G, gmeans = choose_G(rows)
        rows_b = _run(job_dev_batch, [(N, s, G) for N in SIZES for s in DEV_SEEDS], a.workers)
        b, bmeans = choose_batch(rows_b)
        with open(os.path.join(a.out, "dev_rows.json"), "w", encoding="utf-8") as f:
            json.dump({"G_rows": rows, "batch_rows": rows_b}, f, indent=1)
        frozen = {"G": G, "batch": b, "G_means_V_total_10000": gmeans, "batch_means_V_total_10000": bmeans,
                  "criteria": {"G": "functional+level, kesin, 10.000 kavram, geliştirme ortalaması: bir sonraki G "
                                    "V_toplam'ı %5'ten fazla düşürmüyorsa o G (azalan getiri)",
                               "batch": "iki zarfta da 10.000 kavramda V_toplam katı sıranın en çok %10 üstünde kalan "
                                        "en büyük b ∈ {2, 4, 8}"},
                  "dev_seeds": list(DEV_SEEDS), "frozen_at": time.strftime("%Y-%m-%d %H:%M:%S")}
        with open(frozen_path, "w", encoding="utf-8") as f:
            json.dump(frozen, f, indent=1, ensure_ascii=False)
        print("donduruldu: G=%d batch=%d" % (G, b))
        return
    with open(frozen_path, encoding="utf-8") as f:
        frozen = json.load(f)
    seeds = TEST_SEEDS if a.phase == "test" else SEEN_SEEDS
    jobs = sorted([(N, s, frozen["G"], frozen["batch"], a.phase, 300, a.arms) for N in SIZES for s in seeds],
                  key=lambda j: -j[0])
    rows = _run(job_test, jobs, a.workers)
    suffix = "" if a.arms == "main" else "_" + a.arms
    with open(os.path.join(a.out, f"{a.phase}_rows{suffix}.json"), "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=1, ensure_ascii=False)
    with open(os.path.join(a.out, f"{a.phase}_summary{suffix}.md"), "w", encoding="utf-8") as f:
        f.write(summarize(rows, frozen, a.phase))
    print("bitti", a.phase, len(rows))


def summarize(rows: list, frozen: dict, phase: str) -> str:
    arms = list(rows[0]["arms"])
    L = [f"# Arama çekirdeği deney kolu — {phase} ({'YENİ sınama tohumları' if phase == 'test' else 'görülmüş tohumlar'})\n",
         f"Donmuş seçimler: G = {frozen['G']}, toplu boyut = {frozen['batch']}. Tohumlar: "
         f"{sorted({r['seed'] for r in rows})}; tohum başına 300 sorgu. Değerler ortalama ± tohumlar arası ss.\n"]

    def ms(vals, nd=1):
        a = np.asarray(vals, dtype=float)
        return f"{a.mean():.{nd}f} ± {a.std(ddof=1):.{nd}f}" if len(a) > 1 else f"{a.mean():.{nd}f}"
    L.append("## Kesin rejim\n")
    L.append("| N | kol | kesinlik | V_kavram | V_dizin | V_toplam | mesaj | atlama | tur | EVALUATE | yerel hesap | üretimle fark |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for N in SIZES:
        rs = [r for r in rows if r["N"] == N]
        for arm in arms:
            b = [r["arms"][arm] for r in rs]
            pm = sum(x.get("prod_mismatch", 0) for x in b) if "prod_mismatch" in b[0] else "–"
            L.append(f"| {N} | {arm} | {np.mean([x['exact_rate'] for x in b]):.4f} | {ms([x['V_concept'] for x in b])} | "
                     f"{ms([x['V_index'] for x in b])} | {ms([x['V_total'] for x in b])} | {ms([x['messages'] for x in b])} | "
                     f"{ms([x['hops'] for x in b])} | {ms([x['rounds_search'] + x['rounds_eval'] for x in b])} | "
                     f"{ms([x['evaluations'] for x in b], 2)} | {ms([x['local_ops'] for x in b], 0)} | {pm} |")
    L.append("\n## Büyüme üssü (tohum başına log–log uydurma; 100–10.000)\n")
    L.append("| kol | α(V_toplam) | α(mesaj) | α(atlama) | α(tur) |")
    L.append("|---|---|---|---|---|")
    seeds = sorted({r["seed"] for r in rows})
    for arm in arms:
        cols = []
        for key in ("V_total", "messages", "hops", "rounds"):
            al = []
            for sd in seeds:
                pts = [(r["N"], r["arms"][arm]) for r in rows if r["seed"] == sd]
                if len(pts) >= 2:
                    ys = [(b["rounds_search"] + b["rounds_eval"]) if key == "rounds" else b[key] for _, b in pts]
                    al.append(fit_alpha([n for n, _ in pts], ys)[0])
            cols.append(ms(al, 3))
        L.append(f"| {arm} | " + " | ".join(cols) + " |")
    L.append("\n## Bütçeli rejim (yinelemesiz): Recall@1 / ortalama V_toplam; %95'e ulaşan en küçük bütçe\n")
    for N in SIZES:
        rs = [r for r in rows if r["N"] == N]
        L.append(f"### {N} kavram\n")
        L.append("| kol | " + " | ".join(str(B) for B in BUDGETS) + " | %95 için en küçük bütçe |")
        L.append("|---|" + "---|" * (len(BUDGETS) + 1))
        for arm in arms:
            cells = []
            for B in BUDGETS:
                rec = np.mean([r["arms"][arm]["budget"]["by_budget"][str(B)]["recall@1"] for r in rs])
                V = np.mean([r["arms"][arm]["budget"]["by_budget"][str(B)]["V_mean"] for r in rs])
                cells.append(f"{rec:.3f} / {V:.0f}")
            mins = [r["arms"][arm]["budget"]["min_budget_95"] for r in rs]
            L.append(f"| {arm} | " + " | ".join(cells) + f" | {mins} |")
        L.append("")
    L.append("## Zarf belleği\n")
    r0 = rows[0]
    L.append(f"Kayıt başına bayt: kutu {r0['bytes_per_record']['box']}, fonksiyonel {r0['bytes_per_record']['functional']}. "
             "Toplam kayıt sayısı (tablo kopyaları): " +
             ", ".join(f"N={N}: {int(np.mean([r['records_total'] for r in rows if r['N'] == N]))}" for N in SIZES) + ".\n")
    return "\n".join(L)


if __name__ == "__main__":
    main()
