"""Gerçek uygulamanın birleşik cevabı (örnek belleği + NRA), adlı öğretim.

    python measure_demo.py cok_nesne.npz            # geliştirme
    python measure_demo.py cok_nesne_sinama.npz     # final

İki kol: 0.1.0 ayarı (v02=False) ve 0.2 ayarı. Ölçülen: sınama görünümlerinde "tanıyorum" + doğru ad,
"emin değilim", yanlış ad; hiç öğretilmemiş nesnelerde yanlış "tanıyorum"; NRA'nın kendi cevabının doğruluğu.
"""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))
sys.path.insert(0, str(HERE.parents[1] / "apps" / "webcam-demo"))

from eye_core import GozBrain  # noqa: E402
from measure import load_cal, to_dim  # noqa: E402

npz = HERE / sys.argv[1]
d = np.load(npz, allow_pickle=False)
emb, obj, role = d["emb"], d["obj"], d["role"]
v = to_dim(emb, *load_cal())
ti, si, ni = (np.where(role == r)[0] for r in ("ogret", "sina", "yeni"))
rng = np.random.default_rng(5)
scn = []
for o in sorted(set(obj[ti].tolist())):
    ids = ti[obj[ti] == o]
    scn.append(list(ids[:3]))
    scn.append(list(ids[3:6]))
rng.shuffle(scn)
out = {}
for arm, v02, AGREE in (("0.1.0", False, False), ("0.2 (uzlasma kapali)", True, False), ("0.2 (uzlasma acik)", True, True)):
    b = GozBrain(64, "x", v02=v02)
    b.thumb_store = None
    b.agreement_upgrade = AGREE and v02
    errs = 0
    for sc in scn:
        b.close_scene()
        for i in sc:
            try:
                b.observe_image(v[i], emb[i], name=f"nesne {obj[i]}")
            except ValueError:
                errs += 1
    b.close_scene()
    res = Counter()
    nra = Counter()
    src = Counter()
    for i in si:
        r = b.recognize_image(v[i], emb[i])
        want = f"nesne {obj[i]}"
        got = (r.get("object_label") or "").strip("“”") if r.get("recognition_source") == "visual" else r["nra"]["name"]
        if r["tone"] == "known":
            res["dogru" if got == want else "yanlis"] += 1
            src[r.get("agreement", "nra")] += 1
        else:
            res[r["tone"]] += 1
        n = r["nra"]
        nra["dogru" if (n["tone"] == "known" and n["name"] == want) else ("yanlis" if n["tone"] == "known" else n["tone"])] += 1
    nov = Counter(b.recognize_image(v[i], emb[i])["tone"] for i in ni)
    n = len(si)
    out[arm] = dict(tanidi_dogru=round(res["dogru"] / n, 3), tanidi_yanlis=round(res["yanlis"] / n, 3),
                    emin_degil=round(res["unsure"] / n, 3), tanimadi=round(res["unknown"] / n, 3),
                    taniyorum_kaynagi=dict(src), yeni_yanlis_taniyorum=round(nov["known"] / len(ni), 3),
                    nra_tek_basina_dogru=round(nra["dogru"] / n, 3), nra_tek_basina_yanlis=round(nra["yanlis"] / n, 3),
                    nra_kavram=b.system.n_concepts(), ogretim_hatasi=errs)
    print(arm, out[arm], flush=True)
(HERE / f"measure_demo_{npz.stem.replace('cok_nesne', 'multi_object').replace('_sinama', '_test')}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
