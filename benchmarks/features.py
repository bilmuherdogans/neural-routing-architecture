"""Frozen ResNet-50 features, computed exactly as the Eye page does (same weights, same 224x224 bilinear resize,
same ImageNet normalisation), once per image, and cached under ``NRA_DATA/features``.

    python benchmarks/features.py core50:NI:0 core50:NC:0
    python benchmarks/features.py openloris:iros

Resumable: stop it at any time and run the same command again.
"""
from __future__ import annotations

import io
import json
import sys
import threading
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "apps" / "webcam-demo"))
from datasets import DATA, load  # noqa: E402

SIZE = 224
_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
_STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)


def key_of(protocol_name: str, source: str) -> str:
    return protocol_name.split("-")[0].lower() + "-" + source


class Store:
    """Cached 2048-number features of one image zip."""

    def __init__(self, key: str):
        self.dir = DATA / "features" / key
        self.members = (self.dir / "members.txt").read_text(encoding="utf-8").split("\n")
        self.row = {m: i for i, m in enumerate(self.members)}
        self.done = json.loads((self.dir / "progress.json").read_text())["done"]
        self.arr = np.load(self.dir / "features.npy", mmap_mode="r")

    def get(self, members) -> np.ndarray:
        idx = np.fromiter((self.row[m] for m in members), dtype=np.int64, count=len(members))
        if len(idx) and idx.max() >= self.done:
            raise RuntimeError(f"features for {self.dir.name} are not finished ({self.done}/{len(self.members)})")
        return np.asarray(self.arr[idx], dtype=np.float32)


def features(protocol, items) -> np.ndarray:
    """(N, 2048) float32 for ``items`` of ``protocol`` (in order)."""
    stores, out = {}, np.empty((len(items), 2048), dtype=np.float32)
    by = {}
    for i, (src, member, _) in enumerate(items):
        by.setdefault(src, []).append((i, member))
    for src, rows in by.items():
        k = key_of(protocol.name, src)
        st = stores.setdefault(k, Store(k))
        out[[i for i, _ in rows]] = st.get([m for _, m in rows])
    return out


def _decoder(zips, crops):
    local = threading.local()

    def read(item):
        src, member, _ = item
        if not hasattr(local, "z"):
            local.z = {k: zipfile.ZipFile(p) for k, p in zips.items()}
        from PIL import Image
        im = Image.open(io.BytesIO(local.z[src].read(member))).convert("RGB")
        if member in crops:                       # Stream-51: box enlarged by 10 % around its centre
            r, l, b, t = crops[member]
            cw, ch = r - l, b - t
            cx, cy = int(l + cw / 2), int(t + ch / 2)
            im = im.crop((max(int(cx - cw * 1.1 / 2), 0), max(int(cy - ch * 1.1 / 2), 0),
                          min(int(cx + cw * 1.1 / 2), im.size[0]), min(int(cy + ch * 1.1 / 2), im.size[1])))
        if im.size != (SIZE, SIZE):
            im = im.resize((SIZE, SIZE), Image.BILINEAR)
        return ((np.asarray(im, dtype=np.float32) / 255.0 - _MEAN) / _STD).transpose(2, 0, 1)
    return read


def extract(specs, batch=64, threads=14, readers=6):
    import torch
    from eye import Eye
    torch.set_num_threads(threads)
    net = Eye()._net
    for spec in specs:
        p = load(spec)
        by = {}
        for it in p.all_items():
            by.setdefault(it[0], []).append(it)
        for src, items in by.items():
            key = key_of(p.name, src)
            d = DATA / "features" / key
            d.mkdir(parents=True, exist_ok=True)
            members = sorted({m for _, m, _ in items})
            mf, pf, ff = d / "members.txt", d / "progress.json", d / "features.npy"
            if mf.exists():
                old = mf.read_text(encoding="utf-8").split("\n")
                if old != members:                # another spec added images: keep the list that is a superset
                    if set(members) <= set(old):
                        members = old
                    else:
                        raise RuntimeError(f"{key}: image list changed; delete {d} to start again")
                arr = np.load(ff, mmap_mode="r+")
                done = json.loads(pf.read_text())["done"]
            else:
                mf.write_text("\n".join(members), encoding="utf-8")
                arr = np.lib.format.open_memmap(ff, mode="w+", dtype=np.float16, shape=(len(members), 2048))
                done = 0
                pf.write_text(json.dumps({"done": 0}))
            lab = {m: (s, m, y) for s, m, y in items}
            read = _decoder(p.zips, p.crops)
            t0, start = time.time(), done
            with ThreadPoolExecutor(readers) as pool:
                while done < len(members):
                    chunk = [lab.get(m, (src, m, -1)) for m in members[done: done + batch]]
                    x = torch.from_numpy(np.stack(list(pool.map(read, chunk))))
                    with torch.inference_mode():
                        arr[done: done + len(chunk)] = net(x).numpy().astype(np.float16)
                    done += len(chunk)
                    if (done // batch) % 20 == 0 or done == len(members):
                        arr.flush()
                        pf.write_text(json.dumps({"done": done}))
                        rate = (done - start) / max(time.time() - t0, 1e-6)
                        print(f"{key}: {done}/{len(members)}  {rate:.1f} img/s", flush=True)
            del arr


if __name__ == "__main__":
    extract(sys.argv[1:])
