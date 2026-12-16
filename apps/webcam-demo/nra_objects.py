"""Use objects taught in the Eye demo inside another program.

The Eye page (http://localhost:8766) exports what it was taught as one JSON file: GET /api/export.
This module reads that file. It is self-contained: copy it next to your own code.

    from nra_objects import ObjectRecognizer
    r = ObjectRecognizer.load("nra-objects.json", weights="resnet50-0676ba61.pth")
    r.recognize_image("photo.jpg")      # {"tone": "known", "name": "mug", "similarity": 0.91, ...}

    python nra_objects.py nra-objects.json photo.jpg --weights resnet50-0676ba61.pth

Reading the file and comparing vectors needs only numpy. Turning a picture into a vector also needs torch,
torchvision, Pillow and the same ResNet-50 weights the demo uses.

What the file holds: object names and, per object, up to 48 unit vectors of 2048 numbers (the demo's example
memory, which gives the page its main answer). It holds no pictures and not NRA's own concept graph.
Vectors taught from a face can still be used to recognise that person: treat such a file as personal data.
"""
from __future__ import annotations

import argparse
import base64
import json
import sys

import numpy as np

FORMAT = "nra-objects"
VERSION = 1
DIM = 2048
ENCODER = {
    "model": "torchvision resnet50, classifier removed",
    "weights": "resnet50-0676ba61.pth",
    "weights_url": "https://download.pytorch.org/models/resnet50-0676ba61.pth",
    "input": "RGB, 224x224, bilinear resize",
    "mean": [0.485, 0.456, 0.406],
    "std": [0.229, 0.224, 0.225],
    "dim": DIM,
    "vector": "base64 of little-endian float32, scaled to unit length",
}


def export_objects(memory) -> dict:
    """``visual_memory.VisualMemory`` -> a JSON-ready dictionary."""
    return {
        "format": FORMAT,
        "version": VERSION,
        "encoder": ENCODER,
        "rules": {"min_similarity": memory.MIN_SIMILARITY, "min_support": memory.MIN_SUPPORT,
                  "margin": memory.MARGIN, "min_samples": memory.MIN_SAMPLES},
        "objects": [{"id": oid, "name": memory.label(oid), "named": bool(o["name"]),
                     "vectors": [base64.b64encode(np.asarray(v, dtype="<f4").tobytes()).decode("ascii")
                                 for v in o["vectors"]]}
                    for oid, o in memory.objects.items()],
    }


class ObjectRecognizer:
    """Gives the same answer as the demo's example memory (checked by test_export.py)."""

    def __init__(self, data: dict, weights: str | None = None):
        if not isinstance(data, dict) or data.get("format") != FORMAT or data.get("version") != VERSION:
            raise ValueError(f"expected a {FORMAT} file, version {VERSION}")
        if data["encoder"]["weights"] != ENCODER["weights"] or data["encoder"]["dim"] != DIM:
            raise ValueError("the file was made with a different image encoder")
        self.rules = data["rules"]
        self.weights = weights
        self._net = None
        self.objects = []
        for o in data["objects"]:
            rows = [np.frombuffer(base64.b64decode(v, validate=True), dtype="<f4") for v in o["vectors"]]
            if not rows or any(r.shape != (DIM,) or not np.isfinite(r).all() for r in rows):
                raise ValueError(f"object {o['id']} has damaged vectors")
            self.objects.append((str(o["id"]), str(o["name"]), np.stack(rows)))

    @classmethod
    def load(cls, path: str, weights: str | None = None) -> "ObjectRecognizer":
        with open(path, encoding="utf-8") as f:
            return cls(json.load(f), weights)

    def recognize_vector(self, vector) -> dict:
        """2048 numbers from the same encoder -> {"tone", "object", "name", "similarity"}.

        tone: "known", "unsure" (close, but weakly supported or near another object) or "unknown".
        similarity is a cosine, not a probability."""
        v = np.asarray(vector, dtype=np.float32)
        if v.shape != (DIM,) or not np.isfinite(v).all() or float(np.linalg.norm(v)) < 1e-8:
            raise ValueError(f"expected {DIM} finite numbers")
        v = v / float(np.linalg.norm(v))
        nothing = {"tone": "unknown", "object": None, "name": None, "similarity": None}
        ranked = []
        for oid, name, rows in self.objects:
            s = np.sort(rows @ v)[::-1]
            ranked.append((float(s[0]), float(np.mean(s[:3])), oid, name, len(rows)))
        ranked.sort(key=lambda r: (-r[0], r[2]))
        if not ranked or ranked[0][0] < self.rules["min_similarity"]:
            return nothing
        score, support, oid, name, count = ranked[0]
        ambiguous = len(ranked) > 1 and score - ranked[1][0] < self.rules["margin"]
        if not ambiguous and count < self.rules["min_samples"]:
            return nothing                                    # not taught enough yet
        known = not ambiguous and support >= self.rules["min_support"]
        return {"tone": "known" if known else "unsure", "object": oid, "name": name, "similarity": round(score, 4)}

    def embed(self, image) -> np.ndarray:
        """Path or PIL image -> 2048 numbers. Crop the picture to the object first (a square, with a little margin)."""
        import torch
        import torchvision
        from PIL import Image

        if self._net is None:
            if not self.weights:
                raise ValueError("give the path of " + ENCODER["weights"] + " as weights=")
            net = torchvision.models.resnet50(weights=None)
            net.load_state_dict(torch.load(self.weights, map_location="cpu", weights_only=True))
            net.fc = torch.nn.Identity()
            self._net = net.eval()
        im = image if isinstance(image, Image.Image) else Image.open(image)
        im = im.convert("RGB")
        if im.size != (224, 224):
            im = im.resize((224, 224), Image.BILINEAR)
        x = (np.asarray(im, dtype=np.float32) / 255.0 - np.array(ENCODER["mean"], dtype=np.float32)) / np.array(ENCODER["std"], dtype=np.float32)
        with torch.inference_mode():
            return self._net(torch.from_numpy(np.ascontiguousarray(x.transpose(2, 0, 1)[None])))[0].numpy()

    def recognize_image(self, image) -> dict:
        return self.recognize_vector(self.embed(image))


def main() -> None:
    p = argparse.ArgumentParser(description="Recognise objects taught in the NRA Eye demo.")
    p.add_argument("objects", help="file downloaded from the Eye page (nra-objects.json)")
    p.add_argument("images", nargs="+", help="pictures cropped to one object")
    p.add_argument("--weights", default=ENCODER["weights"], help="path of " + ENCODER["weights"])
    a = p.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    r = ObjectRecognizer.load(a.objects, a.weights)
    for path in a.images:
        print(json.dumps({"image": path, **r.recognize_image(path)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
