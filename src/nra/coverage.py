"""Lift alt güven sınırının kapsaması (Bölüm 11.2: "kapsama başarısı geliştirme dünyasında
farklı sahne sıklıklarında ayrıca sınanır"). YALNIZCA geliştirme dünyalarında koşulur.

Tanım:
* Gerçek hiyerarşiden kurulmuş graf; ``structural_enabled = False`` (kavram kümesi sabit).
* Tek akış: her karşılaşma tanınır ve öğrenilir; sahne kapanınca sayaçlar güncellenir.
* Denetim noktalarında (200. ve 1.000. sahne) her çağrışım çifti için iki modda LCB:
  ``DIRECT`` (sahipler) ve ``SUBTREE`` (alt ağlar; ata-torun çiftleri hariç). LCB tam
  sayımlarla hesaplanır; ``SUBTREE`` için ayrıca sistemin KMV özetinden kestirdiği n_AB ile
  ("SUBTREE (özet)") hesaplanan LCB de ölçülür.
* Referans lift: aynı koşunun sonundaki sayaçlardan denetim noktasına kadarki sayımlar
  çıkarılarak (yalnızca sonraki sahnelerden) hesaplanan düzeltmesiz lift.
* Kapsama = LCB ≤ referans lift olan çiftlerin oranı; n_AB dilimlerine göre (1, 2–4,
  5–19, ≥ 20). Referansı tanımsız çiftler (sonraki sahnelerde n_A ya da n_B = 0) ayrıca sayılır.

Sayımlar deney düzeneğinin sahne kaydından yapılır (modelin dışında; Bölüm 15.2); sistemin
kendi sayaçlarının bu kayıtla aynı olduğu denetim noktalarında doğrulanır.

Tanı satırları ("gerçek kategori"): aynı sahneler, sahip olarak NRA'nın kanonik sahibi
yerine karşılaşmanın gerçek kategorisinin kavramıyla sayılır (deney düzeneği bilgisi; NRA'ya
verilmez). Bu süreç durağandır; böylece formülün kendi kapsaması, öğrenme sürerken
sahiplerin kaymasından ayrılır.

    python -m nra.coverage --out results/coverage --seeds 1000 1001 1002 1003
"""
from __future__ import annotations

import argparse
import json
import os
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations

import numpy as np

from .config import Config
from .harness import build_constructed
from .memory import SceneSketch, intersection_size
from .recall import lift_lcb
from .world import Stream, WorldConfig, make_world

DEV_SEEDS = (1000, 1001, 1002, 1003)
SLICES = (("1", 1, 1), ("2–4", 2, 4), ("5–19", 5, 19), ("≥20", 20, 10 ** 9))
MODES = ("DIRECT", "SUBTREE", "SUBTREE (özet)", "DIRECT (gerçek kategori)", "SUBTREE (gerçek kategori)")


def _slice(n: float) -> str | None:
    for name, lo, hi in SLICES:
        if lo <= n <= hi:
            return name
    return None


class Counts:
    def __init__(self):
        self.N = 0
        self.nA = {"DIRECT": Counter(), "SUBTREE": Counter()}
        self.nAB = {"DIRECT": Counter(), "SUBTREE": Counter()}

    def copy(self):
        c = Counts()
        c.N = self.N
        for m in ("DIRECT", "SUBTREE"):
            c.nA[m] = Counter(self.nA[m])
            c.nAB[m] = Counter(self.nAB[m])
        return c


def _accumulate(c: Counts, owners: set, anc: dict, related) -> None:
    c.N += 1
    for a in owners:
        c.nA["DIRECT"][a] += 1
    for a, b in combinations(sorted(owners), 2):
        c.nAB["DIRECT"][(a, b)] += 1
    U = set(owners)
    for o in owners:
        U |= anc[o]
    for a in U:
        c.nA["SUBTREE"][a] += 1
    for a, b in combinations(sorted(U), 2):
        if not related(a, b):
            c.nAB["SUBTREE"][(a, b)] += 1


def exp_coverage(seed: int, n_categories: int = 100, n_scenes: int = 20000,
                 checkpoints: tuple = (200, 1000)) -> dict:
    if seed not in DEV_SEEDS:
        raise ValueError("kapsama ölçümü yalnızca geliştirme dünyalarında koşulur (Bölüm 15.5)")
    t0 = time.time()
    w = make_world(WorldConfig(n_categories=n_categories), seed=seed)
    cfg = Config(seed=seed).with_impl(verify_structural="off")
    s, info = build_constructed(w, cfg, seed=seed + 1)
    s.structural_enabled = False
    st = s.state
    ids = sorted(c.id for c in st.concepts())
    anc = {c: st.ancestors(c) for c in ids}
    related = lambda a, b: a in anc[b] or b in anc[a]  # noqa: E731
    counts = Counts()
    truth = Counts()
    cat2cid = info["cat2cid"]
    snaps, sketch_est, tsnaps = {}, {}, {}
    stream = Stream(w, seed + 5, n_scenes * 6, obs_start=10 ** 6)
    k = cfg.impl.subtree_sketch_k
    for i, (sid, recs) in enumerate(stream.scenes()):
        if i >= n_scenes:
            break
        owners = set()
        towners = set()
        for rec in recs:
            res, out = s.observe(rec)
            if out.canonical_owner in st.nodes:
                owners.add(out.canonical_owner)
            towners.add(cat2cid[rec.true_category])
        s.close_scene(sid)
        _accumulate(truth, towners, anc, related)
        counts.N += 1
        for a in owners:
            counts.nA["DIRECT"][a] += 1
        for a, b in combinations(sorted(owners), 2):
            counts.nAB["DIRECT"][(a, b)] += 1
        U = set(owners)
        for o in owners:
            U |= anc[o]
        for a in U:
            counts.nA["SUBTREE"][a] += 1
        for a, b in combinations(sorted(U), 2):
            if not related(a, b):
                counts.nAB["SUBTREE"][(a, b)] += 1
        if counts.N in checkpoints:
            snaps[counts.N] = counts.copy()
            tsnaps[counts.N] = truth.copy()
            # Sistemin sayaçları deney kaydıyla aynı mı?
            for c in ids:
                node = st.concept(c)
                assert node.scene_count == counts.nA["DIRECT"][c]
                assert node.aggregate_scene_count == counts.nA["SUBTREE"][c]
            for (a, b), n in counts.nAB["DIRECT"].items():
                assert st.concept(a).association_out[b].successes == n
            # Sistemin SUBTREE n_AB kestirimi (KMV özetleri) bu anda
            sub_sk = {c: SceneSketch.union([st.concept(x).scene_sketch for x in ({c} | st.descendants(c))], k)
                      for c in ids}
            est = {}
            for (a, b) in counts.nAB["SUBTREE"]:
                n_est, exact = intersection_size(sub_sk[a], sub_sk[b], k)
                est[(a, b)] = (n_est, exact)
            sketch_est[counts.N] = est
    end = counts
    out = {"seed": seed, "n_categories": n_categories, "n_scenes": end.N,
           "concepts": len(ids), "checkpoints": {}, "seconds": None}
    for cpt, snap in snaps.items():
        res = {}
        for mode in MODES:
            base = "SUBTREE" if mode.startswith("SUBTREE") else "DIRECT"
            src_snap, src_end = (tsnaps[cpt], truth) if "gerçek" in mode else (snap, end)
            table = {name: [0, 0] for name, _, _ in SLICES}
            undefined = 0
            sketch_exact = 0
            for pair, n_ab in src_snap.nAB[base].items():
                a, b = pair
                if related(a, b):
                    continue    # 11.2: ata-torun çifti için çağrışım hesaplanmaz (DIRECT'te de)
                if mode == "SUBTREE (özet)":
                    n_ab_used, exact = sketch_est[cpt][pair]
                    sketch_exact += int(exact)
                else:
                    n_ab_used = n_ab
                _, lcb, _ = lift_lcb(n_ab_used, src_snap.nA[base][a], src_snap.nA[base][b], src_snap.N)
                r_ab = src_end.nAB[base][pair] - n_ab
                r_a = src_end.nA[base][a] - src_snap.nA[base][a]
                r_b = src_end.nA[base][b] - src_snap.nA[base][b]
                r_N = src_end.N - src_snap.N
                if r_a <= 0 or r_b <= 0:
                    undefined += 1
                    continue
                L_ref = r_ab * r_N / (r_a * r_b)
                sl = _slice(n_ab)
                table[sl][0] += 1
                table[sl][1] += int(lcb <= L_ref)
            res[mode] = {"slices": table, "undefined_reference": undefined,
                         "pairs": sum(v[0] for v in table.values())}
            if mode == "SUBTREE (özet)":
                res[mode]["sketch_exact_pairs"] = sketch_exact
        out["checkpoints"][str(cpt)] = res
    out["seconds"] = time.time() - t0
    return out


def summarize(rows: list) -> str:
    lines = ["# Lift LCB kapsaması — geliştirme dünyaları (otomatik)\n",
             f"Tohumlar: {', '.join(str(r['seed']) for r in rows)}; her biri "
             f"{rows[0]['n_scenes']} sahne, {rows[0]['concepts']} kavram (gerçek hiyerarşiden kurulmuş, "
             "yapısal değişiklik kapalı). Kapsama = LCB ≤ referans lift (sonraki sahnelerden, düzeltmesiz). "
             "Hücre: havuzlanmış kapsama (çift sayısı) [tohumlar arası en düşük–en yüksek].\n"]
    for cpt in sorted({c for r in rows for c in r["checkpoints"]}, key=int):
        lines.append(f"### {cpt}. sahne\n")
        lines.append("| mod | " + " | ".join(f"n_AB = {name}" for name, _, _ in SLICES) + " | toplam | referansı tanımsız |")
        lines.append("|---|" + "---|" * (len(SLICES) + 2))
        for mode in MODES:
            cells = []
            tot_n = tot_c = und = 0
            for name, _, _ in SLICES:
                n = sum(r["checkpoints"][cpt][mode]["slices"][name][0] for r in rows)
                c = sum(r["checkpoints"][cpt][mode]["slices"][name][1] for r in rows)
                per = [r["checkpoints"][cpt][mode]["slices"][name] for r in rows]
                rates = [x[1] / x[0] for x in per if x[0] > 0]
                rng = f" [{min(rates):.2f}–{max(rates):.2f}]" if rates else ""
                cells.append(f"{c / n:.3f} ({n}){rng}" if n else "– (0)")
                tot_n += n
                tot_c += c
            und = sum(r["checkpoints"][cpt][mode]["undefined_reference"] for r in rows)
            lines.append(f"| {mode} | " + " | ".join(cells) + f" | {tot_c / max(tot_n, 1):.3f} ({tot_n}) | {und} |")
        ex = sum(r["checkpoints"][cpt]["SUBTREE (özet)"].get("sketch_exact_pairs", 0) for r in rows)
        allp = sum(r["checkpoints"][cpt]["SUBTREE (özet)"]["pairs"] +
                   r["checkpoints"][cpt]["SUBTREE (özet)"]["undefined_reference"] for r in rows)
        lines.append(f"\nÖzet kesinliği: SUBTREE çiftlerinin {ex}/{allp}'inde KMV özeti kesilmemişti (n_AB kesin).\n")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results/coverage")
    ap.add_argument("--seeds", type=int, nargs="+", default=list(DEV_SEEDS))
    ap.add_argument("--scenes", type=int, default=20000)
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    with ProcessPoolExecutor(max_workers=len(a.seeds)) as ex:
        rows = list(ex.map(exp_coverage, a.seeds, [100] * len(a.seeds), [a.scenes] * len(a.seeds)))
    for r in rows:
        with open(os.path.join(a.out, f"coverage_{r['seed']}.json"), "w", encoding="utf-8") as f:
            json.dump(r, f, indent=1)
    with open(os.path.join(a.out, "summary.md"), "w", encoding="utf-8") as f:
        f.write(summarize(rows))
    print("bitti", [round(r["seconds"]) for r in rows])


if __name__ == "__main__":
    main()
