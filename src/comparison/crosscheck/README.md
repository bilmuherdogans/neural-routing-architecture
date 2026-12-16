# src/comparison/crosscheck/ — Cross-checks against reference packages

*Türkçe: Başvuru paketleriyle çapraz denetim*

**English.** *Çapraz* means "cross". These two scripts check that the project's own COBWEB and HNSW implementations behave like established packages: `concept_formation` 0.3.9 for COBWEB and `faiss` 1.16.0 for HNSW. The packages are installed only under `src/comparison/_vendor/` (not distributed) and are used only here; every number in the experiment results comes from the project's own code. Run from the repository root:

```bash
python src/comparison/crosscheck/check_cobweb.py
python src/comparison/crosscheck/check_hnsw.py
```

Outputs are in `results/comparison/verification/` (`crosscheck_cobweb.json`, `crosscheck_hnsw.json`).

**Türkçe.** Bu iki betik, projenin kendi COBWEB ve HNSW uygulamalarının yerleşik paketlerle aynı davrandığını denetler: COBWEB için `concept_formation` 0.3.9, HNSW için `faiss` 1.16.0. Paketler yalnızca `src/comparison/_vendor/` altına kurulur (dağıtılmaz) ve yalnızca burada kullanılır; deney sonuçlarındaki her sayı projenin kendi kodundan gelir. Çıktılar `results/comparison/verification/` altındadır.

| File | What it does (EN) | Ne yapar (TR) |
|---|---|---|
| `check_cobweb.py` | Checks that the own COBWEB code builds the same tree as `concept_formation` (with `cutoff = 0`, quadratic `acuity = 1/(2√π)`), comparing the encounter set under every node. | Kendi COBWEB kodunun `concept_formation` ile aynı ağacı kurduğunu denetler (`cutoff = 0`, karesel `acuity = 1/(2√π)`); her düğümün altındaki karşılaşma kümesi karşılaştırılır. |
| `check_hnsw.py` | Checks that the own HNSW code in L2 mode gives an accuracy–cost curve similar to `faiss` (same vectors, M, efConstruction; Recall@1 and distance computations per query at each ef). Indexes are not identical; the curves are expected to be close. | Kendi HNSW kodunun L2 kipinde `faiss` ile benzer doğruluk–maliyet eğrisi verdiğini denetler (aynı vektörler, M, efConstruction; her ef'te Recall@1 ve sorgu başına uzaklık hesabı). Dizinler birebir aynı olmaz; eğrilerin yakın olması beklenir. |

**More / Daha fazlası:** [EN-Code-Guide](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/EN-Code-Guide) · [EN-Reproducing-Experiments](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/EN-Reproducing-Experiments) · [TR-Kod-Rehberi](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/TR-Kod-Rehberi) · [TR-Deneyleri-Yeniden-Uretme](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/TR-Deneyleri-Yeniden-Uretme)
