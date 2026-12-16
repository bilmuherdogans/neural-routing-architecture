"""Duman: birleşim işinin (Soru 3) küçük bir dünyada çalıştığını görmek için.

    python -m karsilastirma.duman.birlesim_duman     (önce is_duman koşulmuş olmalı: NRA durumu oradan okunur)
"""
import time

from karsilastirma.isler import is_birlesim

if __name__ == "__main__":
    t = time.time()
    sec = {"hnsw": {"ayar": {"tur": "merkez", "M": 8, "efc": 200, "extend": False, "keep": True}},
           "cobweb": {"K1": {"ayar": {"acuity": 0.1, "cutoff": 0.03, "cut_mode": "kapat"}, "yol": "kesit"},
                      "K2": {"ayar": {"acuity": 0.1, "cutoff": 0.03}}}}
    r = is_birlesim(100, 801, 4000, "duman", sec, n_sorgu=300)
    print("süre", round(time.time() - t, 1), "hedef_n", r["hedef_n"], "bellek sınırı", r["bellek_siniri"])
    for ad, k in r["kumeler"].items():
        print(ad, "kavram", k["kavram"], "tam arama katı", round(k["tam_arama"]["kati"], 3), "nra≠tam:", k["nra_kesin_arama_tam_aramadan_farkli"],
              "dizin belleği U/D", round(k["dizin_bellegi"]["U"]["kavram_basina"]), round(k["dizin_bellegi"]["D"]["kavram_basina"]),
              "hnsw", {x: round(v, 1) for x, v in k["hnsw_bilgi"]["bellek"].items()})
        for arm in ("nra_U", "nra_D"):
            a = k[arm]
            print("   ", arm, "kesin: A %.1f B %.1f katı %.3f |" % (a["kesin"]["A"], a["kesin"]["B"], a["kesin"]["kati"]),
                  "  ".join(f"{c}: {a[c]['recall']:.2f}/{a[c]['A']:.0f}/{a[c]['kati']:.2f}" for c in ("8", "16", "32", "64")))
        a = k["hnsw"]
        print("    hnsw ", "  ".join(f"{c}: {a[c]['recall']:.2f}/{a[c]['A']:.0f}/{a[c]['B']:.0f}/{a[c]['kati']:.2f}" for c in ("1", "4", "16", "64", "256")))
    for ad, c in r["cobweb"].items():
        print("cobweb", ad, c["agac"], "K2", round(c["K2"]["kati"], 3), "K1", {y: round(p["kati"], 3) for y, p in c["K1"].items()}, "yerel", round(c["yerel"]["kati"], 3))
