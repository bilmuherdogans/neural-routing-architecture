"""Birleştirme (Bölüm 9.3).

Aday çifti kaynağı: ENTRY'nin sınırlı rakip çifti sayacı (hızlı öğrenmede ve
pekiştirmedeki denetim aramasında tekrar tekrar rakip kalma).
Uygulama seçimleri: bağlam kanalı, sahne arkadaşları üzerinde bağımsız
Beta-Bernoulli modeldir; sözlük öneri anındaki çağrışım komşularıdır
(``context_vocab_max`` ile sınırlı). Birleşik modelin bağlam başlangıç sayımı
n_AB ile içerme–dışlama, komşu sayımları n_Aj + n_Bj (üçlü örtüşme bilinmediği
için üst sınır; n_birleşik ile kırpılır) — yaklaşım raporda belirtilmiştir.
"""
from __future__ import annotations

import math

import numpy as np

from .graph import LinkCounter, State, sorted_ids
from .ids import id_key
from .indexing import holder_under, insert_record, propagate_envelopes, remove_record
from .messages import Cost
from .model import ObsView, SeqModel
from .structure import recompute_aggregate_scene_count, recompute_subtree, union_stats


class ContextModel:
    __slots__ = ("vocab", "n", "s")

    def __init__(self, vocab: list[str], n: int, s: np.ndarray):
        self.vocab = vocab
        self.n = n
        self.s = s.astype(np.float64)

    def logp(self, z: np.ndarray) -> float:
        q = (self.s + 1.0) / (self.n + 2.0)
        return float(np.sum(np.where(z, np.log(q), np.log1p(-q))))

    def update(self, z: np.ndarray) -> None:
        self.n += 1
        self.s += z


class MergeTrial:
    def __init__(self, a: str, b: str, created_at: int):
        self.a, self.b = a, b
        self.created_at = created_at
        self.p = {}
        self.pm: SeqModel | None = None
        self.c = {}
        self.Gv_sum = 0.0
        self.Nv = 0
        self.Gc_sum = 0.0
        self.Nc = 0
        self.ctx = {}
        self.ctx_m: ContextModel | None = None
        self.pending: dict[int, list] = {}
        self.used: list[int] = []

    @property
    def Gv(self) -> float:
        return self.Gv_sum / self.Nv if self.Nv else 0.0

    @property
    def Gc(self) -> float:
        return self.Gc_sum / self.Nc if self.Nc else 0.0


def survivor_of(state: State, a: str, b: str) -> tuple[str, str]:
    ca, cb = state.concept(a).aggregate_stats.count, state.concept(b).aggregate_stats.count
    if ca > cb or (ca == cb and id_key(a) < id_key(b)):
        return a, b
    return b, a


def eligible(state: State, a: str, b: str) -> bool:
    if not eligible_now(state, a, b):
        return False
    cd = state.cfg.params.cooldown
    for x in (a, b):
        if state.seq - state.concept(x).last_struct_op < cd:
            return False
    return True


def eligible_now(state: State, a: str, b: str, *, explicit=False) -> bool:
    """Uygulama anındaki yapısal uygunluk (ata-torun ilişkisi yok)."""
    if a not in state.nodes or b not in state.nodes or a == b:
        return False
    inactive = getattr(state, "inactive_concepts", ())
    if a in inactive or b in inactive:
        return False
    from .config import ext_of
    from .extensions import links_of, resolve_link
    if ext_of(state.cfg).link_exclusive and not explicit:
        family = {a, b} | state.ancestors(a) | state.ancestors(b) | state.descendants(a) | state.descendants(b)
        if sum(resolve_link(state, t) in family for t in list(links_of(state))) > 1:
            return False
    return not (a in state.ancestors(b) or b in state.ancestors(a))


def propose_merges(state: State, cost: Cost) -> list[tuple]:
    p, im = state.cfg.params, state.cfg.impl
    out = []
    busy = {x for pair in state.merge_trials for x in pair}
    table = state.entry.rival_pairs
    for pair in sorted(table, key=lambda pr: (-table[pr], id_key(pr[0]), id_key(pr[1]))):
        if len(state.merge_trials) >= p.merge_quota:
            break
        if table[pair] < im.merge_rival_threshold:
            continue
        a, b = pair
        if a in busy or b in busy or not eligible(state, a, b):
            continue
        del table[pair]
        tr = MergeTrial(a, b, state.seq)
        A, B = state.concept(a), state.concept(b)
        s, _ = survivor_of(state, a, b)
        tr.p = {a: SeqModel(state.schema, A.birth_prior.copy(), A.aggregate_stats.copy()),
                b: SeqModel(state.schema, B.birth_prior.copy(), B.aggregate_stats.copy())}
        tr.pm = SeqModel(state.schema, state.concept(s).birth_prior.copy(), union_stats(state, [a, b]))
        tr.c = {a: max(A.aggregate_stats.count, 1), b: max(B.aggregate_stats.count, 1)}
        neigh = {}
        for x, X in ((a, A), (b, B)):
            for j, link in X.association_out.items():
                if j not in (a, b):
                    neigh[j] = neigh.get(j, 0) + link.successes
        vocab = sorted(neigh, key=lambda j: (-neigh[j], id_key(j)))[: im.context_vocab_max]
        sa = np.array([A.association_out[j].successes if j in A.association_out else 0 for j in vocab])
        sb = np.array([B.association_out[j].successes if j in B.association_out else 0 for j in vocab])
        n_ab = A.association_out[b].successes if b in A.association_out else 0
        n_m = A.scene_count + B.scene_count - n_ab
        tr.ctx = {a: ContextModel(vocab, A.scene_count, sa), b: ContextModel(vocab, B.scene_count, sb)}
        tr.ctx_m = ContextModel(vocab, n_m, np.minimum(sa + sb, max(n_m, 0)))
        state.merge_trials[pair] = tr
        busy |= {a, b}
        cost["merge_trials_created"] += 1
        out.append(pair)
    return out


def observe_merges(state: State, ov: ObsView, xq, mask, oid: int, scene_id: int,
                   update_set: list[str], cost: Cost) -> None:
    U = set(update_set)
    for pair, tr in state.merge_trials.items():
        ina, inb = tr.a in U, tr.b in U
        if ina == inb:
            continue  # ikisinin de dışında ya da ortak torun: kullanılmaz
        which = tr.a if ina else tr.b
        lp = {x: tr.p[x].logpdf(ov) for x in (tr.a, tr.b)}
        lpm = tr.pm.logpdf(ov)
        tot = tr.c[tr.a] + tr.c[tr.b]
        la = math.log(tr.c[tr.a] / tot) + lp[tr.a]
        lb = math.log(tr.c[tr.b] / tot) + lp[tr.b]
        tr.Gv_sum += float(np.logaddexp(la, lb)) - lpm
        tr.Nv += 1
        tr.used.append(oid)
        k = tr.a if la >= lb else tr.b          # sert atama (etiket bedavaya bilinmez)
        tr.p[k].update(xq, mask)
        tr.c[k] += 1
        tr.pm.update(xq, mask)
        tr.pending.setdefault(scene_id, []).append((oid, which))
        cost["shadow_evals"] += 1


def merge_scene_closed(state: State, scene_id: int, present: list[str]) -> None:
    pres = set(present)
    for tr in state.merge_trials.values():
        items = tr.pending.pop(scene_id, None)
        if not items:
            continue
        z = np.array([j in pres for j in tr.ctx_m.vocab], dtype=bool)
        for oid, which in items:
            tr.Gc_sum += tr.ctx[which].logp(z) - tr.ctx_m.logp(z)
            tr.Nc += 1
            tr.ctx[which].update(z)
            tr.ctx_m.update(z)


def decide_merges(state: State) -> tuple[list[tuple], list[tuple]]:
    p, im = state.cfg.params, state.cfg.impl
    do, end = [], []
    for pair in sorted(state.merge_trials, key=lambda pr: (id_key(pr[0]), id_key(pr[1]))):
        tr = state.merge_trials[pair]
        if tr.a not in state.nodes or tr.b not in state.nodes:
            end.append(pair)
        elif (tr.Nv >= p.n_min and tr.Nc >= im.merge_min_context
              and tr.Gv < p.delta_merge_view and tr.Gc < p.delta_merge_context):
            do.append(pair)
        elif tr.Nv >= p.trial_window:
            end.append(pair)
    return do, end


def apply_merge(state: State, a: str, b: str, cost: Cost, retire_candidate) -> str:
    """Daha çok karşılaşması olan kimlik kalır; diğeri MERGED_INTO olur."""
    s, o = survivor_of(state, a, b)
    S, O = state.concept(s), state.concept(o)
    entry = state.entry
    for cid in sorted(state.candidates, key=id_key):
        if state.candidates[cid].host == o:
            retire_candidate(state.candidates.pop(cid), "host merged")
    for pair in [pr for pr in state.merge_trials if o in pr]:
        del state.merge_trials[pair]
    old_anc = state.ancestors(s) | state.ancestors(o)
    for x in (o, s):
        if x in entry.shortcuts:
            entry.routing_table.remove(x)
            state.concept(x).routing_parents.pop(entry.id, None)
            del entry.shortcuts[x]
    # -- çocuklar: o'nun çocukları s'ye bağlanır
    for ch in sorted_ids(O.semantic_children):
        C = state.concept(ch)
        remove_record(state, holder_under(state, ch, o), ch, cost)
        del C.semantic_parents[o]
        link = O.spec_out.pop(ch, LinkCounter())
        if ch in S.semantic_children:
            S.spec_out[ch].trials += link.trials
            S.spec_out[ch].successes += link.successes
        else:
            C.semantic_parents[s] = None
            S.semantic_children[ch] = None
            S.spec_out[ch] = link
            insert_record(state, s, ch, C.envelope, cost)
    O.semantic_children.clear()
    # -- ebeveynler: o'nun ebeveynleri s'yi çocuk olarak alır
    was_root_s = not S.semantic_parents
    for par in sorted_ids(O.semantic_parents):
        P = state.concept(par)
        remove_record(state, holder_under(state, o, par), o, cost)
        del P.semantic_children[o]
        link = P.spec_out.pop(o, LinkCounter())
        if s not in P.semantic_children:
            P.semantic_children[s] = None
            P.spec_out[s] = link
            S.semantic_parents[par] = None
            insert_record(state, par, s, S.envelope, cost)
    if not O.semantic_parents:
        remove_record(state, holder_under(state, o, entry.id), o, cost)
    if was_root_s and S.semantic_parents:
        remove_record(state, holder_under(state, s, entry.id), s, cost)
    O.semantic_parents.clear()
    # -- istatistikler (tek sayım)
    S.exclusive_stats.add_stats(O.exclusive_stats)
    O.exclusive_stats = type(O.exclusive_stats)(state.D)
    del state.nodes[o]
    for c in sorted_ids(old_anc | state.ancestors(s) | {s}):
        if c in state.nodes:
            recompute_subtree(state, c)
    # -- çağrışımlar, olaylar, örnekler, çözülmemiş kayıtlar korunur
    n_so = S.association_out[o].successes if o in S.association_out else 0
    new_scenes = S.scene_count + O.scene_count - n_so
    for j, link in O.association_out.items():
        if j == s:
            continue
        L = S.association_out.setdefault(j, LinkCounter())
        L.successes = min(L.successes + link.successes, new_scenes)
        if j in state.nodes:
            J = state.concept(j)
            back = J.association_out.pop(o, None)
            if back is not None:
                Lb = J.association_out.setdefault(s, LinkCounter(trials=J.scene_count))
                Lb.successes = min(Lb.successes + back.successes, J.scene_count)
    S.association_out.pop(o, None)
    S.scene_count = new_scenes
    for link in S.association_out.values():
        link.trials = new_scenes
    # 11.3: eski kimlik ve ilk olay kayıtları arşivde korunur, eski kimlikten erişilebilir.
    state.ids.archive[o] = {"merged_into": s, "seq": state.seq,
                            "first_episodes": [ep for ep in O.episodes.episodes if ep.permanent]}
    for ep in O.episodes.episodes:
        S.episodes.add(ep, state.loss)
    from .memory import SceneSketch
    S.scene_sketch = SceneSketch.union([S.scene_sketch, O.scene_sketch], S.scene_sketch.k)
    n1, n2 = S.typical_evidence.n, O.typical_evidence.n
    if n1 + n2:
        S.typical_evidence.mean = (S.typical_evidence.mean * n1 + O.typical_evidence.mean * n2) / (n1 + n2)
        S.typical_evidence.n = n1 + n2
    for it in O.active_sample.items:
        if len(S.active_sample.items) < S.active_sample.quota:
            S.active_sample.items.append(it)
        else:
            state.loss["reservoir_merge_overflow"] += 1
    for oid, it in O.unresolved.items.items():
        it.assigned_to = s
        S.unresolved.add(it, state.loss)
    for i, node in enumerate(state.audit.assign):
        if node == o:
            state.audit.assign[i] = s
    entry.rival_pairs = {pr: c for pr, c in entry.rival_pairs.items() if o not in pr}
    O.status = f"MERGED_INTO:{s}"
    state.ids.merge(o, s)
    S.last_struct_op = state.seq
    S._pred = None
    for c in [s] + sorted_ids(state.ancestors(s)):
        recompute_aggregate_scene_count(state, c)
    propagate_envelopes(state, [s] + sorted_ids(state.ancestors(s)), cost)
    cost["merges"] += 1
    return s
