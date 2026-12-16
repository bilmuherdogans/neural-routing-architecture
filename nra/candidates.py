"""Doğum ve bölme (Bölüm 9.2): havuz → aday → deneme süresi → etkinleşme/emeklilik.

Uygulama seçimleri (Bölüm 17):
* Havuz kümeleme: sert EM (diyagonal Gauss + Bernoulli), deterministik
  başlangıç (tohumlu k-means++), sabit yineleme sayısı.
* Örnek içi ön süzgeç: küme modelinin küme üyelerinde ev sahibine göre ortalama
  log kazancı ``cluster_min_gain``'i geçmeli (yalnızca aday üretimi içindir;
  kabul kararı her zaman ileriye dönük gölge kazançla verilir).
* Gölge karışım güncellemesi: sorumluluğu yüksek bileşene sert atama.
* Etkinleşmede taşınan karşılaşmalar: adayı oluşturan küme üyeleri.
"""
from __future__ import annotations

import math

import numpy as np

from .graph import State, sorted_ids
from .ids import id_key
from .memory import PoolItem
from .messages import Cost
from .model import ObsView, Prior, SeqModel, background_base_prior, prior_from_predictive
from .stats import SuffStats
from .structure import new_concept, place_in_routing


class Candidate:
    def __init__(self, cid, host, created_at, birth_prior, members, cand, rest, host_model, c_rest):
        self.id = cid
        self.host = host
        self.created_at = created_at
        self.birth_prior = birth_prior
        self.members: list[PoolItem] = members
        self.cand: SeqModel = cand
        self.rest: SeqModel = rest
        self.host_model: SeqModel = host_model
        self.c_cand = len(members)
        self.c_rest = c_rest
        self.G_sum = 0.0
        self.N = 0
        self.used: list[int] = []
        self.link: str | None = None       # 0.2 (P2): adayın taşıdığı "aynı şey" işareti
        self.grown = False                 # 0.2 (P3): küme n_aday'dan küçükken doğdu

    @property
    def G(self) -> float:
        return self.G_sum / self.N if self.N else 0.0

    def observe(self, ov: ObsView, xq, mask, oid: int, item: PoolItem | None = None,
                force: bool = False, deny: bool = False) -> bool:
        """Gölge değerlendirme. 0.2: ``item`` verilirse ve gözlem adaya atanırsa üyelere
        eklenir (etkinleşmede taşınır); ``force``/``deny`` işaretin (P2) zorladığı atamadır.
        Gözlem üyeliğe alındıysa True döner."""
        lp_c = self.cand.logpdf(ov)
        lp_r = self.rest.logpdf(ov)
        lp_h = self.host_model.logpdf(ov)
        pi = self.c_cand / (self.c_cand + self.c_rest)
        a = math.log(pi) + lp_c
        b = math.log1p(-pi) + lp_r if pi < 1.0 else -math.inf
        self.G_sum += float(np.logaddexp(a, b)) - lp_h
        self.N += 1
        self.used.append(oid)
        took = False
        if (a > b or force) and not deny:
            self.cand.update(xq, mask)
            self.c_cand += 1
            if item is not None:
                self.members.append(item)
                took = True
        else:
            self.rest.update(xq, mask)
            self.c_rest += 1
        self.host_model.update(xq, mask)
        return took


def _items_stats(D: int, items: list[PoolItem]) -> SuffStats:
    s = SuffStats(D)
    for it in items:
        s.add(it.xq, it.mask)
    return s


def host_models(state: State, host: str):
    """(doğum önseli için ev sahibi öngörüsü, ev sahibinin önseli, istatistiği)."""
    if host == state.entry.id:
        pred = state.background.predictive(state.schema)
        return pred, state.background.base_prior, state.background.stats
    c = state.concept(host)
    return state.predictive(c), c.birth_prior, c.aggregate_stats


# ---------------------------------------------------------------------------
# Havuz kümeleme
# ---------------------------------------------------------------------------
def _fit_hard_em(Xc, Mc, Xb, Mb, Z, K, iters, rng, bg_scale):
    n = len(Xc)
    centers = [int(rng.integers(0, n))]
    for _ in range(1, K):
        d2 = np.min([((Z - Z[c]) ** 2 * (Mc & Mc[c])).sum(1) for c in centers], axis=0)
        if d2.sum() <= 0:
            break
        centers.append(int(rng.choice(n, p=d2 / d2.sum())))
    K = len(centers)
    labels = np.argmin(np.stack([((Z - Z[c]) ** 2 * (Mc & Mc[c])).sum(1) for c in centers]), axis=0)
    var_floor = (0.05 * bg_scale) ** 2
    total = -np.inf
    for _ in range(iters + 1):
        ll = np.full((n, K), -np.inf)
        for k in range(K):
            sel = labels == k
            if not sel.any():
                continue
            w = Mc[sel]
            cnt = np.maximum(w.sum(0), 1)
            mu = (np.where(w, Xc[sel], 0.0)).sum(0) / cnt
            var = np.maximum((np.where(w, (Xc[sel] - mu) ** 2, 0.0)).sum(0) / cnt, var_floor)
            wb = Mb[sel]
            pb = ((np.where(wb, Xb[sel], 0.0)).sum(0) + 1.0) / (wb.sum(0) + 2.0)
            lc = -0.5 * (np.log(2 * np.pi * var) + (Xc - mu) ** 2 / var)
            lb = np.where(Xb > 0.5, np.log(pb), np.log1p(-pb))
            ll[:, k] = np.where(Mc, lc, 0.0).sum(1) + np.where(Mb, lb, 0.0).sum(1) + math.log(sel.mean())
        new = np.argmax(ll, axis=1)
        total = float(ll[np.arange(n), new].sum())
        if np.array_equal(new, labels):
            break
        labels = new
    return labels, total


def hard_em(state: State, items: list[PoolItem], K: int, iters: int, rng) -> list[list[PoolItem]]:
    """Sert EM; bileşen sayısı 1..K arasında BIC ile seçilir (uygulama seçimi)."""
    n = len(items)
    if n < 2 or K < 1:
        return [items]
    sch = state.schema
    ci, bi = sch.cont_idx, sch.bin_idx
    X = np.stack([it.xq for it in items]).astype(np.float64)
    M = np.stack([it.mask for it in items])
    Xc = X[:, ci] * sch.resolution
    Mc = M[:, ci]
    Xb = X[:, bi]
    Mb = M[:, bi]
    bg_scale = state.background.predictive(sch).scale
    Z = np.where(Mc, Xc / bg_scale, 0.0)
    n_par = 2 * len(ci) + len(bi) + 1
    best = None
    for k in range(1, min(K, n) + 1):
        labels, ll = _fit_hard_em(Xc, Mc, Xb, Mb, Z, k, iters, rng, bg_scale)
        k_eff = len(np.unique(labels))
        bic = ll - 0.5 * n_par * k_eff * math.log(n)
        if best is None or bic > best[0]:
            best = (bic, labels)
    labels = best[1]
    return [[items[i] for i in range(n) if labels[i] == k] for k in sorted(set(labels.tolist()))]


def refresh_pool(state: State, host: str, pool, reserved: set, cost: Cost) -> None:
    """Havuz tazeleme (uygulama seçimi): grafın şimdiki sürümünde artık bu düğümde
    durmayacak örnekler havuzdan düşer (sayımları taşınmaz; Bölüm 10.2: örnek
    silinse de istatistik bozulmaz). ENTRY için ölçüt NO_MATCH'tir (tam tanıma
    sorgusu); kavram için bir çocuğun kanıtı ev sahibininkini δ_iniş'ten fazla
    aşıyorsa örnek o çocuğa inerdi."""
    from .recognition import Snapshot, node_evidence
    from .extensions import recognize_ext
    from .schema import Observation
    from .selection import NO_MATCH as _NM
    keep = []
    from .config import ext_of
    keep_linked = ext_of(state.cfg).links
    delta = state.cfg.params.delta_descend
    ids = state.msg_ids
    if host != state.entry.id:
        A = state.concept(host)
        children = [state.concept(c) for c in sorted_ids(A.semantic_children)]
    for it in pool.items:
        if it.observation_id in reserved or (keep_linked and getattr(it, "link", None) is not None):
            keep.append(it)                 # 0.2 (P2): işaretli kayıt havuzdan düşmez
            continue
        obs = Observation(it.observation_id, it.encounter_id, it.scene_id, 0.0, it.xq, it.mask,
                          _deq(state, it.xq))
        if host == state.entry.id:
            res = recognize_ext(state, obs, ids, budget=None)
            cost["pool_refresh_queries"] += 1
            cost.update({k: v for k, v in res.cost.items() if k != "attempts"})
            stands = res.status == _NM
        else:
            snap = Snapshot(state, obs)
            eA = node_evidence(state, A, snap)
            stands = all(node_evidence(state, C, snap) <= eA + delta for C in children)
            cost["pool_refresh_checks"] += 1
        if stands:
            keep.append(it)
        else:
            state.loss["pool_stale_dropped"] += 1
    pool.items = keep


def propose_candidates(state: State, host: str, rng, cost: Cost) -> list[str]:
    cfg = state.cfg
    p, im = cfg.params, cfg.impl
    pool = state.entry.pool if host == state.entry.id else state.concept(host).active_sample
    from . import extensions as X
    ext = X.ext_of(cfg)
    n_need, sc_need = X.min_members(state), X.min_scenes(state)
    quota, cap = X.candidate_quota(state), X.host_cap(state, host)
    if pool.new_since_cluster < im.cluster_min_new or len(pool) < n_need:
        return []
    pool.new_since_cluster = 0
    active_here = [c for c in state.candidates.values() if c.host == host]
    full = len(active_here) >= cap or len(state.candidates) >= quota
    if full and not (ext.links and host == state.entry.id):
        return []
    reserved = {it.observation_id for c in state.candidates.values() if c.host == host for it in c.members}
    refresh_pool(state, host, pool, reserved, cost)
    items = [it for it in pool.items if it.observation_id not in reserved]
    if len(items) < n_need:
        return []
    forced: list[list[PoolItem]] = []
    if ext.links and host == state.entry.id:
        # P2: aynı işareti taşıyan havuz kayıtları kümelemeye sokulmadan birlikte tutulur.
        pending = {c.link for c in state.candidates.values() if getattr(c, "link", None)}
        groups: dict[str, list[PoolItem]] = {}
        for it in items:
            t = getattr(it, "link", None)
            if t is not None:
                groups.setdefault(t, []).append(it)
        for t in sorted(groups):
            if t not in pending and X.resolve_link(state, t) is None and len(groups[t]) >= n_need:
                forced.append(groups[t])
        items = [it for it in items if getattr(it, "link", None) is None]
    if full:
        items = []
    K = X.cluster_k(state, im.cluster_k_entry if host == state.entry.id else im.cluster_k_concept, len(items))
    if len(items) >= n_need:
        if ext.cluster_method == "agglo" and host == state.entry.id:
            clusters = X.agglo_clusters(state, items, n_need)
        else:
            clusters = hard_em(state, items, K, im.cluster_iters, rng)
        cost["clusterings"] += 1
    else:
        clusters = []
    forced_ids = {id(cl) for cl in forced}
    clusters = forced + sorted(clusters, key=lambda c: (-len(c), min(it.observation_id for it in c)))
    host_pred, host_prior, host_stats = host_models(state, host)
    birth_prior = prior_from_predictive(host_pred, p.kappa, state.D)
    created = []
    for cl in clusters:
        is_forced = id(cl) in forced_ids
        # İşaretli (P2) küme kotaya takılmaz: eşitliği kullanıcı bildirmiştir.
        if not is_forced and len(state.candidates) >= quota:
            break
        if not is_forced and sum(1 for c in state.candidates.values() if c.host == host) >= cap:
            break
        if not is_forced and (len(cl) < n_need or len({it.scene_id for it in cl}) < sc_need):
            continue
        cl_stats = _items_stats(state.D, cl)
        cand_model = SeqModel(state.schema, birth_prior, cl_stats.copy())
        host_view = SeqModel(state.schema, host_prior, host_stats.copy())
        gains = []
        for it in cl:
            ov = ObsView(state.schema, _deq(state, it.xq), it.xq, it.mask)
            gains.append(cand_model.logpdf(ov) - host_view.logpdf(ov))
        if not is_forced and float(np.mean(gains)) <= im.cluster_min_gain:
            continue
        cid = state.ids.new_concept_id(f"candidate host={host}")
        rest_stats = host_stats.minus(cl_stats)
        cand = Candidate(cid, host, state.seq, birth_prior.copy(), list(cl),
                         SeqModel(state.schema, birth_prior.copy(), cl_stats.copy()),
                         SeqModel(state.schema, host_prior.copy(), rest_stats),
                         SeqModel(state.schema, host_prior.copy(), host_stats.copy()),
                         max(host_stats.count - len(cl), 1))
        if is_forced:
            cand.link = cl[0].link
        cand.grown = len(cl) < p.n_candidate or len({it.scene_id for it in cl}) < 2
        state.candidates[cid] = cand
        cost["candidates_created"] += 1
        created.append(cid)
    return created


def _deq(state: State, xq):
    x = xq.astype(np.float64)
    ci = state.schema.cont_idx
    x[ci] = x[ci] * state.schema.resolution
    return x


# ---------------------------------------------------------------------------
# Deneme süresi gözlemi ve kararlar
# ---------------------------------------------------------------------------
def observe_candidates(state: State, ov: ObsView, xq, mask, oid: int, update_set: list[str], cost: Cost,
                       obs=None, unexplained: bool = False) -> None:
    """0.2: ``obs`` ve ``unexplained`` verilirse (P2/P3 açıkken) açıklanamayan gözlem,
    onu sahiplenen İLK adayın üyeleri arasına da girer (işareti eşleşen aday önceliklidir)."""
    from .config import ext_of
    ext = ext_of(state.cfg)
    U = set(update_set)
    link = getattr(obs, "link", None) if (ext.links and obs is not None) else None
    grow = unexplained and obs is not None and (ext.links or ext.provisional)
    cands = list(state.candidates.values())
    if link is not None:
        cands.sort(key=lambda c: getattr(c, "link", None) != link)   # kararlı: eşleşen öne
    taken = False
    for cand in cands:
        if cand.host == state.entry.id or cand.host in U:
            cl = getattr(cand, "link", None)
            can_grow = grow and not taken and cand.host == state.entry.id
            force = can_grow and link is not None and cl == link
            deny = link is not None and cl is not None and cl != link
            if cl is not None and link is None:
                can_grow = False            # işaretli aday işaretsiz gözlemi üyeliğe almaz
            item = PoolItem(obs.observation_id, obs.encounter_id, obs.scene_id, xq.copy(), mask.copy(),
                            link) if can_grow else None
            taken = cand.observe(ov, xq, mask, oid, item, force, deny) or taken
            cost["shadow_evals"] += 1


def activate(state: State, cand: Candidate, cost: Cost) -> str:
    """Aday bir sonraki graf sürümünde ev sahibinin çocuğu olarak etkinleşir."""
    host = cand.host
    parents = [] if host == state.entry.id else [host]
    c = new_concept(state, cand.id, cand.birth_prior, parents)
    state.ids.activate(cand.id, f"host={host} G={cand.G:.4f} N={cand.N}")
    if getattr(cand, "link", None) is not None:
        from .extensions import links_of
        links_of(state)[cand.link] = cand.id
    pool = state.entry.pool if host == state.entry.id else state.concept(host).active_sample
    oids = {it.observation_id for it in cand.members}
    pool.remove_ids(oids)
    for it in cand.members:
        if host != state.entry.id:
            state.concept(host).exclusive_stats.sub(it.xq, it.mask)
        c.exclusive_stats.add(it.xq, it.mask)
        c.active_sample.items.append(it)
        c.active_sample.seen += 1
        state.audit.move(it.observation_id, c.id)
    c.aggregate_stats = c.exclusive_stats.copy()
    if host != state.entry.id:
        state.concept(host)._pred = None
        state.concept(host).last_struct_op = state.seq
    place_in_routing(state, c.id, cost)
    state.decisions.append({"op": "birth", "concept": c.id, "host": host, "G": cand.G, "N": cand.N,
                            "seq": state.seq, "encounters": list(cand.used),
                            "members": sorted(oids)})
    cost["births"] += 1
    return c.id


def retire(state: State, cand: Candidate, cost: Cost, reason: str) -> None:
    state.ids.retire(cand.id, reason)
    state.decisions.append({"op": "retire", "candidate": cand.id, "host": cand.host, "G": cand.G,
                            "N": cand.N, "seq": state.seq, "reason": reason,
                            "encounters": list(cand.used)})
    cost["retirements"] += 1


def decide_candidates(state: State) -> tuple[list[str], list[str]]:
    """Etkinleşecek ve emekli edilecek adayların kimlikleri (deterministik sıra)."""
    from .config import ext_of
    p = state.cfg.params
    timeout = ext_of(state.cfg).cand_global_timeout
    act, ret = [], []
    for cid in sorted(state.candidates, key=id_key):
        cand = state.candidates[cid]
        if cand.host != state.entry.id and cand.host not in state.nodes:
            ret.append(cid)
        elif getattr(cand, "link", None) is not None and len(cand.members) >= p.n_candidate:
            act.append(cid)                 # 0.2 (P2): eşitliği kullanıcı bildirdi; deneme aranmaz
        elif cand.N >= p.n_min and cand.G > p.delta_split and _ready(state, cand):
            act.append(cid)
        elif cand.N >= p.trial_window:
            ret.append(cid)
        elif timeout is not None and state.seq - cand.created_at >= timeout:
            ret.append(cid)                 # 0.2 (P4): küresel süre aşımı
    return act, ret


def _ready(state: State, cand: Candidate) -> bool:
    """0.2 (P3): küçük kümeden doğan aday, kalıcı olmadan önce 0.1.0'ın doğum koşulunu
    (n_aday üye, iki sahne) üyeleriyle sağlamalıdır. İşaretli (P2) adayda sahne koşulu
    aranmaz: eşitliği kullanıcı bildirmiştir."""
    if not getattr(cand, "grown", False):
        return True
    if len(cand.members) < state.cfg.params.n_candidate:
        return False
    return getattr(cand, "link", None) is not None or len({it.scene_id for it in cand.members}) >= 2
