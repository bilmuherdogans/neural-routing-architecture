"""Sınamadaki HNSW işlerinden, ilk yürütücünün henüz başlamadığı (kuyrukta bekleyen) işleri boştaki
çekirdeklerde koşar. Donmuş ayarlar ve tohumlar ``run2.sinama_hnsw`` ile aynıdır; işler deterministiktir,
bu yüzden hangi yürütücünün koştuğu sonucu değiştirmez. Yalnızca hesap paralelleşir.

    python -m comparison.hnsw_test_remaining <işçi sayısı>
"""
import os
import sys

from . import jobs, run2
from .run import OLCEKLER, oku, paralel, tohumlar

if __name__ == "__main__":
    s = oku(run2.DONMUS)
    kur, _ = jobs._hnsw_ayari_coz(s["hnsw"]["ayar"])
    ay = [kur]
    kur_b, _ = jobs._hnsw_ayari_coz(s["hnsw_B"]["ayar"])
    if kur_b != kur:
        ay.append(kur_b)
    yen = "+yeniden" in s["hnsw"]["ayar"]["tur"] or "+yeniden" in s["hnsw_B"]["ayar"]["tur"]
    g = [(f"hnsw_{N}_{sd}", jobs.is_arama_hnsw, (N, sd, "sinama", ay, jobs.N_SORGU, jobs.EFLER, yen))
         for N in reversed(OLCEKLER) for sd in tohumlar("sinama")]
    # İlk yürütücü 5 işçiyle 10.000 kavramlık ilk beş tohumu (9000–9004) koşuyor; onlar atlanır.
    g = [x for x in g if not (x[0].startswith("hnsw_10000_") and int(x[0].split("_")[2]) <= 9004)]
    paralel(g, os.path.join(run2.SONUC, "test", "search"), int(sys.argv[1]) if len(sys.argv) > 1 else 10)
