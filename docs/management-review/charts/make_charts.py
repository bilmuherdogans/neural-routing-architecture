"""Yönetim değerlendirmesi grafikleri — yalnızca projedeki HAM sonuç dosyalarından üretilir.

    python docs/management-review/charts/make_charts.py
    CHART_LANG=en python docs/management-review/charts/make_charts.py     # g1_category_accuracy.en.png, ...

Turkish is the source. With CHART_LANG (en, de, fr, es, zh, ar, ja) every text of a chart is translated from
``chart_strings.json`` (Turkish text -> translation) and the file gets the language suffix.

Hiçbir nokta elle girilmez; her grafiğin kaynağı başlığın altındaki notta ve NRA_EVIDENCE_REGISTER.md'de yazılıdır.
Kaynak koda ve sonuç dosyalarına yazmaz.
"""
import glob
import json
import os
import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
J = lambda *p: json.load(open(os.path.join(ROOT, *p), encoding="utf-8"))  # noqa: E731
plt.rcParams.update({"font.size": 10, "axes.grid": True, "grid.alpha": .3, "figure.dpi": 130})

LANG = os.environ.get("CHART_LANG", "tr")
CATALOG = {}
if LANG != "tr":
    CATALOG = json.load(open(os.path.join(HERE, "chart_strings.json"), encoding="utf-8"))
    if LANG in ("zh", "ja", "ar"):
        plt.rcParams["font.family"] = ["DejaVu Sans", {"zh": "Microsoft YaHei", "ja": "Yu Gothic", "ar": "Segoe UI"}[LANG]]
MISSING = set()
_TEMPLATES = [(re.compile("^" + re.escape(k).replace(re.escape("{n}"), r"([\d.,]+)") + "$"), k)
              for k in CATALOG if "{n}" in k]


def L(s, shape=True):
    """Turkish chart text in the chart language: whole text, a template with {n}, or line by line."""
    if LANG == "tr" or not re.search(r"[^\W\d_]", s):
        return s
    if s in CATALOG and CATALOG[s].get(LANG):
        out = CATALOG[s][LANG]
    else:
        for rx, k in _TEMPLATES:
            m = rx.match(s)
            if m and CATALOG[k].get(LANG):
                out = CATALOG[k][LANG]
                for g in m.groups():
                    out = out.replace("{n}", g, 1)
                break
        else:
            if "\n" in s:
                return "\n".join(L(x, shape) for x in s.split("\n"))
            MISSING.add(s)
            return s
    return ar_shape(out) if shape else out


def ar_shape(s):
    """matplotlib neither joins Arabic letters nor orders right-to-left text: do both, line by line."""
    if LANG != "ar":
        return s
    import arabic_reshaper
    from bidi.algorithm import get_display
    return "\n".join(get_display(arabic_reshaper.reshape(x), base_dir="R") if re.search("[\u0600-\u06ff]", x) else x
                     for x in s.split("\n"))


def wrap_units(s, units):
    """Line breaks by display width (a wide CJK character counts 2), at spaces where there are any."""
    lines, cur, n = [], "", 0
    for tok in re.findall(r"\S+\s*|\s+", s) if LANG == "ar" else list(s):
        w = sum(2 if ord(c) > 0x2E80 else 1 for c in tok)
        if n + w > units and cur.strip() and tok not in "。、，．）)」』":   # no line starts with closing punctuation
            lines.append(cur.rstrip()); cur, n = "", 0
        cur += tok; n += w
    return "\n".join(lines + [cur.rstrip()])


def save(fig, name, note):
    for t in fig.findobj(matplotlib.text.Text):
        if t.get_text():
            t.set_text(L(t.get_text()))
    for ax in fig.axes:                                # tick labels are rebuilt at draw time: set them as fixed text
        for get, setter in ((ax.get_xticklabels, ax.set_xticklabels), (ax.get_yticklabels, ax.set_yticklabels)):
            labs = [x.get_text() for x in get()]
            if LANG != "tr" and any(re.search(r"[^\W\d_]", x) and not x.startswith("$") for x in labs):
                ticks = ax.get_xticks() if setter == ax.set_xticklabels else ax.get_yticks()
                fs = get()[0].get_fontsize()
                setter_ticks = ax.set_xticks if setter == ax.set_xticklabels else ax.set_yticks
                setter_ticks(ticks)
                setter([L(x) for x in labs], fontsize=fs)
    if LANG in ("zh", "ja", "ar"):                     # matplotlib cannot wrap these itself
        n = wrap_units(L(note, shape=False), int(fig.get_figwidth() * 19))
        fig.text(0.01, 0.005, ar_shape(n), fontsize=6.5, color="#555", ha="left", va="bottom")
    else:
        fig.text(0.01, 0.005, L(note), fontsize=6.5, color="#555", ha="left", va="bottom", wrap=True)
    fig.tight_layout(rect=(0, 0.04 if LANG not in ("zh", "ja", "ar") else 0.07, 1, 1))
    if LANG != "tr":
        name = name.replace(".png", f".{LANG}.png")
    fig.savefig(os.path.join(HERE, name))
    plt.close(fig)
    print("yazıldı", name)


# ---- G1 / G3: kategori sayısı – doğruluk; NRA / COBWEB --------------------------------------------------------
oz = J("results", "comparison", "test", "summary.json")
rows = {"NRA 0.1.0": "nra", "COBWEB (aynı kavram sayısı)": "K1", "COBWEB (aynı bellek)": "K2",
        "Etiketleri bilen referans": "etiketli_cogunluk"}
fig, ax = plt.subplots(figsize=(6.6, 4.2))
for lab, key in rows.items():
    xs, ys, es = [], [], []
    for K in ("100", "1000"):
        v = oz["soru1"][K][key]["kati"]
        xs.append(int(K)); ys.append(v["ort"]); es.append(v["ss"])
    ax.errorbar(xs, ys, yerr=es, marker="o", capsize=3, label=lab)
ax.set_xscale("log"); ax.set_xticks([100, 1000]); ax.set_xticklabels(["100", "1.000"])
ax.set_xlabel("Gerçek kategori sayısı (sentetik dünya)"); ax.set_ylabel("Katı doğruluk (10 sınama tohumu, ort. ± ss)")
ax.set_title("G1 · Kategori sayısı ve doğruluk: NRA 0.1.0 ve COBWEB"); ax.legend(fontsize=8)
save(fig, "g1_category_accuracy.png", "Kaynak: results/comparison/test/summary.json (soru1). 100 kategori: 10.000, 1.000 kategori: 40.000 karşılaşma. "
     "1.000 kategoride 'aynı bellek' COBWEB ayarı 10 tohumun 8'inde kökte kilitlendi (rapor Bölüm 1).")

fig, ax = plt.subplots(figsize=(6.6, 4.0))
labs = list(rows); x = np.arange(len(labs)); w = 0.38
for i, K in enumerate(("100", "1000")):
    ys = [oz["soru1"][K][rows[l]]["kati"]["ort"] for l in labs]; es = [oz["soru1"][K][rows[l]]["kati"]["ss"] for l in labs]
    ax.bar(x + (i - .5) * w, ys, w, yerr=es, capsize=3, label=("100 kategori" if K == "100" else "1.000 kategori"))
ax.set_xticks(x); ax.set_xticklabels([l.replace(" (", "\n(") for l in labs], fontsize=8)
ax.set_ylabel("Katı doğruluk"); ax.set_title("G3 · Yöntem karşılaştırması (aynı veri, önceden yazılmış protokol)"); ax.legend()
save(fig, "g3_method_comparison.png", "Kaynak: results/comparison/test/summary.json (soru1); sınama tohumları 9000–9009, tek kullanım.")

# ---- G2 / G7: kavram sayısı – sorgu maliyeti (kesin rejim, kurulmuş graflar) ---------------------------------------
agg = {}
for f in sorted(glob.glob(os.path.join(ROOT, "results", "run_full", "constructed_*.json"))):
    r = json.load(open(f, encoding="utf-8"))
    a = agg.setdefault(r["N"], {"V": [], "msg": [], "hops": []})
    a["V"].append(r["exact"]["V_total"]["mean"]); a["msg"].append(r["exact"]["messages"]["mean"]); a["hops"].append(r["exact"]["hops"]["mean"])
Ns = sorted(agg)
fig, ax = plt.subplots(figsize=(6.6, 4.2))
for key, lab in (("V", "Ziyaret edilen düğüm"), ("msg", "Mesaj"), ("hops", "Atlama (birleştirmesiz)")):
    ax.errorbar(Ns, [np.mean(agg[n][key]) for n in Ns], yerr=[np.std(agg[n][key], ddof=1) for n in Ns], marker="o", capsize=3, label=lab)
ax.plot(Ns, Ns, "k--", label="Tam arama (her kavrama bakmak)")
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("Kavram sayısı (gerçek hiyerarşiden kurulmuş graf)")
ax.set_ylabel("Sorgu başına ortalama"); ax.set_title("G2/G7 · Kavram sayısı ve sorgu maliyeti (kesin rejim, 0.1.0)"); ax.legend(fontsize=8)
save(fig, "g2_g7_concept_query_cost.png", "Kaynak: results/run_full/constructed_*.json (5 sınama tohumu, 2000–2004; exact.V_total / messages / hops ortalamaları). "
     "Öğrenilmiş graflar bu ölçeklere ulaşmadı; bu eğri KURULMUŞ graflar içindir.")

# ---- G4: sürüm bazında (0.1.0 → 0.2), görüntü sınama kümesi ---------------------------------------------------
s = J("experiments", "v02-measurements", "measure_test.json")
arms = [("0.1.0", "0.1.0"), ("P4a+P3+P6g50", "0.2 (düzenek ayarı)")]
fig, axs = plt.subplots(1, 2, figsize=(8.6, 3.9), sharey=True)
for ax, (cond, title) in zip(axs, (("cok_adli", "Ad verilerek öğretim"), ("cok_adsiz", "Ad verilmeden öğretim"))):
    met = [("dogru", "Sınama doğruluğu"), ("tek_kavram_orani", "Nesne başına\ntek kavram"), ("yeni_yanlis", "Yeni nesnede\nyanlış 'tanıyorum'")]
    x = np.arange(len(met))
    for i, (k, lab) in enumerate(arms):
        ax.bar(x + (i - .5) * .38, [s[k][cond][m] for m, _ in met], .38, label=lab)
    ax.set_xticks(x); ax.set_xticklabels([m[1] for m in met], fontsize=8); ax.set_title(title, fontsize=10); ax.set_ylim(0, 1.05)
axs[0].set_ylabel("Oran"); axs[0].legend(fontsize=8)
fig.suptitle("G4 · Sürüm karşılaştırması: 48 sentetik nesne, hiç bakılmamış sınama kümesi", fontsize=11)
save(fig, "g4_version_comparison.png", "Kaynak: experiments/v02-measurements/measure_test.json (tek koşu, tek tohum; örnek belleği YOK, yalnız NRA). "
     "0.1.0 adı kullanamaz; 'adlı' sütununda 0.1.0 değeri adsız ile aynıdır. İki panel farklı koşullardır.")

# ---- G5: bilinen / bilinmeyen (gerçek kamera deneyi) ------------------------------------------------------------
d = J("apps", "webcam-demo", "deney_kayitlari", "deney-20261122-203259.json")
sc = d["score"]
fig, axs = plt.subplots(1, 2, figsize=(8.6, 3.9))
for ax, yab, title in ((axs[0], False, "Öğretilen nesneler (35 soru)"), (axs[1], True, "Öğretilmemiş nesneler (12 soru)")):
    rs = [r for r in sc if r["yabanci"] == yab]
    yollar = sorted({r["yol"] for r in rs})
    cats = [("dogru", "Doğru tanıdı")] if not yab else []
    cats += [("emin", "Emin değilim"), ("yanlis", "Yanlış 'tanıyorum'"), ("bilmiyor", "Tanımıyorum")]
    bottom = np.zeros(len(yollar))
    for key, lab in cats:
        vals = np.array([sum(r[key] for r in rs if r["yol"] == y) for y in yollar], dtype=float)
        ax.bar(yollar, vals, bottom=bottom, label=lab); bottom += vals
    ax.set_title(title, fontsize=10); ax.legend(fontsize=7); ax.set_ylabel("Soru sayısı")
fig.suptitle("G5 · Gerçek kamera deneyi (12 nesne, adlı öğretim, tek oturum)", fontsize=11)
save(fig, "g5_real_camera.png", "Kaynak: apps/webcam-demo/deney_kayitlari/deney-20261122-203259.json. Tek oturum; nesne yerleştirmede en az bir hata şüphesi var; "
     "istatistiksel güç düşük. Öğretilmemiş nesnede doğru davranış 'tanımıyorum'dur.")

# ---- G6: bellek / kavram sayısı (öğrenilmiş graflar) -------------------------------------------------------------
pts = []
for f in sorted(glob.glob(os.path.join(ROOT, "results", "run_full", "learned_*.json"))):
    r = json.load(open(f, encoding="utf-8"))
    m = r["memory"]
    pts.append((r["structure"]["concepts"], m["pool_items"], m["episodes"], m["association_links"], m["unresolved_items"], r["N_true"]))
pts.sort()
fig, ax = plt.subplots(figsize=(6.6, 4.2))
c = [p[0] for p in pts]
for i, lab in ((1, "Saklı örnek (havuz + etkin örnek)"), (2, "Olay kaydı"), (3, "Çağrışım bağlantısı"), (4, "Çözülmemiş kayıt")):
    ax.scatter(c, [p[i] for p in pts], label=lab, s=28)
ax.set_xlabel("Öğrenilen kavram sayısı"); ax.set_ylabel("Kayıt sayısı"); ax.set_title("G6 · Bellek kalemleri ve kavram sayısı (öğrenilmiş graflar, 0.1.0)"); ax.legend(fontsize=8)
save(fig, "g6_memory_concepts.png", f"Kaynak: results/run_full/learned_*.json ({len(pts)} koşu; 100 ve 1.000 kategorili dünyalar karışık). Bayt değil KAYIT sayısıdır; "
     "kavram sayısı aralığı dardır.")

# ---- G8: öğrenme süresince kavram sayısı ve ziyaret ---------------------------------------------------------------
fig, axs = plt.subplots(1, 2, figsize=(8.6, 3.8))
for f in sorted(glob.glob(os.path.join(ROOT, "results", "run_full", "learned_*.json"))):
    r = json.load(open(f, encoding="utf-8"))
    xs = [p["encounters"] for p in r["curve"]]
    st = "-" if r["N_true"] == 100 else "--"
    axs[0].plot(xs, [p["concepts"] for p in r["curve"]], st, marker="o", ms=3, label=f"{r['N_true']} kategori, tohum {r['seed']}")
    axs[1].plot(xs, [p["V_mean_window"] for p in r["curve"]], st, marker="o", ms=3)
axs[0].set_xlabel("Karşılaşma"); axs[0].set_ylabel("Öğrenilen kavram"); axs[0].legend(fontsize=6.5)
axs[1].set_xlabel("Karşılaşma"); axs[1].set_ylabel("Sorgu başına ziyaret (pencere ort.)")
fig.suptitle("G8 · Öğrenme süresince kavram sayısı ve sorgu maliyeti (0.1.0)", fontsize=11)
save(fig, "g8_learning_process.png", "Kaynak: results/run_full/learned_*.json (curve). Ham kayıtta öğrenme süresince DOĞRULUK eğrisi yoktur; "
     "doğruluğun zamanla değişimi için yalnızca simülasyon raporu 9.7'deki tablo vardır.")

# ---- P4: aday kuyruğu, sentetik dünya (geliştirme tohumları) ------------------------------------------------------
fig, axs = plt.subplots(1, 2, figsize=(8.6, 3.8))
for ax, K in zip(axs, (100, 1000)):
    p = J("experiments", "v02-measurements", f"p4_synthetic_{K}.json")
    keys = sorted(p)
    ax.bar(range(len(keys)), [p[k]["puan"]["kati"] for k in keys])
    ax.set_xticks(range(len(keys))); ax.set_xticklabels([k.replace("/", "\ntohum ") for k in keys], fontsize=7)
    ax.set_title(f"{K:,} kategori".replace(",", "."), fontsize=10); ax.set_ylabel("Katı doğruluk")
fig.suptitle("G9 · Aday kuyruğu (14.15) — yalnızca GELİŞTİRME tohumları", fontsize=11)
save(fig, "g9_candidate_queue.png", "Kaynak: experiments/v02-measurements/p4_synthetic_100.json ve p4_synthetic_1000.json. Sınama tohumlarıyla doğrulanmadı; "
     "1.000 kategoride tek tohum.")

if MISSING:
    print("untranslated:", len(MISSING))
    for m in sorted(MISSING):
        print("  ", repr(m))
