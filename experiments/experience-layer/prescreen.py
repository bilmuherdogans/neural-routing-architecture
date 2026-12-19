"""Deneyim katmanı, kayıtlı gömmelerde ön eleme (eski kareler; bağımsız doğrulama DEĞİL).
python real.py <core50|openloris> [key=value ...]"""
import os, sys, json, tempfile, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
import numpy as np
from nra.experience import ExperienceLayer, ExpConfig
from nra.experience.metrics import partition

GAPS = {True: [], False: []}
T = Path(tempfile.gettempdir())
SRC = {"core50": T / "nra-button-final-1812", "openloris": T / "nra-button-openloris-20261218"}
OUT3 = Path(os.environ.get("NRA_DATA", Path.home() / "nra-datasets")) / "diag" / "goz" / "out3"


def load(name):
    s = json.loads((SRC[name] / "sampling.json").read_text(encoding="utf8"))
    X = np.load(OUT3 / f"{name}_resnet_S60.npy", mmap_mode="r")
    tab = {}
    for k, row in s["table"].items():
        e, o = (int(v) for v in k.split("/"))
        tab[(e, o)] = np.asarray(X[row["3"]], dtype=np.float64)
    return tab


def run(tab, envs, objs, order, seed, cfg, oracle=False, verbose=False):
    rng = np.random.default_rng(seed)
    items = [(e, o) for e in envs for o in objs]
    if order == "mixed":
        items = [items[i] for i in rng.permutation(len(items))]
    L = ExperienceLayer(cfg)
    obs, t, truth, last_env = 1, 0.0, {}, None
    stats = collections.Counter()
    sims = {True: [], False: []}
    for (e, o) in items:
        if e != last_env:
            L.new_session(); last_env = e
        for f in tab[(e, o)]:
            L.frame(f, obs, t, gap_break=False); obs += 1; t += 0.3
        tid = L.traces.open.id
        truth[tid] = o
        answered_events = set()
        n0 = len(L.journal)
        L.close_trace(); t += 5
        for ev in L.journal[n0:]:
            if ev["kind"] in ("link", "hyp_open") and ev.get("target"):
                tg = L.ids.get(ev["target"])
                if tg is not None:
                    objs_t = [truth[x] for x in tg.traces if x != tid]
                    if objs_t:
                        maj = collections.Counter(objs_t).most_common(1)[0][0]
                        ok = maj == o
                        if ev["kind"] == "link":
                            stats["link_ok" if ok else "link_bad"] += 1
                        else:
                            stats["hyp_true_same" if ok else "hyp_true_diff"] += 1
                        sims[ok].append(ev["s1"])
            if ev["kind"] == "hyp_expire" and ev.get("separation") is not None:
                bi, ai = L.ids.get(ev["identity"]), L.ids.get(ev["target"])
                if bi is not None and ai is not None and ev["trace"] in truth:
                    rest = [truth[x] for x in ai.traces]
                    same = collections.Counter(rest).most_common(1)[0][0] == truth[ev["trace"]]
                    GAPS[same].append((ev["separation"], ev["evidence"]))
            if ev["kind"] == "hyp_resolve":
                anch = "A" if ev["id"] in answered_events else "U"
                if ev["winner"] == "new":
                    stats[f"res{anch}_new"] += 1
                else:
                    tg = L.ids.get(ev["identity"])
                    mv = [truth[x] for x in ev["traces"]]
                    rest = [truth[x] for x in tg.traces if x not in ev["traces"]]
                    ok = bool(rest) and collections.Counter(rest).most_common(1)[0][0] == mv[0]
                    stats[f"res{anch}_same_" + ("ok" if ok else "bad")] += 1
        if oracle:
            for q in L.open_questions():
                b, a = L.ids.get(q["identity"]), L.ids.get(q["target"])
                if a is None or b is None:
                    L.answer(q["id"], None); continue
                ob = collections.Counter(truth[x] for x in b.traces).most_common(1)[0][0]
                oa = collections.Counter(truth[x] for x in a.traces).most_common(1)[0][0]
                L.answer(q["id"], ob == oa); stats["answered"] += 1
    part = partition(L)
    groups = collections.defaultdict(list)
    for tid, i in part.items():
        groups[i].append(truth[tid])
    owned = set()
    pure = tot = 0
    for i, g in groups.items():
        if len(g) >= 2:
            o, k = collections.Counter(g).most_common(1)[0]
            tot += len(g); pure += k
            if 2 * k > len(g):
                owned.add(o)
    stats["owned"] = len(owned)
    stats["ids"] = len(groups)
    stats["purity%"] = round(100 * pure / max(tot, 1))
    stats["questions"] = L.counters.get("question", 0)
    for k in ("hyp_expire", "hyp_rejected", "hyp_evidence"):
        stats[k] = L.counters.get(k, 0)
    return stats, sims, L


if __name__ == "__main__":
    name = sys.argv[1]
    kw = {}
    for a in sys.argv[2:]:
        k, v = a.split("=")
        kw[k] = json.loads(v)
    cfg = ExpConfig(**kw)
    tab = load(name)
    envs_all = sorted({e for e, _ in tab})
    envs, objs = envs_all[:6], list(range(1, 41))
    for order in ("blocked", "mixed"):
        for oracle in (False, True):
            agg = collections.Counter(); S = {True: [], False: []}
            seeds = (0,) if order == "blocked" else (1, 2)
            for sd in seeds:
                st, sims, L = run(tab, envs, objs, order, sd, cfg, oracle)
                agg.update(st)
                for k in S: S[k] += sims[k]
            n = len(seeds)
            row = {k: round(v / n, 1) for k, v in sorted(agg.items())}
            print(name, order, "oracle" if oracle else "auto", json.dumps(row))
            if not oracle:
                for k in (True, False):
                    if S[k]:
                        print("   s1", "same" if k else "diff", len(S[k]), np.round(np.quantile(S[k], [.1, .25, .5, .75, .9]), 3))
                print("   reliability", L.memory.table())
                for k in (True, False):
                    g = np.array([x for x, n in GAPS[k] if n >= 2])
                    if len(g):
                        print("   gap", "same" if k else "diff", len(g), np.round(np.quantile(g, [.1, .25, .5, .75, .9]), 3))
                GAPS[True].clear(); GAPS[False].clear()
