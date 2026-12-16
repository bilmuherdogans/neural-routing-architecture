# src/comparison/smoke/ — Smoke tests

*Türkçe: Duman denemeleri*

**English.** *Duman* means "smoke", as in smoke test. These scripts were written while the comparison protocol was being drafted, only to see whether a path works and how long it takes. They are **not** the stage-2 implementation and they use only the smoke seeds 801–803, never the development or test seeds. The `nra` package is only imported. Logs from these runs are in `results/comparison/smoke/`. Run from the repository root, for example:

```bash
python src/comparison/smoke/hnsw_smoke.py 1000 801
python src/comparison/smoke/learning_smoke.py 100 801 3000
python src/comparison/smoke/learning_smoke.py 100 801 10000 nra
python -m comparison.smoke.jobs_smoke
python -m comparison.smoke.merge_smoke     # needs is_duman first
```

**Türkçe.** Bu betikler karşılaştırma protokolü yazılırken, yalnızca "bu yol çalışıyor mu, ne kadar sürüyor" sorularına bakmak için yazıldı. 2. aşamanın uygulaması **değildir** ve yalnızca duman tohumlarıyla (801–803) çalışır; geliştirme ve sınama tohumlarını kullanmaz. `nra` paketi yalnızca içe aktarılır. Koşu günlükleri `results/comparison/smoke/` altındadır.

| File | What it does (EN) | Ne yapar (TR) |
|---|---|---|
| `merge_smoke.py` | *birleşim* = combination. Smoke test of the combination job (Question 3) on a small world; reads the NRA state produced by `is_duman`. | Birleşim işinin (Soru 3) küçük bir dünyada çalıştığını görmek için; NRA durumunu `is_duman` çıktısından okur. |
| `hnsw_smoke.py` | Smoke test of HNSW on concept sets and its run time. Arguments: `<N> <seed>`. | HNSW'nin kavram kümeleri üzerinde çalıştığını ve süresini görmek için. Argümanlar: `<N> <tohum>`. |
| `jobs_smoke.py` | *iş* = job. End-to-end smoke test of the experiment jobs in `src/comparison/jobs.py` on a small world. | `src/comparison/jobs.py` deney işlerinin küçük bir dünyada uçtan uca çalıştığını görmek için. |
| `learning_smoke.py` | *öğrenme* = learning. Smoke test of the COBWEB/CLASSIT draft, the labelled ceiling and the shared scorer; optional `nra` argument runs NRA in the same stream. Arguments: `<K> <seed> <n_enc> [nra]`. | COBWEB/CLASSIT taslağı, etiketli tavan ve ortak puanlayıcı için duman denemesi; isteğe bağlı `nra` argümanı NRA'yı da aynı akışta koşar. |
| `common.py` | *ortak* = common. Shared helpers and the smoke seed list for the scripts in this folder. | Bu klasördeki betiklerin ortak yardımcıları ve duman tohumları. |

**More / Daha fazlası:** [EN-Code-Guide](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/EN-Code-Guide) · [EN-Reproducing-Experiments](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/EN-Reproducing-Experiments) · [TR-Kod-Rehberi](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/TR-Kod-Rehberi) · [TR-Deneyleri-Yeniden-Uretme](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/TR-Deneyleri-Yeniden-Uretme)
