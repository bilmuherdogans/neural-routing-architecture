"""P5(b): daha geniş girdi için kalibrasyon dosyaları (v1 ile aynı tarif, D = 128 ve 256).

    python -I kalibrasyon_genis.py <proxy_emb.npz> <çıktı klasörü>

İzdüşüm: ResNet-50 sınıflandırıcı ağırlıklarının ilk D ana bileşeni. Merkez/ölçek: vekil gösterimler
(yerel örnek görüntüler; gerçek kamera verisi DEĞİL). Önce D = 64 ile v1'in yeniden üretildiği denetlenir.
"""
import hashlib
import os
import sys

import numpy as np

src, out = sys.argv[1], sys.argv[2]
Z = np.load(src)
emb, fcW = Z["emb"].astype(np.float64), Z["fcW"].astype(np.float64)
f = emb / np.linalg.norm(emb, axis=1, keepdims=True)
V = np.linalg.svd(fcW - fcW.mean(0), full_matrices=False)[2]


def build(D):
    R = V[:D].copy()
    for i in range(D):
        if R[i, np.argmax(np.abs(R[i]))] < 0:
            R[i] = -R[i]
    y = f @ R.T
    return R, y.mean(0), y.std(0)


v1 = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "apps", "webcam-demo", "goz_kalibrasyon_v1.npz"))
R, c, s = build(64)
print("v1 yeniden uretildi mi: R", bool(np.allclose(R, v1["R"], atol=1e-6)),
      "| merkez en buyuk fark", float(np.abs(c - v1["center"]).max()), "| olcek en buyuk oransal fark",
      float(np.abs(s / v1["scale"] - 1).max()))
for D in (128, 256):
    R, c, s = build(D)
    digest = hashlib.sha256(R.tobytes() + c.tobytes() + s.tobytes()).hexdigest()[:10]
    ident = f"fcpca{D}-vekil-20261122-{digest}"
    dst = os.path.join(out, f"goz_kalibrasyon_v2_{D}.npz")
    np.savez(dst, R=R, center=c, scale=s, id=np.array(ident),
             note=np.array(f"izdusum: ResNet-50 fc agirliklarinin ilk {D} ana bileseni; merkez/olcek: vekil gosterimler"))
    print("yazildi", dst, ident)
