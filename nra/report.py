"""Deney JSON'larından özet tablolar üretir.

    python -m nra.report results/run_full > results/run_full/summary.md
"""
from __future__ import annotations

import glob
import json
import math
import os
import sys
from collections import defaultdict

import numpy as np

from .harness import fit_alpha


def _load(d):
    rows = []
    for f in sorted(glob.glob(os.path.join(d, "*_*.json"))):
        if os.path.basename(f) == "meta.json":
            continue
        with open(f, encoding="utf-8") as fh:
            rows.append(json.load(fh))
    return rows


def _ms(xs, nd=1):
    a = np.asarray(xs, dtype=float)
    if a.size == 0:
        return "–"
    if a.size == 1:
        return f"{a[0]:.{nd}f}"
    return f"{a.mean():.{nd}f} ± {a.std(ddof=1):.{nd}f}"


def constructed_tables(rows) -> list[str]:
    out = []
    by = defaultdict(list)
    for r in rows:
        if r.get("kind") == "constructed" and "error" not in r:
            by[r["N"]].append(r)
    if not by:
        return out
    Ns = sorted(by)
    out.append("### Kesin rejim — kurulmuş graflar (tohum başına 300 sorgu; ortalama ± tohumlar arası ss)\n")
    out.append("| N kavram | tohum | INDEX | eşdeğerlik | b aynı (tanınan) | V_kavram | V_dizin | V_toplam | V/N | mesaj | atlama | tam arama V |")
    out.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for N in Ns:
        rs = by[N]
        eq = np.mean([r["exact"]["equivalent_rate"] for r in rs])
        beq = np.mean([r["exact"]["best_equal_rate_recognized"] for r in rs])
        vc = [r["exact"]["V_concept"]["mean"] for r in rs]
        vi = [r["exact"]["V_index"]["mean"] for r in rs]
        vt = [r["exact"]["V_total"]["mean"] for r in rs]
        ms = [r["exact"]["messages"]["mean"] for r in rs]
        hs = [r["exact"]["hops"]["mean"] for r in rs]
        out.append(f"| {N} | {len(rs)} | {_ms([r['index_nodes'] for r in rs], 0)} | {eq:.4f} | {beq:.4f} | "
                   f"{_ms(vc)} | {_ms(vi)} | {_ms(vt)} | {np.mean(vt) / N:.3f} | {_ms(ms)} | {_ms(hs)} | {N} |")
    out.append("")
    out.append("Mesaj türlerine göre sorgu başına ortalama — mesaj / atlama (kesin rejim; 6.3):\n")
    types = ["RECOGNIZE", "REPORT", "EXPAND", "EVALUATE", "REPORT_EVAL", "ALREADY_VISITED"]
    out.append("| N | " + " | ".join(types) + " |")
    out.append("|---|" + "---|" * len(types))
    for N in Ns:
        vals = [(np.mean([r["exact"]["msg_per_query"].get(t, 0.0) for r in by[N]]),
                 np.mean([r["exact"]["msg_per_query"].get("hops:" + t, 0.0) for r in by[N]])) for t in types]
        out.append(f"| {N} | " + " | ".join(f"{m:.1f} / {h:.1f}" for m, h in vals) + " |")
    out.append("")
    # Büyüme üssü
    seeds = sorted({r["seed"] for N in Ns for r in by[N]})
    alphas = {"V_total": [], "V_concept": [], "messages": [], "hops": []}
    for s in seeds:
        pts = [(N, next((r for r in by[N] if r["seed"] == s), None)) for N in Ns]
        pts = [(N, r) for N, r in pts if r is not None]
        if len(pts) >= 2:
            for key in alphas:
                alphas[key].append(fit_alpha([N for N, _ in pts], [r["exact"][key]["mean"] for _, r in pts])[0])
    out.append("Ampirik büyüme üssü V(N) ≈ a·N^α (tohum başına log–log uydurma; aralık: ortalama ± ss, "
               f"n={len(alphas['V_total'])} tohum; yalnızca sınanan {Ns[0]}–{Ns[-1]} aralığı için geçerli):\n")
    out.append("| ölçü | α | a (havuzlanmış) |")
    out.append("|---|---|---|")
    for key in alphas:
        allN = [N for N in Ns for _ in by[N]]
        allV = [r["exact"][key]["mean"] for N in Ns for r in by[N]]
        al, a = fit_alpha(allN, allV)
        out.append(f"| {key} | {_ms(alphas[key], 3)} | {a:.2f} |")
    out.append("")
    # Ardışık ölçekler arası yerel eğim
    out.append("Ardışık ölçekler arasındaki yerel eğim (V_toplam): " + ", ".join(
        f"{Ns[i]}→{Ns[i + 1]}: {math.log(np.mean([r['exact']['V_total']['mean'] for r in by[Ns[i + 1]]]) / np.mean([r['exact']['V_total']['mean'] for r in by[Ns[i]]])) / math.log(Ns[i + 1] / Ns[i]):.3f}"
        for i in range(len(Ns) - 1)) + "\n")
    # Bütçeli rejim
    keys = list(next(iter(by.values()))[0]["budgeted"].keys())
    out.append("### Bütçeli rejim — Recall@1 (tam aramaya göre, bilinen kavram sorguları) ve maliyet\n")
    out.append("Bütçe gösterimi `ilk→üst`: kısmi kalan sorgu bütçe 2 katına çıkarılarak üst sınıra kadar baştan yinelenir; "
               "yinelemelerin ziyaretleri toplama dahildir.\n")
    out.append("| N | bütçe | Recall@1 | V_toplam | mesaj | atlama | deneme sayısı |")
    out.append("|---|---|---|---|---|---|---|")
    for N in Ns:
        ex_v = np.mean([r["exact"]["V_total"]["mean"] for r in by[N]])
        out.append(f"| {N} | kesin (∞) | 1.000 | {ex_v:.1f} | {np.mean([r['exact']['messages']['mean'] for r in by[N]]):.1f} | "
                   f"{np.mean([r['exact']['hops']['mean'] for r in by[N]]):.1f} | 1.00 |")
        for k in keys:
            rr = [r["budgeted"][k] for r in by[N]]
            out.append(f"| {N} | {k} | {_ms([x['recall@1'] for x in rr], 3)} | {_ms([x['V_mean'] for x in rr])} | "
                       f"{_ms([x['msg_mean'] for x in rr])} | {_ms([x['hops_mean'] for x in rr])} | "
                       f"{np.mean([x['attempts_mean'] for x in rr]):.2f} |")
    out.append("")
    out.append("### Bileşen çıkarma (kesin rejim, 150 sorgu)\n")
    out.append("b aynı = tam aramayla aynı b, NO_MATCH sorguları DAHİL (B-1: eşik altında b yola bağlıdır).\n")
    out.append("| N | tam model V | tam model b aynı | s_min=0 V | s_min=0 b aynı | INDEX yok V | INDEX yok mesaj | INDEX yok ENTRY tablo boyu |")
    out.append("|---|---|---|---|---|---|---|---|")
    for N in Ns:
        rs = by[N]
        out.append(f"| {N} | {_ms([r['exact']['V_total']['mean'] for r in rs])} | "
                   f"{np.mean([r['exact']['best_equal_rate_all'] for r in rs]):.3f} | "
                   f"{_ms([r['ablations']['s_min=0']['V_total']['mean'] for r in rs])} | "
                   f"{np.mean([r['ablations']['s_min=0']['best_equal_rate_all'] for r in rs]):.3f} | "
                   f"{_ms([r['ablations']['no_INDEX']['V_total']['mean'] for r in rs])} | "
                   f"{_ms([r['ablations']['no_INDEX']['messages']['mean'] for r in rs])} | "
                   f"{_ms([r['ablations']['no_INDEX']['entry_table'] for r in rs], 0)} |")
    out.append("")
    out.append("Gerçek kategori doğruluğu (kurulmuş = dünyanın gerçek hiyerarşisinden kurulan graf; üst sınır referansı): " +
               ", ".join(f"N={N}: {_ms([r['oracle_accuracy']['acc_best_strict'] for r in by[N]], 3)}" for N in Ns) + "\n")
    return out


def learned_tables(rows) -> list[str]:
    out = []
    by = defaultdict(list)
    for r in rows:
        if r.get("kind") == "learned" and "error" not in r:
            by[r["N_true"]].append(r)
    if not by:
        return out
    out.append("### Öğrenilmiş graflar (sınama dünyaları)\n")
    out.append("| gerçek kategori | tohum | karşılaşma | öğrenilen kavram | INDEX | kök | derinlik | DCR | son durumda yinelenen | kavramı olan kategori | doğruluk (b, katı) | doğruluk (raporlanan, esnek) | yanlış mevcut oranı |")
    out.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for N in sorted(by):
        rs = by[N]
        out.append(f"| {N} | {len(rs)} | {rs[0]['encounters']} | {_ms([r['structure']['concepts'] for r in rs])} | "
                   f"{_ms([r['structure']['index_nodes'] for r in rs])} | {_ms([r['structure']['roots'] for r in rs])} | "
                   f"{_ms([r['structure']['max_depth'] for r in rs])} | {_ms([r['dcr']['DCR'] for r in rs], 3)} | "
                   f"{_ms([r['dcr']['duplicate_concepts_final'] for r in rs])} | {_ms([r['dcr']['categories_with_concept'] for r in rs])} | "
                   f"{_ms([r['accuracy']['acc_best_strict'] for r in rs], 3)} | {_ms([r['accuracy']['acc_reported_lenient'] for r in rs], 3)} | "
                   f"{_ms([r['wrong_existing']['rate'] for r in rs], 3)} |")
    out.append("")
    out.append("| gerçek kategori | kesin eşdeğerlik | V_toplam (son) | mesaj (son) | Recall@1 (16→256) | V (16→256) | bölgeler (güçlü/belirsiz/açıklanamayan) | yapısal işlemler | reddedilen yayın |")
    out.append("|---|---|---|---|---|---|---|---|---|")
    for N in sorted(by):
        rs = by[N]
        z = defaultdict(float)
        for r in rs:
            tot = sum(r["zones"].values())
            for k, v in r["zones"].items():
                z[k] += v / tot / len(rs)
        ops = defaultdict(float)
        for r in rs:
            for k, v in r["structure"]["ops"].items():
                ops[k] += v / len(rs)
        out.append(f"| {N} | {np.mean([r['exact']['equivalent_rate'] for r in rs]):.4f} | {_ms([r['exact']['V_total']['mean'] for r in rs])} | "
                   f"{_ms([r['exact']['messages']['mean'] for r in rs])} | {_ms([r['budgeted_16_256']['recall@1'] for r in rs], 3)} | "
                   f"{_ms([r['budgeted_16_256']['V_mean'] for r in rs])} | "
                   f"{z.get('strong', 0):.2f}/{z.get('uncertain', 0):.2f}/{z.get('unexplained', 0):.2f} | "
                   f"{', '.join(f'{k}={v:.1f}' for k, v in sorted(ops.items()))} | {sum(r['rejected_changes'] for r in rs)} |")
    out.append("")
    out.append("Öğrenme maliyeti ve bellek (karşılaşma başına / son durum):\n")
    out.append("| gerçek kategori | CONFIRM/karş. (mesaj / atlama) | PROTOTYPE_UPDATE/karş. | gölge değerlendirme/karş. | pekiştirme mesajı/karş. | süre (sn/1000 karş.) | havuz | çözülmemiş | olay | kayıplar |")
    out.append("|---|---|---|---|---|---|---|---|---|---|")
    for N in sorted(by):
        rs = by[N]
        n = rs[0]["encounters"]
        cons_msgs = [sum(v for k, v in r["cost_consolidation"].items() if k.isupper()) / n for r in rs]
        loss = defaultdict(float)
        for r in rs:
            for k, v in r["memory"]["loss"].items():
                loss[k] += v / len(rs)
        out.append(f"| {N} | {_ms([r['cost_learning'].get('CONFIRM', 0) / n for r in rs], 2)} / "
                   f"{_ms([r['cost_learning'].get('hops:CONFIRM', 0) / n for r in rs], 2)} | "
                   f"{_ms([(r['cost_learning'].get('PROTOTYPE_UPDATE', 0) + r['cost_consolidation'].get('PROTOTYPE_UPDATE', 0)) / n for r in rs], 2)} | "
                   f"{_ms([r['cost_learning'].get('shadow_evals', 0) / n for r in rs], 2)} | {_ms(cons_msgs, 1)} | "
                   f"{_ms([r['learn_seconds'] / n * 1000 for r in rs], 1)} | {_ms([r['memory']['pool_items'] for r in rs], 0)} | "
                   f"{_ms([r['memory']['unresolved_items'] for r in rs], 0)} | {_ms([r['memory']['episodes'] for r in rs], 0)} | "
                   f"{', '.join(f'{k}={v:.0f}' for k, v in sorted(loss.items()))} |")
    out.append("")
    out.append("INDEX terfi oranı (ikincil ölçüt): " + "; ".join(
        f"N={N}: terfi {np.mean([r['promotion_rate']['promotions'] for r in by[N]]):.1f} / sınama "
        f"{np.mean([r['promotion_rate']['trials'] for r in by[N]]):.1f} / kurulan INDEX "
        f"{np.mean([r['promotion_rate']['index_created'] for r in by[N]]):.1f}" for N in sorted(by)) + "\n")
    # Öğrenme sırasında V ~ kavram sayısı
    pts_c, pts_v = [], []
    for N in sorted(by):
        for r in by[N]:
            for c in r["curve"]:
                if c["concepts"] >= 10:
                    pts_c.append(c["concepts"])
                    pts_v.append(c["V_mean_window"])
    if len(pts_c) >= 3:
        al, a = fit_alpha(pts_c, pts_v)
        out.append(f"Öğrenme sırasında sorgu başına ziyaretin öğrenilen kavram sayısına göre büyümesi "
                   f"(bütün öğrenme eğrisi noktaları, {min(pts_c)}–{max(pts_c)} kavram): α ≈ {al:.3f}\n")
    return out


def retention_tables(rows) -> list[str]:
    rs = [r for r in rows if r.get("kind") == "retention" and "error" not in r]
    if not rs:
        return []
    out = ["### Eski bilginin korunması (erken tanıtılan %30 kategori; kategoriler akışın ilk yarısına yayılarak tanıtılır)\n",
           "| karşılaşma | kavram | doğruluk (b, katı) | doğruluk (raporlanan, esnek) |", "|---|---|---|---|"]
    cps = defaultdict(list)
    for r in rs:
        for c in r["checkpoints"]:
            cps[c["encounters"]].append(c)
    for n in sorted(cps):
        cs = cps[n]
        out.append(f"| {n} | {_ms([c['concepts'] for c in cs])} | {_ms([c['acc_best_strict'] for c in cs], 3)} | "
                   f"{_ms([c['acc_reported_lenient'] for c in cs], 3)} |")
    out.append("")
    return out


def hops_tables(rows) -> list[str]:
    """İki atlama sayımı: birleştirmesiz (dondurulmuş varsayılan) ve tam birleştirmeli."""
    by = defaultdict(list)
    for r in rows:
        if r.get("kind") == "hops" and "error" not in r:
            by[r["N"]].append(r)
    if not by:
        return []
    Ns = sorted(by)
    out = ["### Atlama sayıları: birleştirmesiz ve tam birleştirmeli (kesin rejim, kurulmuş graflar)\n",
           "Tam birleştirme: her düzeyde her yürütme yolu kenarı en çok bir REPORT ve bir EXPAND rölesi taşır "
           "(Bölüm 17 seçeneği; yalnızca sayım, cevap ve ziyaretler aynı).\n",
           "| N kavram | tohum | V_toplam | mesaj | atlama (birleştirmesiz) | atlama (tam birleştirmeli) | "
           "REPORT atlama (birl.siz / birl.li) | EXPAND atlama (birl.siz / birl.li) |",
           "|---|---|---|---|---|---|---|---|"]
    for N in Ns:
        rs = by[N]
        rep = (np.mean([r["msg_per_query"].get("hops:REPORT", 0) for r in rs]),
               np.mean([r["msg_per_query"].get("hops_merged:REPORT", 0) for r in rs]))
        exp_ = (np.mean([r["msg_per_query"].get("hops:EXPAND", 0) for r in rs]),
                np.mean([r["msg_per_query"].get("hops_merged:EXPAND", 0) for r in rs]))
        out.append(f"| {N} | {len(rs)} | {_ms([r['V_total']['mean'] for r in rs])} | {_ms([r['messages']['mean'] for r in rs])} | "
                   f"{_ms([r['hops']['mean'] for r in rs])} | {_ms([r['hops_merged']['mean'] for r in rs])} | "
                   f"{rep[0]:.1f} / {rep[1]:.1f} | {exp_[0]:.1f} / {exp_[1]:.1f} |")
    seeds = sorted({r["seed"] for N in Ns for r in by[N]})
    out.append("")
    out.append("| ölçü | α (tohum başına uydurma, ortalama ± ss) |")
    out.append("|---|---|")
    for key, label in (("V_total", "V_toplam"), ("messages", "mesaj"), ("hops", "atlama (birleştirmesiz)"),
                       ("hops_merged", "atlama (tam birleştirmeli)")):
        al = []
        for s_ in seeds:
            pts = [(N, next((r for r in by[N] if r["seed"] == s_), None)) for N in Ns]
            pts = [(N, r) for N, r in pts if r is not None]
            if len(pts) >= 2:
                al.append(fit_alpha([N for N, _ in pts], [r[key]["mean"] for _, r in pts])[0])
        out.append(f"| {label} | {_ms(al, 3)} |")
    out.append("")
    return out


def errors(rows) -> list[str]:
    errs = [r for r in rows if "error" in r]
    if not errs:
        return ["Başarısız iş yok.\n"]
    return ["### Başarısız işler\n"] + [f"- {r.get('job')}: {r['error']}" for r in errs] + [""]


def main():
    d = sys.argv[1]
    rows = _load(d)
    lines = ["# NRA v0.1 — deney özeti (otomatik)\n"]
    lines += (constructed_tables(rows) + hops_tables(rows) + learned_tables(rows) + retention_tables(rows)
              + errors(rows))
    sys.stdout.reconfigure(encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
