"""Tohum kümeleri ve aşama denetimi (PROTOKOL 8.1).

Kod, aşamaya uymayan tohumu reddeder: geliştirme aşamasında sınama tohumu koşulamaz,
sınama aşamasında geliştirme tohumu koşulamaz.
"""
from __future__ import annotations

DUMAN = (801, 802, 803)
BIRIM = tuple(range(810, 830))
GELISTIRME = (1000, 1001, 1002, 1003)
SINAMA = tuple(range(9000, 9010))
YEDEK = tuple(range(9100, 9110))
DOGRULAMA = (2000,)          # görülmüş tohum: yalnızca saklanan sonuçların yeniden üretimi

ASAMALAR = {
    "duman": DUMAN,
    "birim": BIRIM,
    "gelistirme": GELISTIRME,
    "sinama": SINAMA,
    "yedek": YEDEK,
    "dogrulama": DOGRULAMA,
}


def denetle(seed: int, asama: str) -> None:
    if asama not in ASAMALAR:
        raise ValueError(f"bilinmeyen aşama: {asama}")
    if seed not in ASAMALAR[asama]:
        raise ValueError(f"tohum {seed}, '{asama}' aşamasında kullanılamaz (izinli: {ASAMALAR[asama]})")
