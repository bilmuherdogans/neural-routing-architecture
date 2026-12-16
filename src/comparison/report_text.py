"""Raporun metni. Sayılar ``oz`` (test/summary.json), ``d`` (frozen_choices.json) ve ``dg`` (doğrulama
dosyaları) içinden gelir; bu dosyada elle yazılmış sonuç sayısı yoktur."""
from __future__ import annotations

import math

from . import tables as T
from .jobs import BUTCELER, EFLER
from .tables import ga, pm, tablo, tr

DUNYA_ADI = {"100": "100 kategori, 10.000 karşılaşma", "1000": "1.000 kategori, 40.000 karşılaşma"}
KOL_ADI = {"U": "NRA-Ü", "D": "NRA-D"}
KOL_UZUN = {"U": "NRA-Ü (şimdiki tasarım)", "D": "NRA-D (deney kolu)"}
KOL_IYELIK = {"U": "NRA-Ü'nün", "D": "NRA-D'nin"}


def _et(o: dict) -> str:
    return o["etiket"]


def _bekle(kosul: bool, ne: str) -> None:
    """Okuma bölümleri sonuçlar görüldükten sonra yazıldı. Dayandıkları bulgu tutmuyorsa (başka veriyle
    yeniden üretimde) metin sessizce yanlış kalmasın diye üretim durur."""
    if not kosul:
        raise RuntimeError("okuma metninin dayandığı bulgu tutmuyor: " + ne)


_BIRLER = {1: "i", 2: "si", 3: "ü", 4: "ü", 5: "i", 6: "sı", 7: "si", 8: "i", 9: "u"}
_ONLAR = {1: "u", 2: "si", 3: "u", 4: "ı", 5: "si", 6: "ı", 7: "i", 8: "i", 9: "ı"}


def yuzde(x: float) -> str:
    """0–1 arası bir payı "%43'ü" biçiminde yazar; iyelik eki sayının okunuşuna uyar."""
    n = int(round(100 * x))
    if n % 10:
        ek = _BIRLER[n % 10]
    elif n == 0:
        ek = "ı"
    elif n % 100:
        ek = _ONLAR[(n // 10) % 10]
    else:
        ek = "ü"
    return f"%{n}'{ek}"


def _say(a: list, b: list) -> int:
    """a'nın b'den küçük olduğu tohum sayısı."""
    return sum(1 for x, y in zip(a, b) if x < y)


def _egim(a: float, b: float) -> float:
    """Ölçek on katına çıkarken iki ortalama arasındaki log–log eğim."""
    return math.log10(b / a)


def cobweb_ayar_metni(ad: str) -> str:
    """'acuity0.1|cutoff0.03|kapat' → okunur biçim."""
    p = ad.split("|")
    s = f"`acuity` = {p[0][6:].replace('.', ',')}, `cutoff` = {p[1][6:].replace('.', ',')}"
    ek = {"kirpma": "alt sınıra kırpma", "kapat": "dur ve alt ağı kapat", "gozlenen": "gözlenen boyutlara bölme"}
    for x in p[2:]:
        s += f", {ek.get(x, x)}"
    return s


def hnsw_ayar_metni(ad: str) -> str:
    p = ad.split("|")
    tur = {"merkez": "merkez uzaklığıyla kurulan, kanıtla aranan", "kl_geri": "KL-geri ile kurulan, kanıtla aranan",
           "kl_ileri": "KL-ileri ile kurulan, kanıtla aranan", "jeffreys": "Jeffreys ile kurulan, kanıtla aranan"}
    t = p[0]
    if "+yeniden" in t:
        k = t.split("+yeniden")[1]
        tm = f"merkez uzaklığıyla kurulan ve aranan, ilk {k} adayı kanıtla yeniden sıralayan"
    else:
        tm = tur.get(t, t)
    s = f"{tm} dizin; `M` = {p[1][1:]}, `efConstruction` = {p[2][3:]}"
    if "genislet" in p:
        s += ", aday genişletme açık"
    if "budananlar_atilir" in p:
        s += ", budananlar tutulmaz"
    return s


# ---------------------------------------------------------------------------
def ozet(oz, d) -> str:
    s1, s2, s3 = oz["soru1"], oz["soru2"], oz["soru3"]
    out = ["## 1. Özet",
           "NRA ilk kez var olan yöntemlerle, aynı veride ve önceden yazılmış kurallarla karşılaştırıldı. "
           "Tabanlar: artımlı kavram hiyerarşisi için COBWEB/CLASSIT, yaklaşık arama için HNSW ve ikisinin birleşimi. "
           "Hükümler protokoldeki eşiklerle verilmiştir (doğrulukta ± 0,05; maliyet oranında 0,80 ve 1,25; büyüme üssünde ± 0,10). "
           "Sayılar 10 sınama tohumunun ortalaması ± standart sapmasıdır."]
    b = []
    for K, e in s1.items():
        c = (f"**Öğrenme, {DUNYA_ADI[K]}.** NRA'nın doğruluğu {pm(e['nra']['kati'])} ({tr(e['nra']['kavram']['ort'], 0)} kavram). "
             f"COBWEB aynı kavram sayısıyla {pm(e['K1']['kati'])}, aynı bellekle {pm(e['K2']['kati'])} ({tr(e['K2']['kavram']['ort'], 0)} kavram) veriyor. "
             f"Etiketleri bilen referans aynı ölçüyle {pm(e['etiketli_cogunluk']['kati'])}. **Hüküm: {e['hukum']}.**")
        kk = e["K2"].get("kokte_kalan", {})
        if e["hukum"] == "eşit" and kk.get("kilitli_tohum"):
            ot = e["oteki_agac"]
            c += (f" Bu etiket NRA'nın COBWEB'e denk öğrendiğini göstermiyor. Aynı bellekteki COBWEB ayarı {len(e['tohumlar'])} tohumun {kk['kilitli_tohum']} tanesinde "
                  f"kökte kilitlendi: ağaç kurulamadı. Aynı kavram sayısındaki okumada doğruluk, NRA'nın {tr(e['nra']['kavram']['ort'], 0)} kavramının koyduğu "
                  f"{tr(e['tavan_kavram_sayisi']['ort'])} tavanıyla sınırlı. Dondurulmuş öteki COBWEB ağacı aynı bellek sınırıyla {pm(ot['kati'])} veriyor "
                  f"(hükme girmez; aynı eşikle \"{ot['etiket']['etiket']}\").")
        if e["puanlayiciya_bagli"]:
            c += (f" Hüküm \"puanlayıcıya bağlı\" işaretlidir: COBWEB'in kendi sınıflandırması {pm(e['K2']['yerel']['kati'])} veriyor "
                  f"(NRA ile karşılaştırması: {e['etiket']['K2_yerel']['etiket']}).")
        if e["K1"]["bellek_asimi"]:
            c += (f" Aynı kavram sayısındaki COBWEB ağacı öğrenme sırasında NRA'nın öğrenme belleğini aştı ({len(e['tohumlar'])} tohumun "
                  f"{e['K1']['bellek_asimi']} tanesinde); o satır \"aynı sayıda kavramla okuma\"dır, \"aynı bellekle öğrenme\" değil.")
        if "ek_satir" in e:
            x = e["ek_satir"]
            c += (f" Bu ölçekte ayrıca ayarlanan COBWEB aynı bellekle {pm(x['K2'])} veriyor ({x['etiket_K2']['etiket']}); "
                  "bu satır eşit koşul değildir, çünkü NRA bu ölçekte ayarlanmadı.")
        b.append(c)
    for K, e in s1.items():
        b.append(f"**Yöntem mi, veri mi ({DUNYA_ADI[K]}).** " + _ozet_yontem(K, e))
    e10 = s2["olcek"].get("10000")
    if e10:
        hn = e10["hnsw"].get("n95")
        for kol in ("U", "D"):
            k = e10["nra"][kol]
            et = k.get("etiket", {})
            cumle = (f"**Arama, 10.000 kavram, {KOL_UZUN[kol]}.** 0,95 Recall@1 noktasında sorgu başına {tr(k['n95']['A']['ort'], 0)} skor hesabı ve "
                     f"{tr(k['n95']['B']['ort'], 0)} düğüm açma")
            if hn:
                cumle += f"; HNSW {tr(hn['A']['ort'], 0)} skor hesabı"
            if "A" in et:
                cumle += (f". Oranlar (NRA / HNSW; köşeli ayraçta %95 güven aralığı): skor hesabında {tr(et['A']['oran'], 2)} {ga(et['A'], 2)} ({et['A']['etiket']}), "
                          f"düğüm açmada {tr(et['B']['oran'], 2)} {ga(et['B'], 2)} ({et['B']['etiket']})")
            cumle += f". **Hüküm: {k['hukum']}.**"
            ik = k.get("ikinci_ayar")
            if ik and "A" in et and (ik["A"]["etiket"] != et["A"]["etiket"] or ik["B"]["etiket"] != et["B"]["etiket"]):
                _bekle(k["hnsw_birim_B"].startswith("skor hesabı") and ik["hnsw_birim_B"].startswith("açılan düğüm"),
                       "asıl HNSW ayarının kopyaları sığmıyor, ikinci ayarınki sığıyor")
                cumle += (f" Düğüm açmadaki sonuç HNSW'nin nasıl sayıldığına bağlı. Seçilen HNSW ayarının komşu kopyaları {KOL_IYELIK[kol]} dizin belleğine sığmadığı için "
                          "HNSW o birimde skor hesabı sayısıyla sayıldı. Kopyaları sığan ikinci HNSW ayarıyla (protokol Ek C-20) "
                          f"skor hesabı oranı {tr(ik['A']['oran'], 2)} ({ik['A']['etiket']}), düğüm açma oranı {tr(ik['B']['oran'], 2)} ({ik['B']['etiket']}).")
            b.append(cumle)
        us, ue = s2["us"], s2["us_etiket"]
        parca = [f"{ad} {tr(us[a]['ort'], 2)}" for a, ad in (("nra|U|A|n95", "NRA-Ü"), ("nra|D|A|n95", "NRA-D"), ("hnsw|-|A|n95", "HNSW")) if a in us]
        etk = "; ".join(f"{KOL_ADI[k.split('|')[0]]}: {v['etiket']}" for k, v in ue.items() if k.endswith("|A|n95"))
        b.append(f"**Büyüme üssü (skor hesabı, 0,95 noktaları, 100–10.000 kavram).** {', '.join(parca)}. HNSW'ye göre: {etk}. "
                 f"Kavram başına dizin belleği: NRA-Ü {tr(e10['nra']['U']['dizin_bellegi'], 0)}, NRA-D {tr(e10['nra']['D']['dizin_bellegi'], 0)}, "
                 f"HNSW {tr(e10['hnsw']['bellek']['ort'], 0)} sayı.")
        kes = [f"{KOL_ADI[kol]} {tr(e10['nra'][kol]['etiket']['kesin_A']['oran'], 2)} ({e10['nra'][kol]['etiket']['kesin_A']['etiket']})"
               for kol in ("U", "D") if "kesin_A" in e10["nra"][kol].get("etiket", {})]
        b.append("**Kesin rejim ve güvence.** NRA'nın kesin rejimi sınamadaki bütün sorgularda tam aramayla aynı sonucu verdi ve bunu güvenceyle yapıyor; HNSW yaklaşık bir aramadır. "
                 f"10.000 kavramda kesin rejimin skor hesabı, HNSW'nin 0,99 Recall@1 noktasındaki skor hesabına bölününce: {'; '.join(kes)}. "
                 "Güvencenin kendisi sayısal hükme girmedi.")
    for K, e in s3.items():
        hU, hD = e["hukum"]["U"], e["hukum"]["D"]
        c = f"**Birleşim, {DUNYA_ADI[K]}.** "
        if "dogruluk" in hU and "dogruluk" in hD:
            _bekle(hU["dogruluk"]["etiket"] == hD["dogruluk"]["etiket"] and hU["maliyet_A"]["etiket"] == hD["maliyet_A"]["etiket"],
                   f"birleşimde ({K}) iki NRA düzeninin etiketleri aynı")
            c += (f"NRA, COBWEB + HNSW ile karşılaştırıldı. Doğruluk farkı {tr(hU['dogruluk']['ort'])} (NRA-Ü) ve {tr(hD['dogruluk']['ort'])} (NRA-D): "
                  f"{hU['dogruluk']['etiket']}. Sorgu başına skor hesabı oranı {tr(hU['maliyet_A']['oran'], 2)} ve {tr(hD['maliyet_A']['oran'], 2)}: {hU['maliyet_A']['etiket']}. ")
        c += "**Hüküm: " + (hU["hukum"] if hU["hukum"] == hD["hukum"] else f"NRA-Ü: {hU['hukum']}; NRA-D: {hD['hukum']}") + ".**"
        if "dogruluk" in hU and hU["dogruluk"]["etiket"] == "eşit" and hU["hukum"].startswith("NRA birleşimden"):
            h = e["hucre"]
            c += (f" İki düzenin doğruluğu da çok düşük ({tr(h['nra']['nra_U']['n95']['kati']['ort'])} ve {tr(h['cw_k2']['hnsw']['n95']['kati']['ort'])}); "
                  "hüküm, daha küçük bir hiyerarşinin daha ucuza aranmasından geliyor.")
            kk = s1.get(K, {}).get("K2", {}).get("kokte_kalan", {})
            if kk.get("kilitli_tohum"):
                c += (f" Birleşimin hiyerarşisi burada kökte kilitlenen COBWEB ağacıdır ({len(e['tohumlar'])} tohumun {kk['kilitli_tohum']} tanesinde); "
                      "hüküm, çalışan bir COBWEB ağacıyla karşılaştırma değildir.")
        b.append(c)
    out.append("\n".join(f"{i}. {x}" for i, x in enumerate(b, 1)))
    _sonuc_dayanaklari(oz)
    out.append(SONUC_CUMLESI)
    return "\n\n".join(out)


def _ozet_yontem(K: str, e: dict) -> str:
    yv, kp = e["yontem_veri"], e["kapsama"]
    k1, k2 = e["etiket"]["K1"], e["etiket"]["K2"]
    t, n = e["tohum_basina"], len(e["tohumlar"])
    R = yv["R"]
    c = (f"Sondaların {yuzde(kp['sonda_gorulmeyen']['ort'])} akışta hiç görünmeyen kategorilerden geliyor; ölçünün eşleme kuralıyla bunlar öğrenilmiş hiçbir grafta doğru sayılamaz. "
         f"Verinin ve ölçünün kesin payı budur. Etiketleri bilen referans aynı eşleme kuralıyla {tr(R)} alıyor")
    gecen = e["K1"]["kati"]["ort"] > R or e["K2"]["kati"]["ort"] > R
    c += ", ama bir üst sınır değil: COBWEB onu geçiyor. " if gecen else ". "
    if k1["etiket"] == "NRA daha kötü":
        c += f"NRA, aynı kavram sayısındaki COBWEB'in {tr(-k1['ort'])} altında"
        if k2["etiket"] == "NRA daha kötü":
            c += (f", aynı bellektekinin {tr(-k2['ort'])} altında (ikincisinde COBWEB yaklaşık "
                  f"{tr(e['K2']['kavram']['ort'] / e['nra']['kavram']['ort'], 0)} katı kavram tutuyor)")
        c += f". Düşük doğruluğun bir bölümü veriden ve ölçüden, en az {tr(-k1['ort'])} kadarı yöntemden geliyor."
    elif k1["etiket"] == "eşit":
        _bekle(K == "1000", "'eşit' okuması 1.000 kategorili dünya için yazıldı")
        c += f"NRA {tr(e['nra']['kati']['ort'])} alıyor. "
        if not yv["nra_referansa_yakin"]:
            c += (f"Düşük sonuç verinin sınırı değil. Akışta {tr(kp['gorulen']['ort'], 0)} kategori görünüyor; NRA ortalama {tr(e['nra']['kavram']['ort'], 0)} kavramda kalıyor "
                  f"ve karşılaşmaların {yuzde(e['nra']['aciklanamayan_pay']['ort'])} açıklanamayan bölgede kalıyor. ")
            ot = e.get("oteki_agac")
            if ot and ot["etiket"]["etiket"] == "NRA daha kötü":
                c += f"Dondurulmuş öteki COBWEB ağacı aynı bellek sınırıyla {tr(ot['kati']['ort'])}"
                if "ek_satir" in e:
                    c += f", bu ölçekte ayrıca ayarlanan COBWEB {tr(e['ek_satir']['K2']['ort'])}"
                c += " veriyor. Düşük doğruluk verinin değil, NRA'nın bu ölçekteki halinin sınırı; NRA bu ölçekte ayarlanmadı. "
        c += (f"Protokolün aynı kavram sayısındaki okumasında COBWEB ile fark eşiğin altında ({tr(k1['ort'])}; COBWEB {n} tohumun "
              f"{_say(t['nra_kati'], t['K1_kati'])} tanesinde daha yüksek).")
    elif k1["etiket"] == "NRA daha iyi":
        c += f"Aynı kavram sayısında NRA, COBWEB'den {tr(k1['ort'])} daha doğru."
    else:
        c += f"Aynı kavram sayısındaki karşılaştırma kararsız (fark {tr(k1['ort'])}, güven aralığı {ga(k1)})."
    return c


# Raporun kapanış paragrafı; sınama sonuçları görüldükten sonra yazıldı (sayı içermez). Dayandığı bulgular
# ``_sonuc_dayanaklari`` içinde tek tek denetlenir.
SONUC_CUMLESI = (
    "**Sonuç.** Bu karşılaştırmada NRA, var olan yöntemlere doğrulukta üstün gelmedi; büyük kavram kümelerinde arama maliyetinde de üstün gelmedi. "
    "Öğrenmede, 100 kategorili dünyada COBWEB/CLASSIT aynı kavram sayısıyla da aynı bellekle de daha doğru. "
    "1.000 kategorili dünyada protokolün etiketi \"eşit\", ama bu etiket denkliği göstermiyor: karşılaştırılan COBWEB ayarı o ölçekte ağaç kuramadı, "
    "dondurulmuş öteki COBWEB ağacı ise aynı bellek sınırıyla NRA'dan çok daha doğru. "
    "Aramada şimdiki tasarım büyük kavram kümelerinde HNSW'den pahalı ve fark ölçekle açılıyor. "
    "Deney kolu skor hesabında HNSW'ye yetişiyor, ama çok daha büyük bir dizinle ve daha hızlı büyüyen bir maliyetle. "
    "NRA'nın öne geçtiği yerler şunlar: kesin rejimin tam aramayla aynı sonucu güvenceyle vermesi ve deney kolunun bunu HNSW'nin yüksek doğruluk noktasından ucuza yapması; "
    "yüz kavram dolayındaki kümelerde sorgu maliyeti (HNSW'ye ve COBWEB + HNSW birleşimine göre); "
    "aynı bellekteki COBWEB ağacına göre çok daha az ve daha az yinelenen kavram tutması. "
    "NRA'nın tabanlarda karşılığı olmayan yetenekleri (çağrışım ve olay belleği, bilinmeyeni sınırla gösterme, dağıtık çalışma) burada ölçülmedi; "
    "değerleri ayrı bir sorudur.")


def _sonuc_dayanaklari(oz) -> None:
    s1, s2 = oz["soru1"], oz["soru2"]
    a, b = s1["100"], s1["1000"]
    _bekle(a["etiket"]["K1"]["etiket"] == "NRA daha kötü" and a["etiket"]["K2"]["etiket"] == "NRA daha kötü", "100 kategoride K1 ve K2: NRA daha kötü")
    _bekle(b["hukum"] == "eşit" and not b["yontem_veri"]["nra_referansa_yakin"], "1.000 kategoride eşit ve referanstan uzak")
    _bekle(b["K2"]["kokte_kalan"]["kilitli_tohum"] >= len(b["tohumlar"]) // 2 and b["oteki_agac"]["etiket"]["etiket"] == "NRA daha kötü",
           "1.000 kategoride K2 ayarı kökte kilitli; dondurulmuş öteki ağaç NRA'dan daha doğru")
    _bekle(a["yardimci"]["K2"]["yinelenen_oran"]["etiket"] == "NRA daha iyi" and a["K2"]["kavram"]["ort"] > 5 * a["nra"]["kavram"]["ort"],
           "K2 ağacı NRA'dan çok daha fazla ve daha çok yinelenen kavram tutuyor")
    o = s2["olcek"]
    U, D = o["10000"]["nra"]["U"], o["10000"]["nra"]["D"]
    ue = s2["us_etiket"]
    _bekle(U["etiket"]["A"]["etiket"] == "NRA daha kötü" and U["etiket"]["B"]["etiket"] == "NRA daha kötü", "10.000 kavramda NRA-Ü iki birimde daha kötü")
    _bekle(ue["U|A|n95"]["etiket"] == "NRA daha kötü" and ue["D|A|n95"]["etiket"] == "NRA daha kötü", "iki düzenin üssü HNSW'ninkinden büyük")
    _bekle(D["etiket"]["A"]["etiket"] == "eşit", "10.000 kavramda NRA-D skor hesabında eşit")
    _bekle(D["dizin_bellegi"] > 10 * o["10000"]["hnsw"]["bellek"]["ort"], "NRA-D'nin dizini HNSW'ninkinden çok büyük")
    _bekle(all(o[N]["nra"]["D"]["etiket"]["kesin_A"]["etiket"] == "NRA daha iyi" for N in o), "NRA-D kesin rejimi HNSW 0,99 noktasından ucuz")
    _bekle(all(o["100"]["nra"][k]["etiket"]["A"]["etiket"] == "NRA daha iyi" for k in ("U", "D")), "100 kavramda NRA daha ucuz")
    _bekle(all(o[N]["nra"][k]["kesin"]["recall"]["ort"] == 1.0 and o[N]["nra"][k]["kesin"]["rakip_tam"]["ort"] == 1.0 for N in o for k in ("U", "D")),
           "kesin rejim her sorguda tam aramayla aynı")


# ---------------------------------------------------------------------------
def baslik(oz, d) -> str:
    return f"""# NRA v0.1 — Karşılaştırma Raporu

Var olan yöntemlerle karşılaştırma: COBWEB/CLASSIT, HNSW ve ikisinin birleşimi (şartname 15.3)

| Alan | Değer |
|---|---|
| Şartname | `NRA_v0.1_Sozlesme.md`, sürüm 0.1.0 (dondurulmuş) |
| Protokol | `src/comparison/PROTOCOL.md`; kullanıcı 16 Kasım 2026'da onayladı. Eşikler ve okuma kuralları koşulardan önce orada yazıldı |
| NRA | `nra/` paketi, değiştirilmeden; parametreleri donmuş |
| Taban kodu | `src/comparison/` (COBWEB/CLASSIT, HNSW, çevirici, ölçüler) |
| Sonuçlar | `results/comparison/` |
| Tohumlar | Geliştirme 1000–1003; sınama 9000–9009 (ilk ve tek kullanım) |
| Seçimlerin dondurulması | {d['donduruldu']} |
| Tarih | 16 Kasım 2026 |

Bu rapor, NRA'nın şimdiye kadar yapılmamış olan karşılaştırmasını anlatır. Sonuçlar olduğu gibi verilmiştir. Sınamadan sonra hiçbir ayar değiştirilmedi ve hiçbir sonuç görülüp yeniden koşulmadı."""


def sinirlar(oz, d) -> str:
    e = oz["soru1"]["100"]
    esleme = (f"- Eşleme kuralı bir kavramı, alt ağına yazılan karşılaşmaların en kalabalık kategorisine eşler. Bir iç kategorinin kavramı böylece çoğu kez bir alt kategoriye eşlenir "
              "ve o iç kategoriden gelen sondalar yanlış sayılır. Etiketleri bilen referansta bu kural tek başına doğruluğu düşürüyor: 100 kategorili dünyada kimlik eşlemesiyle "
              f"{tr(e['etiketli_kimlik']['kati']['ort'])}, çoğunluk eşlemesiyle {tr(e['etiketli_cogunluk']['kati']['ort'])}. Kural bütün yöntemlere aynı uygulandı; NRA raporundaki tanım değiştirilmedi.")
    return f"""## 7. Sınırlar

**Verinin sınırları**

- Bütün ölçümler yapay bir dünyadan gelir: 16 elle tanımlı özellik, hiyerarşik kategoriler. Gerçek veriye ya da embedding'lere genellenemez.
- NRA'nın kendi öğrendiği graflar küçüktür (yüz dolayında kavram). Büyük ölçekte yalnızca arama karşılaştırılabildi, o da hazır kurulmuş graflarda.

**Ölçünün sınırları**

- Doğruluk ölçüsü çok sayıda küçük düğüm tutan yöntemi ödüllendirir: küçük ve saf bir düğüm doğru eşlenir. "Eşit bellek" okumasında COBWEB bundan yararlanır; bu yüzden kavram sayısı ve yinelenen kavram oranı doğruluğun yanında verildi.
- DCR'nin tanımı, bir kategorinin üst ve alt düzeydeki iki düğümünü "gereksiz" sayar. Bir ağaç bundan yapısı gereği zarar görür. Tanım değiştirilmedi.
{esleme}
- Ortak puanlayıcı NRA'nın olasılık modelidir. COBWEB'e haksızlık edip etmediği yalnızca COBWEB'in kendi sınıflandırması satırıyla denetlendi.
- Etiketli referans bir üst sınır değildir; kategori başına tek kavram tutar. Daha ince bölen bir yöntem onu geçebilir; 100 kategorili dünyada COBWEB geçti. Protokoldeki "1 − R veriden ve ölçüden gelir" okuması bu yüzden verinin payını olduğundan büyük gösterir.
- Doğruluk eşiği (± 0,05) mutlak farktır. Doğrulukların çok düşük olduğu 1.000 kategorili dünyada oransal olarak büyük farklar "eşit" etiketini alır.
- Maliyet eşiği (1,25) NRA-D'nin 10.000 kavramdaki skor hesabı oranına çok yakın düştü; o etiket eşiğin yerine duyarlıdır.
- Öğrenme maliyetinin ortak bir sayacı yok. İşlemci süresi iki Python uygulamasını karşılaştırır ve koşular sırasında makine başka işlerle paylaşıldı; yalnızca büyüklük sırası için okunmalıdır.
- "Düğüm açma" birimi HNSW için komşu kopyası varsayımına dayanır. NRA'nın mesaj, atlama ve tur ölçülerinin HNSW'de karşılığı yoktur; koordinasyon maliyeti karşılaştırılamadı.

**Tabanların sınırları**

- İki taban da bu iş için yazılmış koddur. İkisi de hazır kütüphanelerle çapraz denetlendi (Bölüm 2.2), ama denetim yalnızca kütüphanenin yapabildiği kipleri kapsar: COBWEB'de `cutoff` = 0, HNSW'de Öklid uzaklığı.
- COBWEB sıraya duyarlıdır; tek bir sırayla ölçüldü (akışın sırası).
- CLASSIT'in `cutoff` kuralı makalede formül olarak verilmiyor. İki okuma denendi; başka okumalar olabilir.
- HNSW dizini akışın sonunda bir kez kuruldu. Kavramlar değişirken dizini güncel tutmanın maliyeti ölçülmedi; bu, birleşimin lehinedir.
- HNSW metrik olmayan bir skorla arandı. Başka bir köprü daha iyi ya da daha kötü sonuç verebilir.
- HNSW'nin seçim kuralı kurulum maliyetine bakmaz. Seçilen ayarın kurulumu çok pahalıdır (Bölüm 4); kurulum maliyetini de gözeten bir kural başka bir ayar seçerdi.

**Eşitliğin sınırları**

- NRA 1.000 kategorili dünyada ayarlanmadı; asıl karşılaştırmada COBWEB de ayarlanmadı. O ölçekteki sonuç, iki yöntemin de küçük ölçekte seçilmiş ayarlarla ne yaptığını gösterir. COBWEB'in K2 ayarı o ölçekte çoğu tohumda ağaç kuramadı; o satırdaki "eşit" etiketi bir denklik göstergesi olarak okunmamalı (Bölüm 3).
- "Eşit kavram sayısı" okumasında COBWEB'in ağacı daha çok düğümle öğrenilir, sonra indirilir. "Aynı sayıda kavramla öğrenme" değil, "aynı sayıda kavramla okuma"dır. 1.000 kategorili dünyada bu ağaç öğrenme sırasında NRA'nın öğrenme belleğini de aştı.
- Aramada HNSW'nin belleği NRA-Ü'nün dizin belleğiyle sınırlandı. NRA-D'nin dizin belleği bunun çok üstündedir; skor hesabı karşılaştırmasında NRA-D, HNSW'den çok daha fazla dizin belleği kullanır.
- NRA'nın tabanlarda karşılığı olmayan işlevleri (çağrışım ve olay belleği, mesajlaşma) öğrenme süresine dahildir; taban yöntemler bu işleri yapmaz.

**Bu karşılaştırmanın yanıtlamadığı sorular**

- NRA gerçek algılayıcı verisinde ya da embedding'lerde var olan yöntemlere göre nerede durur?
- 10.000 kavramın ötesinde ne olur?
- Burada olmayan yöntemler (çevrimiçi kümeleme, ağaç tabanlı kesin arama yapıları, başka yaklaşık arama dizinleri) NRA'ya göre nerede durur?
- NRA'nın tabanlarda karşılığı olmayan yetenekleri ne kadar değerlidir?
- NRA'nın parametreleri büyük ölçekte ayarlansaydı sonuç değişir miydi?"""


def dosyalar(oz, d) -> str:
    return """## 8. Dosyalar ve yeniden üretim

| Yer | İçerik |
|---|---|
| `src/comparison/PROTOCOL.md` | Onaylanan protokol; Ek C'de uygulama ayrıntıları ve doğrulama sonuçları |
| `src/comparison/cobweb.py`, `hnsw.py` | Tabanlar |
| `src/comparison/transform.py`, `metrics.py` | Hiyerarşiyi NRA biçimli grafa çeviren kod; ortak puanlayıcı, bellek sayımı, etiketler |
| `src/comparison/jobs.py`, `run.py`, `run2.py`, `selection.py`, `seeds.py` | Deney işleri, yürütücü, geliştirme seçim kuralları, tohum kümeleri |
| `src/comparison/pre_merge.py`, `hnsw_test_remaining.py` | Yardımcı yürütücüler: birleşim işinin geliştirmedeki ön koşusu (Ek C-22); HNSW sınama işlerinin ikinci yürütücüsü (Bölüm 6) |
| `src/comparison/summary.py` | Dosya özetleri (SHA-256) |
| `src/comparison/analysis.py`, `tables.py`, `write_report.py`, `report_text.py` | Çözümleme ve bu raporun üreticisi |
| `src/comparison/audit.py` | Bağımsız denetim: başlıca sayıları ham dosyalardan yeniden hesaplar, disiplin koşullarını sınar |
| `src/comparison/tests/` | 22 birim sınaması |
| `src/comparison/crosscheck/` | Kütüphanelerle çapraz denetim betikleri |
| `src/comparison/_vendor/` | Çapraz denetim için kurulan iki paket (`faiss-cpu`, `concept_formation`); silinebilir |
| `src/comparison/smoke/` | Protokol yazılırken ve kod denenirken kullanılan duman betikleri |
| `results/comparison/verification/` | Çapraz denetim ve düzenek doğrulaması çıktıları |
| `results/comparison/development/` | Geliştirme koşularının bütün çıktıları (seçilmeyen ayarlar dahil) |
| `results/comparison/frozen_choices.json` | Dondurulan seçimler, çalışma noktaları, geliştirme günlüğü, dosya özetleri |
| `results/comparison/test/` | Sınama koşularının tohum başına çıktıları. `summary.json` bu rapordaki sınama sayılarının kaynağıdır; `summary_first.json` dondurulmuş çözümleme kodunun ilk çıktısı, `independent_audit.json` bağımsız denetimin dökümüdür |

Yeniden üretim (koşular `PYTHONDONTWRITEBYTECODE=1` ile yapıldı):

```bash
python -m pytest src/comparison/tests -q
```

```bash
python -m comparison.analysis
```

```bash
python -m comparison.audit
```

```bash
python -m comparison.write_report
```

Sınama koşuları `python -m comparison.run` adımlarıyla yapıldı (adımlar `run.py` ve `run2.py` başında yazılı). Sınama tohumları artık görülmüştür; aynı tohumlarda yeniden koşmak yeni bir sınama sayılmaz."""


# ---------------------------------------------------------------------------
def yontem(oz, d, dg) -> str:
    cc, ch, dd = dg["capraz_cobweb"], dg["capraz_hnsw"], dg["duzenek_dogrulamasi"]
    tam = [r for r in cc if r["bolen"] == "boyut" and r["p_bilinmeyen"] == 0.0]
    eks_k = next(r for r in cc if r["bolen"] == "gozlenen")
    eks_p = next(r for r in cc if r["bolen"] == "boyut" and r["p_bilinmeyen"] > 0)
    hs = []
    for r in ch:
        if r["veri"].startswith("kavram_merkezleri"):
            f = next(x for x in r["faiss"] if x["ef"] == 16)
            b = next(x for x in r["benim_budanan_tutulur"] if x["ef"] == 16)
            hs.append([f"`M` = {r['M']}", tr(f["recall"]), tr(f["uzaklik"], 0), tr(b["recall"]), tr(b["uzaklik"], 0)])
    h = d["hnsw"]
    nok = []
    for N in ("100", "1000", "10000"):
        nn = d["nra_noktalari"][N]
        nok.append([tr(int(N)), h["noktalar"][N]["ef95"] or "–", h["noktalar"][N]["ef99"] or "–",
                    nn["U"]["b95"], nn["D"]["b95"]])
    cw = d["cobweb"]
    yol = "en kalabalık düğümler" if cw["K1"]["yol"] == "kalabalik" else "kesit"
    kesin_notu = ('\n\n"kesin": hiçbir bütçe hedefe ulaşmadı; kesin rejim kullanılır.'
                  if any("kesin" in (str(r[3]), str(r[4])) for r in nok) else "")
    hb = d.get("hnsw_B") or {}
    ikinci = (f"\n| HNSW, ikinci ayar (Ek C-20) | {hnsw_ayar_metni(hb['ad'])} | Komşu kopyalarıyla belleği NRA-D'nin dizin belleğini aşmayanlar içinde, "
              "10.000 kavramda 0,95 noktasında açılan düğüm sayısı en düşük olan |") if hb.get("ad") and hb["ad"] != h["ad"] else ""
    return f"""## 2. Ne karşılaştırıldı, nasıl

### 2.1 Düzenler

| Kısaltma | Düzen |
|---|---|
| NRA-Ü | Şimdiki tasarım: kutu zarfı, düzey düzey arama (şartname 0.1.0) |
| NRA-D | Deney kolu: sıkı zarf (128 bölme) ve tur başına en iyi 8 dal (0.2 taslağında 14.12, onay bekliyor) |
| Tam arama | Bütün kavramların kanıtı hesaplanır; doğruluğun ölçütüdür |
| COBWEB | COBWEB/CLASSIT ile kurulan hiyerarşi (Fisher 1987; Gennari, Langley ve Fisher 1989) |
| HNSW | Bir kavram kümesi üzerine kurulan HNSW dizini (Malkov ve Yashunin 2020) |
| COBWEB+HNSW | COBWEB'in kurduğu kavramlar üzerinde HNSW araması |

Öğrenmeyi her zaman NRA-Ü yürütür; NRA-D yalnızca bir arama düzenidir.

### 2.2 Tabanların kuruluşu ve doğrulanması

İki taban da bu iş için yazıldı (`src/comparison/cobweb.py`, `src/comparison/hnsw.py`). Nedeni: hazır COBWEB paketinde CLASSIT'in kesme eşiği (`cutoff`) yok, hazır HNSW kütüphaneleri de NRA'nın maskeli kanıtıyla arama yapamıyor. Tabanın zayıf kurulmuş olması NRA'yı haksız yere iyi gösterirdi; bu yüzden ikisi de koşulardan önce hazır kütüphanelerle karşılaştırıldı.

- **COBWEB.** `cutoff` = 0 iken bu işin COBWEB kodu, `concept_formation` (0.3.9) ile aynı veride aynı sırayla **birebir aynı ağacı** kurdu: iki ayrı dünyada {tr(tam[0]['karsilasma'])}'er karşılaşma, {tam[0]['dugum_benim']}/{tam[0]['dugum_kitaplik']} ve {tam[1]['dugum_benim']}/{tam[1]['dugum_kitaplik']} düğüm; ara denetimlerin {tam[0]['ayni_denetim_noktasi']} ve {tam[1]['ayni_denetim_noktasi']} tanesinde aynı. Eksik özellikli veride, kütüphanenin ortalama kuralıyla yine birebir aynı ({eks_k['ortak']}/{eks_k['dugum_kitaplik']} düğüm). Protokoldeki ortalama kuralıyla ağaçlar ayrışıyor ({eks_p['dugum_benim']} ve {eks_p['dugum_kitaplik']} düğüm, {eks_p['ortak']} tanesi ortak); bu yüzden kütüphanenin kuralı da arama uzayına eklendi (protokol Ek C-3).
- **HNSW.** Öklid uzaklığında, 10.000 kavram merkezinde, aynı `M` ve `efConstruction` = 200 ile bu işin HNSW kodu faiss (1.16.0) ile aynı düzeyde (`ef` = 16):

{tablo(["", "faiss: Recall@1", "faiss: uzaklık hesabı / sorgu", "Bu işin kodu: Recall@1", "Bu işin kodu: uzaklık hesabı / sorgu"], hs)}

- **Düzenek.** Görülmüş tohum 2000'de saklanan {len(dd)} sayının {sum(1 for r in dd if r['ayni'])} tanesi birebir üretildi (öğrenilen kavram sayısı, DCR, doğruluk, bölge sayıları, ziyaret, mesaj, atlama ve ötekiler).
- **Birim sınamaları.** 22 sınamanın hepsi geçti. İçlerinde: çevrilen grafta NRA'nın kesin araması her sorguda tam aramayla aynı; hızlı puanlayıcı `nra.metrics.true_accuracy` ile aynı sayıyı veriyor.
- **Koşu içi denetimler.** Her arama işinde toplu tam arama `System.exhaustive` ile, kutu zarfı kolu üretimdeki aramayla; her öğrenme işinde puanlayıcı NRA'nın kendi ölçüm koduyla karşılaştırıldı. Sınama koşularındaki sonuç Bölüm 6'da.

### 2.3 Eşit koşul kuralları

- **Aynı girdi.** Aynı dünya, aynı karşılaşmalar aynı sırayla, aynı sorgular; her karşılaşma bir kez.
- **Aynı puanlama.** Her hiyerarşi NRA biçimli bir grafa çevrilir ve NRA'nın kanıtı, `T_tanı` eşiği ve sonuç seçimiyle puanlanır (şartname 7.5). Puanlayıcının tabana göre ayarlanan parametresi yoktur.
- **Bellek.** Öğrenmede iki okuma. **K1 (eşit kavram sayısı):** COBWEB ağacı, aynı dünyada NRA'nın öğrendiği kavram sayısına indirilir. **K2 (eşit bellek):** ağacın tamamı; belleği NRA'nın öğrenme belleğini aşamaz. Aramada HNSW'nin dizin belleği NRA-Ü'nünkini aşamaz.
- **İşlem.** Arama maliyeti eşit Recall@1'de (0,95) karşılaştırılır. İki birim: **skor hesabı** (NRA'da kanıt hesapları artı tablo kayıtları için sınır hesapları; HNSW'de uzaklığı hesaplanan kavram sayısı) ve **düğüm açma** (NRA'da ziyaret; HNSW'de komşu listesi okunan düğüm, ama yalnızca komşu kopyaları karşılaştırılan NRA kolunun dizin belleğine sığıyorsa; sığmıyorsa skor hesabı sayısı).
- Sınırlar tek yönlüdür: taban NRA'dan çok kaynak kullanamaz.

### 2.4 Geliştirmede seçilen ayarlar

Hepsi yalnızca geliştirme tohumlarında (1000–1003) seçildi ve {d['donduruldu']} tarihinde donduruldu. NRA'nın hiçbir parametresi ayarlanmadı; yalnızca bütçeli rejiminin çalışma noktası seçildi.

| Ne | Seçim | Kural |
|---|---|---|
| HNSW | {hnsw_ayar_metni(h['ad'])} | 10.000 kavramda 0,95 noktasındaki skor hesabı en düşük olan |{ikinci}
| COBWEB, K1 | {cobweb_ayar_metni(cw['K1']['ad'])}; indirme yolu: {yol} | NRA'nın kavram sayısına indirilmiş ağacın doğruluğu en yüksek olan |
| COBWEB, K2 | {cobweb_ayar_metni(cw['K2']['ad'])} | Sınırlara sığan ayarlar içinde ağacın tamamının doğruluğu en yüksek olan |

Çalışma noktaları (geliştirme tohumlarında ortalama Recall@1'i hedefe ulaştıran en küçük değer):

{tablo(["Kavram", "HNSW `ef` (0,95)", "HNSW `ef` (0,99)", "NRA-Ü bütçe (0,95)", "NRA-D bütçe (0,95)"], nok)}{kesin_notu}"""


# ---------------------------------------------------------------------------
def _s1_cumleler(K: str, e: dict) -> list:
    """PROTOKOL 9.2'deki 'yöntem mi, veri mi' cümlelerinden tutanlar ve sonuçların o cümlelere getirdiği kayıtlar."""
    yv, kp = e["yontem_veri"], e["kapsama"]
    k1, k2 = e["etiket"]["K1"], e["etiket"]["K2"]
    t, n = e["tohum_basina"], len(e["tohumlar"])
    R = yv["R"]
    out = [f"Etiketli referansın (öğrenilmiş graflarla aynı eşleme kuralıyla) doğruluğu {tr(R)}. Protokoldeki okuma: kalan {tr(yv['bir_eksi_R'])} "
           "veriden ve ölçüden gelir (akışta görünmeyen kategoriler, iç kategoriler, eşleme kuralı); etiketleri bilen öğrenci de bu kadarını alamıyor."]
    gecen = [(ad, e[a]["kati"]["ort"]) for ad, a in (("aynı kavram sayısıyla", "K1"), ("aynı bellekle", "K2")) if e[a]["kati"]["ort"] > R]
    if gecen:
        out.append("Bu okumaya bir kayıt gerekiyor: etiketli referans bir üst sınır değil. COBWEB onu geçiyor ("
                   + ", ".join(f"{ad} {tr(v)}" for ad, v in gecen) + "). Referans kategori başına tek kavram tutar; kategorileri daha ince bölen bir ağaç, "
                   f"aynı eşleme kuralıyla daha çok sondayı doğru eşleyebiliyor. Verinin payı bu yüzden {tr(yv['bir_eksi_R'])} kadar büyük değil.")
    out.append(f"Verinin ve ölçünün kesin payı: sondaların {yuzde(kp['sonda_gorulmeyen']['ort'])} akışta hiç görünmeyen kategorilerden geliyor. "
               "Bir kavramın eşlendiği kategori, akışta ona yazılan karşılaşmaların çoğunluğudur; bu yüzden bu sondalar öğrenilmiş hiçbir grafta doğru sayılamaz. "
               f"Bu eşleme kuralıyla doğruluğun üst sınırı {tr(1 - kp['sonda_gorulmeyen']['ort'])}.")
    if yv["nra_referansa_yakin"]:
        out.append(f"NRA etiketli referansa yakın (fark {tr(yv['R_eksi_nra'])}): bu dünyada düşük doğruluk esas olarak verinin ve ölçünün sınırı.")
    else:
        out.append(f"NRA etiketli referansın {tr(yv['R_eksi_nra'])} altında (referansın {yuzde(yv['nra_bolu_R'])}).")
    if k1["etiket"] == "NRA daha kötü":
        out.append(f"Aynı kavram sayısıyla COBWEB daha doğru (fark {tr(-k1['ort'])}): farkın en az bu kadarı NRA'nın öğrenmesinden geliyor.")
    elif k1["etiket"] in ("eşit", "NRA daha iyi"):
        c = "Protokoldeki okuma: aynı kavram sayısında NRA, COBWEB'den geride değil; düşük doğruluk bu kavram sayısında yönteme özgü değil."
        if k1["etiket"] == "eşit" and k1["ust"] < 0:
            c += (f" Kayıt: fark eşiğin altında ama sıfır değil ({tr(k1['ort'])}, güven aralığı {ga(k1)}); COBWEB {n} tohumun "
                  f"{_say(t['nra_kati'], t['K1_kati'])} tanesinde daha yüksek.")
        out.append(c)
    else:
        out.append(f"Aynı kavram sayısındaki karşılaştırma kararsız (fark {tr(k1['ort'])}, güven aralığı {ga(k1)}).")
    if k2["etiket"] == "NRA daha kötü":
        kat = e["K2"]["kavram"]["ort"] / e["nra"]["kavram"]["ort"]
        out.append(f"Aynı bellekle COBWEB daha doğru (fark {tr(-k2['ort'])}); bunu NRA'nın {tr(kat, 1)} katı kavramla yapıyor. "
                   "NRA'nın az kavramda kalması yöntemin bir özelliği.")
    return out


def _asim(k: int, n: int, ne: str) -> str:
    if k == 0:
        return f"Hiçbir tohumda {ne.split(' ve ')[0].replace('aştı', 'aşmadı')}."
    return f"{n} tohumun {k} tanesinde {ne}."


def _s1_etiket_okumasi(K: str, e: dict) -> str:
    """Etiketin neye dayandığını gösteren kayıtlar (sınama dosyalarından). Etiketi değiştirmez."""
    kk, ot = e["K2"]["kokte_kalan"], e["oteki_agac"]
    n = len(e["tohumlar"])
    if not kk["kilitli_tohum"] and ot["etiket"]["etiket"] == e["etiket"]["K2"]["etiket"]:
        return ""
    m = []
    if kk["kilitli_tohum"]:
        m.append(f"**K2 satırı.** Dondurulmuş K2 ayarı bu ölçekte {n} tohumun {kk['kilitli_tohum']} tanesinde kökte kilitlendi: {tr(kk['karsilasma'])} karşılaşmanın "
                 f"{tr(kk['kilitli_en_az'])} ile {tr(kk['kilitli_en_cok'])} arası kökte kaldı, hiçbir kavrama girmedi. Neden: en iyi işlemin kategori yararı `cutoff` eşiğinin altında kalınca "
                 "karşılaşma o düğümde bırakılır; kök bu duruma düşünce ağaç büyümez. Bu satır, çalışan bir COBWEB ağacıyla değil, kurulamamış bir ağaçla karşılaştırmadır.")
    tav = e["tavan_kavram_sayisi"]["ort"]
    if e["etiket"]["K1"]["etiket"] == "eşit" and tav < 0.25:
        m.append(f"**K1 satırı.** NRA bu dünyada ortalama {tr(e['nra']['kavram']['ort'], 0)} kavram tutuyor. Her kavram tek bir kategoriye eşlendiği ve sondalar {tr(int(K))} kategoriden "
                 f"eşit olasılıkla çekildiği için, bu kadar kavramla doğruluk en çok {tr(tav)} olabilir. COBWEB {tr(e['K1']['kati']['ort'])}, NRA {tr(e['nra']['kati']['ort'])} alıyor. "
                 f"Eşik (0,05) bu tavanın {yuzde(0.05 / tav)}; bu okumada eşiği aşan bir fark çıkması zaten zordu.")
    m.append("**Dondurulmuş öteki ağaç.** K1 ayarıyla öğrenilen ağacın tamamı da her tohumda ölçüldü ve saklandı (K2 kuralıyla: bellek sınırını aşarsa sınıra indirilir). "
             "Protokol K2 okuması için tek ayar seçtiği için bu satır hükme girmez. "
             f"Sonucu: doğruluk {pm(ot['kati'])} ({tr(ot['kavram']['ort'], 0)} kavram, {tr(ot['kavrami_olan_kategori']['ort'], 0)} kategori; yinelenen kavram oranı {tr(ot['yinelenen_oran']['ort'], 2)}). "
             f"NRA − COBWEB = {tr(ot['etiket']['ort'])} {ga(ot['etiket'])}; aynı eşikle \"{ot['etiket']['etiket']}\". "
             + (f"Bu ağaç {n} tohumun {ot['indirilen_tohum']} tanesinde öğrenme sırasında NRA'nın öğrenme belleğini aştı ve akış sonunda sınıra indirildi."
                if ot["indirilen_tohum"] else "Bu ağaç hiçbir tohumda bellek sınırını aşmadı."))
    return ("**Bu etiketin okunması.** Protokolün etiketi değiştirilmedi. Sınama dosyaları etiketin neye dayandığını gösteriyor:\n\n"
            + "\n".join("- " + x for x in m)
            + f"\n\nBirlikte okununca: \"{e['hukum']}\" etiketi, NRA'nın bu ölçekte COBWEB'e denk öğrendiğini göstermiyor.")


def soru1(oz, d) -> str:
    s1 = oz["soru1"]
    out = ["""## 3. Soru 1 — Öğrenme

Soru: aynı karşılaşma akışında COBWEB/CLASSIT'in kurduğu hiyerarşi, NRA'nın öğrendiğine göre nasıl? NRA'nın düşük doğruluğu yöntemin zayıflığı mı, verinin zorluğu mu?

Birincil ölçü rapordaki ölçüdür: gerçek kategori doğruluğu (b, katı). Bir sonda, en yüksek kanıtlı kavramın kanıtı `T_tanı`'yı geçiyorsa ve o kavramın çoğunluk kategorisi sondanın gerçek kategorisiyse doğru sayılır. Sondalar bütün kategorilerden eşit olasılıkla çekilir (1.000 sonda). Değerler 10 sınama tohumunun ortalaması ± standart sapmasıdır."""]
    for i, (K, e) in enumerate(s1.items(), 1):
        kp = e["kapsama"]
        n_t = len(e["tohumlar"])
        out.append(f"""### 3.{i} {DUNYA_ADI[K]}

Akışta {tr(int(K))} kategorinin ortalama {tr(kp['gorulen']['ort'], 0)} tanesi görünüyor; {tr(kp['gorulen_30']['ort'], 0)} tanesi en az 30 kez. Sondaların {yuzde(kp['sonda_gorulmeyen']['ort'])} akışta hiç görünmeyen kategorilerden, {yuzde(kp['sonda_30dan_az']['ort'])} 30'dan az görünen kategorilerden (hiç görünmeyenler dahil), {yuzde(kp['sonda_ic']['ort'])} iç (yaprak olmayan) kategorilerden geliyor; bu kümeler örtüşür.

{T.soru1_ana(e)}

- K1 ağacı: {cobweb_ayar_metni(e['K1']['ayar'])}; öğrenilen ağaç ortalama {tr(e['K1']['agac_dugum']['ort'], 0)} düğüm, NRA'nın kavram sayısına indirildi. {_asim(e['K1']['bellek_asimi'], n_t, "öğrenme sırasında NRA'nın öğrenme belleğini aştı")}
- K2 ağacı: {cobweb_ayar_metni(e['K2']['ayar'])}; öğrenilen ağaç ortalama {tr(e['K2']['agac_dugum']['ort'], 0)} düğüm. {_asim(e['K2']['bellek_asimi'], n_t, "NRA'nın öğrenme belleğini aştı ve sınıra indirildi")}
- NRA'nın "yanlış mevcut kavram oranı" {pm(e['nra']['yanlis_mevcut'], 2)} (NRA raporundaki tanım: kavramı olmayan bir kategoriden gelip güçlü bölgede bir kavrama yazılan karşılaşmalardan, o kategoriye ya da atasına karşılık gelmeyen bir kavrama yazılanların oranı). Karşılaşmaların {yuzde(e['nra']['aciklanamayan_pay']['ort'])} açıklanamayan bölgede kaldı. Bu iki ölçünün COBWEB'de karşılığı yok.
- COBWEB öğrenirken karşılaşma başına ortalama {tr(e['K2']['skor_hesabi_karsilasma']['ort'], 0)} düğüm skoru hesapladı (K2 ağacı).
- Dondurulmuş öteki ağaç (hükme girmez): K1 ayarıyla öğrenilen ağacın tamamı, K2 kuralıyla ölçüldü. Doğruluk {pm(e['oteki_agac']['kati'])}; {tr(e['oteki_agac']['kavram']['ort'], 0)} kavram, {tr(e['oteki_agac']['kavrami_olan_kategori']['ort'], 0)} kategori. {_asim(e['oteki_agac']['indirilen_tohum'], n_t, "öğrenme sırasında NRA'nın öğrenme belleğini aştı ve akış sonunda sınıra indirildi")}

{T.soru1_etiket(e)}

**Hüküm ({DUNYA_ADI[K]}): {e['hukum']}.**""")
        okuma = _s1_etiket_okumasi(K, e)
        if okuma:
            out.append(okuma)
        if e["puanlayiciya_bagli"]:
            out.append(f"COBWEB'in kendi sınıflandırması ortak puanlayıcıdan {tr(e['yerel_eksi_ortak']['ort'])} yüksek: hüküm **puanlayıcıya bağlı** işaretlidir; kendi sınıflandırmasıyla karşılaştırma tablonun son satırındadır.")
        else:
            out.append(f"COBWEB'in kendi sınıflandırması ortak puanlayıcıdan yüksek değil (fark {tr(e['yerel_eksi_ortak']['ort'])}); hüküm puanlayıcıya bağlı değil.")
        out.append(f"""Yardımcı ölçüler (hükmü değiştirmez):

{T.soru1_yardimci(e)}

Tohum başına katı doğruluk:

{T.soru1_tohum(e)}""")
        if "ek_satir" in e:
            x = e["ek_satir"]
            ekt = tablo(["Okuma", "Ayar", "Doğruluk (b, katı)", "NRA − COBWEB", "Etiket"],
                        [["K1", cobweb_ayar_metni(x["K1_ayar"]), pm(x["K1"]), f"{tr(x['etiket_K1']['ort'])} {ga(x['etiket_K1'])}", x["etiket_K1"]["etiket"]],
                         ["K2", cobweb_ayar_metni(x["K2_ayar"]), pm(x["K2"]), f"{tr(x['etiket_K2']['ort'])} {ga(x['etiket_K2'])}", x["etiket_K2"]["etiket"]]])
            out.append(f"""**Ek satır — eşit koşul değil.** COBWEB bu dünya boyunda ayrıca seçilmiş bir ayarla da koşuldu (geliştirme tohumlarında, 1.000 kategoride). NRA'ya bu olanak tanınmadı; satır asıl karşılaştırmaya girmez.

{ekt}

K2 ağacı ortalama {tr(x['K2_agac_dugum']['ort'], 0)} düğüm; {x['K2_bellek_asimi']} tohumda bellek sınırını aştı.""")
    out.append(f"### 3.{len(s1) + 1} Yöntem mi, veri mi")
    for K, e in s1.items():
        out.append(f"**{DUNYA_ADI[K]}.**\n\n" + "\n".join(f"- {c}" for c in _s1_cumleler(K, e)))
    out.append(f"### 3.{len(s1) + 2} Okuma")
    out.append(_s1_okuma(s1))
    return "\n\n".join(out)


def _s1_okuma(s1: dict) -> str:
    out = []
    e = s1.get("100")
    if e:
        t, n = e["tohum_basina"], len(e["tohumlar"])
        out.append(
            f"**100 kategori.** COBWEB, NRA'nın kavram sayısına indirildiğinde de aynı bellekle bırakıldığında da NRA'dan daha doğru: "
            f"{n} tohumun {_say(t['nra_kati'], t['K1_kati'])} tanesinde K1'de, {_say(t['nra_kati'], t['K2_kati'])} tanesinde K2'de. "
            f"Aynı sayıda kavramla COBWEB ortalama {tr(e['K1']['kavrami_olan_kategori']['ort'], 0)} kategoriyi karşılıyor, NRA {tr(e['nra']['kavrami_olan_kategori']['ort'], 0)} kategoriyi; "
            f"NRA'nın kavramlarının {yuzde(e['nra']['yinelenen_oran']['ort'])} başka bir kavramla aynı kategoriyi gösteriyor (COBWEB K1'de oran {tr(e['K1']['yinelenen_oran']['ort'], 2)}). "
            f"NRA'da ayrıca karşılaşmaların {yuzde(e['nra']['aciklanamayan_pay']['ort'])} açıklanamayan bölgede kalıyor: karşılaşma anında hiçbir kavrama yazılmıyor.")
        _bekle(all(e["nra"][k]["ort"] < e["K1"][k]["ort"] < e["K2"][k]["ort"] for k in ("esnek", "kati_gorulen30")), "sıra ölçünün öteki biçimlerinde de aynı")
        out.append(
            f"Sıra, ölçünün öteki biçimlerinde de aynı (NRA, COBWEB K1, COBWEB K2): esnek doğrulukta {tr(e['nra']['esnek']['ort'])}, {tr(e['K1']['esnek']['ort'])} ve {tr(e['K2']['esnek']['ort'])}; "
            f"en az 30 kez görülen kategorilerde {tr(e['nra']['kati_gorulen30']['ort'])}, {tr(e['K1']['kati_gorulen30']['ort'])} ve {tr(e['K2']['kati_gorulen30']['ort'])}. "
            "Bu iki biçim için ayrı etiket verilmedi; protokolün birincil ölçüsü katı doğruluktur.")
        out.append(
            f"K2'deki yüksek doğruluğun bir bedeli var. COBWEB orada ortalama {tr(e['K2']['kavram']['ort'], 0)} kavram tutuyor ve bunların {yuzde(e['K2']['yinelenen_oran']['ort'])} "
            f"başka bir kavramla aynı kategoriyi gösteriyor; DCR'si {tr(e['K2']['dcr']['ort'], 2)}. Bu, kategorilerin çok ince parçalara bölünmesidir. "
            f"Yinelenen kavram oranında ve DCR'de NRA açık farkla daha iyi; bu iki ölçü az ve yinelenmeyen kavram isteyen bir kullanım için belirleyici olabilir. "
            f"K1 bu itirazı taşımıyor: orada kavram sayısı eşit ve COBWEB yine daha doğru.")
    e = s1.get("1000")
    if e:
        t, n = e["tohum_basina"], len(e["tohumlar"])
        k1 = e["etiket"]["K1"]
        out.append(
            f"**1.000 kategori.** Protokolün iki satırında da doğruluk çok düşük: NRA {tr(e['nra']['kati']['ort'])}, COBWEB K1'de {tr(e['K1']['kati']['ort'])}, K2'de {tr(e['K2']['kati']['ort'])}; "
            f"etiketleri bilen referans {tr(e['etiketli_cogunluk']['kati']['ort'])}. Etiket \"{e['hukum']}\", çünkü farklar ± 0,05 eşiğinin içinde; "
            f"etiketin neye dayandığı yukarıda, o dünyanın bölümünde yazıldı. K1'deki fark küçük ama tutarlı: COBWEB {n} tohumun {_say(t['nra_kati'], t['K1_kati'])} tanesinde NRA'nın üstünde "
            f"(fark {tr(k1['ort'])}, güven aralığı {ga(k1)}). Eşik mutlak fark olarak yazıldı; doğrulukların bu kadar düşük olduğu bir ölçekte oransal fark büyük: "
            f"COBWEB'in K1 doğruluğu NRA'nınkinin {tr(e['K1']['kati']['ort'] / e['nra']['kati']['ort'], 1)} katı.")
        out.append(
            f"K2'de COBWEB'in 100 kategoride seçilmiş ayarı bu ölçekte çöküyor: {n} tohumun {e['K2']['kokte_kalan']['kilitli_tohum']} tanesinde kökte kilitleniyor. "
            f"Ağaç ortalama {tr(e['K2']['agac_dugum']['ort'], 0)} düğümde kalıyor "
            f"(tohumdan tohuma {tr(min(t['K2_kavram']))} ile {tr(max(t['K2_kavram']))} arasında) ve doğruluk tohumdan tohuma çok oynuyor. "
            f"K1 ağacı ise tersine büyüyor: öğrenme sırasında ortalama {tr(e['K1']['agac_dugum']['ort'], 0)} düğüm tuttu ve {n} tohumun {e['K1']['bellek_asimi']} tanesinde "
            f"NRA'nın öğrenme belleğini aştı; sonra NRA'nın kavram sayısına indirildi. Yani bu ölçekte K1, \"aynı sayıda kavramla okuma\"dır, \"aynı bellekle öğrenme\" değil.")
        ot, kp = e["oteki_agac"], e["kapsama"]
        _bekle(ot["etiket"]["etiket"] == "NRA daha kötü" and ot["indirilen_tohum"] == n, "1.000 kategoride öteki ağaç NRA'dan daha doğru ve her tohumda belleğe indirildi")
        out.append(
            f"NRA'nın bu ölçekteki asıl sınırı kavram sayısı: akışta {tr(kp['gorulen']['ort'], 0)} kategori görünüyor, NRA ortalama {tr(e['nra']['kavram']['ort'], 0)} kavram kuruyor "
            f"ve karşılaşmaların {yuzde(e['nra']['aciklanamayan_pay']['ort'])} açıklanamayan bölgede kalıyor. Dondurulmuş öteki COBWEB ağacı {tr(ot['kavrami_olan_kategori']['ort'], 0)} kategoriyi karşılıyor "
            f"ve {tr(ot['kati']['ort'])} veriyor. Bunu {tr(ot['kavram']['ort'], 0)} kavramla (yinelenen kavram oranı {tr(ot['yinelenen_oran']['ort'], 2)}) ve öğrenme sırasında NRA'dan fazla bellek kullanarak yapıyor. "
            "Az ve yinelenmeyen kavram isteyen bir kullanım için bu bir bedeldir; doğruluk farkı ise çok büyük.")
        if "ek_satir" in e:
            x = e["ek_satir"]
            out.append(
                f"Ek satır, 1.000 kategorideki düşük sonucun yalnızca veriden gelmediğini gösteriyor: COBWEB bu ölçekte ayrıca ayarlanınca aynı bellekle {tr(x['K2']['ort'])} veriyor. "
                f"Bu eşit koşul değildir; NRA bu ölçekte ayarlanmadı ve ayarlansaydı ne olacağı ölçülmedi. Rapor 9.5'in \"δ_ayır 100 kategorili geliştirme dünyasında seçildi\" notu aynı soruya işaret ediyor.")
    return "\n\n".join(out)


# ---------------------------------------------------------------------------
def _yedek_nokta_cumlesi(oz) -> str:
    """Donmuş çalışma noktası sınamada hedefin altında kaldıysa kullanılan yedek kuralın dökümü."""
    kayan = []
    for N, e in oz["soru2"]["olcek"].items():
        adaylar = [(f"NRA-Ü, {tr(int(N))} kavram", e["nra"]["U"]["nokta95"]), (f"NRA-D, {tr(int(N))} kavram", e["nra"]["D"]["nokta95"]),
                   (f"HNSW (0,95), {tr(int(N))} kavram", e["hnsw"]["nokta95"]), (f"HNSW (0,99), {tr(int(N))} kavram", e["hnsw"]["nokta99"])]
        if "hnsw_B" in e:
            adaylar.append((f"HNSW ikinci ayar, {tr(int(N))} kavram", e["hnsw_B"]["nokta95"]))
        kayan += [ad for ad, n in adaylar if n["kullanilan"] != n["donmus"]]
    for K, e in oz["soru3"].items():
        for kume, h in e["hucre"].items():
            for arm in ("nra_U", "nra_D", "hnsw"):
                n = h[arm]["nokta95"]
                if n["kullanilan"] != n["donmus"]:
                    kayan.append(f"Soru 3, {DUNYA_ADI[K]}, {kume}/{arm}")
    if not kayan:
        return "Sınamada donmuş noktaların hepsi hedefe ulaştı; yedek kural hiç kullanılmadı (Soru 3'ün noktaları dahil)."
    return "Yedek kural şu noktalarda kullanıldı: " + "; ".join(kayan) + "."


def _s2_okuma(s2: dict) -> str:
    o = s2["olcek"]
    e1, e2, e3 = o["100"], o["1000"], o["10000"]
    U, D, H = e3["nra"]["U"], e3["nra"]["D"], e3["hnsw"]
    eU, eD = U["etiket"], D["etiket"]
    us, ue = s2["us"], s2["us_etiket"]
    out = []

    # --- şimdiki tasarım ---
    _bekle(eU["A"]["etiket"] == "NRA daha kötü" and eU["B"]["etiket"] == "NRA daha kötü", "10.000 kavramda NRA-Ü iki birimde de daha kötü")
    bU = U["nokta95"]["kullanilan"]
    alt = str(BUTCELER[BUTCELER.index(int(bU)) - 1])
    _bekle(U["egri"][alt]["recall"] < 0.5 and U["n95"]["A"]["ort"] > 0.97 * U["kesin"]["A"]["ort"], "NRA-Ü'nün 0,95 noktası kesin rejime çok yakın")
    out.append(
        f"**Şimdiki tasarım (NRA-Ü).** 10.000 kavramda HNSW'den açık farkla pahalı: 0,95 Recall@1 için sorgu başına {tr(U['n95']['A']['ort'], 0)} skor hesabı yapıyor, "
        f"HNSW {tr(H['n95']['A']['ort'], 0)}. İki birimde de eşiğin ötesinde (oranlar {tr(eU['A']['oran'], 2)} ve {tr(eU['B']['oran'], 2)}). "
        f"Bu düzende bütçeli rejim bir kazanç sağlamıyor: 0,95 noktasının maliyeti kesin rejiminkiyle neredeyse aynı ({tr(U['n95']['A']['ort'], 0)} ve {tr(U['kesin']['A']['ort'], 0)} skor hesabı). "
        f"Izgaranın bir alt bütçesinde ({alt} ziyaret) Recall@1 {tr(U['egri'][alt]['recall'])} oluyor.")

    # --- deney kolu ---
    _bekle(eD["A"]["etiket"] == "eşit" and eD["A"]["alt"] > 1.0, "10.000 kavramda NRA-D skor hesabında eşit, güven aralığı 1'in üstünde")
    out.append(
        f"**Deney kolu (NRA-D).** Sıkı zarf ve en iyi dal sırası farkın çoğunu kapatıyor: {tr(D['n95']['A']['ort'], 0)} skor hesabı, HNSW {tr(H['n95']['A']['ort'], 0)}. "
        f"Oran {tr(eD['A']['oran'], 2)}; 1,25 eşiğinin altında kaldığı için etiket \"eşit\". Güven aralığının tamamı 1'in üstünde ({ga(eD['A'], 2)}): "
        f"NRA-D bu ölçekte HNSW'den yaklaşık %{tr(100 * (eD['A']['oran'] - 1), 0)} daha fazla skor hesabı yapıyor. "
        "\"Eşit\" burada \"fark önceden yazılmış eşiğin altında\" demektir; \"fark yok\" demek değildir.")
    ik = D.get("ikinci_ayar")
    hb = e3.get("hnsw_B")
    _bekle(eD["B"]["etiket"] == "NRA daha iyi" and D["hnsw_birim_B"].startswith("skor hesabı"), "NRA-D düğüm açmada daha iyi; HNSW skor hesabıyla sayıldı")
    _bekle(bool(ik) and bool(hb) and ik["B"]["etiket"] == "NRA daha kötü" and ik["A"]["etiket"] == "eşit" and ik["hnsw_birim_B"].startswith("açılan düğüm"),
           "ikinci HNSW ayarıyla NRA-D: skor hesabı eşit, düğüm açma NRA daha kötü")
    out.append(
        f"Düğüm açma biriminde etiket \"NRA daha iyi\": NRA-D sorgu başına {tr(D['n95']['B']['ort'], 0)} düğüm açıyor, HNSW {tr(H['n95']['A']['ort'], 0)} sayılıyor. "
        "Bu sonuç HNSW'nin nasıl sayıldığına bağlı. Seçilen HNSW ayarı, komşu kopyalarıyla birlikte kavram başına "
        f"{tr(H['bellek_kopyali']['ort'], 0)} sayı tutardı; NRA-D'nin dizin belleği {tr(D['dizin_bellegi'], 0)} sayı. Kopyalar sığmadığı için HNSW bu birimde skor hesabı sayısıyla sayıldı "
        f"(gerçekte sorgu başına {tr(H['n95']['B']['ort'], 1)} düğüm açıyor). Kopyaları sığan ikinci ayarda ({tr(hb['bellek_kopyali']['ort'], 0)} sayı) HNSW sorgu başına "
        f"{tr(hb['n95']['B']['ort'], 1)} düğüm açıyor ve oran {tr(ik['B']['oran'], 2)} oluyor: NRA daha kötü. Skor hesabında ikinci ayar da aynı etiketi veriyor "
        f"(oran {tr(ik['A']['oran'], 2)}, eşit). Yani NRA-D'nin düğüm açmadaki üstünlüğü, HNSW'ye NRA-D'ninki kadar dizin belleği tanınınca tersine dönüyor; bu birimdeki hüküm sağlam değil.")

    # --- bellek ---
    kat = D["dizin_bellegi"] / H["bellek"]["ort"]
    _bekle(kat > 10, "NRA-D'nin dizin belleği HNSW'nin bağlantı belleğinin 10 katından fazla")
    out.append(
        f"**Dizin belleği.** Kavram başına NRA-D {tr(D['dizin_bellegi'], 0)}, NRA-Ü {tr(U['dizin_bellegi'], 0)}, HNSW'nin bağlantıları {tr(H['bellek']['ort'], 0)} sayı tutuyor. "
        "Protokol HNSW'nin belleğini NRA-Ü'nünkiyle sınırladı. Bu yüzden skor hesabı karşılaştırmasında NRA-D, HNSW'nin yaklaşık "
        f"{tr(kat, 0)} katı dizin belleği kullanıyor; NRA-D'nin HNSW'ye yetişmesi bu bellekle birlikte okunmalı.")

    # --- küçük ölçekler ---
    _bekle(all(e1["nra"][k]["etiket"][b]["etiket"] == "NRA daha iyi" for k in ("U", "D") for b in ("A", "B")), "100 kavramda iki düzen iki birimde de daha iyi")
    _bekle(e2["nra"]["U"]["etiket"]["A"]["etiket"] == "NRA daha kötü" and e2["nra"]["D"]["etiket"]["A"]["etiket"] == "eşit", "1.000 kavramda NRA-Ü daha kötü, NRA-D eşit (skor hesabı)")
    out.append(
        f"**Küçük ölçekler.** 100 kavramda iki NRA düzeni de HNSW'den ucuz (skor hesabı oranları {tr(e1['nra']['U']['etiket']['A']['oran'], 2)} ve {tr(e1['nra']['D']['etiket']['A']['oran'], 2)}). "
        f"Nedeni HNSW'nin küçük bir kümede kazandıracak bir şeyinin olmaması: 10.000 kavram için seçilen ayar 100 kavramın {tr(e1['hnsw']['n95']['A']['ort'], 0)} tanesini değerlendiriyor. "
        f"1.000 kavramda NRA-Ü, HNSW'nin {tr(e2['nra']['U']['etiket']['A']['oran'], 2)} katı skor hesabı yapıyor (NRA daha kötü); NRA-D eşit (oran {tr(e2['nra']['D']['etiket']['A']['oran'], 2)}).")

    # --- büyüme ---
    _bekle(ue["U|A|n95"]["etiket"] == "NRA daha kötü" and ue["D|A|n95"]["etiket"] == "NRA daha kötü", "0,95 noktalarında iki düzenin üssü HNSW'ninkinden büyük")
    oran = {k: [o[N]["nra"][k]["etiket"]["A"]["oran"] for N in ("100", "1000", "10000")] for k in ("U", "D")}
    _bekle(all(oran[k][0] < oran[k][1] < oran[k][2] for k in ("U", "D")), "oran ölçekle artıyor")
    aD = [o[N]["nra"]["D"]["n95"]["A"]["ort"] for N in ("100", "1000", "10000")]
    aH = [o[N]["hnsw"]["n95"]["A"]["ort"] for N in ("100", "1000", "10000")]
    out.append(
        "**Büyüme.** Oran ölçek büyüdükçe NRA aleyhine artıyor (100, 1.000 ve 10.000 kavramda): "
        f"NRA-Ü'de {tr(oran['U'][0], 2)}, {tr(oran['U'][1], 2)}, {tr(oran['U'][2], 2)}; NRA-D'de {tr(oran['D'][0], 2)}, {tr(oran['D'][1], 2)}, {tr(oran['D'][2], 2)}. "
        f"Büyüme üsleri aynı şeyi söylüyor: 0,95 noktalarında NRA-Ü {tr(us['nra|U|A|n95']['ort'], 2)} (doğrusala yakın), NRA-D {tr(us['nra|D|A|n95']['ort'], 2)}, HNSW {tr(us['hnsw|-|A|n95']['ort'], 2)}. "
        f"İki düzenin üssü de HNSW'ninkinden eşiğin ötesinde büyük (Δα {tr(ue['U|A|n95']['ort'], 2)} ve {tr(ue['D|A|n95']['ort'], 2)}). "
        "Bu eğilim sürerse NRA-D 10.000 kavramın ötesinde skor hesabında da geride kalır; bu ölçülmedi. Üsler üç ölçekten hesaplandı ve yalnızca bu aralık için geçerli.")
    out.append(
        f"Ortalamalardan bakınca NRA-D'nin eğimi aralığın ikinci yarısında azalıyor: 100'den 1.000 kavrama {tr(_egim(aD[0], aD[1]), 2)}, 1.000'den 10.000 kavrama {tr(_egim(aD[1], aD[2]), 2)} "
        f"(HNSW'de {tr(_egim(aH[0], aH[1]), 2)} ve {tr(_egim(aH[1], aH[2]), 2)}). Bu, protokolde yazılı olmayan, sonradan bakılmış bir ayrıntıdır; hükme girmez.")

    # --- yüksek doğruluk ---
    _bekle(all(o[N]["nra"]["D"]["etiket"]["kesin_A"]["etiket"] == "NRA daha iyi" for N in o), "NRA-D kesin rejimi üç ölçekte HNSW 0,99 noktasından ucuz")
    _bekle(eU["kesin_A"]["etiket"] == "NRA daha kötü" and ue["D|A|kesin"]["etiket"] == "eşit", "NRA-Ü kesin rejimi HNSW 0,99'dan pahalı; NRA-D'nin üssü eşit")
    out.append(
        "**Yüksek doğruluk.** NRA'nın kesin rejimi HNSW'nin 0,99 noktasıyla karşılaştırılınca tablo NRA-D lehine dönüyor. "
        f"10.000 kavramda NRA-D {tr(D['kesin']['A']['ort'], 0)} skor hesabıyla tam aramanın sonucunu veriyor; HNSW {tr(H['n99']['recall']['ort'])} Recall@1 için {tr(H['n99']['A']['ort'], 0)} skor hesabı yapıyor "
        f"(oran {tr(eD['kesin_A']['oran'], 2)}: NRA daha iyi; üç ölçekte de böyle). Bu karşılaştırmada üsler eşit (Δα {tr(ue['D|A|kesin']['ort'], 2)}). "
        f"NRA-Ü'nün kesin rejimi ise HNSW'nin 0,99 noktasından da pahalı (oran {tr(eU['kesin_A']['oran'], 2)}).")
    g = D["egri"]
    bD = D["nokta95"]["kullanilan"]
    i = BUTCELER.index(int(bD))
    b1, b2, b3 = str(BUTCELER[i - 1]), str(BUTCELER[i - 2]), str(BUTCELER[i - 3])
    ef1 = str(EFLER[0])
    _bekle(g[b3]["recall"] < 0.5 and H["egri"][ef1]["recall"] > 0.6, "NRA-D'nin eğrisi dik, HNSW'ninki yumuşak")
    out.append(
        f"İki yöntemin eğrileri farklı biçimde. HNSW'de doğruluk `ef` ile yavaş yavaş artıyor: en küçük değerde (`ef` = {ef1}) bile Recall@1 {tr(H['egri'][ef1]['recall'])}. "
        f"NRA'nın bütçeli rejiminde bütçe kesin aramanın gerektirdiğinin altına inince doğruluk hızla düşüyor: NRA-D'de bütçe {bD} iken {tr(g[bD]['recall'])}, "
        f"{b1} iken {tr(g[b1]['recall'])}, {b2} iken {tr(g[b2]['recall'])}, {b3} iken {tr(g[b3]['recall'])}. Bu yüzden NRA-D'nin 0,95 noktası kesin rejiminden çok ucuz değil "
        f"({tr(D['n95']['A']['ort'], 0)} ve {tr(D['kesin']['A']['ort'], 0)} skor hesabı); HNSW'de 0,95 noktası 0,99 noktasının yaklaşık üçte biri "
        f"({tr(H['n95']['A']['ort'], 0)} ve {tr(H['n99']['A']['ort'], 0)}).")
    _bekle(0.25 < H["n95"]["A"]["ort"] / H["n99"]["A"]["ort"] < 0.40, "HNSW'nin 0,95 noktası 0,99 noktasının yaklaşık üçte biri")

    # --- kurulum ---
    ku, ku2 = H["kurulum_uzaklik"]["ort"], hb["kurulum_uzaklik"]["ort"]
    _bekle(ku > 10 * e3["kavram"] and ku2 < e3["kavram"], "asıl HNSW ayarının kurulumu bütün çiftleri hesaplamaktan pahalı; ikinci ayarınki değil")
    out.append(
        "**Kurulum.** HNSW'nin seçim kuralı yalnızca sorgu maliyetine bakıyordu ve kurulumu çok pahalı bir ayar seçti: aday genişletme açıkken 10.000 kavramda "
        f"kavram başına {tr(ku, 0)} uzaklık hesabı istiyor. Bu, bütün kavram çiftlerinin uzaklığını bir kez hesaplamanın (kavram başına 10.000) yaklaşık {tr(ku / e3['kavram'], 0)} katı. "
        f"İkinci ayar kavram başına {tr(ku2, 0)} hesapla kuruluyor. Kurulum maliyeti protokol gereği hükme girmiyor; yukarıdaki tabloda verildi.")

    # --- yanıt ---
    out.append(
        f"**Sorunun yanıtı.** HNSW, 10.000 kavramda tam aramanın bulduğu kavramı {tr(H['n95']['recall']['ort'])} Recall@1 ile, sorgu başına {tr(H['n95']['A']['ort'], 0)} skor hesabıyla buluyor. "
        f"Şimdiki tasarım (NRA-Ü) aynı doğruluk düzeyi için bunun {tr(eU['A']['oran'], 1)} katını yapıyor ve fark ölçekle açılıyor. "
        "Deney kolu (NRA-D) skor hesabında HNSW ile aynı düzeyde, ama çok daha büyük bir dizin belleğiyle ve daha hızlı büyüyen bir maliyetle; "
        "düğüm açma birimindeki hüküm HNSW'nin bellek sayımına bağlı. NRA'nın HNSW'de olmayan özelliği, tam aramayla aynı sonucun güvencesidir; "
        "deney kolu bu güvenceyi HNSW'nin 0,99 noktasından daha az skor hesabıyla veriyor.")
    return "\n\n".join(out)


def soru2(oz, d) -> str:
    s2 = oz["soru2"]
    out = [f"""## 4. Soru 2 — Arama

Soru: aynı kavram kümelerinde HNSW, tam aramanın bulduğu kavramı hangi doğrulukla ve kaç değerlendirmeyle buluyor? NRA'nın iki düzenine göre nerede duruyor, büyüme üssü ne?

Kavram kümeleri rapordaki hazır kurulmuş graflardır (100, 1.000 ve 10.000 kavram; %5 ek ebeveyn). Tohum başına 1.000 sorgu; %10'u kategori dışı gürültü. Recall@1 bilinen sorgularda (tam aramanın tanıdığı), maliyet bütün sorgularda ölçülür. Değerler 10 sınama tohumunun ortalaması ± standart sapmasıdır.

Ölçek tablolarında HNSW'nin "düğüm açma" sütunu, komşu listesi okunan düğüm sayısıdır. Oran hesabında bu sayının mı skor hesabı sayısının mı kullanıldığı, komşu kopyası kuralına (Bölüm 2.3) bağlıdır ve oran tablosunda yazılıdır.

Seçilen HNSW: {hnsw_ayar_metni(s2['hnsw_ayar'])}.

"0,95 noktası", geliştirme tohumlarında ortalama Recall@1'i 0,95'e ulaştıran en küçük bütçe (NRA) ya da `ef` (HNSW) değeridir. Donmuş nokta sınamada 0,95'in altında kalırsa, protokoldeki kural gereği sınama eğrisinde 0,95'e ulaşan en küçük nokta kullanılır ve tabloda ikisi de yazılır. {_yedek_nokta_cumlesi(oz)}"""]
    for i, (N, e) in enumerate(s2["olcek"].items(), 1):
        out.append(f"""### 4.{i} {tr(int(N))} kavram

{T.soru2_olcek(e)}

Sorguların {yuzde(e['bilinen_pay'])} bilinen sorgu. Denetimler: toplu tam arama ile `System.exhaustive` arasında {e['tam_arama_fark']} fark; kutu zarfı kolu ile üretimdeki arama arasında {e['uretimle_fark']} fark.""")
    n = len(s2["olcek"])
    out.append(f"""### 4.{n + 1} Oranlar ve hükümler

Oran, aynı tohumda NRA'nın maliyetinin HNSW'nin maliyetine bölümüdür; ikisi de 0,95 noktasında. 1'den küçük oran NRA lehinedir. Eşikler: 0,80 ve altı "NRA daha iyi", 1,25 ve üstü "NRA daha kötü". Parantez içi %95 güven aralığıdır.

{T.soru2_etiket(s2)}

Asıl hüküm sınanan en büyük ölçektedir (10.000 kavram):""")
    e10 = s2["olcek"].get("10000")
    if e10:
        out.append("\n".join(f"- **{KOL_ADI[kol]}: {e10['nra'][kol]['hukum']}.**" for kol in ("U", "D")))
    hb_ad = (d.get("hnsw_B") or {}).get("ad")
    if hb_ad and hb_ad != s2["hnsw_ayar"] and e10 and "hnsw_B" in e10:
        ue2 = s2.get("us_etiket_ikinci", {})
        us_c = "; ".join(f"{KOL_ADI[k.split('|')[0]]}, {'skor hesabı' if k.split('|')[1] == 'A' else 'düğüm açma'}: Δα {tr(v['ort'], 2)} ({v['etiket']})"
                         for k, v in ue2.items())
        out.append(f"""**İkinci HNSW ayarı (protokol Ek C-20).** Protokol tek bir HNSW ayarını skor hesabına göre seçer. Seçilen ayarın komşu kopyaları NRA-D'nin dizin belleğine sığmadığı için, düğüm açma biriminde HNSW skor hesabı sayısıyla sayıldı. HNSW'yi o birimde kendi en iyi haliyle de görmek için, dondurmadan önce ikinci bir ayar eklendi: {hnsw_ayar_metni(hb_ad)}. Bu ayarın komşu kopyaları NRA-D'nin belleğine sığıyor.

{T.soru2_ikinci(s2)}

Büyüme üssü farkları (ikinci ayarla): {us_c if us_c else "hesaplanmadı"}.

Asıl hüküm protokoldeki tek ayarla verilir. İkinci ayarın o hükümle çeliştiği yer Özet'te ve bu bölümün sonundaki okumada ayrıca yazılmıştır.""")
    out.append(f"""### 4.{n + 2} Büyüme üssü

Tohum başına 100, 1.000 ve 10.000 kavramdaki maliyete log–log doğru uydurması. Üsler yalnızca bu aralık için geçerlidir.

{T.soru2_us(s2)}

Farklar (eşik ± 0,10; negatif fark NRA lehine):

{T.soru2_us_etiket(s2)}

### 4.{n + 3} Kesin rejim ile HNSW'nin 0,99 noktası

NRA'nın kesin rejimi her sorguda tam aramayla aynı sonucu verir. Aşağıda onun maliyeti, HNSW'nin 0,99 noktasındaki maliyetine bölünmüştür.

{T.soru2_kesin(s2)}

**Güvence.** NRA'nın kesin rejimi tam aramayla aynı sonucu güvenceyle verir; sınamada bütün sorgularda Recall@1 = 1 ve rakip kümesi eksiksiz çıktı. HNSW'nin böyle bir güvencesi yoktur; ulaştığı doğruluk `ef` ile artar ama 1'e ulaşması garanti değildir. Bu fark sayısal hükme girmez.""")
    if e10:
        out.append(f"""### 4.{n + 4} Eğriler (10.000 kavram)

Izgaranın tamamı sınamada da ölçüldü.

{T.soru2_egri(e10)}""")
    out.append(f"""### 4.{n + 5} NRA'ya özgü ölçüler

Mesaj, atlama ve tur yalnızca NRA'da tanımlıdır; HNSW'de karşılıkları yoktur.

{T.soru2_nra_ek(s2)}""")
    if e10 and "nra_kurulum" in e10:
        out.append(f"""### 4.{n + 6} Kurulum maliyeti

Bilgi içindir; protokol gereği hüküm verilmez.

{T.soru2_kurulum(s2)}

- Uzaklık hesabı: kurulum sırasında istenen uzaklık sayısı, yinelemeler dahil, kavram başına.
- Süreler Python uygulamalarının duvar saati süreleridir ve koşular sırasında makine başka işlerle paylaşıldı; yalnızca büyüklük sırası için okunmalıdır.
- HNSW'nin asıl ayarının süresine uzaklık matrisinin hazırlanması da dahildir (10.000 kavramda ortalama {tr(e10['hnsw']['uzaklik_matrisi_sn']['ort'], 0)} saniye); ikinci ayar aynı matrisi kullanır.
- NRA'nın grafları bu soruda dünyanın bilinen hiyerarşisinden hazır kurulur; kurulum süresi bir öğrenme maliyeti değildir.""")
        out.append(f"### 4.{n + 7} Okuma")
        out.append(_s2_okuma(s2))
    return "\n\n".join(out)


# ---------------------------------------------------------------------------
def soru3(oz, d) -> str:
    s3 = oz["soru3"]
    out = ["""## 5. Soru 3 — Birleşim

Soru: COBWEB/CLASSIT hiyerarşisi ile HNSW araması birlikte NRA'nın yaptığını yapıyor mu? NRA'nın avantajı ikisini yan yana koymaktan ibaret mi?

Soru 1'in sınama dünyalarında, akış bittikten sonraki durum kullanıldı. İki etken çaprazlandı: hiyerarşiyi kim kurdu (NRA ya da COBWEB) ve aramayı kim yaptı (NRA'nın iki düzeni ya da HNSW). Recall@1 ve maliyet arama sorgularında (%10'u gürültü), uçtan uca doğruluk sondalarda ölçüldü. Hüküm köşegenle verilir: NRA ile COBWEB (K2 ağacı) + HNSW."""]
    for i, (K, e) in enumerate(s3.items(), 1):
        o = e["ogrenme"]
        out.append(f"""### 5.{i} {DUNYA_ADI[K]}

{T.soru3_hucreler(e)}

- Çevrilen graflarda NRA'nın kesin araması tam aramayla karşılaştırıldı: {e['nra_tam_farki']} fark.
- COBWEB'in kendi sınıflandırması (HNSW'siz; K2 ağacının öğrenilmiş hali): doğruluk {pm(e['cobweb_yerel']['kati'])}, sorgu başına {pm(e['cobweb_yerel']['skor_hesabi'], 1)} skor hesabı.
- Öğrenme (hükme girmez): NRA 1.000 karşılaşma başına {pm(o['nra_cpu_sn_1000'], 1)} işlemci saniyesi ve {tr(o['nra_bellek']['ort'], 0)} sayılık bellek; COBWEB (K2 ayarı) {pm(o['cw_k2_cpu_sn_1000'], 1)} saniye ve {tr(o['cw_k2_bellek']['ort'], 0)} sayı (indirilmeden önce). Birleşimde buna HNSW dizini eklenir: kavram başına {tr(e['hucre']['cw_k2']['hnsw']['bellek']['ort'], 0)} sayı.
- HNSW satırlarında "düğüm açma" sütunu, komşu listesi okunan düğüm sayısıdır; komşu kopyası kuralı (Bölüm 2.3) bu tabloda uygulanmadı. Hüküm protokol gereği yalnızca skor hesabıyla verilir.

{T.soru3_hukum(e)}""")
        for kol in ("U", "D"):
            h = e["hukum"][kol]
            if h["hukum"].startswith("NRA birleşimden daha iyi"):
                eks = [ad for ad, a in (("uçtan uca doğruluk", "dogruluk"), ("sorgu başına skor hesabı", "maliyet_A")) if h[a]["etiket"] == "NRA daha iyi"]
                oteki = [f"{ad}: {h[a]['etiket']}" for ad, a in (("doğruluk", "dogruluk"), ("skor hesabı", "maliyet_A")) if h[a]["etiket"] != "NRA daha iyi"]
                out.append(f"{KOL_ADI[kol]}: daha iyi olduğu eksen {' ve '.join(eks)}" + (f" ({'; '.join(oteki)})." if oteki else "."))
        for kol in ("U", "D"):
            h = e["hukum"][kol]
            if "K1_dogruluk" in h:
                out.append(f"{KOL_ADI[kol]} ile COBWEB (K1 ağacı) + HNSW: doğruluk farkı {tr(h['K1_dogruluk']['ort'])} {ga(h['K1_dogruluk'])}, {h['K1_dogruluk']['etiket']}; "
                           f"skor hesabı oranı {tr(h['K1_maliyet_A']['oran'], 2)} {ga(h['K1_maliyet_A'], 2)}, {h['K1_maliyet_A']['etiket']}.")
    out.append(f"### 5.{len(s3) + 1} Okuma")
    out.append(_s3_okuma(s3, oz["soru2"], oz["soru1"]))
    out.append(f"""### 5.{len(s3) + 2} Ölçülmeyen yetenekler

Bu tablo ölçüm değildir ve hükme girmez; düzenlerin neyi yapıp neyi yapmadığını gösterir.

| Yetenek | NRA | COBWEB + HNSW |
|---|---|---|
| Kavram hiyerarşisini akıştan, tek geçişte kurma | Var | Var (COBWEB) |
| Aramada tam aramayla aynı sonucun güvencesi | Var (kesin rejim) | Yok (yaklaşık) |
| Bilinmeyeni sınırla gösterme (`NO_MATCH`) | Var | Yok; yalnızca bulunan en iyi adayın kanıtına bakılabilir |
| Arama yapısının akış sırasında güncel tutulması | Var (zarf yayını) | Ölçülmedi; dizin akış sonunda bir kez kuruldu |
| Düğüm başına sınırlı tablo | Var (8 kayıt) | HNSW'de var (`2M` bağlantı); COBWEB'de çocuk sayısı sınırsız |
| Çok ebeveynli hiyerarşi | Var | Yok (ağaç) |
| Çağrışım ve olay belleği, hatırlama | Var | Yok |
| Mesajlaşmayla dağıtık çalışma tanımı | Var | Yok |
| Yapısal kararların bağımsız kanıtla sınanması (doğum, birleştirme) | Var | Yok; her karşılaşmada kategori yararına göre yerinde karar |""")
    return "\n\n".join(out)


def _s3_okuma(s3: dict, s2: dict, s1: dict) -> str:
    out = []
    e = s3.get("100")
    if e:
        h, hk = e["hucre"], e["hukum"]
        nU, nD = h["nra"]["nra_U"]["n95"], h["nra"]["nra_D"]["n95"]
        c2, c1 = h["cw_k2"]["hnsw"]["n95"], h["cw_k1"]["hnsw"]["n95"]
        nh = h["nra"]["hnsw"]["n95"]
        _bekle(all(hk[k]["dogruluk"]["etiket"] == "NRA daha kötü" and hk[k]["maliyet_A"]["etiket"] == "NRA daha iyi" for k in ("U", "D")),
               "100 kategoride birleşim daha doğru, NRA daha ucuz")
        _bekle(all(hk[k]["K1_dogruluk"]["etiket"] == "NRA daha kötü" and hk[k]["K1_maliyet_A"]["etiket"] == "NRA daha iyi" for k in ("U", "D")),
               "100 kategoride K1 ağacıyla da birleşim daha doğru, NRA daha ucuz")
        out.append(
            f"**100 kategori.** Birleşim daha doğru ({tr(c2['kati']['ort'])}; NRA {tr(nU['kati']['ort'])}), NRA sorgu başına daha az skor hesabı yapıyor "
            f"({tr(nU['A']['ort'], 0)} ve {tr(nD['A']['ort'], 0)}; birleşim {tr(c2['A']['ort'], 0)}). Bu maliyet farkının büyük bölümü hiyerarşinin boyundan geliyor: "
            f"NRA {tr(h['nra']['kavram']['ort'], 0)} kavramda arıyor, birleşim {tr(h['cw_k2']['kavram']['ort'], 0)} kavramda.")
        out.append(
            f"Aynı boydaki hiyerarşide (K1, {tr(h['cw_k1']['kavram']['ort'], 0)} kavram) COBWEB + HNSW yine daha doğru ({tr(c1['kati']['ort'])}), NRA yine daha ucuz "
            f"(skor hesabı oranları {tr(hk['U']['K1_maliyet_A']['oran'], 2)} ve {tr(hk['D']['K1_maliyet_A']['oran'], 2)}). "
            f"Burada HNSW'nin pahalı görünmesinin nedeni kümenin küçüklüğü: {tr(h['cw_k1']['kavram']['ort'], 0)} kavramın {tr(c1['A']['ort'], 0)} tanesini değerlendiriyor. "
            "HNSW ayarı 10.000 kavram için seçildi; yüz kavram dolayındaki bir kümede HNSW'nin kazandıracak bir şeyi yok.")
        _bekle(abs(nU["kati"]["ort"] - nh["kati"]["ort"]) < 0.01 and abs(h["cw_k2"]["nra_U"]["n95"]["kati"]["ort"] - c2["kati"]["ort"]) < 0.01,
               "aynı hiyerarşide NRA'nın araması ile HNSW aynı doğruluğu veriyor")
        out.append(
            "Çapraz tablonun öteki hücreleri farkın nereden geldiğini gösteriyor. Aynı hiyerarşide NRA'nın araması ile HNSW aynı doğruluğu veriyor "
            f"(NRA'nın hiyerarşisinde {tr(nU['kati']['ort'])} ve {tr(nh['kati']['ort'])}; COBWEB'in K2 hiyerarşisinde {tr(h['cw_k2']['nra_U']['n95']['kati']['ort'])} ve {tr(c2['kati']['ort'])}). "
            "Doğruluk farkı hiyerarşiden, yani öğrenmeden geliyor; arama yöntemi doğruluğu değiştirmiyor.")
    e = s3.get("1000")
    if e:
        h, hk = e["hucre"], e["hukum"]
        nU = h["nra"]["nra_U"]["n95"]
        c2, c1 = h["cw_k2"]["hnsw"]["n95"], h["cw_k1"]["hnsw"]["n95"]
        _bekle(all(hk[k]["dogruluk"]["etiket"] == "eşit" and hk[k]["maliyet_A"]["etiket"] == "NRA daha iyi" for k in ("U", "D")),
               "1.000 kategoride doğruluk eşit, NRA daha ucuz")
        _bekle(nU["kati"]["ort"] < 0.15 and c2["kati"]["ort"] < 0.15, "1.000 kategoride iki düzenin doğruluğu da çok düşük")
        out.append(
            f"**1.000 kategori.** İki düzenin doğruluğu da çok düşük (NRA {tr(nU['kati']['ort'])}, birleşim {tr(c2['kati']['ort'])}). "
            "Hüküm, protokoldeki kural gereği NRA lehine çıkıyor: doğruluk eşit, NRA'nın sorgu maliyeti düşük. "
            "Bu, iki öğrencinin de başarısız olduğu bir ölçekte, daha küçük hiyerarşinin daha ucuz aranmasıdır; NRA'nın birleşimden iyi öğrendiği anlamına gelmez. "
            f"Aynı boydaki COBWEB ağacıyla (K1) birleşimin doğruluğu {tr(c1['kati']['ort'])}; NRA ile farkı eşiğin altında ({tr(hk['U']['K1_dogruluk']['ort'])}).")
        e1 = s1["1000"]
        kk, ot = e1["K2"]["kokte_kalan"], e1["oteki_agac"]
        _bekle(kk["kilitli_tohum"] > 0, "1.000 kategoride K2 ağacı kökte kilitli")
        out.append(
            f"Bu hükmün dayandığı hiyerarşi sağlam değil: birleşimin hiyerarşisi K2 ağacıdır ve o ağaç {len(e['tohumlar'])} tohumun {kk['kilitli_tohum']} tanesinde kökte kilitlendi (Soru 1'in 1.000 kategori bölümü). "
            f"Hüküm, çalışan bir COBWEB ağacıyla karşılaştırma değildir. Dondurulmuş öteki COBWEB ağacının tam aramayla doğruluğu {tr(ot['kati']['ort'])}; o ağaç üzerinde HNSW araması ölçülmedi.")
    e10 = s2["olcek"].get("10000")
    if e10:
        U, D = e10["nra"]["U"], e10["nra"]["D"]
        _bekle(U["etiket"]["A"]["etiket"] == "NRA daha kötü" and D["etiket"]["A"]["etiket"] == "eşit", "10.000 kavramda skor hesabı: NRA-Ü daha kötü, NRA-D eşit")
        out.append(
            "**Aramanın ölçeklenmesi.** Öğrenilmiş hiyerarşiler küçük (NRA'da yüz dolayında kavram); arama maliyetinin büyük ölçekteki karşılaştırması Soru 2'dedir. "
            f"Orada, 10.000 kavramda skor hesabı oranı NRA-Ü için {tr(U['etiket']['A']['oran'], 2)} ({U['etiket']['A']['etiket']}), "
            f"NRA-D için {tr(D['etiket']['A']['oran'], 2)} ({D['etiket']['A']['etiket']}). Burada görülen sorgu maliyeti üstünlüğü büyük kavram kümelerine taşınmıyor.")
    out.append(
        "**Sorunun yanıtı.** Birleşim, öğrenmenin işe yaradığı ölçekte (100 kategori) NRA'dan daha doğru; NRA'nın doğrulukta üstün olduğu bir ölçüm yok. "
        "NRA'nın ölçülen üstünlüğü sorgu başına skor hesabında ve yüz kavram dolayındaki kümelerle sınırlı. Bunun iki kaynağı var: "
        "daha az kavram tutması ve bu boydaki bir kümede HNSW'nin kazandıracak bir şeyinin olmaması (aynı boydaki hiyerarşide de NRA daha ucuz). "
        "Büyük kavram kümelerinde bu üstünlük kalmıyor. NRA'nın birleşimde olmayan özellikleri var (aşağıdaki tablo), "
        "ama bunların bir değer sağlayıp sağlamadığı bu karşılaştırmada ölçülmedi.")
    return "\n\n".join(out)


# ---------------------------------------------------------------------------
def _denetim_cumlesi(den) -> str:
    if not den:
        return "Çalıştırılmadı (`python -m comparison.audit`)."
    n, m = len(den), sum(1 for r in den if not r["tamam"])
    s = ("`python -m comparison.audit`, bu rapordaki başlıca sayıları sınamanın tohum başına dosyalarından, çözümleme kodunu "
         "(`analysis.py`, `metrics.py`) kullanmadan yeniden hesaplar; disiplin koşullarını (tohumlar, dosya sayısı, başarısız iş, dondurma zamanı, "
         "dosya özetleri) denetler; bu raporun Özet bölümündeki sayıların yeniden hesaplananlarla aynı olduğuna bakar. "
         f"Sonuç: {n} denetim, {m} uyuşmazlık (`results/comparison/test/independent_audit.json`).")
    if m:
        s += " Uyuşmayanlar: " + "; ".join(r["denetim"] for r in den if not r["tamam"]) + "."
    return s


def disiplin(oz, d, dg) -> str:
    hg = d.get("gelistirme_gunlugu_hnsw", [])
    hrows = []
    for r in hg[:12]:
        isaret = " **(seçilen)**" if r["ad"] == d["hnsw"]["ad"] else (" **(ikinci ayar)**" if r["ad"] == (d.get("hnsw_B") or {}).get("ad") else "")
        hrows.append([hnsw_ayar_metni(r["ad"]) + isaret, r["ef"] or "ulaşmadı", tr(r["recall"]) if r["ef"] else f"en yüksek {tr(r['en_yuksek_recall'])}",
                      tr(r["A"], 0) if r["ef"] else "–", tr(r["B"], 0) if r["ef"] else "–", tr(r["bellek"], 1),
                      tr(r["kurulum_uzaklik"], 0) if "kurulum_uzaklik" in r else "–", "evet" if r["secilebilir"] else "hayır"])
    cg = d.get("gelistirme_gunlugu_cobweb_100", [])
    taban = [r for r in cg if len(r["ad"].split("|")) == 2]
    acs = sorted({r["ayar"]["acuity"] for r in taban})
    cuts = sorted({r["ayar"]["cutoff"] for r in taban})
    by = {(r["ayar"]["acuity"], r["ayar"]["cutoff"]): r for r in taban}
    crows = []
    for a in acs:
        row = [tr(a, 2)]
        for c in cuts:
            r = by.get((a, c))
            row.append("–" if r is None else f"{tr(r['dugum'], 0)} / {tr(r['K2'], 2)} / {tr(r['K1'], 2)}" + ("" if r["secilebilir"] else " ✗"))
        crows.append(row)
    bicim = [r for r in cg if len(r["ad"].split("|")) > 2]
    brows = [[cobweb_ayar_metni(r["ad"]), tr(r["dugum"], 0), tr(r["K2"]), tr(r["K1"]), "evet" if r["secilebilir"] else "hayır"]
             for r in sorted(bicim, key=lambda r: r["ad"])]
    nra = d["cobweb"]["nra"]
    bn = d.get("birlesim_noktalari", {})
    nrows = []
    for K, e in bn.items():
        for kume, ad in (("nra", "NRA'nın öğrendiği"), ("cw_k2", "COBWEB (K2)"), ("cw_k1", "COBWEB (K1)")):
            nrows.append([DUNYA_ADI[K], ad, e[kume]["nra_U"], e[kume]["nra_D"], e[kume]["hnsw"] + ("" if e[kume]["hnsw_ulasti"] else " (0,95'e ulaşmadı)")])
    s1, s2, s3 = oz["soru1"], oz["soru2"], oz["soru3"]
    puan_ayni = all(e["puanlayici_ayni"] for e in s1.values())
    tam_fark = sum(e["tam_arama_fark"] for e in s2["olcek"].values())
    ur_fark = sum(e["uretimle_fark"] for e in s2["olcek"].values())
    cev_fark = sum(e["nra_tam_farki"] for e in s3.values())
    du = dg["durum"]
    return f"""## 6. Disiplin

**Tohumlar.** Geliştirme 1000–1003 (NRA'nın da ayarlandığı tohumlar). Sınama 9000–9009; bu iş için ayrıldı ve yalnızca bir kez koşuldu. Daha önce görülmüş tohumlardan yalnızca 2000, düzenek doğrulamasında saklanan sonuçları yeniden üretmek için kullanıldı. Kod, aşamasına uymayan tohumu reddeder.

**Sıra.** Protokol koşulardan önce yazıldı ve onaylandı. Tabanlar doğrulandı, geliştirme koşuları yapıldı, seçimler {d['donduruldu']} tarihinde `results/comparison/frozen_choices.json` dosyasına yazıldı, ardından sınama koşuldu ({du['sinama_dosya']} iş; sonuç dosyaları aynı gün {du['sinama_ilk']} ile {du['sinama_son']} arasında yazıldı). Sınamadan sonra hiçbir ayar değişmedi; hiçbir sonuç görülüp yeniden koşulmadı; başarısız iş yok.

**İki yürütücü.** HNSW'nin 30 sınama işi iki yürütücüyle koşuldu: ilki 10.000 kavramın ilk beş tohumunu, ikincisi (`hnsw_test_remaining.py`; aynı donmuş ayarlar, aynı tohumlar) kalan 25 işi. İlk yürütücü kendi beş işini bitirince kuyruğundaki, o sırada ikincinin koşmakta olduğu işlere de başladı; bu yinelenen koşular sonuç yazmadan durduruldu. Her sonuç dosyası bir kez yazıldı. İşler deterministiktir: aynı tohum ve aynı ayar aynı sonucu verir.

**`nra/` değişmedi.** `nra/` altındaki {du['nra_dosya']} dosyanın SHA-256 özeti geliştirme başında, dondurma anında ve bu rapor üretilirken {'aynı' if (d.get('nra_gelistirme_basinda_ayni') and du['nra_ayni']) else 'AYNI DEĞİL'}.

**Dondurmadan sonra değişen kod.** Ölçümleri üreten dosyalar ({', '.join('`' + p.split('/')[-1] + '`' for p in du['olcum_dosyalari'])}) dondurma anındaki özetleriyle {'aynı' if du['olcum_ayni'] else 'AYNI DEĞİL'}. Değişen dosyalar: {', '.join('`' + p.split('/', 1)[1] + '`' for p in du['degisen']) or 'yok'}. Eklenen dosyalar: {', '.join('`' + p.split('/', 1)[1] + '`' for p in du['eklenen']) or 'yok'}. Bunların hepsi çözümleme, rapor ve denetim kodudur:

- `report_text.py`: yorum bölümleri sonuçlar görüldükten sonra yazıldı.
- `analysis.py`, `tables.py`: kurulum maliyeti tablosu için bilgi alanları eklendi (protokol 6.4). Dondurulmuş çözümleme kodunun ürettiği ilk özet `test/summary_first.json` olarak saklandı; şimdiki `summary.json` onun bütün alanlarında birebir aynı (bağımsız denetim bunu da sınar).
- `write_report.py`: bu bölümdeki özet karşılaştırması eklendi.
- `audit.py`: bağımsız denetim.
- `hnsw_test_remaining.py`: yukarıdaki ikinci yürütücü.

**Bağımsız denetim.** {_denetim_cumlesi(dg.get('denetim'))}

**Koşu içi denetimler (sınama).** Hızlı puanlayıcı her NRA öğrenme işinde `nra.metrics.true_accuracy` ile {'aynı sayıyı verdi' if puan_ayni else 'AYNI SAYIYI VERMEDİ'}. Toplu tam arama ile `System.exhaustive` arasındaki fark: {tam_fark}. Kutu zarfı kolu ile üretimdeki arama arasındaki fark: {ur_fark}. Çevrilen graflarda NRA'nın kesin araması ile tam arama arasındaki fark: {cev_fark}.

### 6.1 Geliştirme günlüğü: HNSW

{len(hg)} ayar denendi (iki tur). Sıralama 10.000 kavramda 0,95 noktasındaki skor hesabına göre; ilk 12 satır:

{tablo(["Ayar", "`ef` (0,95)", "Recall@1", "Skor hesabı", "Açılan düğüm", "Bağlantı belleği (sayı / kavram)", "Kurulum: uzaklık hesabı / kavram", "Seçilebilir"], hrows)}

Seçim kuralı yalnızca skor hesabına bakar; kurulum maliyeti seçime girmez.

### 6.2 Geliştirme günlüğü: COBWEB/CLASSIT (100 kategori)

NRA'nın geliştirme ortalamaları: {tr(nra['nra_kavram'], 1)} kavram, doğruluk {tr(nra['nra_kati'])}, öğrenme belleği {tr(nra['nra_bellek'], 0)} sayı, işlemci süresi {tr(nra['nra_cpu_sn'], 0)} saniye. Bir ayar, belleği ve süresi bunları aşmıyorsa seçilebilir.

Birinci tur. Hücre: ağaçtaki düğüm sayısı / K2 doğruluğu / K1 doğruluğu (iki indirme yolunun iyisi); ✗: sınırlara sığmıyor. Satır `acuity`, sütun `cutoff`.

{tablo(["`acuity` ↓ `cutoff` →"] + [tr(c, 3) for c in cuts], crows)}

İkinci tur (biçimler):

{tablo(["Ayar", "Düğüm", "K2", "K1", "Seçilebilir"], brows) if brows else "Yok."}

### 6.3 Soru 3'ün çalışma noktaları

{tablo(["Dünya", "Hiyerarşi", "NRA-Ü bütçe", "NRA-D bütçe", "HNSW `ef`"], nrows) if nrows else "Yok."}

### 6.4 Protokolden ayrılan noktalar

Protokolün gövdesi değişmedi. Uygulama sırasında verilen kararlar protokolün Ek C'sinde, ilgili koşudan önce yazıldı. Sonucu etkileyebilecek olanlar:

- **COBWEB'in ortalama kuralı (C-3).** Protokol bütün boyutların ortalamasını yazıyordu; başvuru uygulaması düğümde gözlenen boyutlara bölüyor. İkinci kural 2. turda arama uzayına eklendi. Bu, tabanın lehine bir genişletmedir.
- **Ek satırın arama uzayı (C-17).** COBWEB'in 1.000 kategoride ayrıca seçimi için protokolde ızgara yazılmamıştı; koşudan önce Ek C'de tanımlandı.
- **İkinci HNSW ayarı (C-20).** Protokol tek bir HNSW ayarı seçiyordu. Düğüm açma birimi için ikinci bir ayar, sınama tohumları görülmeden donduruldu. Asıl hüküm tek ayarla verildi; ikinci ayarın sonucu ayrı tabloda. Bu, tabanın lehine bir eklemedir.
- **Yeniden sıralamalı tür 2. turda ölçülmedi (C-21).** 1. turda 10.000 kavramda hiçbir ayarda 0,95 Recall@1'e ulaşamadı; 2. turun değişkenleri bunu değiştiremezdi.
- **Geliştirmede yakalanan hata (C-23).** COBWEB sonuç dosyalarını toplayan desen, 1.000 kategori için 100 kategorinin 1000 numaralı tohumunu da yakalıyordu. Dondurmadan önce düzeltildi; 100 kategorideki seçim etkilenmemişti, 1.000 kategorideki ek satır seçimi yeniden yapıldı.
- **Paketlerin yeri (C-1).** İki paket genel Python ortamına değil `src/comparison/_vendor/` altına kuruldu; `py-search` ve `munkres` gerekmedi.

Öteki uygulama kararları (C-2 ile C-22 arası) Ek C'de tek tek yazılıdır.

**Sınamadan sonra eklenenler.** Hiçbiri bir etiketi ya da hükmü değiştirmez: kurulum maliyeti tablosu (protokol 6.4'ün istediği bilgi; ilk çözümlemede yoktu), Bölüm 4'ün okumasındaki ortalamalardan eğim (protokolde yazılı olmadığı orada belirtildi) ve yorum bölümlerinin tamamı."""
