"""Ölçüler (PROTOKOL 4.3, 4.4, 5.5, 9.1): ortak puanlayıcı, bellek sayımı, istatistik.

Tam arama burada toplu (vektörel) hesaplanır; sonuç seçimi şartname 7.5'in aynısıdır ve
``nra`` paketinin kendi işlevleriyle (``System.exhaustive``, ``metrics.true_accuracy``) alt
kümelerde birebir denetlenir.
"""
from __future__ import annotations

import math

import numpy as np

from . import KOK  # noqa: F401

from nra.graph import ConceptNode, IndexNode, sorted_ids
from nra.ids import id_key
from nra.model import evidence_matrix, stack_predictives
from nra.recognition import Snapshot


class KavramKumesi:
    """Bir NRA durumundaki kavramların toplu görünümü."""

    def __init__(self, state):
        self.state = state
        cs = sorted(state.concepts(), key=lambda c: id_key(c.id))
        self.ids = [c.id for c in cs]
        self.idx = {cid: i for i, cid in enumerate(self.ids)}
        self.N = len(cs)
        self.S = stack_predictives([state.predictive(c) for c in cs]) if cs else None
        self.parents = {c.id: tuple(sorted_ids(c.semantic_parents)) for c in cs}
        self.counts = {c.id: c.aggregate_stats.count for c in cs}
        self._anc: dict = {}

    def anc(self, cid: str) -> set:
        a = self._anc.get(cid)
        if a is None:
            a, stack = set(), list(self.parents.get(cid, ()))
            while stack:
                p = stack.pop()
                if p not in a:
                    a.add(p)
                    stack.extend(self.parents.get(p, ()))
            self._anc[cid] = a
        return a

    def kanit(self, obs) -> np.ndarray:
        """Bütün kavramların kanıtı (kimlik sırasıyla)."""
        snap = Snapshot(self.state, obs)
        return evidence_matrix(self.S, snap.ov, snap.logp0_c, snap.logp0_b)

    def kanit_matrisi(self, obs_list: list) -> np.ndarray:
        E = np.empty((len(obs_list), self.N))
        for i, o in enumerate(obs_list):
            E[i] = self.kanit(o)
        return E

    # -- şartname 7.5 sonuç seçimi (tam arama) ------------------------------------------
    def sec(self, E: np.ndarray, params, best: int | None = None) -> dict:
        """E: bütün kavramların kanıtı. best verilirse en iyi aday olarak o kavram alınır (yaklaşık
        aramanın bulduğu kavram); verilmezse en yüksek kanıtlı kavram (eşitlikte küçük kimlik)."""
        i = int(np.argmax(E)) if best is None else int(best)
        b = self.ids[i]
        Eb = float(E[i])
        T = params.T_recog
        anc_b = self.anc(b)
        q_thr = max(T, Eb - params.delta_descend)
        Q = [a for a in [b] + list(anc_b) if E[self.idx[a]] >= q_thr]
        Qset = set(Q)
        Mm = [a for a in Q if not (self.anc(a) & Qset)]
        Mm.sort(key=lambda c: (-E[self.idx[c]], -self.counts[c], id_key(c)))
        r_thr = max(T, Eb - params.s_min)
        rivals = []
        for j in np.flatnonzero(E > r_thr):
            c = self.ids[int(j)]
            if int(j) != i and c not in anc_b and b not in self.anc(c):
                rivals.append(c)
        rivals.sort(key=lambda c: (-E[self.idx[c]], -self.counts[c], id_key(c)))    # 7.5 deterministik sıralama
        return {"i": i, "best": b, "E": Eb, "known": Eb >= T, "reported": Mm[0] if Mm else None,
                "rivals": rivals}


def dogruluk(kk: KavramKumesi, world, probes: list, obs_list: list, mapping: dict, params,
             E: np.ndarray | None = None, found: list | None = None, counts: dict | None = None) -> dict:
    """Gerçek kategori doğruluğu (rapor 9.5; ``nra.metrics.true_accuracy`` ile aynı tanım).

    found verilirse (sonda başına bulunan kavram dizini, bulunamadıysa -1) katı doğruluk o kavramla
    hesaplanır; verilmezse tam aramanın en iyi adayıyla. counts: kategori → akışta görülme sayısı
    (verilirse en az 30 kez görülen kategorilerdeki doğruluk da hesaplanır)."""
    if E is None:
        E = kk.kanit_matrisi(obs_list)
    T = params.T_recog
    strict = lenient = nothr = n = 0
    n30 = strict30 = 0
    per = []
    for q, rec in enumerate(probes):
        k = rec.true_category
        if k is None or k < 0:
            continue
        n += 1
        fb = None if found is None else (None if found[q] < 0 else int(found[q]))
        if found is not None and fb is None:
            per.append(0)
            if counts is not None and counts.get(k, 0) >= 30:
                n30 += 1
            continue
        r = kk.sec(E[q], params, fb)
        ok = int(r["known"] and mapping.get(r["best"]) == k)
        strict += ok
        nothr += int(mapping.get(r["best"]) == k)
        if r["reported"] is not None:
            anc = set(world.ancestors(k)) | {k}
            lenient += int(mapping.get(r["reported"]) in anc)
        per.append(ok)
        if counts is not None and counts.get(k, 0) >= 30:
            n30 += 1
            strict30 += ok
    n300 = min(300, len(per))
    out = {"n": n, "kati": strict / max(n, 1), "esnek": lenient / max(n, 1), "esiksiz": nothr / max(n, 1),
           "kati_ilk300": float(np.mean(per[:n300])) if n300 else 0.0}
    if counts is not None:
        out["kati_gorulen30"] = strict30 / max(n30, 1)
        out["n_gorulen30"] = n30
    return out


# ---------------------------------------------------------------------------
# Bellek (PROTOKOL 4.4): saklanan sayı
# ---------------------------------------------------------------------------
def _boyutlar(state) -> dict:
    D, dc, db = state.D, state.dc, state.db
    return {"S": 3 * D + 1, "P": 4 * dc + 2 * db + D, "ENV": 6 * dc + 2 * db, "ITEM": 2 * D + 3, "UITEM": 3 * D + 7}


def nra_ogrenme_bellegi(state) -> dict:
    """NRA'nın tanıma ve öğrenmeye yarayan belleği. Sayılmayanlar: çağrışım bağlantıları, sahne
    sayaçları ve özetleri, olay belleği (tabanlarda karşılığı olan bir işlev yok) ve deney
    düzeneğinin kayıtları."""
    b = _boyutlar(state)
    S, P, ENV, ITEM, UITEM = b["S"], b["P"], b["ENV"], b["ITEM"], b["UITEM"]

    def sm(m):
        return 0 if m is None else P + S

    out = {"kavram_istatistik": 0, "yonlendirme": 0, "ornek_deposu": 0, "cozulmemis": 0, "aday_ve_sinama": 0,
           "sayaclar": 0}
    out["kavram_istatistik"] += S + P                                 # arka plan
    for node in state.nodes.values():
        out["yonlendirme"] += ENV + len(node.routing_table) * (ENV + 1) + len(node.routing_parents)
        if isinstance(node, ConceptNode):
            out["kavram_istatistik"] += 2 * S + P
            out["ornek_deposu"] += len(node.active_sample) * ITEM
            out["cozulmemis"] += len(node.unresolved) * UITEM
            out["sayaclar"] += (2 + 2 * len(node.rival_counts) + 3 * len(node.spec_out)
                                + len(node.semantic_parents) + len(node.semantic_children))
        elif isinstance(node, IndexNode):
            out["sayaclar"] += 1
            tr = node.promotion
            if tr is not None:
                out["aday_ve_sinama"] += (sum(sm(m) for m in tr.m_model.values())
                                          + sum(sm(m) for m in tr.r_model.values())
                                          + 3 * len(tr.members) + len(tr.used) + 4)
    e = state.entry
    out["yonlendirme"] += len(e.routing_table) * (ENV + 1)
    out["ornek_deposu"] += len(e.pool) * ITEM
    out["cozulmemis"] += len(e.unresolved) * UITEM
    out["sayaclar"] += 3 * len(e.shortcuts) + 2 * len(e.hit_tracker) + 3 * len(e.rival_pairs) + 2 * len(e.shortcut_banned)
    for c in state.candidates.values():
        out["aday_ve_sinama"] += len(c.members) * ITEM + 3 * (P + S) + P + len(c.used) + 6
    for t in state.merge_trials.values():
        ctx = list(t.ctx.values()) + ([t.ctx_m] if t.ctx_m is not None else [])
        out["aday_ve_sinama"] += (sum(sm(m) for m in t.p.values()) + sm(t.pm)
                                  + sum(len(c.vocab) + len(c.s) + 1 for c in ctx)
                                  + sum(len(v) for v in t.pending.values()) + len(t.used) + 8)
    out["toplam"] = int(sum(out.values()))
    return out


def nra_dizin_bellegi(state, env_sayi: int | None = None) -> dict:
    """Arama karşılaştırması için dizin belleği: tablo kayıtlarındaki zarf kopyaları ve kimlikleri.
    env_sayi: kayıt başına zarfın sayısı (kutu için varsayılan; sıkı zarf için verilir)."""
    b = _boyutlar(state)
    env = b["ENV"] if env_sayi is None else env_sayi
    rec = sum(len(n.routing_table) for n in state.nodes.values()) + len(state.entry.routing_table)
    n = state.n_concepts()
    return {"kayit": rec, "toplam": rec * (env + 1), "kavram_basina": rec * (env + 1) / max(n, 1)}


# ---------------------------------------------------------------------------
# İstatistik ve etiketler (PROTOKOL 9.1)
# ---------------------------------------------------------------------------
def ozet(xs) -> dict:
    """Ortalama, standart sapma ve %95 güven aralığı (t dağılımı)."""
    a = np.asarray(xs, dtype=float)
    n = len(a)
    m = float(a.mean()) if n else float("nan")
    sd = float(a.std(ddof=1)) if n > 1 else 0.0
    if n > 1:
        from scipy import stats
        h = float(stats.t.ppf(0.975, n - 1)) * sd / math.sqrt(n)
    else:
        h = float("nan")
    return {"n": n, "ort": m, "ss": sd, "alt": m - h, "ust": m + h}


def etiket_fark(d: list, esik: float, nra_iyi_yonu: int = +1) -> dict:
    """Fark için etiket. nra_iyi_yonu = +1: büyük fark NRA lehine (doğruluk farkı NRA − taban);
    −1: küçük (negatif) fark NRA lehine (üs farkı NRA − taban)."""
    o = ozet(d)
    m = o["ort"] * nra_iyi_yonu
    lo, hi = (o["alt"], o["ust"]) if nra_iyi_yonu > 0 else (-o["ust"], -o["alt"])
    if m >= esik:
        lab = "NRA daha iyi" if lo > 0 else "kararsız"
    elif m <= -esik:
        lab = "NRA daha kötü" if hi < 0 else "kararsız"
    else:
        lab = "eşit"
    o["etiket"] = lab
    return o


def etiket_oran(r: list, iyi: float = 0.80, kotu: float = 1.25) -> dict:
    """Maliyet oranı r = maliyet(NRA) / maliyet(taban) için etiket; logaritma üzerinden."""
    lr = np.log(np.asarray(r, dtype=float))
    o = ozet(lr)
    g, lo, hi = math.exp(o["ort"]), math.exp(o["alt"]), math.exp(o["ust"])
    if g <= iyi:
        lab = "NRA daha iyi" if hi < 1.0 else "kararsız"
    elif g >= kotu:
        lab = "NRA daha kötü" if lo > 1.0 else "kararsız"
    else:
        lab = "eşit"
    return {"n": o["n"], "oran": g, "alt": lo, "ust": hi, "etiket": lab}
