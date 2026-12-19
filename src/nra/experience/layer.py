"""Deneyim katmanı: iz → belirsizlik → strateji → hipotez → karar → geri bildirim.

Çekirdeğin (``nra.system.System``) ÜSTÜNDE durur ve ona yalnızca "aynı şey"
işaretiyle (şartname taslağı 14.13) konuşur; bkz. ``core_adapter``. Tanıma kanıtını,
T_tanı'yı, zarfları ve budamayı değiştirmez (INV-5, INV-6, INV-9). Her kare çekirdeğe
olağan yoldan ve bir kez girer (INV-7, INV-11); katman o kareleri yeniden saymaz.

Üç bellek:
    geçici iz belleği        ``self.traces``    kısa ömürlü
    kimlik belleği           ``self.ids``       uzun ömürlü; iz özetlerinden türetilir
    öğrenme deneyimi belleği ``self.memory``    hangi karar hangi koşulda işe yaradı

Kimlik istatistikleri saklı iz özetlerinden yeniden kurulur; bu yüzden bir bağın
geri alınması katmanda (iz sınırı aşılmadıkça) tamdır (``undo``). Çekirdekte birleşmiş kavramlar ayrılamaz;
katman bunu kayda geçirir ve yalnızca henüz soğurulmamış işaretleri geri çeker.
"""
from __future__ import annotations

import math
import time
from dataclasses import dataclass, field

import numpy as np

from . import infovalue as iv
from . import surprise as sp
from .config import ExpConfig
from .features import wcos, weights as feat_weights
from .hypotheses import NEW, SAME, VIEW, Comp, HypSet
from .reliability import (CONTINUITY, PREDICTION, R_CONTINUITY, R_HYPOTHESIS, R_NAME, R_VISUAL_CROSS,
                          R_VISUAL_SAME, R_VISUAL_SESSION, USER_CONFIRM, USER_CORRECT, ReliabilityMemory)
from .strategy import A_ASK, A_HYP, A_LINK, A_NEW, A_VIEW, A_WAIT, Context, Strategy
from .trace import Trace, TraceMemory, unit

JOURNAL_MAX = 5000


class Bg:
    """Bütün iz ortalamalarının koşan ortalaması ve varyansı (ortak kaymayı çıkarmak için)."""

    def __init__(self):
        self.n = 0
        self.s = None
        self.ss = None

    def add(self, x) -> None:
        if self.s is None:
            self.s, self.ss = np.zeros(len(x)), np.zeros(len(x))
        self.n += 1
        self.s += x
        self.ss += x * x

    @property
    def mean(self) -> np.ndarray:
        return self.s / self.n if self.n else np.zeros(0)

    def var(self, D: int) -> np.ndarray:
        if self.n < 2:
            return np.full(D, 1.0 / D)
        m = self.s / self.n
        return np.maximum(self.ss / self.n - m * m, 1e-3 / D)


@dataclass
class TraceRec:
    id: int
    mean: np.ndarray
    n_frames: int
    session: int
    t: float
    obs_ids: list
    ctx: np.ndarray | None = None
    trusted: bool = False
    reason: str = ""
    view: int = 0
    quality: float = 1.0
    tagged: bool = False
    seq: int = 0


@dataclass
class Identity:
    id: str
    born: int
    token: str | None = None
    name: str | None = None
    traces: dict = field(default_factory=dict)
    verified: bool = False          # en az bir güvenilir çapa
    tentative: bool = False         # açık bir hipotez kümesinin kurucusu
    unresolved: bool = False        # kümesi karar verilmeden kapandı
    exemplars: list = field(default_factory=list)
    sim_n: int = 0
    sim_s: float = 0.0
    sim_ss: float = 0.0
    links: int = 0                  # kesinleşmiş bağ sayısı
    _comps: dict | None = None
    _w: tuple | None = None

    def touch(self) -> None:
        self._comps, self._w = None, None

    def comps(self) -> dict:
        if self._comps is None:
            by: dict = {}
            for r in self.traces.values():
                by.setdefault(r.view, []).append(r.mean)
            self._comps = {v: Comp.of(rows) for v, rows in sorted(by.items())}
        return self._comps

    def all(self) -> Comp:
        out = Comp(0)
        for c in self.comps().values():
            out = out.plus(c)
        return out

    @property
    def last(self) -> TraceRec | None:
        return max(self.traces.values(), key=lambda r: r.seq) if self.traces else None

    @property
    def typical(self) -> float:
        return self.sim_s / self.sim_n if self.sim_n else 1.0

    @property
    def spread(self) -> float:
        if self.sim_n < 2:
            return 0.15
        m = self.sim_s / self.sim_n
        return math.sqrt(max(self.sim_ss / self.sim_n - m * m, 0.0)) + 0.05

    def __getstate__(self):
        d = dict(self.__dict__)
        d["_comps"], d["_w"] = None, None
        return d


class ExperienceLayer:
    def __init__(self, cfg: ExpConfig | None = None):
        self.cfg = cfg or ExpConfig()
        c = self.cfg
        self.traces = TraceMemory(c)
        self.bg = Bg()
        self.ids: dict = {}
        self.by_name: dict = {}
        self.sets: dict = {}
        self.memory = ReliabilityMemory(dict(c.feedback_weight), c.rel_min_bucket, c.strategy_frozen)
        self.strategy = Strategy(c, self.memory)
        self.journal: list = []
        self.questions: dict = {}
        self.cannot: set = set()
        self.ops: list = []
        self.budget = c.question_budget
        self.seq = 0
        self.next_event = self.next_identity = self.next_set = self.next_q = 1
        self.link_decisions = 0
        self.prev: tuple | None = None            # son işlenen izin (bağlam, oturum, zaman)
        self.counters: dict = {}
        self.snaps: dict = {}                     # olay no → bağdan önceki kimlik durumu (geri alma için; sınırlı)

    # ------------------------------------------------------------------ küçük yardımcılar
    def _count(self, key: str, k: int = 1) -> None:
        self.counters[key] = self.counters.get(key, 0) + k

    def _log(self, kind: str, **kw) -> dict:
        ev = {"id": self.next_event, "seq": self.seq, "kind": kind, **kw}
        self.next_event += 1
        self.journal.append(ev)
        if len(self.journal) > JOURNAL_MAX:
            del self.journal[: len(self.journal) - JOURNAL_MAX]
        self._count(kind)
        return ev

    def _snap(self, ident: "Identity") -> dict:
        return {"sim": (ident.sim_n, ident.sim_s, ident.sim_ss), "exemplars": list(ident.exemplars),
                "verified": ident.verified, "links": ident.links}

    def _keep_snap(self, ev: dict, snap: dict) -> None:
        self.snaps[ev["id"]] = snap
        while len(self.snaps) > 256:
            self.snaps.pop(min(self.snaps))

    def _trim(self) -> None:
        """Kimlik sayısı sınırı (INV-13): en eski, tek izli, doğrulanmamış, çekirdeğe bildirilmemiş kimlik düşer."""
        over = len(self.ids) - self.cfg.max_identities
        if over <= 0:
            return
        busy = {h.target for h in self.sets.values()} | {h.b_identity for h in self.sets.values()}
        cands = sorted((i for i in self.ids.values() if not i.verified and not i.tentative and i.token is None
                        and len(i.traces) <= 1 and i.id not in busy), key=lambda i: i.born)
        for i in cands[:over]:
            del self.ids[i.id]
            self._count("identity_evicted")
        if cands[:over]:
            self.cannot = {p for p in self.cannot if all(z in self.ids for z in p)}

    def drain(self) -> list:
        out, self.ops = self.ops, []
        return out

    def new_session(self) -> None:
        self.traces.new_session()

    def _new_identity(self, **kw) -> Identity:
        ident = Identity(f"ID_{self.next_identity}", self.seq, **kw)
        self.next_identity += 1
        self.ids[ident.id] = ident
        return ident

    # ------------------------------------------------------------------ benzerlik
    def _weights(self, ident: Identity):
        trusted = [r.mean for r in ident.traces.values() if r.trusted]
        key = (len(trusted), len(self.ids))
        if ident._w is not None and ident._w[0] == key:
            return ident._w[1]
        w = None
        if len(trusted) >= self.cfg.feat_min_traces and self.bg.n >= 2:
            own = np.stack(trusted).astype(np.float64)
            mu = own.mean(0)
            rivals = [o.all().mean for o in self.ids.values() if o.id != ident.id and o.traces]
            rivals.sort(key=lambda m: float(((m - mu) ** 2).sum()))
            w = feat_weights(own, rivals[: self.cfg.feat_rivals], self.bg.var(len(mu)), self.cfg)
        ident._w = (key, w)
        return w

    def similarity(self, x: np.ndarray, ident: Identity) -> float:
        """İzin kimliğe benzerliği: ortak kayma çıkarılmış, kimliğin kendi ağırlıklarıyla, görünümlerin en iyisi."""
        if not ident.traces:
            return -1.0
        bm = self.bg.mean if self.bg.n >= 2 else 0.0
        w = self._weights(ident)
        xc = x - bm
        return max(wcos(xc, c.mean - bm, w) for c in ident.comps().values())

    def _rank(self, x: np.ndarray, skip: set = frozenset()) -> list:
        out = [(self.similarity(x, i), i.id) for i in self.ids.values() if i.traces and i.id not in skip]
        out.sort(key=lambda p: (-p[0], p[1]))
        return out

    def recognize(self, vec) -> dict:
        """Katmanın kendi kimlik tahmini (bilgi amaçlı). Hiçbir şey değiştirmez."""
        x = unit(vec)
        ranked = self._rank(x)
        if not ranked or ranked[0][0] < self.cfg.link_floor:
            return {"identity": None, "similarity": ranked[0][0] if ranked else None}
        ident = self.ids[ranked[0][1]]
        return {"identity": ident.id, "name": ident.name, "similarity": round(ranked[0][0], 4),
                "margin": round(ranked[0][0] - (ranked[1][0] if len(ranked) > 1 else 0.0), 4),
                "verified": ident.verified}

    # ------------------------------------------------------------------ girdi
    def frame(self, vec, obs_id: int, t: float | None = None, ctx=None, box=None, quality: float = 1.0,
              name: str | None = None, gap_break: bool = True) -> list:
        """Bir kare. Çekirdeğe giden gözlemin numarasıyla çağrılır; çekirdek işlemlerini döndürür."""
        if not self.cfg.enabled:
            return []
        t = time.time() if t is None else float(t)
        tr = self.traces.open
        if tr is not None and (name or None) != tr.name:      # adlı ve adsız kareler aynı ize girmez
            self._process(self.traces.close("button"))
        if tr is not None and not gap_break and self.traces.open is not None:
            self.traces.open.end = t                      # sınırı çağıran veriyor: zaman aralığı izi kapatmaz
        _, closed = self.traces.add(vec, obs_id, t, ctx, box, quality, name)
        if closed is not None:
            self._process(closed)
        self.traces.expire(t)
        return self.drain()

    def close_trace(self, anchor: str = "button") -> list:
        """İzi kapatır (nesne kadrajdan çıktı ya da kullanıcı sahneyi kapattı) ve kararını verir."""
        if not self.cfg.enabled:
            return []
        tr = self.traces.close(anchor)
        if tr is not None:
            self._process(tr)
        return self.drain()

    # ------------------------------------------------------------------ ana algoritma
    def _process(self, tr: Trace) -> None:
        cfg = self.cfg
        self.seq += 1
        x = tr.mean
        if tr.n < cfg.trace_min_frames and not tr.name:
            self._log("short", trace=tr.id, frames=tr.n)
            return
        D = len(x)
        bm, bv = (self.bg.mean if self.bg.n else np.zeros(D)), self.bg.var(D)
        # 1) Yaşayan hipotezler önce TAHMİN eder (bu iz henüz hiçbir kimliğe yazılmadı).
        q = float(np.clip(tr.quality, 0.0, 1.0))
        if self.sets:
            ranked = self._rank(x)
            nearest = ranked[0][1] if ranked and ranked[0][0] >= cfg.link_floor else ""
            for hs in list(self.sets.values()):
                if hs.observe(tr.id, x, q, bm, bv, cfg, nearest):
                    self._count("hyp_evidence")
        self.bg.add(x)
        # 2) Bağlam ve en yakın kimlikler
        ctx = tr.ctx
        cb = 0.0 if self.prev is None else sp.context_change(self.prev[0], ctx, self.prev[1], tr.session,
                                                           tr.start - self.prev[2], cfg)
        self.prev = (ctx, tr.session, tr.end)
        if tr.name:
            self._named(tr, x, cb)
        else:
            self._unnamed(tr, x, cb)
        self._resolve()
        self._expire()
        self._probe()
        self._trim()

    def _context(self, tr: Trace, x: np.ndarray, cb: float, skip: set = frozenset()):
        cfg = self.cfg
        ranked = [p for p in self._rank(x, skip) if not self.ids[p[1]].tentative]
        top = self.ids[ranked[0][1]] if ranked else None
        s1 = ranked[0][0] if ranked else 0.0
        s2 = ranked[1][0] if len(ranked) > 1 else 0.0
        has = top is not None and s1 >= cfg.link_floor
        last = top.last if top is not None else None
        same_session = bool(has and last is not None and last.session == tr.session)
        reason = R_VISUAL_SESSION if same_session else (R_VISUAL_CROSS if cb >= cfg.ctx_abrupt else R_VISUAL_SAME)
        c = Context(s1=s1, ds=max(0.0, s1 - s2), ct=tr.continuity if tr.anchor != "button" else 1.0, cb=cb,
                    n=len(top.traces) if top is not None else 0, q=self.budget, same_session=same_session,
                    has_target=has, hyp_free=len(self.sets) < cfg.hyp_quota)
        c.r = self.memory.expect(reason, c.bucket(cfg))
        cm = float(np.clip(c.ds / cfg.margin_ref, 0.0, 1.0)) * float(np.clip(
            (s1 - cfg.link_floor) / max(cfg.link_high - cfg.link_floor, 1e-9), 0.0, 1.0)) if has else 0.0
        w = cfg.u_weights
        c.u = float(w[0] * (1 - cm) + w[1] * (1 - c.ct) + w[2] * (1 - c.r) + w[3] * (1 - tr.coherence))
        prior = {SAME: 0.0, NEW: 0.0, VIEW: 0.0}
        if has:
            prior = sp.prior(sp.error(s1, top.typical, top.spread), cb, len(top.traces), cfg)
            mid = 0.5 * (cfg.link_floor + cfg.link_high)
            logit = (s1 - mid) / max(0.25 * (cfg.link_high - cfg.link_floor), 1e-9) + prior[SAME] - prior[NEW]
            p = 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, logit))))
            c.ig = iv.question_gain({SAME: p, NEW: 1.0 - p}, {SAME}, self.memory.expect(("answer", "user"), None)
                                    if (("answer", "user"), None) in self.memory.all else 1.0)
        return c, top, reason, prior

    def _unnamed(self, tr: Trace, x: np.ndarray, cb: float) -> None:
        cfg = self.cfg
        c, top, reason, prior = self._context(tr, x, cb)
        action, vals = self.strategy.choose(c)
        audit = False
        if c.has_target:
            self.link_decisions += 1
            if (cfg.audit_every > 0 and self.link_decisions % cfg.audit_every == 0 and self.budget > 0
                    and c.hyp_free):
                action, audit = A_ASK, True                 # yansız doğrulama örneklemi
        bucket = c.bucket(cfg)
        base = dict(trace=tr.id, action=action, u=round(c.u, 3), s1=round(c.s1, 4), ds=round(c.ds, 4),
                    cb=round(cb, 3), reason=reason, bucket=bucket, target=top.id if c.has_target else None)
        if action == A_WAIT:
            self._log("wait", **base)
            return
        if action == A_LINK:
            snap = self._snap(top)
            rec = self._attach(top, tr, x, reason=reason, trusted=False)
            top.links += 1
            self._keep_snap(self._log("link", **base, identity=top.id, info=rec[1]), snap)
            self._commit(top)
            return
        ident = self._new_identity()
        self._attach(ident, tr, x, reason="new", trusted=False)
        if action in (A_HYP, A_ASK):
            ident.tentative = True
            hs = HypSet(self.next_set, tr.id, ident.id, top.id, self.seq, top.all(), Comp.of([x]),
                        top.all().plus(Comp.of([x])), prior, action=action, bucket=bucket, reason=reason)
            hs.seen.append(unit(x))
            hs.freeze(self.bg.mean)
            self.next_set += 1
            self.sets[hs.id] = hs
            self._log("hyp_open", **base, identity=ident.id, hyp=hs.id)
            if action == A_ASK:
                self._ask(hs, "same", c.ig, audit)
        else:
            self._log("new", **base, identity=ident.id)
            self._commit(ident)

    def _named(self, tr: Trace, x: np.ndarray, cb: float = 0.0) -> None:
        """Ad, güvenilir çapadır. Görsel kararın ne olacağına bakılır ve sonuç öğrenme belleğine yazılır."""
        cfg = self.cfg
        token = tr.name
        ident = self.ids.get(self.by_name.get(token, ""))
        c, top, reason, _ = self._context(tr, x, cb)
        if c.has_target and top.name is not None:           # hedefin kimliği biliniyorsa görsel karar sınanabilir
            action, _ = self.strategy.choose(c)
            would_link = action == A_LINK
            truth_same = ident is not None and top.id == ident.id
            src = USER_CONFIRM if truth_same else USER_CORRECT
            self.memory.update(reason, c.bucket(cfg), truth_same, src)          # "bu gerekçeyle bağ doğru olur muydu?"
            self.strategy.feedback(A_LINK, c.bucket(cfg), truth_same, src)
            self._log("name_check", trace=tr.id, target=top.id, reason=reason, would_link=would_link,
                      correct=truth_same)
        if ident is None:
            adopt = (c.has_target and top.name is None and not top.tentative
                     and self.strategy.choose(c)[0] == A_LINK)
            if adopt:                                       # adsız kimlik bu adı alır
                ident = top
                self._log("name_adopt", trace=tr.id, identity=ident.id, name=token)
            else:
                ident = self._new_identity()
            old = ident.token
            ident.name, ident.token = token, token
            self.by_name[token] = ident.id
            if old is not None and old != token and any(r.tagged for r in ident.traces.values()):
                self.ops.append(("bind", token, old))       # eski işaretle bildirilen kareler ada bağlanır
        ident.verified = True
        rec = self._attach(ident, tr, x, reason=R_NAME, trusted=True, tagged=True)
        self._log("named", trace=tr.id, identity=ident.id, name=token, info=rec[1])
        self._commit(ident)

    # ------------------------------------------------------------------ kimliğe yazma
    def _attach(self, ident: Identity, tr: Trace, x: np.ndarray, reason: str, trusted: bool,
                tagged: bool = False, view: int | None = None) -> tuple:
        cfg = self.cfg
        if ident.traces:
            s = self.similarity(x, ident)
            ident.sim_n += 1
            ident.sim_s += s
            ident.sim_ss += s * s
        if view is None:
            comps = ident.comps()
            bm = self.bg.mean if self.bg.n >= 2 else 0.0
            view = max(comps, key=lambda v: wcos(x - bm, comps[v].mean - bm)) if comps else 0
        nov = iv.novelty(unit(x), ident.exemplars)
        conf = 1.0 if trusted else 0.5
        kind = iv.classify(nov, tr.quality, conf, cfg)
        val = iv.value(nov, tr.quality, conf, cfg)
        rec = TraceRec(tr.id, x.astype(np.float32), tr.n, tr.session, tr.end, list(tr.obs_ids), tr.ctx, trusted,
                       reason, view, tr.quality, tagged, self.seq)
        ident.traces[tr.id] = rec
        tr.identity = ident.id
        if kind in (iv.NEW_VIEW, iv.REINFORCE) or not ident.exemplars:
            ident.exemplars.append(unit(x).astype(np.float32))
            if len(ident.exemplars) > cfg.views_per_identity:        # en gereksiz (ötekilere en yakın) görünüm düşer
                E = np.stack(ident.exemplars).astype(np.float64)
                G = E @ E.T
                np.fill_diagonal(G, -1.0)
                ident.exemplars.pop(int(G.max(1).argmax()))
        if len(ident.traces) > cfg.traces_per_identity:              # sınırlı bellek (INV-13): güvenilmeyen en eski
            drop = min(ident.traces.values(), key=lambda r: (r.trusted, r.seq))
            if drop.id != tr.id:
                del ident.traces[drop.id]
                self._count("trace_evicted")
        ident.touch()
        self._count("info_" + kind)
        return rec, {"novelty": round(nov, 4), "value": round(val, 4), "kind": kind}

    def _commit(self, ident: Identity) -> None:
        """Kesinleşmiş kimliğin henüz bildirilmemiş karelerini çekirdeğe "aynı şey" işaretiyle bildirir."""
        cfg = self.cfg
        if not cfg.commit_to_core or ident.tentative:
            return
        if not (ident.verified or len(ident.traces) >= 2 or cfg.tag_single_traces):
            return
        if ident.token is None:
            ident.token = f"exp:{ident.id}"
        ids = []
        for r in ident.traces.values():
            if not r.tagged:
                ids += r.obs_ids
                r.tagged = True
        if ids:
            self.ops.append(("tag", sorted(ids), ident.token))
            self._log("commit", identity=ident.id, token=ident.token, n=len(ids))

    # ------------------------------------------------------------------ hipotezlerin kararı
    def _retention(self, a: Identity, b: Identity) -> bool:
        """Eski bilgiyi koruma sınavı: birleşmeden sonra iki kimliğin izleri rakiplerle daha çok karışmamalı."""
        cfg = self.cfg
        bm = self.bg.mean if self.bg.n >= 2 else 0.0
        mine = [r.mean.astype(np.float64) for r in list(a.traces.values()) + list(b.traces.values())]
        if len(mine) < 2:
            return True
        mu = np.mean(mine, 0)
        rivals = [o.all().mean for o in self.ids.values() if o.id not in (a.id, b.id) and o.traces and not o.tentative]
        rivals.sort(key=lambda m: float(((m - mu) ** 2).sum()))
        rivals = rivals[:5]
        if not rivals:
            return True

        def kept(groups) -> float:
            ok = 0
            for x in mine:
                own = max(wcos(x - bm, g - bm) for g in groups)
                ok += own >= max(wcos(x - bm, r - bm) for r in rivals)
            return ok / len(mine)
        before = kept([a.all().mean, b.all().mean])
        after = kept([a.all().plus(b.all()).mean])
        return after >= before - cfg.retention_drop_max - 1e-12

    def _credit(self, hs: HypSet, same: bool) -> None:
        if hs.anchor_same > 0 or hs.anchor_diff > 0:
            src = USER_CONFIRM if same else USER_CORRECT
        else:
            src = PREDICTION
        audit = bool(self.questions.get(hs.question, {}).get("audit")) if hs.question else False
        self.memory.update(hs.reason, hs.bucket, same, src, audit)              # görsel öneri doğru muydu?
        self.strategy.feedback(A_LINK, hs.bucket, same, src, audit)
        self.strategy.feedback(hs.action, hs.bucket, True, src, audit)          # küme açmak sonuca ulaştırdı

    def _close_set(self, hs: HypSet) -> None:
        self.sets.pop(hs.id, None)
        if hs.question is not None and hs.question in self.questions:
            self.questions[hs.question]["open"] = False

    def _resolve(self) -> None:
        cfg = self.cfg
        for hs in sorted(self.sets.values(), key=lambda h: h.id):
            b, a = self.ids.get(hs.b_identity), self.ids.get(hs.target)
            if b is None or a is None or not b.traces:
                self._close_set(hs)
                continue
            win = hs.decide(cfg)
            if win is None:
                continue
            if win in (SAME, VIEW) and frozenset((a.id, b.id)) in self.cannot and not hs.anchor_same > 0:
                win = NEW                                   # kullanıcı bu ikisini daha önce ayırmıştı
            sc = {k: (None if v == -math.inf else round(v, 5)) for k, v in hs.scores(cfg).items()}
            if win in (SAME, VIEW) and not (hs.anchor_same > 0) and not self._retention(a, b):
                b.tentative, b.unresolved = False, True
                self._log("hyp_rejected", hyp=hs.id, identity=b.id, target=a.id, why="retention", scores=sc)
                self._close_set(hs)
                self._commit(b)
                continue
            self._close_set(hs)
            b.tentative = False
            if win == NEW:
                if hs.anchor_diff > 0:
                    self.cannot.add(frozenset((a.id, b.id)))
                self._log("hyp_resolve", hyp=hs.id, winner=NEW, identity=b.id, target=a.id, scores=sc,
                          evidence=hs.n_ev, used=list(hs.used))
                self._credit(hs, same=False)
                self._commit(b)
            else:
                snap = self._snap(a)
                moved = self._merge(a, b, new_view=(win == VIEW), trusted=hs.anchor_same > 0)
                self._keep_snap(self._log("hyp_resolve", hyp=hs.id, winner=win, identity=a.id, source=b.id,
                                          traces=moved, scores=sc, evidence=hs.n_ev, used=list(hs.used),
                                          reason=hs.reason, bucket=hs.bucket, action=A_LINK), snap)
                self._credit(hs, same=True)
                self._commit(a)

    def _merge(self, a: Identity, b: Identity, new_view: bool, trusted: bool, reason: str = R_HYPOTHESIS) -> list:
        """b'nin izlerini a'ya taşır (atomik: ya hepsi ya hiçbiri). Taşınan iz numaralarını döndürür."""
        view = (max(a.comps(), default=-1) + 1) if new_view else None
        moved = []
        bm = self.bg.mean if self.bg.n >= 2 else 0.0
        comps = a.comps()
        for r in sorted(b.traces.values(), key=lambda r: r.seq):
            r.view = view if view is not None else (
                max(comps, key=lambda v: wcos(r.mean - bm, comps[v].mean - bm)) if comps else 0)
            r.reason = reason
            r.trusted = r.trusted or trusted
            if b.token is not None and r.tagged and b.token != a.token:
                pass                                        # işaret aşağıda bağlanır
            a.traces[r.id] = r
            moved.append(r.id)
        for e in b.exemplars:
            a.exemplars.append(e)
        a.exemplars = a.exemplars[-self.cfg.views_per_identity:]
        while len(a.traces) > self.cfg.traces_per_identity:  # sınırlı bellek: güvenilmeyen en eski iz düşer
            drop = min(a.traces.values(), key=lambda r: (r.trusted, r.seq))
            del a.traces[drop.id]
            if drop.id in moved:
                moved.remove(drop.id)
            self._count("trace_evicted")
        a.verified = a.verified or b.verified or trusted
        a.links += 1
        if b.token is not None and any(r.tagged for r in b.traces.values()):
            if a.token is None:
                a.token = b.token                           # tek işaret kalır
            elif a.token != b.token:
                self.ops.append(("bind", a.token, b.token))
        if b.name is not None:                              # b'nin adı artık a'yı gösterir
            self.by_name[b.name] = a.id
            if a.name is None:
                a.name = b.name
        for hs in list(self.sets.values()):                 # b'yi hedef alan kümeler artık a'yı hedef alır
            if hs.target == b.id:
                hs.target = a.id
        self.cannot = {q for q in (frozenset(a.id if z == b.id else z for z in p) for p in self.cannot)
                       if len(q) == 2}
        del self.ids[b.id]
        a.touch()
        return moved

    def _expire(self) -> None:
        cfg = self.cfg
        for hs in sorted(self.sets.values(), key=lambda h: h.id):
            if self.seq - hs.created >= cfg.hyp_ttl_traces:
                b = self.ids.get(hs.b_identity)
                if b is not None:
                    b.tentative, b.unresolved = False, True
                    self._commit(b)
                # Kanıt yetmedi: mevcut kararlı yapı korunur. Sessizlik başarı sayılmaz; sayaç değişmez.
                self._log("hyp_expire", hyp=hs.id, identity=hs.b_identity, target=hs.target, evidence=hs.n_ev,
                          separation=hs.separation, trace=hs.trace_id)
                self._close_set(hs)
        while len(self.sets) > cfg.hyp_quota:               # kota (INV-13): en eski küme kapanır
            hs = min(self.sets.values(), key=lambda h: h.id)
            b = self.ids.get(hs.b_identity)
            if b is not None:
                b.tentative, b.unresolved = False, True
                self._commit(b)
            self._log("hyp_expire", hyp=hs.id, identity=hs.b_identity, target=hs.target, evidence=hs.n_ev,
                      why="quota")
            self._close_set(hs)

    # ------------------------------------------------------------------ etkin bilgi isteme
    def _ask(self, hs: HypSet, kind: str, ig: float, audit: bool = False, probe: bool = False) -> None:
        if self.budget <= 0 or hs.question is not None:
            return
        qid = self.next_q
        self.next_q += 1
        self.budget -= 1
        hs.question = qid
        a, b = self.ids.get(hs.target), self.ids.get(hs.b_identity)
        self.questions[qid] = {"id": qid, "kind": kind, "hyp": hs.id, "trace": hs.trace_id,
                               "identity": hs.b_identity, "target": hs.target, "ig": round(ig, 4),
                               "audit": audit, "probe": probe, "open": True, "seq": self.seq,
                               "obs": (b.last.obs_ids[-1] if b and b.last and b.last.obs_ids else None),
                               "target_obs": (a.last.obs_ids[-1] if a and a.last and a.last.obs_ids else None),
                               "target_name": a.name if a else None}
        self._log("question", question=qid, hyp=hs.id, ask=kind, ig=round(ig, 4), audit=audit)

    def _probe(self) -> None:
        """Yoklama zaman aşımı (QUIC PTO'dan esinlenir): süre dolması tek başına "hayır" demek değildir.
        Kararsız kalan küme için, silinmeden önce BİR kez doğrulama istenir ("bu, şununla aynı nesne mi?").
        Sayfa bu soruyu nesne yeniden gösterildiğinde sorabilir; yanıt gelmezse küme süresinde kapanır."""
        cfg = self.cfg
        open_n = sum(1 for q in self.questions.values() if q["open"])
        for hs in sorted(self.sets.values(), key=lambda h: h.id):
            if open_n >= cfg.probe_max_open or self.budget <= 0:
                return
            if hs.probed or hs.question is not None or self.seq - hs.created < cfg.probe_after_traces:
                continue
            post = iv.posterior({k: v for k, v in hs.scores(cfg).items() if v > -math.inf})
            ig = iv.question_gain(post, {SAME, VIEW})
            hs.probed = True
            if ig >= cfg.ig_min:
                self._ask(hs, "same", ig, probe=True)
                open_n += 1

    def open_questions(self) -> list:
        return [dict(q) for q in sorted(self.questions.values(), key=lambda q: -q["ig"]) if q["open"]]

    def answer(self, qid: int, yes: bool | None) -> list:
        """Kullanıcının yanıtı. ``None`` = yanıt yok: hiçbir sayaç değişmez (sessizlik başarı değildir)."""
        q = self.questions.get(int(qid))
        if q is None or not q["open"]:
            return []
        q["open"] = False
        hs = self.sets.get(q["hyp"])
        if yes is None or hs is None:
            self._log("answer", question=qid, yes=None)
            if hs is not None:
                hs.question = None
            return []
        if yes:
            hs.anchor_same += 1.0
        else:
            hs.anchor_diff += 1.0
        q["answer"] = bool(yes)
        self._log("answer", question=qid, yes=bool(yes), hyp=hs.id)
        self._resolve()
        return self.drain()

    def confirm(self, id_a: str, id_b: str, same: bool) -> list:
        """Kullanıcı iki kimliğin aynı ya da ayrı olduğunu kendiliğinden bildirir (güvenilir çapa)."""
        a, b = self.ids.get(id_a), self.ids.get(id_b)
        if a is None or b is None or a is b:
            return []
        for hs in list(self.sets.values()):
            if {hs.b_identity, hs.target} == {a.id, b.id}:
                if same:
                    hs.anchor_same += 1.0
                else:
                    hs.anchor_diff += 1.0
                self._resolve()
                return self.drain()
        if same:
            if len(b.traces) > len(a.traces) or (b.name and not a.name):
                a, b = b, a
            self.cannot.discard(frozenset((a.id, b.id)))    # kullanıcı önceki ayrımı geri aldı
            b.tentative = False
            snap = self._snap(a)
            moved = self._merge(a, b, new_view=False, trusted=True, reason=R_CONTINUITY)
            self._keep_snap(self._log("confirm", same=True, identity=a.id, source=b.id, traces=moved), snap)
            self._commit(a)
        else:
            self.cannot.add(frozenset((a.id, b.id)))
            self._log("confirm", same=False, identity=a.id, other=b.id)
        self._resolve()
        return self.drain()

    def adopt(self, old_token: str, name: str) -> list:
        """Çekirdekte katmanın işaretini taşıyan kavram kullanıcıdan ad aldı: kimlik de o adı alır.
        (Kavramın tek işaret yuvası vardır; katmanın işareti adın bağlanmasını engellememelidir.)"""
        ident = next((i for i in self.ids.values() if i.token == old_token), None)
        if ident is None:
            return []
        named = self.ids.get(self.by_name.get(name, ""))
        if named is not None and named is not ident:
            ident.tentative = False
            moved = self._merge(named, ident, new_view=False, trusted=True, reason=R_NAME)
            for r in named.traces.values():
                r.tagged = True
            self._log("adopt", identity=named.id, source=ident.id, name=name, traces=moved)
            self.drain()                                    # işaretleri çağıran zaten bağladı
            return []
        ident.name, ident.token, ident.verified = name, name, True
        self.by_name[name] = ident.id
        self._log("adopt", identity=ident.id, name=name)
        return []

    # ------------------------------------------------------------------ geri alma
    def undo(self, event_id: int) -> list:
        """Bir bağ kararını geri alır (seçici: yalnızca o kararın taşıdığı izler ayrılır).

        Hedef kimliğin istatistikleri, benzerlik geçmişi ve saklı görünümleri bağdan önceki hâline
        döner. İki sınır: bağ sırasında iz sınırı yüzünden düşen bir iz geri gelmez; birleşmede
        taşınan ad ve işaret geri alınmaz.

        Geri alma kullanıcı düzeltmesidir: kararın gerekçesi ve eylemi için "yanlışlandı" yazılır.
        """
        ev = next((e for e in self.journal if e["id"] == int(event_id)), None)
        if ev is None or ev.get("undone"):
            return []
        kind = ev["kind"]
        if kind == "link":
            tids = [ev["trace"]]
        elif kind in ("hyp_resolve", "confirm") and ev.get("traces"):
            tids = list(ev["traces"])
        else:
            return []                                       # ad vermek kullanıcının kararıdır; buradan geri alınmaz
        ident = self.ids.get(ev.get("identity"))
        if ident is None:
            return []
        recs = [ident.traces.pop(t) for t in tids if t in ident.traces]
        if not recs:
            return []
        fresh = self._new_identity()
        untag = []
        for r in recs:
            if r.tagged and ident.token is not None:
                untag += r.obs_ids
            r.tagged, r.trusted, r.reason, r.view = False, False, "undone", 0
            fresh.traces[r.id] = r
            fresh.exemplars.append(unit(r.mean.astype(np.float64)).astype(np.float32))
        fresh.exemplars = fresh.exemplars[-self.cfg.views_per_identity:]
        fresh.unresolved = True
        snap = self.snaps.pop(ev["id"], None)
        if snap is not None:                                # bağdan önceki benzerlik geçmişi ve görünümler geri gelir
            ident.sim_n, ident.sim_s, ident.sim_ss = snap["sim"]
            ident.exemplars = list(snap["exemplars"])
            ident.verified, ident.links = snap["verified"], snap["links"]
        else:
            ident.links = max(0, ident.links - 1)
        ident.touch()
        fresh.touch()
        self.cannot.add(frozenset((ident.id, fresh.id)))
        if untag:
            self.ops.append(("untag", sorted(untag), ident.token))
        ev["undone"] = True
        if ev.get("bucket") is not None and ev.get("reason"):
            b = tuple(ev["bucket"])
            self.memory.update(ev["reason"], b, False, USER_CORRECT)
            self.strategy.feedback(ev.get("action", A_LINK), b, False, USER_CORRECT)
        self._log("undo", event=ev["id"], identity=ident.id, into=fresh.id, traces=[r.id for r in recs],
                  delay=self.seq - ev["seq"], untagged=len(untag))
        self._commit(fresh)
        return self.drain()

    # ------------------------------------------------------------------ durum
    def status(self) -> dict:
        from .metrics import summary
        return {"enabled": self.cfg.enabled, "traces_seen": self.seq, "identities": len(self.ids),
                "hypotheses_open": len(self.sets), "question_budget": self.budget,
                "questions": self.open_questions(), "reliability": self.memory.table(),
                "metrics": summary(self), "journal": self.journal[-12:]}
