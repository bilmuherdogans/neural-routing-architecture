"""Deney düzeneği: kurulmuş graflar, sorgu kümeleri ve karşılaştırma.

``build_constructed`` NRA grafını dünyanın gerçek hiyerarşisinden, NRA'nın
kendi yapısal işlemleriyle (önsel, tek sayım, INDEX kurulması, zarf yayını)
KURAR. Bu, öğrenmeyi atlayan bir sınama düzeneğidir: arama kesinliğini ve
arama maliyetinin ölçeklenmesini öğrenme kalitesinden ayırmak için kullanılır.
Raporda "kurulmuş graf" olarak ayrıca belirtilir; öğrenilmiş graflarla
karıştırılmaz.
"""
from __future__ import annotations

import math

import numpy as np

from .config import Config
from .graph import sorted_ids
from .messages import Cost
from .model import prior_from_predictive
from .schema import EncounterRecord, Observation
from .selection import NO_MATCH
from .stats import SuffStats
from .structure import new_concept, place_in_routing, recompute_subtree, union_stats
from .system import System
from .world import World, sample_features


def build_constructed(world: World, cfg: Config, seed: int, n_train: int = 30,
                      extra_parents_frac: float = 0.0) -> tuple[System, dict]:
    sysm = System(world.schema, cfg)
    st = sysm.state
    rng = np.random.default_rng([seed, 303])
    sch = world.schema
    own = {k: SuffStats(sch.D) for k in range(world.K)}
    obs_id = 0
    rows = []
    for k in range(world.K):
        n = n_train if world.weight[k] > 0 else 0
        for _ in range(n):
            x, m = sample_features(world, k, rng)
            ob = Observation.from_record(sch, EncounterRecord(obs_id, obs_id, -1, 0.0, x, m))
            own[k].add(ob.xq, ob.mask)
            st.background.update(ob.xq, ob.mask)
            rows.append((obs_id, ob.xq, ob.mask, k))
            obs_id += 1
    cat2cid = {}
    # Yukarıdan aşağı: önce alt ağ istatistikleri (ağaçta toplam), sonra önseller.
    sub = {k: own[k].copy() for k in range(world.K)}
    for k in sorted(range(world.K), key=lambda c: -world.depth[c]):
        if world.parent[k] >= 0:
            sub[world.parent[k]].add_stats(sub[k])
    for k in world.order:
        cid = st.ids.new_concept_id("constructed")
        st.ids.activate(cid, f"category={k}")
        par = world.parent[k]
        if par < 0:
            pred = st.background.predictive(sch)
            parents = []
        else:
            pred = st.predictive(st.concept(cat2cid[par]))
            parents = [cat2cid[par]]
        node = new_concept(st, cid, prior_from_predictive(pred, cfg.params.kappa, sch.D), parents)
        node.exclusive_stats = own[k]
        node.aggregate_stats = sub[k]
        node._pred = None
        cat2cid[k] = cid
    for oid, xq, mask, k in rows:
        st.audit.append(oid, xq, mask, cat2cid[k])
    cost = Cost()
    for k in sorted(world.order, key=lambda c: -world.depth[c]):
        place_in_routing(st, cat2cid[k], cost)
    if extra_parents_frac > 0:
        add_extra_parents(sysm, rng, extra_parents_frac, cost)
    st.seq = obs_id
    st.version += 1
    sysm.since_consolidation = 0
    return sysm, {"cat2cid": cat2cid, "build_cost": cost}


def add_extra_parents(sysm: System, rng, frac: float, cost: Cost) -> int:
    """Çok ebeveynli DAG sınaması için ek özelleşme bağlantıları (tek sayımla)."""
    from .indexing import insert_record, propagate_envelopes
    from .graph import LinkCounter
    st = sysm.state
    ids = sorted_ids(c.id for c in st.concepts() if c.semantic_parents)
    added = 0
    for cid in ids:
        if rng.random() >= frac:
            continue
        desc = st.descendants(cid) | {cid}
        anc = st.ancestors(cid)
        options = [o for o in sorted_ids(n.id for n in st.concepts())
                   if o not in desc and o not in anc]
        if not options:
            continue
        p = options[int(rng.integers(0, len(options)))]
        C, P = st.concept(cid), st.concept(p)
        old_anc = st.ancestors(p) | {p}
        C.semantic_parents[p] = None
        P.semantic_children[cid] = None
        P.spec_out[cid] = LinkCounter()
        for a in sorted_ids(old_anc):
            recompute_subtree(st, a)
        insert_record(st, p, cid, C.envelope, cost)
        propagate_envelopes(st, sorted_ids(old_anc), cost)
        added += 1
    return added


def query_set(world: World, seed: int, n: int, novel_frac: float = 0.1) -> list:
    """Bilinen kategorilerden ve (novel_frac oranında) kategori dışı gürültüden sorgular."""
    rng = np.random.default_rng([seed, 404])
    out = []
    for i in range(n):
        if rng.random() < novel_frac:
            wc = world.cfg
            xc = np.round(rng.normal(0, wc.root_spread * 1.2, wc.d_cont) / wc.resolution) * wc.resolution
            xb = (rng.random(wc.d_bin) < 0.5).astype(float)
            x = np.concatenate([np.clip(xc, -wc.clip, wc.clip), xb])
            m = rng.random(len(x)) >= wc.p_unknown
            k = -1
        else:
            k = int(rng.integers(0, world.K))
            x, m = sample_features(world, k, rng)
        out.append(EncounterRecord(10 ** 7 + i, 10 ** 7 + i, -1, 0.0, x, m, true_category=k))
    return out


def equivalent(a, b) -> bool:
    """Kesin rejim karşılaştırması: tanınan sorguda bütün sonuç alanları aynı;
    tam arama NO_MATCH diyorsa NRA da NO_MATCH demeli (b eşik altında tanımsız)."""
    if b.status == NO_MATCH:
        return a.status == NO_MATCH
    return a.comparable() == b.comparable()


def run_queries(sysm: System, records: list, budget: float | None = None, compare: bool = True) -> dict:
    out = {"V_concept": [], "V_index": [], "V_total": [], "messages": [], "hops": [], "hops_merged": [],
           "equal": [], "best_equal": [],
           "status": [], "status_ex": [], "attempts": [], "msg_types": Cost(), "evaluations": [],
           "recognized": [], "true_ok": []}
    for rec in records:
        obs = sysm.observation(rec)
        r = sysm.recognize(obs, budget=budget, count_cost=False)
        c = r.cost
        out["V_concept"].append(c["V_concept"])
        out["V_index"].append(c["V_index"])
        out["V_total"].append(c.V_total)
        out["messages"].append(c.messages)
        out["hops"].append(c.hops)
        out["hops_merged"].append(c.hops_merged)
        out["attempts"].append(r.attempts)
        out["evaluations"].append(c["evaluations"])
        out["status"].append(r.status)
        out["msg_types"].update({k: v for k, v in c.items()})
        if compare:
            e = sysm.exhaustive(obs)
            out["status_ex"].append(e.status)
            out["equal"].append(equivalent(r, e))
            out["best_equal"].append(r.best == e.best)
            out["recognized"].append(e.status != NO_MATCH)
    return out


def fit_alpha(Ns, Vs) -> tuple[float, float]:
    """V(N) ≈ a·N^α; log-log en küçük kareler."""
    x = np.log(np.asarray(Ns, dtype=float))
    y = np.log(np.asarray(Vs, dtype=float))
    A = np.vstack([x, np.ones_like(x)]).T
    alpha, loga = np.linalg.lstsq(A, y, rcond=None)[0]
    return float(alpha), float(math.exp(loga))


def oracle_bound_visits(sysm: System, obs: Observation) -> dict:
    """Tanı ölçümü: aynı düzey düzey protokol, zarf sınırı yerine alt ağdaki
    GERÇEK en yüksek kanıtı (kahin sınır) kullansaydı kaç düğüm ziyaret ederdi?
    Zarfın gevşekliğinden gelen maliyeti protokolün kendisinden ayırır."""
    from .ids import id_key
    st = sysm.state
    p = st.cfg.params
    ex = sysm.exhaustive(obs)
    E = ex.evidences
    memo: dict = {}

    def best(u):
        if u in memo:
            return memo[u]
        node = st.nodes[u]
        m = E.get(u, -math.inf)
        for ch in node.routing_table.ids:
            m = max(m, best(ch))
        memo[u] = m
        return m
    S = None
    visited = set()
    frontier = [(nid, st.entry.id) for nid in st.entry.routing_table.ids]
    V = 0
    while frontier:
        thr = p.T_recog if S is None else max(p.T_recog, S - p.s_min)
        nxt = []
        for u, par in sorted(frontier, key=lambda t: (-best(t[0]), id_key(t[0]))):
            if best(u) < thr or u in visited:
                continue
            visited.add(u)
            V += 1
            nxt.extend((ch, u) for ch in st.nodes[u].routing_table.ids)
        for u in visited:
            if u in E and (S is None or E[u] > S):
                S = E[u]
        frontier = nxt
    return {"V_oracle": V, "V_exhaustive": len(E)}
