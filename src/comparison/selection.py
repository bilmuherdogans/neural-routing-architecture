"""Geliştirme tohumlarında seçim kuralları (PROTOKOL 6.3, 8.3) ve dondurma (8.4).

Seçimler yalnızca ``results/comparison/development/`` altındaki sonuçlardan yapılır.
"""
from __future__ import annotations

import glob
import json
import os
import re

import numpy as np

from . import SONUC, klasor
from .jobs import BUTCELER, EFLER
from .seeds import GELISTIRME


def _oku(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def calisma_noktasi(satirlar: list, hedef: float, kontroller) -> str | None:
    """satirlar: tohum başına {kontrol: {'recall': ...}}. Tohum ortalaması Recall@1'i hedefe ulaştıran
    en küçük kontrol değeri; hiçbiri ulaşmıyorsa None."""
    for c in kontroller:
        if np.mean([s[str(c)]["recall"] for s in satirlar]) >= hedef:
            return str(c)
    return None


# ---------------------------------------------------------------------------
# HNSW
# ---------------------------------------------------------------------------
def hnsw_tablo(asama: str, desen: str = "hnsw*") -> dict:
    """{ayar adı: {'ayar': ..., N: {tohum: sonuç}}}"""
    out: dict = {}
    for p in sorted(glob.glob(os.path.join(SONUC, klasor(asama), "search", desen + ".json"))):
        r = _oku(p)
        if "hata" in r:
            raise RuntimeError(f"başarısız iş: {p}: {r['hata']}")
        for ad, a in r["ayarlar"].items():
            e = out.setdefault(ad, {"ayar": a["ayar"]})
            e.setdefault(r["N"], {})[r["seed"]] = dict(a, nra_dizin=r["nra_dizin_bellegi"]["kavram_basina"])
    return out


def hnsw_sirala(asama: str, desen: str = "hnsw*", N: int = 10000, hedef: float = 0.95) -> list:
    """Ayarları, N kavramda hedef çalışma noktasındaki skor hesabına (Birim A) göre sıralar.
    Bellek koşulu: ortalama bağlantı belleği NRA-Ü'nün dizin belleğini aşan ayar seçilemez."""
    rows = []
    for ad, e in hnsw_tablo(asama, desen).items():
        if N not in e:
            continue
        seeds = sorted(e[N])
        sat = [e[N][s]["ef"] for s in seeds]
        ef = calisma_noktasi(sat, hedef, EFLER)
        bel = float(np.mean([e[N][s]["bellek"]["kavram_basina"] for s in seeds]))
        nra_bel = float(np.mean([e[N][s]["nra_dizin"] for s in seeds]))
        en_yuksek = max(float(np.mean([s[str(c)]["recall"] for s in sat])) for c in EFLER)
        rows.append({"ad": ad, "ayar": e["ayar"], "tohum": len(seeds), "ef": ef,
                     "A": float(np.mean([s[ef]["A"] for s in sat])) if ef else None,
                     "B": float(np.mean([s[ef]["B"] for s in sat])) if ef else None,
                     "recall": float(np.mean([s[ef]["recall"] for s in sat])) if ef else None,
                     "en_yuksek_recall": en_yuksek, "bellek": bel, "nra_dizin": nra_bel,
                     "kopyali": float(np.mean([e[N][s]["bellek"]["kopyali_kavram_basina"] for s in seeds])),
                     "secilebilir": bel <= nra_bel,
                     "kurulum_uzaklik": float(np.mean([e[N][s]["kurulum_uzaklik"] for s in seeds]))})
    ulasan = sorted([r for r in rows if r["ef"]], key=lambda r: (r["A"], r["ayar"]["M"], r["ad"]))
    ulasmayan = sorted([r for r in rows if not r["ef"]], key=lambda r: (-r["en_yuksek_recall"], r["ad"]))
    return ulasan + ulasmayan


def hnsw_en_iyiler(asama: str, n: int, tur1: bool = False) -> list:
    """1. turun en iyi n (taban tür, M) çifti (2. tur için)."""
    out, seen = [], set()
    for r in hnsw_sirala(asama, "hnsw1_*" if tur1 else "hnsw*"):
        if not r["secilebilir"]:
            continue
        taban = re.sub(r"\+yeniden\d+", "", r["ayar"]["tur"])
        key = (taban, r["ayar"]["M"])
        if key in seen:
            continue
        seen.add(key)
        out.append(dict(r, tur_taban=taban, M=r["ayar"]["M"]))
        if len(out) == n:
            break
    return out


def hnsw_sec(asama: str, desen: str = "hnsw*") -> dict:
    """PROTOKOL 8.3: 10.000 kavramda 0,95 noktasındaki skor hesabı en düşük seçilebilir ayar; %2
    içindeki eşitlikte M'si küçük olan; hiçbiri 0,95'e ulaşmıyorsa en yüksek Recall@1'e ulaşan."""
    # Yalnızca bütün geliştirme tohumlarında koşulmuş ayarlar seçilebilir.
    sira = [r for r in hnsw_sirala(asama, desen) if r["secilebilir"] and r["tohum"] == len(GELISTIRME)]
    ulasan = [r for r in sira if r["ef"]]
    if ulasan:
        en = ulasan[0]["A"]
        yakin = [r for r in ulasan if r["A"] <= 1.02 * en]
        sec = min(yakin, key=lambda r: (r["ayar"]["M"], r["A"], r["ad"]))
    else:
        sec = sira[0]
    tablo = hnsw_tablo(asama, desen)[sec["ad"]]
    noktalar = {}
    for N in sorted(k for k in tablo if isinstance(k, int)):
        sat = [tablo[N][s]["ef"] for s in sorted(tablo[N])]
        noktalar[str(N)] = {"ef95": calisma_noktasi(sat, 0.95, EFLER), "ef99": calisma_noktasi(sat, 0.99, EFLER)}
    return {"ad": sec["ad"], "ayar": sec["ayar"], "gelistirme": sec, "noktalar": noktalar, "siralama": sira[:15]}


def hnsw_sec_B(asama: str, N: int = 10000, desen: str = "hnsw*") -> dict:
    """Ek C-20: düğüm açma birimi için ikinci HNSW ayarı. Komşu kopyalarıyla birlikte belleği NRA-D'nin
    dizin belleğini aşmayan ayarlar içinde, N kavramda 0,95 noktasında açılan düğüm sayısı en düşük olan."""
    ds = [_oku(p)["dizin_bellegi"]["D"]["kavram_basina"]
          for p in sorted(glob.glob(os.path.join(SONUC, klasor(asama), "search", f"nra_{N}_*.json")))]
    sinir = float(np.mean(ds))
    rows = [r for r in hnsw_sirala(asama, desen, N=N) if r["secilebilir"] and r["ef"] and r["kopyali"] <= sinir
            and r["tohum"] == len(GELISTIRME)]
    sec = min(rows, key=lambda r: (r["B"], r["ayar"]["M"], r["ad"]))
    tablo = hnsw_tablo(asama, desen)[sec["ad"]]
    noktalar = {}
    for n in sorted(k for k in tablo if isinstance(k, int)):
        sat = [tablo[n][s]["ef"] for s in sorted(tablo[n])]
        noktalar[str(n)] = {"ef95": calisma_noktasi(sat, 0.95, EFLER), "ef99": calisma_noktasi(sat, 0.99, EFLER)}
    return {"ad": sec["ad"], "ayar": sec["ayar"], "gelistirme": sec, "noktalar": noktalar, "nra_D_dizin_bellegi": sinir,
            "aday_sayisi": len(rows)}


# ---------------------------------------------------------------------------
# NRA'nın bütçeli rejimi: çalışma noktaları (ayar değil; yalnızca bütçe)
# ---------------------------------------------------------------------------
def nra_noktalari(asama: str) -> dict:
    out: dict = {}
    by: dict = {}
    for p in sorted(glob.glob(os.path.join(SONUC, klasor(asama), "search", "nra_*.json"))):
        r = _oku(p)
        if "hata" in r:
            raise RuntimeError(f"başarısız iş: {p}: {r['hata']}")
        by.setdefault(r["N"], []).append(r)
    for N, rs in sorted(by.items()):
        out[str(N)] = {}
        for kol in ("U", "D"):
            sat = [r["kollar"][kol] for r in rs]
            out[str(N)][kol] = {"b95": calisma_noktasi(sat, 0.95, BUTCELER) or "kesin",
                                "b99": calisma_noktasi(sat, 0.99, BUTCELER) or "kesin",
                                "kesin_A": float(np.mean([s["kesin"]["A"] for s in sat])),
                                "kesin_B": float(np.mean([s["kesin"]["B"] for s in sat]))}
            for h in ("b95", "b99"):
                c = out[str(N)][kol][h]
                out[str(N)][kol][h + "_gel"] = {k: float(np.mean([s[c][k] for s in sat])) for k in ("recall", "A", "B")}
    return out


# ---------------------------------------------------------------------------
# COBWEB/CLASSIT
# ---------------------------------------------------------------------------
def cobweb_tablo(asama: str, K: int, desen: str = "cobweb*") -> dict:
    out: dict = {}
    for p in sorted(glob.glob(os.path.join(SONUC, klasor(asama), "learning", f"{desen}_{K}_*.json"))):
        r = _oku(p)
        if "hata" in r:
            raise RuntimeError(f"başarısız iş: {p}: {r['hata']}")
        if r["K"] != K:
            continue          # desen, başka dünya boyunun dosyasını da yakalayabilir (ör. 100 kategori, tohum 1000)
        for ad, a in r["ayarlar"].items():
            out.setdefault(ad, {"ayar": a["ayar"], "tohum": {}})["tohum"][r["seed"]] = a
    return out


def nra_ogrenme(asama: str, K: int) -> dict:
    rs = {}
    for p in sorted(glob.glob(os.path.join(SONUC, klasor(asama), "learning", f"nra_{K}_*.json"))):
        r = _oku(p)
        if "hata" in r:
            raise RuntimeError(f"başarısız iş: {p}: {r['hata']}")
        rs[r["seed"]] = r
    return rs


def cobweb_sirala(asama: str, K: int, desen: str = "cobweb*") -> dict:
    nra = nra_ogrenme(asama, K)
    nra_bel = float(np.mean([r["bellek"]["toplam"] for r in nra.values()]))
    nra_cpu = float(np.mean([r["cpu_sn"] for r in nra.values()]))
    rows = []
    for ad, e in cobweb_tablo(asama, K, desen).items():
        t = e["tohum"]
        seeds = sorted(t)
        bel = float(np.mean([t[s]["bellek"] for s in seeds]))
        cpu = float(np.mean([t[s]["cpu_sn"] for s in seeds]))
        k1 = {yol: float(np.mean([t[s]["K1"][yol]["kati"] for s in seeds])) for yol in ("kalabalik", "kesit")}
        yol = max(k1, key=lambda y: (k1[y], y == "kalabalik"))
        rows.append({"ad": ad, "ayar": e["ayar"], "tohum": len(seeds), "bellek": bel, "cpu_sn": cpu,
                     "secilebilir": bool(bel <= nra_bel and cpu <= nra_cpu),
                     "dugum": float(np.mean([t[s]["agac"]["dugum"] for s in seeds])),
                     "K2": float(np.mean([t[s]["K2"]["kati"] for s in seeds])),
                     "K2_kavram": float(np.mean([t[s]["K2"]["kavram"] for s in seeds])),
                     "K1": k1[yol], "K1_yol": yol, "K1_ikisi": k1,
                     "yerel": float(np.mean([t[s]["yerel"]["kati"] for s in seeds])),
                     "dcr": float(np.mean([t[s]["dcr"]["DCR"] for s in seeds]))})
    return {"nra_bellek": nra_bel, "nra_cpu_sn": nra_cpu,
            "nra_kavram": float(np.mean([r["puan"]["kavram"] for r in nra.values()])),
            "nra_kati": float(np.mean([r["puan"]["kati"] for r in nra.values()])), "satirlar": rows}


def cobweb_en_iyiler(asama: str, K: int, n: int, tur1: bool = False) -> dict:
    s = cobweb_sirala(asama, K, "cobweb1" if tur1 else "cobweb*")
    ok = [r for r in s["satirlar"] if r["secilebilir"]]
    k2 = sorted(ok, key=lambda r: (-r["K2"], r["dugum"], r["ad"]))
    k1 = sorted(ok, key=lambda r: (-r["K1"], r["dugum"], r["ad"]))
    return {"K1": k1[:n], "K2": k2[:n], "nra": {k: v for k, v in s.items() if k != "satirlar"}}


def cobweb_sec(asama: str, K: int) -> dict:
    """PROTOKOL 8.3: seçilebilir ayarlar içinde K2 için ağacın tamamının, K1 için NRA'nın kavram
    sayısına indirilmiş ağacın katı doğruluğu en yüksek olan. K2'de 0,005 içindeki eşitlikte düğümü
    az olan."""
    s = cobweb_sirala(asama, K)
    s["satirlar"] = [r for r in s["satirlar"] if r["tohum"] == len(GELISTIRME)]     # eksik koşulmuş ayar seçilemez
    ok = [r for r in s["satirlar"] if r["secilebilir"]]
    if not ok:
        # Hiçbir ayar sınırlara sığmıyorsa belleği en küçük olan alınır (sınamada sınıra indirilir).
        ok = [min(s["satirlar"], key=lambda r: (r["bellek"], r["ad"]))]
    en2 = max(r["K2"] for r in ok)
    k2 = min([r for r in ok if r["K2"] >= en2 - 0.005], key=lambda r: (r["dugum"], r["ad"]))
    k1 = min(ok, key=lambda r: (-r["K1"], r["dugum"], r["ad"]))
    return {"K": K, "K1": {"ad": k1["ad"], "ayar": k1["ayar"], "yol": k1["K1_yol"], "gelistirme": k1},
            "K2": {"ad": k2["ad"], "ayar": k2["ayar"], "gelistirme": k2},
            "nra": {k: v for k, v in s.items() if k != "satirlar"},
            "seçilebilir_sayisi": len(ok), "toplam_ayar": len(s["satirlar"])}
