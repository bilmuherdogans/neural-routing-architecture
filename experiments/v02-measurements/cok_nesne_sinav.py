"""Cok nesneli sinav: ornek bellegi (adsiz / adli), yalniz NRA (64), birlesik duzenek (adsiz).

Akis: 48 nesne x 6 ogretim gorunumu; her nesne 2 sahnede 3'er gorunum; sahneler rastgele sirada.
Olcumler:
  1) Adsiz ogretimde gruplama: ogretim gorunumu -> grup; grup -> gercek nesne (cogunluk eslemesi, karsilastirma
     protokolundeki kural). Sinama gorunumlerinde dogruluk; "bilmiyorum" orani; grup sayisi.
  2) Kullaniciya donen hatalar (ornek bellegi: "iki nesne birbirine yakin", "bellek dolu").
  3) Yeni nesneler (12 x 3 gorunum): yanlis "taniyorum" orani.
  4) Cagrisim (yalniz NRA'da var): 4 nesne cifti birlikte gosterilir; NRA'nin hatirlama cagrisi esi buluyor mu.
Canli bellege dokunmaz.
"""
import json, sys, time
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]; DEMO = ROOT / "apps" / "webcam-demo"
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(DEMO))
from goz_core import GozBrain  # noqa: E402
from visual_memory import VisualMemory  # noqa: E402

NPZ, OUT = Path(sys.argv[1]), Path(sys.argv[2])
d = np.load(NPZ, allow_pickle=False)
emb, obj, role, view = d["emb"], d["obj"], d["role"], d["view"]
cal = np.load(DEMO / "goz_kalibrasyon_v1.npz", allow_pickle=False)
R, center, scale = cal["R"].astype(np.float64), cal["center"].astype(np.float64), cal["scale"].astype(np.float64)
u = emb.astype(np.float64); u /= np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1e-12)
v64 = (u @ R.T - center) / scale
rng = np.random.default_rng(5)

teach_idx = np.where(role == "ogret")[0]; test_idx = np.where(role == "sina")[0]; novel_idx = np.where(role == "yeni")[0]
objects = sorted(set(obj[teach_idx].tolist()))
# sahneler: her nesne icin 2 sahne x 3 gorunum
scenes = []
for o in objects:
    ids = teach_idx[obj[teach_idx] == o]
    scenes.append(list(ids[:3])); scenes.append(list(ids[3:6]))
rng.shuffle(scenes)
stream = [(i, s) for s, sc in enumerate(scenes) for i in sc]
print("ogretim", len(stream), "sahne", len(scenes), "sinama", len(test_idx), "yeni", len(novel_idx),
      "| 64-boyut klip disi oran", float((np.abs(v64[teach_idx]) > 15).mean()), "| deger araligi", float(np.abs(v64[teach_idx]).max()))


def majority_map(assign):
    """assign: liste (grup, gercek). grup -> cogunluk gercek nesne."""
    by = defaultdict(Counter)
    for g, t in assign:
        if g is not None: by[g][t] += 1
    return {g: c.most_common(1)[0][0] for g, c in by.items()}


def score(mapping, answers):
    """answers: liste (grup veya None, gercek). -> dogru orani, bilinmeyen orani, yanlis orani"""
    n = len(answers); dogru = yok = 0
    for g, t in answers:
        if g is None or g not in mapping: yok += 1
        elif mapping[g] == t: dogru += 1
    return dict(dogru=round(dogru / n, 3), bilmiyorum=round(yok / n, 3), yanlis=round((n - dogru - yok) / n, 3))


results = {}

# ---------- 1. Ornek bellegi, adsiz ve adli ----------
for label_mode in ("adsiz", "adli"):
    vm = VisualMemory(); assign = []; errs = Counter(); t0 = time.perf_counter()
    for i, s in stream:
        name = f"nesne{obj[i]}" if label_mode == "adli" else ""
        try:
            g = vm.learn(emb[i], int(i), name); assign.append((g, int(obj[i])))
        except ValueError as e:
            errs[str(e)[:28]] += 1; assign.append((None, int(obj[i])))
    t_teach = (time.perf_counter() - t0) / len(stream)
    mapping = majority_map(assign)
    def ans(i):
        m = vm.match(emb[i]); return (m["object"] if m["tone"] == "known" else None)
    def ans_lenient(i):
        m = vm.match(emb[i]); return m["object"]
    t0 = time.perf_counter(); test_ans = [(ans(i), int(obj[i])) for i in test_idx]; t_rec = (time.perf_counter() - t0) / len(test_idx)
    test_len = [(ans_lenient(i), int(obj[i])) for i in test_idx]
    novel_tones = Counter(vm.match(emb[i])["tone"] for i in novel_idx)
    results[f"ornek_bellegi_{label_mode}"] = dict(
        grup_sayisi=len(vm.objects), ogretim_grupsuz=sum(g is None for g, _ in assign),
        kullaniciya_donen_hata=dict(errs),
        sinama_known=score(mapping, test_ans), sinama_best=score(mapping, test_len),
        yeni_nesne_tonlari=dict(novel_tones), yeni_yanlis_taniyorum=round(novel_tones["known"] / len(novel_idx), 3),
        ogretim_ms=round(1000 * t_teach, 2), tanima_ms=round(1000 * t_rec, 2))
    print(label_mode, results[f"ornek_bellegi_{label_mode}"], flush=True)

# ---------- 2. Yalniz NRA 64 ----------
b = GozBrain(64, str(cal["id"])); b.thumb_store = None; del b.visual_memory
assign = []; t0 = time.perf_counter(); cur = -1
for i, s in stream:
    if s != cur: b.close_scene(); cur = s
    b.observe(v64[i])
b.close_scene(); t_teach = (time.perf_counter() - t0) / len(stream)
def nra_ans(i, strict=True):
    r = b.recognize(v64[i])
    return (r["reported"] if r["tone"] == "known" else None) if strict else r.get("best")
assign = [(nra_ans(i), int(obj[i])) for i, _ in stream]
assign_best = [(nra_ans(i, False), int(obj[i])) for i, _ in stream]
mapping, mapping_best = majority_map(assign), majority_map(assign_best)
t0 = time.perf_counter(); test_ans = [(nra_ans(i), int(obj[i])) for i in test_idx]; t_rec = (time.perf_counter() - t0) / len(test_idx)
test_len = [(nra_ans(i, False), int(obj[i])) for i in test_idx]
novel_tones = Counter(b.recognize(v64[i])["tone"] for i in novel_idx)
st = b.status()
results["nra_64"] = dict(
    kavram_sayisi=len(st["concepts"]), aday=len(st["candidates"]), havuz=st["pool"],
    ogretim_kavramsiz=sum(g is None for g, _ in assign),
    sinama_known=score(mapping, test_ans), sinama_best=score(mapping_best, test_len),
    yeni_nesne_tonlari=dict(novel_tones), yeni_yanlis_taniyorum=round(novel_tones["known"] / len(novel_idx), 3),
    ogretim_ms=round(1000 * t_teach, 2), tanima_ms=round(1000 * t_rec, 2),
    kavram_buyuklukleri=sorted([c["own"] for c in st["concepts"]], reverse=True))
print("nra_64", results["nra_64"], flush=True)

# ---------- 4. Cagrisim (NRA): 4 cift, 3'er ortak sahne, ogretim gorunumleri yeniden kullanilir ----------
# ciftler: kavrami dogmus nesnelerden sec
concept_of = {}
for (g, t) in assign:
    if g is not None: concept_of.setdefault(t, Counter())[g] += 1
born = [t for t in objects if t in concept_of]
pairs = []
for k in range(0, min(8, len(born) - len(born) % 2), 2):
    pairs.append((born[k], born[k + 1]))
assoc = []
for a, bb in pairs:
    ia = teach_idx[obj[teach_idx] == a]; ib = teach_idx[obj[teach_idx] == bb]
    for rep in range(3):
        b.close_scene(); b.observe(v64[ia[rep]]); b.observe(v64[ib[rep]])
    b.close_scene()
    ca, cb = concept_of[a].most_common(1)[0][0], concept_of[bb].most_common(1)[0][0]
    rec = b.recall(ca)
    hits = [h["concept"] for h in rec.get("associations", [])]
    assoc.append(dict(cift=(int(a), int(bb)), kavramlar=(ca, cb), es_bulundu=cb in hits, ilk_hit=hits[:3],
                      olay_sayisi=rec.get("stored_episodes")))
results["cagrisim_nra"] = dict(cift_sayisi=len(pairs), es_bulunan=sum(x["es_bulundu"] for x in assoc), ayrinti=assoc,
                               ornek_bellegi="bu soruyu soramaz (cagrisim/olay kaydi yok)")
print("cagrisim", results["cagrisim_nra"]["cift_sayisi"], results["cagrisim_nra"]["es_bulunan"], flush=True)

# ---------- 3. Birlesik duzenek (gercek uygulama), adsiz ----------
g = GozBrain(64, str(cal["id"])); g.thumb_store = None
assign = []; errs = Counter(); cur = -1; t0 = time.perf_counter()
for i, s in stream:
    if s != cur: g.close_scene(); cur = s
    try:
        out = g.observe_image(v64[i], emb[i], name="")
        assign.append((out.get("learned_object"), int(obj[i])))
    except ValueError as e:
        errs[str(e)[:28]] += 1; assign.append((None, int(obj[i])))
g.close_scene(); t_teach = (time.perf_counter() - t0) / len(stream)
mapping = majority_map(assign)
def comb_ans(i):
    r = g.recognize_image(v64[i], emb[i]); return (r["reported"] if r["tone"] == "known" else None, r.get("recognition_source", "nra"))
test_raw = [comb_ans(i) for i in test_idx]
test_ans = [(a, int(obj[i])) for (a, _), i in zip(test_raw, test_idx)]
novel_raw = [g.recognize_image(v64[i], emb[i]) for i in novel_idx]
novel_tones = Counter(r["tone"] for r in novel_raw)
results["birlesik_adsiz"] = dict(
    grup_sayisi=len(g.visual_memory.objects), nra_kavram=len(g.status()["concepts"]),
    ogretim_grupsuz=sum(a is None for a, _ in assign), kullaniciya_donen_hata=dict(errs),
    sinama_known=score(mapping, test_ans), cevap_kaynagi=dict(Counter(src for _, src in test_raw)),
    yeni_nesne_tonlari=dict(novel_tones), yeni_yanlis_taniyorum=round(novel_tones["known"] / len(novel_idx), 3),
    ogretim_ms=round(1000 * t_teach, 2))
print("birlesik", results["birlesik_adsiz"], flush=True)

OUT.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
print("yazildi", OUT)
