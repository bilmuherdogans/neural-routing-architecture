"""Ek olcum: 24 ogretim iki kez oynatilir (ikinci tur ayni goruntuler, yeni sahne numaralari).
Amaci, 2048 boyutta aday dogduktan sonra kabul edilip edilmedigini gormek. Ikinci tur gercek yeni veri DEGILDIR."""
import json, sys, time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]; DEMO = ROOT / "apps" / "webcam-demo"
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(DEMO))
from eye_core import GozBrain  # noqa: E402

with np.load(DEMO / "test_data" / "phone_regression.npz") as d:
    raw, scenes = d["embeddings"], d["scenes"]
u = raw / np.maximum(np.linalg.norm(raw, axis=1, keepdims=True), 1e-12)
cal = np.load(DEMO / "eye_calibration_v1.npz", allow_pickle=False)
v64 = (u @ cal["R"].T - cal["center"]) / cal["scale"]
c = u[:-1].mean(0); s = np.maximum(u[:-1].std(0), 1e-6)
vB = (u - c) / s

res = []
for name, vecs, dim in (("A: NRA 64", v64, 64), ("B: NRA 2048", vB, 2048)):
    b = GozBrain(dim, "x"); b.thumb_store = None; del b.visual_memory
    teach, query = vecs[:-1], vecs[-1]
    born_at = None; n = 0
    per_pass = []
    for tur in (1, 2):
        for i, v in enumerate(teach):
            sc = int(scenes[i]) + (0 if tur == 1 else 100)
            if b.scene_id != sc: b.close_scene()
            b.observe(v); n += 1
            if born_at is None and b.status()["concepts"]:
                born_at = n
        b.close_scene()
        after = [b.recognize(v)["tone"] for v in teach]
        q = b.recognize(query)
        per_pass.append(dict(tur=tur, ogretim_sonrasi_known=sum(t == "known" for t in after),
                             sorgu=q["tone"], kavram=len(b.status()["concepts"])))
    r = dict(duzenek=name, dim=dim, kavram_dogdugu_gozlem=born_at, turlar=per_pass,
             kavramlar=[{k: cc[k] for k in ("id", "encounters", "own")} for cc in b.status()["concepts"]])
    res.append(r)
    print(name, "| kavram dogdugu gozlem:", born_at, "|", per_pass, "|", r["kavramlar"])
Path(sys.argv[1]).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
