"""Doğum önselinin ağırlığı (κ) canlı denemede neyi değiştiriyor?

Aynı dört sahte nesne, aynı sıra; yalnızca κ (ve istenirse n_aday) değişir. Ölçülen: kaç kavram
doğdu, her nesne tek bir kavrama mı bağlandı, tanıma doğruluğu ve hiç görülmemiş bir şeye verilen yanıt.

    python apps/webcam-demo/deneme_kappa.py
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core  # noqa: E402

OBJECTS = {
    "kırmızı kupa": [0.55, 0.22, 0.45, 0.40, 0.15, 0.85, 0.06, 0.02],
    "sarı muz": [0.42, 0.42, 0.70, 0.35, 1.30, 0.70, 0.04, 0.02],
    "mavi kalem": [0.20, 0.28, 0.35, 0.20, 2.00, 0.80, 0.05, 0.01],
    "yeşil elma": [0.30, 0.50, 0.55, 0.30, 0.05, 0.92, 0.03, 0.03],
}
NOISE = np.array([0.010, 0.010, 0.04, 0.03, 0.08, 0.03, 0.010, 0.006])
ODD = [0.33, 0.33, 0.9, 0.7, 0.4, 0.5, 0.2, 0.10]


def trial(kappa, n_candidate, n_scenes=30, seed=7):
    rng = np.random.default_rng(seed)
    core.DEMO_PARAMS.update(kappa=kappa, n_candidate=n_candidate)
    brain = core.DemoBrain(seed=1)
    order = list(OBJECTS)
    first_birth = None
    n = 0
    zones = {}
    for _ in range(n_scenes):
        for name in rng.choice(order, size=3, replace=False):
            raw = np.array(OBJECTS[name]) + rng.normal(0, 1, 8) * NOISE
            r = brain.observe(raw.tolist())
            n += 1
            zones[r.get("zone")] = zones.get(r.get("zone"), 0) + 1
            if r["events"] and first_birth is None:
                first_birth = n
        brain.close_scene()
    owners, ok, tot = {}, 0, 0
    for name in order:
        votes = {}
        for _ in range(40):
            raw = np.array(OBJECTS[name]) + rng.normal(0, 1, 8) * NOISE
            r = brain.recognize(raw.tolist())
            key = r["best"] if r["status"] == "COMPLETED" else None
            votes[key] = votes.get(key, 0) + 1
        best = max(votes, key=votes.get)
        owners[name] = best
        ok += votes[best] if best is not None else 0
        tot += 40
    distinct = len({v for v in owners.values() if v is not None})
    odd = brain.recognize(ODD)
    return {"kappa": kappa, "n_aday": n_candidate, "gosterim": n, "ilk_dogum": first_birth,
            "kavram": len(brain.status()["concepts"]), "nesnesi_olan": distinct,
            "tanima": round(ok / tot, 2), "bolgeler": zones,
            "gorulmemis": "tanımıyor" if odd["status"] != "COMPLETED" else "yanlışlıkla tanıdı"}


if __name__ == "__main__":
    for kappa, nc in ((4.0, 4), (1.0, 4), (0.25, 4), (0.05, 4), (0.05, 6), (0.02, 5), (4.0, 10)):
        print(trial(kappa, nc))
