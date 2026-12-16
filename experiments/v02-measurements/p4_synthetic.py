"""P4'ün sentetik dünyadaki etkisi — YALNIZCA geliştirme tohumları (1000, 1001).

    python p4_synthetic.py 100 10000      # 100 kategori, 10.000 karşılaşma
    python p4_synthetic.py 1000 40000

Kollar: 0.1.0 (bayraklar kapalı), P4 (süre aşımı + orantılı kota + büyük havuz + büyüyen K),
P4a (ayrıca toplaşmalı kümeleme). Karşılaştırma protokolündeki puanlayıcı (yapi_ve_puan) kullanılır.
"""
import json
import sys
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

from comparison.jobs import gozlemler, query_set, yapi_ve_puan, N_SORGU  # noqa: E402
from nra.config import Config  # noqa: E402
from nra.system import System  # noqa: E402
from nra.world import Stream, WorldConfig, make_world, run_stream  # noqa: E402

K, n_enc = int(sys.argv[1]), int(sys.argv[2])
seeds = [int(s) for s in sys.argv[3].split(",")] if len(sys.argv) > 3 else [1000, 1001]
assert all(1000 <= s <= 1003 for s in seeds), "yalnizca gelistirme tohumlari"
P4 = dict(cand_global_timeout=2000, cand_quota_dynamic=True, cand_quota_max=64, entry_pool_quota=256,
          cluster_k_dynamic=True)
ARMS = {"0.1.0": {}, "P4": P4, "P4a": dict(P4, cluster_method="agglo")}
out = {}
for name, ext in ARMS.items():
    for seed in seeds:
        w = make_world(WorldConfig(n_categories=K), seed=seed)
        cfg = Config(seed=seed).with_impl(verify_structural="cheap", verify_probes=2).with_ext(**ext)
        sysm = System(w.schema, cfg)
        truth, zones = {}, Counter()

        def cb(rec, r, o):
            truth[rec.observation_id] = rec.true_category
            zones[o.zone] += 1
        t = time.time()
        run_stream(sysm, Stream(w, seed, n_enc), cb)
        dt = time.time() - t
        probes = query_set(w, seed + 7, N_SORGU, novel_frac=0.0)
        puan = yapi_ve_puan(sysm, w, probes, gozlemler(w.schema, probes), truth, Counter(truth.values()))
        r = dict(kavram=sysm.n_concepts(), aciklanamayan=round(zones["unexplained"] / n_enc, 3),
                 sure_sn=round(dt), reddedilen=len(sysm.rejected_changes),
                 puan={k: (round(v, 4) if isinstance(v, float) else v) for k, v in puan.items()
                       if isinstance(v, (int, float))})
        out[f"{name}/{seed}"] = r
        print(name, seed, r, flush=True)
(HERE / f"p4_synthetic_{K}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
