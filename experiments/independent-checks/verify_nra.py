"""NRA v0.1 simülasyonunun bağımsız denetimi (ana oturum tarafından yazıldı).

Bölümler (argv[1]):
  repro  <kind> <N> <seed> [n_enc]  : saklanan deney JSON'unu şimdiki kodla yeniden üretir, farkı yazar
  size   <N> <seed>                 : kurulmuş graf; bağımsız kanıt + bağımsız tam arama + atlama sayımı
  dag                               : çok ebeveynli DAG'da çevrimiçi öğrenme -> tek sayım (INV-7) bağımsız
  alpha                             : saklanan JSON'lardan ve size çıktılarından büyüme üsleri
"""
import json
import math
import os
import sys
import time
from collections import Counter, defaultdict

ROOT = __import__("os").path.abspath(__import__("os").path.join(__import__("os").path.dirname(__file__), *[".."] * 2))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "src"))

import numpy as np
from scipy import stats as sps

from nra import Config
from nra.harness import build_constructed, query_set
from nra.invariants import (check_envelopes, check_inv2, check_inv3, check_inv4,
                            check_inv5_probes, check_inv7)
from nra.selection import NO_MATCH
from nra.world import Stream, WorldConfig, make_world


# ---------------------------------------------------------------------------
# Bağımsız olasılık modeli: şartname 5.1 / 5.2'den, scipy ile
# ---------------------------------------------------------------------------
def indep_pred(schema, prior, stats):
    assert bool(np.all(prior.covered))
    ci, bi = schema.cont_idx, schema.bin_idx
    r = schema.resolution
    n = stats.n[ci].astype(float)
    S1 = stats.s1[ci].astype(float) * r
    S2 = stats.s2[ci].astype(float) * r * r
    lam = prior.lam0 + n
    mu = (prior.lam0 * prior.mu0 + S1) / lam
    a = prior.a0 + n / 2.0
    xbar = np.where(n > 0, S1 / np.maximum(n, 1.0), 0.0)
    ss = np.maximum(S2 - n * xbar ** 2, 0.0)
    b = prior.b0 + 0.5 * ss + prior.lam0 * n * (xbar - prior.mu0) ** 2 / (2.0 * lam)
    nu = 2.0 * a
    scale = np.sqrt(b * (lam + 1.0) / (a * lam))
    nb = stats.n[bi].astype(float)
    ones = stats.s1[bi].astype(float)
    q = (prior.al0 + ones) / (prior.al0 + prior.be0 + nb)
    return nu, mu, scale, q


class Indep:
    """Bütün kavramların kanıtı: E(c,x) = sum_k [log p_c(x_k) - log p_0(x_k)], bilinen boyutlarda."""

    def __init__(self, state):
        sch = state.schema
        self.ci, self.bi = sch.cont_idx, sch.bin_idx
        cs = state.concepts()
        self.ids = [c.id for c in cs]
        P = [indep_pred(sch, c.birth_prior, c.aggregate_stats) for c in cs]
        self.nu = np.stack([p[0] for p in P])
        self.mu = np.stack([p[1] for p in P])
        self.scale = np.stack([p[2] for p in P])
        self.q = np.stack([p[3] for p in P])
        self.bg = indep_pred(sch, state.background.base_prior, state.background.stats)

    def evidences(self, obs):
        x, m = obs.x, obs.mask
        xc, mc = x[self.ci], m[self.ci]
        xb, mb = x[self.bi], m[self.bi]
        lc = sps.t.logpdf(xc[None, :], df=self.nu, loc=self.mu, scale=self.scale)
        lb = np.where(xb[None, :] == 1.0, np.log(self.q), np.log1p(-self.q))
        nu0, mu0, s0, q0 = self.bg
        lc0 = sps.t.logpdf(xc, df=nu0, loc=mu0, scale=s0)
        lb0 = np.where(xb == 1.0, np.log(q0), np.log1p(-q0))
        return (np.where(mc[None, :], lc - lc0[None, :], 0.0).sum(1)
                + np.where(mb[None, :], lb - lb0[None, :], 0.0).sum(1))


def indep_stats_check(state):
    """8.2 / INV-7: sahiplik kaydından exclusive, benzersiz torunlardan aggregate; kendi DFS'imle."""
    au = state.audit
    D = state.D
    concepts = {c.id: c for c in state.concepts()}
    own = {cid: [np.zeros(D, np.int64), np.zeros(D, np.int64), np.zeros(D, np.int64), 0] for cid in concepts}
    entry_owned = 0
    errs = []
    for i in range(au.n):
        a = au.assign[i]
        if a == state.entry.id:
            entry_owned += 1
            continue
        if a not in own:
            errs.append(f"kayit {int(au.obs[i])} gecersiz sahip {a}")
            continue
        m = au.mask[i].astype(np.int64)
        xq = au.xq[i]
        own[a][0] += m
        own[a][1] += xq * m
        own[a][2] += xq * xq * m
        own[a][3] += 1
    for cid, c in concepts.items():
        e = c.exclusive_stats
        if not (e.count == own[cid][3] and np.array_equal(e.n, own[cid][0])
                and np.array_equal(e.s1, own[cid][1]) and np.array_equal(e.s2, own[cid][2])):
            errs.append(f"{cid}: exclusive sahiplik kaydina esit degil")
        seen, stack = set(), [cid]
        while stack:
            u = stack.pop()
            if u in seen:
                continue
            seen.add(u)
            stack.extend(concepts[u].semantic_children)
        cnt = sum(own[u][3] for u in seen)
        n_ = sum(own[u][0] for u in seen)
        s1 = sum(own[u][1] for u in seen)
        s2 = sum(own[u][2] for u in seen)
        g = c.aggregate_stats
        if not (g.count == cnt and np.array_equal(g.n, n_) and np.array_equal(g.s1, s1) and np.array_equal(g.s2, s2)):
            errs.append(f"{cid}: aggregate benzersiz torun toplamina esit degil ({g.count} != {cnt})")
    total = sum(v[3] for v in own.values()) + entry_owned
    if total != au.n or state.background.stats.count != au.n:
        errs.append(f"toplam sayim tutmuyor: {total} / {au.n} / {state.background.stats.count}")
    return errs, entry_owned


# ---------------------------------------------------------------------------
# Atlama sayımı: yürütme yolundan bağımsız yeniden hesap + tam birleştirmeli alt sınır
# ---------------------------------------------------------------------------
def hop_recount(res, entry_id):
    exec_par, depth = {}, {entry_id: 0}
    by_level = defaultdict(list)
    for lvl, par, node in res.execution_path:
        if node in exec_par:
            continue
        exec_par[node] = par
        depth[node] = depth[par] + 1
        by_level[lvl].append((par, node))
    n_open = len(exec_par)
    rep = sum(depth[n] for n in exec_par)
    exp_msgs = exp_hops = 0
    co_rep = co_exp = 0
    for lvl, items in by_level.items():
        parents = {p for p, _ in items if p != entry_id}
        exp_msgs += len(parents)
        exp_hops += sum(depth[p] for p in parents)
        on_rep = set()
        for _, node in items:
            u = node
            while u != entry_id and u not in on_rep:
                on_rep.add(u)
                u = exec_par[u]
        co_rep += len(on_rep)
        on_exp = set()
        for p in parents:
            u = p
            while u != entry_id and u not in on_exp:
                on_exp.add(u)
                u = exec_par[u]
        co_exp += len(on_exp)
    return {"open": n_open, "rep_hops": rep, "exp_msgs": exp_msgs, "exp_hops": exp_hops,
            "hops": n_open + rep + exp_hops, "hops_coalesced": n_open + co_rep + co_exp,
            "max_depth": max(depth.values()), "mean_depth": rep / max(n_open, 1)}


def sec_size(N, seed, n_queries=300):
    t0 = time.time()
    w = make_world(WorldConfig(n_categories=N), seed=seed)
    cfg = Config(seed=seed).with_impl(verify_structural="off")
    s, info = build_constructed(w, cfg, seed=seed + 1, extra_parents_frac=0.05)
    t_build = time.time() - t0
    st = s.state
    T, smin = cfg.params.T_recog, cfg.params.s_min
    recs = query_set(w, seed + 2, n_queries, novel_frac=0.1)
    ind = Indep(st)
    idx = {cid: i for i, cid in enumerate(ind.ids)}
    V, MSG, HOPS, HCO, DEP = [], [], [], [], []
    bad_best = bad_nomatch = bad_hops = bad_near = near_T = bad_merged = 0
    max_ev_diff = 0.0
    n_rec = 0
    for rec in recs:
        obs = s.observation(rec)
        r = s.recognize(obs, count_cost=False)
        c = r.cost
        E = ind.evidences(obs)
        for cid, e in r.evidences.items():
            max_ev_diff = max(max_ev_diff, abs(e - E[idx[cid]]))
        j = int(np.argmax(E))
        Eb = float(E[j])
        if abs(Eb - T) < 1e-6:
            near_T += 1
        elif Eb < T:
            if r.status != NO_MATCH:
                bad_nomatch += 1
        else:
            n_rec += 1
            top2 = np.partition(E, -2)[-2] if len(E) > 1 else -math.inf
            if r.best != ind.ids[j] and Eb - top2 > 1e-9:
                bad_best += 1
            lim = max(T, Eb - smin)
            close = np.flatnonzero(E > lim + 1e-9)
            if any(ind.ids[k] not in r.evidences for k in close):
                bad_near += 1          # INV-9: kazanana s_min'den yakin kavram ziyaret edilmemis
        h = hop_recount(r, st.entry.id)
        if (h["rep_hops"] != c["hops:REPORT"] or h["exp_hops"] != c["hops:EXPAND"]
                or h["open"] != c["hops:RECOGNIZE"] or h["exp_msgs"] != c["EXPAND"] or h["hops"] != c.hops):
            bad_hops += 1
        if hasattr(c, "hops_merged") and c.hops_merged != h["hops_coalesced"]:
            bad_merged += 1          # oturumun tam birleştirmeli sayımı benim sayımımla aynı mı
        V.append(c.V_total); MSG.append(c.messages); HOPS.append(c.hops)
        HCO.append(h["hops_coalesced"]); DEP.append(h["mean_depth"])
    out = {"N": N, "seed": seed, "concepts": s.n_concepts(), "index_nodes": len(st.indexes()),
           "multi_parent": sum(1 for x in st.concepts() if len(x.semantic_parents) > 1),
           "queries": len(recs), "recognized": n_rec,
           "V_total": float(np.mean(V)), "messages": float(np.mean(MSG)), "hops": float(np.mean(HOPS)),
           "hops_coalesced": float(np.mean(HCO)), "mean_report_depth": float(np.mean(DEP)),
           "bad_best": bad_best, "bad_nomatch": bad_nomatch, "bad_near": bad_near, "bad_hops": bad_hops,
           "bad_merged": bad_merged,
           "near_T": near_T, "max_evidence_diff": max_ev_diff,
           "build_s": round(t_build, 1), "total_s": round(time.time() - t0, 1)}
    path = os.path.join(ROOT, "results", "run_full", f"constructed_{N}_{seed}.json")
    if os.path.exists(path):
        ref = json.load(open(path, encoding="utf-8"))["exact"]
        out["stored"] = {"V_total": ref["V_total"]["mean"], "messages": ref["messages"]["mean"],
                         "hops": ref["hops"]["mean"], "equivalent_rate": ref["equivalent_rate"]}
        out["matches_stored"] = bool(abs(out["V_total"] - ref["V_total"]["mean"]) < 1e-9
                                     and abs(out["messages"] - ref["messages"]["mean"]) < 1e-9
                                     and abs(out["hops"] - ref["hops"]["mean"]) < 1e-9)
    json.dump(out, open(os.path.join(HERE, f"out_size_{N}_{seed}.json"), "w"), indent=1)
    print(json.dumps(out))


def _diff(a, b, path="", out=None, tol=1e-9):
    out = [] if out is None else out
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if "second" in str(k) or "hops_merged" in str(k):
                continue          # süre alanları ve sonradan eklenen ikinci sayım karşılaştırılmaz
            if k not in a or k not in b:
                out.append(f"{path}/{k}: yalniz birinde var")
                continue
            _diff(a[k], b[k], f"{path}/{k}", out, tol)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append(f"{path}: uzunluk {len(a)} != {len(b)}")
        else:
            for i, (x, y) in enumerate(zip(a, b)):
                _diff(x, y, f"{path}[{i}]", out, tol)
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        if not (abs(a - b) <= tol * max(1.0, abs(a), abs(b))):
            out.append(f"{path}: {a} != {b}")
    elif a != b:
        out.append(f"{path}: {a!r} != {b!r}")
    return out


def sec_repro(kind, N, seed, n_enc=None):
    from nra import experiments as X
    t0 = time.time()
    if kind == "constructed":
        new = X.exp_constructed(N, seed)
        name = f"constructed_{N}_{seed}.json"
    else:
        new = X.exp_learned(N, seed, n_enc)
        name = f"learned_{N}_{seed}_{n_enc}.json"
    new = json.loads(json.dumps(new, default=str))
    ref = json.load(open(os.path.join(ROOT, "results", "run_full", name), encoding="utf-8"))
    d = _diff(ref, new)
    out = {"file": name, "differences": len(d), "first": d[:12], "seconds": round(time.time() - t0, 1)}
    json.dump(out, open(os.path.join(HERE, f"out_repro_{name}"), "w"), indent=1)
    print(json.dumps(out, ensure_ascii=False))


def sec_dag():
    t0 = time.time()
    w = make_world(WorldConfig(n_categories=150), seed=9201)
    base = Config(seed=92)
    s, info = build_constructed(w, base.with_impl(verify_structural="off"), seed=93, extra_parents_frac=0.2)
    cfg = base.with_impl(verify_structural="full", verify_probes=4)
    s.cfg = cfg
    s.state.cfg = cfg
    multi0 = sum(1 for c in s.state.concepts() if len(c.semantic_parents) > 1)
    pre, _ = indep_stats_check(s.state)
    zones, m_multi, upd_multi, owner_ne_reported = Counter(), 0, 0, 0
    n = 0
    stream = Stream(w, 9202, 1500, obs_start=10 ** 6, scene_start=10 ** 6, t_start=10 ** 6)
    for sid, recs in stream.scenes():
        for rec in recs:
            res, out = s.observe(rec)
            n += 1
            zones[out.zone] += 1
            if len(res.M) > 1:
                m_multi += 1
            if out.zone == "strong" and res.reported != out.canonical_owner:
                owner_ne_reported += 1
            if any(u in s.state.nodes and len(s.state.concept(u).semantic_parents) > 1 for u in out.update_set):
                upd_multi += 1
        s.close_scene(sid)
    st = s.state
    post, entry_owned = indep_stats_check(st)
    ops = Counter(d["op"] for d in st.decisions)
    # öğrenmeden sonra kesinlik, bağımsız kanıtla
    ind = Indep(st)
    T = cfg.params.T_recog
    bad = 0
    recs = query_set(w, 9203, 200, novel_frac=0.1)
    for rec in recs:
        obs = s.observation(rec)
        r = s.recognize(obs, count_cost=False)
        E = ind.evidences(obs)
        j = int(np.argmax(E))
        if E[j] >= T + 1e-6:
            if r.best != ind.ids[j]:
                bad += 1
        elif E[j] < T - 1e-6 and r.status != NO_MATCH:
            bad += 1
    probes = s._probes(30) + [s.observation(r) for r in recs[:30]]
    out = {"encounters": n, "multi_parent_concepts_start": multi0,
           "multi_parent_concepts_end": sum(1 for c in st.concepts() if len(c.semantic_parents) > 1),
           "concepts_end": st.n_concepts(), "zones": dict(zones),
           "queries_with_multiple_M": m_multi, "strong_owner_differs_from_reported": owner_ne_reported,
           "updates_touching_multi_parent_node": upd_multi,
           "structural_ops": dict(ops), "rejected_changes": len(s.rejected_changes),
           "indep_single_count_errors_before": pre[:5], "indep_single_count_errors_after": post[:5],
           "entry_owned": entry_owned,
           "their_inv7_full": check_inv7(st, full=True)[:5], "inv2": check_inv2(st), "inv3": check_inv3(st)[:3],
           "inv4": check_inv4(st)[:3], "envelopes": check_envelopes(st)[:3],
           "inv5_probes": check_inv5_probes(st, probes)[:3],
           "exactness_mismatches_after_learning": bad, "seconds": round(time.time() - t0, 1)}
    json.dump(out, open(os.path.join(HERE, "out_dag.json"), "w"), indent=1)
    print(json.dumps(out, ensure_ascii=False))


def sec_alpha():
    def fit(Ns, Vs):
        x, y = np.log(np.asarray(Ns, float)), np.log(np.asarray(Vs, float))
        A = np.vstack([x, np.ones_like(x)]).T
        return float(np.linalg.lstsq(A, y, rcond=None)[0][0])
    rows = {}
    for N in (100, 1000, 10000):
        for seed in range(2000, 2005):
            p = os.path.join(ROOT, "results", "run_full", f"constructed_{N}_{seed}.json")
            if os.path.exists(p):
                e = json.load(open(p, encoding="utf-8"))["exact"]
                rows[(N, seed)] = {"V": e["V_total"]["mean"], "M": e["messages"]["mean"], "H": e["hops"]["mean"]}
            q = os.path.join(HERE, f"out_size_{N}_{seed}.json")
            if os.path.exists(q):
                o = json.load(open(q))
                rows.setdefault((N, seed), {})["HC"] = o["hops_coalesced"]
                rows[(N, seed)]["D"] = o["mean_report_depth"]
    out = {}
    for key in ("V", "M", "H", "HC"):
        per_seed = []
        for seed in range(2000, 2005):
            if all((N, seed) in rows and key in rows[(N, seed)] for N in (100, 1000, 10000)):
                per_seed.append(fit([100, 1000, 10000], [rows[(N, seed)][key] for N in (100, 1000, 10000)]))
        means = {N: float(np.mean([rows[(N, s_)][key] for s_ in range(2000, 2005)
                                   if (N, s_) in rows and key in rows[(N, s_)]])) for N in (100, 1000, 10000)
                 if any((N, s_) in rows and key in rows[(N, s_)] for s_ in range(2000, 2005))}
        loc = {}
        if len(means) == 3:
            loc = {"100->1000": math.log10(means[1000] / means[100]),
                   "1000->10000": math.log10(means[10000] / means[1000])}
        out[key] = {"alpha_per_seed": [round(a, 4) for a in per_seed],
                    "alpha_mean": round(float(np.mean(per_seed)), 4) if per_seed else None,
                    "alpha_sd": round(float(np.std(per_seed, ddof=1)), 4) if len(per_seed) > 1 else None,
                    "means": {str(k): round(v, 2) for k, v in means.items()},
                    "local_slopes": {k: round(v, 4) for k, v in loc.items()}}
    dep = {N: float(np.mean([rows[(N, s_)]["D"] for s_ in range(2000, 2005) if (N, s_) in rows and "D" in rows[(N, s_)]]))
           for N in (100, 1000, 10000) if any((N, s_) in rows and "D" in rows[(N, s_)] for s_ in range(2000, 2005))}
    out["mean_report_depth"] = {str(k): round(v, 3) for k, v in dep.items()}
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    sec = sys.argv[1]
    if sec == "size":
        sec_size(int(sys.argv[2]), int(sys.argv[3]))
    elif sec == "repro":
        sec_repro(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]) if len(sys.argv) > 5 else None)
    elif sec == "dag":
        sec_dag()
    elif sec == "alpha":
        sec_alpha()
