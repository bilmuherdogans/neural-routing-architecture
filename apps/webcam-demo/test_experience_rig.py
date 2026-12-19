"""Deneyim katmanının Göz'e bağlanması: python -m unittest -v test_experience_rig."""
import json
import os
import tempfile
import unittest

import numpy as np

from eye import RAW_DIM
from eye_core import GozBrain
from test_learning import Calibration


def view(obj, env, k, rng):
    """Yapay ham gömme: nesne + ortam + küçük gürültü (negatif olmayan, ResNet çıkışı gibi)."""
    v = np.full(RAW_DIM, 0.2, dtype=np.float32)
    v[obj * 40: obj * 40 + 40] += 1.0
    v[1000 + env * 30: 1000 + env * 30 + 30] += 0.5
    return v + rng.random(RAW_DIM).astype(np.float32) * 0.05 + 0.001 * k


class RigTests(unittest.TestCase):
    def setUp(self):
        self.eye = Calibration()
        self.rng = np.random.default_rng(0)

    def brain(self, on):
        b = GozBrain(64, self.eye.calib_id)
        b.thumb_store = None
        if on:
            self.assertTrue(b.enable_experience())
            self.assertFalse(b.enable_experience())
        return b

    def teach(self, b, n_obj=3, n_env=3, name=False):
        outs = []
        for env in range(n_env):
            if getattr(b, "experience", None) is not None:
                b.experience.new_session()
            for obj in range(n_obj):
                for k in range(3):
                    raw = view(obj, env, k, self.rng)
                    outs.append(b.observe_image(self.eye.reduce(raw), raw, name=f"nesne {obj}" if name else ""))
                b.close_scene()
        return outs

    def test_off_by_default_and_status_has_no_layer(self):
        b = self.brain(False)
        self.teach(b, 2, 1)
        self.assertIsNone(getattr(b, "experience", None))
        s = b.status()
        self.assertIsNone(s["experience"])
        json.dumps(s)
        self.assertFalse(b.experience_answer(1, True)["ok"])
        self.assertFalse(b.experience_undo(1)["ok"])

    def test_on_and_off_give_the_same_nra_input(self):
        """Katman NRA'ya giden gözlemleri değiştirmez: her gösterim bir kez, aynı sırayla girer."""
        a, b = self.brain(False), self.brain(True)
        self.rng = np.random.default_rng(1)
        self.teach(a)
        self.rng = np.random.default_rng(1)
        self.teach(b)
        sa, sb = a.system.state, b.system.state
        self.assertEqual(sa.audit.n, sb.audit.n)
        self.assertEqual(int(sa.background.stats.count), int(sb.background.stats.count))
        self.assertTrue(np.array_equal(sa.audit.xq[: sa.audit.n], sb.audit.xq[: sb.audit.n]))

    def test_layer_tracks_traces_status_is_json_and_state_round_trips(self):
        b = self.brain(True)
        outs = self.teach(b)
        self.assertTrue(all(o["ok"] for o in outs))
        exp = b.experience
        self.assertEqual(exp.seq, 9)                       # 3 ortam × 3 nesne: dokuz iz
        self.assertGreaterEqual(len(exp.ids), 3)
        s = b.status()
        text = json.dumps(s)
        self.assertIn("reliability", text)
        self.assertEqual(s["experience"]["traces_seen"], 9)
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "durum.pkl")
            b.save(p)
            c = GozBrain.load(p)
        self.assertEqual(c.experience.seq, 9)
        self.assertEqual(len(c.experience.ids), len(exp.ids))

    def test_named_teaching_gives_verified_identities(self):
        b = self.brain(True)
        self.teach(b, name=True)
        ids = b.experience.ids
        self.assertEqual(len(ids), 3)
        self.assertTrue(all(i.verified and len(i.traces) == 3 for i in ids.values()))

    def test_answer_and_undo_endpoints(self):
        b = self.brain(True)
        self.teach(b)
        exp = b.experience
        for q in exp.open_questions():
            out = b.experience_answer(q["id"], None)       # yanıt yok: kabul edilir, hiçbir şey değişmez
            self.assertTrue(out["ok"])
        links = [e for e in exp.journal if e["kind"] == "link"]
        if links:
            out = b.experience_undo(links[0]["id"])
            self.assertTrue(out["ok"])
            self.assertFalse(b.experience_undo(links[0]["id"])["ok"])
        json.dumps(b.status())

    def test_disable_keeps_nra_concepts(self):
        b = self.brain(True)
        self.teach(b, name=True)
        n = b.system.n_concepts()
        self.assertTrue(b.disable_experience())
        self.assertEqual(b.system.n_concepts(), n)
        self.assertIsNone(b.status()["experience"])


if __name__ == "__main__":
    unittest.main()


class NameTakeoverTests(RigTests):
    def test_name_binds_to_the_concept_the_layer_had_tagged(self):
        """Katmanın işareti kavramın tek işaret yuvasını tutar; ad geldiğinde yuva ada geçmeli,
        ikinci bir kavram doğmamalı."""
        from nra import extensions as X
        b = self.brain(True)
        st = b.system.state
        for scene in range(4):                             # katmanın işaretiyle bir kavram doğsun
            for k in range(3):
                raw = view(0, 0, k + scene, self.rng)
                b._link = "exp:ID_1"
                rec = b._record(self.eye.reduce(raw), b.next_obs)
                b._link = None
                b.system.observe(rec)
                b.next_obs += 1
            b.system.close_scene(b.scene_id)
            b.scene_id += 1
        st = b.system.state
        cid = X.resolve_link(st, "exp:ID_1")
        self.assertIsNotNone(cid)
        n = b.system.n_concepts()
        for k in range(6):
            raw = view(0, 0, 20 + k, self.rng)
            b.observe_image(self.eye.reduce(raw), raw, name="kupa")
        b.close_scene()
        st = b.system.state
        self.assertEqual(b.system.n_concepts(), n)
        self.assertEqual(X.resolve_link(st, "kupa"), st.ids.resolve(cid))
        self.assertIsNone(X.resolve_link(st, "exp:ID_1"))

    def test_undo_reports_success_even_when_journal_is_full(self):
        import nra.experience.layer as layer_mod
        b = self.brain(True)
        self.teach(b)
        exp = b.experience
        links = [e for e in exp.journal if e["kind"] == "link"]
        if not links:
            self.skipTest("bu veride bağ kurulmadı")
        old = layer_mod.JOURNAL_MAX
        layer_mod.JOURNAL_MAX = len(exp.journal)
        try:
            self.assertTrue(b.experience_undo(links[-1]["id"])["ok"])
        finally:
            layer_mod.JOURNAL_MAX = old


class PageListTests(RigTests):
    def test_links_listed_for_the_page_can_be_undone_and_then_disappear(self):
        from nra.experience import ExpConfig
        b = self.brain(False)
        b.enable_experience(ExpConfig(question_budget=0, u_low=0.95, link_high=0.4))
        self.teach(b)
        links = b.status()["experience"]["links"]
        if not links:
            self.skipTest("bu veride bağ kurulmadı")
        for l in links:
            self.assertLess(l["target_obs"], l["obs"])          # bağlandığı gösterim daha eskidir
        out = b.experience_undo(links[0]["event"])
        self.assertTrue(out["ok"])
        self.assertNotIn(links[0]["event"], [l["event"] for l in out["experience"]["links"]])
