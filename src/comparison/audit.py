"""Bağımsız denetim: rapordaki başlıca sayıları sınamanın ham (tohum başına) dosyalarından, çözümleme
kodunu (``analysis.py``, ``metrics.py``) kullanmadan yeniden hesaplar ve ``test/summary.json`` ile karşılaştırır.
Ayrıca disiplin koşullarını denetler: tohumlar, başarısız iş, dondurma zamanı, dosya özetleri.

    python -m comparison.audit
"""
from __future__ import annotations

import glob
import hashlib
import json
import math
import os
import sys

from scipy import stats

KOK = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S = os.path.join(KOK, "results", "comparison")
SINAMA_TOHUMLARI = list(range(9000, 10 + 9000))
# Ölçümleri üreten dosyalar: dondurma anındaki özetleriyle aynı kalmaları gerekir.
OLCUM_DOSYALARI = ["src/comparison/" + x for x in ("__init__.py", "seeds.py", "cobweb.py", "hnsw.py", "transform.py", "metrics.py",
                                                    "jobs.py", "run.py", "run2.py", "selection.py")]


def oku(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def ort(xs):
    return sum(xs) / len(xs)


def ga95(xs):
    n = len(xs)
    m = ort(xs)
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))
    h = stats.t.ppf(0.975, n - 1) * sd / math.sqrt(n)
    return m, m - h, m + h


def etiket_fark(d, esik):
    """Büyük olan NRA lehine. Küçüğün NRA lehine olduğu ölçülerde farkın işareti çevrilerek verilir."""
    m, lo, hi = ga95(d)
    if m >= esik:
        return "NRA daha iyi" if lo > 0 else "kararsız"
    if m <= -esik:
        return "NRA daha kötü" if hi < 0 else "kararsız"
    return "eşit"


def etiket_oran(r):
    m, lo, hi = ga95([math.log(x) for x in r])
    g, lo, hi = math.exp(m), math.exp(lo), math.exp(hi)
    if g <= 0.80:
        return g, ("NRA daha iyi" if hi < 1 else "kararsız")
    if g >= 1.25:
        return g, ("NRA daha kötü" if lo > 1 else "kararsız")
    return g, "eşit"


def egim(Ns, Vs):
    """log–log en küçük kareler eğimi."""
    x = [math.log(n) for n in Ns]
    y = [math.log(v) for v in Vs]
    mx, my = ort(x), ort(y)
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / sum((a - mx) ** 2 for a in x)


def ortak_alan_farki(a, b) -> int:
    """a'daki her alan b'de aynı değerle var mı? Fark sayısı döner (b'deki fazladan alanlar sayılmaz)."""
    if isinstance(a, dict):
        if not isinstance(b, dict):
            return 1
        return sum(1 if k not in b else ortak_alan_farki(v, b[k]) for k, v in a.items())
    if isinstance(a, list):
        if not isinstance(b, list) or len(a) != len(b):
            return 1
        return sum(ortak_alan_farki(x, y) for x, y in zip(a, b))
    if isinstance(a, float) and isinstance(b, float) and a != a and b != b:      # NaN
        return 0
    return int(a != b)


def bic(x, nd=3) -> str:
    """Rapordaki sayı biçimi (ondalık virgül, binlik nokta); ``tables.tr``'den bağımsız yazıldı."""
    if nd == 0:
        return f"{int(round(x)):,}".replace(",", ".")
    return f"{x:,.{nd}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def ss(xs):
    m = ort(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def pm(xs, nd=3) -> str:
    return f"{bic(ort(xs), nd)} ± {bic(ss(xs), nd)}"


class Denetim:
    def __init__(self):
        self.satir = []
        self.hata = 0
        self.rapor = []          # (ne, raporun Özet bölümünde geçmesi gereken metin)

    def raporda(self, ne, metin):
        self.rapor.append((ne, metin))

    def esit(self, ad, benim, onlarin, tol=1e-9):
        ok = (benim == onlarin) if isinstance(benim, str) else (abs(benim - onlarin) <= tol * max(1.0, abs(onlarin)))
        self.satir.append((ok, ad, benim, onlarin))
        self.hata += int(not ok)

    def kosul(self, ad, ok, bilgi=""):
        self.satir.append((bool(ok), ad, bilgi, ""))
        self.hata += int(not ok)


def main() -> int:
    D = Denetim()
    d = oku(os.path.join(S, "frozen_choices.json"))
    oz = oku(os.path.join(S, "test", "summary.json"))
    T = SINAMA_TOHUMLARI

    # --- disiplin ---------------------------------------------------------------
    t_don = os.path.getmtime(os.path.join(S, "frozen_choices.json"))
    dosyalar = [p for alt in ("learning", "search", "merge") for p in glob.glob(os.path.join(S, "test", alt, "*.json"))]
    D.kosul("sınama dosyası sayısı", len(dosyalar) == 20 + 60 + 20 + 10, f"{len(dosyalar)} dosya")
    hatali = [p for p in dosyalar if "hata" in oku(p)]
    D.kosul("başarısız sınama işi yok", not hatali, f"{len(hatali)} başarısız")
    D.kosul("bütün sınama dosyaları dondurmadan sonra yazıldı", all(os.path.getmtime(p) > t_don for p in dosyalar))
    D.kosul("sınama dosyalarındaki tohumlar 9000–9009", all(oku(p)["seed"] in T and oku(p).get("asama", "sinama") == "sinama"
                                                             for p in dosyalar))
    gel = [p for alt in ("learning", "search", "merge") for p in glob.glob(os.path.join(S, "development", alt, "*.json"))]
    D.kosul("geliştirme dosyalarındaki tohumlar 1000–1003", all(oku(p)["seed"] in (1000, 1001, 1002, 1003) for p in gel), f"{len(gel)} dosya")
    D.kosul("geliştirme dosyaları dondurmadan önce yazıldı", all(os.path.getmtime(p) < t_don + 1 for p in gel))
    nra = {}
    for dp, dn, fn in os.walk(os.path.join(KOK, "src", "nra")):
        dn[:] = [x for x in dn if x != "__pycache__"]
        for f in sorted(fn):
            if f.endswith(".py"):
                p = os.path.join(dp, f)
                nra[os.path.relpath(p, KOK).replace("\\", "/")] = sha(p)
    D.kosul("nra/ dosyaları dondurma anındakiyle aynı", nra == d["ozet"]["nra"], f"{len(nra)} dosya")
    D.kosul("ölçümleri üreten src/comparison/ dosyaları dondurma anındakiyle aynı",
            all(sha(os.path.join(KOK, p)) == d["ozet"]["karsilastirma"].get(p) for p in OLCUM_DOSYALARI), f"{len(OLCUM_DOSYALARI)} dosya")
    p_ilk = os.path.join(S, "test", "summary_first.json")
    if os.path.exists(p_ilk):
        fark = ortak_alan_farki(oku(p_ilk), oz)
        D.kosul("summary.json, dondurulmuş çözümleme kodunun ilk çıktısıyla (summary_first.json) ortak alanlarda birebir aynı", fark == 0, f"{fark} fark")
    else:
        D.kosul("summary_first.json var", False, "dosya yok")

    # --- Soru 1 -------------------------------------------------------------------
    yol = d["cobweb"]["K1"]["yol"]
    for K in (100, 1000):
        n = {s: oku(os.path.join(S, "test", "learning", f"nra_{K}_{s}.json")) for s in T}
        b = {s: oku(os.path.join(S, "test", "merge", f"merge_{K}_{s}.json")) for s in T}
        e = oz["soru1"][str(K)]
        a = [n[s]["puan"]["kati"] for s in T]
        k1 = [b[s]["cobweb"]["K1"]["K1"][yol]["kati"] for s in T]
        k2 = [b[s]["cobweb"]["K2"]["K2"]["kati"] for s in T]
        yer = [b[s]["cobweb"]["K2"]["yerel"]["kati"] for s in T]
        D.raporda(f"S1 {K}: NRA doğruluk ve kavram", f"NRA'nın doğruluğu {pm(a)} ({bic(ort([n[s]['puan']['kavram'] for s in T]), 0)} kavram)")
        D.raporda(f"S1 {K}: COBWEB K1 ve K2", f"COBWEB aynı kavram sayısıyla {pm(k1)}, aynı bellekle {pm(k2)} "
                                               f"({bic(ort([b[s]['cobweb']['K2']['K2']['kavram'] for s in T]), 0)} kavram) veriyor")
        D.raporda(f"S1 {K}: etiketli referans", f"Etiketleri bilen referans aynı ölçüyle {pm([n[s]['etiketli_cogunluk']['kati'] for s in T])}")
        D.raporda(f"S1 {K}: hüküm", f"**Hüküm: {e['hukum']}.**")
        D.esit(f"S1 {K}: NRA doğruluk", ort(a), e["nra"]["kati"]["ort"])
        D.esit(f"S1 {K}: K1 doğruluk", ort(k1), e["K1"]["kati"]["ort"])
        D.esit(f"S1 {K}: K2 doğruluk", ort(k2), e["K2"]["kati"]["ort"])
        D.esit(f"S1 {K}: COBWEB'in kendi sınıflandırması", ort(yer), e["K2"]["yerel"]["kati"]["ort"])
        D.esit(f"S1 {K}: NRA kavram", ort([n[s]["puan"]["kavram"] for s in T]), e["nra"]["kavram"]["ort"])
        D.esit(f"S1 {K}: K2 kavram", ort([b[s]["cobweb"]["K2"]["K2"]["kavram"] for s in T]), e["K2"]["kavram"]["ort"])
        D.esit(f"S1 {K}: etiketli referans (çoğunluk)", ort([n[s]["etiketli_cogunluk"]["kati"] for s in T]),
               e["etiketli_cogunluk"]["kati"]["ort"])
        D.esit(f"S1 {K}: etiketli referans (kimlik)", ort([n[s]["etiketli_kimlik"]["kati"] for s in T]),
               e["etiketli_kimlik"]["kati"]["ort"])
        d1 = [x - y for x, y in zip(a, k1)]
        d2 = [x - y for x, y in zip(a, k2)]
        dy = [x - y for x, y in zip(a, yer)]
        D.esit(f"S1 {K}: K1 farkı", ort(d1), e["etiket"]["K1"]["ort"])
        D.esit(f"S1 {K}: K1 güven aralığı altı", ga95(d1)[1], e["etiket"]["K1"]["alt"])
        D.esit(f"S1 {K}: K1 güven aralığı üstü", ga95(d1)[2], e["etiket"]["K1"]["ust"])
        D.esit(f"S1 {K}: K1 etiketi", etiket_fark(d1, 0.05), e["etiket"]["K1"]["etiket"])
        D.esit(f"S1 {K}: K2 farkı", ort(d2), e["etiket"]["K2"]["ort"])
        D.esit(f"S1 {K}: K2 etiketi", etiket_fark(d2, 0.05), e["etiket"]["K2"]["etiket"])
        D.esit(f"S1 {K}: kendi sınıflandırmasıyla etiket", etiket_fark(dy, 0.05), e["etiket"]["K2_yerel"]["etiket"])
        D.kosul(f"S1 {K}: 'puanlayıcıya bağlı' işareti", (ort([x - y for x, y in zip(yer, k2)]) >= 0.05) == e["puanlayiciya_bagli"],
                f"kendi − ortak = {ort([x - y for x, y in zip(yer, k2)]):.4f}")
        e1, e2 = etiket_fark(d1, 0.05), etiket_fark(d2, 0.05)
        D.kosul(f"S1 {K}: hüküm K1 ve K2 etiketleriyle tutarlı", (e["hukum"] == e1) if e1 == e2 else (e1 in e["hukum"] or e2 in e["hukum"]), e["hukum"])
        D.kosul(f"S1 {K}: K1 ağacı NRA'nın kavram sayısını aşmıyor",
                all(b[s]["cobweb"]["K1"]["K1"][yol]["kavram"] <= n[s]["puan"]["kavram"] for s in T))
        D.kosul(f"S1 {K}: K2 kavramlarının belleği NRA'nın öğrenme belleğini aşmıyor",
                all((b[s]["cobweb"]["K2"]["K2"]["kavram"] + 1) * 51 <= n[s]["bellek"]["toplam"] for s in T))
        D.kosul(f"S1 {K}: puanlayıcı NRA'nın ölçüm koduyla aynı (ilk 300 sonda)", all(n[s]["puanlayici_ayni"] for s in T))
        if "ek_satir" in e:
            ek = {s: oku(os.path.join(S, "test", "learning", f"cobweb_extra_{K}_{s}.json")) for s in T}
            x = d["cobweb_ek_1000"]
            ek2 = [ek[s]["ayarlar"][x["K2"]["ad"]]["K2"]["kati"] for s in T]
            ek1 = [ek[s]["ayarlar"][x["K1"]["ad"]]["K1"][x["K1"]["yol"]]["kati"] for s in T]
            D.esit(f"S1 {K}: ek satır K2 doğruluk", ort(ek2), e["ek_satir"]["K2"]["ort"])
            D.esit(f"S1 {K}: ek satır K1 doğruluk", ort(ek1), e["ek_satir"]["K1"]["ort"])
            D.esit(f"S1 {K}: ek satır K2 etiketi", etiket_fark([p - q for p, q in zip(a, ek2)], 0.05), e["ek_satir"]["etiket_K2"]["etiket"])
            D.esit(f"S1 {K}: ek satır K1 etiketi", etiket_fark([p - q for p, q in zip(a, ek1)], 0.05), e["ek_satir"]["etiket_K1"]["etiket"])

    # --- Soru 2 -------------------------------------------------------------------
    ad, ad2 = d["hnsw"]["ad"], d["hnsw_B"]["ad"]
    us = {}

    def yaz(anahtar, degerler):
        for s, v in zip(T, degerler):
            us.setdefault(anahtar, {}).setdefault(s, {})[N] = v
    for N in (100, 1000, 10000):
        nr = {s: oku(os.path.join(S, "test", "search", f"nra_{N}_{s}.json")) for s in T}
        hn = {s: oku(os.path.join(S, "test", "search", f"hnsw_{N}_{s}.json")) for s in T}
        e = oz["soru2"]["olcek"][str(N)]
        D.kosul(f"S2 {N}: iki işte de aynı sorgular (bilinen sorgu sayısı aynı)", all(nr[s]["bilinen"] == hn[s]["bilinen"] for s in T))
        # donmuş noktalar ve yedek kural
        don95, don99 = d["hnsw"]["noktalar"][str(N)]["ef95"], d["hnsw"]["noktalar"][str(N)]["ef99"]
        r95 = ort([hn[s]["ayarlar"][ad]["ef"][don95]["recall"] for s in T])
        ef = e["hnsw"]["nokta95"]["kullanilan"]
        D.kosul(f"S2 {N}: HNSW 0,95 noktası donmuş nokta (ef {don95}); yedek kural yalnızca gerekiyorsa",
                e["hnsw"]["nokta95"]["donmus"] == don95 and ((ef == don95) == (r95 >= 0.95)), f"sınama Recall@1 {r95:.4f}")
        ef99 = e["hnsw"]["nokta99"]["kullanilan"]
        r99 = ort([hn[s]["ayarlar"][ad]["ef"][don99]["recall"] for s in T])
        D.kosul(f"S2 {N}: HNSW 0,99 noktası donmuş nokta (ef {don99}); yedek kural yalnızca gerekiyorsa",
                e["hnsw"]["nokta99"]["donmus"] == don99 and ((ef99 == don99) == (r99 >= 0.99)), f"sınama Recall@1 {r99:.4f}")
        hA = [hn[s]["ayarlar"][ad]["ef"][ef]["A"] for s in T]
        h99 = [hn[s]["ayarlar"][ad]["ef"][ef99]["A"] for s in T]
        D.esit(f"S2 {N}: HNSW skor hesabı (ef {ef})", ort(hA), e["hnsw"]["n95"]["A"]["ort"])
        D.esit(f"S2 {N}: HNSW Recall@1", ort([hn[s]["ayarlar"][ad]["ef"][ef]["recall"] for s in T]), e["hnsw"]["n95"]["recall"]["ort"])
        D.kosul(f"S2 {N}: HNSW 0,95 noktasında Recall@1 >= 0,95", e["hnsw"]["n95"]["recall"]["ort"] >= 0.95, e["hnsw"]["nokta95"])
        D.kosul(f"S2 {N}: HNSW'nin bağlantı belleği NRA-Ü'nün dizin belleğini aşmıyor",
                ort([hn[s]["ayarlar"][ad]["bellek"]["kavram_basina"] for s in T]) <= ort([nr[s]["dizin_bellegi"]["U"]["kavram_basina"] for s in T]))
        D.kosul(f"S2 {N}: toplu tam arama ve üretim denetimleri farksız",
                all(nr[s]["tam_arama_fark"] == 0 and nr[s]["uretimle_ayni"]["fark"] == 0 and hn[s]["tam_arama_fark"] == 0 for s in T))
        ef2 = e["hnsw_B"]["nokta95"]["kullanilan"]
        h2A = [hn[s]["ayarlar"][ad2]["ef"][ef2]["A"] for s in T]
        D.kosul(f"S2 {N}: ikinci HNSW ayarı 0,95 noktasında Recall@1 >= 0,95",
                ort([hn[s]["ayarlar"][ad2]["ef"][ef2]["recall"] for s in T]) >= 0.95 and e["hnsw_B"]["nokta95"]["donmus"] == d["hnsw_B"]["noktalar"][str(N)]["ef95"])
        kop = ort([hn[s]["ayarlar"][ad]["bellek"]["kopyali_kavram_basina"] for s in T])
        kop2 = ort([hn[s]["ayarlar"][ad2]["bellek"]["kopyali_kavram_basina"] for s in T])
        yaz(("hnsw", "A", "n95"), hA)
        yaz(("hnsw", "A", "n99"), h99)
        yaz(("hnsw2", "A", "n95"), h2A)
        for kol in ("U", "D"):
            b = e["nra"][kol]["nokta95"]["kullanilan"]
            donb = d["nra_noktalari"][str(N)][kol]["b95"]
            rb = ort([nr[s]["kollar"][kol][donb]["recall"] for s in T])
            D.kosul(f"S2 {N} {kol}: NRA 0,95 noktası donmuş nokta (bütçe {donb}); yedek kural yalnızca gerekiyorsa",
                    e["nra"][kol]["nokta95"]["donmus"] == donb and ((b == donb) == (rb >= 0.95)), f"sınama Recall@1 {rb:.4f}")
            nA = [nr[s]["kollar"][kol][b]["A"] for s in T]
            nB = [nr[s]["kollar"][kol][b]["B"] for s in T]
            kA = [nr[s]["kollar"][kol]["kesin"]["A"] for s in T]
            D.esit(f"S2 {N} {kol}: NRA skor hesabı (bütçe {b})", ort(nA), e["nra"][kol]["n95"]["A"]["ort"])
            D.esit(f"S2 {N} {kol}: NRA düğüm açma (bütçe {b})", ort(nB), e["nra"][kol]["n95"]["B"]["ort"])
            D.kosul(f"S2 {N} {kol}: NRA 0,95 noktasında Recall@1 >= 0,95", e["nra"][kol]["n95"]["recall"]["ort"] >= 0.95)
            D.kosul(f"S2 {N} {kol}: kesin rejimde Recall@1 = 1 ve rakip kümesi eksiksiz",
                    all(nr[s]["kollar"][kol]["kesin"]["recall"] == 1.0 and nr[s]["kollar"][kol]["kesin"]["rakip_tam"] == 1.0 for s in T))
            g, lab = etiket_oran([x / y for x, y in zip(nA, hA)])
            D.esit(f"S2 {N} {kol}: skor hesabı oranı", g, e["nra"][kol]["etiket"]["A"]["oran"])
            D.esit(f"S2 {N} {kol}: skor hesabı etiketi", lab, e["nra"][kol]["etiket"]["A"]["etiket"])
            # düğüm açma: kopya kuralı (protokol 4.3) burada yeniden uygulanır
            dz = ort([nr[s]["dizin_bellegi"][kol]["kavram_basina"] for s in T])
            birim = "B" if kop <= dz else "A"
            hB = [hn[s]["ayarlar"][ad]["ef"][ef][birim] for s in T]
            g, labB = etiket_oran([x / y for x, y in zip(nB, hB)])
            D.esit(f"S2 {N} {kol}: düğüm açma oranı (HNSW birimi: {'açılan düğüm' if birim == 'B' else 'skor hesabı'})", g, e["nra"][kol]["etiket"]["B"]["oran"])
            D.esit(f"S2 {N} {kol}: düğüm açma etiketi", labB, e["nra"][kol]["etiket"]["B"]["etiket"])
            D.esit(f"S2 {N} {kol}: hüküm", lab if lab == labB else f"birime bağlı (skor hesabı: {lab}; düğüm açma: {labB})", e["nra"][kol]["hukum"])
            if N == 10000:
                gA = etiket_oran([x / y for x, y in zip(nA, hA)])[0]
                gB = etiket_oran([x / y for x, y in zip(nB, hB)])[0]
                D.raporda(f"S2 10.000 {kol}: maliyetler", f"sorgu başına {bic(ort(nA), 0)} skor hesabı ve {bic(ort(nB), 0)} düğüm açma; HNSW {bic(ort(hA), 0)} skor hesabı")
                D.raporda(f"S2 10.000 {kol}: skor hesabı oranı ve etiketi", f"skor hesabında {bic(gA, 2)} [")
                D.raporda(f"S2 10.000 {kol}: düğüm açma oranı", f"düğüm açmada {bic(gB, 2)} [")
                D.raporda(f"S2 10.000 {kol}: hüküm", f"**Hüküm: {lab if lab == labB else f'birime bağlı (skor hesabı: {lab}; düğüm açma: {labB})'}.**")
                D.raporda(f"S2 10.000 {kol}: kesin rejim / HNSW 0,99", f"NRA-{'Ü' if kol == 'U' else 'D'} {bic(etiket_oran([x / y for x, y in zip(kA, h99)])[0], 2)} (")
            # ikinci HNSW ayarı (Ek C-20)
            birim2 = "B" if kop2 <= dz else "A"
            h2B = [hn[s]["ayarlar"][ad2]["ef"][ef2][birim2] for s in T]
            g, lab2 = etiket_oran([x / y for x, y in zip(nA, h2A)])
            D.esit(f"S2 {N} {kol}: ikinci ayar, skor hesabı oranı", g, e["nra"][kol]["ikinci_ayar"]["A"]["oran"])
            D.esit(f"S2 {N} {kol}: ikinci ayar, skor hesabı etiketi", lab2, e["nra"][kol]["ikinci_ayar"]["A"]["etiket"])
            g, lab2 = etiket_oran([x / y for x, y in zip(nB, h2B)])
            D.esit(f"S2 {N} {kol}: ikinci ayar, düğüm açma oranı (HNSW birimi: {'açılan düğüm' if birim2 == 'B' else 'skor hesabı'})", g,
                   e["nra"][kol]["ikinci_ayar"]["B"]["oran"])
            D.esit(f"S2 {N} {kol}: ikinci ayar, düğüm açma etiketi", lab2, e["nra"][kol]["ikinci_ayar"]["B"]["etiket"])
            if N == 10000 and kol == "D":
                D.raporda("S2 10.000 D: ikinci ayar", f"skor hesabı oranı {bic(etiket_oran([x / y for x, y in zip(nA, h2A)])[0], 2)} (eşit), "
                                                      f"düğüm açma oranı {bic(g, 2)} ({lab2})")
            # kesin rejim ile HNSW'nin 0,99 noktası
            g, lab9 = etiket_oran([x / y for x, y in zip(kA, h99)])
            D.esit(f"S2 {N} {kol}: kesin rejim / HNSW 0,99, skor hesabı oranı", g, e["nra"][kol]["etiket"]["kesin_A"]["oran"])
            D.esit(f"S2 {N} {kol}: kesin rejim / HNSW 0,99, etiket", lab9, e["nra"][kol]["etiket"]["kesin_A"]["etiket"])
            yaz(("nra", kol, "n95"), nA)
            yaz(("nra", kol, "kesin"), kA)
    al = {k: {s: egim(sorted(v), [v[n] for n in sorted(v)]) for s, v in per.items()} for k, per in us.items()}
    oz_us, oz_ue = oz["soru2"]["us"], oz["soru2"]["us_etiket"]
    D.raporda("S2: büyüme üsleri", f"NRA-Ü {bic(ort(list(al[('nra', 'U', 'n95')].values())), 2)}, NRA-D {bic(ort(list(al[('nra', 'D', 'n95')].values())), 2)}, "
                                     f"HNSW {bic(ort(list(al[('hnsw', 'A', 'n95')].values())), 2)}")
    D.esit("S2: büyüme üssü HNSW (0,95)", ort(list(al[("hnsw", "A", "n95")].values())), oz_us["hnsw|-|A|n95"]["ort"])
    D.esit("S2: büyüme üssü HNSW (0,99)", ort(list(al[("hnsw", "A", "n99")].values())), oz_us["hnsw|-|A|n99"]["ort"])
    for kol in ("U", "D"):
        D.esit(f"S2: büyüme üssü NRA-{kol} (0,95)", ort(list(al[("nra", kol, "n95")].values())), oz_us[f"nra|{kol}|A|n95"]["ort"])
        D.esit(f"S2: büyüme üssü NRA-{kol} (kesin)", ort(list(al[("nra", kol, "kesin")].values())), oz_us[f"nra|{kol}|A|kesin"]["ort"])
        for nokta, hk, anahtar in (("n95", ("hnsw", "A", "n95"), f"{kol}|A|n95"), ("kesin", ("hnsw", "A", "n99"), f"{kol}|A|kesin")):
            dd = [al[("nra", kol, nokta)][s] - al[hk][s] for s in T]
            D.esit(f"S2: üs farkı {anahtar}", ort(dd), oz_ue[anahtar]["ort"])
            D.esit(f"S2: üs farkı etiketi {anahtar}", etiket_fark([-x for x in dd], 0.10), oz_ue[anahtar]["etiket"])
        dd = [al[("nra", kol, "n95")][s] - al[("hnsw2", "A", "n95")][s] for s in T]
        D.esit(f"S2: üs farkı, ikinci ayar {kol}|A", ort(dd), oz["soru2"]["us_etiket_ikinci"][f"{kol}|A"]["ort"])
        D.esit(f"S2: üs farkı etiketi, ikinci ayar {kol}|A", etiket_fark([-x for x in dd], 0.10), oz["soru2"]["us_etiket_ikinci"][f"{kol}|A"]["etiket"])

    # --- Soru 3 -------------------------------------------------------------------
    for K in (100, 1000):
        b = {s: oku(os.path.join(S, "test", "merge", f"merge_{K}_{s}.json")) for s in T}
        e = oz["soru3"][str(K)]
        nok = d["birlesim_noktalari"][str(K)]
        for kume in ("nra", "cw_k2", "cw_k1"):
            for arm in ("nra_U", "nra_D", "hnsw"):
                n95 = e["hucre"][kume][arm]["nokta95"]
                rr = ort([b[s]["kumeler"][kume][arm][nok[kume][arm]]["recall"] for s in T])
                D.kosul(f"S3 {K} {kume}/{arm}: donmuş nokta ({nok[kume][arm]}); yedek kural yalnızca gerekiyorsa",
                        n95["donmus"] == nok[kume][arm] and ((n95["kullanilan"] == nok[kume][arm]) == (rr >= 0.95)), f"sınama Recall@1 {rr:.4f}")
        ch = e["hucre"]["cw_k2"]["hnsw"]["nokta95"]["kullanilan"]
        c1 = e["hucre"]["cw_k1"]["hnsw"]["nokta95"]["kullanilan"]
        cw = [b[s]["kumeler"]["cw_k2"]["hnsw"][ch] for s in T]
        cw1 = [b[s]["kumeler"]["cw_k1"]["hnsw"][c1] for s in T]
        for kol in ("U", "D"):
            cn = e["hucre"]["nra"]["nra_" + kol]["nokta95"]["kullanilan"]
            nr = [b[s]["kumeler"]["nra"]["nra_" + kol][cn] for s in T]
            dd = [x["kati"] - y["kati"] for x, y in zip(nr, cw)]
            ld = etiket_fark(dd, 0.05)
            D.esit(f"S3 {K} {kol}: doğruluk farkı", ort(dd), e["hukum"][kol]["dogruluk"]["ort"])
            D.esit(f"S3 {K} {kol}: doğruluk etiketi", ld, e["hukum"][kol]["dogruluk"]["etiket"])
            g, lm = etiket_oran([x["A"] / y["A"] for x, y in zip(nr, cw)])
            D.esit(f"S3 {K} {kol}: skor hesabı oranı", g, e["hukum"][kol]["maliyet_A"]["oran"])
            D.esit(f"S3 {K} {kol}: skor hesabı etiketi", lm, e["hukum"][kol]["maliyet_A"]["etiket"])
            iyi, kotu = "NRA daha iyi", "NRA daha kötü"
            if iyi in (ld, lm) and kotu in (ld, lm):
                hk = "ödünleşim"
            elif "kararsız" in (ld, lm):
                hk = "kararsız"
            elif iyi in (ld, lm):
                hk = "NRA birleşimden daha iyi"
            else:
                hk = "ölçülen eksenlerde birleşim NRA'nın yaptığını en az onun kadar iyi yapıyor"
            D.esit(f"S3 {K} {kol}: hüküm (protokol 9.4)", hk, e["hukum"][kol]["hukum"])
            dd = [x["kati"] - y["kati"] for x, y in zip(nr, cw1)]
            D.esit(f"S3 {K} {kol}: K1 ağacıyla doğruluk farkı", ort(dd), e["hukum"][kol]["K1_dogruluk"]["ort"])
            D.esit(f"S3 {K} {kol}: K1 ağacıyla doğruluk etiketi", etiket_fark(dd, 0.05), e["hukum"][kol]["K1_dogruluk"]["etiket"])
            g, lm = etiket_oran([x["A"] / y["A"] for x, y in zip(nr, cw1)])
            D.esit(f"S3 {K} {kol}: K1 ağacıyla skor hesabı oranı", g, e["hukum"][kol]["K1_maliyet_A"]["oran"])
            D.esit(f"S3 {K} {kol}: K1 ağacıyla skor hesabı etiketi", lm, e["hukum"][kol]["K1_maliyet_A"]["etiket"])
        fU, fD = [[x["kati"] - y["kati"] for x, y in zip([b[s]["kumeler"]["nra"]["nra_" + kol][e["hucre"]["nra"]["nra_" + kol]["nokta95"]["kullanilan"]]
                                                           for s in T], cw)] for kol in ("U", "D")]
        oU, oD = [etiket_oran([x["A"] / y["A"] for x, y in zip([b[s]["kumeler"]["nra"]["nra_" + kol][e["hucre"]["nra"]["nra_" + kol]["nokta95"]["kullanilan"]]
                                                                for s in T], cw)])[0] for kol in ("U", "D")]
        D.raporda(f"S3 {K}: doğruluk farkları", f"Doğruluk farkı {bic(ort(fU))} (NRA-Ü) ve {bic(ort(fD))} (NRA-D)")
        D.raporda(f"S3 {K}: skor hesabı oranları", f"Sorgu başına skor hesabı oranı {bic(oU, 2)} ve {bic(oD, 2)}")
        D.raporda(f"S3 {K}: hüküm", f"**Hüküm: {e['hukum']['U']['hukum']}.**")
        D.kosul(f"S3 {K}: çevrilen graflarda NRA'nın kesin araması tam aramayla aynı",
                all(b[s]["kumeler"][k]["nra_kesin_arama_tam_aramadan_farkli"] == 0 for s in T for k in ("nra", "cw_k2", "cw_k1")))

    # --- rapor metni: Özet'teki başlıca sayılar ham dosyalardan yeniden hesaplananlarla aynı mı ---
    p_rap = os.path.join(KOK, "docs", "reports", "comparison-report.tr.md")
    if os.path.exists(p_rap):
        with open(p_rap, encoding="utf-8") as f:
            metin = f.read()
        ozet_bolumu = metin.split("## 1. Özet", 1)[1].split("\n## 2.", 1)[0]
        for ne, beklenen in D.rapor:
            D.kosul("rapor (Özet): " + ne, beklenen in ozet_bolumu, beklenen)
    else:
        print("rapor henüz yok; rapor metni denetimi atlandı")

    out = [{"tamam": ok, "denetim": ad_, "yeniden_hesap": x, "ozet_json": y} for ok, ad_, x, y in D.satir]
    with open(os.path.join(S, "test", "independent_audit.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False, default=str)
    for ok, ad_, x, y in D.satir:
        if not ok:
            print("UYUŞMUYOR:", ad_, x, y)
    print(f"{len(D.satir)} denetim, {D.hata} uyuşmazlık")
    return D.hata


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(1 if main() else 0)
