# karsilastirma/sinamalar/ — Unit tests of the comparison baselines

*Türkçe: Karşılaştırma tabanlarının birim sınamaları*

**English.** *Sınamalar* means "tests". These pytest unit tests cover the project's own COBWEB/CLASSIT, HNSW and graph-conversion code (PROTOKOL 8.6). They use their own seeds, 810–829, separate from the development and test seeds. Run from the repository root:

```bash
python -m pytest karsilastirma/sinamalar -q
```

**Türkçe.** Bu pytest birim sınamaları projenin kendi COBWEB/CLASSIT, HNSW ve graf çevirme kodunu kapsar (PROTOKOL 8.6). Geliştirme ve sınama tohumlarından ayrı, kendi tohumlarını (810–829) kullanır. Proje kökünden yukarıdaki komutla çalıştırılır.

| File | What it does (EN) | Ne yapar (TR) |
|---|---|---|
| `test_cobweb.py` | Unit tests of `karsilastirma/cobweb.py` (COBWEB/CLASSIT). | `karsilastirma/cobweb.py` (COBWEB/CLASSIT) birim sınamaları. |
| `test_donusum.py` | Tests of the converter (`donusum.py`, *dönüşüm* = conversion) and the shared scorer. | Çevirici (`donusum.py`) ve ortak puanlayıcı sınamaları. |
| `test_hnsw.py` | Unit tests of `karsilastirma/hnsw.py`. | `karsilastirma/hnsw.py` birim sınamaları. |

**More / Daha fazlası:** [EN-Code-Guide](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/EN-Code-Guide) · [EN-Reproducing-Experiments](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/EN-Reproducing-Experiments) · [TR-Kod-Rehberi](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/TR-Kod-Rehberi) · [TR-Deneyleri-Yeniden-Uretme](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/TR-Deneyleri-Yeniden-Uretme)
