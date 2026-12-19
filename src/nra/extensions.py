"""0.2 önerileri (P1, P3, P5a ve ortak yardımcılar) — ``NRA_Iyilestirme_Onerisi.md``.

Hepsi ``Config.ext`` bayraklarıyla açılır; bayraklar kapalıyken bu modülün hiçbir
işlevi sonucu değiştirmez (0.1.0 davranışı).

Tanımanın ikinci aşaması (``post``): mesajlaşan sorgu bittikten SONRA çalışır.

* P5(a) boyut ağırlığı: kavramı referanstan ayırmayan boyutların kanıta katkısı
  azaltılır; sonuç seçimi (7.5) ağırlıklı kanıtla yeniden yapılır.
* P1 örnek kanıtı: sorgu, kavramın saklı öğrenme örneklerine (``active_sample``)
  yakınsa ve en yakın rakip kavramdan belirgin biçimde daha yakınsa, model kanıtı
  eşiğin altında kalsa da kavram kabul edilir ("kurtarma"). İsteğe bağlı "veto":
  model kabul etmiş ama örnekler çok uzaksa sonuç geri çekilir.
* P3 geçici kavram: sonuç yoksa, deneme süresindeki adayların modeli eşiği
  geçiyor mu diye bakılır; geçen aday "geçici" diye bildirilir (grafa girmez).

SINIR: ikinci aşama zarf/üst sınır güvencesinin (7.2, 7.7) dışındadır. Kavram
sayısı ``rescore_limit``'i aşmıyorsa bütün kavramlara, aşıyorsa yalnızca sorgunun
açtığı kavramlara bakar; maliyeti ``ext_rescore_evals`` sayacına yazılır.
"""
from __future__ import annotations

import numpy as np

from .config import ext_of
from .graph import ConceptNode, State, sorted_ids
from .ids import id_key
from .model import logpdf, logpdf_parts
from .schema import Observation
from .selection import COMPLETED, NO_MATCH, QueryResult, select_result


# ---------------------------------------------------------------------------
# P2 yardımcıları: işaret ↔ kavram
# ---------------------------------------------------------------------------
def links_of(state: State) -> dict:
    lk = getattr(state, "links", None)
    if lk is None:
        lk = {}
        state.links = lk
    return lk


def resolve_link(state: State, token: str | None) -> str | None:
    """İşaretin bağlı olduğu güncel (birleşmeleri izleyen) kavram; yoksa None."""
    if token is None:
        return None
    lk = links_of(state)
    cid = lk.get(token)
    if cid is None:
        return None
    cur = state.ids.resolve(cid)
    if cur not in state.nodes or not isinstance(state.nodes[cur], ConceptNode):
        del lk[token]
        return None
    if cur != cid:
        lk[token] = cur
    return cur


def token_of(state: State, cid: str) -> str | None:
    for t in sorted(links_of(state)):
        if resolve_link(state, t) == cid:
            return t
    return None


def link_free(state: State, cid: str) -> bool:
    """Kavram yeni bir işaret alabilir mi? Kendisi bağlıysa hayır. ``Ext.link_exclusive`` açıksa ataları ya da
    torunları bağlıyken de hayır: alt kavram üstündeki nesneye, üst kavram altındaki nesnelere aittir; yeni bir ad
    oraya bağlanırsa iki nesne aynı dalda karışır."""
    family = {cid}
    if ext_of(state.cfg).link_exclusive:
        family |= state.ancestors(cid) | state.descendants(cid)
    return not any(resolve_link(state, t) in family for t in sorted(links_of(state)))


# ---------------------------------------------------------------------------
# P4 yardımcıları: kota ve küme sayısı
# ---------------------------------------------------------------------------
def candidate_quota(state: State) -> int:
    p, ext = state.cfg.params, ext_of(state.cfg)
    if not ext.cand_quota_dynamic:
        return p.candidate_quota
    extra = len(state.entry.pool) // max(min_members(state), 1)
    return int(min(max(ext.cand_quota_max, p.candidate_quota), p.candidate_quota + extra))


def host_cap(state: State, host: str) -> int:
    im, ext = state.cfg.impl, ext_of(state.cfg)
    if ext.cand_quota_dynamic and host == state.entry.id:
        return max(im.max_candidates_per_host, candidate_quota(state) // 2)
    return im.max_candidates_per_host


def min_members(state: State) -> int:
    p, ext = state.cfg.params, ext_of(state.cfg)
    return min(ext.provisional_min_members, p.n_candidate) if ext.provisional else p.n_candidate


def min_scenes(state: State) -> int:
    ext = ext_of(state.cfg)
    return min(ext.provisional_min_scenes, 2) if ext.provisional else 2


def cluster_k(state: State, base_k: int, n_items: int) -> int:
    ext = ext_of(state.cfg)
    if not ext.cluster_k_dynamic:
        return base_k
    return int(max(base_k, min(ext.cluster_k_max, n_items // max(min_members(state), 1))))


def agglo_clusters(state: State, items: list, n_need: int) -> list[list]:
    """ENTRY havuzu için toplaşmalı kümeleme (uygulama seçimi; ``cluster_method="agglo"``).
    Uzaklık: arka plan ölçeğiyle standartlaştırılmış sürekli boyutlarda Öklid; bağlantı:
    ortalama. Küme sayısı 2..n/n_need arasında ortalama siluetle seçilir; en iyi siluet
    ``cluster_min_silhouette``'in altındaysa havuz tek küme sayılır. Deterministiktir."""
    from scipy.cluster.hierarchy import fcluster, linkage
    from scipy.spatial.distance import pdist, squareform
    ext = ext_of(state.cfg)
    n = len(items)
    ci = state.schema.cont_idx
    if n < 2 * n_need or not len(ci):
        return [list(items)]
    Xm = np.stack([it.xq[ci] for it in items]).astype(np.float64) * state.schema.resolution / _scale(state)
    Mm = np.stack([it.mask[ci] for it in items])
    Xm = np.where(Mm, Xm, 0.0)
    cond = pdist(Xm)
    if not np.isfinite(cond).all() or cond.max() <= 0:
        return [list(items)]
    Z = linkage(cond, method="average")
    D = squareform(cond)
    best = None
    for k in range(2, max(2, n // n_need) + 1):
        lab = fcluster(Z, k, criterion="maxclust")
        ks = np.unique(lab)
        if len(ks) < 2:
            continue
        H = (lab[:, None] == ks[None, :]).astype(np.float64)       # n×k tek-sıcak
        sizes = H.sum(0)
        S = D @ H                                                   # her noktadan her kümeye uzaklık toplamı
        own = H.argmax(1)
        own_n = sizes[own]
        a = S[np.arange(n), own] / np.maximum(own_n - 1, 1)
        other = S / sizes[None, :]
        other[np.arange(n), own] = np.inf
        b = other.min(1)
        sil = np.where(own_n > 1, (b - a) / np.maximum(np.maximum(a, b), 1e-12), 0.0)
        score = float(sil.mean())
        if best is None or score > best[0] + 1e-12:
            best = (score, lab)
    if best is None or best[0] < ext.cluster_min_silhouette:
        return [list(items)]
    lab = best[1]
    return [[items[i] for i in range(n) if lab[i] == k] for k in sorted(set(lab.tolist()))]


# ---------------------------------------------------------------------------
# P1: örnek uzaklıkları
# ---------------------------------------------------------------------------
def _scale(state: State) -> np.ndarray:
    return np.maximum(state.background.predictive(state.schema).scale, 1e-9)


def _sample_matrix(state: State, c: ConceptNode):
    """(n×dc gerçek birimli örnekler, n×dc maske); kavramın saklı örneklerinden."""
    items = c.active_sample.items
    key = (len(items), c.active_sample.seen, items[-1].observation_id if items else -1)
    cache = getattr(c, "_ex_cache", None)
    if cache is not None and cache[0] == key:
        return cache[1], cache[2]
    ci = state.schema.cont_idx
    if not items or not len(ci):
        X = np.zeros((0, len(ci)))
        M = np.zeros((0, len(ci)), dtype=bool)
    else:
        X = np.stack([it.xq[ci] for it in items]).astype(np.float64) * state.schema.resolution
        M = np.stack([it.mask[ci] for it in items])
    c._ex_cache = (key, X, M, None)
    return X, M


def _dists(x, m, X, M, scale) -> np.ndarray:
    both = M & m[None, :]
    z = np.where(both, (X - x[None, :]) / scale[None, :], 0.0)
    cnt = np.maximum(both.sum(1), 1)
    return np.sqrt((z * z).sum(1) / cnt)


def _knn(d: np.ndarray, k: int) -> float:
    if not len(d):
        return float("inf")
    return float(np.sort(d)[:k].mean())


def exemplar_distance(state: State, c: ConceptNode, x, m) -> float:
    X, M = _sample_matrix(state, c)
    return _knn(_dists(x, m, X, M, _scale(state)), ext_of(state.cfg).ex_k)


def exemplar_spread(state: State, c: ConceptNode) -> float:
    """Kavramın iç yayılımı: her örneğin, ötekilere k-en-yakın uzaklığının en büyüğü."""
    X, M = _sample_matrix(state, c)
    cache = c._ex_cache
    if cache[3] is not None:
        return cache[3]
    k = ext_of(state.cfg).ex_k
    n = len(X)
    if n < 2:
        sp = 0.0
    else:
        sc = _scale(state)
        sp = max(_knn(np.delete(_dists(X[i], M[i], X, M, sc), i), k) for i in range(n))
    c._ex_cache = (cache[0], cache[1], cache[2], sp)
    return sp


def _related(state: State, a: str, b: str) -> bool:
    return a == b or a in state.ancestors(b) or b in state.ancestors(a)


# ---------------------------------------------------------------------------
# P5(a): boyut ağırlıkları
# ---------------------------------------------------------------------------
def dim_weights(state: State, c: ConceptNode, pred0) -> np.ndarray:
    """Sürekli boyut başına w ∈ (0,1): kavramın öngörüsü ile referans arasındaki
    simetrik ayrışma J'den w = J / (J + τ). İkili boyutlar ağırlıksız (1)."""
    pc = state.predictive(c)
    vc, v0 = pc.scale ** 2, pred0.scale ** 2
    dm2 = (pc.loc - pred0.loc) ** 2
    J = 0.25 * (vc / v0 + v0 / vc - 2.0) + 0.25 * dm2 * (1.0 / vc + 1.0 / v0)
    return J / (J + ext_of(state.cfg).dimw_tau)


def weighted_evidence(state: State, c: ConceptNode, snap) -> float:
    pred0 = state.background.reference(state.schema, state.cfg)
    lc, lb = logpdf_parts(state.predictive(c), snap.ov)
    w = dim_weights(state, c, pred0)
    return float((w * (lc - snap.logp0_c)).sum() + (lb - snap.logp0_b).sum())


# ---------------------------------------------------------------------------
# İkinci aşama
# ---------------------------------------------------------------------------
def _scope(state: State, res: QueryResult) -> list[ConceptNode]:
    ext = ext_of(state.cfg)
    cs = [c for c in state.concepts() if c.id not in getattr(state, "inactive_concepts", ())]
    if len(cs) <= ext.rescore_limit:
        return sorted(cs, key=lambda c: id_key(c.id))
    return [state.concept(c) for c in sorted_ids(res.evidences) if c in state.nodes]


def _fill(state: State, res: QueryResult, c: ConceptNode, ev: float) -> None:
    """Sorgunun açmadığı bir kavramı sonuca tanıtır (ebeveyn zinciriyle birlikte)."""
    stack = [c.id]
    while stack:
        cid = stack.pop()
        node = state.concept(cid)
        if cid not in res.parents:
            res.parents[cid] = tuple(sorted_ids(node.semantic_parents))
            res.counts[cid] = node.aggregate_stats.count
        stack.extend(p for p in node.semantic_parents if p not in res.parents)
    res.evidences[c.id] = ev


def _clear(res: QueryResult, via: str) -> None:
    res.status = NO_MATCH
    res.best = res.reported = res.canonical_owner = None
    res.evidence_score = None
    res.rivals, res.alternatives, res.Q, res.M = [], [], [], []
    res.via = via


def post(state: State, obs: Observation, res: QueryResult, cost=None) -> QueryResult:
    cfg = state.cfg
    ext = ext_of(cfg)
    if not ext.any_post() or res.status not in (COMPLETED, NO_MATCH):
        return res
    from .recognition import Snapshot, node_evidence
    snap = Snapshot(state, obs)
    T = cfg.params.T_recog
    ci = state.schema.cont_idx
    x, m = obs.x[ci], obs.mask[ci]
    scope = _scope(state, res) if (ext.dim_weights or ext.exemplar) else []
    if cost is not None and scope:
        cost["ext_rescore_evals"] += len(scope)

    # -- P5(a): ağırlıklı kanıtla yeniden seçim -------------------------------------
    if ext.dim_weights and scope:
        new = QueryResult(res.query_id, res.graph_version, res.status, None, None, None)
        for c in scope:
            _fill(state, new, c, weighted_evidence(state, c, snap))
        S = max(new.evidences.values())
        new.S_best = S
        new.status = COMPLETED if S >= T else NO_MATCH
        select_result(new, cfg)
        for f in ("status", "best", "evidence_score", "reported", "alternatives", "rivals",
                  "canonical_owner", "Q", "M", "evidences", "parents", "counts", "ancestors_best",
                  "valid_semantic_paths", "S_best"):
            setattr(res, f, getattr(new, f))
        res.via = "dim_weights"

    # -- P1: örnek kanıtı ---------------------------------------------------------------
    if ext.exemplar and scope and len(ci):
        has = [c for c in scope if len(c.active_sample.items) >= ext.ex_min_samples]
        if res.status == COMPLETED and res.reported is not None and ext.ex_veto:
            b = state.concept(res.canonical_owner or res.reported)
            if len(b.active_sample.items) >= ext.ex_min_samples:
                sp = exemplar_spread(state, b)
                if sp > 0 and exemplar_distance(state, b, x, m) > ext.ex_veto_spread * sp:
                    _clear(res, "exemplar_veto")
        if res.status == NO_MATCH and has:
            d = {c.id: exemplar_distance(state, c, x, m) for c in has}
            best = min(d, key=lambda k: (d[k], id_key(k)))
            B = state.concept(best)
            sp = exemplar_spread(state, B)
            ok = sp > 0 and d[best] <= ext.ex_spread * sp
            if ok:
                rivals = [d[k] for k in d if not _related(state, k, best)]
                if rivals and d[best] > ext.ex_margin * min(rivals):
                    ok = False
            if ok:
                E = res.evidences.get(best)
                if E is None:
                    E = node_evidence(state, B, snap)
                _fill(state, res, B, E)
                res.status = COMPLETED
                res.best = res.reported = res.canonical_owner = best
                res.evidence_score = max(E, T)     # örnek kanıtıyla kabul: eşik değerinde sayılır
                res.ancestors_best = state.ancestors(best)
                res.rivals, res.alternatives = [], []
                res.Q, res.M = [best], [best]
                res.via = "exemplar"

    # -- P3: geçici kavram -----------------------------------------------------------------
    if ext.provisional and res.status == NO_MATCH and state.candidates:
        base = float(snap.logp0_c.sum() + snap.logp0_b.sum())
        scores = {}
        for cid in sorted(state.candidates, key=id_key):
            cand = state.candidates[cid]
            if cand.c_cand < ext.provisional_min_members:
                continue
            if cost is not None:
                cost["ext_provisional_evals"] += 1     # 14.18: mesaj sayımının dışında, ayrı sayaç
            E = logpdf(cand.cand.pred, snap.ov) - base
            key = getattr(cand, "link", None) or cid
            if key not in scores or E > scores[key][1]:
                scores[key] = (cid, E)
        ranked = sorted(scores.values(), key=lambda item: -item[1])
        if ranked and ranked[0][1] >= T:
            if len(ranked) == 1 or ranked[0][1] - ranked[1][1] >= state.cfg.params.s_min:
                res.provisional, res.provisional_evidence = ranked[0]
            else:
                res.via = "provisional_tie"
    return res


def recognize_ext(state: State, obs: Observation, ids, budget=None, cost=None) -> QueryResult:
    from .recognition import recognize
    return post(state, obs, recognize(state, obs, ids, budget), cost)
