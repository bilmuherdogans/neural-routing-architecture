"""Karşılaştırma protokolü, Soru 1: eşleme kuralının katmanlı ve düz kavram kümelerine etkisi.

Katı doğruluk, en yüksek kanıtlı kavramın "eşlemesi" sondanın gerçek kategorisiyse doğru sayar.
Protokoldeki eşleme (rapor 9.5): kavramın ALT AĞINA atanmış karşılaşmaların çoğunluk kategorisi.
Bu betik aynı kavram kümelerini ikinci bir eşlemeyle de puanlar: kavrama DOĞRUDAN atanmış
karşılaşmaların çoğunluk kategorisi. Düz bir kümede (ebeveyn yok) iki eşleme aynıdır; katmanlı
bir kümede ebeveyn kavramların eşlemesi değişir.

Yalnızca GELİŞTİRME tohumları (1000-1003). Sınama tohumları kullanılmaz. Hiçbir sonuç dosyasına
yazmaz; çıktı experiments/independent-checks/out_kars_esleme_<K>.json.

Kullanım (proje kökünden):  python -B experiments\\independent-checks\\verify_comparison_matching.py [işçi sayısı]
"""
import glob
import json
import os
import pickle
import sys
import time
from collections import Counter

sys.dont_write_bytecode = True
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, os.path.join(ROOT, "src"))

GELISTIRME = (1000, 1001, 1002, 1003)
# Bağımsız değişkenler: [işçi sayısı] [kategori sayısı] [karşılaşma sayısı] [yalniz_nra]
K = int(sys.argv[2]) if len(sys.argv) > 2 else 100
N_ENC = int(sys.argv[3]) if len(sys.argv) > 3 else 10000
YALNIZ_NRA = len(sys.argv) > 4 and sys.argv[4] == "yalniz_nra"      # COBWEB ağaçları yeniden öğrenilmez
N_SONDA = 1000
K1_AYAR = {"acuity": 0.15, "cutoff": 0.01, "cut_mode": "kapat"}      # frozen_choices.json: cobweb.K1
K2_AYAR = {"acuity": 0.05, "cutoff": 0.05}                           # frozen_choices.json: cobweb.K2


def iki_esleme(sysm, w, probes, pobs, truth, counts, ek_esleme=None):
    """Aynı kavram kümesini iki (ya da üç) eşlemeyle puanlar; kanıt matrisi bir kez hesaplanır."""
    import numpy as np
    from comparison.jobs import M
    from comparison.metrics import KavramKumesi, dogruluk
    st = sysm.state
    kk = KavramKumesi(st)
    E = kk.kanit_matrisi(pobs)
    ebeveyn = {p for ps in kk.parents.values() for p in ps}
    T = st.cfg.params.T_recog
    best = E.argmax(axis=1)
    bilinen = E.max(axis=1) >= T
    out = {"kavram": kk.N, "ebeveyn_kavram": len(ebeveyn),
           "en_iyi_ebeveyn_payi": float(np.mean([kk.ids[int(b)] in ebeveyn for b, k in zip(best, bilinen) if k]))
           if bilinen.any() else 0.0,
           "bilinen_payi": float(bilinen.mean())}
    esl = {"alt_ag": M.concept_majority(st, truth), "dogrudan": M.own_majority(st, truth)}
    if ek_esleme is not None:
        esl["kimlik"] = ek_esleme
    for ad, mp in esl.items():
        d = dogruluk(kk, w, probes, pobs, mp, st.cfg.params, E=E, counts=counts)
        out[ad] = {k: d[k] for k in ("kati", "esnek", "esiksiz", "kati_gorulen30")}
    # iki eşlemenin ayrıştığı kavram sayısı
    out["esleme_farkli_kavram"] = sum(1 for c in kk.ids if esl["alt_ag"].get(c) != esl["dogrudan"].get(c))
    out["dogrudan_eslemesi_olmayan"] = sum(1 for c in kk.ids if c not in esl["dogrudan"])
    return out


def saklanan(seed):
    res = os.path.join(ROOT, "results", "comparison", "development", "learning")
    with open(os.path.join(res, f"nra_{K}_{seed}.json"), encoding="utf-8") as f:
        nra = json.load(f)
    cw = {}
    for p in sorted(glob.glob(os.path.join(res, f"cobweb*_{K}_{seed}*.json"))):
        with open(p, encoding="utf-8") as f:
            r = json.load(f)
        if r["K"] == K and r["seed"] == seed:
            cw.update(r["ayarlar"])
    return nra, cw


def bir_tohum(seed):
    t0 = time.time()
    from comparison import jobs as I
    from comparison.transform import agactan_sistem, bellege_sigdir, en_kalabalik, etiketli_referans, kesit
    assert seed in GELISTIRME, "yalnızca geliştirme tohumları"
    w = I.make_world(I.WorldConfig(n_categories=K), seed=seed)
    recs, rows, truth = I.akis_verisi(w, seed, N_ENC)
    probes = I.query_set(w, seed + 7, N_SONDA, novel_frac=0.0)
    pobs = I.gozlemler(w.schema, probes)
    counts = Counter(truth.values())
    nra_s, cw_s = saklanan(seed)
    out = {"seed": seed, "sonda_ic_payi": nra_s["kapsama"]["sonda_ic"],
           "sonda_gorulmeyen_payi": nra_s["kapsama"]["sonda_gorulmeyen"]}

    # NRA: geliştirme koşusunun sakladığı durum
    with open(os.path.join(ROOT, "results", "comparison", "development", "state", f"nra_{K}_{seed}_{N_ENC}.pkl"), "rb") as f:
        sysm = pickle.load(f)
    out["nra"] = iki_esleme(sysm, w, probes, pobs, truth, counts)
    out["nra"]["saklanan_kati"] = nra_s["puan"]["kati"]
    n_nra = out["nra"]["kavram"]
    bellek_siniri = nra_s["bellek"]["toplam"]

    # Etiketli referans
    cfg = I.Config(seed=seed).with_impl(verify_structural="off")
    s_ref, a2c = etiketli_referans(w, cfg, recs, rows)
    out["etiketli"] = iki_esleme(s_ref, w, probes, pobs, truth, counts, {cid: k for k, cid in a2c.items()})
    out["etiketli"]["saklanan_kimlik"] = nra_s["etiketli_kimlik"]["kati"]
    out["etiketli"]["saklanan_cogunluk"] = nra_s["etiketli_cogunluk"]["kati"]

    # COBWEB: dondurulmuş K1 ve K2 ayarları
    for etiket, ayar in (() if YALNIZ_NRA else (("cw_K1ayari", K1_AYAR), ("cw_K2ayari", K2_AYAR))):
        ad = I.cobweb_ayar_adi(ayar)
        tree, cpu = I.cobweb_ogren(w.schema, recs, rows, ayar)
        blok = {"ayar": ad, "dugum": tree.ozet()["dugum"], "cpu_sn": cpu}
        for yol in ("kalabalik", "kesit"):
            keep = None if tree.ozet()["dugum"] <= n_nra else (en_kalabalik(tree, n_nra) if yol == "kalabalik" else kesit(tree, n_nra))
            s1, _ = agactan_sistem(tree, w.schema, cfg, rows, keep, yonlendirme=False)
            blok["K1_" + yol] = iki_esleme(s1, w, probes, pobs, truth, counts)
            blok["K1_" + yol]["saklanan_kati"] = cw_s[ad]["K1"][yol]["kati"] if ad in cw_s else None
        keep2 = bellege_sigdir(tree, bellek_siniri)
        s2, _ = agactan_sistem(tree, w.schema, cfg, rows, keep2, yonlendirme=False)
        blok["K2"] = iki_esleme(s2, w, probes, pobs, truth, counts)
        blok["K2"]["saklanan_kati"] = cw_s[ad]["K2"]["kati"] if ad in cw_s else None
        out[etiket] = blok
    out["sure_sn"] = round(time.time() - t0, 1)
    return out


def main():
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    if workers > 1:
        import multiprocessing as mp
        with mp.Pool(workers) as pool:
            rs = pool.map(bir_tohum, GELISTIRME)
    else:
        rs = [bir_tohum(s) for s in GELISTIRME]
    with open(os.path.join(ROOT, "experiments", "independent-checks", f"out_comparison_matching_{K}{'_nra' if YALNIZ_NRA else ''}.json"), "w", encoding="utf-8") as f:
        json.dump(rs, f, ensure_ascii=False, indent=1)

    def ort(f):
        xs = [f(r) for r in rs]
        return sum(xs) / len(xs)

    def satir(ad, f):
        b = [f(r) for r in rs]
        a, d = [x["alt_ag"]["kati"] for x in b], [x["dogrudan"]["kati"] for x in b]
        sak = [x.get("saklanan_kati") for x in b]
        uyum = all(s is None or abs(s - v) < 1e-12 for s, v in zip(sak, a))
        print(f"{ad:<34} kavram {sum(x['kavram'] for x in b) / len(b):7.1f}  ebeveyn {sum(x['ebeveyn_kavram'] for x in b) / len(b):6.1f}  "
              f"alt ağ {sum(a) / len(a):.4f}  doğrudan {sum(d) / len(d):.4f}  fark {sum(d) / len(d) - sum(a) / len(a):+.4f}  "
              f"en iyi=ebeveyn {sum(x['en_iyi_ebeveyn_payi'] for x in b) / len(b):.3f}  saklananla aynı: {uyum}")
        print(f"{'':<34} tohum tohum alt ağ {[round(x, 3) for x in a]}  doğrudan {[round(x, 3) for x in d]}")

    print(f"K = {K}, tohumlar {GELISTIRME}; iç kategoriden gelen sonda payı {ort(lambda r: r['sonda_ic_payi']):.3f}, "
          f"akışta görülmeyen kategoriden {ort(lambda r: r['sonda_gorulmeyen_payi']):.3f}")
    satir("NRA", lambda r: r["nra"])
    satir("Etiketli referans", lambda r: r["etiketli"])
    print(f"{'':<34} kimlik eşlemesi {ort(lambda r: r['etiketli']['kimlik']['kati']):.4f} "
          f"(saklanan {ort(lambda r: r['etiketli']['saklanan_kimlik']):.4f}; çoğunluk saklanan {ort(lambda r: r['etiketli']['saklanan_cogunluk']):.4f})")
    for e in (() if YALNIZ_NRA else ("cw_K1ayari", "cw_K2ayari")):
        print(f"-- COBWEB {rs[0][e]['ayar']}  (ağaç {ort(lambda r: r[e]['dugum']):.0f} düğüm)")
        for y in ("K1_kalabalik", "K1_kesit", "K2"):
            satir("  " + y, lambda r, e=e, y=y: r[e][y])
    print("süre (sn):", [r["sure_sn"] for r in rs])


if __name__ == "__main__":
    main()
