"""Kamera olmadan uçtan uca deneme: dört "nesne" için sahte ham özellikler üretilir ve çekirdeğe
gösterilir. Amaç, deneme ayarlarıyla kavramların makul sayıda gösterimde doğduğunu, sonra doğru
tanındığını ve durumun diske yazılıp geri okunabildiğini görmek.

    python apps/webcam-demo/deneme_sahte_veri.py
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import FEATURES, DemoBrain  # noqa: E402

rng = np.random.default_rng(7)
# ham özellikler: kırmızı payı, yeşil payı, parlaklık, boyut, uzunluk, doluluk, doku, renk çeşitliliği
OBJECTS = {
    "kırmızı kupa": [0.55, 0.22, 0.45, 0.40, 0.15, 0.85, 0.06, 0.02],
    "sarı muz": [0.42, 0.42, 0.70, 0.35, 1.30, 0.70, 0.04, 0.02],
    "mavi kalem": [0.20, 0.28, 0.35, 0.20, 2.00, 0.80, 0.05, 0.01],
    "yeşil elma": [0.30, 0.50, 0.55, 0.30, 0.05, 0.92, 0.03, 0.03],
}
NOISE = np.array([0.010, 0.010, 0.04, 0.03, 0.08, 0.03, 0.010, 0.006])   # gösterimler arası oynama


def show(brain, name):
    raw = np.array(OBJECTS[name]) + rng.normal(0, 1, len(FEATURES)) * NOISE
    return brain.observe(raw.tolist())


brain = DemoBrain(seed=1)
order = list(OBJECTS)
first_seen_as = {}
born_at = {}
n = 0
for scene in range(30):
    picks = rng.choice(order, size=3, replace=False)
    for name in picks:
        r = show(brain, name)
        n += 1
        for ev in r["events"]:
            print(f"  [{n:3d}. gösterim] {ev}")
        if r["zone"] == "strong" and name not in first_seen_as:
            first_seen_as[name] = (n, r["owner"])
    brain.close_scene()
print(f"\n{n} gösterim, {brain.scene_id - 1} sahne; kavram sayısı: {len(brain.status()['concepts'])}")
for c in brain.status()["concepts"]:
    print("  ", c)

# adlandır: her nesnenin en sık sahibi olan kavrama adını ver
owners = {}
for name in order:
    votes = {}
    for _ in range(12):
        raw = np.array(OBJECTS[name]) + rng.normal(0, 1, len(FEATURES)) * NOISE
        r = brain.recognize(raw.tolist())
        votes[r["best"]] = votes.get(r["best"], 0) + 1
    best = max(votes, key=votes.get)
    owners[name] = best
    if best:
        brain.set_name(best, name)
print("\nnesne -> kavram:", owners)

ok = tot = 0
for name in order:
    for _ in range(25):
        raw = np.array(OBJECTS[name]) + rng.normal(0, 1, len(FEATURES)) * NOISE
        r = brain.recognize(raw.tolist())
        tot += 1
        ok += int(r["best"] == owners[name] and r["status"] == "COMPLETED")
print(f"tanıma: {ok}/{tot} doğru")
r = brain.recognize((np.array(OBJECTS['kırmızı kupa']) + rng.normal(0, 1, 8) * NOISE).tolist())
print("örnek yanıt:", r["message"])
odd = brain.recognize([0.33, 0.33, 0.9, 0.7, 0.4, 0.5, 0.2, 0.10])
print("hiç görülmemiş bir şey:", odd["message"])
if owners["kırmızı kupa"]:
    rec = brain.recall(owners["kırmızı kupa"])
    print("hatırlama:", {k: rec[k] for k in ("label", "mode", "associations", "total_encounters", "stored_episodes")})

path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_deneme_durum.pkl")
brain.save(path)
again = DemoBrain.load(path)
os.remove(path)
print("kaydet/yükle:", len(again.status()["concepts"]) == len(brain.status()["concepts"]), "| adlar:", again.names)
