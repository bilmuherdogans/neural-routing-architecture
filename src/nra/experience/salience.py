"""Dikkat ve belirginlik (ilke 1): görüntüde "asıl nesne"yi öne çıkaran bölge.

İki araç, ikisi de yalnızca piksel düzeyinde çalışır; hangi nesne olduğunu bilmez.

* ``motion_box``: ardışık iki karede değişen bölgenin kutusu (hareket eden ya da elde
  tutulan şey). Kutu bulunamazsa None döner; çağıran ortadan kesmeye düşebilir.
* ``center_crop``: kısa kenarın ``ratio`` katı kadar ortalanmış kare (ölçümlerdeki S60 = 0,6).

Ortadan kesme nesnenin ortada olmasına dayanır; canlı kamerada bu garanti değildir.
"""
from __future__ import annotations

import numpy as np


def center_crop_box(width: int, height: int, ratio: float = 1.0) -> tuple:
    side = max(1, int(round(min(width, height) * float(np.clip(ratio, 0.05, 1.0)))))
    x0, y0 = (width - side) // 2, (height - side) // 2
    return (x0, y0, x0 + side, y0 + side)


def motion_box(prev: np.ndarray, cur: np.ndarray, thresh: float = 0.08, min_frac: float = 0.01,
               max_frac: float = 0.85, pad: float = 0.10) -> tuple | None:
    """``prev``, ``cur``: aynı boyutta gri ya da RGB görüntüler (0–255 ya da 0–1).
    Değişen piksellerin (uç değerlere dayanıklı) sınır kutusu, kareye tamamlanmış ve payla genişletilmiş."""
    a = np.asarray(prev, dtype=np.float32)
    b = np.asarray(cur, dtype=np.float32)
    if a.shape != b.shape or a.ndim not in (2, 3):
        return None
    if a.max() > 1.5 or b.max() > 1.5:
        a, b = a / 255.0, b / 255.0
    d = np.abs(b - a)
    if d.ndim == 3:
        d = d.mean(2)
    mask = d > thresh
    frac = float(mask.mean())
    if frac < min_frac or frac > max_frac:                 # hareket yok ya da kamera oynadı
        return None
    ys, xs = np.nonzero(mask)
    x0, x1 = np.quantile(xs, [0.02, 0.98])
    y0, y1 = np.quantile(ys, [0.02, 0.98])
    h, w = mask.shape
    side = max(x1 - x0, y1 - y0) * (1.0 + 2.0 * pad)
    side = float(np.clip(side, 8.0, min(w, h)))
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    bx0 = float(np.clip(cx - side / 2, 0, w - side))
    by0 = float(np.clip(cy - side / 2, 0, h - side))
    return (int(bx0), int(by0), int(bx0 + side), int(by0 + side))


def crop(image: np.ndarray, box: tuple) -> np.ndarray:
    x0, y0, x1, y1 = box
    return np.asarray(image)[y0:y1, x0:x1]
