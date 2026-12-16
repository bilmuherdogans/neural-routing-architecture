"""NRA karşılaştırma tabanları (şartname 15.3): COBWEB/CLASSIT, HNSW ve birleşimleri.

Protokol: ``karsilastirma/PROTOKOL.md`` (16 Kasım 2026'da onaylandı).
``nra`` paketi yalnızca içe aktarılır; hiçbir dosyası değiştirilmez.
"""
import os
import sys

KOK = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if KOK not in sys.path:
    sys.path.insert(0, KOK)

SONUC = os.path.join(KOK, "results", "karsilastirma")
PAKETLER = os.path.join(os.path.dirname(__file__), "_paketler")   # yalnızca çapraz denetim
