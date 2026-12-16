"""NRA_Karsilastirma_Raporu.md üreticisi. Bütün sayılar sonuç dosyalarından okunur; elle yazılmaz.

    python -m comparison.rapor_yaz

Okunan dosyalar: results/comparison/sinama/ozet.json, donmus_secimler.json, dogrulama/*.json,
sinama/bagimsiz_denetim.json (varsa). Yorum cümleleri ``rapor_metni.py`` içindedir (sonuçlar görüldükten
sonra yazıldı); dayandıkları bulgular orada tek tek denetlenir.
"""
from __future__ import annotations

import glob
import json
import os
import time

from . import KOK, SONUC
from .ozet import klasor_ozeti

# Ölçümleri üreten dosyalar: sınamadan sonra dondurma anındaki özetleriyle aynı kalmaları gerekir.
OLCUM_DOSYALARI = tuple("src/comparison/" + x for x in (
    "__init__.py", "tohum.py", "cobweb.py", "hnsw.py", "donusum.py", "olcu.py", "isler.py", "kos.py", "kos2.py", "secim.py"))


def _oku(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def durum(d: dict) -> dict:
    """Rapor üretilirken dosyaların durumu: özetler dondurma anındakiyle aynı mı, sınama dosyaları ne zaman yazıldı."""
    nra, kars, don = klasor_ozeti("src/nra"), klasor_ozeti("src/comparison"), d["ozet"]
    dosyalar = [p for alt in ("ogrenme", "arama", "birlesim") for p in glob.glob(os.path.join(SONUC, "sinama", alt, "*.json"))]
    zam = [os.path.getmtime(p) for p in dosyalar]

    def saat(t):
        return time.strftime("%H:%M", time.localtime(t))
    return {"nra_ayni": nra == don["nra"], "nra_dosya": len(nra),
            "degisen": sorted(p for p, h in don["karsilastirma"].items() if kars.get(p) != h),
            "eklenen": sorted(set(kars) - set(don["karsilastirma"])),
            "olcum_dosyalari": list(OLCUM_DOSYALARI),
            "olcum_ayni": all(kars.get(p) == don["karsilastirma"].get(p) for p in OLCUM_DOSYALARI),
            "sinama_dosya": len(dosyalar), "sinama_ilk": saat(min(zam)), "sinama_son": saat(max(zam)),
            "sinama_gun": time.strftime("%Y-%m-%d", time.localtime(min(zam)))}


def yukle() -> tuple:
    oz = _oku(os.path.join(SONUC, "sinama", "ozet.json"))
    d = _oku(os.path.join(SONUC, "donmus_secimler.json"))
    dg = {k: _oku(os.path.join(SONUC, "dogrulama", k + ".json")) for k in ("capraz_cobweb", "capraz_hnsw", "duzenek_dogrulamasi")}
    dg["durum"] = durum(d)
    p = os.path.join(SONUC, "sinama", "bagimsiz_denetim.json")
    dg["denetim"] = _oku(p) if os.path.exists(p) else None
    return oz, d, dg


def yaz() -> str:
    from . import rapor_metni as M
    oz, d, dg = yukle()
    parcalar = [M.baslik(oz, d), M.ozet(oz, d), M.yontem(oz, d, dg), M.soru1(oz, d), M.soru2(oz, d), M.soru3(oz, d),
                M.disiplin(oz, d, dg), M.sinirlar(oz, d), M.dosyalar(oz, d)]
    metin = "\n\n---\n\n".join(p.strip("\n") for p in parcalar) + "\n"
    yol = os.path.join(KOK, "NRA_Karsilastirma_Raporu.md")
    with open(yol, "w", encoding="utf-8", newline="\n") as f:
        f.write(metin)
    return yol


if __name__ == "__main__":
    print("yazıldı:", yaz())
