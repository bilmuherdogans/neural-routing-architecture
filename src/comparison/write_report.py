"""docs/reports/comparison-report.tr.md üreticisi. Bütün sayılar sonuç dosyalarından okunur; elle yazılmaz.

    python -m comparison.write_report

Okunan dosyalar: results/comparison/test/summary.json, frozen_choices.json, verification/*.json,
test/independent_audit.json (varsa). Yorum cümleleri ``report_text.py`` içindedir (sonuçlar görüldükten
sonra yazıldı); dayandıkları bulgular orada tek tek denetlenir.
"""
from __future__ import annotations

import glob
import json
import os
import time

from . import KOK, SONUC
from .summary import klasor_ozeti

# Ölçümleri üreten dosyalar: sınamadan sonra dondurma anındaki özetleriyle aynı kalmaları gerekir.
OLCUM_DOSYALARI = tuple("src/comparison/" + x for x in (
    "__init__.py", "seeds.py", "cobweb.py", "hnsw.py", "transform.py", "metrics.py", "jobs.py", "run.py", "run2.py", "selection.py"))


def _oku(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def durum(d: dict) -> dict:
    """Rapor üretilirken dosyaların durumu: özetler dondurma anındakiyle aynı mı, sınama dosyaları ne zaman yazıldı."""
    nra, kars, don = klasor_ozeti("src/nra"), klasor_ozeti("src/comparison"), d["ozet"]
    dosyalar = [p for alt in ("learning", "search", "merge") for p in glob.glob(os.path.join(SONUC, "test", alt, "*.json"))]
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
    oz = _oku(os.path.join(SONUC, "test", "summary.json"))
    d = _oku(os.path.join(SONUC, "frozen_choices.json"))
    dg = {k: _oku(os.path.join(SONUC, "verification", f + ".json"))
          for k, f in (("capraz_cobweb", "crosscheck_cobweb"), ("capraz_hnsw", "crosscheck_hnsw"),
                       ("duzenek_dogrulamasi", "harness_verification"))}
    dg["durum"] = durum(d)
    p = os.path.join(SONUC, "test", "independent_audit.json")
    dg["denetim"] = _oku(p) if os.path.exists(p) else None
    return oz, d, dg


def yaz() -> str:
    from . import report_text as M
    oz, d, dg = yukle()
    parcalar = [M.baslik(oz, d), M.ozet(oz, d), M.yontem(oz, d, dg), M.soru1(oz, d), M.soru2(oz, d), M.soru3(oz, d),
                M.disiplin(oz, d, dg), M.sinirlar(oz, d), M.dosyalar(oz, d)]
    metin = "\n\n---\n\n".join(p.strip("\n") for p in parcalar) + "\n"
    yol = os.path.join(KOK, "docs", "reports", "comparison-report.tr.md")
    with open(yol, "w", encoding="utf-8", newline="\n") as f:
        f.write(metin)
    return yol


if __name__ == "__main__":
    print("yazıldı:", yaz())
