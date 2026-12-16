"""Birleşim işinin geliştirme ön koşusu.

HNSW'nin 2. turu sürerken, boştaki çekirdekleri kullanmak için: birleşim işi olası seçimlerle ayrı
klasörlere koşulur. 2. tur bittiğinde kesinleşen seçimle aynı olan ön koşunun sonuçları
``development/merge/`` altına kopyalanır; hiçbiri aynı değilse iş yeniden koşulur (``kabul`` adımı
bunu denetler). Seçimi ön koşu belirlemez; yalnızca hesap öne alınır.

    python -m comparison.pre_merge kos <K> <n_enc> <etiket> [hnsw ayarı, JSON]
    python -m comparison.pre_merge kabul
"""
import glob
import json
import os
import shutil
import sys

from . import SONUC, jobs, selection
from .run import oku, paralel, tohumlar, yaz


def _klasor(etiket: str) -> str:
    return os.path.join(SONUC, "development", "merge_" + etiket)


def _secim(hnsw_desen: str = "hnsw*", hnsw_ayar: dict | None = None) -> dict:
    c = selection.cobweb_sec("gelistirme", 100)
    if hnsw_ayar is None:
        hnsw_ayar = selection.hnsw_sec("gelistirme", hnsw_desen)["ayar"]
    return {"hnsw": {"ayar": hnsw_ayar},
            "cobweb": {"K1": {"ayar": c["K1"]["ayar"], "yol": c["K1"]["yol"]}, "K2": {"ayar": c["K2"]["ayar"]}}}


if __name__ == "__main__":
    a = sys.argv[1:]
    W = int(os.environ.get("KARS_ISCI", "6"))
    if a[0] == "kos":
        K, n_enc, etiket = int(a[1]), int(a[2]), a[3]
        sec = _secim("hnsw1_*", json.loads(a[4]) if len(a) > 4 else None)
        d = _klasor(etiket)
        yaz(os.path.join(d, "choice.json"), sec)
        paralel([(f"merge_{K}_{sd}", jobs.is_birlesim, (K, sd, n_enc, "gelistirme", sec)) for sd in tohumlar("gelistirme")], d, W)
    elif a[0] == "kabul":
        son = _secim("hnsw*")
        hedef = os.path.join(SONUC, "development", "merge")
        for p in sorted(glob.glob(os.path.join(SONUC, "development", "merge_*", "choice.json"))):
            if oku(p) == son:
                os.makedirs(hedef, exist_ok=True)
                n = 0
                for f in sorted(os.listdir(os.path.dirname(p))):
                    if f.startswith("merge_") and f.endswith(".json"):
                        shutil.copy2(os.path.join(os.path.dirname(p), f), os.path.join(hedef, f))
                        n += 1
                print(f"seçimler aynı ({os.path.basename(os.path.dirname(p))}): {n} ön koşu sonucu development/merge/ altına kopyalandı")
                break
        else:
            print("HİÇBİR ÖN KOŞU KESİNLEŞEN SEÇİMLE AYNI DEĞİL: birleşim işi yeniden koşulmalı")
            print("kesinleşen:", son)
