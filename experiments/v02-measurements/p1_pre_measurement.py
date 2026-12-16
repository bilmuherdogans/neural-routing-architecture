"""P1 on olcumu: kavramin sakli orneklerine yakinlik, NRA'nin tanimasina DIS katman olarak eklenir.
nra/ paketine ve canli bellege dokunmaz. Kural (ayarlanmadi, tek secim):
  d(x,c)  = x'in c kavraminin sakli orneklerine en yakin 3 uzakliginin ortalamasi (64 boyut, Oklid)
  esik(c) = c'nin kendi ornekleri arasinda biri-disarida ayni olcunun EN BUYUGU
  kabul   = d(x,c) <= esik(c); birden cok kavram kabul ederse d/esik en kucuk olan
  Melez   = NRA "taniyorum" diyorsa NRA; demiyorsa ornek kurali.
P1+P2 (adli ogretim): ayni adla ogretilen gorunumler o adin ornek listesine girer (kavram dogmasini beklemez).
"""
import json, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]; DEMO = ROOT / "apps" / "webcam-demo"
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(DEMO))
from eye_core import GozBrain  # noqa: E402

S = Path(__file__).parent  # cok_nesne.npz bu klasorde
cal = np.load(DEMO / "eye_calibration_v1.npz", allow_pickle=False)
R, center, scale = (cal[k].astype(np.float64) for k in ("R", "center", "scale"))


def to64(emb):
    u = emb.astype(np.float64); u /= np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1e-12)
    return (u @ R.T - center) / scale


def knn3(x, X, skip=None):
    dist = np.linalg.norm(X - x, axis=1)
    if skip is not None: dist = np.delete(dist, skip)
    return float(np.sort(dist)[:3].mean())


class Stores:
    def __init__(self, groups):               # {kimlik: (n,64) dizi}
        self.g = {k: np.asarray(v) for k, v in groups.items() if len(v) >= 4}
        self.thr = {k: max(knn3(X[i], X, i) for i in range(len(X))) for k, X in self.g.items()}

    def match(self, x):
        best = None
        for k, X in self.g.items():
            r = knn3(x, X) / max(self.thr[k], 1e-9)
            if r <= 1.0 and (best is None or r < best[1]): best = (k, r)
        return best[0] if best else None


def concept_stores(b):
    st = b.system.state; res = st.schema.resolution
    return Stores({c.id: np.stack([it.xq * res for it in c.active_sample.items]) for c in st.concepts()
                   if len(c.active_sample.items)})


def nra_known(b, v):
    r = b.recognize(v); return r["reported"] if r["tone"] == "known" else None


out = {}

# ---------------- Telefon dizisi ----------------
with np.load(DEMO / "test_data" / "phone_regression.npz") as d:
    raw, scenes = d["embeddings"], d["scenes"]
v = to64(raw); teach, query = v[:-1], v[-1]
b = GozBrain(64, "x"); b.thumb_store = None; del b.visual_memory
for i, x in enumerate(teach):
    if b.scene_id != int(scenes[i]): b.close_scene()
    b.observe(x)
b.close_scene()
cs = concept_stores(b)
sc = lambda x: b._scale(x)
nra = [nra_known(b, x) for x in teach]
mel = [a or cs.match(sc(x)) for a, x in zip(nra, teach)]
named = Stores({"telefon": np.stack([sc(x) for x in teach])})
out["telefon"] = dict(
    nra=sum(a is not None for a in nra), nra_sorgu=nra_known(b, query) is not None,
    p1_melez=sum(a is not None for a in mel), p1_sorgu=(nra_known(b, query) or cs.match(sc(query))) is not None,
    p1p2_adli=sum(named.match(sc(x)) is not None for x in teach), p1p2_sorgu=named.match(sc(query)) is not None,
    not_="p1p2 ogretim sayisi kendi orneklerini icerir (iyimser); sorgu ayri tutulmustur")
print("telefon", out["telefon"], flush=True)

# ---------------- 48 nesne ----------------
d = np.load(S / "cok_nesne.npz", allow_pickle=False)
emb, obj, role = d["emb"], d["obj"], d["role"]; v = to64(emb)
ti, si, ni = (np.where(role == r)[0] for r in ("ogret", "sina", "yeni"))
rng = np.random.default_rng(5); scn = []
for o in sorted(set(obj[ti].tolist())):
    ids = ti[obj[ti] == o]; scn.append(list(ids[:3])); scn.append(list(ids[3:6]))
rng.shuffle(scn)
b = GozBrain(64, "x"); b.thumb_store = None; del b.visual_memory
for s in scn:
    b.close_scene()
    for i in s: b.observe(v[i])
b.close_scene()
cs = concept_stores(b)


def evaluate(answer):
    by = defaultdict(Counter)
    for i in ti:
        g = answer(i)
        if g is not None: by[g][int(obj[i])] += 1
    mp = {g: c.most_common(1)[0][0] for g, c in by.items()}
    n = len(si); ok = unk = 0
    for i in si:
        g = answer(i)
        if g is None: unk += 1
        elif mp.get(g) == int(obj[i]): ok += 1
    nov = sum(answer(i) is not None for i in ni) / len(ni)
    return dict(dogru=round(ok / n, 3), bilmiyorum=round(unk / n, 3), yanlis=round((n - ok - unk) / n, 3),
                yeni_yanlis_taniyorum=round(nov, 3))


f_nra = lambda i: nra_known(b, v[i])
f_p1 = lambda i: cs.match(b._scale(v[i]))
f_mel = lambda i: nra_known(b, v[i]) or cs.match(b._scale(v[i]))
named = Stores({int(o): np.stack([b._scale(v[i]) for i in ti[obj[ti] == o]]) for o in sorted(set(obj[ti].tolist()))})
f_named = lambda i: named.match(b._scale(v[i]))
out["cok_nesne"] = dict(kavram=len(b.status()["concepts"]),
                        nra=evaluate(f_nra), p1_yalniz_ornek=evaluate(f_p1), p1_melez=evaluate(f_mel),
                        p1p2_adli=evaluate(f_named))
for k, val in out["cok_nesne"].items(): print(k, val, flush=True)
(S / "p1_pre_measurement.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
