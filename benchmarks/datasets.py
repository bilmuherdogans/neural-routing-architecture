"""Standard continual-learning protocols, read from the datasets' own published file lists.

Nothing here unpickles downloaded data: CORe50 and OpenLORIS protocols come from the plain-text
``batches_filelists.zip`` that each dataset publishes, Stream-51 from its JSON metadata.
Images are read straight from the downloaded zip files; nothing is extracted to disk.

Data folder: ``NRA_DATA`` (default ``~/nra-datasets``), laid out as::

    core50/core50_128x128.zip, core50/batches_filelists.zip      (http://bias.csr.unibo.it/maltoni/download/core50/)
    openloris/train.zip, openloris/test.zip, openloris/batches_filelists.zip   (Avalanche mirror, see README)
    stream51/Stream-51.zip                                        (https://github.com/tyler-hayes/Stream-51)
"""
from __future__ import annotations

import json
import os
import random
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

DATA = Path(os.environ.get("NRA_DATA", Path.home() / "nra-datasets"))


@dataclass
class Protocol:
    """One benchmark scenario: ordered training batches and a fixed test set.

    Each item is ``(source, member, label)``: ``source`` names an image zip (key of ``zips``), ``member`` the file
    inside it. ``groups`` gives, per training item, the video it comes from (used only for reporting).
    """
    name: str
    zips: dict
    batches: list
    test: list
    n_classes: int
    notes: list = field(default_factory=list)
    crops: dict = field(default_factory=dict)   # member -> (left, top, right, bottom), Stream-51 only

    def all_items(self):
        seen = set()
        for it in [x for b in self.batches for x in b] + self.test:
            if it[:2] not in seen:
                seen.add(it[:2])
                yield it


def _lines(zf: zipfile.ZipFile, name: str):
    for raw in zf.read(name).decode("utf-8").splitlines():
        raw = raw.strip()
        if raw:
            path, label = raw.rsplit(None, 1)
            yield path, int(label)


def _resolver(zip_path: Path, sample: str):
    """Image zips put their files under a top folder whose name differs between releases; find it once."""
    with zipfile.ZipFile(zip_path) as z:
        for m in z.namelist():
            if m.endswith(sample):
                prefix = m[: len(m) - len(sample)]
                return lambda p: prefix + p
    raise FileNotFoundError(f"{sample} is not in {zip_path}")


def core50(scenario: str = "NI", run: int = 0) -> Protocol:
    """CORe50 (Lomonaco & Maltoni, CoRL 2017), 128x128 images, 50 objects.

    NI: 8 batches, all 50 objects, each batch a new session (new background/lighting).
    NC: 9 batches, 10 objects first, then 5 new objects per batch.
    The test set is sessions 3, 7 and 10 for every scenario (44,972 images).
    """
    root = DATA / "core50"
    lists = zipfile.ZipFile(root / "batches_filelists.zip")
    base = f"batches_filelists/{scenario}_inc/run{run}/"
    names = sorted(n for n in lists.namelist() if n.startswith(base + "train_batch_"))
    batches = [list(_lines(lists, n)) for n in names]
    test = list(_lines(lists, base + "test_filelist.txt"))
    fix = _resolver(root / "core50_128x128.zip", batches[0][0][0])
    wrap = lambda rows: [("core50", fix(p), y) for p, y in rows]
    return Protocol(f"CORe50-{scenario}-run{run}", {"core50": root / "core50_128x128.zip"},
                    [wrap(b) for b in batches], wrap(test), 50,
                    [f"{scenario}_inc run{run}: {len(batches)} batches, file lists from batches_filelists.zip"])


def openloris(factor: str = "iros") -> Protocol:
    """OpenLORIS-Object (She et al., ICRA 2020), the IROS 2019 lifelong-robotic-vision protocol by default:
    69 object instances, 12 training batches that change illumination, occlusion, object size and clutter
    (each at three levels), and one test set covering all of them.
    """
    root = DATA / "openloris"
    lists = zipfile.ZipFile(root / "batches_filelists.zip")
    base = f"batches_filelists/domain/{factor}/"
    names = sorted(n for n in lists.namelist() if n.startswith(base + "train_batch_"))
    batches = [list(_lines(lists, n)) for n in names]
    test = list(_lines(lists, base + "test.txt"))
    fix = {"train": _resolver(root / "train.zip", batches[0][0][0]),
           "test": _resolver(root / "test.zip", test[0][0])}
    wrap = lambda rows: [(p.split("/", 1)[0], fix[p.split("/", 1)[0]](p), y) for p, y in rows]
    labels = {y for b in batches for _, y in b} | {y for _, y in test}
    return Protocol(f"OpenLORIS-{factor}", {"train": root / "train.zip", "test": root / "test.zip"},
                    [wrap(b) for b in batches], wrap(test), max(labels) + 1,
                    [f"domain/{factor}: {len(batches)} batches, file lists from batches_filelists.zip"])


# ---------------------------------------------------------------- Stream-51 (Roady, Hayes, Vaidya, Kanan; CVPRW 2020)
# The ordering functions below follow StreamDataset.py in github.com/tyler-hayes/Stream-51 (MIT licence) so that the
# same seed gives the same stream.

def _instance_ordering(rows, seed):
    videos, cur = [], []
    for x in rows:
        if x[3] == 0:
            videos.append(cur)
            cur = [x]
        else:
            cur.append(x)
    videos.append(cur)
    videos = videos[1:]
    random.seed(seed)
    random.shuffle(videos)
    return [x for v in videos for x in v]


def _class_ordering(rows, kind, seed):
    out = []
    for c in range(rows[-1][0] + 1):
        cls = [x for x in rows if x[0] == c]
        if kind == "class_iid":
            random.seed(seed)
            random.shuffle(cls)
        else:
            cls = _instance_ordering(cls, seed)
        out.append(cls)
    random.seed(seed)
    random.shuffle(out)
    return [x for v in out for x in v]


def stream51(ordering: str = "class_instance", seed: int = 10, classes_per_batch: int = 10) -> Protocol:
    """Stream-51: 51 classes from temporally ordered video frames. The test set also holds frames of classes that
    were never trained (labels >= 51); those are kept for the novelty-detection measure.

    Batches here only mark evaluation points (every ``classes_per_batch`` new classes, as in the paper); learning is
    one frame at a time. Frames are cropped to the published bounding box enlarged by 10 %.
    """
    path = DATA / "stream51" / "Stream-51.zip"
    if not path.exists():
        raise FileNotFoundError(
            f"{path} not found. The official download (klab.cis.rit.edu) was unreachable in December 2026; "
            "place Stream-51.zip there to run this protocol.")
    z = zipfile.ZipFile(path)
    meta = {n.rsplit("/", 1)[-1]: n for n in z.namelist() if n.endswith(".json")}
    train = json.loads(z.read(meta["Stream-51_meta_train.json"]))
    test = json.loads(z.read(meta["Stream-51_meta_test.json"]))
    if ordering == "instance":
        train = _instance_ordering(train, seed)
    elif ordering in ("class_instance", "class_iid"):
        train = _class_ordering(train, ordering, seed)
    elif ordering == "iid":
        random.seed(seed)
        random.shuffle(train)
    root = meta["Stream-51_meta_train.json"].rsplit("/", 1)[0] + "/" if "/" in meta["Stream-51_meta_train.json"] else ""
    crops = {}

    def item(x):
        member = root + x[-1]
        b = x[-2]                                   # [right, left, bottom, top] as in StreamDataset.py
        crops[member] = b
        return ("stream51", member, int(x[0]))
    batches, seen, cur = [], [], []
    for x in train:
        if x[0] not in seen:
            if len(seen) and len(seen) % classes_per_batch == 0 and ordering.startswith("class"):
                batches.append(cur)
                cur = []
            seen.append(x[0])
        cur.append(item(x))
    batches.append(cur)
    return Protocol(f"Stream-51-{ordering}-seed{seed}", {"stream51": path}, batches, [item(x) for x in test], 51,
                    ["test labels >= 51 are novel classes (never trained)"], crops)


def load(spec: str) -> Protocol:
    """``core50:NI:0``, ``core50:NC:0``, ``openloris:iros``, ``stream51:class_instance:10``."""
    kind, *args = spec.split(":")
    if kind == "core50":
        return core50(args[0] if args else "NI", int(args[1]) if len(args) > 1 else 0)
    if kind == "openloris":
        return openloris(args[0] if args else "iros")
    if kind == "stream51":
        return stream51(args[0] if args else "class_instance", int(args[1]) if len(args) > 1 else 10)
    raise ValueError(spec)
