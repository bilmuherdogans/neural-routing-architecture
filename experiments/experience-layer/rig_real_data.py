"""Deneyim katmanı, Göz düzeneğinin kendi kodundan (GozBrain) geçirilen gerçek veri kümesi karelerinde.

Kareler: CORe50 ve OpenLORIS, altı ortam × 40 nesne; nesne başına ortamda üç öğretim karesi ('3') ve üç soru
karesi ('q'). Gömmeler düzeneğin kendi gözüyle (ResNet-50, %60 orta kesme) önceden çıkarılmış kayıtlardır.
ESKİ KARELER: katmanın eşikleri bu öğretim karelerine bakılarak seçildi; bağımsız doğrulama değildir.

    python -I rig_real_data.py <core50|openloris> [--no-reject]

Ölçülen (NRA düzeyi): kavram sayısı, kendi kavramı olan nesne (kavrama yazılan öğretim karelerinin çoğunluğu o
nesne ve en az altı kare), soru karelerinde NRA'nın yanıtı (doğru / yanlış / sustu).
"""
import collections
import json
import os
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "apps" / "webcam-demo")]
from core import DemoBrain  # noqa: E402
from eye import CALIB  # noqa: E402
from eye_core import GozBrain  # noqa: E402

T = Path(tempfile.gettempdir())
SRC = {"core50": T / "nra-button-final-1812", "openloris": T / "nra-button-openloris-20261218"}
OUT3 = Path(os.environ.get("NRA_DATA", Path.home() / "nra-datasets")) / "diag" / "goz" / "out3"


def load(name):
    s = json.loads((SRC[name] / "sampling.json").read_text(encoding="utf8"))
    X = np.load(OUT3 / f"{name}_resnet_S60.npy", mmap_mode="r")
    return {tuple(int(v) for v in k.split("/")): (np.asarray(X[r["3"]], dtype=np.float32), np.asarray(X[r["q"]], dtype=np.float32))
            for k, r in s["table"].items()}


def run(tab, order, mode, seed=1):
    with np.load(CALIB) as c:
        R, center, scale, cid = c["R"], c["center"], c["scale"], str(c["id"])

    def reduce(v):
        v = np.asarray(v, dtype=np.float64)
        return (R @ (v / max(float(np.linalg.norm(v)), 1e-12)) - center) / scale

    envs = sorted({e for e, _ in tab})
    objs = sorted({o for _, o in tab})
    items = [(e, o) for e in envs for o in objs]
    if order == "mixed":
        items = [items[i] for i in np.random.default_rng(seed).permutation(len(items))]
    b = GozBrain(64, cid)
    b.thumb_store = None
    if mode != "off":
        b.enable_experience()
    truth, last, answers = {}, None, collections.Counter()
    for e, o in items:
        if mode != "off" and e != last:
            b.experience.new_session()                     # her ortam ayrı bir oturum (ayrı bir oturuş)
        last = e
        for f in tab[(e, o)][0]:
            try:                                           # düzeneğin örnek belleği iki nesneye yakın adsız kareyi reddeder
                obs = b.next_obs
                assert b.observe_image(reduce(f), f)["ok"]
                truth[obs] = o
            except ValueError as err:
                answers["rejected_full" if "dolu" in str(err) else "rejected_frames"] += 1
        b.close_scene()
        if mode == "oracle":                               # kusursuz kullanıcı: her soruya doğru yanıt
            for q in b.experience.open_questions():
                if q["obs"] in truth and q["target_obs"] in truth:
                    yes = truth[q["obs"]] == truth[q["target_obs"]]
                    b.experience_answer(q["id"], yes)
                    answers["yes" if yes else "no"] += 1
    st = b.system.state
    aud, per = st.audit, {}
    for i in range(aud.n):
        c = st.ids.resolve(aud.assign[i]) if aud.assign[i] in st.ids.status else aud.assign[i]
        if c in st.nodes and c != st.entry.id and int(aud.obs[i]) in truth:
            per.setdefault(c, []).append(truth[int(aud.obs[i])])
    major = {c: collections.Counter(g).most_common(1)[0] for c, g in per.items()}
    owned = {o for c, (o, n) in major.items() if len(per[c]) >= 6 and 2 * n > len(per[c])}
    res = collections.Counter()
    for (e, o), (_, qs) in sorted(tab.items()):
        for f in qs:
            out = DemoBrain.recognize(b, reduce(f).tolist())
            rep = out.get("reported")
            rep = st.ids.resolve(rep) if rep in st.ids.status else rep
            res["silent" if rep is None or rep not in major else ("right" if major[rep][0] == o else "wrong")] += 1
            res["right_learned"] += int(rep in major and major[rep][0] == o and len(per[rep]) >= 6)
    exp = b.experience_status() or {}
    n = res["right"] + res["wrong"] + res["silent"]
    adv = {}
    if mode != "off":                                      # Gelişmiş NRA'nın kendi kimlikleri üzerinden: öğrenilen nesne ve yanıt
        L = b.experience
        imaj, isize = {}, {}
        for i in L.ids.values():
            g = [truth[o] for r in i.traces.values() for o in r.obs_ids if o in truth]
            if g:
                imaj[i.id], isize[i.id] = collections.Counter(g).most_common(1)[0], len(g)
        iowned = {o for k, (o, c) in imaj.items() if isize[k] >= 6 and 2 * c > isize[k]}
        r2 = collections.Counter()
        for (e, o), (_, qs) in sorted(tab.items()):
            for f in qs:
                k = L.recognize(np.asarray(f, dtype=np.float64)).get("identity")
                r2["silent" if k is None or k not in imaj else ("right" if imaj[k][0] == o else "wrong")] += 1
                r2["right_learned"] += int(k in imaj and imaj[k][0] == o and isize[k] >= 6)
        adv = {"adv_owned_objects": len(iowned), "adv_q_right_learned%": round(100 * r2["right_learned"] / n, 1), "adv_q_right%": round(100 * r2["right"] / n, 1),
               "adv_q_wrong%": round(100 * r2["wrong"] / n, 1), "adv_q_silent%": round(100 * r2["silent"] / n, 1),
               "adv_identities": len(L.ids)}
    out = {"order": order, "layer": mode, "concepts": st.n_concepts(), "owned_objects": len(owned),
                      "of": len(objs), "q_right%": round(100 * res["right"] / n, 1), "q_right_learned%": round(100 * res["right_learned"] / n, 1), "q_wrong%": round(100 * res["wrong"] / n, 1),
                      "q_silent%": round(100 * res["silent"] / n, 1), "taught_frames": len(truth), "answers": dict(answers),
                      "layer_links": b.experience.counters.get("link", 0) if exp else None,
                      "pool": len(st.entry.pool.items), **adv}
    print(json.dumps(out, ensure_ascii=False), flush=True)
    return out


if __name__ == "__main__":
    tab = load(sys.argv[1])
    if "--no-reject" in sys.argv:                          # örnek belleğinin reddi kapalı: her kare NRA'ya ve katmana ulaşır
        from visual_memory import VisualMemory
        VisualMemory.MARGIN = -1.0                         # yakın iki nesne arasında en yakına yazar
        VisualMemory.MAX_OBJECTS = 10 ** 6
        print("no-reject", flush=True)
    for order in ("blocked", "mixed"):
        for mode in ("off", "auto", "oracle"):
            run(tab, order, mode)
