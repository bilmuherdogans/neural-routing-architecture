"""Learners compared on the same frozen ResNet-50 features (2048 numbers per image).

Every learner sees the training stream once, in order, one labelled image at a time (mini-batches of 16 for the
gradient-trained linear layer), except ``offline``, the usual upper bound trained on all data at once.
``predict`` returns a label per row, or -1 for "I don't know" (only the Eye learners abstain).

Known baselines:
  ncm      nearest class mean (cosine)                                   -- Mensink et al., TPAMI 2013
  slda     streaming linear discriminant analysis, shrinkage 1e-4        -- Hayes & Kanan, CVPRW 2020
  knn      1-nearest neighbour over every training image (cosine)        -- stores everything
  naive    linear layer fine-tuned on the stream, no replay              -- shows catastrophic forgetting
  offline  linear layer trained on all training data, 10 epochs, shuffled -- joint-training upper bound
This project:
  eye      the Eye page exactly as shipped: VisualMemory (48 views per object) + NRA, names given while teaching.
           One run gives four answers: eye (the page's answer: only "I know this" counts), eye-best (the page's
           closest object, forced choice), nra (NRA's own answer, only "known"), nra-best (available NRA candidate, may abstain).
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "apps" / "webcam-demo"))
sys.path.insert(0, str(HERE.parent / "src"))


def _unit(x):
    x = np.asarray(x, dtype=np.float32)
    return x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-12)


class NCM:
    name = "ncm"

    def __init__(self, n_classes):
        self.sum = np.zeros((n_classes, 2048), dtype=np.float64)
        self.n = np.zeros(n_classes, dtype=np.int64)

    def learn(self, x, y):
        np.add.at(self.sum, y, _unit(x))
        np.add.at(self.n, y, 1)

    def predict(self, x):
        seen = self.n > 0
        mu = _unit(self.sum[seen])
        return np.flatnonzero(seen)[np.argmax(_unit(x) @ mu.T, axis=1)]

    def cost(self):
        return {"stored_vectors": int((self.n > 0).sum()), "comparisons_per_query": int((self.n > 0).sum())}


class SLDA:
    """Class means plus one shared covariance. The covariance is the exact pooled within-class covariance, kept up
    to date with Chan et al.'s streaming update (equal to Hayes & Kanan's per-sample rule up to their running-mean
    approximation)."""
    name = "slda"

    def __init__(self, n_classes, shrinkage=1e-4):
        self.mu = np.zeros((n_classes, 2048))
        self.n = np.zeros(n_classes, dtype=np.int64)
        self.S = np.zeros((2048, 2048))
        self.shrink = shrinkage

    def learn(self, x, y):
        x = np.asarray(x, dtype=np.float64)
        y = np.asarray(y)
        for c in np.unique(y):                              # Chan et al. merge of each class's chunk
            xc = x[y == c]
            m, n0 = len(xc), self.n[c]
            mc = xc.mean(0)
            d = xc - mc
            delta = mc - self.mu[c]
            self.S += d.T @ d + np.outer(delta, delta) * (n0 * m / (n0 + m))
            self.mu[c] += delta * m / (n0 + m)
            self.n[c] = n0 + m
        self._w = None

    def predict(self, x):
        if getattr(self, "_w", None) is None:
            seen = np.flatnonzero(self.n > 0)
            cov = self.S / max(self.n.sum(), 1)
            lam = np.linalg.pinv((1 - self.shrink) * cov + self.shrink * np.eye(2048))
            M = self.mu[seen].T
            W = lam @ M
            self._w = (seen, W.astype(np.float32), (0.5 * np.sum(M * W, axis=0)).astype(np.float32))
        seen, W, c = self._w
        return seen[np.argmax(np.asarray(x, dtype=np.float32) @ W - c, axis=1)]

    def cost(self):
        k = int((self.n > 0).sum())
        return {"stored_vectors": k + 2048, "comparisons_per_query": k}


class KNN:
    name = "knn"

    def __init__(self, n_classes):
        self.x, self.y = [], []

    def learn(self, x, y):
        self.x.append(_unit(x).astype(np.float16))
        self.y.append(np.asarray(y))

    def predict(self, x):
        import torch
        X = torch.from_numpy(np.concatenate(self.x).astype(np.float32))
        Y = np.concatenate(self.y)
        out = []
        for i in range(0, len(x), 2048):
            q = torch.from_numpy(_unit(x[i:i + 2048]))
            out.append(Y[(q @ X.T).argmax(1).numpy()])
        return np.concatenate(out)

    def cost(self):
        n = int(sum(len(a) for a in self.x))
        return {"stored_vectors": n, "comparisons_per_query": n}


class _Linear:
    scale = 2048 ** 0.5        # unit-length features times sqrt(D): about unit variance per number

    def __init__(self, n_classes, seed=0):
        import torch
        torch.manual_seed(seed)
        self.torch = torch
        self.net = torch.nn.Linear(2048, n_classes)
        self.opt = torch.optim.Adam(self.net.parameters(), lr=1e-3)
        self.rng = np.random.default_rng(seed)

    def _step(self, x, y):
        t = self.torch
        loss = t.nn.functional.cross_entropy(self.net(t.from_numpy(_unit(x) * self.scale)), t.from_numpy(np.asarray(y)))
        self.opt.zero_grad()
        loss.backward()
        self.opt.step()

    def predict(self, x):
        with self.torch.no_grad():
            return self.net(self.torch.from_numpy(_unit(x) * self.scale)).argmax(1).numpy()

    def cost(self):
        return {"stored_vectors": self.net.out_features, "comparisons_per_query": self.net.out_features}


class Naive(_Linear):
    name = "naive"

    def learn(self, x, y):
        # One pass over each batch, shuffled within the batch (the usual CORe50 "naive" baseline). The file lists
        # are ordered object by object; without shuffling the layer collapses to the last object it saw.
        order = self.rng.permutation(len(x))
        for i in range(0, len(x), 16):
            j = order[i:i + 16]
            self._step(np.asarray(x)[j], np.asarray(y)[j])


class NaiveStream(_Linear):
    """The same layer fed in file order, without any shuffling (neighbouring frames show the same object)."""
    name = "naive-stream"

    def learn(self, x, y):
        for i in range(0, len(x), 16):
            self._step(x[i:i + 16], y[i:i + 16])


class Offline(_Linear):
    name = "offline"
    epochs = 10

    def __init__(self, n_classes, seed=0):
        super().__init__(n_classes, seed)
        self.x, self.y = [], []

    def learn(self, x, y):                       # only collects; trained in finish()
        self.x.append(np.asarray(x, dtype=np.float16))
        self.y.append(np.asarray(y))

    def finish(self):
        X, Y = np.concatenate(self.x).astype(np.float32), np.concatenate(self.y)
        rng = np.random.default_rng(0)
        for _ in range(self.epochs):
            order = rng.permutation(len(X))
            for i in range(0, len(X), 256):
                j = order[i:i + 256]
                self._step(X[j], Y[j])


class Eye:
    """The Eye page's brain (``GozBrain``) with its shipped settings; only the object limit is raised when a
    protocol has more classes than the page allows (64)."""
    name = "eye"
    # nra: ResNet-50 -> 64 numbers -> NRA. memory: ResNet-50 -> 2048 numbers -> the page's store of sample views (no NRA).
    # page: what the user reads on the page (memory first, NRA when the memory does not know). nra-best can abstain if no named candidate survived pruning.
    answers = ("nra", "nra-best", "memory", "memory-best", "page")

    def __init__(self, n_classes, scene_limit=3):
        from eye import CALIB
        from eye_core import GozBrain
        cal = np.load(CALIB, allow_pickle=False)
        self.R, self.center, self.scale = cal["R"], cal["center"], cal["scale"]
        self.b = GozBrain(64, str(cal["id"]))
        self.b.thumb_store = None
        self.default_max = self.b.visual_memory.MAX_OBJECTS
        if n_classes > self.default_max:
            self.b.visual_memory.MAX_OBJECTS = n_classes
        self.scene_limit = scene_limit
        self.visited = []

    def _reduce(self, e):
        v = e.astype(np.float64) / max(float(np.linalg.norm(e)), 1e-12)
        return (self.R @ v - self.center) / self.scale

    def learn(self, x, y):
        for e, c in zip(x, y):
            out = self.b.observe_image(self._reduce(e), e, name=f"c{int(c)}")
            if not out["ok"]:
                raise RuntimeError(out.get("message"))
            if self.b.in_scene >= self.scene_limit:          # the page's default: scene closes every 3 teachings
                self.b.close_scene()

    def _label(self, name):
        return int(name[1:]) if name and name.startswith("c") and name[1:].isdigit() else -1

    def predict_all(self, x):
        b, vm = self.b, self.b.visual_memory
        res = {k: np.full(len(x), -1, dtype=np.int64) for k in self.answers}
        self.tones = {key: np.empty(len(x), dtype="<U8") for key in ("memory", "nra", "page")}
        for i, e in enumerate(x):
            ranked = vm.ranked(e)
            m = vm.match(e, ranked=ranked)
            self.tones["memory"][i] = m["tone"]
            if m["tone"] == "known":
                res["memory"][i] = self._label(vm.objects[m["object"]]["name"])
            if ranked:
                res["memory-best"][i] = self._label(vm.objects[ranked[0][2]]["name"])
            out = b.recognize(self._reduce(e))     # NRA alone, before the Eye combines answers
            self.visited.append(out["visited"])
            nra = b._nra_answer(out)
            self.tones["nra"][i] = nra["tone"]
            if nra["tone"] == "known":
                res["nra"][i] = self._label(nra["name"])
            cid = out.get("reported") or out.get("best")
            if res["nra"][i] >= 0:                          # a confident answer (possibly from a provisional candidate)
                res["nra-best"][i] = res["nra"][i]
            elif cid is not None:
                res["nra-best"][i] = self._label(b.name_of(cid))
            shown = b._visual_result(out, e, match=m)                  # the page's own rule for combining the two answers
            self.tones["page"][i] = shown["tone"]
            if shown["tone"] == "known":
                res["page"][i] = (self._label(vm.objects[shown["best"]]["name"]) if shown["best"] in vm.objects
                                  else self._label(shown["nra"]["name"]))
        return res

    def cost(self):
        vm = self.b.visual_memory
        stored = sum(len(o["vectors"]) for o in vm.objects.values())
        return {"stored_vectors": stored, "comparisons_per_query": stored,
                "nra_concepts": len(self.b.status()["concepts"]),
                "nra_visited_per_query": float(np.mean(self.visited)) if self.visited else None,
                "object_limit": vm.MAX_OBJECTS, "page_object_limit": self.default_max}


BASELINES = {"ncm": NCM, "slda": SLDA, "knn": KNN, "naive": Naive, "naive-stream": NaiveStream, "offline": Offline}
ALL = {**BASELINES, "eye": Eye}
