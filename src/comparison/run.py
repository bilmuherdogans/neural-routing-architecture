"""Koşu yürütücüsü (PROTOKOL 8).

    python -m comparison.run dogrula
    python -m comparison.run arama-nra    <asama>
    python -m comparison.run arama-hnsw1  gelistirme
    python -m comparison.run arama-hnsw2  gelistirme
    python -m comparison.run ogrenme-nra  <asama> <K> <n_enc>
    python -m comparison.run cobweb1      gelistirme <K> <n_enc>
    python -m comparison.run cobweb2      gelistirme <K> <n_enc>
    ...

Her iş bir JSON dosyası yazar; var olan dosya yeniden koşulmaz (kaldığı yerden sürer).
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

from . import KOK, SONUC, TUR_DOSYA, jobs, klasor
from .seeds import ASAMALAR

OLCEKLER = (100, 1000, 10000)
HNSW_TURLER = ("merkez", "kl_geri", "kl_ileri", "jeffreys")
HNSW_M = (4, 8, 16, 32)
CW_ACUITY = (0.03, 0.05, 0.1, 0.15, 0.2, 0.3)
CW_CUTOFF = (0.0, 0.003, 0.01, 0.02, 0.03, 0.05, 0.07, 0.1)


def _json(o):
    if isinstance(o, np.generic):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (set, frozenset)):
        return sorted(o)
    return str(o)


def yaz(path: str, obj) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False, default=_json)
    os.replace(tmp, path)


def oku(path: str):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def paralel(gorevler: list, klasor: str, workers: int) -> None:
    """gorevler: [(dosya adı, işlev, argümanlar)]. Başarısız iş de yazılır (hata alanıyla)."""
    os.makedirs(klasor, exist_ok=True)
    kalan = [(ad, fn, args) for ad, fn, args in gorevler if not os.path.exists(os.path.join(klasor, ad + ".json"))]
    print(f"{klasor}: {len(gorevler)} iş, {len(kalan)} koşulacak, {workers} işçi", flush=True)
    t0 = time.time()
    if not kalan:
        return
    with ProcessPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(fn, *args): ad for ad, fn, args in kalan}
        for fu in as_completed(futs):
            ad = futs[fu]
            try:
                r = fu.result()
            except Exception as e:  # başarısızlık da raporlanır
                import traceback
                r = {"hata": repr(e), "iz": traceback.format_exc()}
            yaz(os.path.join(klasor, ad + ".json"), r)
            print(f"  bitti: {ad} {'HATA ' + r['hata'] if 'hata' in r else ''} ({time.time() - t0:.0f} sn)", flush=True)


def tohumlar(asama: str) -> tuple:
    return ASAMALAR[asama]


# ---------------------------------------------------------------------------
# Düzenek doğrulaması (PROTOKOL 8.6): görülmüş tohum 2000'de saklanan sonuçların yeniden üretimi
# ---------------------------------------------------------------------------
def dogrula() -> None:
    klasor = os.path.join(SONUC, "verification")
    paralel([("nra_learning_100_2000", jobs.is_ogrenme_nra, (100, 2000, 10000, "dogrulama", 1000, False)),
             ("nra_search_1000_2000", jobs.is_arama_nra, (1000, 2000, "dogrulama", 300, ()))], klasor, 2)
    a = oku(os.path.join(klasor, "nra_learning_100_2000.json"))
    b = oku(os.path.join(klasor, "nra_search_1000_2000.json"))
    sa = oku(os.path.join(KOK, "results", "run_full", "learned_100_2000_10000.json"))
    sb = oku(os.path.join(KOK, "results", "run_full", "constructed_1000_2000.json"))
    kes = b["kollar"]["U"]["kesin"]
    satirlar = [
        ("öğrenilen kavram", a["yapi"]["concepts"], sa["structure"]["concepts"]),
        ("doğum", a["dcr"]["births"], sa["dcr"]["births"]),
        ("DCR", a["dcr"]["DCR"], sa["dcr"]["DCR"]),
        ("kavramı olan kategori", a["dcr"]["categories_with_concept"], sa["dcr"]["categories_with_concept"]),
        ("doğruluk (b, katı), ilk 300 sonda", a["rapor_tanimi_ilk300"]["acc_best_strict"], sa["accuracy"]["acc_best_strict"]),
        ("doğruluk (esnek), ilk 300 sonda", a["rapor_tanimi_ilk300"]["acc_reported_lenient"], sa["accuracy"]["acc_reported_lenient"]),
        ("hızlı puanlayıcı (katı, ilk 300)", a["puan"]["kati_ilk300"], sa["accuracy"]["acc_best_strict"]),
        ("bölgeler", a["bolgeler"], sa["zones"]),
        ("havuz kaydı", a["bellek_raporu"]["pool_items"], sa["memory"]["pool_items"]),
        ("yanlış mevcut oranı", a["yanlis_mevcut"]["rate"], sa["wrong_existing"]["rate"]),
        ("kurulmuş 1.000: ziyaret (V_toplam)", kes["B"], sb["exact"]["V_total"]["mean"]),
        ("kurulmuş 1.000: mesaj", kes["mesaj"], sb["exact"]["messages"]["mean"]),
        ("kurulmuş 1.000: atlama", kes["atlama"], sb["exact"]["hops"]["mean"]),
        ("kurulmuş 1.000: tanınan sorgu payı", b["bilinen"] / b["sorgu"], sb["exact"]["recognized_frac"]),
    ]
    out = []
    for ad, yeni, eski in satirlar:
        ayni = (abs(yeni - eski) < 1e-9) if isinstance(yeni, (int, float)) and isinstance(eski, (int, float)) else (yeni == eski)
        out.append({"olcu": ad, "bu_duzenek": yeni, "saklanan": eski, "ayni": bool(ayni)})
        print(f"{'AYNI ' if ayni else 'FARKLI'} {ad}: {yeni} | saklanan {eski}")
    out.append({"olcu": "toplu tam arama ile System.exhaustive farkı", "bu_duzenek": b["tam_arama_fark"], "saklanan": 0,
                "ayni": b["tam_arama_fark"] == 0})
    out.append({"olcu": "kutu + düzey düzey kol ile üretimdeki arama farkı", "bu_duzenek": b["uretimle_ayni"]["fark"],
                "saklanan": 0, "ayni": b["uretimle_ayni"]["fark"] == 0})
    yaz(os.path.join(klasor, "harness_verification.json"), out)
    print("HEPSİ AYNI" if all(r["ayni"] for r in out) else "FARK VAR")


# ---------------------------------------------------------------------------
# Soru 2
# ---------------------------------------------------------------------------
def arama_nra(asama: str, workers: int) -> None:
    g = [(f"nra_{N}_{s}", jobs.is_arama_nra, (N, s, asama)) for N in reversed(OLCEKLER) for s in tohumlar(asama)]
    paralel(g, os.path.join(SONUC, klasor(asama), "search"), workers)


def arama_hnsw1(asama: str, workers: int) -> None:
    """1. tur: tür × M; efConstruction = 200, genişletme yok, budananlar tutulur."""
    g = []
    for N in reversed(OLCEKLER):
        for s in tohumlar(asama):
            for tur in HNSW_TURLER:
                ay = [{"tur": tur, "M": M, "efc": 200, "extend": False, "keep": True} for M in HNSW_M]
                g.append((f"hnsw1_{N}_{s}_{TUR_DOSYA[tur]}", jobs.is_arama_hnsw, (N, s, asama, ay)))
    paralel(g, os.path.join(SONUC, klasor(asama), "search"), workers)


def arama_hnsw2(asama: str, workers: int) -> None:
    """2. tur: 1. turun en iyi üç (tür, M) çifti için öteki üç değişken tek tek değiştirilir."""
    from .selection import hnsw_en_iyiler
    en_iyi = hnsw_en_iyiler(asama, 3, tur1=True)
    yaz(os.path.join(SONUC, klasor(asama), "hnsw_round1_best.json"), en_iyi)
    g = []
    for N in reversed(OLCEKLER):
        for s in tohumlar(asama):
            for i, e in enumerate(en_iyi):
                tur, M = e["tur_taban"], e["M"]
                ay = [{"tur": tur, "M": M, "efc": 100, "extend": False, "keep": True},
                      {"tur": tur, "M": M, "efc": 400, "extend": False, "keep": True},
                      {"tur": tur, "M": M, "efc": 200, "extend": True, "keep": True},
                      {"tur": tur, "M": M, "efc": 200, "extend": False, "keep": False}]
                # 2. turda yeniden sıralamalı tür ölçülmez: 1. turda hiçbir ayarda 0,95'e ulaşamadı ve
                # sınırı çizgenin kalitesi değil Öklid sırasının kendisidir (Ek C-21).
                g.append((f"hnsw2_{N}_{s}_{i}", jobs.is_arama_hnsw, (N, s, asama, ay, jobs.N_SORGU, jobs.EFLER, False)))
    paralel(g, os.path.join(SONUC, klasor(asama), "search"), workers)


# ---------------------------------------------------------------------------
# Soru 1
# ---------------------------------------------------------------------------
def ogrenme_nra(asama: str, K: int, n_enc: int, workers: int) -> None:
    g = [(f"nra_{K}_{s}", jobs.is_ogrenme_nra, (K, s, n_enc, asama)) for s in tohumlar(asama)]
    paralel(g, os.path.join(SONUC, klasor(asama), "learning"), workers)


def _nra_bilgi(asama: str, K: int, s: int) -> tuple:
    r = oku(os.path.join(SONUC, klasor(asama), "learning", f"nra_{K}_{s}.json"))
    return r["puan"]["kavram"], r["bellek"]["toplam"]


def cobweb1(asama: str, K: int, n_enc: int, workers: int, parca: int = 6) -> None:
    """1. tur: acuity × cutoff; karesel toplam, dur."""
    ayarlar = [{"acuity": a, "cutoff": c} for a in CW_ACUITY for c in CW_CUTOFF]
    g = []
    for s in tohumlar(asama):
        n, bel = _nra_bilgi(asama, K, s)
        for i in range(0, len(ayarlar), parca):
            g.append((f"cobweb1_{K}_{s}_{i // parca}", jobs.is_ogrenme_cobweb, (K, s, n_enc, asama, ayarlar[i:i + parca], n, bel)))
    paralel(g, os.path.join(SONUC, klasor(asama), "learning"), workers)


EK_ACUITY = (0.05, 0.1, 0.15, 0.2)
EK_CUTOFF = (0.02, 0.025, 0.03, 0.035, 0.04, 0.05)


def cobweb_ek_izgara(asama: str, K: int, n_enc: int, workers: int, parca: int = 3) -> None:
    """İşaretli ek satır için (PROTOKOL 12, madde 8; Ek C-17): COBWEB'in K kategorili geliştirme
    dünyasında ayrıca seçimi. Yalnızca 1. tur; ızgara, ağaç boyunun bellek sınırını geçtiği aralıkta
    daha ince."""
    ayarlar = [{"acuity": a, "cutoff": c} for a in EK_ACUITY for c in EK_CUTOFF]
    g = []
    for s in tohumlar(asama):
        n, bel = _nra_bilgi(asama, K, s)
        for i in range(0, len(ayarlar), parca):
            g.append((f"cobweb1_{K}_{s}_{i // parca}", jobs.is_ogrenme_cobweb, (K, s, n_enc, asama, ayarlar[i:i + parca], n, bel)))
    paralel(g, os.path.join(SONUC, klasor(asama), "learning"), workers)


def cobweb2(asama: str, K: int, n_enc: int, workers: int) -> None:
    """2. tur: K1 ve K2 için en iyi üçer ayarda biçimler tek tek değiştirilir."""
    from .selection import cobweb_en_iyiler
    en = cobweb_en_iyiler(asama, K, 3, tur1=True)
    yaz(os.path.join(SONUC, klasor(asama), f"cobweb_round1_best_{K}.json"), en)
    taban = []
    for e in en["K1"] + en["K2"]:
        a = {"acuity": e["ayar"]["acuity"], "cutoff": e["ayar"]["cutoff"]}
        if a not in taban:
            taban.append(a)
    ayarlar = []
    for a in taban:
        ayarlar += [dict(a, acu_mode="kirpma"), dict(a, cut_mode="kapat"), dict(a, bolen="gozlenen")]
    g = []
    for s in tohumlar(asama):
        n, bel = _nra_bilgi(asama, K, s)
        for i in range(0, len(ayarlar), 3):
            g.append((f"cobweb2_{K}_{s}_{i // 3}", jobs.is_ogrenme_cobweb, (K, s, n_enc, asama, ayarlar[i:i + 3], n, bel)))
    paralel(g, os.path.join(SONUC, klasor(asama), "learning"), workers)


if __name__ == "__main__":
    a = sys.argv[1:]
    W = int(os.environ.get("KARS_ISCI", "14"))
    if a[0] == "dogrula":
        dogrula()
    elif a[0] == "arama-nra":
        arama_nra(a[1], W)
    elif a[0] == "arama-hnsw1":
        arama_hnsw1(a[1], W)
    elif a[0] == "arama-hnsw2":
        arama_hnsw2(a[1], W)
    elif a[0] == "ogrenme-nra":
        ogrenme_nra(a[1], int(a[2]), int(a[3]), W)
    elif a[0] == "cobweb1":
        cobweb1(a[1], int(a[2]), int(a[3]), W)
    elif a[0] == "cobweb2":
        cobweb2(a[1], int(a[2]), int(a[3]), W)
    elif a[0] == "cobweb-ek-izgara":
        cobweb_ek_izgara(a[1], int(a[2]), int(a[3]), W)
    else:
        from . import run2
        run2.ana(a, W)
