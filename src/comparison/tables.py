"""Çözümleme sonuçlarından (summary.json) Markdown tabloları. Sayılar doğrudan dosyadan gelir."""
from __future__ import annotations

from .jobs import BUTCELER, EFLER


def tr(x, nd: int = 3) -> str:
    """Türkçe sayı biçimi: ondalık virgül, binlik nokta."""
    if x is None:
        return "–"
    if isinstance(x, str):
        return x
    if isinstance(x, bool):
        return "evet" if x else "hayır"
    if isinstance(x, int) or (isinstance(x, float) and nd == 0):
        return f"{int(round(x)):,}".replace(",", ".")
    s = f"{x:,.{nd}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def pm(o: dict, nd: int = 3) -> str:
    return f"{tr(o['ort'], nd)} ± {tr(o['ss'], nd)}"


def ga(o: dict, nd: int = 3) -> str:
    return f"[{tr(o['alt'], nd)}; {tr(o['ust'], nd)}]"


def tablo(baslik: list, satirlar: list) -> str:
    out = ["| " + " | ".join(baslik) + " |", "|" + "---|" * len(baslik)]
    for s in satirlar:
        out.append("| " + " | ".join(str(c) for c in s) + " |")
    return "\n".join(out)


# ---------------------------------------------------------------------------
def soru1_ana(e: dict) -> str:
    def satir(ad, p, dcr=None, bellek=None, cpu=None, kavram=True):
        return [ad, pm(p["kavram"], 1) if kavram and "kavram" in p else "–", pm(p["kati"]), pm(p["esnek"]) if "esnek" in p else "–",
                pm(p["kati_gorulen30"]) if "kati_gorulen30" in p else "–",
                pm(p["kavrami_olan_kategori"], 1) if "kavrami_olan_kategori" in p else "–",
                pm(p["yinelenen_oran"], 2) if "yinelenen_oran" in p else "–",
                pm(dcr, 2) if dcr else "–", tr(bellek["ort"], 0) if bellek else "–", pm(cpu, 2) if cpu else "–"]
    n, k1, k2 = e["nra"], e["K1"], e["K2"]
    rows = [satir("**NRA**", n, n["dcr"], n["bellek"], n["cpu_sn_1000"]),
            satir("**COBWEB, K1** (eşit kavram sayısı)", k1, None, k1["agac_bellek"], k1["cpu_sn_1000"]),
            satir("**COBWEB, K2** (eşit bellek)", k2, k2["dcr"], k2["agac_bellek"], k2["cpu_sn_1000"]),
            ["COBWEB'in kendi sınıflandırması (K2 ağacı)", "–", pm(k2["yerel"]["kati"]), "–", pm(k2["yerel"]["kati_gorulen30"]),
             "–", "–", "–", "–", "–"],
            satir("Etiketli referans, kimlik eşlemesi", e["etiketli_kimlik"]),
            satir("Etiketli referans, çoğunluk eşlemesi", e["etiketli_cogunluk"])]
    return tablo(["Satır", "Kavram", "Doğruluk (b, katı)", "Doğruluk (esnek)", "En az 30 kez görülen kategorilerde", "Kavramı olan kategori",
                  "Yinelenen kavram oranı", "DCR", "Bellek (sayı)", "İşlemci sn / 1.000"], rows)


def soru1_etiket(e: dict) -> str:
    rows = []
    for ad, anahtar in (("K1: NRA − COBWEB (eşit kavram sayısı)", "K1"), ("K2: NRA − COBWEB (eşit bellek)", "K2"),
                        ("NRA − COBWEB'in kendi sınıflandırması", "K2_yerel")):
        o = e["etiket"][anahtar]
        rows.append([ad, tr(o["ort"]), ga(o), o["etiket"]])
    return tablo(["Karşılaştırma (katı doğruluk farkı)", "Ortalama fark", "%95 güven aralığı", "Etiket"], rows)


def soru1_yardimci(e: dict) -> str:
    rows = []
    for ad in ("K1", "K2"):
        y = e["yardimci"][ad]
        o = y["kavrami_olan_kategori_goreli"]
        rows.append([f"{ad}: kavramı olan kategori, (NRA − COBWEB) / NRA", tr(o["ort"]), ga(o), o["etiket"]])
        o = y["yinelenen_oran"]
        rows.append([f"{ad}: yinelenen kavram oranı, NRA − COBWEB", tr(o["ort"]), ga(o), o["etiket"]])
    o = e["yardimci"]["K2"]["dcr"]
    rows.append(["K2: DCR, NRA − COBWEB", tr(o["ort"]), ga(o), o["etiket"]])
    return tablo(["Yardımcı ölçü", "Ortalama fark", "%95 güven aralığı", "Etiket"], rows)


def soru1_tohum(e: dict) -> str:
    t = e["tohum_basina"]
    rows = [[s, tr(t["nra_kavram"][i]), tr(t["nra_kati"][i]), tr(t["K1_kati"][i]), tr(t["K2_kati"][i]), tr(t["K2_kavram"][i]),
             tr(t["yerel_kati"][i]), tr(t["etiketli_cogunluk"][i]), tr(t["etiketli_kimlik"][i])] for i, s in enumerate(e["tohumlar"])]
    return tablo(["Tohum", "NRA kavram", "NRA", "COBWEB K1", "COBWEB K2", "K2 kavram", "COBWEB kendi sınıfl.",
                  "Etiketli (çoğunluk)", "Etiketli (kimlik)"], rows)


# ---------------------------------------------------------------------------
def soru2_olcek(e: dict) -> str:
    rows = []
    for kol, ad in (("U", "NRA-Ü"), ("D", "NRA-D")):
        k = e["nra"][kol]
        rows.append([f"{ad}, kesin rejim", "–", pm(k["kesin"]["recall"]), pm(k["kesin"]["A"], 1), pm(k["kesin"]["B"], 1),
                     pm(k["kesin"]["rakip_tam"]), tr(k["dizin_bellegi"], 0)])
        n = k["nokta95"]
        rows.append([f"{ad}, 0,95 noktası", f"bütçe {n['kullanilan']}" + ("" if n["kullanilan"] == n["donmus"] else f" (donmuş {n['donmus']}: {tr(n['donmus_recall'])})"),
                     pm(k["n95"]["recall"]), pm(k["n95"]["A"], 1), pm(k["n95"]["B"], 1), pm(k["n95"]["rakip_tam"]), tr(k["dizin_bellegi"], 0)])
    h = e["hnsw"]
    for hed, ad in (("95", "HNSW, 0,95 noktası"), ("99", "HNSW, 0,99 noktası")):
        n = h["nokta" + hed]
        if n["ulasti"]:
            x = h["n" + hed]
            rows.append([ad, f"ef {n['kullanilan']}" + ("" if n["kullanilan"] == n["donmus"] else f" (donmuş {n['donmus']}: {tr(n['donmus_recall'])})"),
                         pm(x["recall"]), pm(x["A"], 1), pm(x["B"], 1), pm(x["rakip_tam"]),
                         f"{tr(h['bellek']['ort'], 0)} (kopyalı {tr(h['bellek_kopyali']['ort'], 0)})"])
        else:
            rows.append([ad, "ulaşmadı", f"en yüksek {tr(n['en_yuksek_recall'])}", "–", "–", "–", tr(h["bellek"]["ort"], 0)])
    return tablo(["Düzen", "Çalışma noktası", "Recall@1", "Skor hesabı / sorgu", "Düğüm açma / sorgu", "Rakip kümesi eksiksiz",
                  "Dizin belleği (sayı / kavram)"], rows)


def soru2_etiket(s2: dict) -> str:
    rows = []
    for N, e in s2["olcek"].items():
        for kol, ad in (("U", "NRA-Ü"), ("D", "NRA-D")):
            k = e["nra"][kol]
            et = k.get("etiket", {})
            a, b = et.get("A"), et.get("B")
            rows.append([tr(int(N)), ad,
                         f"{tr(a['oran'], 2)} {ga(a, 2)}: {a['etiket']}" if a else "–",
                         f"{tr(b['oran'], 2)} {ga(b, 2)}: {b['etiket']}" if b else "–",
                         k["hnsw_birim_B"], k["hukum"]])
    return tablo(["Kavram", "NRA düzeni", "Skor hesabı oranı (NRA / HNSW)", "Düğüm açma oranı (NRA / HNSW)",
                  "HNSW'nin düğüm açma birimi", "Hüküm"], rows)


def soru2_ikinci(s2: dict) -> str:
    """Ek C-20: düğüm açma birimi için ikinci HNSW ayarıyla oranlar."""
    rows = []
    for N, e in s2["olcek"].items():
        hb = e.get("hnsw_B")
        if not hb or "n95" not in hb:
            continue
        for kol, ad in (("U", "NRA-Ü"), ("D", "NRA-D")):
            k = e["nra"][kol].get("ikinci_ayar")
            if not k:
                continue
            rows.append([tr(int(N)), ad, f"ef {hb['nokta95']['kullanilan']}: {pm(hb['n95']['recall'])}", pm(hb["n95"]["A"], 1), pm(hb["n95"]["B"], 1),
                         f"{tr(k['A']['oran'], 2)} {ga(k['A'], 2)}: {k['A']['etiket']}",
                         f"{tr(k['B']['oran'], 2)} {ga(k['B'], 2)}: {k['B']['etiket']}", k["hnsw_birim_B"]])
    return tablo(["Kavram", "NRA düzeni", "HNSW (ikinci ayar): nokta ve Recall@1", "HNSW skor hesabı", "HNSW açılan düğüm",
                  "Skor hesabı oranı (NRA / HNSW)", "Düğüm açma oranı (NRA / HNSW)", "HNSW'nin düğüm açma birimi"], rows)


def soru2_kesin(s2: dict) -> str:
    rows = []
    for N, e in s2["olcek"].items():
        for kol, ad in (("U", "NRA-Ü"), ("D", "NRA-D")):
            et = e["nra"][kol].get("etiket", {})
            a, b = et.get("kesin_A"), et.get("kesin_B")
            rows.append([tr(int(N)), ad, f"{tr(a['oran'], 2)} {ga(a, 2)}: {a['etiket']}" if a else "–",
                         f"{tr(b['oran'], 2)} {ga(b, 2)}: {b['etiket']}" if b else "–"])
    return tablo(["Kavram", "NRA düzeni (kesin rejim)", "Skor hesabı oranı (NRA / HNSW 0,99)", "Düğüm açma oranı (NRA / HNSW 0,99)"], rows)


def soru2_us(s2: dict) -> str:
    us = s2["us"]
    rows = []
    adlar = [("nra|U|A|kesin", "NRA-Ü, kesin: skor hesabı"), ("nra|U|B|kesin", "NRA-Ü, kesin: düğüm açma"),
             ("nra|U|A|n95", "NRA-Ü, 0,95: skor hesabı"), ("nra|U|B|n95", "NRA-Ü, 0,95: düğüm açma"),
             ("nra|D|A|kesin", "NRA-D, kesin: skor hesabı"), ("nra|D|B|kesin", "NRA-D, kesin: düğüm açma"),
             ("nra|D|A|n95", "NRA-D, 0,95: skor hesabı"), ("nra|D|B|n95", "NRA-D, 0,95: düğüm açma"),
             ("hnsw|-|A|n95", "HNSW, 0,95: skor hesabı"), ("hnsw|-|acilan|n95", "HNSW, 0,95: açılan düğüm"),
             ("hnsw|-|A|n99", "HNSW, 0,99: skor hesabı"), ("hnsw|-|acilan|n99", "HNSW, 0,99: açılan düğüm")]
    for k, ad in adlar:
        if k in us:
            rows.append([ad, pm(us[k]), ga(us[k])])
    return tablo(["Düzen ve birim", "Büyüme üssü α (ortalama ± ss)", "%95 güven aralığı"], rows)


def soru2_us_etiket(s2: dict) -> str:
    rows = []
    for k, o in s2["us_etiket"].items():
        kol, birim, nokta = k.split("|")
        rows.append([f"NRA-{'Ü' if kol == 'U' else 'D'}", "skor hesabı" if birim == "A" else "düğüm açma",
                     "0,95 noktaları" if nokta == "n95" else "NRA kesin rejim, HNSW 0,99 noktası", tr(o["ort"]), ga(o), o["etiket"]])
    return tablo(["NRA düzeni", "Birim", "Karşılaştırılan noktalar", "Δα = α(NRA) − α(HNSW)", "%95 güven aralığı", "Etiket"], rows)


def soru2_egri(e: dict) -> str:
    h = e["hnsw"]["egri"]
    rows = [["HNSW, `ef`"] + [str(c) for c in EFLER],
            ["Recall@1"] + [tr(h[str(c)]["recall"]) for c in EFLER],
            ["Skor hesabı"] + [tr(h[str(c)]["A"], 0) for c in EFLER],
            ["Açılan düğüm"] + [tr(h[str(c)]["B"], 0) for c in EFLER]]
    out = [tablo(rows[0], rows[1:])]
    for kol, ad in (("U", "NRA-Ü"), ("D", "NRA-D")):
        g = e["nra"][kol]["egri"]
        rows = [[f"{ad}, bütçe"] + [str(c) for c in BUTCELER],
                ["Recall@1"] + [tr(g[str(c)]["recall"]) for c in BUTCELER],
                ["Skor hesabı"] + [tr(g[str(c)]["A"], 0) for c in BUTCELER],
                ["Düğüm açma"] + [tr(g[str(c)]["B"], 0) for c in BUTCELER]]
        out.append(tablo(rows[0], rows[1:]))
    return "\n\n".join(out)


def soru2_kurulum(s2: dict) -> str:
    """Kurulum maliyeti (PROTOKOL 6.4): bilgi içindir, hüküm verilmez."""
    rows = []
    for N, e in s2["olcek"].items():
        h, hb, n = e["hnsw"], e.get("hnsw_B"), e.get("nra_kurulum")
        rows.append([tr(int(N)), pm(h["kurulum_uzaklik"], 0), pm(h["kurulum_sn"], 0),
                     pm(hb["kurulum_uzaklik"], 0) if hb and "kurulum_uzaklik" in hb else "–",
                     pm(hb["kurulum_sn"], 0) if hb and "kurulum_sn" in hb else "–",
                     pm(n["graf_sn"], 1) if n else "–", pm(n["siki_zarf_sn"], 1) if n else "–"])
    return tablo(["Kavram", "HNSW (asıl ayar): uzaklık hesabı / kavram", "HNSW (asıl ayar): süre (sn)",
                  "HNSW (ikinci ayar): uzaklık hesabı / kavram", "HNSW (ikinci ayar): süre (sn)",
                  "NRA: grafın kurulum süresi (sn)", "NRA-D: sıkı zarfın kurulum süresi (sn)"], rows)


def soru2_nra_ek(s2: dict) -> str:
    rows = []
    for N, e in s2["olcek"].items():
        for kol, ad in (("U", "NRA-Ü"), ("D", "NRA-D")):
            k = e["nra"][kol]["kesin"]
            rows.append([tr(int(N)), ad, pm(k["V_kavram"], 1), pm(k["V_dizin"], 1), pm(k["sinir_hesabi"], 1), pm(k["mesaj"], 1),
                         pm(k["atlama"], 1), pm(k["tur"], 1)])
    return tablo(["Kavram", "Düzen (kesin rejim)", "V_kavram", "V_dizin", "Sınır hesabı", "Mesaj", "Atlama", "Tur"], rows)


# ---------------------------------------------------------------------------
def soru3_hucreler(e: dict) -> str:
    rows = []
    adlar = {"nra": "NRA'nın öğrendiği", "cw_k2": "COBWEB (K2)", "cw_k1": "COBWEB (K1)"}
    for kume in ("nra", "cw_k2", "cw_k1"):
        h = e["hucre"][kume]
        for arm, ad in (("nra_U", "NRA-Ü"), ("nra_D", "NRA-D"), ("hnsw", "HNSW")):
            a = h[arm]
            n = a["nokta95"]
            if "n95" in a:
                x = a["n95"]
                nok = ("bütçe " if arm != "hnsw" else "ef ") + str(n["kullanilan"])
                rows.append([adlar[kume], pm(h["kavram"], 0), ad, nok, pm(x["recall"]), pm(x["A"], 1), pm(x["B"], 1), pm(x["kati"]),
                             pm(h["tam_arama_kati"])])
            else:
                rows.append([adlar[kume], pm(h["kavram"], 0), ad, "ulaşmadı", "–", "–", "–", "–", pm(h["tam_arama_kati"])])
    return tablo(["Hiyerarşi", "Kavram", "Arama", "0,95 noktası", "Recall@1", "Skor hesabı / sorgu", "Düğüm açma / sorgu",
                  "Uçtan uca doğruluk (katı)", "Tam aramayla doğruluk"], rows)


def soru3_hukum(e: dict) -> str:
    rows = []
    for kol, ad in (("U", "NRA-Ü"), ("D", "NRA-D")):
        h = e["hukum"][kol]
        if "dogruluk" not in h:
            rows.append([ad, "–", "–", h["hukum"]])
            continue
        d, m = h["dogruluk"], h["maliyet_A"]
        rows.append([ad, f"{tr(d['ort'])} {ga(d)}: {d['etiket']}", f"{tr(m['oran'], 2)} {ga(m, 2)}: {m['etiket']}", h["hukum"]])
    return tablo(["NRA düzeni", "Doğruluk farkı (NRA − CW+HNSW)", "Skor hesabı oranı (NRA / CW+HNSW)", "Hüküm"], rows)
