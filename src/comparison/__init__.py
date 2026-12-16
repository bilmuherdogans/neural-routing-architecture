"""NRA karşılaştırma tabanları (şartname 15.3): COBWEB/CLASSIT, HNSW ve birleşimleri.

Protokol: ``src/comparison/PROTOCOL.md`` (16 Kasım 2026'da onaylandı).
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

# Folder and file names under results/comparison are English. The stage keys ("gelistirme", "sinama", ...)
# and the HNSW type keys stay as they are, because they are also written inside the result files.
KLASOR = {"gelistirme": "development", "sinama": "test", "duman": "smoke", "dogrulama": "verification"}
TUR_DOSYA = {"merkez": "center", "kl_geri": "kl_backward", "kl_ileri": "kl_forward", "jeffreys": "jeffreys"}


def klasor(asama: str) -> str:
    """Folder of a stage under results/comparison."""
    return KLASOR.get(asama, asama)
