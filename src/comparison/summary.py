"""Dosya özetleri (PROTOKOL 8.4, 8.5): ``nra/`` ve ``src/comparison/`` kaynaklarının SHA-256'sı.

    python -m comparison.summary <çıktı.json>
"""
import hashlib
import json
import os
import sys
import time

from . import KOK


def klasor_ozeti(klasor: str, uzanti: str = ".py", haric=("_vendor", "__pycache__")) -> dict:
    out = {}
    for dp, dn, fn in os.walk(os.path.join(KOK, klasor)):
        dn[:] = [d for d in dn if d not in haric]
        for f in sorted(fn):
            if f.endswith(uzanti):
                p = os.path.join(dp, f)
                with open(p, "rb") as fh:
                    out[os.path.relpath(p, KOK).replace("\\", "/")] = hashlib.sha256(fh.read()).hexdigest()
    return dict(sorted(out.items()))


def toplu(d: dict) -> str:
    return hashlib.sha256(json.dumps(d, sort_keys=True).encode()).hexdigest()


def ozet() -> dict:
    nra = klasor_ozeti("src/nra")
    kars = klasor_ozeti("src/comparison")
    return {"zaman": time.strftime("%Y-%m-%d %H:%M:%S"), "nra_toplu": toplu(nra), "karsilastirma_toplu": toplu(kars),
            "nra": nra, "karsilastirma": kars}


if __name__ == "__main__":
    o = ozet()
    os.makedirs(os.path.dirname(os.path.abspath(sys.argv[1])), exist_ok=True)
    with open(sys.argv[1], "w", encoding="utf-8") as f:
        json.dump(o, f, indent=1)
    print(o["zaman"], "nra:", o["nra_toplu"][:16], "karsilastirma:", o["karsilastirma_toplu"][:16])
