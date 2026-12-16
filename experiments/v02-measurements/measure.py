"""0.2 uzantılarının ölçüm düzeneği (örnek belleği YOK; yalnız NRA).

    python measure.py gelistirme            # telefon dizisi + cok_nesne.npz
    python measure.py sinama                # cok_nesne_sinama.npz (yalnızca final raporda, bir kez)

Her düzenek için: telefon (ilk tanıma, öğretim sonrası tanınan, ayrı sorgu), çok nesne adsız ve adlı
(kavram sayısı, sınama doğruluğu, yeni nesnede yanlış tanıma, nesne başına tek kavram oranı, süre).
Canlı belleğe dokunmaz.
"""
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DEMO = ROOT / "apps" / "webcam-demo"
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(DEMO))

from nra import Config  # noqa: E402
from nra.schema import EncounterRecord, FeatureSchema  # noqa: E402
from nra.system import System  # noqa: E402
from core import DEMO_IMPL, DEMO_PARAMS  # noqa: E402

GOZ_PARAMS = dict(DEMO_PARAMS, candidate_quota=64)

P4 = dict(cand_global_timeout=200, cand_quota_dynamic=True, entry_pool_quota=512, cluster_k_dynamic=True)
BG = dict(bg_lam0=50.0, bg_a0=50.0, bg_b0=50.0)     # P6: referans = kalibrasyon evreni (yaklasik N(0,1))
BG200 = dict(bg_lam0=200.0, bg_a0=100.0, bg_b0=100.0)
ARMS = {
    "0.1.0": {},
    "P4": dict(P4),
    "P4a": dict(P4, cluster_method="agglo"),
    "P4a+P3": dict(P4, cluster_method="agglo", provisional=True),
    "P4a+P6": dict(P4, cluster_method="agglo", bg_fixed=True, _impl=BG),
    "P4a+P3+P6": dict(P4, cluster_method="agglo", provisional=True, bg_fixed=True, _impl=BG),
    "P4a+P6g50": dict(P4, cluster_method="agglo", _impl=BG),
    "P4a+P6g200": dict(P4, cluster_method="agglo", _impl=BG200),
    "P4a+P3+P6g200": dict(P4, cluster_method="agglo", provisional=True, _impl=BG200),
    "P4a+P1": dict(P4, cluster_method="agglo", exemplar=True),
    "P4a+P3+P1": dict(P4, cluster_method="agglo", provisional=True, exemplar=True),
    "P4a+P3+P6g50": dict(P4, cluster_method="agglo", provisional=True, _impl=BG),
    "P4a+P3+P6g50+P1": dict(P4, cluster_method="agglo", provisional=True, _impl=BG, exemplar=True),
    "P4a+P3+P6g50+P1v": dict(P4, cluster_method="agglo", provisional=True, _impl=BG, exemplar=True, ex_veto=True),
    "P4a+P3+P6g50+P5a": dict(P4, cluster_method="agglo", provisional=True, _impl=BG, dim_weights=True),
    "P4a+P1v": dict(P4, cluster_method="agglo", exemplar=True, ex_veto=True),
    "P4a+P3+P6+P1": dict(P4, cluster_method="agglo", provisional=True, bg_fixed=True, _impl=BG, exemplar=True),
    "P4a+P3+P6+P1v": dict(P4, cluster_method="agglo", provisional=True, bg_fixed=True, _impl=BG, exemplar=True, ex_veto=True),
    "P4a+P3+P6+P5a": dict(P4, cluster_method="agglo", provisional=True, bg_fixed=True, _impl=BG, dim_weights=True),
}
FULL = "P4a+P3+P6+P1"


class Brain:
    """GozBrain'in ölçüm için yalın eşi: aynı parametreler, ad = "aynı şey" işareti."""

    def __init__(self, dim, ext, seed=1, params=None, impl=None):
        self.dim = dim
        self.schema = FeatureSchema.make(dim, 0)
        ext = dict(ext)
        impl = dict(impl or DEMO_IMPL, **ext.pop("_impl", {}))
        cfg = Config(seed=seed).with_params(**(params or GOZ_PARAMS)).with_impl(**impl).with_ext(**ext)
        self.system = System(self.schema, cfg)
        self.n = 1
        self.scene = None

    def _rec(self, v, scene, link=None):
        z = np.clip(np.asarray(v, dtype=np.float64), -15, 15)
        z = np.round(z / self.schema.resolution) * self.schema.resolution
        r = EncounterRecord(self.n, self.n, scene, 0.0, z, np.ones(self.dim, dtype=bool), same_as=link)
        return r

    def observe(self, v, scene, link=None):
        if self.scene is not None and scene != self.scene:
            self.system.close_scene(self.scene)
        self.scene = scene
        res, out = self.system.observe(self._rec(v, scene, link))
        self.n += 1
        return res, out

    def finish(self):
        if self.scene is not None:
            self.system.close_scene(self.scene)
            self.scene = None
        for _ in range(3):                 # akış bitti: bekleyen kararlar için üç pekiştirme (her kolda aynı)
            pool = self.system.state.entry.pool
            pool.new_since_cluster = max(pool.new_since_cluster, self.system.cfg.impl.cluster_min_new)
            self.system.consolidate()

    def ask(self, v):
        """(kalıcı kavram ya da None, geçici aday ya da None)"""
        obs = self.system.observation(self._rec(v, -1))
        res = self.system.recognize(obs, count_cost=False)
        known = res.reported if (res.status == "COMPLETED" and res.reported is not None) else None
        return known, getattr(res, "provisional", None), getattr(res, "via", "model")

    def answer(self, v, provisional=True):
        k, pv, _ = self.ask(v)
        return k if k is not None else (pv if provisional else None)

    def n_concepts(self):
        return self.system.n_concepts()


def to_dim(emb, R, center, scale):
    u = emb.astype(np.float64)
    u /= np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1e-12)
    return (u @ R.T - center) / scale


def load_cal(path=None):
    cal = np.load(path or (DEMO / "eye_calibration_v1.npz"), allow_pickle=False)
    return tuple(cal[k].astype(np.float64) for k in ("R", "center", "scale"))


def telefon(ext, cal, named):
    with np.load(DEMO / "test_data" / "phone_regression.npz") as d:
        raw, scenes = d["embeddings"], d["scenes"]
    v = to_dim(raw, *cal)
    b = Brain(v.shape[1], ext)
    first = None
    t = []
    for i in range(len(v) - 1):
        k, pv, _ = b.ask(v[i])
        if first is None and (k or pv):
            first = i + 1                      # bu öğretimden ÖNCE sorulduğunda tanındı
        t0 = time.perf_counter()
        b.observe(v[i], int(scenes[i]), "telefon" if named else None)
        t.append(time.perf_counter() - t0)
    b.finish()
    after = [b.ask(x) for x in v[:-1]]
    q = b.ask(v[-1])
    return dict(ilk_tanima_ogretim=first, sonrasi_kalici=sum(a[0] is not None for a in after),
                sonrasi_gecici_dahil=sum((a[0] or a[1]) is not None for a in after),
                sorgu="kalici" if q[0] else ("gecici" if q[1] else "taninmadi"), sorgu_via=q[2],
                kavram=b.n_concepts(), gozlem_ms=round(1000 * float(np.mean(t)), 1))


def cok_nesne(npz, ext, cal, named, seed=5):
    d = np.load(npz, allow_pickle=False)
    emb, obj, role = d["emb"], d["obj"], d["role"]
    v = to_dim(emb, *cal)
    ti, si, ni = (np.where(role == r)[0] for r in ("ogret", "sina", "yeni"))
    objects = sorted(set(obj[ti].tolist()))
    rng = np.random.default_rng(seed)
    scn = []
    for o in objects:
        ids = ti[obj[ti] == o]
        scn.append(list(ids[:3]))
        scn.append(list(ids[3:6]))
    rng.shuffle(scn)
    b = Brain(v.shape[1], ext)
    t = []
    for s, sc in enumerate(scn):
        for i in sc:
            t0 = time.perf_counter()
            b.observe(v[i], s, f"n{obj[i]}" if named else None)
            t.append(time.perf_counter() - t0)
    b.finish()
    by = defaultdict(Counter)
    for i in ti:
        g = b.answer(v[i])
        if g is not None:
            by[g][int(obj[i])] += 1
    mp = {g: c.most_common(1)[0][0] for g, c in by.items()}
    ok = unk = 0
    for i in si:
        g = b.answer(v[i])
        if g is None:
            unk += 1
        elif mp.get(g) == int(obj[i]):
            ok += 1
    n = len(si)
    nov = sum(b.answer(v[i]) is not None for i in ni) / len(ni)
    nov_perm = sum(b.answer(v[i], provisional=False) is not None for i in ni) / len(ni)
    # nesne başına tek kavram: nesnenin öğretim görünümleri tek bir gruba düşüyor ve o grup bu nesneye eşleniyor
    single = 0
    for o in objects:
        gs = {b.answer(v[i]) for i in ti[obj[ti] == o]} - {None}
        if len(gs) == 1 and mp.get(next(iter(gs))) == o:
            single += 1
    vias = Counter(b.ask(v[i])[2] for i in si)
    return dict(kavram=b.n_concepts(), aday=len(b.system.state.candidates), havuz=len(b.system.state.entry.pool),
                dogru=round(ok / n, 3), bilmiyorum=round(unk / n, 3), yanlis=round((n - ok - unk) / n, 3),
                yeni_yanlis=round(nov, 3), yeni_yanlis_kalici=round(nov_perm, 3),
                tek_kavram_orani=round(single / len(objects), 3), via=dict(vias),
                gozlem_ms=round(1000 * float(np.mean(t)), 1), gozlem_ms_max=round(1000 * float(np.max(t)), 1))


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "gelistirme"
    only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
    cal = load_cal()
    out = {}
    npz = HERE / ("cok_nesne.npz" if mode == "gelistirme" else "cok_nesne_sinama.npz")
    for name, ext in ARMS.items():
        if only and name not in only:
            continue
        r = {}
        for named in (False, True):
            e = dict(ext, links=True) if (named and name != "0.1.0") else ext
            tag = "adli" if named else "adsiz"
            if mode == "gelistirme" or True:
                r[f"telefon_{tag}"] = telefon(e, cal, named and name != "0.1.0")
            r[f"cok_{tag}"] = cok_nesne(npz, e, cal, named and name != "0.1.0")
        out[name] = r
        print("==", name)
        for k, val in r.items():
            print("  ", k, val, flush=True)
    (HERE / f"measure_{ {'gelistirme': 'development', 'sinama': 'test'}.get(mode, mode)}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
