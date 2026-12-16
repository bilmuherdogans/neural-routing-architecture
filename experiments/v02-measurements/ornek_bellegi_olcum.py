"""Ornek bellegi ACIK (gercek uygulamadaki birlesik duzenek) ile ayni telefon dizisi.
Canli bellege dokunmaz. Duzenekler:
  D) NRA 64 + ornek bellegi, her ogretimde ad verilmis ("cep telefonu")  -> kullanicinin yaptigi gibi
  E) NRA 64 + ornek bellegi, ad verilmemis (kendiliginden gruplama)
  F) NRA 2048 + ornek bellegi, ad verilmis
Her duzenekte ogretim sonrasi 24 ogretim goruntusu ve sorgu yeniden tanitilir; ton ve kaynak sayilir."""
import json, sys, time
from collections import Counter
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]; DEMO = ROOT / "apps" / "webcam-demo"
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(DEMO))
from goz_core import GozBrain  # noqa: E402

with np.load(DEMO / "test_data" / "phone_regression.npz") as d:
    raw, scenes = d["embeddings"], d["scenes"]
u = raw / np.maximum(np.linalg.norm(raw, axis=1, keepdims=True), 1e-12)
cal = np.load(DEMO / "goz_kalibrasyon_v1.npz", allow_pickle=False)
v64 = (u @ cal["R"].T - cal["center"]) / cal["scale"]
c = u[:-1].mean(0); s = np.maximum(u[:-1].std(0), 1e-6)
vB = (u - c) / s


def run(name, vecs, dim, label):
    b = GozBrain(dim, "x"); b.thumb_store = None
    teach, query = vecs[:-1], vecs[-1]
    during = []; t_obs = []; errors = 0
    for i, v in enumerate(teach):
        if b.scene_id != int(scenes[i]): b.close_scene()
        t0 = time.perf_counter()
        try:
            out = b.observe_image(v, raw[i], name=label)
            during.append((out["tone"], out.get("recognition_source", "nra")))
        except ValueError as e:
            errors += 1; during.append(("hata", str(e)[:40]))
        t_obs.append(time.perf_counter() - t0)
    b.close_scene()
    after = [(r["tone"], r.get("recognition_source", "nra")) for r in (b.recognize_image(v, raw[i]) for i, v in enumerate(teach))]
    q = b.recognize_image(query, raw[-1])
    objs = b.visual_memory.status()
    return dict(duzenek=name, dim=dim, ad=label or "(bos)",
                ogretim_sirasinda=dict(Counter(f"{t}/{src}" for t, src in during)),
                ogretim_sonrasi_known=sum(t == "known" for t, _ in after),
                ogretim_sonrasi=dict(Counter(f"{t}/{src}" for t, src in after)),
                sorgu=dict(ton=q["tone"], kaynak=q.get("recognition_source", "nra"), nesne=q.get("object_label"),
                           benzerlik=q.get("similarity")),
                nesneler=[{k: o.get(k) for k in ("id", "name", "samples", "encounters")} for o in objs],
                nra_kavram=len(b.status()["concepts"]), hata=errors,
                gozlem_ms=round(1000 * float(np.mean(t_obs)), 1))


res = [run("D: NRA 64 + ornek bellegi, adli", v64, 64, "cep telefonu"),
       run("E: NRA 64 + ornek bellegi, adsiz", v64, 64, ""),
       run("F: NRA 2048 + ornek bellegi, adli", vB, 2048, "cep telefonu")]
Path(sys.argv[1]).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
for r in res:
    print(r["duzenek"], "| sonrasi known", r["ogretim_sonrasi_known"], "/24", r["ogretim_sonrasi"],
          "| sorgu", r["sorgu"], "| nesneler", r["nesneler"], "| nra kavram", r["nra_kavram"], "| hata", r["hata"],
          "| sirasinda", r["ogretim_sirasinda"])
