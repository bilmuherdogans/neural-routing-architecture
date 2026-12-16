"""Duman denemesi: COBWEB/CLASSIT taslağı, etiketli tavan ve ortak puanlayıcı.

2. aşamanın uygulaması DEĞİLDİR. Yalnızca duman tohumlarıyla (801–803) koşar.

    python src/comparison/smoke/learning_smoke.py 100 801 3000
    python src/comparison/smoke/learning_smoke.py 100 801 10000 nra      (NRA'yı da aynı akışta koşar)

COBWEB denetim yapısı Fisher (1987): yerleştir, yeni çocuk, birleştir, böl. Sayısal özellikler
CLASSIT (Gennari, Langley ve Fisher 1989): 1/σ terimi, acuity ve cutoff. İkili özellikler
COBWEB'in olasılık kareleri toplamı. Eksik özellik: o özelliğin sayaçlarına girmez (bilinmeyen
sıfır değildir); katkısı düğümde gözlenme oranının karesiyle ağırlıklanır.
"""
from __future__ import annotations

import math
import sys
import time
from collections import Counter

import numpy as np

from common import hiyerarsiden_sistem, stats_from_arrays, tohum_denetle

from nra import metrics as M
from nra.config import Config
from nra.harness import query_set
from nra.stats import SuffStats
from nra.system import System
from nra.world import Stream, WorldConfig, make_world, run_stream

NORMAL = 1.0 / (2.0 * math.sqrt(math.pi))


class Dugum:
    __slots__ = ("id", "parent", "children", "count", "n", "s1", "s2", "owned", "cats")

    def __init__(self, nid: int, D: int):
        self.id = nid
        self.parent = None
        self.children: list = []
        self.count = 0
        self.n = np.zeros(D)
        self.s1 = np.zeros(D)
        self.s2 = np.zeros(D)
        self.owned: list = []          # bu düğümde duran karşılaşmalar (puanlama kaydı)
        self.cats = Counter()          # gerçek kategoriler: YALNIZCA puanlama için, öğrenmede okunmaz

    def add(self, xn, x1, x2, cat) -> None:
        self.count += 1
        self.n += xn
        self.s1 += x1
        self.s2 += x2
        self.cats[cat] += 1


class Cobweb:
    def __init__(self, schema, acuity: float, cutoff: float, scaling: bool = True, acu_mode: str = "karesel"):
        self.D = schema.D
        self.ci, self.bi = schema.cont_idx, schema.bin_idx
        self.res = schema.resolution
        self.acuity, self.cutoff, self.scaling, self.acu_mode = acuity, cutoff, scaling, acu_mode
        self.root = Dugum(0, self.D)
        self.next_id = 1
        self.n_ecg = 0                 # düğüm skor hesabı (beklenen doğru tahmin satırı)
        self.births: list = []         # (düğüm kimliği, doğumdaki çoğunluk kategorisi)
        self.ops = Counter()

    # -- beklenen doğru tahmin (satır satır) ---------------------------------------
    def ecg(self, count, n, s1, s2, scale):
        self.n_ecg += len(count)
        cnt = np.maximum(count, 1.0)[:, None]
        nc, a, b = n[:, self.ci], s1[:, self.ci], s2[:, self.ci]
        m = np.maximum(nc, 1.0)
        var = np.maximum(b / m - (a / m) ** 2, 0.0)
        sd = np.sqrt(var) * self.res / scale[None, :]
        if self.acu_mode == "karesel":
            sd = np.sqrt(sd * sd + self.acuity * self.acuity)
        else:
            sd = np.maximum(sd, self.acuity)
        pc = nc / cnt
        sc = (pc * pc) * (NORMAL / sd)
        nb, ones = n[:, self.bi], s1[:, self.bi]
        p1 = ones / cnt
        p0 = (nb - ones) / cnt
        return (sc.sum(axis=1) + (p1 * p1 + p0 * p0).sum(axis=1)) / self.D

    def _scale(self) -> np.ndarray:
        r = self.root
        if not self.scaling or r.count < 2:
            return np.ones(len(self.ci))
        m = np.maximum(r.n[self.ci], 1.0)
        var = np.maximum(r.s2[self.ci] / m - (r.s1[self.ci] / m) ** 2, 0.0)
        sd = np.sqrt(var) * self.res
        return np.where(sd > 0, 2.0 * sd, 1.0)

    def _new(self, parent) -> Dugum:
        d = Dugum(self.next_id, self.D)
        self.next_id += 1
        d.parent = parent
        return d

    # -- bir karşılaşmayı yerleştir ---------------------------------------------------
    def insert(self, oid: int, xq: np.ndarray, mask: np.ndarray, cat: int) -> Dugum:
        xn = mask.astype(np.float64)
        x1 = xq * xn
        x2 = xq * xq * xn
        one = np.ones(1)
        root = self.root
        if root.count == 0:
            root.add(xn, x1, x2, cat)
            root.owned.append(oid)
            return root
        scale = self._scale()
        cur = root
        while True:
            if not cur.children:
                # Yaprak: eski içerik + yeni karşılaşma diye ikiye ayırmaya değer mi?
                cnt = np.array([cur.count, 1.0, cur.count + 1.0])
                e = self.ecg(cnt, np.stack([cur.n, xn, cur.n + xn]), np.stack([cur.s1, x1, cur.s1 + x1]),
                             np.stack([cur.s2, x2, cur.s2 + x2]), scale)
                cu = ((cur.count * e[0] + e[1]) / (cur.count + 1.0) - e[2]) / 2.0
                if cu < self.cutoff:
                    cur.add(xn, x1, x2, cat)
                    cur.owned.append(oid)
                    self.ops["emildi_yaprak"] += 1
                    return cur
                old = self._new(cur)
                old.count, old.n, old.s1, old.s2 = cur.count, cur.n.copy(), cur.s1.copy(), cur.s2.copy()
                old.owned, cur.owned = cur.owned, []
                old.cats = Counter(cur.cats)
                self.births.append((old.id, old.cats.most_common(1)[0][0]))
                new = self._new(cur)
                new.add(xn, x1, x2, cat)
                new.owned.append(oid)
                self.births.append((new.id, cat))
                cur.children = [old, new]
                cur.add(xn, x1, x2, cat)
                self.ops["yaprak_bolundu"] += 1
                return new
            ch = cur.children
            K = len(ch)
            cc = np.array([c.count for c in ch], dtype=np.float64)
            cn = np.stack([c.n for c in ch])
            c1 = np.stack([c.s1 for c in ch])
            c2 = np.stack([c.s2 for c in ch])
            E = self.ecg(cc, cn, c1, c2, scale)
            Ep = self.ecg(cc + 1.0, cn + xn, c1 + x1, c2 + x2, scale)
            ex = self.ecg(one, xn[None, :], x1[None, :], x2[None, :], scale)[0]
            epp = self.ecg(np.array([cur.count + 1.0]), (cur.n + xn)[None, :], (cur.s1 + x1)[None, :],
                           (cur.s2 + x2)[None, :], scale)[0]
            base = float((cc * E).sum())
            npl = cur.count + 1.0
            ins = ((base - cc * E + (cc + 1.0) * Ep) / npl - epp) / K
            order = sorted(range(K), key=lambda k: (-ins[k], -cc[k], ch[k].id))
            b1 = order[0]
            b2 = order[1] if K > 1 else None
            cu_best = float(ins[b1])
            cu_new = ((base + ex) / npl - epp) / (K + 1)
            cu_merge = -math.inf
            if K > 2 and b2 is not None:
                A, B = ch[b1], ch[b2]
                em = self.ecg(np.array([A.count + B.count + 1.0]), (A.n + B.n + xn)[None, :],
                              (A.s1 + B.s1 + x1)[None, :], (A.s2 + B.s2 + x2)[None, :], scale)[0]
                cu_merge = ((base - cc[b1] * E[b1] - cc[b2] * E[b2] + (cc[b1] + cc[b2] + 1.0) * em) / npl - epp) / (K - 1)
            cu_split = -math.inf
            if ch[b1].children:
                g = ch[b1].children
                gc = np.array([c.count for c in g], dtype=np.float64)
                eg = self.ecg(gc, np.stack([c.n for c in g]), np.stack([c.s1 for c in g]),
                              np.stack([c.s2 for c in g]), scale)
                ep0 = self.ecg(np.array([float(cur.count)]), cur.n[None, :], cur.s1[None, :], cur.s2[None, :], scale)[0]
                cu_split = ((base - cc[b1] * E[b1] + float((gc * eg).sum())) / cur.count - ep0) / (K - 1 + len(g))
            cus = (cu_best, cu_new, cu_merge, cu_split)
            op = int(np.argmax(cus))            # eşitlikte sıra: yerleştir, yeni, birleştir, böl
            if cus[op] < self.cutoff:
                # CLASSIT: yeterince benzer; iniş durur, karşılaşma bu düğümde özetlenir.
                cur.add(xn, x1, x2, cat)
                cur.owned.append(oid)
                self.ops["emildi_ic"] += 1
                return cur
            if op == 0:
                cur.add(xn, x1, x2, cat)
                cur = ch[b1]
                continue
            if op == 1:
                cur.add(xn, x1, x2, cat)
                new = self._new(cur)
                new.add(xn, x1, x2, cat)
                new.owned.append(oid)
                self.births.append((new.id, cat))
                cur.children.append(new)
                self.ops["yeni"] += 1
                return new
            if op == 2:
                cur.add(xn, x1, x2, cat)
                A, B = ch[b1], ch[b2]
                N = self._new(cur)
                N.count = A.count + B.count
                N.n, N.s1, N.s2 = A.n + B.n, A.s1 + B.s1, A.s2 + B.s2
                N.cats = A.cats + B.cats
                N.children = [A, B]
                A.parent = B.parent = N
                cur.children = [c for c in ch if c is not A and c is not B] + [N]
                self.births.append((N.id, N.cats.most_common(1)[0][0]))
                self.ops["birlestir"] += 1
                cur = N
                continue
            P = ch[b1]
            for c in P.children:
                c.parent = cur
            cur.children = [c for c in ch if c is not P] + P.children
            cur.owned.extend(P.owned)
            self.ops["bol"] += 1

    # -- yerel sınıflandırma (ağacı değiştirmez) -------------------------------------
    def categorize(self, xq, mask) -> Dugum:
        xn = mask.astype(np.float64)
        x1 = xq * xn
        x2 = xq * xq * xn
        scale = self._scale()
        cur = self.root
        while cur.children:
            ch = cur.children
            cc = np.array([c.count for c in ch], dtype=np.float64)
            cn = np.stack([c.n for c in ch])
            c1 = np.stack([c.s1 for c in ch])
            c2 = np.stack([c.s2 for c in ch])
            E = self.ecg(cc, cn, c1, c2, scale)
            Ep = self.ecg(cc + 1.0, cn + xn, c1 + x1, c2 + x2, scale)
            rel = (cc + 1.0) * Ep - cc * E
            k = min(range(len(ch)), key=lambda i: (-rel[i], -cc[i], ch[i].id))
            cur = ch[k]
        return cur

    def nodes(self) -> list:
        out, stack = [], [self.root]
        while stack:
            d = stack.pop()
            out.append(d)
            stack.extend(d.children)
        return out


def agac_ozeti(tree: Cobweb) -> dict:
    nodes = [d for d in tree.nodes() if d is not tree.root]
    depth = {tree.root.id: 0}
    for d in sorted(nodes, key=lambda d: d.id):
        pass
    md = 0
    stack = [(tree.root, 0)]
    while stack:
        d, h = stack.pop()
        md = max(md, h)
        stack.extend((c, h + 1) for c in d.children)
    leaves = [d for d in nodes if not d.children]
    return {"dugum": len(nodes), "yaprak": len(leaves), "kok_cocugu": len(tree.root.children), "derinlik": md,
            "en_genis": max((len(d.children) for d in tree.nodes()), default=0)}


def agactan_sistem(tree: Cobweb, schema, cfg, rows: dict, keep: set | None = None):
    """COBWEB ağacını NRA biçimli grafa çevirir. keep verilirse yalnızca o düğümler kavram olur;
    budanan düğümlerin karşılaşmaları en yakın tutulan ataya (yoksa sahipsiz) geçer."""
    root = tree.root
    order, stack = [], [root]
    while stack:
        d = stack.pop()
        order.append(d)
        stack.extend(d.children)
    kept = [d for d in order if d is not root and (keep is None or d.id in keep)]
    kept_ids = {d.id for d in kept}

    def anchor(d):
        while d is not None and d is not root and d.id not in kept_ids:
            d = d.parent
        return None if (d is None or d is root) else d
    child_sum: dict = {}
    for d in kept:
        p = anchor(d.parent)
        if p is not None:
            acc = child_sum.setdefault(p.id, [0, np.zeros(tree.D), np.zeros(tree.D), np.zeros(tree.D)])
            acc[0] += d.count
            acc[1] += d.n
            acc[2] += d.s1
            acc[3] += d.s2
    dug = []
    for d in kept:
        agg = stats_from_arrays(d.count, d.n, d.s1, d.s2)
        cs = child_sum.get(d.id)
        exc = agg if cs is None else stats_from_arrays(d.count - cs[0], d.n - cs[1], d.s1 - cs[2], d.s2 - cs[3])
        p = anchor(d.parent)
        dug.append((d.id, None if p is None else p.id, exc, agg))
    sat = []
    for d in order:
        a = anchor(d) if d is not root else None
        for oid in d.owned:
            xq, mask = rows[oid]
            sat.append((oid, xq, mask, None if a is None else a.id))
    bg = stats_from_arrays(root.count, root.n, root.s1, root.s2)
    return hiyerarsiden_sistem(schema, cfg, dug, bg, sat)


def puanla(sysm, w, probes, truth, etiket: str, eslesme: dict | None = None) -> dict:
    st = sysm.state
    mp = M.concept_majority(st, truth) if eslesme is None else eslesme
    acc = M.true_accuracy(sysm, w, probes, mp)
    own = M.own_majority(st, truth)
    cats = len(set(own.values()))
    out = {"kavram": sysm.n_concepts(), "kok": len(st.roots()), "kavrami_olan_kategori": cats,
           "dogruluk_kati": acc["acc_exhaustive_strict"], "dogruluk_esnek": acc["acc_reported_lenient"]}
    print(f"  [{etiket}] kavram {out['kavram']}, kök {out['kok']}, kavramı olan kategori {cats}, "
          f"doğruluk (b, katı) {out['dogruluk_kati']:.3f}, esnek {out['dogruluk_esnek']:.3f}", flush=True)
    return out


def main(K: int, seed: int, n_enc: int, with_nra: bool) -> None:
    tohum_denetle(seed)
    w = make_world(WorldConfig(n_categories=K), seed=seed)
    sch = w.schema
    cfg = Config(seed=seed).with_impl(verify_structural="off")
    recs = [r for _, rs in Stream(w, seed, n_enc).scenes() for r in rs]
    truth = {r.observation_id: r.true_category for r in recs}
    rows = {r.observation_id: (sch.quantize(r.features, r.known_mask), np.asarray(r.known_mask, dtype=bool)) for r in recs}
    probes = query_set(w, seed + 7, 300, novel_frac=0.0)
    cnt = Counter(truth.values())
    emit = int((w.weight > 0).sum())
    leaf = sum(1 for k in range(w.K) if w.is_leaf(k))
    print(f"dünya: {K} kategori ({leaf} yaprak), akış {len(recs)} karşılaşma; akışta görülen kategori {len(cnt)}/{emit}; "
          f">=10 kez {sum(1 for v in cnt.values() if v >= 10)}, >=30 kez {sum(1 for v in cnt.values() if v >= 30)}")
    pk = Counter(p.true_category for p in probes)
    print(f"sondaların payı: akışta hiç görülmeyen kategoriden {sum(v for k, v in pk.items() if cnt[k] == 0) / len(probes):.3f}, "
          f"iç (yaprak olmayan) kategoriden {sum(v for k, v in pk.items() if not w.is_leaf(k)) / len(probes):.3f}")

    # -- etiketli tavan: gerçek hiyerarşi + gerçek etiketler, aynı akış --------------
    own = {k: SuffStats(sch.D) for k in range(w.K)}
    for r in recs:
        xq, mask = rows[r.observation_id]
        own[r.true_category].add(xq, mask)
    sub = {k: own[k].copy() for k in range(w.K)}
    for k in sorted(range(w.K), key=lambda c: -w.depth[c]):
        if w.parent[k] >= 0:
            sub[w.parent[k]].add_stats(sub[k])
    bg = SuffStats(sch.D)
    for k in range(w.K):
        bg.add_stats(own[k])
    dug = [(k, (w.parent[k] if w.parent[k] >= 0 else None), own[k], sub[k]) for k in w.order if sub[k].count > 0]
    sat = [(r.observation_id, rows[r.observation_id][0], rows[r.observation_id][1], r.true_category) for r in recs]
    t0 = time.time()
    s_tavan, a2c = hiyerarsiden_sistem(sch, cfg, dug, bg, sat)
    puanla(s_tavan, w, probes, truth, "etiketli tavan, kimlik eşlemesi", {cid: k for k, cid in a2c.items()})
    puanla(s_tavan, w, probes, truth, "etiketli tavan, çoğunluk eşlemesi (rapordaki kural)")
    print(f"  etiketli tavan süresi {time.time() - t0:.1f} sn")

    # -- NRA (isteğe bağlı): raporla aynı kurulum -------------------------------------
    n_nra = None
    if with_nra:
        t0 = time.time()
        cfg_l = Config(seed=seed).with_impl(verify_structural="cheap", verify_probes=2)
        s_nra = System(sch, cfg_l)
        run_stream(s_nra, Stream(w, seed, n_enc))
        t_nra = time.time() - t0
        puanla(s_nra, w, probes, truth, "NRA (öğrenilmiş)")
        d = M.dcr(s_nra.state, truth)
        n_nra = s_nra.n_concepts()
        print(f"  NRA: öğrenme {t_nra:.1f} sn ({1000 * t_nra / n_enc:.1f} sn / 1.000 karşılaşma), DCR {d['DCR']:.3f}, "
              f"havuz {M.memory_report(s_nra.state)['pool_items']}")

    # -- COBWEB/CLASSIT taslağı ---------------------------------------------------------
    for acuity, cutoff in AYARLAR:
        t0 = time.time()
        tree = Cobweb(sch, acuity, cutoff)
        for r in recs:
            xq, mask = rows[r.observation_id]
            tree.insert(r.observation_id, xq.astype(np.float64), mask, r.true_category)
        t_learn = time.time() - t0
        oz = agac_ozeti(tree)
        seen, unnec = Counter(), 0
        for _, c in tree.births:
            unnec += int(seen[c] > 0)
            seen[c] += 1
        print(f"COBWEB acuity={acuity} cutoff={cutoff}: öğrenme {t_learn:.1f} sn ({1000 * t_learn / n_enc:.2f} sn / 1.000), "
              f"skor hesabı {tree.n_ecg / n_enc:.0f}/karşılaşma, {oz}, doğum {len(tree.births)}, "
              f"DCR {unnec / max(len(tree.births), 1):.3f}, işlemler {dict(tree.ops)}", flush=True)
        # yerel sınıflandırma
        n0 = tree.n_ecg
        ok = 0
        for p in probes:
            xq = sch.quantize(p.features, p.known_mask).astype(np.float64)
            leaf_node = tree.categorize(xq, np.asarray(p.known_mask, dtype=bool))
            ok += int(leaf_node.cats.most_common(1)[0][0] == p.true_category)
        print(f"  [yerel sınıflandırma] doğruluk {ok / len(probes):.3f}, skor hesabı {(tree.n_ecg - n0) / len(probes):.0f}/sorgu")
        if oz["dugum"] <= 6000:
            t1 = time.time()
            s_cw, _ = agactan_sistem(tree, sch, cfg, rows)
            puanla(s_cw, w, probes, truth, "COBWEB tam ağaç, ortak puanlayıcı")
            print(f"  dönüşüm + puanlama {time.time() - t1:.1f} sn")
        for hedef in sorted({h for h in (n_nra, 90) if h}):
            if oz["dugum"] > hedef:
                nodes = sorted((d for d in tree.nodes() if d is not tree.root), key=lambda d: (-d.count, d.id))
                keep = {d.id for d in nodes[:hedef]}
                s_p, _ = agactan_sistem(tree, sch, cfg, rows, keep)
                puanla(s_p, w, probes, truth, f"COBWEB en kalabalık {hedef} düğüme budanmış (hiyerarşi korunur)")
                # Kesit: en kalabalık sınır düğümünü çocuklarıyla değiştirerek hedef sayıda düz küme.
                front = list(tree.root.children)
                while True:
                    cand = [d for d in front if d.children and len(front) - 1 + len(d.children) <= hedef]
                    if not cand:
                        break
                    big = max(cand, key=lambda d: (d.count, -d.id))
                    front = [d for d in front if d is not big] + big.children
                s_f, _ = agactan_sistem(tree, sch, cfg, rows, {d.id for d in front})
                puanla(s_f, w, probes, truth, f"COBWEB {len(front)} düğümlü kesit (düz)")


AYARLAR = ((0.3, 0.0), (0.3, 0.002), (0.3, 0.01), (0.1, 0.01), (1.0, 0.002))

if __name__ == "__main__":
    args = sys.argv[1:]
    with_nra = "nra" in args
    args = [a for a in args if a != "nra"]
    if len(args) > 3:
        AYARLAR = tuple(tuple(float(v) for v in a.split(":")) for a in args[3].split(","))
    main(int(args[0]), int(args[1]), int(args[2]), with_nra)
