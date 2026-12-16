"""COBWEB/CLASSIT (PROTOKOL 5.2).

* Denetim yapısı: Fisher (1987) — yerleştir, yeni çocuk, birleştir, böl. Akış, başvuru
  uygulaması ``concept_formation`` (0.3.9) ile aynıdır; ``cutoff = 0`` ve
  ``acuity = 1/(2√π)`` (karesel) iken onunla aynı ağacı kurar (çapraz denetim).
* Sayısal özellikler: CLASSIT (Gennari, Langley ve Fisher 1989) — 1/σ terimi, ``acuity``,
  ``cutoff``.
* İkili özellikler: COBWEB'in olasılık kareleri toplamı.
* Eksik özellik hiçbir değere sayılmaz (bilinmeyen sıfır değildir).

Düğümler NRA'nın ``SuffStats``'ıyla aynı sayaçları tutar (boyut başına gözlenme sayısı, toplam,
kareler toplamı; nicemlenmiş tam sayı birimlerinde). Gerçek kategori öğrenmede OKUNMAZ;
``etiket`` yalnızca puanlama sayaçlarına yazılır.
"""
from __future__ import annotations

import math
from collections import Counter

import numpy as np
from scipy.special import gammaln

NORMAL = 1.0 / (2.0 * math.sqrt(math.pi))          # 1/(2√π)


def _c4_table(nmax: int = 30) -> np.ndarray:
    """Standart sapmanın küçük örneklem düzeltmesi c4(n); n >= 30 için 1 (başvuru uygulamasındaki gibi)."""
    t = np.ones(nmax + 1)
    for n in range(2, nmax):
        t[n] = math.sqrt(2.0 / (n - 1)) * math.exp(gammaln(n / 2.0) - gammaln((n - 1) / 2.0))
    return t


C4 = _c4_table()


def yansiz_std(n: np.ndarray, s1: np.ndarray, s2: np.ndarray) -> np.ndarray:
    """Yansız standart sapma (Bessel + c4); n < 2 için 0."""
    m = np.maximum(n, 1.0)
    ss = np.maximum(s2 - s1 * s1 / m, 0.0)
    var = ss / np.maximum(n - 1.0, 1.0)
    c4 = C4[np.minimum(n, 30).astype(np.int64)]
    return np.where(n >= 2, np.sqrt(var) / c4, 0.0)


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
        self.owned: list = []          # bu düğümde duran karşılaşmaların kimlikleri (puanlama kaydı)
        self.cats = Counter()          # gerçek kategoriler: yalnızca puanlama için

    def add(self, xn, x1, x2, etiket) -> None:
        self.count += 1
        self.n += xn
        self.s1 += x1
        self.s2 += x2
        if etiket is not None:
            self.cats[etiket] += 1


class Cobweb:
    """acuity: σ için alt sınır (ölçekli birimde). acu_mode: 'karesel' (σ² + acuity²) ya da 'kirpma'
    (max(σ, acuity)). cutoff: en iyi işlemin kategori yararı bunun altındaysa iniş durur.
    cut_mode: 'dur' (yalnızca dur) ya da 'kapat' (dur ve o düğümün alt ağını kapat)."""

    def __init__(self, schema, acuity: float = NORMAL, cutoff: float = 0.0, acu_mode: str = "karesel",
                 cut_mode: str = "dur", scaling: float = 0.5, bolen: str = "boyut"):
        if acu_mode not in ("karesel", "kirpma") or cut_mode not in ("dur", "kapat") or bolen not in ("boyut", "gozlenen"):
            raise ValueError("bilinmeyen biçim")
        # bolen: 'boyut' → ortalama bütün boyutlar üzerinden (protokol); 'gozlenen' → düğümde en az bir
        # kez gözlenen boyutlar üzerinden (başvuru uygulamasının kuralı; yalnızca çapraz denetim için).
        self.bolen = bolen
        self.D = schema.D
        self.ci, self.bi = schema.cont_idx, schema.bin_idx
        self.res = schema.resolution
        self.acuity, self.cutoff, self.acu_mode, self.cut_mode, self.scaling = acuity, cutoff, acu_mode, cut_mode, scaling
        self.root = Dugum(0, self.D)
        self.next_id = 1
        self.g_n = np.zeros(self.D)        # bütün karşılaşmaların koşan istatistiği (ölçekleme)
        self.g_s1 = np.zeros(self.D)
        self.g_s2 = np.zeros(self.D)
        self.n_ecg = 0                     # skor hesabı sayacı (beklenen doğru tahmin satırı)
        self.births: list = []             # (düğüm kimliği, doğumdaki çoğunluk kategorisi)
        self.ops = Counter()
        self.n_seen = 0
        self._scale = np.ones(len(self.ci))

    # -- beklenen doğru tahmin, satır satır ------------------------------------------
    def ecg(self, count, n, s1, s2) -> np.ndarray:
        self.n_ecg += len(count)
        cnt = np.maximum(count, 1.0)[:, None]
        ci, bi = self.ci, self.bi
        nc = n[:, ci]
        sd = yansiz_std(nc, s1[:, ci], s2[:, ci]) * self.res / self._scale[None, :]
        if self.acu_mode == "karesel":
            sd = np.sqrt(sd * sd + self.acuity * self.acuity)
        else:
            sd = np.maximum(sd, self.acuity)
        pc = nc / cnt
        sc = (pc * pc) * (NORMAL / sd)
        nb, ones = n[:, bi], s1[:, bi]
        p1 = ones / cnt
        p0 = (nb - ones) / cnt
        tot = sc.sum(axis=1) + (p1 * p1 + p0 * p0).sum(axis=1)
        if self.bolen == "boyut":
            return tot / self.D
        return tot / np.maximum((n > 0).sum(axis=1), 1)

    def _update_scale(self) -> None:
        if not self.scaling:
            return
        sd = yansiz_std(self.g_n[self.ci], self.g_s1[self.ci], self.g_s2[self.ci]) * self.res / self.scaling
        self._scale = np.where(sd > 0, sd, 1.0)

    def _new(self, parent) -> Dugum:
        d = Dugum(self.next_id, self.D)
        self.next_id += 1
        d.parent = parent
        return d

    @staticmethod
    def _exact(leaf: Dugum, xn, x1, x2) -> bool:
        """Yaprak, karşılaşmayla tam aynı mı (bütün özellikler aynı değerde, aynı eksiklerle)."""
        if not np.array_equal(leaf.n, xn * leaf.count):
            return False
        return bool(np.array_equal(leaf.s1, x1 * leaf.count) and np.array_equal(leaf.s2, x2 * leaf.count))

    def _collapse(self, node: Dugum) -> None:
        """'kapat': düğümün alt ağını kaldırır; karşılaşmalar düğümde kalır."""
        stack = list(node.children)
        while stack:
            d = stack.pop()
            node.owned.extend(d.owned)
            stack.extend(d.children)
            self.ops["kapatilan_dugum"] += 1
        node.children = []

    # -- bir karşılaşmayı yerleştir -----------------------------------------------------
    def insert(self, oid: int, xq: np.ndarray, mask: np.ndarray, etiket=None) -> Dugum:
        xn = mask.astype(np.float64)
        x1 = xq * xn
        x2 = xq * xq * xn
        self.n_seen += 1
        self.g_n += xn
        self.g_s1 += x1
        self.g_s2 += x2
        self._update_scale()
        ecg = self.ecg
        root = self.root
        if root.count == 0:
            root.add(xn, x1, x2, etiket)
            root.owned.append(oid)
            return root
        one = np.ones(1)
        cur = root
        while True:
            if not cur.children:
                if self._exact(cur, xn, x1, x2):
                    cur.add(xn, x1, x2, etiket)
                    cur.owned.append(oid)
                    self.ops["tam_eslesme"] += 1
                    return cur
                if self.cutoff > 0.0:
                    cnt = np.array([cur.count, 1.0, cur.count + 1.0])
                    e = ecg(cnt, np.stack([cur.n, xn, cur.n + xn]), np.stack([cur.s1, x1, cur.s1 + x1]),
                            np.stack([cur.s2, x2, cur.s2 + x2]))
                    cu = ((cur.count * e[0] + e[1]) / (cur.count + 1.0) - e[2]) / 2.0
                    if cu < self.cutoff:
                        cur.add(xn, x1, x2, etiket)
                        cur.owned.append(oid)
                        self.ops["emildi_yaprak"] += 1
                        return cur
                # Yaprak ikiye ayrılır: eski içerik ve yeni karşılaşma.
                old = self._new(cur)
                old.count, old.n, old.s1, old.s2 = cur.count, cur.n.copy(), cur.s1.copy(), cur.s2.copy()
                old.owned, cur.owned = cur.owned, []
                old.cats = Counter(cur.cats)
                self.births.append((old.id, old.cats.most_common(1)[0][0] if old.cats else None))
                new = self._new(cur)
                new.add(xn, x1, x2, etiket)
                new.owned.append(oid)
                self.births.append((new.id, etiket))
                cur.children = [old, new]
                cur.add(xn, x1, x2, etiket)
                self.ops["yaprak_bolundu"] += 1
                return new
            ch = cur.children
            K = len(ch)
            cc = np.array([c.count for c in ch], dtype=np.float64)
            cn = np.stack([c.n for c in ch])
            c1 = np.stack([c.s1 for c in ch])
            c2 = np.stack([c.s2 for c in ch])
            E = ecg(cc, cn, c1, c2)
            Ep = ecg(cc + 1.0, cn + xn, c1 + x1, c2 + x2)
            ex = ecg(one, xn[None, :], x1[None, :], x2[None, :])[0]
            epp = ecg(np.array([cur.count + 1.0]), (cur.n + xn)[None, :], (cur.s1 + x1)[None, :],
                      (cur.s2 + x2)[None, :])[0]
            base = float((cc * E).sum())
            npl = cur.count + 1.0
            rel = (cc + 1.0) * Ep - cc * E                    # göreli CU: sıralama için
            order = sorted(range(K), key=lambda k: (-rel[k], -cc[k], ch[k].id))
            b1 = order[0]
            b2 = order[1] if K > 1 else None
            cu_best = ((base + rel[b1]) / npl - epp) / K
            cu_new = ((base + ex) / npl - epp) / (K + 1)
            cu_merge = -math.inf
            if K > 2 and b2 is not None:
                A, B = ch[b1], ch[b2]
                em = ecg(np.array([A.count + B.count + 1.0]), (A.n + B.n + xn)[None, :],
                         (A.s1 + B.s1 + x1)[None, :], (A.s2 + B.s2 + x2)[None, :])[0]
                cu_merge = ((base - cc[b1] * E[b1] - cc[b2] * E[b2] + (cc[b1] + cc[b2] + 1.0) * em) / npl - epp) / (K - 1)
            cu_split = -math.inf
            if ch[b1].children:
                g = ch[b1].children
                gc = np.array([c.count for c in g], dtype=np.float64)
                eg = ecg(gc, np.stack([c.n for c in g]), np.stack([c.s1 for c in g]), np.stack([c.s2 for c in g]))
                ep0 = ecg(np.array([float(cur.count)]), cur.n[None, :], cur.s1[None, :], cur.s2[None, :])[0]
                cu_split = ((base - cc[b1] * E[b1] + float((gc * eg).sum())) / cur.count - ep0) / (K - 1 + len(g))
            cus = (cu_best, cu_new, cu_merge, cu_split)
            op = int(np.argmax(cus))                 # eşitlikte sıra: yerleştir, yeni, birleştir, böl
            if cus[op] < self.cutoff:
                # CLASSIT: karşılaşma bu kavrama yeterince benzer; iniş durur.
                cur.add(xn, x1, x2, etiket)
                cur.owned.append(oid)
                self.ops["emildi_ic"] += 1
                if self.cut_mode == "kapat":
                    self._collapse(cur)
                return cur
            if op == 0:
                cur.add(xn, x1, x2, etiket)
                cur = ch[b1]
                continue
            if op == 1:
                cur.add(xn, x1, x2, etiket)
                new = self._new(cur)
                new.add(xn, x1, x2, etiket)
                new.owned.append(oid)
                self.births.append((new.id, etiket))
                cur.children.append(new)
                self.ops["yeni"] += 1
                return new
            if op == 2:
                cur.add(xn, x1, x2, etiket)
                A, B = ch[b1], ch[b2]
                N = self._new(cur)
                N.count = A.count + B.count
                N.n, N.s1, N.s2 = A.n + B.n, A.s1 + B.s1, A.s2 + B.s2
                N.cats = A.cats + B.cats
                N.children = [A, B]
                A.parent = B.parent = N
                cur.children = [c for c in ch if c is not A and c is not B] + [N]
                self.births.append((N.id, N.cats.most_common(1)[0][0] if N.cats else None))
                self.ops["birlestir"] += 1
                cur = N
                continue
            P = ch[b1]
            for c in P.children:
                c.parent = cur
            cur.children = [c for c in ch if c is not P] + P.children
            cur.owned.extend(P.owned)
            self.ops["bol"] += 1

    # -- yerel sınıflandırma (ağacı değiştirmez) -----------------------------------------
    def categorize(self, xq: np.ndarray, mask: np.ndarray) -> Dugum:
        """Başvuru uygulamasındaki gibi: her düzeyde en iyi çocuğa inilir, yaprağa kadar."""
        xn = mask.astype(np.float64)
        x1 = xq * xn
        x2 = xq * xq * xn
        cur = self.root
        while cur.children:
            ch = cur.children
            cc = np.array([c.count for c in ch], dtype=np.float64)
            cn = np.stack([c.n for c in ch])
            c1 = np.stack([c.s1 for c in ch])
            c2 = np.stack([c.s2 for c in ch])
            rel = (cc + 1.0) * self.ecg(cc + 1.0, cn + xn, c1 + x1, c2 + x2) - cc * self.ecg(cc, cn, c1, c2)
            k = min(range(len(ch)), key=lambda i: (-rel[i], -cc[i], ch[i].id))
            cur = ch[k]
        return cur

    # -- yardımcılar ------------------------------------------------------------------
    def nodes(self) -> list:
        """Kök dahil bütün düğümler; ebeveyn çocuktan önce."""
        out, stack = [], [self.root]
        while stack:
            d = stack.pop()
            out.append(d)
            stack.extend(d.children)
        return out

    def ozet(self) -> dict:
        nodes = self.nodes()
        md, stack = 0, [(self.root, 0)]
        while stack:
            d, h = stack.pop()
            md = max(md, h)
            stack.extend((c, h + 1) for c in d.children)
        return {"dugum": len(nodes) - 1, "yaprak": sum(1 for d in nodes if not d.children and d is not self.root),
                "kok_cocugu": len(self.root.children), "derinlik": md,
                "en_genis": max(len(d.children) for d in nodes)}

    def bellek(self) -> int:
        """Saklanan sayı (PROTOKOL 4.4): düğüm başına istatistik 3D + 1 ve iki bağlantı."""
        return len(self.nodes()) * (3 * self.D + 1 + 2)

    def category_utility(self, node: Dugum) -> float:
        """Düğümün çocuklarına bölünmesinin kategori yararı (sınama ve çapraz denetim için)."""
        if not node.children:
            return 0.0
        ch = node.children
        cc = np.array([c.count for c in ch], dtype=np.float64)
        E = self.ecg(cc, np.stack([c.n for c in ch]), np.stack([c.s1 for c in ch]), np.stack([c.s2 for c in ch]))
        ep = self.ecg(np.array([float(node.count)]), node.n[None, :], node.s1[None, :], node.s2[None, :])[0]
        return (float((cc * E).sum()) / node.count - ep) / len(ch)


def dcr(births: list) -> dict:
    """DCR (rapordaki tanım): doğumdaki çoğunluk kategorisi daha önceki bir doğumun çoğunluk
    kategorisiyse oluşturma gereksizdir."""
    seen, unnec = Counter(), 0
    for _, c in births:
        unnec += int(seen[c] > 0)
        seen[c] += 1
    return {"births": len(births), "unnecessary_at_birth": unnec, "DCR": unnec / len(births) if births else 0.0}
