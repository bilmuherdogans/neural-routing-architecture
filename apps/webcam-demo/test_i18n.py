"""Interface language (i18n.js, i18n-strings.js): the catalog is well formed, and the Turkish messages the servers
really produce are translated completely. The translation runs in Node (skipped when Node is not installed).

    python -m unittest test_i18n        (from apps/webcam-demo)
"""
import json
import re
import shutil
import subprocess
import unittest
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
LANGS = ["tr", "en", "de", "fr", "es", "zh", "ar", "ja"]
PLACEHOLDER = re.compile(r"\{([A-Za-z]\w*)\}")
TURKISH_LETTERS = re.compile(r"[ğĞıİşŞçÇöÖüÜ]")
QUOTED = re.compile(r"“[^”]*”")
NODE = shutil.which("node")


def catalog():
    text = (HERE / "i18n-strings.js").read_text(encoding="utf-8")
    start, end = text.index("["), text.rindex("]")
    return json.loads(text[start:end + 1])


def translate_all(strings):
    run = subprocess.run([NODE, str(HERE / "i18n_node_check.js")], input=json.dumps(strings), capture_output=True,
                         text=True, encoding="utf-8", timeout=120, check=True)
    return json.loads(run.stdout)


def shown_strings(obj, out):
    """Strings from a server response that the page displays (ids, keys, numbers and user names left out)."""
    skip = {"name", "object_label", "file", "samples_file", "path", "id", "concept", "best", "reported", "tone",
            "status", "kind", "recognition_source", "key", "calibration", "mode", "via"}
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k not in skip:
                shown_strings(v, out)
    elif isinstance(obj, list):
        for v in obj:
            shown_strings(v, out)
    elif isinstance(obj, str) and re.search(r"[^\W\d_]{2,}", obj) and " " in obj.strip() or (
            isinstance(obj, str) and TURKISH_LETTERS.search(obj)):
        out.add(obj)


def server_messages():
    """Drive both demo cores the way the pages do and collect everything they say."""
    from core import DemoBrain, FEATURES
    from eye import CALIB, RAW_DIM
    from eye_core import GozBrain
    from visual_memory import VisualMemory

    out = set()
    rng = np.random.default_rng(3)
    objects = [[0.55, 0.22, 0.45, 0.40, 0.15, 0.85, 0.06, 0.02], [0.42, 0.42, 0.70, 0.35, 1.30, 0.70, 0.04, 0.02],
               [0.20, 0.28, 0.35, 0.20, 2.00, 0.80, 0.05, 0.01], [0.30, 0.50, 0.55, 0.30, 0.05, 0.92, 0.03, 0.03]]
    noise = np.array([0.010, 0.010, 0.04, 0.03, 0.08, 0.03, 0.010, 0.006])
    b = DemoBrain(seed=1)
    b.thumb_store = None
    shown_strings(b.close_scene(), out)                       # "Bu sahnede gösterim yok."
    for scene in range(24):
        for k in rng.choice(4, size=3, replace=False):
            raw = (np.array(objects[k]) + rng.normal(0, 1, len(FEATURES)) * noise).tolist()
            shown_strings(b.observe(raw, auto=bool(scene % 2)), out)
            shown_strings(b.recognize(raw), out)
        shown_strings(b.close_scene(), out)
    shown_strings(b.recognize([0.9, 0.05, 0.1, 0.9, 1.8, 0.3, 0.2, 0.1]), out)     # never seen
    cids = [c["id"] for c in b.status()["concepts"]]
    if cids:
        shown_strings(b.set_name(cids[0], "red mug"), out)
        shown_strings(b.recall(cids[0]), out)
    shown_strings(b.set_name("CONCEPT_999", "x"), out)
    shown_strings(b.recall("CONCEPT_999"), out)
    shown_strings(b.status(), out)

    with np.load(CALIB) as c:
        R, center, scale, cid = c["R"], c["center"], c["scale"], str(c["id"])

    def reduce(v):
        v = np.asarray(v, dtype=np.float64)
        return (R @ (v / np.linalg.norm(v)) - center) / scale

    def feature(i, noise=0.0):
        v = np.zeros(RAW_DIM, dtype=np.float32)
        v[i] = 1
        v[(i + 1) % RAW_DIM] = noise
        return v

    g = GozBrain(64, cid)
    g.thumb_store = None
    for i in range(4):
        shown_strings(g.observe_image(reduce(feature(0, i * .03)), feature(0, i * .03), name="phone"), out)
        shown_strings(g.observe_image(reduce(feature(10, i * .03)), feature(10, i * .03), name="mug"), out)
        shown_strings(g.observe_image(reduce(feature(20, i * .03)), feature(20, i * .03)), out)
    for i in range(3):
        shown_strings(g.observe_image(reduce(feature(0, .1)), feature(0, .1), name="other phone"), out)
    for v in (feature(0), feature(0, .05), feature(10), feature(20), feature(30)):
        shown_strings(g.recognize_image(reduce(v), v), out)
    shown_strings(g.close_scene(), out)
    shown_strings(g.status(), out)
    for bad in (lambda: VisualMemory().learn(np.zeros(RAW_DIM), 1),
                lambda: g.observe_image(reduce(feature(0)), feature(0), name="x" * 41)):
        try:
            bad()
        except ValueError as e:
            out.add(str(e))
    out.update(["yalnızca localhost", "yabancı kaynak", "JSON bekleniyor", "istek çok büyük", "bozuk JSON",
                "nesne bekleniyor", "resim yok", "bulunamadı", "Her şey silindi; baştan başlıyoruz.",
                "iç hata: ValueError: 2048 sonlu görüntü özelliği bekleniyor"])
    return sorted(out)


class CatalogTests(unittest.TestCase):
    def test_every_entry_has_all_languages_and_the_same_placeholders(self):
        entries = catalog()
        self.assertGreater(len(entries), 100)
        dup = [t for t, n in Counter(e["tr"] for e in entries).items() if n > 1]
        self.assertEqual(dup, [], "duplicate Turkish templates")
        for e in entries:
            want = Counter(PLACEHOLDER.findall(e["tr"]))
            for lang in LANGS:
                self.assertIsInstance(e.get(lang), str, (e["tr"], lang))
                self.assertTrue(e[lang].strip(), (e["tr"], lang))
                self.assertEqual(Counter(PLACEHOLDER.findall(e[lang])), want, (e["tr"], lang, e[lang]))

    @unittest.skipUnless(NODE, "Node.js is needed to run i18n.js outside the browser")
    def test_server_messages_are_fully_translated(self):
        msgs = server_messages()
        self.assertGreater(len(msgs), 20)
        res = translate_all(msgs)
        self.assertEqual(res["tr"], msgs)                     # Turkish is shown unchanged
        left = [(s, t) for s, t in zip(msgs, res["en"]) if TURKISH_LETTERS.search(QUOTED.sub("", t))]
        self.assertEqual(left, [], "Turkish left after translating to English")
        names = {"red mug", "phone", "mug", "other phone"}            # names this test taught: shown as typed
        same = [s for s, t in zip(msgs, res["en"]) if s == t and s not in names
                and re.search(r"[a-zçğıöşü]{3,}", QUOTED.sub("", s))]
        self.assertEqual(same, [], "messages left untranslated")
        for lang in LANGS[1:]:
            for s, t in zip(msgs, res[lang]):                   # user names untouched (“nesne 3” is a server label)
                typed = [q for q in QUOTED.findall(s) if not re.fullmatch(r"“(nesne|kavram) \d+”", q)]
                self.assertEqual(typed, [q for q in QUOTED.findall(t) if q in typed], (lang, s, t))
                self.assertTrue(all(q in t for q in typed), (lang, s, t))

    @unittest.skipUnless(NODE, "Node.js is needed to run i18n.js outside the browser")
    def test_names_in_quotes_are_never_translated(self):
        res = translate_all(["Bunu tanıyorum: “Kamera açık”.", "“Bu ne?”"])
        for lang in LANGS:
            self.assertIn("“Kamera açık”", res[lang][0])
            self.assertEqual(res[lang][1], "“Bu ne?”")


if __name__ == "__main__":
    unittest.main()

@unittest.skipUnless(NODE, "Node.js required")
def test_new_messages_in_every_language():
    messages = [e["tr"] for e in catalog() if e["tr"].startswith((
        "Emin değilim. Birden", "geçici adayları", "Bu ad başka bir kavram", "Bağlı kavramlar",
        "2048 özellikli", "Örnek belleği ve", "Emin değilim. Öğrenilen"))]
    assert len(messages) == 8
    result = translate_all(messages)
    for lang in LANGS[1:]:
        assert all(t != src for src, t in zip(messages, result[lang]))
