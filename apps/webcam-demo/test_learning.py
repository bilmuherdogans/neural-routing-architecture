"""Regression tests: python -m unittest -v test_learning."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

from eye import CALIB, RAW_DIM
from eye_core import GozBrain
from visual_memory import VisualMemory


_PHONE_DATA = (Path(__file__).parent / "test_data" / "phone_regression.npz").exists()
_NEEDS_PHONE = unittest.skipUnless(_PHONE_DATA, "test_data/phone_regression.npz is private camera data and is not distributed; place your own recording there to run this test")


class Calibration:
    def __init__(self):
        with np.load(CALIB) as c:
            self.R, self.center, self.scale = c['R'], c['center'], c['scale']
            self.calib_id = str(c['id'])

    def reduce(self, raw):
        v = np.asarray(raw, dtype=np.float64)
        return (self.R @ (v / np.linalg.norm(v)) - self.center) / self.scale


def feature(index, noise=0):
    v = np.zeros(RAW_DIM, dtype=np.float32)
    v[index] = 1
    v[(index + 1) % RAW_DIM] = noise
    return v


class LearningTests(unittest.TestCase):
    def test_single_object_becomes_known_and_other_object_stays_unknown(self):
        memory = VisualMemory()
        for i in range(3):
            memory.learn(feature(0, i * .03), i + 1)
            self.assertEqual(memory.match(feature(0))["tone"], "known" if i == 2 else "unknown")
        self.assertEqual(len(memory.objects), 1)
        self.assertEqual(memory.match(feature(10))["tone"], "unknown")

    def test_named_views_and_competing_objects(self):
        memory = VisualMemory()
        for i in range(3):
            memory.learn(feature(0, .01 * i), i, "telefon")
            memory.learn(feature(10, .01 * i), i + 3, "kupa")
        self.assertEqual(memory.label(memory.match(feature(0))["object"]), "telefon")
        self.assertEqual(memory.label(memory.match(feature(10))["object"]), "kupa")
        for i in range(3):
            memory.learn(feature(0, .1), i + 6, "benzer telefon")
        self.assertEqual(memory.match(feature(0, .05))["tone"], "unsure")
        with self.assertRaises(ValueError):
            memory.learn(feature(0, .05), 10)

    def test_child_concept_answers_with_the_name_of_its_object(self):
        from types import SimpleNamespace
        from nra.structure import new_concept
        b = GozBrain(64, "test")
        st = b.system.state
        prior = st.background.base_prior
        ids = [st.ids.new_concept_id("test") for _ in range(5)]
        cup, side, pen, both, group = ids
        for cid, parents in ((cup, []), (pen, []), (side, [cup]), (both, [cup, pen]), (group, [])):
            st.ids.activate(cid, "test")
            new_concept(st, cid, prior, parents)
        b.names.update({cup: "kupa", pen: "kalem"})
        self.assertEqual([b.name_of(c) for c in ids], ["kupa", "kupa", "kalem", "", ""])
        self.assertEqual(b.name_of(None), "")
        out = b._nra_answer({"tone": "known", "reported": side, "best": side, "status": "COMPLETED"})
        self.assertEqual(out["name"], "kupa")
        res = SimpleNamespace(status="COMPLETED", best=side, reported=side, rivals=[cup], provisional=None)
        self.assertEqual(b._sentence(res, None)[0], "known")       # same object: not a rival
        res.rivals = [pen]
        self.assertEqual(b._sentence(res, None)[0], "unsure")

    def test_named_teaching_adopts_unnamed_object_and_limits_examples(self):
        memory = VisualMemory()
        oid = memory.learn(feature(0), 1)
        self.assertEqual(memory.learn(feature(0), 2, "telefon"), oid)
        for i in range(60):
            memory.learn(feature(0, i / 100), i + 3, "telefon")
        self.assertEqual(len(memory.objects), 1)
        self.assertEqual(len(memory.objects[oid]["vectors"]), memory.MAX_SAMPLES)
        self.assertEqual(memory.objects[oid]["observations"][0], 1)

    def test_deleting_one_object_keeps_the_others(self):
        eye = Calibration()
        b = GozBrain(64, eye.calib_id)
        b.thumb_store = None
        for scene in range(3):
            for i in range(3):
                for k, name in ((0, "telefon"), (10, "kupa")):
                    emb = feature(k, (scene * 3 + i) * .01)
                    b.observe_image(eye.reduce(emb), emb, name=name)
            b.close_scene()
        ids = {o["name"]: o["id"] for o in b.status()["objects"]}
        out = b.forget_object(ids["telefon"])
        self.assertTrue(out["ok"])
        self.assertEqual([o["name"] for o in out["objects"]], ["kupa"])
        self.assertEqual(b.recognize_image(eye.reduce(feature(0)), feature(0))["tone"], "unknown")
        self.assertEqual(b.recognize_image(eye.reduce(feature(10)), feature(10))["tone"], "known")
        self.assertTrue(b.forgotten)
        self.assertFalse(set(c["id"] for c in b.status()["concepts"]) & b.forgotten)
        with self.assertRaises(ValueError):
            b.forget_object(ids["telefon"])

    def test_teach_response_persistence_and_read_only_recognition(self):
        eye = Calibration()
        b = GozBrain(64, eye.calib_id)
        b.thumb_store = None
        for i in range(3):
            emb = feature(0, i * .03)
            out = b.observe_image(eye.reduce(emb), emb, name="telefon")
            self.assertTrue(out["ok"])
        self.assertEqual(out["tone"], "known")
        with tempfile.TemporaryDirectory() as tmp:
            path = str(Path(tmp) / 'state.pkl')
            b.save(path)
            loaded = GozBrain.load(path)
        before = (loaded.next_obs, loaded.in_scene, loaded.visual_memory.status())
        for _ in range(4):
            r = loaded.recognize_image(eye.reduce(feature(0)), feature(0))
            self.assertEqual(r["object_label"], "telefon")
        self.assertEqual(before, (loaded.next_obs, loaded.in_scene, loaded.visual_memory.status()))
        before = loaded.next_obs
        with self.assertRaises(ValueError):
            loaded.observe_image(eye.reduce(feature(0)), feature(0), name="x" * 41)
        with self.assertRaises(ValueError):
            loaded.observe_image(np.zeros(64), np.zeros(RAW_DIM), name="telefon")
        self.assertEqual(loaded.next_obs, before)

    @_NEEDS_PHONE
    def test_existing_phone_regression_and_no_query_leakage(self):
        path = Path(__file__).parent
        eye = Calibration()
        with np.load(path / 'test_data' / 'phone_regression.npz') as data:
            rows, scenes = data['embeddings'], data['scenes']
        b = GozBrain(64, eye.calib_id, v02=False)     # 0.1.0 ayarı: bu test eski davranışı ve geçişi sabitler
        b.thumb_store = None
        records = []
        for i, raw in enumerate(rows[:-1]):
            if b.scene_id != int(scenes[i]):
                b.close_scene()
            b.observe(eye.reduce(raw))
            records.append(dict(row=i, obs=i + 1, scene=int(scenes[i]), kind='ogret'))
        b.close_scene()
        b.set_name('CONCEPT_1', 'cep telefonu')
        del b.visual_memory
        records.append(dict(row=len(rows) - 1, obs=None, scene=10, kind='sor'))
        emb = rows[-1]
        self.assertEqual(b.recognize(eye.reduce(emb))["tone"], "unknown")
        with tempfile.TemporaryDirectory() as tmp:
            binary, index = str(Path(tmp) / 'samples.f32'), str(Path(tmp) / 'samples.jsonl')
            rows.astype('<f4').tofile(binary)
            Path(index).write_text('\n'.join(json.dumps(r) for r in records), encoding='utf-8')
            with patch('eye_core.SAMPLES_BIN', binary), patch('eye_core.SAMPLES_IDX', index):
                self.assertEqual(b.import_visual_samples(eye), 7)
        self.assertEqual(b.recognize_image(eye.reduce(emb), emb)["object_label"], "cep telefonu")
        self.assertEqual(b.recognize_image(eye.reduce(emb), emb)["tone"], "known")
        self.assertEqual({o for obj in b.visual_memory.objects.values() for o in obj['observations']}, {4, 11, 12, 13, 14, 15, 16})
        self.assertEqual(b.import_visual_samples(eye), 0)

    # ------------------------------------------------------------------ 0.2 (P2, P3, P4, P6)
    def _phone(self):
        eye = Calibration()
        with np.load(Path(__file__).parent / 'test_data' / 'phone_regression.npz') as data:
            return eye, data['embeddings'], data['scenes']

    @_NEEDS_PHONE
    def test_v02_named_phone_is_learned_by_nra_itself(self):
        eye, rows, scenes = self._phone()
        b = GozBrain(64, eye.calib_id)
        b.thumb_store = None
        del b.visual_memory                        # yalnız NRA: örnek belleği yok
        first = None
        for i, raw in enumerate(rows[:-1]):
            v = eye.reduce(raw)
            if first is None and b.recognize(v)["tone"] == "known":
                first = i + 1
            if b.scene_id != int(scenes[i]):
                b.close_scene()
            b._link = "cep telefonu"
            b.observe(v)
            b._link = None
        b.close_scene()
        self.assertIsNotNone(first)
        self.assertLessEqual(first, 6)             # P3: en geç 6. öğretimde tanınır
        known = sum(b.recognize(eye.reduce(r))["tone"] == "known" for r in rows[:-1])
        self.assertGreaterEqual(known, 20)         # 0.1.0'da 7
        self.assertEqual(b.recognize(eye.reduce(rows[-1]))["tone"], "known")   # ayrı tutulan sorgu
        self.assertEqual(len(b.system.state.links), 1)
        self.assertFalse(b.system.rejected_changes)

    @_NEEDS_PHONE
    def test_v02_upgrade_keeps_old_state_and_binds_names(self):
        eye, rows, scenes = self._phone()
        b = GozBrain(64, eye.calib_id, v02=False)
        b.thumb_store = None
        for i, raw in enumerate(rows[:-1]):
            if b.scene_id != int(scenes[i]):
                b.close_scene()
            b.observe_image(eye.reduce(raw), raw, name="cep telefonu")
        b.close_scene()
        b.set_name('CONCEPT_1', 'cep telefonu')
        del b.cfg.__dict__["ext"]                  # 0.1.0 kaydında bu alanlar yoktu
        del b.__dict__["link_names"], b.__dict__["v02"]
        concepts = b.system.n_concepts()
        counts = {c.id: c.aggregate_stats.count for c in b.system.state.concepts()}
        with tempfile.TemporaryDirectory() as tmp:
            path = str(Path(tmp) / 'state.pkl')
            b.save(path)
            c = GozBrain.load(path)
        c.thumb_store = None
        self.assertTrue(c.upgrade())
        self.assertFalse(c.upgrade())
        self.assertEqual(c.system.n_concepts(), concepts)
        self.assertEqual({k.id: k.aggregate_stats.count for k in c.system.state.concepts()}, counts)
        self.assertEqual(len(c.visual_memory.objects), 1)
        self.assertEqual(c.system.state.entry.pool.quota, 512)
        self.assertEqual(c.system.state.links, {"cep telefonu": "CONCEPT_1"})
        out = c.observe_image(eye.reduce(rows[0]), rows[0], name="cep telefonu")
        self.assertTrue(out["ok"])
        self.assertIn("nra", out)
        self.assertEqual(c.recognize_image(eye.reduce(rows[-1]), rows[-1])["tone"], "known")

    @_NEEDS_PHONE
    def test_v02_agreement_upgrades_unsure_visual_answer(self):
        eye, rows, scenes = self._phone()
        b = GozBrain(64, eye.calib_id)
        b.thumb_store = None
        for i, raw in enumerate(rows[:-1]):
            if b.scene_id != int(scenes[i]):
                b.close_scene()
            b.observe_image(eye.reduce(raw), raw, name="cep telefonu")
        b.close_scene()
        v, emb = eye.reduce(rows[-1]), rows[-1]
        self.assertEqual(b.recognize(v)["tone"], "known")
        with patch.object(b.visual_memory, 'match', return_value={"tone": "unsure", "object": "OBJECT_1", "similarity": .8}):
            self.assertEqual(b.recognize_image(v, emb)["tone"], "unsure")      # kural varsayılan olarak kapalı
            self.assertEqual(b.recognize_image(v, emb)["nra"]["tone"], "known")  # NRA'nın cevabı yine görünür
            b.agreement_upgrade = True
            out = b.recognize_image(v, emb)
            self.assertEqual((out["tone"], out["agreement"]), ("known", "visual+nra"))
            b.visual_memory.objects["OBJECT_1"]["name"] = "kupa"      # adlar uyuşmuyorsa yükseltme yok
            self.assertEqual(b.recognize_image(v, emb)["tone"], "unsure")


if __name__ == '__main__':
    unittest.main()
