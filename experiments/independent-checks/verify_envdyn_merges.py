"""Zarf güncelleme deneyinin S2 düzeninde (sıfırdan öğrenme) birleştirme olup olmadığını sayar.

Saklanan satırlardaki `structural_ops`, `state.decisions`'tan türetilir; birleştirme oraya
yazılmaz (yalnızca doğum, terfi, aday emekliliği yazılır). Bu yüzden "birleştirme olmadı"
cümlesi saklanan satırdan okunamaz; burada üretim öğrenmesi yeniden koşulur ve birleştirme
iki ayrı yerden sayılır: maliyet sayacı ve kimlik durumları.

Gölge zarf kurulmaz: gölge üretim durumunu yalnızca okur, öğrenmeyi etkilemez. Aynı akışın
yeniden kurulduğu, saklanan satırdaki kavram sayısı, doğum sayısı ve PROTOTYPE_UPDATE
sayacıyla karşılaştırılarak denetlenir.

Kullanım: python verify_envdyn_merges.py [tohum ...]   (varsayılan 4000-4004)
"""
import json
import os
import sys
import time

ROOT = __import__("os").path.abspath(__import__("os").path.join(__import__("os").path.dirname(__file__), *[".."] * 2))
sys.path.insert(0, os.path.join(ROOT, "src"))

from nra import Config                                    # noqa: E402
from nra.graph import ConceptNode                         # noqa: E402
from nra.system import System                             # noqa: E402
from nra.world import Stream, WorldConfig, make_world     # noqa: E402

RES = os.path.join(ROOT, "results", "envelope_dyn")
HERE = os.path.dirname(os.path.abspath(__file__))


def run(seed, n_cat=100, n_enc=10000):
    t0 = time.time()
    w = make_world(WorldConfig(n_categories=n_cat), seed=seed)
    cfg = Config(seed=seed).with_impl(verify_structural="cheap", verify_probes=2)
    s = System(w.schema, cfg)
    for sid, recs in Stream(w, seed, n_enc).scenes():
        for rec in recs:
            s.observe(rec)
        s.close_scene(sid)
    cc, cl = s.cost_consolidation, s.cost_learning
    status = s.state.ids.status
    ops = {}
    for d in s.state.decisions:
        ops[d["op"]] = ops.get(d["op"], 0) + 1
    return {
        "seed": seed,
        "concepts": sum(1 for n in s.state.nodes.values() if isinstance(n, ConceptNode)),
        "decisions": ops,
        "merges_cost_counter": int(cc["merges"] + cl["merges"]),
        "merge_trials_created": int(cc["merge_trials_created"] + cl["merge_trials_created"]),
        "merge_trials_open_at_end": len(s.state.merge_trials),
        "status_merged_into": sum(1 for v in status.values() if str(v).startswith("MERGED_INTO")),
        "id_events_merged_into": sum(1 for e in s.state.ids.log if e.event == "MERGED_INTO"),
        "production_pu_counter": int(cc["PROTOTYPE_UPDATE"] + cl["PROTOTYPE_UPDATE"]),
        "seconds": round(time.time() - t0, 1),
    }


def main():
    seeds = [int(a) for a in sys.argv[1:]] or [4000, 4001, 4002, 4003, 4004]
    with open(os.path.join(RES, "test_rows.json"), encoding="utf-8") as f:
        stored = {r["seed"]: r for r in json.load(f) if r["setup"] == "S2"}
    out = []
    for seed in seeds:
        r = run(seed)
        st = stored.get(seed)
        if st is not None:
            r["same_run_as_stored"] = bool(
                r["concepts"] == st["structure"]["concepts"]
                and r["decisions"].get("birth", 0) == st["structural_ops"].get("birth", 0)
                and r["decisions"].get("promotion", 0) == st["structural_ops"].get("promotion", 0)
                and r["decisions"].get("retire", 0) == st["structural_ops"].get("retire", 0)
                and r["production_pu_counter"] == st["production_pu_counter"])
            r["stored"] = {"concepts": st["structure"]["concepts"], "birth": st["structural_ops"].get("birth", 0),
                           "production_pu_counter": st["production_pu_counter"]}
        out.append(r)
        print(json.dumps(r, ensure_ascii=False), flush=True)
    tot = {k: sum(r[k] for r in out) for k in ("merges_cost_counter", "status_merged_into", "id_events_merged_into",
                                               "merge_trials_created")}
    print("toplam:", json.dumps(tot), "| saklananla ayni kosu:", [r.get("same_run_as_stored") for r in out], flush=True)
    with open(os.path.join(HERE, "out_envdyn_merges.json"), "w", encoding="utf-8") as f:
        json.dump({"rows": out, "total": tot}, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
