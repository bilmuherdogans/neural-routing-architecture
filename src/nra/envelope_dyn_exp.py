"""Öğrenme sırasında fonksiyonel zarf güncellemesi deneyinin yürütücüsü (bkz. ``envelope_dyn``).

Aşamalar (Bölüm 15.5; ölçüt raporda 9.2.2'de koşulardan önce yazıldı):

1. ``dev``  — YALNIZCA geliştirme tohumlarında (1000–1003) beş politika aynı üretim akışında yan
   yana koşulur: S1 (kurulmuş graf, 1.000 ve 10.000 kavram, 5.000 karşılaşma) ve S2 (sıfırdan
   öğrenilen graf, 100 kategori, 10.000 karşılaşma). Politika ve yük türü seçilir, dondurulur.
2. ``test`` — donmuş seçimle YENİ sınama tohumlarında (4000–4004) aynı düzenler; seçilen politika
   ve karşılaştırma için P1 koşulur.

    python -m nra.envelope_dyn_exp dev  --out results/envelope_dyn
    python -m nra.envelope_dyn_exp test --out results/envelope_dyn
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
from .envelope_dyn import (ByteModel, DynShadow, ShadowSystem, errors_by_policy, learning_decision, make_probes,
                           metered, policies_by_name, same_answer, standard_policies)
from .harness import build_constructed, equivalent, query_set
from .search_arm import arm_recognize
from .world import Stream, WorldConfig, make_world

DEV_SEEDS = (1000, 1001, 1002, 1003)
TEST_SEEDS = (4000, 4001, 4002, 4003, 4004)
S1_SIZES = (1000, 10000)
S1_ENCOUNTERS = 5000
S2_CATEGORIES = 100
S2_ENCOUNTERS = 10000
CHECK_EVERY = 500
N_PROBES = 10
N_QUERIES = 100
WINDOW = 1000
VISIT_TOLERANCE = 1.10
PROD_KEYS = ("V_concept", "V_index", "RECOGNIZE", "REPORT", "EXPAND", "EVALUATE", "REPORT_EVAL",
             "hops:RECOGNIZE", "hops:REPORT", "hops:EXPAND", "hops:EVALUATE", "hops:REPORT_EVAL")
SEARCH_FIELDS = ("V_concept", "V_index", "messages", "hops", "bytes_link", "bytes_msg", "rounds", "local_ops")
UPDATE_FIELDS = ("msgs", "bytes_full", "bytes_delta", "entries")
CAUSES = ("learn", "struct", "refresh")


def _frozen_search(out_dir: str) -> tuple[int, int]:
    """Arama kolunun donmuş seçimleri (G, b) — değiştirilmez, yalnızca okunur."""
    path = os.path.join(os.path.dirname(os.path.abspath(out_dir)), "search_arm", "frozen_choices.json")
    with open(path, encoding="utf-8") as f:
        fr = json.load(f)
    return int(fr["G"]), int(fr["batch"])


RESERVED = set(range(1000, 1010)) | set(range(2000, 2005)) | set(range(3000, 3005)) | set(TEST_SEEDS)


def _check_seed(phase: str, seed: int) -> None:
    """Bölüm 15.5: geliştirme aşaması yalnızca geliştirme tohumlarında, sınama aşaması yalnızca yeni
    sınama tohumlarında koşulur; ``unit`` (birim sınamaları) ayrılmış tohumların hiçbirini kullanamaz."""
    if phase == "dev":
        ok = seed in DEV_SEEDS
    elif phase == "test":
        ok = seed in TEST_SEEDS
    elif phase == "unit":
        ok = seed not in RESERVED
    else:
        raise ValueError(f"bilinmeyen aşama: {phase}")
    if not ok:
        raise ValueError(f"{phase} aşaması {seed} tohumunda koşulamaz (Bölüm 15.5)")


class Meter:
    """Bir koşunun karşılaşma başına sayaçları (pencere pencere)."""

    def __init__(self, names):
        self.names = list(names)
        self.win = []
        self._new()
        self.n = 0
        self.audit = {n: {"answer": 0, "decision": 0, "s_best": 0, "shortcut": 0} for n in names}
        self.prod_mismatch = 0
        self.open_bins = [0, 0]

    def _new(self):
        self.cur = {"n": 0, "search": {k: dict.fromkeys(SEARCH_FIELDS, 0) for k in ["box"] + self.names}}

    def add_search(self, arm: str, r) -> None:
        a = self.cur["search"][arm]
        c = r.cost
        a["V_concept"] += c["V_concept"]
        a["V_index"] += c["V_index"]
        a["messages"] += c.messages
        a["hops"] += c.hops
        a["bytes_link"] += r.bytes_link
        a["bytes_msg"] += r.bytes_msg
        a["rounds"] += r.rounds_search + r.rounds_eval
        a["local_ops"] += r.local_ops

    def close_window(self, counters: dict, memory: dict) -> None:
        self.cur["update_cum"] = counters
        self.cur["memory"] = memory
        self.win.append(self.cur)
        self._new()


def _step(s: ShadowSystem, rec, mt: Meter, model: ByteModel, batch: int):
    """Bir karşılaşma: iki kolun araması (öğrenmeden önceki aynı durumda), sonra üretimin
    tanıma + öğrenme adımı; denetimler."""
    sh = s.shadow
    st = s.state
    obs = s.observation(rec)
    mb = metered(st, obs, "box", "level", 1, None, model)
    mf = [metered(st, obs, "functional", "best_first", batch, p, model) for p in sh.ps]
    bins = sh.grid.bins(obs.x[st.schema.cont_idx])
    known = obs.mask[st.schema.cont_idx]
    mt.open_bins[0] += int(np.count_nonzero(((bins == 0) | (bins == sh.grid.G + 1)) & known))
    mt.open_bins[1] += int(np.count_nonzero(known))
    res, out = s.observe(rec)
    if any(mb.cost[k] != res.cost[k] for k in PROD_KEYS) or mb.comparable() != res.comparable():
        mt.prod_mismatch += 1
    mt.add_search("box", mb)
    dec0 = (out.zone, out.canonical_owner, tuple(out.update_set))
    entry_id = s.state.entry.id
    for p, r in zip(sh.ps, mf):
        mt.add_search(p.name, r)
        a = mt.audit[p.name]
        a["answer"] += int(not same_answer(r, res))
        a["decision"] += int(learning_decision(r, s.cfg, entry_id) != dec0)
        a["s_best"] += int(r.S_best != res.S_best)
        a["shortcut"] += int(sorted(r.shortcut_uses) != sorted(res.shortcut_uses))
    mt.cur["n"] += 1
    mt.n += 1
    return res, out


def _checkpoint(s: ShadowSystem, w, seed: int, idx: int, batch: int, rng) -> dict:
    sh, st = s.shadow, s.state
    t0 = time.time()
    names = [p.name for p in sh.ps]
    safety = sh.check_safety(st)
    recs = query_set(w, 100 * seed + 50 + idx, N_QUERIES, novel_frac=0.1)
    obs = [s.observation(r) for r in recs]
    probes = make_probes(st, rng, N_PROBES // 2) + obs[:N_PROBES - N_PROBES // 2]
    probe_errs = sh.check_probes(st, probes)
    exact = {p.name: 0 for p in sh.ps}
    exact["box"] = 0
    for o in obs:
        ex = s.exhaustive(o)
        exact["box"] += int(equivalent(arm_recognize(st, o, "box", "level"), ex))
        for p in sh.ps:
            exact[p.name] += int(equivalent(arm_recognize(st, o, "functional", "best_first", math.inf, batch, p), ex))
    return {"encounters": int(st.background.stats.count), "safety_errors": len(safety), "safety_examples": safety[:5],
            "safety_by_policy": errors_by_policy(safety, names), "probe_by_policy": errors_by_policy(probe_errs, names),
            "probe_errors": len(probe_errs), "probe_examples": probe_errs[:5], "exact": exact, "queries": len(obs),
            "slack": sh.slack(st), "concepts": st.n_concepts(), "index_nodes": len(st.indexes()),
            "memory": sh.memory(), "seconds": time.time() - t0}


def _finish(row: dict, s: ShadowSystem, mt: Meter, checkpoints: list, t0: float) -> dict:
    sh = s.shadow
    n = mt.n
    names = mt.names
    search = {arm: {k: sum(wn["search"][arm][k] for wn in mt.win) / max(n, 1) for k in SEARCH_FIELDS}
              for arm in ["box"] + names}
    for arm in search:
        search[arm]["V_total"] = search[arm]["V_concept"] + search[arm]["V_index"]
    cum = sh.counters()
    update = {}
    for arm, c in [("box", cum["box"])] + [(nm, cum["policies"][nm]) for nm in names]:
        u = {}
        for f in UPDATE_FIELDS:
            u[f] = sum(c.get(f"{cs}:{f}", 0) for cs in CAUSES) / max(n, 1)
            for cs in CAUSES:
                u[f"{cs}:{f}"] = c.get(f"{cs}:{f}", 0) / max(n, 1)
        u["nodes_processed"] = c.get("nodes_processed", 0) / max(n, 1)
        u["cmp_entries"] = c.get("cmp_entries", 0) / max(n, 1)
        update[arm] = u
    totals = {}
    for arm in ["box"] + names:
        sr, up = search[arm], update[arm]
        totals[arm] = {"hops": sr["hops"] + up["msgs"],
                       "link_full": sr["bytes_link"] + up["bytes_full"], "link_delta": sr["bytes_link"] + up["bytes_delta"],
                       "msg_full": sr["bytes_msg"] + up["bytes_full"], "msg_delta": sr["bytes_msg"] + up["bytes_delta"]}
    windows = []
    prev = None
    for wn in mt.win:
        ent = {"n": wn["n"], "memory": wn["memory"],
               "search": {arm: {k: wn["search"][arm][k] / max(wn["n"], 1) for k in SEARCH_FIELDS} for arm in wn["search"]},
               "update": {}}
        cur = wn["update_cum"]
        for arm, c in [("box", cur["box"])] + [(nm, cur["policies"][nm]) for nm in names]:
            p = {} if prev is None else (prev["box"] if arm == "box" else prev["policies"][arm])
            ent["update"][arm] = {f: sum(c.get(f"{cs}:{f}", 0) - p.get(f"{cs}:{f}", 0) for cs in CAUSES) / max(wn["n"], 1)
                                  for f in UPDATE_FIELDS}
        prev = cur
        windows.append(ent)
    st = s.state
    row.update({
        "encounters_measured": n, "policies": names, "search": search, "update": update, "totals": totals,
        "local": {k: v / max(n, 1) for k, v in cum["local"].items()}, "windows": windows,
        "checkpoints": checkpoints, "audit": mt.audit, "box_arm_vs_production_mismatch": mt.prod_mismatch,
        "open_bin_fraction": mt.open_bins[0] / max(mt.open_bins[1], 1),
        "safety_errors": sum(c["safety_errors"] for c in checkpoints),
        "probe_errors": sum(c["probe_errors"] for c in checkpoints),
        # politika başına ihlal: [bölme koşulu, INV-5 sonda]; "*" politikaya bağlı olmayan (yansıma) hatalar
        "violations": {**{nm: [sum(c["safety_by_policy"][0][nm] for c in checkpoints),
                               sum(c["probe_by_policy"][0][nm] for c in checkpoints)] for nm in names},
                       "*": [sum(c["safety_by_policy"][1] for c in checkpoints),
                             sum(c["probe_by_policy"][1] for c in checkpoints)]},
        "exact": {arm: [sum(c["exact"][arm] for c in checkpoints), sum(c["queries"] for c in checkpoints)]
                  for arm in ["box"] + names},
        "structure": {"concepts": st.n_concepts(), "index_nodes": len(st.indexes()), **sh.memory()},
        "shadow_versions": sh.versions,
        "bytes_model": {"header": sh.model.header, "recognize": sh.model.recognize,
                        "update_full_box": sh.model.update_full(sh.box_record_bytes),
                        "update_full_functional": sh.model.update_full(sh.lay.record_bytes),
                        "record_box": sh.box_record_bytes, "record_functional": sh.lay.record_bytes},
        "seconds": time.time() - t0})
    return row


def job_s1(N: int, seed: int, policy_names, phase: str, n_enc: int = S1_ENCOUNTERS, G: int = 128, batch: int = 8,
           check_every: int = CHECK_EVERY) -> dict:
    """S1: kurulmuş graf (9.2.1'deki grafların aynısı), yapısal değişiklik kapalı, hızlı öğrenme açık."""
    _check_seed(phase, seed)
    t0 = time.time()
    w = make_world(WorldConfig(n_categories=N), seed=seed)
    cfg = Config(seed=seed).with_impl(verify_structural="off")
    s0, _ = build_constructed(w, cfg, seed=seed + 1, extra_parents_frac=0.05)
    s = ShadowSystem.adopt(s0)
    s.structural_enabled = False
    model = ByteModel(s.state.D)
    s.shadow = DynShadow(s.state, policies_by_name(policy_names), G=G, model=model)
    sh = s.shadow
    pu0 = s.cost_learning["PROTOTYPE_UPDATE"]
    mt = Meter(policy_names)
    rng = np.random.default_rng([seed, 909])
    checkpoints = []
    row = {"phase": phase, "setup": "S1", "N": N, "seed": seed, "n_enc": n_enc, "G": G, "batch": batch,
           "build_seconds": time.time() - t0}
    for sid, recs in Stream(w, seed + 5, n_enc, obs_start=10 ** 6).scenes():
        for rec in recs:
            _step(s, rec, mt, model, batch)
            if mt.n % WINDOW == 0:
                mt.close_window(sh.counters(), sh.memory())
            if mt.n % check_every == 0:
                checkpoints.append(_checkpoint(s, w, seed, len(checkpoints), batch, rng))
        s.close_scene(sid)
    if mt.cur["n"]:
        mt.close_window(sh.counters(), sh.memory())
    row["production_pu_counter"] = int(s.cost_learning["PROTOTYPE_UPDATE"] - pu0)
    row["box_diff_pu_messages"] = int(sum(sh.box.get(f"{cs}:msgs", 0) for cs in CAUSES))
    return _finish(row, s, mt, checkpoints, t0)


def job_s2(seed: int, policy_names, phase: str, n_cat: int = S2_CATEGORIES, n_enc: int = S2_ENCOUNTERS, G: int = 128,
           batch: int = 8, check_every: int = CHECK_EVERY, verify: str = "cheap") -> dict:
    """S2: sıfırdan öğrenilen graf (9.5'teki düzen), yapısal değişiklik açık. Bölme koşulu her
    sürümde denetlenir."""
    _check_seed(phase, seed)
    t0 = time.time()
    w = make_world(WorldConfig(n_categories=n_cat), seed=seed)
    cfg = Config(seed=seed).with_impl(verify_structural=verify, verify_probes=2)
    s = ShadowSystem(w.schema, cfg)
    model = ByteModel(s.state.D)
    s.shadow_factory = lambda st: DynShadow(st, policies_by_name(policy_names), G=G, model=model)
    ver = {"checked": 0, "errors": 0, "examples": [], "by_cause": {}, "by_policy": {nm: 0 for nm in policy_names},
           "global": 0}

    def on_version(cause):
        errs = s.shadow.check_safety(s.state)
        ver["checked"] += 1
        ver["by_cause"][cause] = ver["by_cause"].get(cause, 0) + 1
        if errs:
            ver["errors"] += len(errs)
            per, glob = errors_by_policy(errs, policy_names)
            for nm, v in per.items():
                ver["by_policy"][nm] += v
            ver["global"] += glob
            if len(ver["examples"]) < 5:
                ver["examples"].append({"cause": cause, "encounters": int(s.state.background.stats.count),
                                        "errors": errs[:3]})
    s.on_version = on_version
    mt = Meter(policy_names)
    rng = np.random.default_rng([seed, 909])
    checkpoints = []
    row = {"phase": phase, "setup": "S2", "N": n_cat, "seed": seed, "n_enc": n_enc, "G": G, "batch": batch}
    seen = 0
    for sid, recs in Stream(w, seed, n_enc).scenes():
        for rec in recs:
            if s.shadow is None:
                s.observe(rec)                      # gölge ilk pekiştirme adımının başında kurulur
            else:
                _step(s, rec, mt, model, batch)
                if mt.n % WINDOW == 0:
                    mt.close_window(s.shadow.counters(), s.shadow.memory())
            seen += 1
            if s.shadow is not None and seen % check_every == 0:
                checkpoints.append(_checkpoint(s, w, seed, len(checkpoints), batch, rng))
        s.close_scene(sid)
    if mt.cur["n"]:
        mt.close_window(s.shadow.counters(), s.shadow.memory())
    cc, cl = s.cost_consolidation, s.cost_learning
    ops = {}
    for d in s.state.decisions:
        ops[d["op"]] = ops.get(d["op"], 0) + 1
    row["structural_ops"] = {**ops, "index_created": int(cc["index_created"] + cl["index_created"]),
                             "index_split": int(cc["index_split"] + cl["index_split"]),
                             "index_removed": int(cc["index_removed"] + cl["index_removed"]),
                             "shortcut_changes": int(cc["shortcut_changes"]), "assignment_moves": int(cc["assignment_moves"])}
    row["production_pu_counter"] = int(cc["PROTOTYPE_UPDATE"] + cl["PROTOTYPE_UPDATE"])
    row["box_diff_pu_messages"] = int(sum(s.shadow.box.get(f"{cs}:msgs", 0) for cs in CAUSES))
    row["version_checks"] = ver
    row["rejected_changes"] = len(s.rejected_changes)
    out = _finish(row, s, mt, checkpoints, t0)
    out["safety_errors"] += ver["errors"]
    for nm in policy_names:
        out["violations"][nm][0] += ver["by_policy"][nm]
    out["violations"]["*"][0] += ver["global"]
    return out


# ---------------------------------------------------------------------------
# Seçim (önceden yazılan kural) ve özet
# ---------------------------------------------------------------------------
def _mean(rows, fn) -> float:
    return float(np.mean([fn(r) for r in rows]))


def choose_policy(rows: list) -> dict:
    """9.2.2 seçim kuralı: (1) güvenlik/kesinlik ihlali olan elenir; (2) S1'in iki ölçeğinden
    birinde arama ziyareti P1'in %10'undan fazla üstünde olan elenir; (3) kalanlardan S1 10.000
    kavramda toplam bağlantı baytı en düşük olan (politika, yük türü); eşitlikte 1.000 kavram."""
    names = rows[0]["policies"]
    log = {"candidates": [], "eliminated": {}}
    unsafe = set()
    for r in rows:
        for nm in names:
            bad = (sum(r["violations"][nm]) or sum(r["violations"]["*"]) or r["exact"][nm][0] != r["exact"][nm][1]
                   or r["audit"][nm]["answer"] or r["audit"][nm]["decision"])
            if bad:
                unsafe.add(nm)
    for nm in sorted(unsafe):
        log["eliminated"][nm] = "güvenlik ya da kesinlik ihlali"
    visits = {}
    for N in S1_SIZES:
        rs = [r for r in rows if r["setup"] == "S1" and r["N"] == N]
        visits[N] = {nm: _mean(rs, lambda r, nm=nm: r["search"][nm]["V_total"]) for nm in names}
    for nm in names:
        if nm in unsafe:
            continue
        over = [N for N in S1_SIZES if visits[N][nm] > VISIT_TOLERANCE * visits[N]["P1"]]
        if over:
            log["eliminated"][nm] = "arama ziyareti P1'in %10'undan fazla üstünde (N = " + ", ".join(map(str, over)) + ")"
    table = []
    for nm in names:
        for pl in ("full", "delta"):
            ent = {"policy": nm, "payload": pl, "eliminated": nm in log["eliminated"]}
            for N in S1_SIZES:
                rs = [r for r in rows if r["setup"] == "S1" and r["N"] == N]
                ent[f"link_{N}"] = _mean(rs, lambda r, nm=nm, pl=pl: r["totals"][nm][f"link_{pl}"])
                ent[f"msg_{N}"] = _mean(rs, lambda r, nm=nm, pl=pl: r["totals"][nm][f"msg_{pl}"])
                ent[f"hops_{N}"] = _mean(rs, lambda r, nm=nm: r["totals"][nm]["hops"])
                ent[f"V_{N}"] = visits[N][nm]
            table.append(ent)
    log["candidates"] = table
    alive = [e for e in table if not e["eliminated"]]
    if not alive:
        raise RuntimeError("bütün adaylar elendi")
    big, small = max(S1_SIZES), min(S1_SIZES)
    best = min(alive, key=lambda e: (e[f"link_{big}"], e[f"link_{small}"]))
    log["visits"] = {str(N): visits[N] for N in S1_SIZES}
    return {"policy": best["policy"], "payload": best["payload"], "log": log}


def _ms(vals, nd=1) -> str:
    a = np.asarray(vals, dtype=float)
    return f"{a.mean():,.{nd}f} ± {a.std(ddof=1):,.{nd}f}" if len(a) > 1 else f"{a.mean():,.{nd}f}"


def summarize(rows: list, frozen: dict | None, phase: str) -> str:
    names = rows[0]["policies"]
    L = [f"# Öğrenme sırasında fonksiyonel zarf güncellemesi — {phase} "
         f"({'YENİ sınama tohumları' if phase == 'test' else 'geliştirme tohumları'})\n",
         f"Tohumlar: {sorted({r['seed'] for r in rows})}. Arama kolunun donmuş seçimleri: G = {rows[0]['G']}, "
         f"b = {rows[0]['batch']}. Değerler karşılaşma başına; ortalama ± tohumlar arası ss.\n"]
    if frozen:
        L.append(f"Donmuş seçim: **{frozen['policy']}**, yük türü **{frozen['payload']}**.\n")
    groups = [("S1", N) for N in S1_SIZES] + [("S2", S2_CATEGORIES)]
    for setup, N in groups:
        rs = [r for r in rows if r["setup"] == setup and r["N"] == N]
        if not rs:
            continue
        L.append(f"## {setup}, {N} {'kavram' if setup == 'S1' else 'kategori'} "
                 f"({rs[0]['n_enc']} karşılaşma; ölçülen {int(np.mean([r['encounters_measured'] for r in rs]))})\n")
        L.append("### Arama (karşılaşma başına)\n")
        L.append("| kol | V_toplam | mesaj | atlama | bağlantı baytı | mesaj baytı | tur |")
        L.append("|---|---|---|---|---|---|---|")
        for arm in ["box"] + names:
            lab = "kutu + düzey düzey (üretim)" if arm == "box" else f"fonksiyonel + b={rs[0]['batch']}, {arm}"
            L.append(f"| {lab} | {_ms([r['search'][arm]['V_total'] for r in rs])} | {_ms([r['search'][arm]['messages'] for r in rs])} | "
                     f"{_ms([r['search'][arm]['hops'] for r in rs])} | {_ms([r['search'][arm]['bytes_link'] for r in rs], 0)} | "
                     f"{_ms([r['search'][arm]['bytes_msg'] for r in rs], 0)} | {_ms([r['search'][arm]['rounds'] for r in rs])} |")
        L.append("\n### Güncelleme (karşılaşma başına; PROTOTYPE_UPDATE bir atlamadır)\n")
        L.append("| kol | mesaj = atlama | hızlı / yapısal / daralma | bayt (tam) | bayt (fark) | değişen girdi |")
        L.append("|---|---|---|---|---|---|")
        for arm in ["box"] + names:
            lab = "kutu (üretim)" if arm == "box" else arm
            L.append(f"| {lab} | {_ms([r['update'][arm]['msgs'] for r in rs], 2)} | "
                     f"{np.mean([r['update'][arm]['learn:msgs'] for r in rs]):.2f} / "
                     f"{np.mean([r['update'][arm]['struct:msgs'] for r in rs]):.2f} / "
                     f"{np.mean([r['update'][arm]['refresh:msgs'] for r in rs]):.2f} | "
                     f"{_ms([r['update'][arm]['bytes_full'] for r in rs], 0)} | {_ms([r['update'][arm]['bytes_delta'] for r in rs], 0)} | "
                     f"{_ms([r['update'][arm]['entries'] for r in rs], 1)} |")
        L.append("\n### Toplam = arama + güncelleme (karşılaşma başına)\n")
        L.append("| kol | atlama | bağlantı baytı (tam) | bağlantı baytı (fark) | mesaj baytı (tam) | mesaj baytı (fark) |")
        L.append("|---|---|---|---|---|---|")
        for arm in ["box"] + names:
            lab = "kutu + düzey düzey (üretim)" if arm == "box" else f"fonksiyonel + b={rs[0]['batch']}, {arm}"
            t = [r["totals"][arm] for r in rs]
            L.append(f"| {lab} | {_ms([x['hops'] for x in t])} | {_ms([x['link_full'] for x in t], 0)} | "
                     f"{_ms([x['link_delta'] for x in t], 0)} | {_ms([x['msg_full'] for x in t], 0)} | "
                     f"{_ms([x['msg_delta'] for x in t], 0)} |")
        L.append("\n### Denetimler\n")
        ncp = sum(len(r["checkpoints"]) for r in rs)
        L.append(f"- Denetim noktası: {ncp}; bölme koşulu ihlali: {sum(r['safety_errors'] for r in rs)}; "
                 f"INV-5 sonda ihlali: {sum(r['probe_errors'] for r in rs)}.")
        if setup == "S2":
            L.append(f"- Sürüm sürüm bölme koşulu denetimi: {sum(r['version_checks']['checked'] for r in rs)} sürüm, "
                     f"{sum(r['version_checks']['errors'] for r in rs)} ihlal.")
            keys = sorted({k for r in rs for k in r["structural_ops"]})
            L.append("- Yapısal işlemler (tohum toplamı): " +
                     ", ".join(f"{k} {sum(r['structural_ops'].get(k, 0) for r in rs)}" for k in keys) + ".")
        L.append("- Kesinlik (tam aramayla aynı sorgu / sorgu): " +
                 "; ".join(f"{'kutu' if a == 'box' else a} {sum(r['exact'][a][0] for r in rs)}/{sum(r['exact'][a][1] for r in rs)}"
                           for a in ["box"] + names) + ".")
        L.append("- Karşılaşma başına denetim (fonksiyonel kol, üretimin cevabına göre; farklı karşılaşma sayısı): " +
                 "; ".join(f"{nm}: cevap {sum(r['audit'][nm]['answer'] for r in rs)}, öğrenme kararı "
                           f"{sum(r['audit'][nm]['decision'] for r in rs)}, S_best {sum(r['audit'][nm]['s_best'] for r in rs)}, "
                           f"kısayol kullanımı {sum(r['audit'][nm]['shortcut'] for r in rs)}" for nm in names) + ".")
        L.append(f"- Üretim kolunun sayım motoru ile üretimin kendi sayaçları arasında fark: "
                 f"{sum(r['box_arm_vs_production_mismatch'] for r in rs)} karşılaşma.")
        L.append(f"- `PROTOTYPE_UPDATE`: üretimin kendi sayacı {sum(r['production_pu_counter'] for r in rs)}, "
                 f"fark modeliyle {sum(r['box_diff_pu_messages'] for r in rs)}.")
        L.append(f"- Sorgu koordinatlarının açık uç bölmesine düşme oranı: {np.mean([r['open_bin_fraction'] for r in rs]):.4f}.")
        mem = [r["structure"] for r in rs]
        L.append(f"- Zarf belleği (son): kutu {_ms([m['box_bytes'] / 1e6 for m in mem], 2)} MB, fonksiyonel "
                 f"{_ms([m['functional_bytes'] / 1e6 for m in mem], 2)} MB ({int(np.mean([m['records'] for m in mem]))} kayıt, "
                 f"{int(np.mean([m['nodes'] for m in mem]))} düğüm).")
        L.append(f"- Yerel hesap: karşılaşma başına yeniden hesaplanan bölme {np.mean([r['local'].get('own_bins', 0) for r in rs]):,.0f} "
                 f"({np.mean([r['local'].get('own_updates', 0) for r in rs]):.2f} kavram).\n")
    return "\n".join(L)


def verdict(rows: list, frozen: dict) -> dict:
    """9.2.2 "geçti" tanımı (sınama tohumları, seçilen politika)."""
    nm, pl = frozen["policy"], frozen["payload"]
    i_ok = all(sum(r["violations"][nm]) == 0 and sum(r["violations"]["*"]) == 0
               and r["exact"][nm][0] == r["exact"][nm][1] and r["audit"][nm]["answer"] == 0 for r in rows)
    out = {"policy": nm, "payload": pl, "i": bool(i_ok), "ii": {}, "per_seed": {}}
    ii_ok = True
    for N in S1_SIZES:
        rs = [r for r in rows if r["setup"] == "S1" and r["N"] == N]
        f_h = _mean(rs, lambda r: r["totals"][nm]["hops"])
        b_h = _mean(rs, lambda r: r["totals"]["box"]["hops"])
        f_l = _mean(rs, lambda r: r["totals"][nm][f"link_{pl}"])
        b_l = _mean(rs, lambda r: min(r["totals"]["box"]["link_full"], r["totals"]["box"]["link_delta"]))
        f_m = _mean(rs, lambda r: r["totals"][nm][f"msg_{pl}"])
        b_m = _mean(rs, lambda r: min(r["totals"]["box"]["msg_full"], r["totals"]["box"]["msg_delta"]))
        ok = f_h < b_h and f_l < b_l and f_m < b_m
        ii_ok = ii_ok and ok
        out["ii"][str(N)] = {"hops": [f_h, b_h], "link_bytes": [f_l, b_l], "msg_bytes": [f_m, b_m], "ok": bool(ok)}
        out["per_seed"][str(N)] = {
            "hops": int(sum(r["totals"][nm]["hops"] < r["totals"]["box"]["hops"] for r in rs)),
            "link_bytes": int(sum(r["totals"][nm][f"link_{pl}"] < min(r["totals"]["box"]["link_full"],
                                                                     r["totals"]["box"]["link_delta"]) for r in rs)),
            "msg_bytes": int(sum(r["totals"][nm][f"msg_{pl}"] < min(r["totals"]["box"]["msg_full"],
                                                                   r["totals"]["box"]["msg_delta"]) for r in rs)),
            "seeds": len(rs)}
    out["ii_ok"] = bool(ii_ok)
    out["passed"] = bool(i_ok and ii_ok)
    return out


def _run(jobs, workers, log_path, part_dir):
    """İşleri koşar. Her işin satırı biter bitmez ``part_dir`` altına yazılır; bir iş hata verirse
    diğerleri sürer ve sonunda hata bildirilir (eksik veriyle seçim ya da hüküm yapılmaz)."""
    out, failed = [], []
    os.makedirs(part_dir, exist_ok=True)
    with ProcessPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(fn, *args): (fn.__name__, args) for fn, args in jobs}
        for fu in as_completed(futs):
            name, args = futs[fu]
            try:
                r = fu.result()
            except Exception as e:      # başarısızlık da kaydedilir
                failed.append(f"{name}{args[:2]}: {e!r}")
                with open(log_path, "a", encoding="utf-8") as f:
                    f.write(f"{time.strftime('%H:%M:%S')} HATA {name} {args[:2]} {e!r}\n")
                continue
            out.append(r)
            with open(os.path.join(part_dir, f"{r['phase']}_{r['setup']}_{r['N']}_{r['seed']}.json"), "w",
                      encoding="utf-8") as f:
                json.dump(r, f, indent=1, ensure_ascii=False)
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(f"{time.strftime('%H:%M:%S')} bitti {r['setup']} N={r['N']} tohum={r['seed']} "
                        f"{r['seconds']:.0f}s\n")
    if failed:
        raise SystemExit("başarısız iş var; seçim ya da hüküm yapılmadı: " + "; ".join(failed))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["dev", "test"])
    ap.add_argument("--out", default="results/envelope_dyn")
    ap.add_argument("--workers", type=int, default=10)
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    G, batch = _frozen_search(a.out)
    frozen_path = os.path.join(a.out, "frozen_choice.json")
    log_path = os.path.join(a.out, f"{a.phase}_progress.log")
    if a.phase == "dev":
        if os.path.exists(frozen_path):
            raise SystemExit("frozen_choice.json zaten var; seçim donduruldu ve yeniden yapılmaz")
        names = [p.name for p in standard_policies()]
        seeds = DEV_SEEDS
    else:
        if os.path.exists(os.path.join(a.out, "test_rows.json")):
            raise SystemExit("test_rows.json zaten var; sınama tohumları bir kez koşulur, yeniden deneme yoktur")
        with open(frozen_path, encoding="utf-8") as f:
            frozen = json.load(f)
        names = ["P1"] if frozen["policy"] == "P1" else ["P1", frozen["policy"]]
        seeds = TEST_SEEDS
    jobs = [(job_s1, (N, s, names, a.phase, S1_ENCOUNTERS, G, batch)) for N in sorted(S1_SIZES, reverse=True) for s in seeds]
    jobs += [(job_s2, (s, names, a.phase, S2_CATEGORIES, S2_ENCOUNTERS, G, batch)) for s in seeds]
    rows = _run(jobs, a.workers, log_path, os.path.join(a.out, "rows"))
    rows.sort(key=lambda r: (r["setup"], r["N"], r["seed"]))
    with open(os.path.join(a.out, f"{a.phase}_rows.json"), "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=1, ensure_ascii=False)
    if a.phase == "dev":
        ch = choose_policy(rows)
        frozen = {"policy": ch["policy"], "payload": ch["payload"], "G": G, "batch": batch,
                  "dev_seeds": list(DEV_SEEDS), "rule": "rapor 9.2.2 seçim kuralı", "log": ch["log"],
                  "frozen_at": time.strftime("%Y-%m-%d %H:%M:%S")}
        with open(frozen_path, "w", encoding="utf-8") as f:
            json.dump(frozen, f, indent=1, ensure_ascii=False)
        print("donduruldu:", frozen["policy"], frozen["payload"])
    else:
        v = verdict(rows, frozen)
        with open(os.path.join(a.out, "test_verdict.json"), "w", encoding="utf-8") as f:
            json.dump(v, f, indent=1, ensure_ascii=False)
        print("sonuc:", "gecti" if v["passed"] else "gecmedi", "(i)", v["i"], "(ii)", v["ii_ok"])
    with open(os.path.join(a.out, f"{a.phase}_summary.md"), "w", encoding="utf-8") as f:
        f.write(summarize(rows, frozen, a.phase))
    print("bitti", a.phase, len(rows))


if __name__ == "__main__":
    main()
