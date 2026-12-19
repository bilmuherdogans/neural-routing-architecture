"""Run one protocol with some learners and write a JSON result.

    python benchmarks/run.py core50:NI:0 --methods ncm,slda,knn,naive,offline
    python benchmarks/run.py core50:NI:0 --methods eye --stride 5

After every training batch each learner is tested on every ``--curve-stride``-th test image (the learning curve);
after the last batch on the whole test set. ``--stride k`` keeps every k-th training frame of each batch (CORe50
and Stream-51 are 20-30 fps video, so neighbouring frames are near duplicates); the same stride is applied to every
learner it is used with and is written into the result.
"""
from __future__ import annotations

import argparse
import json
import platform
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from datasets import load  # noqa: E402
from features import features  # noqa: E402
from methods import ALL  # noqa: E402


def provenance():
    import hashlib
    root = HERE.parent
    files = [p for folder in (HERE, root / "src/nra", root / "apps/webcam-demo")
             for p in folder.rglob("*.py") if not p.name.startswith(("goz_", "durum"))]
    files.append(root / "apps/webcam-demo/eye_calibration_v1.npz")
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(files) if p.is_file()}


def _acc(pred, y):
    return float(np.mean(pred == y)) if len(y) else None


def _scores(pred, y, n_known, tones=None):
    """Accuracy (abstaining counts as wrong), how often it answered, accuracy when it answered."""
    known = y < n_known
    p, t = pred[known], y[known]
    answered = p >= 0
    out = {"accuracy": _acc(p, t), "answered": float(answered.mean()),
           "accuracy_when_answered": _acc(p[answered], t[answered]) if answered.any() else None}
    if (~known).any():                         # Stream-51 novel classes: did it say "I don't know"?
        out["novel_unlabelled"] = float((pred[~known] < 0).mean())
        if tones is not None:
            out["novel_rejected"] = float((tones[~known] == "unknown").mean())
            out["novel_unsure"] = float((tones[~known] == "unsure").mean())
    return out


def _per_class(pred, y, classes):
    return {int(c): _acc(pred[y == c], y[y == c]) for c in classes if (y == c).any()}


def per_showing(batch, k):
    """k evenly spaced frames of every recording (folder = one object in one session), in the original order.

    This is how the Eye page is used: an object is shown and a fixed number of images (default 10) is saved."""
    groups = {}
    for i, (_, member, c) in enumerate(batch):
        groups.setdefault((member.rsplit("/", 1)[0], c), []).append(i)
    keep = [g[j] for g in groups.values()
            for j in np.unique(np.linspace(0, len(g) - 1, min(k, len(g))).round().astype(int))]
    return [batch[i] for i in sorted(keep)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("protocol")
    ap.add_argument("--methods", default="ncm,slda,knn,naive,offline")
    ap.add_argument("--stride", type=int, default=1)
    ap.add_argument("--per-showing", type=int, default=0, help="keep only k images per recording (0 = all)")
    ap.add_argument("--curve-stride", type=int, default=10)
    ap.add_argument("--out", default="")
    a = ap.parse_args()

    p = load(a.protocol)
    batches = [b[:: a.stride] for b in p.batches]
    if a.per_showing:
        batches = [per_showing(b, a.per_showing) for b in batches]
    test = p.test
    yt = np.array([y for _, _, y in test])
    xt = features(p, test)
    curve_idx = np.arange(0, len(test), a.curve_stride)
    names = [m for m in a.methods.split(",") if m]
    learners = {m: ALL[m](p.n_classes) for m in names}
    res = {"protocol": p.name, "notes": p.notes, "stride": a.stride, "per_showing": a.per_showing, "curve_stride": a.curve_stride,
           "train_images": sum(len(b) for b in batches), "test_images": len(test), "n_classes": p.n_classes,
           "batches": [len(b) for b in batches], "methods": {},
           "machine": {"python": platform.python_version(), "cpu": platform.processor()},
           "started": time.strftime("%Y-%m-%d %H:%M:%S")}
    res["source_sha256"] = provenance()
    try:
        res["commit"] = subprocess.run(["git", "rev-parse", "HEAD"], cwd=HERE, capture_output=True,
                                       text=True).stdout.strip()
    except OSError:
        pass
    all_preds = {"label": yt.astype(np.int16)}
    for m in names:
        L = learners[m]
        keys = getattr(L, "answers", (m,))
        rec = {k: {"curve": [], "first_seen": {}} for k in keys}
        t_learn = t_eval = 0.0
        seen = set()
        for bi, batch in enumerate(batches):
            x = features(p, batch)
            y = np.array([c for _, _, c in batch])
            for c in np.unique(y):
                for k in keys:
                    rec[k]["first_seen"].setdefault(int(c), bi)
            seen |= set(np.unique(y).tolist())
            t0 = time.time()
            L.learn(x, y)
            if bi == len(batches) - 1 and hasattr(L, "finish"):
                L.finish()
            t_learn += time.time() - t0
            if hasattr(L, "finish") and bi < len(batches) - 1:
                continue                         # offline learner has no meaningful curve
            t0 = time.time()
            preds = L.predict_all(xt[curve_idx]) if hasattr(L, "predict_all") else {m: L.predict(xt[curve_idx])}
            t_eval += time.time() - t0
            for k, pr in preds.items():
                s = _scores(pr, yt[curve_idx], p.n_classes, getattr(L, "tones", {}).get(k))
                s["batch"] = bi
                s["per_class"] = _per_class(pr, yt[curve_idx], sorted(seen))
                rec[k]["curve"].append(s)
            print(f"{p.name} {m} batch {bi + 1}/{len(batches)}: "
                  + ", ".join(f"{k} {rec[k]['curve'][-1]['accuracy']:.3f}" for k in keys), flush=True)
        t0 = time.time()
        preds = L.predict_all(xt) if hasattr(L, "predict_all") else {m: L.predict(xt)}
        t_final = time.time() - t0
        cost = L.cost()
        for k, pr in preds.items():
            all_preds[k] = pr.astype(np.int16)
            fin = _scores(pr, yt, p.n_classes, getattr(L, "tones", {}).get(k))
            # average forgetting: best accuracy a class ever had on the curve minus its accuracy at the end
            best = {}
            for s in rec[k]["curve"][:-1]:
                for c, v in s["per_class"].items():
                    best[c] = max(best.get(c, 0.0), v)
            last = rec[k]["curve"][-1]["per_class"]
            drops = [best[c] - last[c] for c in best if c in last]
            res["methods"][k] = {**fin, "forgetting": float(np.mean(drops)) if drops else None,
                                 "curve": [{kk: vv for kk, vv in s.items() if kk != "per_class"} for s in rec[k]["curve"]],
                                 "learn_seconds": t_learn, "learn_ms_per_image": 1000 * t_learn / res["train_images"],
                                 "test_ms_per_image": 1000 * t_final / len(test), "cost": cost, "learner": m}
            print(f"{p.name} {k}: final accuracy {fin['accuracy']:.4f}, answered {fin['answered']:.3f}", flush=True)
    res["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
    out = Path(a.out) if a.out else HERE.parent / "results" / "benchmarks" / f"{p.name}_{'-'.join(names)}_{f'k{a.per_showing}' if a.per_showing else f's{a.stride}'}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1), encoding="utf-8")
    from datasets import DATA
    (DATA / "predictions").mkdir(exist_ok=True)
    np.savez_compressed(DATA / "predictions" / (out.stem + ".npz"), **all_preds)
    print("wrote", out)


if __name__ == "__main__":
    main()
