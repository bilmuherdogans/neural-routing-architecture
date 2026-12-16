"""Arama çekirdeği için ayrı deney kolu: zarf × arama sırası (kurulmuş, durağan graflar).

Üretim yolu (``recognize``, ``Config`` varsayılanları, ``nra/envelope.py``) DEĞİŞMEZ; buradaki
seçenekler yalnızca bu deney kolunda yaşar.

* Zarf ``box``        — üretimdeki kutu zarfı (``EnvTable.bounds``; Bölüm 17 seçimi).
* Zarf ``functional`` — tablo kaydı başına, her sürekli boyut için parçalı sabit bir üst zarf
  g_k: her bölmede g_k ≥ alt ağdaki bütün kavramların o bölmedeki en yüksek log yoğunluğu.
  Student-t tek tepeli olduğundan bölme içi en yüksek değer: konum bölmedeyse tepe, değilse
  yakın uçtaki değer. Izgaranın dışı için iki açık uç bölmesi. Düğümün zarfı, kendi
  yoğunluğunun bölmeli üst sınırı ile tablo kayıtlarının zarflarının noktasal en büyüğüdür
  (doğum önselinden gelen parametreler predictive'in içindedir, 7.2). İkili boyutlar kutudaki
  gibi (q aralığı). Güvenlik koşulsuzdur; kayan nokta payı korunur. Zarf gösterimi Bölüm 17'ye
  göre uygulama seçimidir.
* Sıra ``level``      — 7.3'teki düzey düzey akış (hüküm); üretimle sorgu sorgu aynı sayımlar.
* Sıra ``best_first`` — toplayıcı açılmamış dalları üst sınıra göre önceliklendirir (eşitlikte
  kimlik), en yüksek sınırlı dal(lar)ı açar, her tur sonunda S_best'i günceller ve kalan en
  yüksek sınır max(T_tanı, S_best − s_min)'in altına düşünce durur. ``batch = 1`` katı tür (tur
  başına bir dal), ``batch > 1`` toplu tür. Bu sıra şartnamede (7.3) DEĞİLDİR; kalıcı olması
  0.2'de kullanıcı onayı gerektirir.
* Sıra ``dive_then_level`` — hibrit: (1) dalış: ENTRY'den başlayıp her adımda üst sınırı en
  yüksek çocuğa inilir (tek yol); çocuk kalmayınca ya da en yüksek sınır max(T_tanı, S_best −
  s_min)'in altına düşünce durur; bulunan en yüksek kanıt S_best'in başlangıç değeri olur.
  (2) tarama: 7.3'teki düzey düzey arama, S_best dalıştan gelen değerle başlar. Dalışta ziyaret
  edilen düğümler yeniden ziyaret edilmez; dalı eşiğin üstündeyse saklanan çocukları taramada
  yine değerlendirilir (yeni mesaj gerekmez; çocuklar açılırken ebeveyne EXPAND gider). Bu sıra
  da şartnamede (7.3) değildir.

Taşıma kuralları üretimle aynıdır: RECOGNIZE bir atlama; REPORT yürütme yolundan röleyle
(derinlik kadar); EXPAND ebeveyne yürütme yolundan (ebeveynin derinliği kadar); EVALUATE ve
yanıtı anlamsal yoldan. Mesaj ve atlama ayrı sayılır.
"""
from __future__ import annotations

import heapq
import math
from dataclasses import dataclass

import numpy as np

from .graph import ConceptNode, State
from .ids import id_key
from .messages import Cost
from .model import t_const
from .recognition import Snapshot, node_evidence, semantic_distances
from .schema import Observation
from .selection import Known, QueryResult, Unopened, select_result, status_from

NU_PIECES_BOX = None  # üretimdeki parça sayısı state.cfg.impl.nu_pieces'ten okunur


# ---------------------------------------------------------------------------
# Fonksiyonel zarf
# ---------------------------------------------------------------------------
class Grid:
    """Boyut başına sabit ızgara: [merkez − w·ölçek, merkez + w·ölçek] aralığında G eşit
    bölme + iki açık uç bölmesi (toplam G + 2)."""

    def __init__(self, centers: np.ndarray, scales: np.ndarray, G: int, width: float = 4.0):
        self.G = int(G)
        self.lo = centers - width * scales
        self.hi = centers + width * scales
        t = np.linspace(0.0, 1.0, self.G + 1)
        self.edges = self.lo[:, None] + (self.hi - self.lo)[:, None] * t[None, :]   # (Dc, G+1)
        self.edges[:, 0] = self.lo
        self.edges[:, -1] = self.hi

    def bins(self, xc: np.ndarray) -> np.ndarray:
        w = (self.hi - self.lo) / self.G
        j = np.floor((xc - self.lo) / w).astype(np.int64) + 1
        j = np.where(xc < self.lo, 0, j)
        j = np.where(xc >= self.hi, self.G + 1, j)
        return np.clip(j, 0, self.G + 1)


def bin_max_logpdf(nu: np.ndarray, loc: np.ndarray, scale: np.ndarray, grid: Grid) -> np.ndarray:
    """Bir Student-t yoğunluğunun her bölmedeki en yüksek log değeri; (Dc, G+2).
    Kanıtla aynı formül: C(ν) − ln s − ((ν+1)/2)·ln(1 + z²/ν)."""
    cnu = t_const(nu)
    ls = np.log(scale)
    peak = cnu - ls
    E = grid.edges
    z = (E - loc[:, None]) / scale[:, None]
    lpE = cnu[:, None] - ls[:, None] - 0.5 * (nu[:, None] + 1.0) * np.log1p(z * z / nu[:, None])
    a, b = E[:, :-1], E[:, 1:]
    inside = (a <= loc[:, None]) & (loc[:, None] <= b)
    left = loc[:, None] < a
    inner = np.where(inside, peak[:, None], np.where(left, lpE[:, :-1], lpE[:, 1:]))
    open_lo = np.where(loc <= E[:, 0], peak, lpE[:, 0])
    open_hi = np.where(loc >= E[:, -1], peak, lpE[:, -1])
    return np.concatenate([open_lo[:, None], inner, open_hi[:, None]], axis=1)


class FTable:
    """Bir yönlendirme tablosunun fonksiyonel zarf kopyaları (yığılmış)."""

    def __init__(self, ids: list, g: np.ndarray, qlo: np.ndarray, qhi: np.ndarray):
        self.ids = list(ids)
        self.g = g            # (R, Dc, G+2)
        self.logq_hi = np.log(qhi) if len(ids) else qhi
        self.log1m_qlo = np.log1p(-qlo) if len(ids) else qlo

    def bounds(self, bins: np.ndarray, mc, xb, mb, logp0_c, logp0_b, eps: float) -> np.ndarray:
        if not self.ids:
            return np.zeros(0)
        Dc = self.g.shape[1]
        vals = self.g[:, np.arange(Dc), bins]                     # (R, Dc)
        sup_c = np.where(mc[None, :], vals - logp0_c[None, :] + eps, 0.0)
        sup_b = np.where(xb[None, :], self.logq_hi, self.log1m_qlo)
        sup_b = np.where(mb[None, :], sup_b - logp0_b[None, :] + eps, 0.0)
        return sup_c.sum(axis=1) + sup_b.sum(axis=1)


class FunctionalEnv:
    """Durağan bir graf için bütün düğümlerin fonksiyonel zarfları ve tablo kopyaları."""

    def __init__(self, state: State, G: int, width: float = 4.0):
        sch = state.schema
        pred0 = state.background.predictive(sch)
        self.grid = Grid(pred0.loc, pred0.scale, G, width)
        self.G = int(G)
        self.width = width
        self.env: dict = {}
        self.state = state
        sys_nodes = state.nodes

        def compute(nid):
            if nid in self.env:
                return self.env[nid]
            node = sys_nodes[nid]
            gs, qls, qhs = [], [], []
            if isinstance(node, ConceptNode):
                p = state.predictive(node)
                gs.append(bin_max_logpdf(p.nu, p.loc, p.scale, self.grid))
                qls.append(p.q)
                qhs.append(p.q)
            for ch in node.routing_table.ids:
                g, ql, qh = compute(ch)
                gs.append(g)
                qls.append(ql)
                qhs.append(qh)
            out = (np.max(np.stack(gs), axis=0), np.min(np.stack(qls), axis=0), np.max(np.stack(qhs), axis=0))
            self.env[nid] = out
            return out

        for nid in sorted(sys_nodes, key=id_key):
            compute(nid)
        self.tables = {}
        for holder in [state.entry] + list(sys_nodes.values()):
            ids = list(holder.routing_table.ids)
            if ids:
                g = np.stack([self.env[i][0] for i in ids])
                ql = np.stack([self.env[i][1] for i in ids])
                qh = np.stack([self.env[i][2] for i in ids])
            else:
                g = np.zeros((0, len(sch.cont_idx), self.G + 2))
                ql = qh = np.zeros((0, len(sch.bin_idx)))
            self.tables[holder.id] = FTable(ids, g, ql, qh)

    def bytes_per_record(self, schema) -> int:
        return 8 * (len(schema.cont_idx) * (self.G + 2) + 2 * len(schema.bin_idx))


def box_bytes_per_record(schema) -> int:
    """Kutu kaydının saklanan parametreleri: (μ, s, ν) aralıkları + q aralığı."""
    return 8 * (6 * len(schema.cont_idx) + 2 * len(schema.bin_idx))


# ---------------------------------------------------------------------------
# Deney motoru
# ---------------------------------------------------------------------------
@dataclass
class _Branch:
    node: str
    bound: float
    parent: str
    ttl: int
    shortcut: bool = False


class ArmQuery:
    def __init__(self, state: State, obs: Observation, env: str, order: str, budget: float,
                 batch: int, fenv: FunctionalEnv | None):
        if env not in ("box", "functional") or order not in ("level", "best_first", "dive_then_level"):
            raise ValueError("bilinmeyen kol")
        if env == "functional" and fenv is None:
            raise ValueError("functional zarf için FunctionalEnv gerekli")
        self.state, self.cfg = state, state.cfg
        self.snap = Snapshot(state, obs)
        self.env, self.order, self.budget, self.batch, self.fenv = env, order, budget, max(1, int(batch)), fenv
        self.entry_id = state.entry.id
        self.ttl0 = self.cfg.params.ttl
        self.cost = Cost()
        self.known: dict = {}
        self.exec_parent: dict = {}
        self.execution_path: list = []
        self.unopened: list = []
        self.pruned: list = []
        self.shortcut_uses: list = []
        self.requests: list = []
        self.replies: list = []
        self.S_best = None
        self.visits = 0
        self.rounds_search = 0
        self.rounds_dive = 0
        self.rounds_eval = 0
        self.local_ops = 0
        self.records = 0
        self._mid = 0
        ov = self.snap.ov
        self.bins = fenv.grid.bins(ov.xc) if env == "functional" else None
        self.dc = len(state.schema.cont_idx)
        self.db = len(state.schema.bin_idx)

    # -- yardımcılar -----------------------------------------------------------
    def _req(self) -> int:
        self._mid += 1
        return self._mid

    def _threshold(self) -> float:
        p = self.cfg.params
        return p.T_recog if self.S_best is None else max(p.T_recog, self.S_best - p.s_min)

    def _anchor(self, parent):
        cur = parent
        while cur is not None and cur != self.entry_id:
            k = self.known.get(cur)
            if k is None:
                return None
            if k.kind == "CONCEPT":
                return cur
            cur = k.via
        return None

    def _bounds(self, node) -> list:
        ov, snap = self.snap.ov, self.snap
        eps = self.cfg.impl.bound_eps
        R = len(node.routing_table.ids)
        self.records += R
        if self.env == "box":
            U = node.routing_table.bounds(ov.xc, ov.mc, ov.xb, ov.mb, snap.logp0_c, snap.logp0_b, eps)
            self.local_ops += R * (self.dc * self.cfg.impl.nu_pieces + self.db)
            return list(zip(node.routing_table.ids, U.tolist()))
        tab = self.fenv.tables[node.id]
        U = tab.bounds(self.bins, ov.mc, ov.xb, ov.mb, snap.logp0_c, snap.logp0_b, eps)
        self.local_ops += R * (self.dc + self.db)
        return list(zip(tab.ids, U.tolist()))

    def _visit(self, br: _Branch, rnd: int) -> list:
        """RECOGNIZE (1 atlama) → düğüm hesaplar → REPORT (derinlik kadar atlama)."""
        rid = self._req()
        self.requests.append(rid)
        self.cost.add("RECOGNIZE", 1)
        self.execution_path.append((rnd, br.parent, br.node))
        self.exec_parent.setdefault(br.node, br.parent)
        if br.shortcut:
            self.shortcut_uses.append(br.node)
        node = self.state.node(br.node)
        depth = self.ttl0 - br.ttl
        if isinstance(node, ConceptNode):
            E = node_evidence(self.state, node, self.snap)
            parents = tuple(sorted(node.semantic_parents, key=id_key))
            self.known[br.node] = Known("CONCEPT", E, parents, node.aggregate_stats.count, br.ttl,
                                        self.exec_parent.get(br.node, self.entry_id), rnd, route=depth)
            self.cost["V_concept"] += 1
        else:
            self.known[br.node] = Known("INDEX", None, (), 0, br.ttl,
                                        self.exec_parent.get(br.node, self.entry_id), rnd, route=depth)
            self.cost["V_index"] += 1
        children = self._bounds(node)
        self.cost.add("REPORT", depth)
        self.replies.append(rid)
        self.visits += 1
        return [_Branch(c, U, br.node, br.ttl - 1) for c, U in children]

    def _expand_messages(self, picks: list) -> None:
        parents = {}
        for br in picks:
            if br.parent != self.entry_id:
                parents.setdefault(br.parent, 0)
        for par in sorted(parents, key=id_key):
            self.cost.add("EXPAND", self.known[par].route)

    def _update_sbest(self) -> None:
        for k in self.known.values():
            if k.kind == "CONCEPT" and k.evidence is not None:
                if self.S_best is None or k.evidence > self.S_best:
                    self.S_best = k.evidence

    def _entry_branches(self) -> list:
        entry = self.state.entry
        if self.env == "box":
            ov, snap = self.snap.ov, self.snap
            U = entry.routing_table.bounds(ov.xc, ov.mc, ov.xb, ov.mb, snap.logp0_c, snap.logp0_b,
                                           self.cfg.impl.bound_eps)
            ids = entry.routing_table.ids
            self.local_ops += len(ids) * (self.dc * self.cfg.impl.nu_pieces + self.db)
        else:
            tab = self.fenv.tables[entry.id]
            U = tab.bounds(self.bins, self.snap.ov.mc, self.snap.ov.xb, self.snap.ov.mb,
                           self.snap.logp0_c, self.snap.logp0_b, self.cfg.impl.bound_eps)
            ids = tab.ids
            self.local_ops += len(ids) * (self.dc + self.db)
        self.records += len(ids)
        return [_Branch(i, float(u), self.entry_id, self.ttl0 - 1, i in entry.shortcuts) for i, u in zip(ids, U)]

    # -- düzey düzey (7.3; üretimle aynı) ----------------------------------------
    def _select_level(self, branches: list) -> list:
        thr = self._threshold()
        scheduled, cands = set(), []
        for br in sorted(branches, key=lambda b: (-b.bound, id_key(b.node), id_key(b.parent))):
            if br.bound < thr:
                self.pruned.append((br.node, br.bound, thr, br.parent))
                continue
            if br.node in self.known or br.node in scheduled:
                continue
            if br.ttl < 0:
                self.unopened.append(Unopened(br.node, br.bound, "ttl", br.parent, self._anchor(br.parent)))
                continue
            cands.append(br)
            scheduled.add(br.node)
        remaining = self.budget - self.visits
        if len(cands) > remaining:
            r = int(max(remaining, 0))
            for br in cands[r:]:
                self.unopened.append(Unopened(br.node, br.bound, "budget", br.parent, self._anchor(br.parent)))
            cands = cands[:r]
        return cands

    def _run_level(self) -> None:
        pending = self._entry_branches()
        rnd = 0
        while True:
            picks = self._select_level(pending)
            if not picks:
                break
            self.rounds_search += 1
            self._expand_messages(picks)
            nxt = []
            for br in picks:
                nxt.extend(self._visit(br, rnd))
            self._update_sbest()
            pending = nxt
            rnd += 1

    # -- en iyi dal önce (ayrı deney kolu) ---------------------------------------
    def _run_best_first(self) -> None:
        heap, seq = [], 0
        for br in self._entry_branches():
            heapq.heappush(heap, (-br.bound, id_key(br.node), id_key(br.parent), seq, br))
            seq += 1
        rnd = 0
        while heap:
            thr = self._threshold()
            picks, scheduled = [], set()
            while heap and len(picks) < self.batch:
                negU = heap[0][0]
                if -negU < thr:
                    while heap:
                        b = heapq.heappop(heap)[-1]
                        self.pruned.append((b.node, b.bound, thr, b.parent))
                    break
                br = heapq.heappop(heap)[-1]
                if br.node in self.known or br.node in scheduled:
                    continue
                if br.ttl < 0:
                    self.unopened.append(Unopened(br.node, br.bound, "ttl", br.parent, self._anchor(br.parent)))
                    continue
                if self.visits + len(picks) >= self.budget:
                    rest = [br] + [heapq.heappop(heap)[-1] for _ in range(len(heap))]
                    for b in rest:
                        if b.node in self.known:
                            continue
                        if b.bound >= thr:
                            self.unopened.append(Unopened(b.node, b.bound, "budget", b.parent, self._anchor(b.parent)))
                        else:
                            self.pruned.append((b.node, b.bound, thr, b.parent))
                    break
                picks.append(br)
                scheduled.add(br.node)
            if not picks:
                break
            self.rounds_search += 1
            self._expand_messages(picks)
            for br in picks:
                for ch in self._visit(br, rnd):
                    heapq.heappush(heap, (-ch.bound, id_key(ch.node), id_key(ch.parent), seq, ch))
                    seq += 1
            self._update_sbest()
            rnd += 1

    # -- önce dalış, sonra düzey düzey (ayrı deney kolu) --------------------------
    def _run_dive_then_level(self) -> None:
        entry_branches = self._entry_branches()
        stored: dict = {}
        cands, rnd = entry_branches, 0
        while cands:
            thr = self._threshold()
            best = min(cands, key=lambda b: (-b.bound, id_key(b.node), id_key(b.parent)))
            if best.bound < thr or best.ttl < 0 or best.node in self.known or self.visits >= self.budget:
                break
            self.rounds_search += 1
            self.rounds_dive += 1
            self._expand_messages([best])
            children = self._visit(best, rnd)
            stored[best.node] = children
            self._update_sbest()
            cands, rnd = children, rnd + 1
        pending, injected = entry_branches, set()
        while True:
            thr = self._threshold()
            scheduled, picks, inject = set(), [], []
            for br in sorted(pending, key=lambda b: (-b.bound, id_key(b.node), id_key(b.parent))):
                if br.bound < thr:
                    self.pruned.append((br.node, br.bound, thr, br.parent))
                    continue
                if br.node in self.known:
                    if br.node in stored and br.node not in injected:
                        injected.add(br.node)
                        inject.extend(stored[br.node])
                    continue
                if br.node in scheduled:
                    continue
                if br.ttl < 0:
                    self.unopened.append(Unopened(br.node, br.bound, "ttl", br.parent, self._anchor(br.parent)))
                    continue
                picks.append(br)
                scheduled.add(br.node)
            remaining = self.budget - self.visits
            if len(picks) > remaining:
                r = int(max(remaining, 0))
                for br in picks[r:]:
                    self.unopened.append(Unopened(br.node, br.bound, "budget", br.parent, self._anchor(br.parent)))
                picks = picks[:r]
            if not picks and not inject:
                break
            nxt = []
            if picks:
                self.rounds_search += 1
                self._expand_messages(picks)
                for br in picks:
                    nxt.extend(self._visit(br, rnd))
                self._update_sbest()
                rnd += 1
            pending = nxt + inject

    # -- EVALUATE ve sonuç (üretimle aynı) ----------------------------------------
    def _evaluate(self, best) -> None:
        entry_route = self.known[best].route
        while True:
            dist = semantic_distances(self.known, best)
            need = sorted((a for a in dist if a not in self.known or self.known[a].evidence is None), key=id_key)
            if not need:
                return
            self.rounds_eval += 1
            for a in need:
                hops = entry_route + dist[a]
                rid = self._req()
                self.requests.append(rid)
                self.cost.add("EVALUATE", hops)
                node = self.state.concept(a)
                E = node_evidence(self.state, node, self.snap)
                self.known[a] = Known("CONCEPT", E, tuple(sorted(node.semantic_parents, key=id_key)),
                                      node.aggregate_stats.count, 0, None, -1, route=hops)
                self.cost.add("REPORT_EVAL", hops)
                self.replies.append(rid)
                self.cost["V_concept"] += 1
                self.cost["evaluations"] += 1

    def run(self) -> QueryResult:
        if self.order == "level":
            self._run_level()
        elif self.order == "best_first":
            self._run_best_first()
        else:
            self._run_dive_then_level()
        concepts = [n for n, k in self.known.items() if k.kind == "CONCEPT"]
        best = min(concepts, key=lambda c: (-self.known[c].evidence, id_key(c))) if concepts else None
        entry_route = self.known[best].route if best is not None else 0
        if best is not None:
            self._evaluate(best)
        st, thr, above = status_from(self.S_best, self.unopened, self.cfg)
        res = QueryResult(-1, self.snap.version, st, None, None, None)
        res.evidences = {n: k.evidence for n, k in self.known.items() if k.kind == "CONCEPT"}
        res.parents = {n: k.parents for n, k in self.known.items() if k.kind == "CONCEPT"}
        res.counts = {n: k.count for n, k in self.known.items() if k.kind == "CONCEPT"}
        res.unopened, res.unopened_above, res.pruned = self.unopened, above, self.pruned
        res.execution_path = self.execution_path
        res.visited_concepts = sorted((n for n, k in self.known.items() if k.kind == "CONCEPT" and k.level >= 0),
                                      key=id_key)
        res.shortcut_uses = self.shortcut_uses
        res.S_best, res.threshold_final = self.S_best, thr
        res.request_ids, res.reply_to = self.requests, self.replies
        res.entry_best, res.entry_route = best, entry_route
        res = select_result(res, self.cfg)
        res.cost = self.cost
        res.rounds_search = self.rounds_search
        res.rounds_dive = self.rounds_dive
        res.rounds_eval = self.rounds_eval
        res.local_ops = self.local_ops
        res.records = self.records
        return res


def arm_recognize(state: State, obs: Observation, env: str = "box", order: str = "level",
                  budget: float = math.inf, batch: int = 1, fenv: FunctionalEnv | None = None) -> QueryResult:
    """Tek deneme (yinelemesiz). Kesin rejim için budget = ∞."""
    return ArmQuery(state, obs, env, order, budget, batch, fenv).run()
