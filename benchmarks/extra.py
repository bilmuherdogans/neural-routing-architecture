"""Two follow-up tests on CORe50 (10 images per showing, like the Eye page).

    python benchmarks/extra.py unknown core50:NI:0 --hold near
        Teach 40 of the 50 objects, then test with all 50. Does a learner say "I don't know" to the other 10?
        near: one object of every category is never taught (a fifth mug after four mugs: hard).
        far:  two whole categories are never taught (easier).
    python benchmarks/extra.py dim64 core50:NI:0
        The known methods on the same 64 numbers NRA receives, instead of the 2048 ResNet-50 numbers. It shows how
        much of the gap comes from that reduction and how much from the learner.

NRA and the page decide by themselves when to abstain. The known methods always answer, so each gets the usual
confidence score. Fit thresholds on the last NI training session, excluded from learning for all methods.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run as R  # noqa: E402
from datasets import DATA, load  # noqa: E402
from features import features  # noqa: E402
from methods import ALL, _unit  # noqa: E402

KNOWN = ["ncm", "slda", "knn", "naive", "offline"]
OUT = HERE.parent / "results" / "benchmarks"


def confidence(name, L, x):
    """Higher = more certain. Cosine for ncm/knn, Mahalanobis distance for slda, top softmax for linear layers."""
    if name == "ncm":
        return (_unit(x) @ _unit(L.sum[L.n > 0]).T).max(1)
    if name == "knn":
        import torch
        X = torch.from_numpy(np.concatenate(L.x).astype(np.float32))
        return np.concatenate([(torch.from_numpy(_unit(x[i:i + 2048])) @ X.T).max(1).values.numpy()
                               for i in range(0, len(x), 2048)])
    if name == "slda":
        L.predict(x[:1])
        cov = L.S / max(L.n.sum(), 1)
        lam = np.linalg.pinv((1 - L.shrink) * cov + L.shrink * np.eye(len(cov)))
        mu = L.mu[L.n > 0]
        out = []
        for i in range(0, len(x), 4096):
            v = np.asarray(x[i:i + 4096], dtype=np.float64)
            vl = v @ lam
            d = np.sum(vl * v, axis=1)[:, None] - 2 * vl @ mu.T + np.sum((mu @ lam) * mu, axis=1)[None]
            out.append(-d.min(1))
        return np.concatenate(out)
    with L.torch.no_grad():
        return L.net(L.torch.from_numpy(_unit(x) * L.scale)).softmax(1).max(1).values.numpy()


def auroc(pos, neg):
    from scipy.stats import rankdata
    r = rankdata(np.concatenate([pos, neg]))
    return float((r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def summary(pred, y, n_known, tones=None):
    k = y < n_known
    a = pred >= 0
    if tones is None:
        tones = np.where(a, "known", "unknown")
    return {"unknown_unsure": float((tones[~k] == "unsure").mean()),
            "unknown_accepted": float((tones[~k] == "known").mean()),
            "known_unlabelled": float(((tones == "known") & ~a)[k].mean()),
            "known_answered": float(a[k].mean()), "known_accuracy": float((pred[k] == y[k]).mean()),
            "accuracy_when_answered": float((pred[k & a] == y[k & a]).mean()) if (k & a).any() else None,
            "unknown_rejected": float((tones[~k] == "unknown").mean())}


def unknown(a):
    p = load(a.protocol)
    held = [c for c in range(50) if (c % 5 == 4 if a.hold == "near" else c >= 40)]   # fixed before any run
    taught = [c for c in range(50) if c not in held]
    new = {c: i for i, c in enumerate(taught + held)}
    n = len(taught)
    batches = [[it for it in R.per_showing(b, a.per_showing) if it[2] in taught] for b in p.batches]
    if not a.protocol.lower().startswith("core50:ni:") or len(batches) < 2:
        raise ValueError("Calibration requires CORe50 NI sessions")
    validation = batches.pop()
    if not validation or {c for b in batches for _, _, c in b} != set(taught):
        raise ValueError("Missing training classes or validation session")
    xv = features(p, validation)
    test = p.test[::a.test_stride]
    y = np.array([new[c] for *_, c in test])
    xt = features(p, test)
    res = {"test": "unknown", "protocol": p.name, "hold": a.hold, "held_out_labels": held, "taught": n,
           "per_showing": a.per_showing, "train_images": sum(map(len, batches)), "test_images": len(test), "methods": {}}
    res.update(source_sha256=R.provenance(), calibration_session=len(batches) + 1,
               calibration_images=len(validation), test_stride=a.test_stride)
    save = {"label": y}
    xs = [(features(p, b), np.array([new[c] for *_, c in b])) for b in batches]
    E = ALL["eye"](n)
    for x, c in xs:
        E.learn(x, c)
    target = float((E.predict_all(xv)["nra"] >= 0).mean())
    res["calibration_target"] = target
    for k, pr in E.predict_all(xt).items():
        save[k] = pr
        if not k.endswith("-best"):
            save[k + "_tone"] = E.tones[k]
            res["methods"][k] = summary(pr, y, n, E.tones[k])
            print(p.name, a.hold, k, res["methods"][k], flush=True)
    for m in KNOWN:
        L = ALL[m](n)
        for x, c in xs:
            L.learn(x, c)
        if hasattr(L, "finish"):
            L.finish()
        calibration = confidence(m, L, xv)
        t = float(np.quantile(calibration, 1 - target))
        if target == 0:
            t = float(np.nextafter(t, np.inf))
        pr, s = L.predict(xt), confidence(m, L, xt)
        save[m], save[m + "_score"] = pr, s
        res["methods"][m] = {**summary(np.where(s >= t, pr, -1), y, n), "auroc": auroc(s[y < n], s[y >= n]),
                             "accuracy_always_answering": float((pr[y < n] == y[y < n]).mean())}
        res["methods"][m].update(threshold=t, calibration_answered=float((calibration >= t).mean()))
        print(p.name, a.hold, m, res["methods"][m], flush=True)
    res["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
    d = OUT / "extra"
    d.mkdir(parents=True, exist_ok=True)
    stem = f"unknown-calibrated-{a.hold}_{p.name}_k{a.per_showing}"
    (d / f"{stem}.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    (DATA / "predictions").mkdir(exist_ok=True)
    np.savez_compressed(DATA / "predictions" / f"{stem}.npz", **save)
    print("wrote", stem)


def dim64(a):
    """Runs run.py unchanged on the reduced numbers. They are padded with zeros to 2048 so the learners' code stays
    the same; zeros change neither cosine similarity nor the LDA scores."""
    from eye import CALIB
    cal = np.load(CALIB, allow_pickle=False)
    k = cal["R"].shape[0]

    def reduced(protocol, items):
        z = (_unit(features(protocol, items)).astype(np.float64) @ cal["R"].T - cal["center"]) / cal["scale"]
        out = np.zeros((len(z), 2048), dtype=np.float32)
        out[:, :k] = z
        return out
    R.features = reduced
    for m in ("Naive", "Offline"):
        import methods
        getattr(methods, m).scale = k ** 0.5
    name = load(a.protocol).name
    (OUT / "extra").mkdir(parents=True, exist_ok=True)
    sys.argv = ["run.py", a.protocol, "--methods", ",".join(KNOWN), "--per-showing", str(a.per_showing),
                "--out", str(OUT / "extra" / f"dim{k}_{name}_k{a.per_showing}.json")]
    R.main()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["unknown", "dim64"])
    ap.add_argument("protocol")
    ap.add_argument("--hold", choices=["near", "far"], default="near")
    ap.add_argument("--per-showing", type=int, default=10)
    ap.add_argument("--test-stride", type=int, default=1)
    a = ap.parse_args()
    {"unknown": unknown, "dim64": dim64}[a.what](a)
