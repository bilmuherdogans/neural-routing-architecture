"""Quick checks of the learners on made-up features: python -m unittest benchmarks/test_benchmarks.py"""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from methods import ALL  # noqa: E402


def clusters(n_classes, per, seed=0, spread=0.35):
    rng = np.random.default_rng(seed)
    centres = np.abs(rng.normal(size=(n_classes, 2048)))
    y = np.repeat(np.arange(n_classes), per)
    x = centres[y] + spread * np.abs(rng.normal(size=(len(y), 2048)))
    return x.astype(np.float32), y, centres


class LearnerTests(unittest.TestCase):
    def test_every_learner_separates_clear_classes(self):
        x, y, c = clusters(6, 12)
        rng = np.random.default_rng(1)
        xt = (c[np.repeat(np.arange(6), 5)] + 0.35 * np.abs(rng.normal(size=(30, 2048)))).astype(np.float32)
        yt = np.repeat(np.arange(6), 5)
        for name, cls in ALL.items():
            L = cls(6)
            for k in range(6):                      # class-incremental stream: one class per batch
                L.learn(x[y == k], y[y == k])
            if hasattr(L, "finish"):
                L.finish()
            pred = L.predict_all(xt)["memory-best"] if name == "eye" else L.predict(xt)
            acc = float((pred == yt).mean())
            if name.startswith("naive"):                     # no replay: it should forget early classes
                self.assertLess(acc, 0.9, name)
            else:
                self.assertGreater(acc, 0.9, name)

    def test_slda_streaming_covariance_matches_batch(self):
        x, y, _ = clusters(3, 20, spread=1.0)
        L = ALL["slda"](3)
        for i in range(0, 60, 7):
            L.learn(x[i:i + 7], y[i:i + 7])
        mu = np.stack([x[y == k].mean(0) for k in range(3)])
        d = x - mu[y]
        np.testing.assert_allclose(L.S, d.T.astype(np.float64) @ d, rtol=1e-6, atol=1e-6)
        np.testing.assert_allclose(L.mu, mu, rtol=1e-6, atol=1e-6)


if __name__ == "__main__":
    unittest.main()


def test_open_set_outcomes():
    from extra import summary
    scores = summary(np.array([-1, -1, -1, -1]), np.array([0, 1, 2, 3]), 1,
                     np.array(["known", "unsure", "unknown", "known"]))
    assert scores["known_unlabelled"] == 1
    for key in ("unknown_unsure", "unknown_rejected", "unknown_accepted"):
        assert scores[key] == 1 / 3
