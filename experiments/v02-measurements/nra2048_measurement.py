"""Yalniz NRA, 2048 boyut: kayitli telefon dizisi ile olcum.

Canli bellege (goz_durum.pkl) dokunmaz. Girdi: apps/webcam-demo/test_data/phone_regression.npz
(24 ogretim + 1 sorgu, 2048 ham ResNet sayisi, sahne numaralari).

Duzenekler:
  A) NRA 64   : mevcut kalibrasyon (eye_calibration_v1.npz), ornek bellegi yok   -> referans (beklenen 7/24)
  B) NRA 2048 : birim-uzunluk + ogretim kumesinin kendi merkez/olcegi (kendinden kalibre), ornek bellegi yok
  C) NRA 2048 : birim-uzunluk + merkez 0, tek sayilik global olcek (kalibrasyonsuz), ornek bellegi yok
Her duzenekte: ogretimden sonra 24 ogretim goruntusu ve sorgu yeniden tanitilir; "known" sayilir.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
DEMO = ROOT / "apps" / "webcam-demo"
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(DEMO))

from eye_core import GozBrain  # noqa: E402

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_suffix(".json")


def unit(rows):
    rows = np.asarray(rows, dtype=np.float64)
    return rows / np.maximum(np.linalg.norm(rows, axis=1, keepdims=True), 1e-12)


def replay(name, vecs, scenes, dim, calib_id):
    teach, query = vecs[:-1], vecs[-1]
    b = GozBrain(dim, calib_id)
    b.thumb_store = None
    del b.visual_memory                      # ornek bellegi yolu kapali
    t_obs = []
    teach_tone_during = []
    for i, v in enumerate(teach):
        if b.scene_id != int(scenes[i]):
            b.close_scene()
        t0 = time.perf_counter()
        out = b.observe(v)
        t_obs.append(time.perf_counter() - t0)
        teach_tone_during.append(out["tone"])
    b.close_scene()
    st = b.status()
    concepts = [c for c in st.get("concepts", [])]
    t0 = time.perf_counter()
    after = [b.recognize(v)["tone"] for v in teach]
    t_rec = (time.perf_counter() - t0) / len(teach)
    q = b.recognize(query)
    return dict(
        duzenek=name, dim=dim,
        ogretim_sirasinda_known=sum(t == "known" for t in teach_tone_during),
        ogretim_sonrasi_known=sum(t == "known" for t in after),
        ogretim_sonrasi_tonlar=after,
        sorgu_tonu=q["tone"], sorgu_best=q.get("best"), sorgu_status=q.get("status"),
        kavram_sayisi=len(concepts),
        kavramlar=[{k: c.get(k) for k in ("id", "encounters", "name") if k in c} for c in concepts][:10],
        gozlem_suresi_sn_ort=float(np.mean(t_obs)), gozlem_suresi_sn_max=float(np.max(t_obs)),
        tanima_suresi_sn_ort=float(t_rec),
    )


def main():
    with np.load(DEMO / "test_data" / "phone_regression.npz") as d:
        raw, scenes = d["embeddings"], d["scenes"]
    results = []

    # A) 64 boyut, mevcut kalibrasyon (torch yuklenmez; izdusum dogrudan dosyadan)
    cal = np.load(DEMO / "eye_calibration_v1.npz", allow_pickle=False)
    R, center, scale = cal["R"].astype(np.float64), cal["center"].astype(np.float64), cal["scale"].astype(np.float64)
    v64 = (unit(raw) @ R.T - center) / scale
    results.append(replay("A: NRA 64, mevcut kalibrasyon", v64, scenes, 64, str(cal["id"])))

    # B) 2048, ogretim kumesinden merkez/olcek (kendinden kalibre; sorgu satiri disarida)
    u = unit(raw)
    c = u[:-1].mean(axis=0)
    s = u[:-1].std(axis=0)
    s = np.where(s < 1e-6, 1e-6, s)
    vB = (u - c) / s
    results.append(replay("B: NRA 2048, ogretim kumesinden merkez/olcek", vB, scenes, 2048, "deney-2048-B"))

    # C) 2048, merkez 0, tek global olcek
    g = float(u[:-1].std())
    vC = u / g
    results.append(replay("C: NRA 2048, merkez 0, global olcek", vC, scenes, 2048, "deney-2048-C"))

    OUT.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    for r in results:
        print(f"{r['duzenek']}: ogretim sirasinda {r['ogretim_sirasinda_known']}/24, "
              f"sonrasinda {r['ogretim_sonrasi_known']}/24, sorgu={r['sorgu_tonu']}, "
              f"kavram={r['kavram_sayisi']}, gozlem {r['gozlem_suresi_sn_ort']*1000:.1f} ms (max {r['gozlem_suresi_sn_max']*1000:.0f}), "
              f"tanima {r['tanima_suresi_sn_ort']*1000:.1f} ms")


if __name__ == "__main__":
    main()
