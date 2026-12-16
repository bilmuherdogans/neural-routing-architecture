"""Çapraz denetim: kendi COBWEB kodum ile ``concept_formation`` (0.3.9) aynı ağacı kuruyor mu?

``cutoff = 0`` ve ``acuity = 1/(2√π)`` (karesel) iken iki uygulama aynı veride, aynı sırayla
aynı hiyerarşiyi kurmalıdır. Karşılaştırma: her düğümün altındaki karşılaşma kümesi.

    python src/comparison/crosscheck/check_cobweb.py

Paket yalnızca burada kullanılır; deney sonuçlarındaki sayılar kendi kodumdan gelir.
"""
import json
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from comparison import PAKETLER, SONUC  # noqa: E402

sys.path.insert(0, PAKETLER)
from concept_formation.cobweb3 import Cobweb3Tree  # noqa: E402

from comparison.cobweb import Cobweb  # noqa: E402
from comparison.seeds import denetle  # noqa: E402
from nra.world import Stream, WorldConfig, make_world  # noqa: E402


def kumeler_benim(tree) -> set:
    out = set()

    def alt(d):
        s = set(d.owned)
        for c in d.children:
            s |= alt(c)
        out.add(frozenset(s))
        return s
    alt(tree.root)
    return out


def kumeler_kitaplik(root, leaf_items: dict) -> set:
    out = set()

    def alt(d):
        s = set(leaf_items.get(id(d), ()))
        for c in d.children:
            s |= alt(c)
        out.add(frozenset(s))
        return s
    alt(root)
    return out


def kos(seed: int, n_cat: int, n_enc: int, p_unknown: float, bolen: str) -> dict:
    denetle(seed, "birim")
    w = make_world(WorldConfig(n_categories=n_cat, p_unknown=p_unknown), seed=seed)
    sch = w.schema
    recs = [r for _, rs in Stream(w, seed, n_enc).scenes() for r in rs]
    mine = Cobweb(sch, bolen=bolen)                     # acuity = 1/(2√π), karesel, cutoff = 0, ölçekleme 0,5
    random.seed(0)
    lib = Cobweb3Tree(scaling=0.5)
    leaf_items: dict = {}
    cu_fark = 0.0
    ayni_adim = 0
    for i, r in enumerate(recs):
        m = np.asarray(r.known_mask, dtype=bool)
        xq = sch.quantize(r.features, m).astype(np.float64)
        mine.insert(i, xq, m, r.true_category)
        inst = {}
        for d in range(sch.D):
            if not m[d]:
                continue                                 # eksik özellik: anahtar hiç verilmez
            if d in sch.cont_idx:
                inst[f"c{d}"] = float(xq[d] * sch.resolution)
            else:
                inst[f"b{d}"] = "bir" if xq[d] == 1 else "sifir"
        leaf = lib.ifit(inst)
        leaf_items.setdefault(id(leaf), []).append(i)
        if (i + 1) % 50 == 0:
            a, b = kumeler_benim(mine), kumeler_kitaplik(lib.root, leaf_items)
            ayni_adim += int(a == b)
            cu_fark = max(cu_fark, abs(mine.category_utility(mine.root) - lib.root.category_utility()))
    a, b = kumeler_benim(mine), kumeler_kitaplik(lib.root, leaf_items)
    return {"seed": seed, "kategori": n_cat, "karsilasma": n_enc, "p_bilinmeyen": p_unknown, "bolen": bolen,
            "dugum_benim": len(a), "dugum_kitaplik": len(b), "ortak": len(a & b),
            "agac_ayni": a == b, "ayni_denetim_noktasi": f"{ayni_adim}/{n_enc // 50}",
            "kok_cu_en_buyuk_fark": cu_fark,
            "kok_cu": [mine.category_utility(mine.root), lib.root.category_utility()]}


if __name__ == "__main__":
    out = [kos(826, 20, 600, 0.0, "boyut"),          # eksiksiz veri: protokoldeki kural
           kos(827, 30, 600, 0.0, "boyut"),
           kos(826, 20, 600, 0.05, "gozlenen"),      # eksikli veri, kitaplığın bölen kuralıyla
           kos(826, 20, 600, 0.05, "boyut")]         # eksikli veri, protokoldeki bölen kuralıyla (fark beklenir)
    os.makedirs(os.path.join(SONUC, "verification"), exist_ok=True)
    with open(os.path.join(SONUC, "verification", "crosscheck_cobweb.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    for r in out:
        print(r)
