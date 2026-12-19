"""Compare all switches on identical queries from held-out TRAIN sessions."""
import itertools
import json

import numpy as np

from datasets import DATA, load
from features import features
from methods import Eye
from run import per_showing
from nra.adaptive import AdaptiveReadout


def compare(stream, queries):
    learner = Eye(50)
    b = learner.b
    b.adaptive = None
    variants = {"".join(map(str, flags)): AdaptiveReadout(*flags)
                for flags in itertools.product((0, 1), repeat=3)}
    for x, y in stream:
        for v, label in zip(x, y):
            scene = b.scene_id
            learner.learn([v], [label])
            oid = next(k for k, obj in b.visual_memory.objects.items() if obj["name"] == f"c{label}")
            for model in variants.values():
                model.learn(oid, b._scale(learner._reduce(v)), scene)
    result = {}
    for v, y in zip(*queries):
        z = learner._reduce(v)
        base = b.recognize(z)
        for key, model in {"base": None, **variants}.items():
            row = result.setdefault(key, [0] * 6)
            out = b._review(base.copy(), z, model) if model is not None else base.copy()
            answer = b._nra_answer(out)
            count(row, 0, answer["tone"], answer["name"], y)
            shown = b._visual_result(out, v)
            name = (b.visual_memory.objects[shown["best"]]["name"] if shown["best"] in b.visual_memory.objects
                    else shown["nra"]["name"])
            count(row, 3, shown["tone"], name, y)
    return result


def count(row, offset, tone, name, label):
    if tone == "known":
        row[offset + (2 if label < 0 else int(name != f"c{label}"))] += 1


def core():
    p = load("core50:NI:0")
    def batch(i, train):
        items = [r for r in per_showing(p.batches[i], 3) if r[2] < 15 and (not train or r[2] % 5 != 4)]
        return features(p, items), [c if c % 5 != 4 else -1 for _, _, c in items]
    return compare([batch(i, True) for i in range(4)], batch(5, False))


def bottles():
    root = DATA / "features/openloris-train"
    names = (root / "members.txt").read_text().splitlines()
    data = np.load(root / "features.npy", mmap_mode="r", allow_pickle=False)
    def batch(scene, n, k):
        ids, y = [], []
        for c in range(k):
            prefix = f"train/clutter/segment{scene}/bottle_0{c+1}/"
            ix = np.array([i for i, path in enumerate(names) if path.startswith(prefix)])
            ids.extend(ix[np.linspace(0, len(ix)-1, n, dtype=int)])
            y.extend([c if c < 3 else -1] * n)
        return data[ids].astype("f"), y
    return compare([batch(1, 12, 3)], batch(2, 20, 4))


if __name__ == "__main__":
    print(json.dumps({"core": core(), "bottles": bottles()}, indent=2))
