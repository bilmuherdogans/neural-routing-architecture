"""Deney işleri (PROTOKOL 5–7). Her iş bir (dünya, tohum) için çalışır ve bir sözlük döndürür.

Tohum aşaması her işin başında denetlenir (``tohum.denetle``).
"""
from __future__ import annotations

import math
import os
import pickle
import time
from collections import Counter

import numpy as np

from . import SONUC, klasor
from .cobweb import Cobweb
from .cobweb import dcr as cw_dcr
from .transform import agactan_sistem, bellege_sigdir, en_kalabalik, etiketli_referans, kesit
from .hnsw import HNSW, MatrisUzayi, kl_matrisi, l2_matrisi, merkez_vektorleri, sorgu_vektoru
from .metrics import KavramKumesi, dogruluk, nra_dizin_bellegi, nra_ogrenme_bellegi
from .seeds import denetle

from nra import metrics as M
from nra.config import Config
from nra.harness import build_constructed, equivalent, query_set
from nra.schema import Observation
from nra.search_arm import FunctionalEnv, arm_recognize
from nra.system import System
from nra.world import Stream, WorldConfig, make_world, run_stream

BUTCELER = (8, 12, 16, 24, 32, 48, 64, 96, 128, 192, 256, 384, 512, 768, 1024, 1536, 2048)
EFLER = (1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64, 96, 128, 192, 256)
YENIDEN_K = (5, 10, 20, 50)
G_SIKI = 128          # sıkı zarfın bölme sayısı (rapor 9.2.1'de donduruldu)
B_TUR = 8             # tur başına açılan dal (rapor 9.2.1'de donduruldu)
N_SORGU = 1000
PROTOTIP_SAYI = 32    # bir kavramın dağılım parametreleri: 8 × (ν, konum, ölçek) + 8 olasılık


# ---------------------------------------------------------------------------
# Ortak yardımcılar
# ---------------------------------------------------------------------------
def akis_verisi(w, seed: int, n_enc: int):
    recs = [r for _, rs in Stream(w, seed, n_enc).scenes() for r in rs]
    sch = w.schema
    rows = {r.observation_id: (sch.quantize(r.features, r.known_mask), np.asarray(r.known_mask, dtype=bool))
            for r in recs}
    truth = {r.observation_id: r.true_category for r in recs}
    return recs, rows, truth


def gozlemler(schema, recs: list) -> list:
    return [Observation.from_record(schema, r) for r in recs]


def tam_arama(kk: KavramKumesi, E: np.ndarray, params) -> list:
    """Sorgu başına tam aramanın sonucu (şartname 7.5): en iyi kavram, bilinen mi, rakip kümesi."""
    out = []
    for q in range(len(E)):
        r = kk.sec(E[q], params)
        out.append({"i": r["i"], "known": r["known"], "rivals": frozenset(kk.idx[c] for c in r["rivals"])})
    return out


def _ort(a, mask=None) -> float:
    a = np.asarray(a, dtype=float)
    if mask is not None:
        a = a[mask]
    return float(a.mean()) if a.size else float("nan")


def _satir(ok, riv, A, B, known, ek: dict | None = None) -> dict:
    """Bir çalışma noktasının özeti. Recall@1 ve rakip kümesi: bilinen sorgular; maliyet: bütün
    sorgular (ayrıca bilinen sorgular)."""
    out = {"recall": _ort(ok, known), "rakip_tam": _ort(riv, known), "A": _ort(A), "A_bilinen": _ort(A, known),
           "B": _ort(B), "B_bilinen": _ort(B, known)}
    if ek:
        out.update(ek)
    return out


# ---------------------------------------------------------------------------
# NRA kolları (aynı graf, aynı sorgular)
# ---------------------------------------------------------------------------
def nra_kolu(state, obs: list, kk: KavramKumesi, tam: list, kol: str, butceler, fenv=None) -> tuple:
    """kol: 'U' (kutu zarfı, düzey düzey) ya da 'D' (sıkı zarf, tur başına en iyi 8 dal).
    Döner: (çalışma noktası → özet, çalışma noktası → sorgu başına bulunan kavram dizini)."""
    env, order, batch, fe = ("box", "level", 1, None) if kol == "U" else ("functional", "best_first", B_TUR, fenv)
    known = np.array([t["known"] for t in tam])
    Q = len(obs)

    def kos(o, bud):
        r = arm_recognize(state, o, env, order, bud, batch, fe)
        c = r.cost
        bi = kk.idx[r.best] if r.best is not None else -1
        return {"Vc": c["V_concept"], "Vi": c["V_index"], "rec": r.records, "best": bi,
                "rivals": frozenset(kk.idx[x] for x in r.rivals), "msg": c.messages, "hops": c.hops,
                "rounds": r.rounds_search + r.rounds_eval, "lops": r.local_ops, "status": r.status}

    exact = [kos(o, math.inf) for o in obs]
    ozet, bulunan = {}, {}

    def topla(rs, ad, tam_bilgi=False):
        ok = np.array([int(r["best"] == t["i"]) for r, t in zip(rs, tam)])
        riv = np.array([int(r["best"] == t["i"] and r["rivals"] == t["rivals"]) for r, t in zip(rs, tam)])
        A = np.array([r["Vc"] + r["rec"] for r in rs], dtype=float)
        B = np.array([r["Vc"] + r["Vi"] for r in rs], dtype=float)
        ek = {"V_kavram": _ort([r["Vc"] for r in rs]), "V_dizin": _ort([r["Vi"] for r in rs]),
              "sinir_hesabi": _ort([r["rec"] for r in rs]), "yerel_hesap": _ort([r["lops"] for r in rs])}
        if tam_bilgi:
            ek.update({"mesaj": _ort([r["msg"] for r in rs]), "atlama": _ort([r["hops"] for r in rs]),
                       "tur": _ort([r["rounds"] for r in rs]),
                       "durum": dict(Counter(r["status"] for r in rs))})
        ozet[ad] = _satir(ok, riv, A, B, known, ek)
        bulunan[ad] = np.array([r["best"] for r in rs], dtype=np.int64)

    topla(exact, "kesin", True)
    for Bq in butceler:
        rs = []
        for i in range(Q):
            e = exact[i]
            # Bütçe kesin aramanın ziyaretinden büyükse hiç devreye girmez: sonuç kesin aramanınkidir.
            rs.append(e if Bq > e["Vc"] + e["Vi"] else kos(obs[i], Bq))
        topla(rs, str(Bq))
    return ozet, bulunan


def uretimle_ayni_mi(sysm, obs: list, n: int = 100) -> dict:
    """Kutu zarfı + düzey düzey kol, üretimdeki aramayla sorgu sorgu aynı mı (ilk n sorgu)."""
    fark = 0
    for o in obs[:n]:
        p = sysm.recognize(o, count_cost=False)
        r = arm_recognize(sysm.state, o, "box", "level", math.inf, 1, None)
        if (p.comparable() != r.comparable() or p.cost["V_concept"] != r.cost["V_concept"]
                or p.cost["V_index"] != r.cost["V_index"] or p.cost.messages != r.cost.messages
                or p.cost.hops != r.cost.hops):
            fark += 1
    return {"denetlenen": min(n, len(obs)), "fark": fark}


# ---------------------------------------------------------------------------
# HNSW (bir kavram kümesi üzerinde)
# ---------------------------------------------------------------------------
class Uzaylar:
    """Bir kavram kümesi için kurulum uzaklıkları; istenince hesaplanır."""

    def __init__(self, kk: KavramKumesi, bg):
        self.kk, self.bg = kk, bg
        self._kl = None
        self._l2 = None
        self.V = merkez_vektorleri(kk.S, bg)
        self.sure = {}

    def uzay(self, tur: str):
        if tur == "merkez":
            if self._l2 is None:
                t = time.time()
                self._l2 = l2_matrisi(self.V)
                self.sure["l2"] = time.time() - t
            return MatrisUzayi(self._l2)
        if self._kl is None:
            t = time.time()
            self._kl = kl_matrisi(self.kk.S)
            self.sure["kl"] = time.time() - t
        return MatrisUzayi(self._kl, {"kl_ileri": "dogrudan", "kl_geri": "devrik", "jeffreys": "toplam"}[tur])


def hnsw_kur(uz: Uzaylar, ayar: dict, seed: int) -> tuple:
    N = uz.kk.N
    t = time.time()
    h = HNSW(N, ayar["M"], ayar["efc"], uz.uzay(ayar["tur"]), [seed, 506], extend=ayar.get("extend", False),
             keep_pruned=ayar.get("keep", True))
    h.build(np.random.default_rng([seed, 505]).permutation(N))
    return h, time.time() - t


def hnsw_degerlendir(h: HNSW, E: np.ndarray, tam: list, kk: KavramKumesi, params, efler,
                     DQ: np.ndarray | None = None, k: int | None = None) -> tuple:
    """Doğrudan kanıtla (DQ yok) ya da merkez uzaklığı + yeniden sıralamayla (DQ ve k) arama.
    Döner: (ef → özet, ef → sorgu başına bulunan kavram dizini)."""
    known = np.array([t["known"] for t in tam])
    Q = len(E)
    T, s_min = params.T_recog, params.s_min
    ozet, bulunan = {}, {}
    for ef in efler:
        ok = np.zeros(Q, dtype=np.int64)
        riv = np.zeros(Q, dtype=np.int64)
        A = np.zeros(Q)
        B = np.zeros(Q)
        best = np.zeros(Q, dtype=np.int64)
        for q in range(Q):
            Eq = E[q]
            if DQ is None:
                W, nev, nexp = h.search(-Eq, ef)
                cand = [j for _, j in W]
                b = cand[0]
            else:
                W, nev, nexp = h.search(DQ[q], max(ef, k))
                cand = [j for _, j in W[:k]]
                nev += len(cand)                      # yeniden sıralama: aday başına bir kanıt hesabı
                b = cand[int(np.argmax(Eq[cand]))]
            A[q], B[q], best[q] = nev, nexp, b
            t = tam[q]
            if b == t["i"]:
                ok[q] = 1
                r_thr = max(T, float(Eq[b]) - s_min)
                bid = kk.ids[b]
                anc_b = kk.anc(bid)
                found = frozenset(j for j in cand if j != b and Eq[j] > r_thr and kk.ids[j] not in anc_b
                                  and bid not in kk.anc(kk.ids[j]))
                riv[q] = int(found == t["rivals"])
        ozet[str(ef)] = _satir(ok, riv, A, B, known)
        bulunan[str(ef)] = best
    return ozet, bulunan


def maskeli_l2(schema, obs: list, V: np.ndarray, bg) -> np.ndarray:
    DQ = np.empty((len(obs), len(V)), dtype=np.float32)
    for i, o in enumerate(obs):
        x, m = sorgu_vektoru(schema, o, bg)
        d = V - x[None, :]
        DQ[i] = ((d * d) * m[None, :]).sum(axis=1)
    return DQ


def ayar_adi(a: dict) -> str:
    s = f"{a['tur']}|M{a['M']}|efc{a['efc']}"
    if a.get("extend", False):
        s += "|genislet"
    if not a.get("keep", True):
        s += "|budananlar_atilir"
    return s


# ---------------------------------------------------------------------------
# Soru 2: kurulmuş graflar
# ---------------------------------------------------------------------------
def _kurulmus(N: int, seed: int, n_sorgu: int):
    w = make_world(WorldConfig(n_categories=N), seed=seed)
    cfg = Config(seed=seed).with_impl(verify_structural="off")
    t = time.time()
    s, _ = build_constructed(w, cfg, seed=seed + 1, extra_parents_frac=0.05)
    t_kur = time.time() - t
    recs = query_set(w, seed + 2, n_sorgu, novel_frac=0.1)
    obs = [s.observation(r) for r in recs]
    kk = KavramKumesi(s.state)
    E = kk.kanit_matrisi(obs)
    tam = tam_arama(kk, E, cfg.params)
    return w, cfg, s, obs, kk, E, tam, t_kur


def _tam_denetimi(s, obs, kk, E, tam, n: int = 50) -> int:
    """Toplu tam arama, ``System.exhaustive`` ile aynı mı (ilk n sorgu)? Fark sayısı döner."""
    fark = 0
    for q in range(min(n, len(obs))):
        e = s.exhaustive(obs[q])
        t = tam[q]
        if kk.ids[t["i"]] != e.best or t["known"] != (e.status != "NO_MATCH"):
            fark += 1
        elif t["known"] and {kk.ids[j] for j in t["rivals"]} != set(e.rivals):
            fark += 1
    return fark


def is_arama_nra(N: int, seed: int, asama: str, n_sorgu: int = N_SORGU, butceler=BUTCELER) -> dict:
    denetle(seed, asama)
    t0 = time.time()
    w, cfg, s, obs, kk, E, tam, t_kur = _kurulmus(N, seed, n_sorgu)
    st = s.state
    out = {"is": "arama_nra", "N": N, "seed": seed, "asama": asama, "kavram": kk.N, "dizin": len(st.indexes()),
           "sorgu": len(obs), "bilinen": int(sum(t["known"] for t in tam)), "kurulum_sn": t_kur,
           "tam_arama_fark": _tam_denetimi(s, obs, kk, E, tam), "uretimle_ayni": uretimle_ayni_mi(s, obs)}
    t = time.time()
    fenv = FunctionalEnv(st, G_SIKI)
    out["siki_zarf_kurulum_sn"] = time.time() - t
    out["dizin_bellegi"] = {"U": nra_dizin_bellegi(st), "D": nra_dizin_bellegi(st, fenv.bytes_per_record(st.schema) // 8)}
    out["kollar"] = {}
    for kol in ("U", "D"):
        t = time.time()
        oz, _ = nra_kolu(st, obs, kk, tam, kol, butceler, fenv)
        out["kollar"][kol] = oz
        out[f"sure_{kol}"] = time.time() - t
    out["sure"] = time.time() - t0
    return out


def is_arama_hnsw(N: int, seed: int, asama: str, ayarlar: list, n_sorgu: int = N_SORGU, efler=EFLER,
                  yeniden: bool = True) -> dict:
    """ayarlar: [{'tur', 'M', 'efc', 'extend', 'keep'}]. 'merkez' türündeki her dizin, yeniden=True
    ise merkez uzaklığı + yeniden sıralama türüyle de değerlendirilir."""
    denetle(seed, asama)
    t0 = time.time()
    w, cfg, s, obs, kk, E, tam, t_kur = _kurulmus(N, seed, n_sorgu)
    st = s.state
    bg = st.background.predictive(st.schema)
    uz = Uzaylar(kk, bg)
    DQ = None
    out = {"is": "arama_hnsw", "N": N, "seed": seed, "asama": asama, "kavram": kk.N, "sorgu": len(obs),
           "bilinen": int(sum(t["known"] for t in tam)), "tam_arama_fark": _tam_denetimi(s, obs, kk, E, tam),
           "nra_dizin_bellegi": nra_dizin_bellegi(st), "ayarlar": {}}
    for a in ayarlar:
        h, t_h = hnsw_kur(uz, a, seed)
        t = time.time()
        oz, _ = hnsw_degerlendir(h, E, tam, kk, cfg.params, efler)
        r = {"ayar": a, "kurulum_sn": t_h, "kurulum_uzaklik": h.n_build / kk.N, "bellek": h.bellek(PROTOTIP_SAYI),
             "ef": oz, "degerlendirme_sn": time.time() - t}
        out["ayarlar"][ayar_adi(a)] = r
        if yeniden and a["tur"] == "merkez":
            if DQ is None:
                DQ = maskeli_l2(st.schema, obs, uz.V, bg)
            for k in YENIDEN_K:
                ozk, _ = hnsw_degerlendir(h, E, tam, kk, cfg.params, efler, DQ, k)
                a2 = dict(a, tur=f"merkez+yeniden{k}")
                out["ayarlar"][ayar_adi(a2)] = {"ayar": a2, "kurulum_sn": t_h, "kurulum_uzaklik": h.n_build / kk.N,
                                                "bellek": h.bellek(PROTOTIP_SAYI), "ef": ozk}
    out["uzaklik_matrisi_sn"] = uz.sure
    out["sure"] = time.time() - t0
    return out


# ---------------------------------------------------------------------------
# Soru 1: öğrenme
# ---------------------------------------------------------------------------
def yapi_ve_puan(sysm, w, probes, pobs, truth: dict, counts: dict, eslesme: dict | None = None) -> dict:
    """Bir NRA biçimli grafın yapı ölçüleri ve ortak puanlayıcıyla doğruluğu (rapor 9.5)."""
    st = sysm.state
    mp = M.concept_majority(st, truth) if eslesme is None else eslesme
    kk = KavramKumesi(st)
    if kk.N == 0:
        return {"kavram": 0, "kok": 0, "derinlik": 0, "kavrami_olan_kategori": 0, "yinelenen_oran": 0.0,
                "kati": 0.0, "esnek": 0.0, "esiksiz": 0.0, "kati_ilk300": 0.0, "kati_gorulen30": 0.0}
    acc = dogruluk(kk, w, probes, pobs, mp, st.cfg.params, counts=counts)
    own = M.own_majority(st, truth)
    cats = len(set(own.values()))
    depth: dict = {}

    def d(cid):
        if cid not in depth:
            ps = kk.parents[cid]
            depth[cid] = 0 if not ps else 1 + max(d(p) for p in ps)
        return depth[cid]
    import sys
    sys.setrecursionlimit(max(10000, sys.getrecursionlimit()))
    out = {"kavram": kk.N, "kok": sum(1 for c in kk.ids if not kk.parents[c]),
           "derinlik": max(d(c) for c in kk.ids), "kavrami_olan_kategori": cats,
           "yinelenen_oran": 1.0 - cats / kk.N,
           "sahipsiz": sum(1 for a in st.audit.assign if a == st.entry.id)}
    out.update(acc)
    return out


def kapsama(w, truth: dict, probes: list) -> dict:
    cnt = Counter(truth.values())
    pk = Counter(p.true_category for p in probes)
    n = len(probes)
    return {"kategori": w.K, "yaprak": sum(1 for k in range(w.K) if w.is_leaf(k)),
            "gorulen": len(cnt), "gorulen_10": sum(1 for v in cnt.values() if v >= 10),
            "gorulen_30": sum(1 for v in cnt.values() if v >= 30),
            "sonda_gorulmeyen": sum(v for k, v in pk.items() if cnt[k] == 0) / n,
            "sonda_30dan_az": sum(v for k, v in pk.items() if cnt[k] < 30) / n,
            "sonda_ic": sum(v for k, v in pk.items() if not w.is_leaf(k)) / n}


def durum_yolu(asama: str, K: int, seed: int, n_enc: int) -> str:
    d = os.path.join(SONUC, klasor(asama), "state")
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, f"nra_{K}_{seed}_{n_enc}.pkl")


def is_ogrenme_nra(K: int, seed: int, n_enc: int, asama: str, n_sonda: int = N_SORGU, kaydet: bool = True) -> dict:
    """NRA'yı rapordaki kurulumla koşar; referans satırlarını da hesaplar."""
    denetle(seed, asama)
    w = make_world(WorldConfig(n_categories=K), seed=seed)
    cfg = Config(seed=seed).with_impl(verify_structural="cheap", verify_probes=2)
    sysm = System(w.schema, cfg)
    truth: dict = {}
    zones: Counter = Counter()
    Vs: list = []

    def cb(rec, r, o):
        truth[rec.observation_id] = rec.true_category
        zones[o.zone] += 1
        Vs.append(r.cost.V_total)
    tc, tw = time.process_time(), time.time()
    run_stream(sysm, Stream(w, seed, n_enc), cb)
    cpu, duvar = time.process_time() - tc, time.time() - tw
    st = sysm.state
    probes = query_set(w, seed + 7, n_sonda, novel_frac=0.0)
    pobs = gozlemler(w.schema, probes)
    counts = Counter(truth.values())
    out = {"is": "ogrenme_nra", "K": K, "seed": seed, "n_enc": n_enc, "asama": asama,
           "cpu_sn": cpu, "duvar_sn": duvar, "cpu_sn_1000": 1000.0 * cpu / n_enc,
           "bolgeler": dict(zones), "ziyaret_ort": float(np.mean(Vs)),
           "yapi": M.structure_report(st), "dcr": M.dcr(st, truth),
           "bellek": nra_ogrenme_bellegi(st), "bellek_raporu": {k: v for k, v in M.memory_report(st).items() if k != "loss"},
           "maliyet": {"tanima": dict(sysm.cost_recognition), "ogrenme": dict(sysm.cost_learning),
                       "pekistirme": dict(sysm.cost_consolidation)}}
    out["puan"] = yapi_ve_puan(sysm, w, probes, pobs, truth, counts)
    mp = M.concept_majority(st, truth)
    out["yanlis_mevcut"] = M.wrong_existing(sysm, w, truth, mp)
    # Hızlı puanlayıcı, nra.metrics.true_accuracy ile aynı mı (ilk 300 sonda; rapordaki sonda kümesi)?
    ref = M.true_accuracy(sysm, w, probes[:300], mp)
    out["rapor_tanimi_ilk300"] = ref
    out["puanlayici_ayni"] = bool(abs(ref["acc_exhaustive_strict"] - out["puan"]["kati_ilk300"]) < 1e-12
                                  and abs(ref["acc_best_strict"] - out["puan"]["kati_ilk300"]) < 1e-12)
    # Referans satırları
    recs, rows, truth2 = akis_verisi(w, seed, n_enc)
    assert truth2 == truth
    out["kapsama"] = kapsama(w, truth, probes)
    cfg_r = Config(seed=seed).with_impl(verify_structural="off")
    s_ref, a2c = etiketli_referans(w, cfg_r, recs, rows)
    out["etiketli_kimlik"] = yapi_ve_puan(s_ref, w, probes, pobs, truth, counts, {cid: k for k, cid in a2c.items()})
    out["etiketli_cogunluk"] = yapi_ve_puan(s_ref, w, probes, pobs, truth, counts)
    if kaydet:
        with open(durum_yolu(asama, K, seed, n_enc), "wb") as f:
            pickle.dump(sysm, f, protocol=pickle.HIGHEST_PROTOCOL)
    return out


def cobweb_ogren(sch, recs, rows, ayar: dict) -> tuple:
    tree = Cobweb(sch, acuity=ayar["acuity"], cutoff=ayar["cutoff"], acu_mode=ayar.get("acu_mode", "karesel"),
                  cut_mode=ayar.get("cut_mode", "dur"), bolen=ayar.get("bolen", "boyut"))
    tc = time.process_time()
    for r in recs:
        xq, m = rows[r.observation_id]
        tree.insert(r.observation_id, xq.astype(np.float64), m, r.true_category)
    return tree, time.process_time() - tc


def cobweb_ayar_adi(a: dict) -> str:
    s = f"acuity{a['acuity']}|cutoff{a['cutoff']}"
    for k in ("acu_mode", "cut_mode", "bolen"):
        if k in a and a[k] not in ("karesel", "dur", "boyut"):
            s += f"|{a[k]}"
    return s


def cobweb_yerel(tree, sch, probes, counts: dict) -> dict:
    """COBWEB'in kendi sınıflandırması: ağaçtan yukarıdan aşağı inilir; ulaşılan düğümün çoğunluk
    kategorisi tahmindir."""
    n0 = tree.n_ecg
    ok, per = 0, []
    for p in probes:
        m = np.asarray(p.known_mask, dtype=bool)
        d = tree.categorize(sch.quantize(p.features, m).astype(np.float64), m)
        hit = int(bool(d.cats) and d.cats.most_common(1)[0][0] == p.true_category)
        ok += hit
        per.append(hit)
    g30 = [h for h, p in zip(per, probes) if counts.get(p.true_category, 0) >= 30]
    return {"kati": ok / len(probes), "kati_ilk300": float(np.mean(per[:300])),
            "kati_gorulen30": float(np.mean(g30)) if g30 else 0.0,
            "skor_hesabi": (tree.n_ecg - n0) / len(probes)}


def cobweb_olc(tree, cpu: float, w, cfg, rows, truth, probes, pobs, counts, n_enc: int, hedef_n: int,
               bellek_siniri: float, yollar=("kalabalik", "kesit")) -> dict:
    """Bir COBWEB ağacının ölçüleri: K2 (ağacın tamamı; bellek sınırını aşarsa sınıra indirilir),
    K1 (NRA'nın kavram sayısına indirilmiş), kendi sınıflandırması."""
    sch = w.schema
    out = {"cpu_sn": cpu, "cpu_sn_1000": 1000.0 * cpu / n_enc, "skor_hesabi_karsilasma": tree.n_ecg / n_enc,
           "agac": tree.ozet(), "bellek": tree.bellek(), "dcr": cw_dcr(tree.births), "islemler": dict(tree.ops),
           "hedef_n": hedef_n, "bellek_siniri": bellek_siniri}
    out["bellek_asimi"] = bool(tree.bellek() > bellek_siniri)
    out["yerel"] = cobweb_yerel(tree, sch, probes, counts)
    keep2 = bellege_sigdir(tree, bellek_siniri)
    s2, _ = agactan_sistem(tree, sch, cfg, rows, keep2, yonlendirme=False)
    out["K2"] = yapi_ve_puan(s2, w, probes, pobs, truth, counts)
    out["K2"]["indirildi"] = keep2 is not None
    out["K1"] = {}
    for yol in yollar:
        if tree.ozet()["dugum"] <= hedef_n:
            keep = None
        else:
            keep = en_kalabalik(tree, hedef_n) if yol == "kalabalik" else kesit(tree, hedef_n)
        s1, _ = agactan_sistem(tree, sch, cfg, rows, keep, yonlendirme=False)
        out["K1"][yol] = yapi_ve_puan(s1, w, probes, pobs, truth, counts)
    return out


def is_ogrenme_cobweb(K: int, seed: int, n_enc: int, asama: str, ayarlar: list, hedef_n: int,
                      bellek_siniri: float, n_sonda: int = N_SORGU) -> dict:
    """ayarlar: [{'acuity', 'cutoff', 'acu_mode', 'cut_mode', 'bolen'}]. hedef_n: aynı dünyada NRA'nın
    kavram sayısı; bellek_siniri: aynı dünyada NRA'nın öğrenme belleği (saklanan sayı)."""
    denetle(seed, asama)
    w = make_world(WorldConfig(n_categories=K), seed=seed)
    cfg = Config(seed=seed).with_impl(verify_structural="off")
    recs, rows, truth = akis_verisi(w, seed, n_enc)
    probes = query_set(w, seed + 7, n_sonda, novel_frac=0.0)
    pobs = gozlemler(w.schema, probes)
    counts = Counter(truth.values())
    out = {"is": "ogrenme_cobweb", "K": K, "seed": seed, "n_enc": n_enc, "asama": asama, "ayarlar": {}}
    for a in ayarlar:
        tree, cpu = cobweb_ogren(w.schema, recs, rows, a)
        r = cobweb_olc(tree, cpu, w, cfg, rows, truth, probes, pobs, counts, n_enc, hedef_n, bellek_siniri)
        r["ayar"] = a
        out["ayarlar"][cobweb_ayar_adi(a)] = r
    return out


# ---------------------------------------------------------------------------
# Soru 3: birleşim (hiyerarşi × arama)
# ---------------------------------------------------------------------------
def _hnsw_ayari_coz(ayar: dict) -> tuple:
    """'merkez+yeniden20' → ('merkez' kurulum ayarı, 20); öteki türlerde (ayar, None)."""
    tur = ayar["tur"]
    if "+yeniden" in tur:
        taban, k = tur.split("+yeniden")
        return dict(ayar, tur=taban), int(k)
    return ayar, None


def kume_olc(sysm, w, truth, probes, pobs, qobs, counts, hnsw_ayar: dict, seed: int,
             butceler=BUTCELER, efler=EFLER, denetle_n: int = 30) -> dict:
    """Bir kavram kümesinde üç arama: NRA-Ü, NRA-D ve HNSW. Maliyet ve Recall@1 arama sorgularında
    (seed + 8; %10 gürültü), uçtan uca doğruluk sondalarda (seed + 7) ölçülür."""
    st = sysm.state
    params = st.cfg.params
    kk = KavramKumesi(st)
    mp = M.concept_majority(st, truth)
    Eq, Ep = kk.kanit_matrisi(qobs), kk.kanit_matrisi(pobs)
    tam_q, tam_p = tam_arama(kk, Eq, params), tam_arama(kk, Ep, params)
    out = {"kavram": kk.N, "dizin": len(st.indexes()), "bilinen_sorgu": int(sum(t["known"] for t in tam_q)),
           "tam_arama": dogruluk(kk, w, probes, pobs, mp, params, E=Ep, counts=counts)}
    fark = 0
    for o in qobs[:denetle_n]:
        fark += int(not equivalent(sysm.recognize(o, count_cost=False), sysm.exhaustive(o)))
    out["nra_kesin_arama_tam_aramadan_farkli"] = fark
    fenv = FunctionalEnv(st, G_SIKI)
    out["dizin_bellegi"] = {"U": nra_dizin_bellegi(st), "D": nra_dizin_bellegi(st, fenv.bytes_per_record(st.schema) // 8)}

    def ekle(oz_q, oz_p, bul_p):
        for c in oz_q:
            oz_q[c]["kati"] = dogruluk(kk, w, probes, pobs, mp, params, E=Ep, found=bul_p[c].tolist())["kati"]
            oz_q[c]["A_sonda"], oz_q[c]["B_sonda"] = oz_p[c]["A"], oz_p[c]["B"]
        return oz_q

    for kol in ("U", "D"):
        oz_q, _ = nra_kolu(st, qobs, kk, tam_q, kol, butceler, fenv)
        oz_p, bul_p = nra_kolu(st, pobs, kk, tam_p, kol, butceler, fenv)
        out["nra_" + kol] = ekle(oz_q, oz_p, bul_p)
    bg = st.background.predictive(st.schema)
    uz = Uzaylar(kk, bg)
    kur, k = _hnsw_ayari_coz(hnsw_ayar)
    h, t_h = hnsw_kur(uz, kur, seed)
    DQq = DQp = None
    if k is not None:
        DQq, DQp = maskeli_l2(st.schema, qobs, uz.V, bg), maskeli_l2(st.schema, pobs, uz.V, bg)
    oz_q, _ = hnsw_degerlendir(h, Eq, tam_q, kk, params, efler, DQq, k)
    oz_p, bul_p = hnsw_degerlendir(h, Ep, tam_p, kk, params, efler, DQp, k)
    out["hnsw"] = ekle(oz_q, oz_p, bul_p)
    out["hnsw_bilgi"] = {"kurulum_sn": t_h, "kurulum_uzaklik": h.n_build / max(kk.N, 1), "bellek": h.bellek(PROTOTIP_SAYI)}
    return out


def is_birlesim(K: int, seed: int, n_enc: int, asama: str, secim: dict, n_sorgu: int = N_SORGU) -> dict:
    """secim: {'hnsw': {'ayar': ...}, 'cobweb': {'K1': {'ayar': ..., 'yol': ...}, 'K2': {'ayar': ...}}}.
    NRA'nın durumu ``is_ogrenme_nra``'nın kaydettiği dosyadan okunur."""
    denetle(seed, asama)
    t0 = time.time()
    w = make_world(WorldConfig(n_categories=K), seed=seed)
    sch = w.schema
    cfg = Config(seed=seed).with_impl(verify_structural="off")
    recs, rows, truth = akis_verisi(w, seed, n_enc)
    probes = query_set(w, seed + 7, n_sorgu, novel_frac=0.0)
    queries = query_set(w, seed + 8, n_sorgu, novel_frac=0.1)
    pobs, qobs = gozlemler(sch, probes), gozlemler(sch, queries)
    counts = Counter(truth.values())
    with open(durum_yolu(asama, K, seed, n_enc), "rb") as f:
        s_nra = pickle.load(f)
    hedef_n = s_nra.n_concepts()
    bellek_siniri = nra_ogrenme_bellegi(s_nra.state)["toplam"]
    hn = secim["hnsw"]["ayar"]
    out = {"is": "birlesim", "K": K, "seed": seed, "n_enc": n_enc, "asama": asama, "hedef_n": hedef_n,
           "bellek_siniri": bellek_siniri, "kumeler": {}, "cobweb": {}}
    out["kumeler"]["nra"] = kume_olc(s_nra, w, truth, probes, pobs, qobs, counts, hn, seed)
    a2, a1 = secim["cobweb"]["K2"]["ayar"], secim["cobweb"]["K1"]["ayar"]
    yol = secim["cobweb"]["K1"]["yol"]
    tree2, cpu2 = cobweb_ogren(sch, recs, rows, a2)
    out["cobweb"]["K2"] = cobweb_olc(tree2, cpu2, w, cfg, rows, truth, probes, pobs, counts, n_enc, hedef_n, bellek_siniri)
    if a1 == a2:
        tree1, cpu1 = tree2, cpu2
    else:
        tree1, cpu1 = cobweb_ogren(sch, recs, rows, a1)
    out["cobweb"]["K1"] = cobweb_olc(tree1, cpu1, w, cfg, rows, truth, probes, pobs, counts, n_enc, hedef_n, bellek_siniri)
    s2, _ = agactan_sistem(tree2, sch, cfg, rows, bellege_sigdir(tree2, bellek_siniri), yonlendirme=True)
    out["kumeler"]["cw_k2"] = kume_olc(s2, w, truth, probes, pobs, qobs, counts, hn, seed)
    if tree1.ozet()["dugum"] <= hedef_n:
        keep1 = None
    else:
        keep1 = en_kalabalik(tree1, hedef_n) if yol == "kalabalik" else kesit(tree1, hedef_n)
    s1, _ = agactan_sistem(tree1, sch, cfg, rows, keep1, yonlendirme=True)
    out["kumeler"]["cw_k1"] = kume_olc(s1, w, truth, probes, pobs, qobs, counts, hn, seed)
    out["sure"] = time.time() - t0
    return out
