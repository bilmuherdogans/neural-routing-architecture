"""Exported objects must give the same answers as the demo's own memory: python -m unittest -v test_export."""
import json
import unittest

import numpy as np

from nra_objects import ObjectRecognizer, export_objects
from test_learning import feature
from visual_memory import VisualMemory


def taught():
    m, obs = VisualMemory(), 0
    for index, name, shows in ((0, "mug", 5), (10, "pen", 3), (20, "", 3), (30, "seen twice", 2)):
        for i in range(shows):
            obs += 1
            m.learn(feature(index, i * .05), obs, name)
    for i in range(3):                                        # close to "mug": questions in between are ambiguous
        obs += 1
        m.learn(feature(0, .7 + i * .05), obs, "cup")
    return m


class ExportTests(unittest.TestCase):
    def test_same_answer_as_the_demo_memory(self):
        m = taught()
        r = ObjectRecognizer(json.loads(json.dumps(export_objects(m))))
        rng = np.random.default_rng(3)
        tones = set()
        for _ in range(600):
            q = np.zeros(2048, dtype=np.float32)
            a, b = rng.choice([0, 1, 10, 20, 30, 40], 2, replace=False)
            q[a], q[b] = 1, rng.uniform(0, 1.1)
            q += rng.normal(0, rng.uniform(0, .012), 2048).astype(np.float32)
            want, got = m.match(q), r.recognize_vector(q)
            self.assertEqual(want["tone"], got["tone"])
            if want["tone"] != "unknown":                     # "unknown" carries no object in the export
                self.assertEqual((want["object"], want["similarity"]), (got["object"], got["similarity"]))
            tones.add(got["tone"])
        self.assertEqual(tones, {"known", "unsure", "unknown"})

    def test_names_and_no_pictures(self):
        data = export_objects(taught())
        self.assertEqual([(o["name"], o["named"]) for o in data["objects"]],
                         [("mug", True), ("pen", True), ("nesne 3", False), ("seen twice", True), ("cup", True)])
        self.assertEqual(set(data), {"format", "version", "encoder", "rules", "objects"})
        self.assertEqual(set(data["objects"][0]), {"id", "name", "named", "vectors"})

    def test_empty_and_wrong_files(self):
        r = ObjectRecognizer(export_objects(VisualMemory()))
        self.assertEqual(r.recognize_vector(feature(0))["tone"], "unknown")
        for bad in ({}, {"format": "other", "version": 1}, {**export_objects(taught()), "version": 2}):
            with self.assertRaises(ValueError):
                ObjectRecognizer(bad)
        damaged = export_objects(taught())
        damaged["objects"][0]["vectors"][0] = "AAAA"
        with self.assertRaises(ValueError):
            ObjectRecognizer(damaged)


if __name__ == "__main__":
    unittest.main()
