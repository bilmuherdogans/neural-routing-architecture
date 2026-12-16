"""Karşılaştırma protokolü, Soru 1: dondurulmuş COBWEB ayarlarının iki dünya boyundaki davranışı.

GELİŞTİRME tohumlarının saklanan birleşim dosyalarından (results/comparison/gelistirme/birlesim/)
okur; hiçbir şey koşmaz, hiçbir şeye yazmaz. Sınama tohumlarına bakmaz.

Sorular:
  1. Dondurulmuş K2 ayarının ağacında kaç karşılaşma kökte kalıyor (hiçbir kavrama girmiyor)?
  2. K1 ayarının ağacı öğrenirken NRA'nın belleğinin kaç katını kullanıyor?
  3. Aynı ağaçların öteki okumaları (kullanılmayan satırlar) ne veriyor?

Kullanım:  python -B experiments\\independent-checks\\verify_kars_kok_kilidi.py
"""
import glob
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
GEL = os.path.join(ROOT, "results", "comparison", "gelistirme")


def oku(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def ort(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else float("nan")


for K in (100, 1000):
    dosyalar = sorted(glob.glob(os.path.join(GEL, "birlesim", f"birlesim_{K}_*.json")))
    print(f"\n=== {K} kategori — geliştirme tohumları (SONUÇ DEĞİL), {len(dosyalar)} dosya")
    top = {"nra": [], "k2": [], "k1kesit": [], "k1kal": [], "k1agac_k2": [], "k2agac_kesit": []}
    for p in dosyalar:
        r = oku(p)
        if "hata" in r:
            print("  başarısız iş:", os.path.basename(p))
            continue
        s = r["seed"]
        nra = oku(os.path.join(GEL, "ogrenme", f"nra_{K}_{s}.json"))
        n_enc = nra["n_enc"]
        t2, t1 = r["cobweb"]["K2"], r["cobweb"]["K1"]
        print(f"  tohum {s}: NRA katı {nra['puan']['kati']:.3f}, kavram {nra['puan']['kavram']}, bellek {nra['bellek']['toplam']}"
              f" (hedef_n {r['hedef_n']}, bellek_siniri {r['bellek_siniri']:.0f})")
        for ad, t in (("K2 ayarının ağacı", t2), ("K1 ayarının ağacı", t1)):
            k2 = t["K2"]
            print(f"     {ad}: düğüm {t['agac']['dugum']:6d}, kök çocuğu {t['agac'].get('kok_cocugu')}, bellek {t['bellek']:8d}"
                  f" (NRA'nın {t['bellek'] / nra['bellek']['toplam']:.2f} katı, aşım {t['bellek_asimi']}), işlemci {t['cpu_sn']:.0f} sn | "
                  f"tamamı/belleğe indirilmiş: katı {k2['kati']:.3f}, kavram {k2['kavram']}, kökte kalan karşılaşma {k2['sahipsiz']} / {n_enc}"
                  f", indirildi {k2.get('indirildi')} | kesit {t['K1']['kesit']['kati']:.3f} (kökte/kesit üstünde kalan {t['K1']['kesit']['sahipsiz']})"
                  f", kalabalık {t['K1']['kalabalik']['kati']:.3f} | kendi sınıflandırması {t['yerel']['kati']:.3f}")
        top["nra"].append(nra["puan"]["kati"])
        top["k2"].append(t2["K2"]["kati"])
        top["k1kesit"].append(t1["K1"]["kesit"]["kati"])
        top["k1kal"].append(t1["K1"]["kalabalik"]["kati"])
        top["k1agac_k2"].append(t1["K2"]["kati"])
        top["k2agac_kesit"].append(t2["K1"]["kesit"]["kati"])
    if top["nra"]:
        n = top["nra"]
        print(f"  ortalama: NRA {ort(n):.4f}")
        for ad, k, not_ in (("K2 (asıl satır: K2 ayarı, ağacın tamamı)", "k2", "hükme girer"),
                            ("K1 (asıl satır: K1 ayarı, kesit)", "k1kesit", "hükme girer"),
                            ("K1 ayarının ağacı, belleğe indirilmiş tamamı", "k1agac_k2", "saklanıyor, hükme girmiyor"),
                            ("K1 ayarı, kalabalık yol", "k1kal", "saklanıyor, hükme girmiyor"),
                            ("K2 ayarının ağacı, kesit", "k2agac_kesit", "saklanıyor, hükme girmiyor")):
            d = [a - b for a, b in zip(n, top[k])]
            print(f"    {ad:<46} COBWEB {ort(top[k]):.4f}  fark NRA − COBWEB {ort(d):+.4f}  tohum tohum {[round(x, 3) for x in d]}  [{not_}]")
sys.stdout.flush()
