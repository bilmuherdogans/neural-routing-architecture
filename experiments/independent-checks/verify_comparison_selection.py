"""Karşılaştırma protokolü: dondurulmuş seçimlerin ham geliştirme sonuçlarından yeniden hesabı.

src/comparison/selection.py KULLANILMAZ; kurallar PROTOKOL 6.3 ve 8.3'ten (ve Ek C-20'den) burada yeniden
yazılmıştır. Yalnızca okur: results/comparison/development/ ve frozen_choices.json.

Kullanım (proje kökünden):  python -B experiments\\independent-checks\\verify_comparison_selection.py
"""
import glob
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RES = os.path.join(ROOT, "results", "comparison")
GEL = os.path.join(RES, "development")
TOHUM = (1000, 1001, 1002, 1003)
EF = (1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64, 96, 128, 192, 256)                       # PROTOKOL 6.3
BUTCE = (8, 12, 16, 24, 32, 48, 64, 96, 128, 192, 256, 384, 512, 768, 1024, 1536, 2048)    # PROTOKOL 6.3


def oku(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def ort(xs):
    xs = list(xs)
    return sum(xs) / len(xs)


def nokta(egriler, hedef, izgara):
    """Tohum ortalaması Recall@1'i hedefe ulaştıran en küçük ızgara değeri (6.3)."""
    for c in izgara:
        if ort(e[str(c)]["recall"] for e in egriler) >= hedef:
            return str(c)
    return None


don = oku(os.path.join(RES, "frozen_choices.json"))
sorun = []


def karsilastir(ad, benim, donmus):
    ok = benim == donmus
    print(f"  {'AYNI ' if ok else 'FARKLI'} {ad}: benim {benim} | dondurulan {donmus}")
    if not ok:
        sorun.append(ad)


# ---------------------------------------------------------------------------------------------
# HNSW
# ---------------------------------------------------------------------------------------------
hn = {}          # ad -> N -> seed -> kayıt
nra_dizin = {}   # N -> seed -> NRA-Ü dizin belleği (kavram başına)
basarisiz = 0
for p in sorted(glob.glob(os.path.join(GEL, "search", "hnsw*.json"))):
    r = oku(p)
    if "hata" in r:
        basarisiz += 1
        continue
    nra_dizin.setdefault(r["N"], {})[r["seed"]] = r["nra_dizin_bellegi"]["kavram_basina"]
    for ad, a in r["ayarlar"].items():
        hn.setdefault(ad, {}).setdefault(r["N"], {})[r["seed"]] = a
print(f"HNSW: {len(hn)} ayar adı, başarısız iş {basarisiz}")
N = 10000
satir = []
for ad, e in hn.items():
    if N not in e:
        continue
    ss = sorted(e[N])
    egri = [e[N][s]["ef"] for s in ss]
    ef = nokta(egri, 0.95, EF)
    bel = ort(e[N][s]["bellek"]["kavram_basina"] for s in ss)
    sinir = ort(nra_dizin[N][s] for s in ss)
    satir.append({"ad": ad, "ayar": e[N][ss[0]]["ayar"], "tohum": len(ss), "ef": ef, "bellek": bel, "sinir": sinir,
                  "A": ort(g[ef]["A"] for g in egri) if ef else None, "B": ort(g[ef]["B"] for g in egri) if ef else None,
                  "recall": ort(g[ef]["recall"] for g in egri) if ef else None,
                  "kopyali": ort(e[N][s]["bellek"]["kopyali_kavram_basina"] for s in ss),
                  "en_yuksek": max(ort(g[str(c)]["recall"] for g in egri) for c in EF)})
tam = [r for r in satir if r["tohum"] == len(TOHUM)]
print(f"  10.000 kavramda ölçülen ayar: {len(satir)}; dört tohumda da koşulan: {len(tam)}; "
      f"belleği sınırı aşan: {sum(1 for r in tam if r['bellek'] > r['sinir'])}; 0,95'e ulaşan: {sum(1 for r in tam if r['ef'])}")
uygun = sorted([r for r in tam if r["bellek"] <= r["sinir"] and r["ef"]], key=lambda r: r["A"])
en = uygun[0]["A"]
yakin = [r for r in uygun if r["A"] <= 1.02 * en]
sec = min(yakin, key=lambda r: (r["ayar"]["M"], r["A"]))
print("  ilk beş (skor hesabı, ef, Recall@1, bellek/sınır):")
for r in uygun[:5]:
    print(f"    {r['ad']:<40} A {r['A']:8.2f}  ef {r['ef']:>3}  R {r['recall']:.4f}  B {r['B']:7.2f}  bellek {r['bellek']:.1f}/{r['sinir']:.1f}  kopyalı {r['kopyali']:.0f}")
karsilastir("HNSW asıl ayar", sec["ad"], don["hnsw"]["ad"])
karsilastir("HNSW asıl ayar, A (10.000)", round(sec["A"], 6), round(don["hnsw"]["gelistirme"]["A"], 6))
for n in sorted(hn[sec["ad"]]):
    egri = [hn[sec["ad"]][n][s]["ef"] for s in sorted(hn[sec["ad"]][n])]
    karsilastir(f"HNSW asıl ayar, çalışma noktaları N={n}", {"ef95": nokta(egri, 0.95, EF), "ef99": nokta(egri, 0.99, EF)},
                don["hnsw"]["noktalar"][str(n)])
# 1. turun en iyi üç (tür, M) çifti: 2. tur doğru çiftlerde mi koşuldu?
tur1 = {}
for p in sorted(glob.glob(os.path.join(GEL, "search", "hnsw1_*.json"))):
    r = oku(p)
    if r["N"] != N or "hata" in r:
        continue
    for ad, a in r["ayarlar"].items():
        tur1.setdefault(ad, {})[r["seed"]] = a
t1 = []
for ad, e in tur1.items():
    egri = [e[s]["ef"] for s in sorted(e)]
    ef = nokta(egri, 0.95, EF)
    if ef and len(e) == len(TOHUM):
        t1.append((ort(g[ef]["A"] for g in egri), ad, e[sorted(e)[0]]["ayar"]))
t1.sort()
cift = []
for A, ad, ay in t1:
    k = (ay["tur"].split("+")[0], ay["M"])
    if k not in cift:
        cift.append(k)
print(f"  1. tur: {len(tur1)} ayar adı; en iyi üç (tür, M) çifti: {cift[:3]}")
tur2 = set()
for p in sorted(glob.glob(os.path.join(GEL, "search", "hnsw2_*.json"))):
    r = oku(p)
    for ad, a in r.get("ayarlar", {}).items():
        tur2.add((a["ayar"]["tur"].split("+")[0], a["ayar"]["M"]))
karsilastir("2. turda koşulan (tür, M) çiftleri", sorted(cift[:3]), sorted(tur2))

# İkinci ayar (Ek C-20)
nd = [oku(p)["dizin_bellegi"]["D"]["kavram_basina"] for p in sorted(glob.glob(os.path.join(GEL, "search", f"nra_{N}_*.json")))]
sinirD = ort(nd)
adayB = [r for r in tam if r["bellek"] <= r["sinir"] and r["ef"] and r["kopyali"] <= sinirD]
secB = min(adayB, key=lambda r: (r["B"], r["ayar"]["M"]))
karsilastir("HNSW ikinci ayar (C-20)", secB["ad"], don["hnsw_B"]["ad"])
print(f"    NRA-D dizin belleği {sinirD:.1f}; asıl ayarın kopyalı belleği {sec['kopyali']:.1f} -> kopya {'sığıyor' if sec['kopyali'] <= sinirD else 'SIĞMIYOR'}")

# ---------------------------------------------------------------------------------------------
# NRA çalışma noktaları
# ---------------------------------------------------------------------------------------------
print("NRA çalışma noktaları (bütçeli rejim):")
nr = {}
for p in sorted(glob.glob(os.path.join(GEL, "search", "nra_*.json"))):
    r = oku(p)
    nr.setdefault(r["N"], []).append(r)
ozet_arama = {}
for n, rs in sorted(nr.items()):
    for kol in ("U", "D"):
        egri = [r["kollar"][kol] for r in rs]
        b95 = nokta(egri, 0.95, BUTCE) or "kesin"
        b99 = nokta(egri, 0.99, BUTCE) or "kesin"
        d = don["nra_noktalari"][str(n)][kol]
        karsilastir(f"NRA-{kol} N={n}", {"b95": b95, "b99": b99}, {"b95": d["b95"], "b99": d["b99"]})
        ozet_arama[(n, kol)] = {"A95": ort(e[b95]["A"] for e in egri), "B95": ort(e[b95]["B"] for e in egri),
                                "R95": ort(e[b95]["recall"] for e in egri), "kesinA": ort(e["kesin"]["A"] for e in egri),
                                "kesinB": ort(e["kesin"]["B"] for e in egri)}
print("  Geliştirme tohumlarında 10.000 kavram, 0,95 noktası (SONUÇ DEĞİL; yalnızca seçim denetimi):")
for kol in ("U", "D"):
    o = ozet_arama[(N, kol)]
    print(f"    NRA-{kol}: skor hesabı {o['A95']:.1f} (kesin {o['kesinA']:.1f}), düğüm açma {o['B95']:.1f}, Recall@1 {o['R95']:.4f}; "
          f"oran NRA/HNSW (A) = {o['A95'] / sec['A']:.3f}")

# ---------------------------------------------------------------------------------------------
# COBWEB/CLASSIT
# ---------------------------------------------------------------------------------------------
def cobweb(K, donmus, desen="cobweb*"):
    print(f"COBWEB, {K} kategori:")
    nra = {}
    for p in sorted(glob.glob(os.path.join(GEL, "learning", f"nra_{K}_*.json"))):
        r = oku(p)
        if r["K"] == K:
            nra[r["seed"]] = r
    nb, nc = ort(r["bellek"]["toplam"] for r in nra.values()), ort(r["cpu_sn"] for r in nra.values())
    nk, nd_ = ort(r["puan"]["kavram"] for r in nra.values()), ort(r["puan"]["kati"] for r in nra.values())
    print(f"  NRA (geliştirme): bellek {nb:.0f}, işlemci {nc:.1f} sn, kavram {nk:.1f}, katı doğruluk {nd_:.4f}; tohum {sorted(nra)}")
    cw = {}
    for p in sorted(glob.glob(os.path.join(GEL, "learning", f"{desen}_{K}_*.json"))):
        r = oku(p)
        if "hata" in r or r["K"] != K:
            continue
        for ad, a in r["ayarlar"].items():
            cw.setdefault(ad, {})[r["seed"]] = a
    rows = []
    for ad, e in cw.items():
        ss = sorted(e)
        k1 = {y: ort(e[s]["K1"][y]["kati"] for s in ss) for y in ("kalabalik", "kesit")}
        rows.append({"ad": ad, "tohum": len(ss), "bellek": ort(e[s]["bellek"] for s in ss), "cpu": ort(e[s]["cpu_sn"] for s in ss),
                     "dugum": ort(e[s]["agac"]["dugum"] for s in ss), "K2": ort(e[s]["K2"]["kati"] for s in ss), "K1": k1,
                     "yerel": ort(e[s]["yerel"]["kati"] for s in ss)})
    tamr = [r for r in rows if r["tohum"] == len(TOHUM)]
    uy = [r for r in tamr if r["bellek"] <= nb and r["cpu"] <= nc]
    print(f"  ayar {len(rows)}, dört tohumda koşulan {len(tamr)}, seçilebilir {len(uy)}; "
          f"yalnız bellekten elenen {sum(1 for r in tamr if r['bellek'] > nb and r['cpu'] <= nc)}, "
          f"yalnız süreden elenen {sum(1 for r in tamr if r['bellek'] <= nb and r['cpu'] > nc)}, ikisinden {sum(1 for r in tamr if r['bellek'] > nb and r['cpu'] > nc)}")

    def sec_k2(kume):
        en2 = max(r["K2"] for r in kume)
        return min([r for r in kume if r["K2"] >= en2 - 0.005], key=lambda r: (r["dugum"], r["ad"]))

    def sec_k1(kume):
        b = max(kume, key=lambda r: (max(r["K1"].values()), -r["dugum"]))
        return b, max(b["K1"], key=lambda y: (b["K1"][y], y == "kalabalik"))
    k2 = sec_k2(uy)
    k1, yol = sec_k1(uy)
    karsilastir(f"COBWEB K2 ayarı ({K})", k2["ad"], donmus["K2"]["ad"])
    karsilastir(f"COBWEB K1 ayarı ({K})", k1["ad"], donmus["K1"]["ad"])
    karsilastir(f"COBWEB K1 indirme yolu ({K})", yol, donmus["K1"]["yol"])
    print(f"    K2: {k2['ad']}  doğruluk {k2['K2']:.4f}, düğüm {k2['dugum']:.0f}, bellek {k2['bellek']:.0f}, işlemci {k2['cpu']:.1f} sn, kendi sınıflandırması {k2['yerel']:.4f}")
    print(f"    K1: {k1['ad']}  kesit {k1['K1']['kesit']:.4f}, kalabalık {k1['K1']['kalabalik']:.4f}, ağaç {k1['dugum']:.0f} düğüm")
    # Sınırlar seçimi nasıl etkiledi?
    k2s, (k1s, yols) = sec_k2(tamr), sec_k1(tamr)
    print(f"    sınırsız seçilseydi: K2 {k2s['ad']} ({k2s['K2']:.4f}, bellek {k2s['bellek']:.0f}, işlemci {k2s['cpu']:.1f}); "
          f"K1 {k1s['ad']} / {yols} ({max(k1s['K1'].values()):.4f})")
    # K1'de iki yolun bütün seçilebilir ayarlardaki durumu
    kes = sum(1 for r in uy if r["K1"]["kesit"] > r["K1"]["kalabalik"])
    print(f"    seçilebilir ayarlarda kesit > kalabalık: {kes}/{len(uy)}; en iyi kalabalık {max(r['K1']['kalabalik'] for r in uy):.4f}, en iyi kesit {max(r['K1']['kesit'] for r in uy):.4f}")
    print(f"    fark (geliştirme, SONUÇ DEĞİL): NRA − K1 = {nd_ - max(k1['K1'].values()):+.4f}; NRA − K2 = {nd_ - k2['K2']:+.4f}; "
          f"NRA − en iyi kalabalık = {nd_ - max(r['K1']['kalabalik'] for r in uy):+.4f}")


cobweb(100, don["cobweb"])
cobweb(1000, don["cobweb_ek_1000"])

# Birleşim noktalarının yapısı (bilgi)
bn = don.get("birlesim_noktalari", {})
print("birlesim_noktalari:", json.dumps(bn, ensure_ascii=False)[:900])
print("\nSONUÇ:", "bütün seçimler yeniden üretildi" if not sorun else f"FARKLI ÇIKANLAR: {sorun}")
sys.stdout.flush()
