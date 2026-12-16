"""Duman: deney işlerinin (karsilastirma/isler.py) küçük bir dünyada uçtan uca çalıştığını görmek için.

    python -m karsilastirma.duman.is_duman
"""
import json
import pickle
import time

import numpy as np

from karsilastirma import isler
from karsilastirma.isler import (is_arama_hnsw, is_arama_nra, is_ogrenme_cobweb, is_ogrenme_nra)


def kisalt(d, derinlik=0):
    if isinstance(d, dict):
        return {k: kisalt(v, derinlik + 1) for k, v in d.items()}
    if isinstance(d, float):
        return round(d, 4)
    return d


if __name__ == "__main__":
    t = time.time()
    r = is_arama_nra(1000, 801, "duman", n_sorgu=200)
    print("arama_nra", round(time.time() - t, 1), "sn; tam arama farkı", r["tam_arama_fark"], "üretimle", r["uretimle_ayni"],
          "bellek", kisalt(r["dizin_bellegi"]))
    for kol in ("U", "D"):
        k = r["kollar"][kol]
        print("  ", kol, "kesin:", kisalt({x: k["kesin"][x] for x in ("recall", "rakip_tam", "A", "B", "V_kavram", "V_dizin", "sinir_hesabi", "mesaj", "atlama", "tur")}))
        print("     bütçe → recall/A/B:", "  ".join(f"{b}: {k[str(b)]['recall']:.3f}/{k[str(b)]['A']:.0f}/{k[str(b)]['B']:.0f}" for b in isler.BUTCELER))
    t = time.time()
    ay = [{"tur": tur, "M": 8, "efc": 200} for tur in ("merkez", "kl_geri")] + [{"tur": "merkez", "M": 8, "efc": 100, "extend": True, "keep": False}]
    r = is_arama_hnsw(1000, 801, "duman", ay, n_sorgu=200)
    print("arama_hnsw", round(time.time() - t, 1), "sn; nra dizin belleği", kisalt(r["nra_dizin_bellegi"]))
    for ad, a in r["ayarlar"].items():
        print("  ", ad, "bellek", kisalt(a["bellek"]), "kurulum uzaklık", round(a["kurulum_uzaklik"]))
        print("     ef → recall/rakip/A/B:", "  ".join(f"{e}: {a['ef'][str(e)]['recall']:.3f}/{a['ef'][str(e)]['rakip_tam']:.2f}/{a['ef'][str(e)]['A']:.0f}/{a['ef'][str(e)]['B']:.0f}" for e in (4, 8, 16, 32, 64, 256)))
    t = time.time()
    rn = is_ogrenme_nra(100, 801, 4000, "duman")
    print("ogrenme_nra", round(time.time() - t, 1), "sn; cpu/1000", round(rn["cpu_sn_1000"], 2), "puan", kisalt(rn["puan"]))
    print("   dcr", kisalt(rn["dcr"]), "bellek", rn["bellek"], "puanlayıcı aynı:", rn["puanlayici_ayni"], kisalt(rn["rapor_tanimi_ilk300"]))
    print("   kapsama", kisalt(rn["kapsama"]))
    print("   etiketli kimlik", kisalt(rn["etiketli_kimlik"]))
    print("   etiketli çoğunluk", kisalt(rn["etiketli_cogunluk"]))
    with open(isler.durum_yolu("duman", 100, 801, 4000), "rb") as f:
        s2 = pickle.load(f)
    print("   durum geri okundu: kavram", s2.n_concepts())
    t = time.time()
    ay = [{"acuity": 0.1, "cutoff": 0.03}, {"acuity": 0.1, "cutoff": 0.03, "cut_mode": "kapat"},
          {"acuity": 0.1, "cutoff": 0.01, "acu_mode": "kirpma"}]
    rc = is_ogrenme_cobweb(100, 801, 4000, "duman", ay, rn["puan"]["kavram"], rn["bellek"]["toplam"])
    print("ogrenme_cobweb", round(time.time() - t, 1), "sn")
    for ad, a in rc["ayarlar"].items():
        print("  ", ad, "agac", a["agac"], "bellek", a["bellek"], "aşım", a["bellek_asimi"], "cpu/1000", round(a["cpu_sn_1000"], 2),
              "dcr", round(a["dcr"]["DCR"], 3))
        print("      K2", kisalt({k: a["K2"][k] for k in ("kavram", "kati", "esnek", "esiksiz", "kati_gorulen30", "kavrami_olan_kategori", "indirildi")}))
        for yol, p in a["K1"].items():
            print("      K1", yol, kisalt({k: p[k] for k in ("kavram", "kok", "kati", "esnek", "kavrami_olan_kategori")}))
        print("      yerel", kisalt(a["yerel"]))
    json.dumps(rc, default=lambda o: o.item() if isinstance(o, np.generic) else str(o))
