"""Büyük test: Gelişmiş NRA, yayın deposundaki kıyas düzeneğinin (benchmarks/run.py) protokollerinde.

    python -I big_test.py core50:NC:0 --per-showing 10
    python -I big_test.py core50:NI:0 --per-showing 10
    python -I big_test.py openloris:iros --per-showing 10

Protokol, kareler, sıra, sınama kümesi ve puanlama yayın deposunun düzeneğinden değişmeden gelir (oradaki
hiçbir dosya değişmez); klasik yöntemlerin (ncm, slda, knn, naive, naive-stream, offline) sayıları o düzeneğin
kayıtlı sonuçlarıdır. Bu betik düzeneğe tek bir öğrenici ekler:

  gelismis        Gelişmiş NRA'nın kendi yanıtı (emin değilse susar)
  gelismis-best   Gelişmiş NRA'nın en yakın bulduğu nesne (zorunlu seçim)
  gelismis-nra    aynı eğitimden sonra alttaki eski tanıma yolunun yanıtı (başvuru)

Eğitim Göz düzeneğinin kendi kodundan geçer (GozBrain, adlar öğretimde verilir, sahne üç öğretimde kapanır).
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BENCH = ROOT / "benchmarks"
MINE = [str(ROOT / "src"), str(ROOT / "apps" / "webcam-demo")]

sys.path.insert(0, str(BENCH))
import run as bench_run  # noqa: E402   (yayın deposunun yollarını da ekler)
import methods as bench_methods  # noqa: E402

for name in [m for m in sys.modules if m == "nra" or m.startswith("nra.") or m in ("eye_core", "core", "visual_memory", "eye")]:
    del sys.modules[name]                                  # bu deponun (deneyim katmanlı) sürümü yüklensin
sys.path[:0] = MINE


class Gelismis:
    name = "gelismis"
    answers = ("gelismis", "gelismis-best", "gelismis-nra")

    def __init__(self, n_classes, scene_limit=3):
        from eye import CALIB
        from eye_core import GozBrain
        import nra.experience  # noqa: F401
        cal = np.load(CALIB, allow_pickle=False)
        self.R, self.center, self.scale = cal["R"], cal["center"], cal["scale"]
        self.b = GozBrain(64, str(cal["id"]))
        self.b.thumb_store = None
        if n_classes > self.b.visual_memory.MAX_OBJECTS:
            self.b.visual_memory.MAX_OBJECTS = n_classes
        self.on = self.name == "gelismis"
        if self.on:
            assert self.b.enable_experience()
        else:
            self.answers = ("gelismemis-nra",)
        self.scene_limit = scene_limit

    def _reduce(self, e):
        v = e.astype(np.float64) / max(float(np.linalg.norm(e)), 1e-12)
        return (self.R @ v - self.center) / self.scale

    def learn(self, x, y):
        for e, c in zip(x, y):
            out = self.b.observe_image(self._reduce(e), e, name=f"c{int(c)}")
            if not out["ok"]:
                raise RuntimeError(out.get("message"))
            if self.b.in_scene >= self.scene_limit:
                self.b.close_scene()

    @staticmethod
    def _label(name):
        return int(name[1:]) if name and name.startswith("c") and name[1:].isdigit() else -1

    def predict_all(self, x):
        from core import DemoBrain
        from nra.experience.trace import unit
        b, L = self.b, getattr(self.b, "experience", None)
        res = {k: np.full(len(x), -1, dtype=np.int64) for k in self.answers}
        old = "gelismis-nra" if self.on else "gelismemis-nra"
        for i, e in enumerate(x):
            if self.on:
                v = np.asarray(e, dtype=np.float64)
                r = L.recognize(v)
                if r.get("identity") is not None:
                    res["gelismis"][i] = self._label(r.get("name"))
                ranked = L._rank(unit(v))
                if ranked:
                    res["gelismis-best"][i] = self._label(L.ids[ranked[0][1]].name)
            out = DemoBrain.recognize(b, self._reduce(e).tolist())
            nra = b._nra_answer(out)
            if nra["tone"] == "known":
                res[old][i] = self._label(nra["name"])
        return res

    def cost(self):
        L = getattr(self.b, "experience", None)
        if L is None:
            return {"concepts": self.b.system.n_concepts()}
        return {"identities": len(L.ids), "traces": sum(len(i.traces) for i in L.ids.values()),
                "exemplars": sum(len(i.exemplars) for i in L.ids.values()),
                "concepts": self.b.system.n_concepts(), "counters": dict(L.counters)}


class Gelismemis(Gelismis):
    """Aynı kod, deneyim katmanı kapalı: bu deponun çekirdeğiyle Gelişmemiş NRA (kıyas tabanı)."""
    name = "gelismemis"


if __name__ == "__main__":
    bench_run.ALL["gelismis"] = Gelismis
    bench_run.ALL["gelismemis"] = Gelismemis
    proto = sys.argv[1]
    k = sys.argv[sys.argv.index("--per-showing") + 1] if "--per-showing" in sys.argv else "0"
    out = HERE / "results" / f"big_{proto.replace(':', '_')}_gelismis_k{k}.json"
    sys.argv = ["run.py", proto, "--methods", "gelismis,gelismemis", "--per-showing", k, "--out", str(out)]
    bench_run.main()
