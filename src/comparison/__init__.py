"""NRA karşılaştırma tabanları (şartname 15.3): COBWEB/CLASSIT, HNSW ve birleşimleri.

Protokol: ``src/comparison/PROTOKOL.md`` (16 Kasım 2026'da onaylandı).
``nra`` paketi yalnızca içe aktarılır; hiçbir dosyası değiştirilmez.
"""
import os
import sys

SRC = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
KOK = os.path.abspath(os.path.join(SRC, ".."))   # repository root
if SRC not in sys.path:
    sys.path.insert(0, SRC)

SONUC = os.path.join(KOK, "results", "comparison")
PAKETLER = os.path.join(os.path.dirname(__file__), "_vendor")   # yalnızca çapraz denetim
