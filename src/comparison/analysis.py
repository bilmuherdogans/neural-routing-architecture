"""Sınama sonuçlarının çözümlenmesi ve etiketlenmesi (PROTOKOL 9).

    python -m comparison.analysis            → results/comparison/test/summary.json ve summary.md

Bütün eşikler protokolde yazıldığı gibidir: doğrulukta ± 0,05; maliyet oranında 0,80 ve 1,25;
büyüme üssünde ± 0,10. Etiketler ``olcu.etiket_fark`` ve ``olcu.etiket_oran`` ile verilir.
"""
from __future__ import annotations

import glob
import json
import os

import numpy as np

from . import SONUC, klasor
from .jobs import BUTCELER, EFLER
from .metrics import etiket_fark, etiket_oran, ozet

from nra.harness import fit_alpha

ASAMA = "sinama"
DUNYALAR = ((100, 10000), (1000, 40000))
OLCEKLER = (100, 1000, 10000)


def _oku(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def _hepsi(alt: str, desen: str) -> dict:
    out = {}
    for p in sorted(glob.glob(os.path.join(SONUC, klasor(ASAMA), alt, desen))):
        r = _oku(p)
        if "hata" in r:
            raise RuntimeError(f"başarısız iş: {p}: {r['hata']}")
        out[r["seed"]] = r
    return out


def _nokta(satirlar: list, donmus: str, kontroller, hedef: float = 0.95) -> dict:
    """PROTOKOL 6.3: hüküm geliştirmede seçilen noktayla verilir; o nokta sınamada hedefin altında
    kalırsa sınama eğrisinde hedefe ulaşan en küçük nokta kullanılır. İkisi de döner."""
    def ort(c, k):
        return float(np.mean([s[c][k] for s in satirlar]))
    out = {"donmus": donmus, "donmus_recall": ort(donmus, "recall")}
    kul = donmus
    if out["donmus_recall"] < hedef:
        sira = [str(c) for c in kontroller]
        if "kesin" in satirlar[0]:
            sira.append("kesin")
        kul = next((c for c in sira if ort(c, "recall") >= hedef), None)
    out["kullanilan"] = kul
    out["ulasti"] = kul is not None
    if kul is not None:
        out["recall"] = ort(kul, "recall")
    out["en_yuksek_recall"] = max(ort(str(c), "recall") for c in kontroller)
    return out


# ---------------------------------------------------------------------------
# Soru 1
# ---------------------------------------------------------------------------
def soru1(d: dict, birlesim_alt: str = "merge") -> dict:
    out = {}
    for K, n_enc in DUNYALAR:
        nra = _hepsi("learning", f"nra_{K}_*.json")
        bir = _hepsi(birlesim_alt, f"merge_{K}_*.json")
        seeds = sorted(set(nra) & set(bir))
        if not seeds:
            continue
        yol = d["cobweb"]["K1"]["yol"]

        def col(f):
            return [f(s) for s in seeds]
        n_kati = col(lambda s: nra[s]["puan"]["kati"])
        k1 = col(lambda s: bir[s]["cobweb"]["K1"]["K1"][yol]["kati"])
        k2 = col(lambda s: bir[s]["cobweb"]["K2"]["K2"]["kati"])
        yerel = col(lambda s: bir[s]["cobweb"]["K2"]["yerel"]["kati"])
        e = {"tohumlar": seeds, "K1_yol": yol,
             "nra": {k: ozet(col(lambda s, k=k: nra[s]["puan"][k])) for k in
                     ("kati", "esnek", "esiksiz", "kati_ilk300", "kati_gorulen30", "kavram", "kok", "derinlik",
                      "kavrami_olan_kategori", "yinelenen_oran")},
             "tohum_basina": {"nra_kati": n_kati, "K1_kati": k1, "K2_kati": k2, "yerel_kati": yerel,
                              "nra_kavram": col(lambda s: nra[s]["puan"]["kavram"]),
                              "K2_kavram": col(lambda s: bir[s]["cobweb"]["K2"]["K2"]["kavram"]),
                              "etiketli_cogunluk": col(lambda s: nra[s]["etiketli_cogunluk"]["kati"]),
                              "etiketli_kimlik": col(lambda s: nra[s]["etiketli_kimlik"]["kati"])}}
        e["nra"]["dcr"] = ozet(col(lambda s: nra[s]["dcr"]["DCR"]))
        e["nra"]["bellek"] = ozet(col(lambda s: nra[s]["bellek"]["toplam"]))
        e["nra"]["cpu_sn_1000"] = ozet(col(lambda s: nra[s]["cpu_sn_1000"]))
        e["nra"]["yanlis_mevcut"] = ozet(col(lambda s: nra[s]["yanlis_mevcut"]["rate"]))
        e["nra"]["aciklanamayan_pay"] = ozet(col(lambda s: nra[s]["bolgeler"].get("unexplained", 0) / n_enc))
        for ad in ("K1", "K2"):
            def p(s, ad=ad):
                c = bir[s]["cobweb"][ad]
                return c["K1"][yol] if ad == "K1" else c["K2"]
            e[ad] = {k: ozet(col(lambda s, k=k: p(s)[k])) for k in
                     ("kati", "esnek", "esiksiz", "kati_ilk300", "kati_gorulen30", "kavram", "kok", "derinlik",
                      "kavrami_olan_kategori", "yinelenen_oran")}
            e[ad]["agac_dugum"] = ozet(col(lambda s, ad=ad: bir[s]["cobweb"][ad]["agac"]["dugum"]))
            e[ad]["agac_bellek"] = ozet(col(lambda s, ad=ad: bir[s]["cobweb"][ad]["bellek"]))
            e[ad]["bellek_asimi"] = int(sum(col(lambda s, ad=ad: bir[s]["cobweb"][ad]["bellek_asimi"])))
            e[ad]["cpu_sn_1000"] = ozet(col(lambda s, ad=ad: bir[s]["cobweb"][ad]["cpu_sn_1000"]))
            e[ad]["dcr"] = ozet(col(lambda s, ad=ad: bir[s]["cobweb"][ad]["dcr"]["DCR"]))
            e[ad]["skor_hesabi_karsilasma"] = ozet(col(lambda s, ad=ad: bir[s]["cobweb"][ad]["skor_hesabi_karsilasma"]))
            e[ad]["yerel"] = {k: ozet(col(lambda s, ad=ad, k=k: bir[s]["cobweb"][ad]["yerel"][k])) for k in
                              ("kati", "kati_gorulen30", "skor_hesabi")}
            e[ad]["ayar"] = d["cobweb"][ad]["ad"]
        for ad in ("etiketli_kimlik", "etiketli_cogunluk"):
            e[ad] = {k: ozet(col(lambda s, ad=ad, k=k: nra[s][ad][k])) for k in ("kati", "esnek", "kati_gorulen30", "kavram")}
        e["kapsama"] = {k: ozet(col(lambda s, k=k: nra[s]["kapsama"][k])) for k in
                        ("gorulen", "gorulen_30", "sonda_gorulmeyen", "sonda_30dan_az", "sonda_ic")}
        e["puanlayici_ayni"] = all(nra[s]["puanlayici_ayni"] for s in seeds)
        # --- etiketler (9.2) ---
        e["etiket"] = {"K1": etiket_fark(np.subtract(n_kati, k1).tolist(), 0.05),
                       "K2": etiket_fark(np.subtract(n_kati, k2).tolist(), 0.05)}
        a, b = e["etiket"]["K1"]["etiket"], e["etiket"]["K2"]["etiket"]
        if a == b:
            hukum = a
        elif "kararsız" in (a, b):
            hukum = f"K1: {a}; K2: {b}"
        elif "eşit" in (a, b):
            oteki, okuma = (b, "K2") if a == "eşit" else (a, "K1")
            hukum = f"{oteki} (yalnızca {okuma} okumasında; öteki okumada eşit)"
        else:
            hukum = f"ödünleşim (K1: {a}; K2: {b})"
        e["hukum"] = hukum
        fy = np.subtract(yerel, k2)
        e["yerel_eksi_ortak"] = ozet(fy.tolist())
        e["puanlayiciya_bagli"] = bool(fy.mean() >= 0.05)
        e["etiket"]["K2_yerel"] = etiket_fark(np.subtract(n_kati, yerel).tolist(), 0.05)
        # yardımcı ölçüler
        nk = np.array(col(lambda s: nra[s]["puan"]["kavrami_olan_kategori"]), dtype=float)
        ny = np.array(col(lambda s: nra[s]["puan"]["yinelenen_oran"]), dtype=float)
        e["yardimci"] = {}
        for ad in ("K1", "K2"):
            def p(s, ad=ad):
                c = bir[s]["cobweb"][ad]
                return c["K1"][yol] if ad == "K1" else c["K2"]
            ck = np.array(col(lambda s: p(s)["kavrami_olan_kategori"]), dtype=float)
            cy = np.array(col(lambda s: p(s)["yinelenen_oran"]), dtype=float)
            e["yardimci"][ad] = {"kavrami_olan_kategori_goreli": etiket_fark(((nk - ck) / nk).tolist(), 0.10),
                                 "yinelenen_oran": etiket_fark((ny - cy).tolist(), 0.05, nra_iyi_yonu=-1)}
        e["yardimci"]["K2"]["dcr"] = etiket_fark(
            np.subtract(col(lambda s: nra[s]["dcr"]["DCR"]), col(lambda s: bir[s]["cobweb"]["K2"]["dcr"]["DCR"])).tolist(),
            0.05, nra_iyi_yonu=-1)
        # "yöntem mi, veri mi" (9.2)
        R = float(np.mean(e["tohum_basina"]["etiketli_cogunluk"]))
        A = float(np.mean(n_kati))
        e["yontem_veri"] = {"R": R, "bir_eksi_R": 1.0 - R, "R_eksi_nra": R - A, "nra_referansa_yakin": bool(R - A < 0.05),
                            "nra_bolu_R": A / R if R else float("nan")}
        # işaretli ek satır: COBWEB'in bu dünyada ayrıca seçilmiş ayarı
        ek = _hepsi("learning", f"cobweb_extra_{K}_*.json")
        if ek:
            se = [s for s in seeds if s in ek]
            ad2, ad1 = d["cobweb_ek_1000"]["K2"]["ad"], d["cobweb_ek_1000"]["K1"]["ad"]
            yol1 = d["cobweb_ek_1000"]["K1"]["yol"]
            ek2 = [ek[s]["ayarlar"][ad2]["K2"]["kati"] for s in se]
            ek1 = [ek[s]["ayarlar"][ad1]["K1"][yol1]["kati"] for s in se]
            e["ek_satir"] = {"K2_ayar": ad2, "K1_ayar": ad1, "K1_yol": yol1, "K2": ozet(ek2), "K1": ozet(ek1),
                             "K2_kavram": ozet([ek[s]["ayarlar"][ad2]["K2"]["kavram"] for s in se]),
                             "K2_agac_dugum": ozet([ek[s]["ayarlar"][ad2]["agac"]["dugum"] for s in se]),
                             "K2_bellek_asimi": int(sum(ek[s]["ayarlar"][ad2]["bellek_asimi"] for s in se)),
                             "etiket_K2": etiket_fark(np.subtract([nra[s]["puan"]["kati"] for s in se], ek2).tolist(), 0.05),
                             "etiket_K1": etiket_fark(np.subtract([nra[s]["puan"]["kati"] for s in se], ek1).tolist(), 0.05)}
        # --- Bilgi alanları (rapor yazılırken eklendi; hiçbir etiketi ya da hükmü değiştirmez) ---
        # K2 ağacında kökte kalan (hiçbir kavrama girmeyen) karşılaşmalar; NRA'da giriş düğümünde kalanlar.
        kok = col(lambda s: bir[s]["cobweb"]["K2"]["K2"].get("sahipsiz", 0))
        e["K2"]["kokte_kalan"] = {"tohum_basina": kok, "karsilasma": n_enc, "kilitli_tohum": int(sum(1 for v in kok if v > 0.5 * n_enc)),
                                  "kilitli_en_az": int(min([v for v in kok if v > 0.5 * n_enc], default=0)),
                                  "kilitli_en_cok": int(max([v for v in kok if v > 0.5 * n_enc], default=0))}
        # Dondurulmuş öteki ağaç: K1 ayarıyla öğrenilen ağacın tamamı, K2 kuralıyla (bellek sınırını aşarsa sınıra indirilir).
        ot = col(lambda s: bir[s]["cobweb"]["K1"]["K2"]["kati"])
        e["oteki_agac"] = {"ayar": d["cobweb"]["K1"]["ad"], "kati": ozet(ot), "tohum_basina": ot,
                           "kavram": ozet(col(lambda s: bir[s]["cobweb"]["K1"]["K2"]["kavram"])),
                           "kavrami_olan_kategori": ozet(col(lambda s: bir[s]["cobweb"]["K1"]["K2"]["kavrami_olan_kategori"])),
                           "yinelenen_oran": ozet(col(lambda s: bir[s]["cobweb"]["K1"]["K2"]["yinelenen_oran"])),
                           "indirilen_tohum": int(sum(col(lambda s: bool(bir[s]["cobweb"]["K1"]["K2"].get("indirildi", False))))),
                           "etiket": etiket_fark(np.subtract(n_kati, ot).tolist(), 0.05)}
        # Kavram sayısının koyduğu tavan: her kavram tek bir kategoriye eşlenir, sondalar K kategoriden eşit olasılıkla çekilir.
        e["tavan_kavram_sayisi"] = ozet(col(lambda s: nra[s]["puan"]["kavram"] / K))
        out[str(K)] = e
    return out


# ---------------------------------------------------------------------------
# Soru 2
# ---------------------------------------------------------------------------
def _B_hnsw(h_ayar: dict, nra_dizin: float) -> str:
    """Birim B kuralı (PROTOKOL 4.3): komşu kopyalarıyla birlikte HNSW'nin dizin belleği karşılaştırılan
    NRA kolununkini aşmıyorsa açılan düğüm ('B'); aşıyorsa skor hesabı ('A')."""
    return "B" if h_ayar["bellek"]["kopyali_kavram_basina"] <= nra_dizin else "A"


def soru2(d: dict, hnsw_desen: str = "hnsw_{N}_*.json") -> dict:
    ad = d["hnsw"]["ad"]
    out = {"hnsw_ayar": ad, "olcek": {}}
    alfa: dict = {}
    for N in OLCEKLER:
        nra = _hepsi("search", f"nra_{N}_*.json")
        hn = _hepsi("search", hnsw_desen.format(N=N))
        seeds = sorted(set(nra) & set(hn))
        if not seeds:
            continue
        H = [hn[s]["ayarlar"][ad] if ad in hn[s]["ayarlar"] else None for s in seeds]
        if any(h is None for h in H):
            # yeniden sıralamalı türde ad, kurulum ayarının adından farklıdır
            H = [next(v for k, v in hn[s]["ayarlar"].items() if k == ad) for s in seeds]
        hsat = [h["ef"] for h in H]
        e = {"tohumlar": seeds, "kavram": N, "bilinen_pay": float(np.mean([nra[s]["bilinen"] / nra[s]["sorgu"] for s in seeds])),
             "tam_arama_fark": int(sum(nra[s]["tam_arama_fark"] + hn[s]["tam_arama_fark"] for s in seeds)),
             "uretimle_fark": int(sum(nra[s]["uretimle_ayni"]["fark"] for s in seeds))}
        hp95 = _nokta(hsat, d["hnsw"]["noktalar"][str(N)]["ef95"] or str(EFLER[-1]), EFLER, 0.95)
        hp99 = _nokta(hsat, d["hnsw"]["noktalar"][str(N)]["ef99"] or str(EFLER[-1]), EFLER, 0.99)
        e["hnsw"] = {"nokta95": hp95, "nokta99": hp99,
                     "bellek": ozet([h["bellek"]["kavram_basina"] for h in H]),
                     "bellek_kopyali": ozet([h["bellek"]["kopyali_kavram_basina"] for h in H]),
                     "kurulum_uzaklik": ozet([h["kurulum_uzaklik"] for h in H]),
                     "kurulum_sn": ozet([h["kurulum_sn"] for h in H]),
                     "uzaklik_matrisi_sn": ozet([float(sum(hn[s].get("uzaklik_matrisi_sn", {}).values())) for s in seeds]),
                     "egri": {str(c): {k: float(np.mean([s[str(c)][k] for s in hsat])) for k in ("recall", "rakip_tam", "A", "B", "A_bilinen", "B_bilinen")}
                              for c in EFLER}}
        for h, hp in (("95", hp95), ("99", hp99)):
            if hp["ulasti"]:
                c = hp["kullanilan"]
                e["hnsw"]["n" + h] = {k: ozet([s[c][k] for s in hsat]) for k in ("recall", "rakip_tam", "A", "B", "A_bilinen", "B_bilinen")}
        # Ek C-20: düğüm açma birimi için ikinci HNSW ayarı (komşu kopyaları NRA-D'nin belleğine sığan)
        adB = (d.get("hnsw_B") or {}).get("ad")
        HB = hbsat = hb95 = None
        if adB and adB != ad:
            HB = [hn[s]["ayarlar"][adB] for s in seeds]
            hbsat = [h["ef"] for h in HB]
            hb95 = _nokta(hbsat, d["hnsw_B"]["noktalar"][str(N)]["ef95"] or str(EFLER[-1]), EFLER, 0.95)
            e["hnsw_B"] = {"ayar": adB, "nokta95": hb95, "bellek": ozet([h["bellek"]["kavram_basina"] for h in HB]),
                           "bellek_kopyali": ozet([h["bellek"]["kopyali_kavram_basina"] for h in HB]),
                           "kurulum_uzaklik": ozet([h["kurulum_uzaklik"] for h in HB]),
                           "kurulum_sn": ozet([h["kurulum_sn"] for h in HB])}
            if hb95["ulasti"]:
                c = hb95["kullanilan"]
                e["hnsw_B"]["n95"] = {k: ozet([s[c][k] for s in hbsat]) for k in ("recall", "rakip_tam", "A", "B")}
        # Kurulum maliyeti (PROTOKOL 6.4: bilgi içindir, hüküm verilmez). Rapor yazılırken eklendi; hiçbir etiketi etkilemez.
        e["nra_kurulum"] = {"graf_sn": ozet([nra[s]["kurulum_sn"] for s in seeds]),
                            "siki_zarf_sn": ozet([nra[s]["siki_zarf_kurulum_sn"] for s in seeds])}
        e["nra"] = {}
        for kol in ("U", "D"):
            ksat = [nra[s]["kollar"][kol] for s in seeds]
            dizin = float(np.mean([nra[s]["dizin_bellegi"][kol]["kavram_basina"] for s in seeds]))
            np95 = _nokta(ksat, d["nra_noktalari"][str(N)][kol]["b95"], BUTCELER, 0.95)
            k = {"nokta95": np95, "dizin_bellegi": dizin,
                 "kesin": {x: ozet([s["kesin"][x] for s in ksat]) for x in
                           ("recall", "rakip_tam", "A", "B", "A_bilinen", "B_bilinen", "V_kavram", "V_dizin", "sinir_hesabi",
                            "yerel_hesap", "mesaj", "atlama", "tur")},
                 "egri": {str(c): {x: float(np.mean([s[str(c)][x] for s in ksat])) for x in ("recall", "rakip_tam", "A", "B")}
                          for c in BUTCELER}}
            c = np95["kullanilan"]
            k["n95"] = {x: ozet([s[c][x] for s in ksat]) for x in ("recall", "rakip_tam", "A", "B", "A_bilinen", "B_bilinen")}
            # --- oranlar ve etiketler (9.3) ---
            birimB = _B_hnsw(H[0], dizin)
            k["hnsw_birim_B"] = "açılan düğüm (kopya sığıyor)" if birimB == "B" else "skor hesabı (kopya sığmıyor)"
            k["etiket"] = {}
            if hp95["ulasti"]:
                ch = hp95["kullanilan"]
                rA = [s[c]["A"] / t[ch]["A"] for s, t in zip(ksat, hsat)]
                rB = [s[c]["B"] / t[ch][birimB] for s, t in zip(ksat, hsat)]
                k["etiket"]["A"] = etiket_oran(rA)
                k["etiket"]["B"] = etiket_oran(rB)
                a, b = k["etiket"]["A"]["etiket"], k["etiket"]["B"]["etiket"]
                k["hukum"] = a if a == b else f"birime bağlı (skor hesabı: {a}; düğüm açma: {b})"
                k["tohum_basina"] = {"nra_A": [s[c]["A"] for s in ksat], "nra_B": [s[c]["B"] for s in ksat],
                                     "hnsw_A": [t[ch]["A"] for t in hsat], "hnsw_B": [t[ch][birimB] for t in hsat]}
            else:
                k["hukum"] = "HNSW bu ölçekte hedef doğruluğa ulaşmadı: NRA daha iyi"
            if hp99["ulasti"]:
                ch = hp99["kullanilan"]
                k["etiket"]["kesin_A"] = etiket_oran([s["kesin"]["A"] / t[ch]["A"] for s, t in zip(ksat, hsat)])
                k["etiket"]["kesin_B"] = etiket_oran([s["kesin"]["B"] / t[ch][birimB] for s, t in zip(ksat, hsat)])
            if hb95 is not None and hb95["ulasti"]:
                bB = _B_hnsw(HB[0], dizin)
                chb = hb95["kullanilan"]
                k["ikinci_ayar"] = {"hnsw_birim_B": "açılan düğüm (kopya sığıyor)" if bB == "B" else "skor hesabı (kopya sığmıyor)",
                                    "A": etiket_oran([s[c]["A"] / t[chb]["A"] for s, t in zip(ksat, hbsat)]),
                                    "B": etiket_oran([s[c]["B"] / t[chb][bB] for s, t in zip(ksat, hbsat)])}
                for s_i, sd in enumerate(seeds):
                    alfa.setdefault(("hnsw2", kol, "B", "n95"), {}).setdefault(sd, {})[N] = hbsat[s_i][chb][bB]
                    alfa.setdefault(("hnsw2", "-", "A", "n95"), {}).setdefault(sd, {})[N] = hbsat[s_i][chb]["A"]
            e["nra"][kol] = k
            for s_i, sd in enumerate(seeds):
                alfa.setdefault(("nra", kol, "A", "n95"), {}).setdefault(sd, {})[N] = ksat[s_i][c]["A"]
                alfa.setdefault(("nra", kol, "B", "n95"), {}).setdefault(sd, {})[N] = ksat[s_i][c]["B"]
                alfa.setdefault(("nra", kol, "A", "kesin"), {}).setdefault(sd, {})[N] = ksat[s_i]["kesin"]["A"]
                alfa.setdefault(("nra", kol, "B", "kesin"), {}).setdefault(sd, {})[N] = ksat[s_i]["kesin"]["B"]
                if hp95["ulasti"]:
                    alfa.setdefault(("hnsw", kol, "B", "n95"), {}).setdefault(sd, {})[N] = hsat[s_i][hp95["kullanilan"]][birimB]
                if hp99["ulasti"]:
                    alfa.setdefault(("hnsw", kol, "B", "n99"), {}).setdefault(sd, {})[N] = hsat[s_i][hp99["kullanilan"]][birimB]
        for h, hp in (("n95", hp95), ("n99", hp99)):
            if hp["ulasti"]:
                for s_i, sd in enumerate(seeds):
                    alfa.setdefault(("hnsw", "-", "A", h), {}).setdefault(sd, {})[N] = hsat[s_i][hp["kullanilan"]]["A"]
                    alfa.setdefault(("hnsw", "-", "acilan", h), {}).setdefault(sd, {})[N] = hsat[s_i][hp["kullanilan"]]["B"]
        out["olcek"][str(N)] = e
    # --- büyüme üsleri (tohum başına log–log uydurma) ---
    us = {}
    for key, per in alfa.items():
        vals = {sd: fit_alpha(sorted(v), [v[n] for n in sorted(v)])[0] for sd, v in per.items() if len(v) == len(OLCEKLER)}
        if vals:
            us["|".join(key)] = {"tohum_basina": vals, **ozet(list(vals.values()))}
    out["us"] = us
    out["us_etiket"] = {}
    for kol in ("U", "D"):
        for birim in ("A", "B"):
            for nokta in ("n95", "kesin"):
                # 0,95 noktaları birbiriyle; NRA'nın kesin rejimi HNSW'nin 0,99 noktasıyla karşılaştırılır.
                hn_ = "n95" if nokta == "n95" else "n99"
                a = us.get(f"nra|{kol}|{birim}|{nokta}")
                h = us.get(f"hnsw|-|A|{hn_}") if birim == "A" else us.get(f"hnsw|{kol}|B|{hn_}")
                if a and h:
                    sd = sorted(set(a["tohum_basina"]) & set(h["tohum_basina"]))
                    dd = [a["tohum_basina"][s] - h["tohum_basina"][s] for s in sd]
                    out["us_etiket"][f"{kol}|{birim}|{nokta}"] = etiket_fark(dd, 0.10, nra_iyi_yonu=-1)
                # ikinci HNSW ayarı (Ek C-20), yalnızca 0,95 noktaları
                h2 = us.get("hnsw2|-|A|n95") if birim == "A" else us.get(f"hnsw2|{kol}|B|n95")
                if nokta == "n95" and a and h2:
                    sd = sorted(set(a["tohum_basina"]) & set(h2["tohum_basina"]))
                    dd = [a["tohum_basina"][s] - h2["tohum_basina"][s] for s in sd]
                    out.setdefault("us_etiket_ikinci", {})[f"{kol}|{birim}"] = etiket_fark(dd, 0.10, nra_iyi_yonu=-1)
    return out


# ---------------------------------------------------------------------------
# Soru 3
# ---------------------------------------------------------------------------
def soru3(d: dict, birlesim_alt: str = "merge") -> dict:
    out = {}
    for K, _ in DUNYALAR:
        bir = _hepsi(birlesim_alt, f"merge_{K}_*.json")
        nra = _hepsi("learning", f"nra_{K}_*.json")
        seeds = sorted(bir)
        if not seeds:
            continue
        nok = d["birlesim_noktalari"][str(K)]
        e = {"tohumlar": seeds, "hucre": {}, "nra_tam_farki": int(sum(bir[s]["kumeler"][k]["nra_kesin_arama_tam_aramadan_farkli"]
                                                                  for s in seeds for k in ("nra", "cw_k2", "cw_k1")))}
        tb: dict = {}
        for kume in ("nra", "cw_k2", "cw_k1"):
            e["hucre"][kume] = {"kavram": ozet([bir[s]["kumeler"][kume]["kavram"] for s in seeds]),
                                "tam_arama_kati": ozet([bir[s]["kumeler"][kume]["tam_arama"]["kati"] for s in seeds])}
            for arm, kontroller in (("nra_U", BUTCELER), ("nra_D", BUTCELER), ("hnsw", EFLER)):
                sat = [bir[s]["kumeler"][kume][arm] for s in seeds]
                np_ = _nokta(sat, nok[kume][arm], kontroller, 0.95)
                c = np_["kullanilan"]
                h = {"nokta95": np_}
                if c is not None:
                    h["n95"] = {x: ozet([t[c][x] for t in sat]) for x in ("recall", "A", "B", "kati", "A_sonda", "B_sonda")}
                    tb[(kume, arm)] = {x: [t[c][x] for t in sat] for x in ("A", "B", "kati")}
                if arm != "hnsw":
                    h["kesin"] = {x: ozet([t["kesin"][x] for t in sat]) for x in ("recall", "A", "B", "kati")}
                    kol = arm[-1]
                    h["dizin_bellegi"] = ozet([bir[s]["kumeler"][kume]["dizin_bellegi"][kol]["kavram_basina"] for s in seeds])
                else:
                    h["bellek"] = ozet([bir[s]["kumeler"][kume]["hnsw_bilgi"]["bellek"]["kavram_basina"] for s in seeds])
                    h["bellek_kopyali"] = ozet([bir[s]["kumeler"][kume]["hnsw_bilgi"]["bellek"]["kopyali_kavram_basina"] for s in seeds])
                e["hucre"][kume][arm] = h
        e["cobweb_yerel"] = {k: ozet([bir[s]["cobweb"]["K2"]["yerel"][k] for s in seeds]) for k in ("kati", "skor_hesabi")}
        # --- hüküm: köşegen (NRA ile CW+HNSW; COBWEB tarafı K2 ağacı) ---
        e["hukum"] = {}
        for kol in ("U", "D"):
            a, b = tb.get(("nra", "nra_" + kol)), tb.get(("cw_k2", "hnsw"))
            if a is None or b is None:
                e["hukum"][kol] = {"hukum": "çalışma noktası yok"}
                continue
            dogr = etiket_fark(np.subtract(a["kati"], b["kati"]).tolist(), 0.05)
            mal = etiket_oran(np.divide(a["A"], b["A"]).tolist())
            x, y = dogr["etiket"], mal["etiket"]
            iyi, kotu = "NRA daha iyi", "NRA daha kötü"
            if iyi in (x, y) and kotu in (x, y):
                h = "ödünleşim"
            elif iyi in (x, y) and "kararsız" not in (x, y):
                h = "NRA birleşimden daha iyi"
            elif "kararsız" in (x, y):
                h = "kararsız"
            else:
                h = "ölçülen eksenlerde birleşim NRA'nın yaptığını en az onun kadar iyi yapıyor"
            e["hukum"][kol] = {"dogruluk": dogr, "maliyet_A": mal, "hukum": h,
                               "maliyet_B": etiket_oran(np.divide(a["B"], b["B"]).tolist())}
            # K1 ağacıyla birleşim (ikinci satır)
            b1 = tb.get(("cw_k1", "hnsw"))
            if b1 is not None:
                e["hukum"][kol]["K1_dogruluk"] = etiket_fark(np.subtract(a["kati"], b1["kati"]).tolist(), 0.05)
                e["hukum"][kol]["K1_maliyet_A"] = etiket_oran(np.divide(a["A"], b1["A"]).tolist())
        # öğrenme maliyeti ve bellek (hükme girmez)
        e["ogrenme"] = {"nra_cpu_sn_1000": ozet([nra[s]["cpu_sn_1000"] for s in seeds if s in nra]),
                        "cw_k2_cpu_sn_1000": ozet([bir[s]["cobweb"]["K2"]["cpu_sn_1000"] for s in seeds]),
                        "nra_bellek": ozet([nra[s]["bellek"]["toplam"] for s in seeds if s in nra]),
                        "cw_k2_bellek": ozet([bir[s]["cobweb"]["K2"]["bellek"] for s in seeds])}
        out[str(K)] = e
    return out


def hepsi(asama: str = "sinama", d: dict | None = None) -> dict:
    """asama='gelistirme' ve d verilerek kuru koşu yapılabilir (kodun denenmesi için; sonuç değildir)."""
    global ASAMA
    ASAMA = asama
    if d is None:
        d = _oku(os.path.join(SONUC, "frozen_choices.json"))
    return {"donmus": {"hnsw": d["hnsw"]["ad"], "hnsw_noktalar": d["hnsw"]["noktalar"], "nra_noktalari": d["nra_noktalari"],
                       "cobweb_K1": [d["cobweb"]["K1"]["ad"], d["cobweb"]["K1"]["yol"]], "cobweb_K2": d["cobweb"]["K2"]["ad"],
                       "birlesim_noktalari": d.get("birlesim_noktalari"), "donduruldu": d.get("donduruldu")},
            "soru1": soru1(d), "soru2": soru2(d), "soru3": soru3(d)}


if __name__ == "__main__":
    r = hepsi()
    p = os.path.join(SONUC, klasor(ASAMA), "summary.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(r, f, indent=1, ensure_ascii=False, default=lambda o: o.item() if isinstance(o, np.generic) else str(o))
    print("yazıldı:", p)
