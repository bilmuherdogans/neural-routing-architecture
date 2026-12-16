"""Öğrenme sırasında fonksiyonel zarfın güncellenmesi — ayrı deney kolu (gölge).

Üretim yolu (``recognize``, ``learn``, ``Config`` varsayılanları, ``nra/envelope.py``,
``nra/indexing.py``) DEĞİŞMEZ. Üretim (kutu zarfı, düzey düzey) öğrenmeyi yürütür; fonksiyonel zarf
yanında gölge olarak tutulur ve aynı graf üzerinde ölçülür. Gölge üretim durumunu yalnızca OKUR.

Kayıt düzeni. Bir tablo kaydı L = Dc·(G+2) + 2·Db girdili bir vektördür:

* sürekli boyut k, bölme j → alt ağdaki en yüksek log yoğunluğun bölme içi üst sınırı
  (``search_arm.bin_max_logpdf`` ile aynı; G bölme + iki açık uç bölmesi);
* ikili boyut j → alt ağdaki en yüksek ln q (x = 1) ve en yüksek ln(1 − q) (x = 0).

Bir düğümün GERÇEK zarfı, alt ağındaki bütün kavramların kendi vektörlerinin girdi girdi en
büyüğüdür. Değişmez koşul: her sürümde, her tutucudaki yayımlanmış kopya gerçek zarfın girdi girdi
üstündedir (bayat ama güvenli olabilir; güvensiz olamaz).

Izgara gölge kurulduğu anda BACKGROUND öngörüsünden bir kez kurulur ve sabit kalır (ızgara
değişseydi her kaydın her girdisi değişirdi). Güvenlik ızgaradan bağımsızdır.

Dağıtık kural. Her düğüm yalnızca kendi yoğunluğunu ve tablosundaki (çocuklarının yayımladığı)
kopyaları görür: hesaplanan zarf = en büyük(kendi vektörü, tablo kopyaları). Yayın bir atlamadır
(düğüm → tutucu) ve her tutucu için ayrı bir ``PROTOTYPE_UPDATE`` mesajıdır.

Politikalar (7.2: genişlemede yayım zorunlu, daralmada isteğe bağlı):

* P1 ``eager``  — hesaplanan zarf yayımlanandan herhangi bir girdide farklıysa yayımla
  (üretimdeki ``envelope_shrink=True`` davranışının karşılığı). Yayımlanan = gerçek zarf.
* P2 ``lazy``, δ = 0 — hızlı adımda yalnızca aşılan girdiler (hesaplanan > yayımlanan) yayımlanır;
  daralma pekiştirme adımına (``refresh``) bırakılır.
* P3 ``lazy``, δ > 0 — P2 + yayımlanan değere girdi başına δ payı: aşılan girdi hesaplanan + δ olarak
  yayımlanır. Pekiştirme adımında yalnızca payı 2δ'yı aşan girdiler hesaplanan + δ'ya indirilir
  (δ = 0 için bu P2'nin kuralıdır). Pay her düğümde eklendiği için yükseklikle birikir.
  İkili girdiler 0'ı aşamaz (log olasılık); pay 0'da kesilir.

Yük türü yalnızca kodlamadır: ``full`` kaydın tamamını, ``delta`` yalnızca değişen girdileri taşır;
alıcının tablosu iki türde de aynı olur (sınanır). İki bayt sayımı her zaman birlikte tutulur.
"""
from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass

import numpy as np

from .config import DEFAULT, Config
from .graph import ConceptNode, State
from .ids import id_key
from .learning import STRONG, UNCERTAIN, common_ancestor, update_set_of, zone_of
from .model import ObsView, background_logp, evidence_matrix, stack_predictives
from .search_arm import ArmQuery, Grid, bin_max_logpdf
from .selection import NO_MATCH
from .system import System


# ---------------------------------------------------------------------------
# Yük modeli (iki kola aynı model uygulanır)
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class ByteModel:
    """Tek, basit yük modeli. Kimlik, sayaç ve gerçek sayı 8 bayt; maske boyut başına 1 bit.

    Belirsiz kalemlerde aramayı ucuzlatan seçenek alındı (fonksiyonel kolun kazancı aramadadır;
    böylece model onun lehine şişirilmez): ``EXPAND`` anlık görüntüyü yeniden taşımaz."""
    D: int
    header: int = 64      # 6.2'deki on başlık alanı
    ident: int = 8
    real: int = 8

    @property
    def snapshot(self) -> int:
        """Anlık görüntü: x (D gerçek), log p_0(x_k) (D gerçek), bilinen-boyut maskesi, N."""
        return 2 * self.real * self.D + math.ceil(self.D / 8) + self.real

    @property
    def recognize(self) -> int:
        return self.header + self.snapshot

    def report(self, n_parents: int, n_children: int) -> int:
        """Kimlik, tür, kanıt, karşılaşma sayısı, anlamsal ebeveynler, çocuk başına (kimlik, sınır)."""
        return (self.header + self.ident + 1 + 2 * self.real + self.ident * n_parents
                + (self.ident + self.real) * n_children)

    def expand(self, n_children: int) -> int:
        """Açılacak çocuk başına (kimlik, dal kimliği)."""
        return self.header + 2 * self.ident * n_children

    @property
    def evaluate(self) -> int:
        return self.header + self.snapshot

    def report_eval(self, n_parents: int) -> int:
        return self.header + self.ident + 2 * self.real + self.ident * n_parents

    def update_full(self, record_bytes: int) -> int:
        """PROTOTYPE_UPDATE, kaydın tamamı: başlık + düğüm kimliği + kayıt."""
        return self.header + self.ident + record_bytes

    def update_delta(self, record_bytes: int, k: int, idx_bytes: int) -> int:
        """PROTOTYPE_UPDATE, uyarlamalı fark kodlaması: 1 bayt kodlama işareti + (2 bayt sayı +
        değişen girdi başına dizin + değer) ile kaydın tamamından küçük olanı."""
        return self.header + self.ident + 1 + min(record_bytes, 2 + (idx_bytes + self.real) * k)


# ---------------------------------------------------------------------------
# Bayt sayan arama motoru (arama davranışı ArmQuery ile aynı)
# ---------------------------------------------------------------------------
class MeteredQuery(ArmQuery):
    """``ArmQuery`` + bayt sayımı. ``bytes_msg``: her mesaj bir kez; ``bytes_link``: boyut × atlama
    (röle her atlamada mesajı yeniden iletir)."""

    def __init__(self, state, obs, env, order, budget, batch, fenv, model: ByteModel):
        super().__init__(state, obs, env, order, budget, batch, fenv)
        self.model = model
        self.bytes_msg = 0
        self.bytes_link = 0

    def _visit(self, br, rnd):
        children = super()._visit(br, rnd)
        k = self.known[br.node]
        m = self.model
        rep = m.report(len(k.parents), len(children))
        self.bytes_msg += m.recognize + rep
        self.bytes_link += m.recognize + rep * k.route          # RECOGNIZE 1 atlama; REPORT derinlik kadar
        return children

    def _expand_messages(self, picks):
        super()._expand_messages(picks)
        per = Counter(br.parent for br in picks if br.parent != self.entry_id)
        for par, n in per.items():
            sz = self.model.expand(n)
            self.bytes_msg += sz
            self.bytes_link += sz * self.known[par].route

    def _evaluate(self, best):
        super()._evaluate(best)
        m = self.model
        for k in self.known.values():
            if k.kind == "CONCEPT" and k.level == -1:            # EVALUATE ile öğrenilenler
                sz = m.evaluate + m.report_eval(len(k.parents))
                self.bytes_msg += sz
                self.bytes_link += sz * k.route


def metered(state: State, obs, env: str, order: str, batch: int, fenv, model: ByteModel):
    """Kesin rejimde tek deneme; sonuç nesnesine ``bytes_msg`` ve ``bytes_link`` eklenir."""
    q = MeteredQuery(state, obs, env, order, math.inf, batch, fenv, model)
    res = q.run()
    res.bytes_msg, res.bytes_link = q.bytes_msg, q.bytes_link
    return res


# ---------------------------------------------------------------------------
# Kayıt düzeni ve politikalar
# ---------------------------------------------------------------------------
class Layout:
    def __init__(self, grid: Grid, dc: int, db: int):
        self.grid, self.dc, self.db = grid, dc, db
        self.W = grid.G + 2
        self.nc = dc * self.W
        self.L = self.nc + 2 * db
        self.coff = np.arange(dc, dtype=np.int64) * self.W
        self.cap = np.full(self.L, np.inf)
        self.cap[self.nc:] = 0.0                 # log olasılık 0'ı aşamaz
        self.record_bytes = 8 * self.L

    def own_vector(self, pred) -> np.ndarray:
        v = np.empty(self.L)
        v[:self.nc] = bin_max_logpdf(pred.nu, pred.loc, pred.scale, self.grid).ravel()
        v[self.nc:self.nc + self.db] = pred.logq
        v[self.nc + self.db:] = pred.log1mq
        return v


@dataclass(frozen=True)
class Policy:
    name: str
    kind: str               # "eager" | "lazy"
    delta: float = 0.0      # nat; yalnızca lazy
    payload: str = "delta"  # alıcı tablosuna yazım yolu: "full" | "delta" (durum iki yolda da aynıdır)

    def __post_init__(self):
        if self.kind not in ("eager", "lazy") or self.payload not in ("full", "delta"):
            raise ValueError("bilinmeyen politika")
        if self.delta < 0 or (self.kind == "eager" and self.delta != 0):
            raise ValueError("δ ≥ 0 olmalı; eager politikada δ yoktur")


def standard_policies(payload: str = "delta") -> tuple:
    """Önceden yazılan aday kümesi: P1, P2 ve P3 (δ = 0,02 / 0,05 / 0,1 nat)."""
    return (Policy("P1", "eager", 0.0, payload), Policy("P2", "lazy", 0.0, payload),
            Policy("P3-0.02", "lazy", 0.02, payload), Policy("P3-0.05", "lazy", 0.05, payload),
            Policy("P3-0.10", "lazy", 0.10, payload))


def policies_by_name(names, payload: str = "delta") -> tuple:
    table = {p.name: p for p in standard_policies(payload)}
    return tuple(table[n] for n in names)


class _Table:
    """Bir tutucunun yayımlanmış kopyaları; ``ArmQuery``'nin beklediği arayüz (ids, bounds)."""
    __slots__ = ("ids", "row", "arr", "lay")

    def __init__(self, lay: Layout, ids=()):
        self.lay = lay
        self.ids = list(ids)
        self.row = {c: i for i, c in enumerate(self.ids)}
        self.arr = np.full((len(self.ids), lay.L), -np.inf)

    def bounds(self, bins, mc, xb, mb, logp0_c, logp0_b, eps: float) -> np.ndarray:
        """``search_arm.FTable.bounds`` ile aynı işlemler, aynı sırayla."""
        if not self.ids:
            return np.zeros(0)
        lay = self.lay
        vals = self.arr[:, lay.coff + bins]
        sup_c = np.where(mc[None, :], vals - logp0_c[None, :] + eps, 0.0)
        sup_b = np.where(xb[None, :], self.arr[:, lay.nc:lay.nc + lay.db], self.arr[:, lay.nc + lay.db:])
        sup_b = np.where(mb[None, :], sup_b - logp0_b[None, :] + eps, 0.0)
        return sup_c.sum(axis=1) + sup_b.sum(axis=1)


class PolicyState:
    """Bir politikanın yayımlanmış tabloları. ``ArmQuery``'ye ``fenv`` olarak verilir
    (``grid`` ve ``tables`` alanları)."""

    def __init__(self, policy: Policy, lay: Layout):
        self.policy = policy
        self.name = policy.name
        self.lay = lay
        self.grid = lay.grid
        self.tables: dict = {}
        self.loose: set = set()       # yayımlananı hesaplananı 2δ'dan fazla aşan düğümler (lazy)
        self.c = Counter()


def _same_pred(a, b) -> bool:
    return (np.array_equal(a.nu, b.nu) and np.array_equal(a.loc, b.loc)
            and np.array_equal(a.scale, b.scale) and np.array_equal(a.q, b.q))


def _box_diff(a, b) -> int:
    return int(sum(np.count_nonzero(getattr(a, f) != getattr(b, f))
                   for f in ("mu_lo", "mu_hi", "s_lo", "s_hi", "nu_lo", "nu_hi", "q_lo", "q_hi")))


# ---------------------------------------------------------------------------
# Gölge
# ---------------------------------------------------------------------------
class DynShadow:
    """Üretim grafının yönlendirme yapısını yansıtır ve her politika için yayımlanmış fonksiyonel
    zarf tablolarını sürüm sürüm günceller. Üretim kolunun (kutu) güncellemesi de aynı fark
    modeliyle sayılır."""

    def __init__(self, state: State, policies, G: int = 128, width: float = 4.0,
                 model: ByteModel | None = None):
        pred0 = state.background.predictive(state.schema)
        self.grid = Grid(pred0.loc.copy(), pred0.scale.copy(), G, width)
        self.lay = Layout(self.grid, state.dc, state.db)
        self.model = model or ByteModel(state.D)
        self.entry_id = state.entry.id
        self.box_record_bytes = 8 * (6 * state.dc + 2 * state.db)
        self.kids: dict = {self.entry_id: []}     # tutucu → çocuk listesi (üretim tablosunun yansıması)
        self.holders: dict = {}                   # düğüm → tutucu listesi
        self.is_concept: dict = {}
        self.own: dict = {}                       # kavram → kendi vektörü (politikadan bağımsız)
        self.seen_pred: dict = {}
        self.box_seen: dict = {}
        self.ps = [PolicyState(p, self.lay) for p in policies]
        if len({p.name for p in self.ps}) != len(self.ps):
            raise ValueError("politika adları benzersiz olmalı")
        for p in self.ps:
            p.tables[self.entry_id] = _Table(self.lay)
        self.box = Counter()                      # üretim kolunun güncelleme sayaçları
        self.local = Counter()                    # politikadan bağımsız yerel hesap
        self.versions = 0
        self.sync(state, cause="init")
        for p in self.ps:                         # kuruluş, güncelleme maliyetine sayılmaz
            p.c.clear()
        self.box.clear()
        self.local.clear()

    # -- erişim ------------------------------------------------------------------
    def policy(self, name: str) -> PolicyState:
        for p in self.ps:
            if p.name == name:
                return p
        raise KeyError(name)

    def counters(self) -> dict:
        return {"box": dict(self.box), "local": dict(self.local),
                "policies": {p.name: dict(p.c) for p in self.ps}}

    def memory(self) -> dict:
        """Zarf belleği: tablo kopyaları + her düğümün kendi yayımladığı zarf."""
        records = sum(len(v) for v in self.kids.values())
        nodes = len(self.holders)
        return {"records": records, "nodes": nodes,
                "box_bytes": (records + nodes) * self.box_record_bytes,
                "functional_bytes": (records + nodes) * self.lay.record_bytes}

    def _pub(self, p: PolicyState, n: str) -> np.ndarray:
        t = p.tables[self.holders[n][0]]
        return t.arr[t.row[n]]

    def _comp(self, p: PolicyState, n: str) -> np.ndarray:
        t = p.tables[n]
        if self.is_concept[n]:
            return np.maximum(self.own[n], t.arr.max(axis=0)) if t.ids else self.own[n]
        return t.arr.max(axis=0)

    def _topo(self, start) -> list:
        """start'ın yönlendirme atalarıyla kapanışı; çocuklar tutuculardan önce."""
        eid = self.entry_id
        S, stack = set(), [n for n in start if n != eid]
        while stack:
            n = stack.pop()
            if n in S or n == eid:
                continue
            S.add(n)
            stack.extend(self.holders[n])
        indeg = {n: 0 for n in S}
        for n in S:
            for h in self.holders[n]:
                if h in indeg:
                    indeg[h] += 1
        ready = sorted((n for n, d in indeg.items() if d == 0), key=id_key)
        out = []
        while ready:
            n = ready.pop(0)
            out.append(n)
            grew = False
            for h in self.holders[n]:
                if h in indeg:
                    indeg[h] -= 1
                    if indeg[h] == 0:
                        ready.append(h)
                        grew = True
            if grew:
                ready.sort(key=id_key)
        return out

    # -- yayın ---------------------------------------------------------------------
    def _write(self, p: PolicyState, n: str, idx, vals, cause: str) -> None:
        """n'nin yeni değerlerini bütün tutucularına yollar (tutucu başına bir mesaj, bir atlama)."""
        lay, m = self.lay, self.model
        hs = self.holders[n]
        k = lay.L if idx is None else len(idx)
        rec = None
        if idx is not None and p.policy.payload == "full":
            rec = self._pub(p, n).copy()
            rec[idx] = vals
        for h in hs:
            t = p.tables[h]
            r = t.row[n]
            if idx is None:
                t.arr[r, :] = vals                 # ilk yayım: kaydın tamamı
            elif rec is not None:
                t.arr[r, :] = rec                  # tam yük
            else:
                t.arr[r, idx] = vals               # fark yükü
        c = p.c
        c[cause + ":msgs"] += len(hs)
        c[cause + ":bytes_full"] += len(hs) * m.update_full(lay.record_bytes)
        c[cause + ":bytes_delta"] += len(hs) * m.update_delta(lay.record_bytes, k, 2)
        c[cause + ":entries"] += len(hs) * k

    def _propagate(self, p: PolicyState, order: list, dirty0: set, newset: set, cause: str) -> None:
        eid, lay = self.entry_id, self.lay
        d = p.policy.delta
        eager = p.policy.kind == "eager"
        dirty = set(dirty0)
        for n in order:
            if n not in dirty:
                continue
            comp = self._comp(p, n)
            p.c["nodes_processed"] += 1
            p.c["cmp_entries"] += (len(p.tables[n].ids) + int(self.is_concept[n])) * lay.L
            if n in newset:
                self._write(p, n, None, comp if eager else np.minimum(comp + d, lay.cap), cause)
                published = True
            else:
                pub = self._pub(p, n)
                if eager:
                    idx = np.flatnonzero(comp != pub)
                    vals = comp[idx]
                else:
                    idx = np.flatnonzero(comp > pub)
                    vals = np.minimum(comp[idx] + d, lay.cap[idx])
                published = len(idx) > 0
                if published:
                    self._write(p, n, idx, vals, cause)
            if published:
                for h in self.holders[n]:
                    if h != eid:
                        dirty.add(h)
            pub = self._pub(p, n)
            if eager:
                if not np.array_equal(pub, comp):
                    raise AssertionError(f"{p.name}: {n} yayımlanan ≠ hesaplanan")
            else:
                if not np.all(pub >= comp):
                    raise AssertionError(f"{p.name}: {n} yayımlanan zarf hesaplananın altında")
                if np.any(pub - comp > 2.0 * d):
                    p.loose.add(n)
                else:
                    p.loose.discard(n)

    def refresh(self, state: State, cause: str = "refresh") -> None:
        """Pekiştirme adımı: tembel politikalarda daralmayı yayımlar (payı 2δ'yı aşan girdiler)."""
        self.versions += 1
        eid, lay = self.entry_id, self.lay
        for p in self.ps:
            if p.policy.kind != "lazy" or not p.loose:
                continue
            d = p.policy.delta
            dirty = set(p.loose)
            for n in self._topo(p.loose):
                if n not in dirty:
                    continue
                comp = self._comp(p, n)
                pub = self._pub(p, n)
                p.c["nodes_processed"] += 1
                p.c["cmp_entries"] += (len(p.tables[n].ids) + int(self.is_concept[n])) * lay.L
                idx = np.flatnonzero(pub - comp > 2.0 * d)
                if len(idx):
                    self._write(p, n, idx, np.minimum(comp[idx] + d, lay.cap[idx]), cause)
                    for h in self.holders[n]:
                        if h != eid:
                            dirty.add(h)
                if not np.all(self._pub(p, n) >= comp):
                    raise AssertionError(f"{p.name}: {n} daralmadan sonra zarf hesaplananın altında")
            p.loose.clear()

    # -- üretim durumunun yeni sürümü ------------------------------------------------
    def sync(self, state: State, hint=None, cause: str = "learn") -> None:
        """Üretim durumunun yeni sürümünü gölgeye işler ve politikaların yayınını yürütür.

        ``hint`` verilirse çağıran yapısal değişiklik olmadığını güvence eder (hızlı öğrenme);
        yalnızca o kavramların dağılımı denetlenir. ``hint`` yoksa yapı farkı da çıkarılır."""
        self.versions += 1
        lay, nodes = self.lay, state.nodes
        dirty: set = set()
        newset: set = set()
        new_records: list = []
        if hint is None:
            removed = [n for n in self.holders if n not in nodes]
            new_nodes = [n for n in nodes if n not in self.holders]
            changed = {}
            for hid, node in [(self.entry_id, state.entry)] + list(nodes.items()):
                ids = list(node.routing_table.ids)
                if self.kids.get(hid) != ids:
                    changed[hid] = ids
            if removed or new_nodes or changed:
                self._restructure(state, removed, new_nodes, changed, new_records, dirty, cause)
            newset = set(new_nodes)
            cand = [n for n, node in nodes.items() if isinstance(node, ConceptNode)]
        else:
            cand = list(hint)
        for cid in cand:
            pred = state.predictive(nodes[cid])
            old = self.seen_pred.get(cid)
            if old is pred:
                continue
            self.seen_pred[cid] = pred
            if old is not None and _same_pred(old, pred):
                continue
            self.own[cid] = lay.own_vector(pred)
            self.local["own_bins"] += lay.nc
            self.local["own_updates"] += 1
            dirty.add(cid)
        scope = self._topo(cand) if hint is not None else list(nodes)
        self._box_step(state, scope, new_records, cause, count_local=hint is not None)
        if dirty:
            order = self._topo(dirty)
            for p in self.ps:
                self._propagate(p, order, dirty, newset, cause)

    def _restructure(self, state, removed, new_nodes, changed, new_records, dirty, cause) -> None:
        lay, m, nodes, eid = self.lay, self.model, state.nodes, self.entry_id
        newset = set(new_nodes)
        affected = set(new_nodes)
        for hid, ids in changed.items():
            old = set(self.kids.get(hid, ()))
            affected |= old | set(ids)
            for c in ids:
                if c not in old:
                    new_records.append((hid, c))
        moved = sorted({c for _, c in new_records if c not in newset}, key=id_key)
        for p in self.ps:
            saved = {c: self._pub(p, c).copy() for c in moved}
            for hid, ids in changed.items():
                t_old = p.tables.get(hid)
                t = _Table(lay, ids)
                for i, c in enumerate(ids):
                    if t_old is not None and c in t_old.row:
                        t.arr[i] = t_old.arr[t_old.row[c]]
                    elif c in saved:
                        # var olan düğümün yeni tutucusu: yürürlükteki yayımlanmış kayıt aktarılır
                        t.arr[i] = saved[c]
                        p.c[cause + ":msgs"] += 1
                        p.c[cause + ":bytes_full"] += m.update_full(lay.record_bytes)
                        p.c[cause + ":bytes_delta"] += m.update_delta(lay.record_bytes, lay.L, 2)
                        p.c[cause + ":entries"] += lay.L
                    # değilse yeni düğümdür; ilk yayımında dolar
                p.tables[hid] = t
            for n in removed:
                p.tables.pop(n, None)
                p.loose.discard(n)
            for n in new_nodes:
                if n not in p.tables:
                    p.tables[n] = _Table(lay)
        for n in removed:
            del self.holders[n]
            self.kids.pop(n, None)
            self.is_concept.pop(n, None)
            self.own.pop(n, None)
            self.seen_pred.pop(n, None)
            self.box_seen.pop(n, None)
        for hid, ids in changed.items():
            self.kids[hid] = list(ids)
        for n in new_nodes:
            self.kids.setdefault(n, [])
            self.is_concept[n] = isinstance(nodes[n], ConceptNode)
        for n in affected:
            if n in nodes:
                self.holders[n] = list(nodes[n].routing_parents)
        dirty.update(h for h in changed if h != eid)
        dirty.update(new_nodes)

    def _box_step(self, state, scope, new_records, cause: str, count_local: bool) -> None:
        """Üretim kolunun (kutu zarfı, her değişiklikte yayım) güncellemesi, aynı fark modeliyle:
        yeni kayıt → kaydın tamamı; zarfı değişen düğüm → her tutucuya bir mesaj."""
        m, b, rb = self.model, self.box, self.box_record_bytes
        nf = rb // 8
        for _ in new_records:
            b[cause + ":msgs"] += 1
            b[cause + ":bytes_full"] += m.update_full(rb)
            b[cause + ":bytes_delta"] += m.update_delta(rb, nf, 1)
            b[cause + ":entries"] += nf
        for n in scope:
            node = state.nodes[n]
            env = node.envelope
            if count_local:
                b["nodes_processed"] += 1
                b["cmp_entries"] += (len(node.routing_table) + int(isinstance(node, ConceptNode))) * nf
            old = self.box_seen.get(n)
            if old is None:
                self.box_seen[n] = env.copy()      # yeni düğüm: kayıtları yukarıda sayıldı
                continue
            k = _box_diff(old, env)
            if k:
                nh = len(node.routing_parents)
                b[cause + ":msgs"] += nh
                b[cause + ":bytes_full"] += nh * m.update_full(rb)
                b[cause + ":bytes_delta"] += nh * m.update_delta(rb, k, 1)
                b[cause + ":entries"] += nh * k
                self.box_seen[n] = env.copy()

    # -- denetimler ------------------------------------------------------------------
    def true_envelopes(self, state: State) -> dict:
        """Bağımsız hesap (gölgenin önbelleği kullanılmaz): düğüm → gerçek zarf vektörü."""
        lay, nodes = self.lay, state.nodes
        memo: dict = {}

        def rec(nid):
            v = memo.get(nid)
            if v is not None:
                return v
            node = nodes[nid]
            parts = [rec(ch) for ch in node.routing_table.ids]
            if isinstance(node, ConceptNode):
                parts.append(lay.own_vector(state.predictive(node)))
            v = parts[0] if len(parts) == 1 else np.maximum.reduce(parts)
            memo[nid] = v
            return v

        for nid in nodes:
            rec(nid)
        return memo

    def check_safety(self, state: State) -> list:
        """(a) yansıma üretim yapısıyla aynı; (b) her tutucudaki her yayımlanmış kopya gerçek zarfın
        girdi girdi üstünde; (c) bir düğümün bütün tutucularındaki kopyalar aynı; (d) P1'de
        yayımlanan = gerçek zarf."""
        errs = []
        nodes = state.nodes
        if set(self.holders) != set(nodes):
            errs.append("yansıma: düğüm kümesi üretimle uyuşmuyor")
            return errs
        for hid, node in [(self.entry_id, state.entry)] + list(nodes.items()):
            if self.kids.get(hid) != list(node.routing_table.ids):
                errs.append(f"yansıma: {hid} tablosu üretimle uyuşmuyor")
        for n, node in nodes.items():
            if sorted(self.holders[n]) != sorted(node.routing_parents):
                errs.append(f"yansıma: {n} tutucuları üretimle uyuşmuyor")
            if not node.envelope.equals(self.box_seen[n]):
                errs.append(f"yansıma: {n} kutu zarfı izlenenle uyuşmuyor")
        if errs:
            return errs
        T = self.true_envelopes(state)
        for p in self.ps:
            eager = p.policy.kind == "eager"
            for hid, t in p.tables.items():
                if t.ids != self.kids[hid]:
                    errs.append(f"{p.name}: {hid} tablosunun kayıt listesi yansımayla uyuşmuyor")
                    continue
                if not t.ids:
                    continue
                true = np.stack([T[c] for c in t.ids])
                bad = ~np.all(t.arr >= true, axis=1)
                for i in np.flatnonzero(bad):
                    errs.append(f"{p.name}: {hid} tablosundaki {t.ids[i]} kaydı gerçek zarfın altında "
                                f"(en büyük açık {float(np.max(true[i] - t.arr[i])):.3g})")
                if eager and not np.array_equal(t.arr, true):
                    errs.append(f"{p.name}: {hid} tablosu gerçek zarfa eşit değil")
                for i, c in enumerate(t.ids):
                    if not np.array_equal(t.arr[i], self._pub(p, c)):
                        errs.append(f"{p.name}: {c} kaydının tutuculardaki kopyaları farklı")
        return errs

    def slack(self, state: State) -> dict:
        """Politika başına yayımlanan − gerçek zarf (girdi başına) özetleri: ortalama ve en büyük."""
        T = self.true_envelopes(state)
        out = {}
        for p in self.ps:
            tot, n, mx = 0.0, 0, 0.0
            for t in p.tables.values():
                if not t.ids:
                    continue
                dif = t.arr - np.stack([T[c] for c in t.ids])
                tot += float(dif.sum())
                n += dif.size
                mx = max(mx, float(dif.max()))
            out[p.name] = {"mean": tot / max(n, 1), "max": mx}
        return out

    def check_probes(self, state: State, observations: list, tol: float = 1e-7) -> list:
        """INV-5: her politikanın tablolarıyla U_u(x) ≥ max_{c ∈ T_u} E(c, x)."""
        errs = []
        sch = state.schema
        concepts = state.concepts()
        if not concepts:
            return errs
        st = stack_predictives([state.predictive(c) for c in concepts])
        ci = {c.id: i for i, c in enumerate(concepts)}
        order = self._topo(list(state.nodes))
        pred0 = state.background.predictive(sch)
        eps = state.cfg.impl.bound_eps
        for obs in observations:
            ov = ObsView(sch, obs.x, obs.xq, obs.mask)
            lc, lb = background_logp(pred0, ov)
            E = evidence_matrix(st, ov, lc, lb)
            best = {}
            for n in order:
                v = float(E[ci[n]]) if n in ci else -math.inf
                for ch in self.kids[n]:
                    if best[ch] > v:
                        v = best[ch]
                best[n] = v
            bins = self.grid.bins(ov.xc)
            for p in self.ps:
                for hid, t in p.tables.items():
                    if not t.ids:
                        continue
                    U = t.bounds(bins, ov.mc, ov.xb, ov.mb, lc, lb, eps)
                    for c, u in zip(t.ids, U.tolist()):
                        if u < best[c] - tol:
                            errs.append(f"{p.name}: INV-5 U({c})={u:.6f} < max E={best[c]:.6f} (tutucu {hid})")
        return errs


# ---------------------------------------------------------------------------
# Üretim sistemine kancalar (davranış değişmez)
# ---------------------------------------------------------------------------
class ShadowSystem(System):
    """``System`` + gölge kancaları. Üretimin cevapları ve sayaçları gölgeyle ve gölgesiz aynıdır
    (sınama: ``test_shadow_does_not_change_production``).

    Sürümler: hızlı öğrenme adımı (``observe``), her yapısal işlem (``transaction``) ve tembel
    politikaların daralma adımı (pekiştirme tetiğinde). ``shadow_factory`` verilmişse gölge ilk
    pekiştirme adımının başında kurulur (sıfırdan öğrenen sistemde henüz hiçbir düğüm yokken)."""

    def __init__(self, schema, cfg: Config = DEFAULT):
        super().__init__(schema, cfg)
        self._init_shadow_fields()

    def _init_shadow_fields(self) -> None:
        self.shadow: DynShadow | None = None
        self.shadow_factory = None
        self.on_version = None           # deney düzeneği kancası: on_version(cause)
        self._since_refresh = 0

    @classmethod
    def adopt(cls, sysm: System) -> "ShadowSystem":
        """Var olan bir sistemi (durumu, sayaçları ve rastgele akışlarıyla) devralır."""
        obj = cls.__new__(cls)
        obj.__dict__.update(sysm.__dict__)
        obj._init_shadow_fields()
        return obj

    def _version(self, hint, cause: str) -> None:
        if self.shadow is not None:
            self.shadow.sync(self.state, hint=hint, cause=cause)
            if self.on_version is not None:
                self.on_version(cause)

    def _refresh(self) -> None:
        if self.shadow is not None:
            self.shadow.refresh(self.state)
            if self.on_version is not None:
                self.on_version("refresh")

    def observe(self, rec):
        res, outcome = super().observe(rec)
        if self.shadow is not None:
            self._version(None if self.structural_enabled else outcome.update_set, "learn")
            if not self.structural_enabled:
                # yapısal değişiklik kapalıyken pekiştirme çağrılmaz; daralma adımı aynı tetikle çalışır
                self._since_refresh += 1
                if self._since_refresh >= self.cfg.params.consolidation_trigger:
                    self._since_refresh = 0
                    self._refresh()
        return res, outcome

    def consolidate(self) -> None:
        if self.shadow is None and self.shadow_factory is not None:
            self.shadow = self.shadow_factory(self.state)
        else:
            self._version(None, "learn")     # hızlı öğrenmenin sürümü yapısal adımdan önce işlenir
        super().consolidate()
        self._refresh()

    def transaction(self, label: str, fn, *args):
        out = super().transaction(label, fn, *args)
        self._version(None, "struct")
        return out


# ---------------------------------------------------------------------------
# Denetim yardımcıları
# ---------------------------------------------------------------------------
def learning_decision(res, cfg, entry_id: str) -> tuple:
    """``learn``'in ilk adımının salt okunur kopyası: (bölge, kanonik sahip, güncelleme kümesi).
    İki kolun cevabından aynı öğrenme kararının çıktığını göstermek için kullanılır."""
    zone = zone_of(res, cfg.params.T_recog)
    if zone == STRONG:
        owner = res.canonical_owner
        U = update_set_of(res, owner)
    elif zone == UNCERTAIN:
        msca = common_ancestor(res, [])
        owner = msca if msca is not None else entry_id
        U = update_set_of(res, msca) if msca is not None else []
    else:
        owner, U = entry_id, []
    return zone, owner, tuple(U)


def errors_by_policy(errs: list, names) -> tuple:
    """Denetim iletilerini politikaya göre sayar: ({politika: sayı}, politikaya bağlı olmayanlar)."""
    out = {nm: 0 for nm in names}
    glob = 0
    for e in errs:
        for nm in names:
            if e.startswith(nm + ":"):
                out[nm] += 1
                break
        else:
            glob += 1
    return out, glob


def same_answer(a, b) -> bool:
    """b tanımadıysa (NO_MATCH) a da tanımamalı; yoksa karşılaştırılan bütün alanlar aynı."""
    if b.status == NO_MATCH:
        return a.status == NO_MATCH
    return a.comparable() == b.comparable()


def make_probes(state: State, rng, k: int) -> list:
    """INV-5 için rastgele gözlemler (``System._probes`` ile aynı tarif; üretimin rastgele akışına
    dokunmamak için ayrı üreteçle)."""
    from .schema import EncounterRecord, Observation
    sch = state.schema
    pred = state.background.predictive(sch)
    ci, bi = sch.cont_idx, sch.bin_idx
    out = []
    for _ in range(k):
        x = np.zeros(sch.D)
        x[ci] = np.round((pred.loc + pred.scale * 1.5 * rng.standard_normal(len(ci))) / sch.resolution) * sch.resolution
        x[bi] = (rng.random(len(bi)) < 0.5).astype(float)
        m = rng.random(sch.D) > 0.1
        out.append(Observation.from_record(sch, EncounterRecord(-1, -1, -1, 0.0, x, m)))
    return out
