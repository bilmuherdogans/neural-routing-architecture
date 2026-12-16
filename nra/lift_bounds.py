"""Lift alt güven sınırı için üç yöntemin karşılaştırılması — ayrı deney kolu.

YALNIZCA geliştirme dünyalarında koşulur. Şartname (0.1.0), üretim kodundaki formül
(``nra.recall.lift_lcb``) ve ``Config`` değişmez; CP ve BOOT yalnızca bu modülde yaşar.
Amaç ölçmektir; hiçbir yöntem "kazanan" ilan edilmez.

Yöntemler (A hatırlamayı başlatan kavram):
* ``CUR``  — dondurulmuş referans: 0.1.0 formülü (``nra.recall.lift_lcb``).
* ``CP``   — Clopper–Pearson birleşik sınır:
             L⁻ = CP_alt(n_AB, n_A; 0,025) / CP_üst(n_B, N; 0,025),
             CP_alt(k, n; a) = Beta⁻¹(a; k, n − k + 1) (k = 0 ise 0),
             CP_üst(k, n; a) = Beta⁻¹(1 − a; k + 1, n − k) (k = n ise 1).
* ``BOOT`` — sahne düzeyinde bootstrap: 2×2 tablodan çok terimli yeniden örnekleme
             (sahneler tablo verildiğinde değiştirilebilir olduğundan sahne örneklemesine
             eşdeğer), B = 1.000, tohumlu; lift* düzeltmesiz, n_A* ya da n_B* = 0 ise 0;
             LCB = %5 yüzdelik.

Düzen ``nra.coverage`` ile aynıdır: gerçek hiyerarşiden kurulmuş graf,
``structural_enabled = False``, 20.000 sahne, denetim noktaları 200 ve 1.000, referans lift
yalnızca sonraki sahnelerden (düzeltmesiz). İki mod (DIRECT, SUBTREE), sınır ve referans
aynı modun üyelik tanımıyla; hem NRA'nın kanonik sahipleriyle hem "gerçek kategori" tanı
satırlarıyla. Değerlendirme birimi sıralı çifttir (A başlatır).

Çift seçimleri:
* ``önceden``  — akıştan önce sabitlenen, ata-torun olmayan bütün sıralı çiftler (n_AB = 0 dahil).
* ``sistem``   — denetim noktasında çağrışım bağlantısı olan çiftler (n_AB ≥ 1); hatırlamanın
                 değerlendireceği adaylar.

"Gerçekten ilişkili" (yalnızca bu deneyin hatırlama doğruluğu tanımı; şartnamede hatırlama
kalitesi ölçütü yoktur): iki kavramın gerçek kategorileri (SUBTREE'de alt ağlarındaki
kategoriler) üreteçte en az bir temayı paylaşır. Bu bilgi NRA'ya verilmez.

    python -m nra.lift_bounds --out results/lift_bounds --seeds 1000 1001 1002 1003
"""
from __future__ import annotations

import argparse
import json
import os
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.special import betaincinv

from .config import Config
from .coverage import DEV_SEEDS, Counts, _accumulate
from .harness import build_constructed
from .ids import id_key
from .recall import lift_lcb
from .world import Stream, WorldConfig, make_world

METHODS = ("CUR", "CP", "BOOT")
SELECTIONS = ("önceden", "sistem")
OWNERS = ("NRA", "gerçek kategori")
MODES = ("DIRECT", "SUBTREE")
SLICES = (("0", 0, 0), ("1", 1, 1), ("2", 2, 2), ("3", 3, 3), ("4–5", 4, 5), ("6–10", 6, 10),
          ("≥11", 11, 10 ** 9))
TOP_K = 5
MIN_NA_RANK = 5


# ---------------------------------------------------------------------------
# Sınır yardımcıları
# ---------------------------------------------------------------------------
def cp_lower(k: int, n: int, a: float = 0.025) -> float:
    """Clopper–Pearson alt sınır: Beta⁻¹(a; k, n − k + 1); k = 0 ise 0."""
    if k <= 0 or n <= 0:
        return 0.0
    return float(betaincinv(k, n - k + 1, a))


def cp_upper(k: int, n: int, a: float = 0.025) -> float:
    """Clopper–Pearson üst sınır: Beta⁻¹(1 − a; k + 1, n − k); k = n ise 1."""
    if n <= 0 or k >= n:
        return 1.0
    return float(betaincinv(k + 1, n - k, 1.0 - a))


def cur_lift_lcb(n_ab, n_a, n_b, N) -> float:
    """Dondurulmuş referans (0.1.0, 11.2)."""
    return lift_lcb(n_ab, n_a, n_b, N)[1]


def cp_lift_lcb(n_ab: int, n_a: int, n_b: int, N: int, a: float = 0.025) -> float:
    """L⁻ = CP_alt(n_AB, n_A; a) / CP_üst(n_B, N; a); A hatırlamayı başlatan kavram."""
    up = cp_upper(n_b, N, a)
    return cp_lower(n_ab, n_a, a) / up if up > 0 else 0.0


def boot_lift_lcb(n_ab: int, n_a: int, n_b: int, N: int, rng: np.random.Generator,
                  B: int = 1000, q: float = 0.05) -> float:
    """2×2 tablodan çok terimli bootstrap; lift* düzeltmesiz; n_A* ya da n_B* = 0 ise 0;
    LCB = q yüzdeliği (numpy varsayılan doğrusal ara değerleme)."""
    if N <= 0 or n_ab <= 0:
        return 0.0          # a* her örneklemde 0 olur, lift* = 0
    cells = np.array([n_ab, n_a - n_ab, n_b - n_ab, N - n_a - n_b + n_ab], dtype=np.float64)
    X = rng.multinomial(N, cells / N, size=B)
    a_, b_, c_ = X[:, 0], X[:, 1], X[:, 2]
    nA, nB = a_ + b_, a_ + c_
    lift = np.where((nA > 0) & (nB > 0), a_ * float(N) / np.maximum(nA * nB, 1), 0.0)
    return float(np.quantile(lift, q))


def _slice(n: int) -> str:
    for name, lo, hi in SLICES:
        if lo <= n <= hi:
            return name
    raise ValueError(n)


# ---------------------------------------------------------------------------
# Akış (nra.coverage ile aynı düzen)
# ---------------------------------------------------------------------------
def _stream(seed: int, n_scenes: int, checkpoints: tuple):
    w = make_world(WorldConfig(n_categories=100), seed=seed)
    cfg = Config(seed=seed).with_impl(verify_structural="off")
    s, info = build_constructed(w, cfg, seed=seed + 1)
    s.structural_enabled = False
    st = s.state
    ids = sorted(c.id for c in st.concepts())
    anc = {c: st.ancestors(c) for c in ids}
    desc = {c: st.descendants(c) for c in ids}
    related = lambda a, b: a in anc[b] or b in anc[a]  # noqa: E731
    cat2cid = info["cat2cid"]
    counts = {"NRA": Counts(), "gerçek kategori": Counts()}
    snaps = {o: {} for o in OWNERS}
    stream = Stream(w, seed + 5, n_scenes * 6, obs_start=10 ** 6)
    for i, (sid, recs) in enumerate(stream.scenes()):
        if i >= n_scenes:
            break
        owners, towners = set(), set()
        for rec in recs:
            res, out = s.observe(rec)
            if out.canonical_owner in st.nodes:
                owners.add(out.canonical_owner)
            towners.add(cat2cid[rec.true_category])
        s.close_scene(sid)
        _accumulate(counts["NRA"], owners, anc, related)
        _accumulate(counts["gerçek kategori"], towners, anc, related)
        n = counts["NRA"].N
        if n in checkpoints:
            for o in OWNERS:
                snaps[o][n] = counts[o].copy()
    return w, ids, anc, desc, related, cat2cid, counts, snaps


# ---------------------------------------------------------------------------
# Ölçüler
# ---------------------------------------------------------------------------
def _metrics(rows: dict, n_a_of: dict, rel: dict) -> dict:
    """rows: (A, B) -> dict(n_ab, ref, lcb{method}); ref NaN ise referans tanımsız."""
    out = {}
    for sel in SELECTIONS:
        keep = [k for k, r in rows.items() if not np.isnan(r["ref"]) and (sel == "önceden" or r["n_ab"] >= 1)]
        undefined = sum(1 for k, r in rows.items() if np.isnan(r["ref"]) and (sel == "önceden" or r["n_ab"] >= 1))
        res_sel = {"pairs": len(keep), "undefined_reference": undefined}
        # Referans sıralamanın kendisi (bağlam için; yöntemden bağımsız)
        by_a = {}
        for k in keep:
            by_a.setdefault(k[0], []).append(k)
        eligible = [a for a in by_a if n_a_of[a] >= MIN_NA_RANK]

        def topk(a, key):
            cands = sorted(by_a[a], key=lambda k: (-key(k), id_key(k[1])))
            return cands[:min(TOP_K, len(cands))]
        ref_top = {a: topk(a, lambda k: rows[k]["ref"]) for a in eligible}
        res_sel["ranking_reference"] = {
            "A_count": len(eligible),
            "related_share": float(np.mean([np.mean([rel[k] for k in ref_top[a]]) for a in eligible])) if eligible else None,
            "ref_gt1_share": float(np.mean([np.mean([rows[k]["ref"] > 1 for k in ref_top[a]]) for a in eligible])) if eligible else None,
        }
        for m in METHODS:
            lcb = np.array([rows[k]["lcb"][m] for k in keep])
            ref = np.array([rows[k]["ref"] for k in keep])
            nab = np.array([rows[k]["n_ab"] for k in keep])
            cov = lcb <= ref
            slices = {}
            for name, lo, hi in SLICES:
                msk = (nab >= lo) & (nab <= hi)
                pos = msk & (ref > 0)
                slices[name] = {"n": int(msk.sum()), "covered": int(cov[msk].sum()),
                                "n_refpos": int(pos.sum()), "covered_refpos": int(cov[pos].sum())}
            null = ref <= 1
            claim = lcb > 1
            pos = ref > 0
            mt = {
                "coverage": float(cov.mean()) if len(cov) else None,
                "coverage_refpos": float(cov[pos].mean()) if pos.any() else None,
                "FPR": float(claim[null].mean()) if null.any() else None,       # P(LCB>1 | ref ≤ 1)
                "FDR": float(null[claim].mean()) if claim.any() else None,      # P(ref ≤ 1 | LCB>1)
                "n_lcb_gt1": int(claim.sum()),
                "tightness_median": float(np.median(lcb[pos] / ref[pos])) if pos.any() else None,
                "slices": slices,
            }
            ov, gt1, acc = [], [], []
            for a in eligible:
                mtop = topk(a, lambda k: rows[k]["lcb"][m])
                ov.append(len(set(mtop) & set(ref_top[a])) / len(mtop))
                gt1.append(np.mean([rows[k]["ref"] > 1 for k in mtop]))
                acc.append(np.mean([rel[k] for k in mtop]))
            mt["ranking"] = {"A_count": len(eligible),
                             "overlap_at5": float(np.mean(ov)) if ov else None,
                             "ref_gt1_share": float(np.mean(gt1)) if gt1 else None,
                             "recall_related_share": float(np.mean(acc)) if acc else None}
            res_sel[m] = mt
        out[sel] = res_sel
    return out


def run_seed(seed: int, n_scenes: int = 20000, checkpoints: tuple = (200, 1000), B: int = 1000) -> dict:
    if seed not in DEV_SEEDS:
        raise ValueError("lift sınırı karşılaştırması yalnızca geliştirme dünyalarında koşulur (15.5)")
    t0 = time.time()
    w, ids, anc, desc, related, cat2cid, end, snaps = _stream(seed, n_scenes, checkpoints)
    cid2cat = {v: k for k, v in cat2cid.items()}
    themes_of_cat = {}
    for ti, (cats, _probs) in enumerate(w.themes):
        for k in cats:
            themes_of_cat.setdefault(int(k), set()).add(ti)
    themes_direct = {c: themes_of_cat.get(cid2cat[c], set()) for c in ids}
    themes_sub = {c: set().union(*(themes_direct[x] for x in ({c} | desc[c]))) for c in ids}
    pairs = [(a, b) for a in ids for b in ids if a != b and not related(a, b)]
    out = {"seed": seed, "n_scenes": end["NRA"].N, "concepts": len(ids), "ordered_pairs": len(pairs),
           "B": B, "results": {}}
    for oi, owner in enumerate(OWNERS):
        for mi, mode in enumerate(MODES):
            th = themes_direct if mode == "DIRECT" else themes_sub
            rel = {(a, b): bool(th[a] & th[b]) for (a, b) in pairs}
            for cpt in checkpoints:
                snap, fin = snaps[owner][cpt], end[owner]
                rows, boot_cache = {}, {}
                n_a_of = {c: snap.nA[mode][c] for c in ids}
                for a, b in pairs:
                    key = (a, b) if a < b else (b, a)
                    n_ab = snap.nAB[mode][key]
                    n_a, n_b, N = snap.nA[mode][a], snap.nA[mode][b], snap.N
                    r_ab = fin.nAB[mode][key] - n_ab
                    r_a = fin.nA[mode][a] - n_a
                    r_b = fin.nA[mode][b] - n_b
                    r_N = fin.N - N
                    ref = r_ab * r_N / (r_a * r_b) if (r_a > 0 and r_b > 0) else float("nan")
                    if key not in boot_cache:
                        ka, kb = id_key(key[0])[1], id_key(key[1])[1]
                        rng = np.random.default_rng([seed, oi, mi, cpt, ka, kb])
                        boot_cache[key] = boot_lift_lcb(n_ab, n_a, n_b, N, rng, B=B)
                    rows[(a, b)] = {"n_ab": n_ab, "ref": ref,
                                    "lcb": {"CUR": cur_lift_lcb(n_ab, n_a, n_b, N),
                                            "CP": cp_lift_lcb(n_ab, n_a, n_b, N),
                                            "BOOT": boot_cache[key]}}
                out["results"][f"{owner}|{mode}|{cpt}"] = _metrics(rows, n_a_of, rel)
    out["seconds"] = time.time() - t0
    return out


# ---------------------------------------------------------------------------
# Özet
# ---------------------------------------------------------------------------
def _pool(rows, key, sel, m, field):
    vals = [r["results"][key][sel][m][field] for r in rows if r["results"][key][sel][m][field] is not None]
    return (float(np.mean(vals)), float(min(vals)), float(max(vals))) if vals else (None, None, None)


def _pool_rank(rows, key, sel, m, field):
    vals = [r["results"][key][sel][m]["ranking"][field] for r in rows
            if r["results"][key][sel][m]["ranking"][field] is not None]
    return float(np.mean(vals)) if vals else None


def summarize(rows: list) -> str:
    f = lambda v: "–" if v is None else f"{v:.3f}"  # noqa: E731
    L = ["# Lift alt güven sınırı: üç yöntem (geliştirme dünyaları, otomatik özet)\n",
         f"Tohumlar: {', '.join(str(r['seed']) for r in rows)}; {rows[0]['n_scenes']} sahne; "
         f"{rows[0]['concepts']} kavram; {rows[0]['ordered_pairs']} sıralı çift (ata-torun hariç); B = {rows[0]['B']}. "
         "Değerler tohum ortalamasıdır; köşeli parantezde tohumlar arası en düşük–en yüksek.\n",
         "Kapsama = LCB ≤ referans lift. FPR = P(LCB > 1 | ref ≤ 1). FDR = P(ref ≤ 1 | LCB > 1). "
         "Sıkılık = ref > 0 çiftlerde ortanca LCB / ref. Sıralama: n_A ≥ 5 olan her A için yöntemin ilk 5'i.\n"]
    keys = sorted(rows[0]["results"], key=lambda k: (OWNERS.index(k.split("|")[0]), MODES.index(k.split("|")[1]),
                                                     int(k.split("|")[2])))
    for key in keys:
        owner, mode, cpt = key.split("|")
        L.append(f"## {owner} · {mode} · {cpt}. sahne\n")
        L.append("| yöntem | seçim | çift | kapsama | kapsama (ref>0) | FPR | FDR | LCB>1 | sıkılık | ilk-5 örtüşme | ilk-5 ref>1 | ilk-5 ilişkili |")
        L.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
        for sel in SELECTIONS:
            npairs = int(np.mean([r["results"][key][sel]["pairs"] for r in rows]))
            for m in METHODS:
                cv = _pool(rows, key, sel, m, "coverage")
                L.append(f"| {m} | {sel} | {npairs} | {f(cv[0])} [{f(cv[1])}–{f(cv[2])}] | "
                         f"{f(_pool(rows, key, sel, m, 'coverage_refpos')[0])} | {f(_pool(rows, key, sel, m, 'FPR')[0])} | "
                         f"{f(_pool(rows, key, sel, m, 'FDR')[0])} | "
                         f"{np.mean([r['results'][key][sel][m]['n_lcb_gt1'] for r in rows]):.0f} | "
                         f"{f(_pool(rows, key, sel, m, 'tightness_median')[0])} | "
                         f"{f(_pool_rank(rows, key, sel, m, 'overlap_at5'))} | {f(_pool_rank(rows, key, sel, m, 'ref_gt1_share'))} | "
                         f"{f(_pool_rank(rows, key, sel, m, 'recall_related_share'))} |")
            refr = [r["results"][key][sel]["ranking_reference"] for r in rows]
            rs = [x["related_share"] for x in refr if x["related_share"] is not None]
            L.append(f"| (referans sıralama) | {sel} | | | | | | | | 1.000 | "
                     f"{f(np.mean([x['ref_gt1_share'] for x in refr if x['ref_gt1_share'] is not None]))} | "
                     f"{f(float(np.mean(rs)) if rs else None)} |")
        L.append("")
        L.append("Kapsama, n_AB dilimlerine göre (havuzlanmış; parantezde çift sayısı):\n")
        L.append("| yöntem | seçim | " + " | ".join(f"n_AB = {n}" for n, _, _ in SLICES) + " |")
        L.append("|---|---|" + "---|" * len(SLICES))
        for sel in SELECTIONS:
            for m in METHODS:
                cells = []
                for name, _, _ in SLICES:
                    n = sum(r["results"][key][sel][m]["slices"][name]["n"] for r in rows)
                    c = sum(r["results"][key][sel][m]["slices"][name]["covered"] for r in rows)
                    cells.append(f"{c / n:.3f} ({n})" if n else "–")
                L.append(f"| {m} | {sel} | " + " | ".join(cells) + " |")
        L.append("")
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results/lift_bounds")
    ap.add_argument("--seeds", type=int, nargs="+", default=list(DEV_SEEDS))
    ap.add_argument("--scenes", type=int, default=20000)
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    with ProcessPoolExecutor(max_workers=len(a.seeds)) as ex:
        rows = list(ex.map(run_seed, a.seeds, [a.scenes] * len(a.seeds)))
    for r in rows:
        with open(os.path.join(a.out, f"lift_bounds_{r['seed']}.json"), "w", encoding="utf-8") as fh:
            json.dump(r, fh, indent=1, ensure_ascii=False)
    with open(os.path.join(a.out, "summary.md"), "w", encoding="utf-8") as fh:
        fh.write(summarize(rows))
    print("bitti", [round(r["seconds"]) for r in rows])


if __name__ == "__main__":
    main()
