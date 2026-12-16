"""Yürütücünün devamı: ön seçim, birleşim, dondurma ve sınama adımları (PROTOKOL 7, 8.3–8.5).

    python -m comparison.run on-sec
    python -m comparison.run birlesim gelistirme <K> <n_enc>
    python -m comparison.run dondur
    python -m comparison.run sinama-hnsw
    python -m comparison.run birlesim sinama <K> <n_enc>
    python -m comparison.run cobweb-ek sinama <K> <n_enc>
"""
from __future__ import annotations

import glob
import os
import time

import numpy as np

from . import SONUC, jobs, klasor, selection
from .jobs import BUTCELER, EFLER
from .summary import ozet

ON_SECIM = os.path.join(SONUC, "development", "pre_choice.json")
DONMUS = os.path.join(SONUC, "frozen_choices.json")
DUNYALAR = ((100, 10000), (1000, 40000))


def on_sec() -> dict:
    """Arama ve öğrenme geliştirme koşularından seçimler (birleşimin çalışma noktaları hariç)."""
    from .run import yaz
    s = {"zaman": time.strftime("%Y-%m-%d %H:%M:%S"),
         "hnsw": selection.hnsw_sec("gelistirme"),
         "hnsw_B": selection.hnsw_sec_B("gelistirme"),          # Ek C-20: düğüm açma birimi için ikinci ayar
         "nra_noktalari": selection.nra_noktalari("gelistirme"),
         "cobweb": selection.cobweb_sec("gelistirme", 100)}
    ek = os.path.join(SONUC, "development", "learning")
    n_ek = len(glob.glob(os.path.join(ek, "cobweb1_1000_*.json")))
    s["cobweb_ek_1000_dosya"] = n_ek
    if n_ek >= 32:                                                       # ızgaranın tamamı bittiyse (4 tohum × 8 parça)
        s["cobweb_ek_1000"] = selection.cobweb_sec("gelistirme", 1000)       # işaretli ek satır (eşit koşul değil)
        s["gelistirme_gunlugu_cobweb_1000"] = selection.cobweb_sirala("gelistirme", 1000)["satirlar"]
    # Geliştirme günlüğü: denenen bütün ayarların geliştirme ortalamaları (seçilmeyenler dahil).
    s["gelistirme_gunlugu_hnsw"] = selection.hnsw_sirala("gelistirme")
    s["gelistirme_gunlugu_cobweb_100"] = selection.cobweb_sirala("gelistirme", 100)["satirlar"]
    yaz(ON_SECIM, s)
    return s


def birlesim(asama: str, K: int, n_enc: int, workers: int) -> None:
    from .run import oku, paralel, tohumlar
    s = oku(DONMUS if asama != "gelistirme" else ON_SECIM)
    sec = {"hnsw": {"ayar": s["hnsw"]["ayar"]},
           "cobweb": {"K1": {"ayar": s["cobweb"]["K1"]["ayar"], "yol": s["cobweb"]["K1"]["yol"]},
                      "K2": {"ayar": s["cobweb"]["K2"]["ayar"]}}}
    g = [(f"merge_{K}_{sd}", jobs.is_birlesim, (K, sd, n_enc, asama, sec)) for sd in tohumlar(asama)]
    paralel(g, os.path.join(SONUC, klasor(asama), "merge"), workers)


def birlesim_noktalari() -> dict:
    """Soru 3'ün çalışma noktaları: geliştirme tohumlarının öğrenilmiş kümelerinde, ortalama Recall@1'i
    0,95'e ulaştıran en küçük bütçe (NRA) ve ef (HNSW)."""
    from .run import oku
    out: dict = {}
    for K, _ in DUNYALAR:
        rs = [oku(p) for p in sorted(glob.glob(os.path.join(SONUC, "development", "merge", f"merge_{K}_*.json")))]
        if not rs:
            continue
        for r in rs:
            if "hata" in r:
                raise RuntimeError(r["hata"])
        out[str(K)] = {}
        for kume in ("nra", "cw_k2", "cw_k1"):
            e = {}
            for kol in ("nra_U", "nra_D"):
                e[kol] = selection.calisma_noktasi([r["kumeler"][kume][kol] for r in rs], 0.95, BUTCELER) or "kesin"
            ef = selection.calisma_noktasi([r["kumeler"][kume]["hnsw"] for r in rs], 0.95, EFLER)
            e["hnsw"] = ef or str(EFLER[-1])
            e["hnsw_ulasti"] = ef is not None
            out[str(K)][kume] = e
    return out


def dondur() -> None:
    from .run import oku, yaz
    if os.path.exists(DONMUS):
        raise RuntimeError("frozen_choices.json zaten var; dondurulmuş seçimler değiştirilemez")
    s = oku(ON_SECIM)
    s["birlesim_noktalari"] = birlesim_noktalari()
    s["donduruldu"] = time.strftime("%Y-%m-%d %H:%M:%S")
    s["ozet"] = ozet()
    bas = oku(os.path.join(SONUC, "development", "summary_initial.json"))
    s["nra_gelistirme_basinda_ayni"] = bool(bas["nra_toplu"] == s["ozet"]["nra_toplu"])
    yaz(DONMUS, s)
    print("donduruldu:", s["donduruldu"], "| nra/ geliştirme başındakiyle aynı:", s["nra_gelistirme_basinda_ayni"])


def nra_degisti_mi() -> bool:
    from .run import oku
    return oku(DONMUS)["ozet"]["nra_toplu"] != ozet()["nra_toplu"]


def sinama_hnsw(workers: int) -> None:
    from .run import OLCEKLER, oku, paralel, tohumlar
    s = oku(DONMUS)
    kur, _ = jobs._hnsw_ayari_coz(s["hnsw"]["ayar"])
    ay = [kur]
    kur_b, _ = jobs._hnsw_ayari_coz(s["hnsw_B"]["ayar"])
    if kur_b != kur:
        ay.append(kur_b)
    yen = "+yeniden" in s["hnsw"]["ayar"]["tur"] or "+yeniden" in s["hnsw_B"]["ayar"]["tur"]
    g = [(f"hnsw_{N}_{sd}", jobs.is_arama_hnsw, (N, sd, "sinama", ay, jobs.N_SORGU, jobs.EFLER, yen))
         for N in reversed(OLCEKLER) for sd in tohumlar("sinama")]
    paralel(g, os.path.join(SONUC, "test", "search"), workers)


def cobweb_ek(asama: str, K: int, n_enc: int, workers: int) -> None:
    """İşaretli ek satır: COBWEB'in K kategorili geliştirme dünyasında ayrıca seçilmiş ayarları."""
    from .run import _nra_bilgi, oku, paralel, tohumlar
    s = oku(DONMUS)["cobweb_ek_1000"]
    ay = [s["K2"]["ayar"]] + ([s["K1"]["ayar"]] if s["K1"]["ayar"] != s["K2"]["ayar"] else [])
    g = []
    for sd in tohumlar(asama):
        n, bel = _nra_bilgi(asama, K, sd)
        g.append((f"cobweb_extra_{K}_{sd}", jobs.is_ogrenme_cobweb, (K, sd, n_enc, asama, ay, n, bel)))
    paralel(g, os.path.join(SONUC, klasor(asama), "learning"), workers)


def ana(a: list, W: int) -> None:
    if a[0] == "on-sec":
        s = on_sec()
        print("HNSW:", s["hnsw"]["ad"], s["hnsw"]["noktalar"])
        print("COBWEB K1:", s["cobweb"]["K1"]["ad"], s["cobweb"]["K1"]["yol"], "| K2:", s["cobweb"]["K2"]["ad"])
    elif a[0] == "birlesim":
        birlesim(a[1], int(a[2]), int(a[3]), W)
    elif a[0] == "dondur":
        dondur()
    elif a[0] == "sinama-hnsw":
        sinama_hnsw(W)
    elif a[0] == "cobweb-ek":
        cobweb_ek(a[1], int(a[2]), int(a[3]), W)
    else:
        raise SystemExit(f"bilinmeyen adım: {a[0]}")
