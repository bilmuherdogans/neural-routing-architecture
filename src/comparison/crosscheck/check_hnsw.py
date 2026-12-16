"""Çapraz denetim: kendi HNSW kodum L2 kipinde ``faiss`` (1.16.0) ile benzer doğruluk–maliyet
eğrisi veriyor mu?

Aynı vektörler, aynı M ve efConstruction; her ef değerinde Recall@1 ve sorgu başına uzaklık
hesabı karşılaştırılır. faiss düzeyleri kendi rastgele üretecinden alır; dizinler birebir aynı
olmaz, eğrilerin yakın olması beklenir.

    python src/comparison/crosscheck/check_hnsw.py

Paket yalnızca burada kullanılır; deney sonuçlarındaki sayılar kendi kodumdan gelir.
"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from comparison import PAKETLER, SONUC  # noqa: E402

sys.path.insert(0, PAKETLER)
import faiss  # noqa: E402

from comparison.hnsw import HNSW, MatrisUzayi, l2_matrisi, merkez_vektorleri  # noqa: E402
from comparison.metrics import KavramKumesi  # noqa: E402
from comparison.seeds import denetle  # noqa: E402
from nra.config import Config  # noqa: E402
from nra.harness import build_constructed, query_set  # noqa: E402
from nra.world import WorldConfig, make_world  # noqa: E402

EFS = (4, 8, 16, 32, 64, 128)


def karsilastir(ad: str, V: np.ndarray, Q: np.ndarray, M: int, efc: int, seed: int) -> dict:
    V = np.ascontiguousarray(V, dtype=np.float32)
    Q = np.ascontiguousarray(Q, dtype=np.float32)
    n = len(V)
    DQ = ((Q[:, None, :].astype(np.float64) - V[None, :, :]) ** 2).sum(axis=2)
    gt = DQ.argmin(axis=1)
    faiss.omp_set_num_threads(1)
    ix = faiss.IndexHNSWFlat(V.shape[1], M)
    ix.hnsw.efConstruction = efc
    t0 = time.time()
    ix.add(V)
    t_f = time.time() - t0
    rows_f = []
    for ef in EFS:
        ix.hnsw.efSearch = ef
        faiss.cvar.hnsw_stats.reset()
        _, I = ix.search(Q, 1)
        st = faiss.cvar.hnsw_stats
        rows_f.append({"ef": ef, "recall": float((I[:, 0] == gt).mean()), "uzaklik": st.ndis / len(Q),
                       "acilan": st.nhops / len(Q)})
    out = {"veri": ad, "N": n, "M": M, "efConstruction": efc, "faiss": rows_f, "faiss_kurulum_sn": t_f}
    D = l2_matrisi(V.astype(np.float64))
    for keep in (True, False):
        t0 = time.time()
        h = HNSW(n, M, efc, MatrisUzayi(D), seed, keep_pruned=keep).build(np.arange(n))
        rows = []
        for ef in EFS:
            ok, ev, ex = 0, 0, 0
            for i in range(len(Q)):
                W, nev, nexp = h.search(DQ[i], ef)
                ok += int(W[0][1] == gt[i])
                ev += nev
                ex += nexp
            rows.append({"ef": ef, "recall": ok / len(Q), "uzaklik": ev / len(Q), "acilan": ex / len(Q)})
        out["benim_budanan_tutulur" if keep else "benim_budanan_atilir"] = rows
        out["benim_kurulum_sn_" + ("tut" if keep else "at")] = time.time() - t0
        out["baglanti_" + ("tut" if keep else "at")] = h.link_count() / n
    return out


if __name__ == "__main__":
    res = []
    # (1) Rastgele Gauss kümeleri
    seed = 828
    denetle(seed, "birim")
    rng = np.random.default_rng(seed)
    cent = rng.normal(0, 4, (50, 16))
    V = cent[rng.integers(0, 50, 10000)] + rng.normal(0, 1, (10000, 16))
    Q = cent[rng.integers(0, 50, 500)] + rng.normal(0, 1, (500, 16))
    for M in (8, 16):
        res.append(karsilastir("gauss_kumeleri", V, Q, M, 200, seed))
    # (2) Kurulmuş bir kavram kümesinin merkez vektörleri (duman tohumu), sorgular: sorgu gözlemleri
    seed = 802
    denetle(seed, "duman")
    w = make_world(WorldConfig(n_categories=10000), seed=seed)
    cfg = Config(seed=seed).with_impl(verify_structural="off")
    s, _ = build_constructed(w, cfg, seed=seed + 1, extra_parents_frac=0.05)
    kk = KavramKumesi(s.state)
    bg = s.state.background.predictive(s.schema)
    Vc = merkez_vektorleri(kk.S, bg)
    q0 = bg.q
    Qc = []
    for r in query_set(w, seed + 2, 500, novel_frac=0.0):
        o = s.observation(r)
        Qc.append(np.concatenate([(o.x[s.schema.cont_idx] - bg.loc) / bg.scale,
                                  (o.x[s.schema.bin_idx] - q0) / np.sqrt(q0 * (1.0 - q0))]))
    for M in (8, 16):
        res.append(karsilastir("kavram_merkezleri_10000", Vc, np.array(Qc), M, 200, seed))
    os.makedirs(os.path.join(SONUC, "verification"), exist_ok=True)
    with open(os.path.join(SONUC, "verification", "crosscheck_hnsw.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, ensure_ascii=False)
    for r in res:
        print(f"== {r['veri']} N={r['N']} M={r['M']}: faiss kurulum {r['faiss_kurulum_sn']:.1f} sn; "
              f"benim {r['benim_kurulum_sn_tut']:.0f} / {r['benim_kurulum_sn_at']:.0f} sn; "
              f"bağlantı/kavram {r['baglanti_tut']:.1f} / {r['baglanti_at']:.1f}")
        for k in ("faiss", "benim_budanan_tutulur", "benim_budanan_atilir"):
            print(f"   {k:24s} " + "  ".join(f"ef{x['ef']}: {x['recall']:.3f}/{x['uzaklik']:.0f}/{x['acilan']:.0f}" for x in r[k]))
