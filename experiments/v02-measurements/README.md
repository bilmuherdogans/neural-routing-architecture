# experiments/v02-measurements/ — Improvement proposal: measurements

*Türkçe: İyileştirme önerisi: ölçümler*

**English.** *İyileştirme önerisi* means "improvement proposal". This folder holds the measurement scripts and raw results behind the NRA 0.2 extension package P1–P6, described in `docs/reports/v0.2-improvement-proposal.tr.md` (approved and implemented on 22 November 2026; all extensions are switched on with `Config.ext` flags and the behaviour is 0.1.0 when the flags are off). The measurements use 2048-number ResNet-50 feature vectors: a recorded phone sequence from the webcam demo and a synthetic multi-object image stream. The scripts never touch the live demo memory. `STAGE0_freeze.json` freezes the development and test sets by SHA-256 before tuning; the test set was used once, for the final report. The input arrays (`cok_nesne.npz`, `cok_nesne_sinama.npz`, `apps/webcam-demo/test_data/phone_regression.npz`) are not distributed, so most scripts here cannot be re-run from a fresh clone; the result files are kept. Commands as given in the scripts (run inside this folder):

```bash
python measure.py gelistirme          # development: phone sequence + cok_nesne.npz
python measure.py sinama              # final test set, once
python measure_demo.py cok_nesne.npz
python p4_synthetic.py 100 10000   # synthetic world, development seeds 1000, 1001
python -I calibration_wide.py <proxy_emb.npz> <output folder>
```

**Türkçe.** Bu klasör, `docs/reports/v0.2-improvement-proposal.tr.md` belgesinde anlatılan NRA 0.2 uzantı paketinin (P1–P6) ölçüm betiklerini ve ham sonuçlarını tutar (22 Kasım 2026'da onaylandı ve uygulandı; bütün uzantılar `Config.ext` bayraklarıyla açılır, bayraklar kapalıyken davranış 0.1.0'dır). Ölçümler 2048 sayılık ResNet-50 öznitelik vektörlerini kullanır: webcam düzeneğinden kayıtlı bir telefon dizisi ve sentetik çok nesneli bir görüntü akışı. Betikler canlı belleğe dokunmaz. `STAGE0_freeze.json`, ayar yapılmadan önce geliştirme ve sınama kümelerini SHA-256 ile dondurur; sınama kümesi final raporda bir kez kullanıldı. Girdi dizileri (`cok_nesne.npz`, `cok_nesne_sinama.npz`, `apps/webcam-demo/test_data/phone_regression.npz`) dağıtılmaz; bu yüzden betiklerin çoğu yeni bir kopyadan yeniden koşulamaz, sonuç dosyaları saklanır. Komutlar yukarıdaki gibidir (bu klasörün içinden).

| File | What it does (EN) | Ne yapar (TR) |
|---|---|---|
| `STAGE0_freeze.json` | *aşama 0 dondurma* = stage-0 freeze. Approval record and SHA-256 hashes of the development and test sets, fixed before any tuning. | Onay kaydı ve geliştirme ile sınama kümelerinin SHA-256 özetleri; ayar yapılmadan önce sabitlendi. |
| `multi_object_generate.py` | *çok nesne üret* = generate multi-object data. Synthetic multi-object image stream; every image passes through the real ResNet-50 and only the 2048 numbers are saved (no image is written to disk). Arguments: `<out.npz> [base]`. | Sentetik çok nesneli görüntü akışı; her görüntü gerçek ResNet-50'den geçer, yalnızca 2048 sayı kaydedilir (diske görüntü yazılmaz). |
| `multi_object_test_generate.log` | Progress log of generating the separate test set (`cok_nesne_sinama.npz`). | Ayrı sınama kümesinin (`cok_nesne_sinama.npz`) üretim günlüğü. |
| `multi_object_exam.py` | *sınav* = exam. Multi-object exam: example memory (unnamed / named), NRA alone (64 dims), combined setup; grouping accuracy, user-facing errors, false "I know this" on new objects, association recall. Arguments: `<npz> <out.json>`. | Çok nesneli sınav: örnek belleği (adsız / adlı), yalnız NRA (64), birleşik düzenek; gruplama doğruluğu, kullanıcıya dönen hatalar, yeni nesnede yanlış "tanıyorum", çağrışım. |
| `multi_object_exam.json` | Result of `multi_object_exam.py`. | `multi_object_exam.py` sonucu. |
| `calibration_wide.py` | *kalibrasyon geniş* = wider calibration. P5(b): calibration files for wider input (D = 128 and 256) with the same recipe as v1; first checks that D = 64 reproduces v1. | P5(b): daha geniş girdi için (D = 128 ve 256) v1 ile aynı tarifle kalibrasyon dosyaları; önce D = 64 ile v1'in yeniden üretildiği denetlenir. |
| `nra2048_measurement.py` | *ölçüm* = measurement. NRA alone at 2048 dimensions on the recorded phone sequence; setups A (NRA 64, reference), B (2048, self-calibrated), C (2048, uncalibrated). | Kayıtlı telefon dizisiyle yalnız NRA, 2048 boyut; A (NRA 64, referans), B (2048, kendinden kalibre), C (2048, kalibrasyonsuz) düzenekleri. |
| `nra2048_measurement.json` | Result of `nra2048_measurement.py`. | `nra2048_measurement.py` sonucu. |
| `nra2048_second_round.py` | *ikinci tur* = second round. Replays the 24 teaching views twice to see whether a candidate born at 2048 dims is accepted; the second round is not new data. | 24 öğretim görüntüsünü iki kez oynatır; 2048 boyutta doğan adayın kabul edilip edilmediğini görmek için. İkinci tur gerçek yeni veri değildir. |
| `nra2048_second_round.json` | Result of `nra2048_second_round.py`. | `nra2048_second_round.py` sonucu. |
| `measure.py` | *ölç* = measure. Measurement rig of the 0.2 extensions (NRA only, no example memory): phone sequence and multi-object unnamed/named teaching. Mode `gelistirme` (development) or `sinama` (test); writes `olc_<mode>.json`. | 0.2 uzantılarının ölçüm düzeneği (örnek belleği yok, yalnız NRA): telefon dizisi ve çok nesne adsız/adlı öğretim. Kip `gelistirme` ya da `sinama`; `olc_<kip>.json` yazar. |
| `measure_development.json`, `measure_development.log` | Development-set result and console output of `measure.py`. | `measure.py` geliştirme kümesi sonucu ve konsol çıktısı. |
| `measure_test.json`, `measure_test.log` | Final test-set result and console output of `measure.py`. | `measure.py` final sınama sonucu ve konsol çıktısı. |
| `measure_demo.py` | *düzenek* = setup/rig. Combined answer of the real application (example memory + NRA) with named teaching; arms 0.1.0 and 0.2. Writes `olc_duzenek_<npz name>.json`. | Gerçek uygulamanın birleşik cevabı (örnek belleği + NRA), adlı öğretim; 0.1.0 ve 0.2 kolları. `olc_duzenek_<npz adı>.json` yazar. |
| `measure_demo_multi_object.json`, `measure_demo_multi_object_test.json` | Results of `measure_demo.py` on the development and test sets. | `measure_demo.py` geliştirme ve sınama kümesi sonuçları. |
| `sample_memory_measurement.py` | *örnek belleği ölçüm* = example-memory measurement. Phone sequence with the example memory on (combined setup); setups D, E, F (named/unnamed, 64/2048). | Örnek belleği açıkken (birleşik düzenek) telefon dizisi; D, E, F düzenekleri (adlı/adsız, 64/2048). |
| `sample_memory_measurement.json` | Result of `sample_memory_measurement.py`. | `sample_memory_measurement.py` sonucu. |
| `summary.py` | *özet* = summary. Shortens the output of `measure.py` read from stdin into brief lines. | `measure.py` çıktısını (stdin) kısa satırlara indirir. |
| `p1_pre_measurement.py` | *ön ölçüm* = pre-measurement. P1 pre-measurement: nearness to a concept's stored examples added as an outer layer on top of NRA recognition; fixed rule, not tuned. | P1 ön ölçümü: kavramın saklı örneklerine yakınlık, NRA tanımasına dış katman olarak eklenir; kural ayarlanmadı. |
| `p1_pre_measurement.json` | Result of `p1_pre_measurement.py`. | `p1_pre_measurement.py` sonucu. |
| `p4_synthetic.py` | *sentetik* = synthetic. Effect of P4 in the synthetic world, development seeds only (1000, 1001); arms 0.1.0, P4, P4a; scored with the comparison protocol's scorer. Arguments: `<K> <n_enc> [seeds]`. | P4'ün sentetik dünyadaki etkisi, yalnızca geliştirme tohumları (1000, 1001); 0.1.0, P4, P4a kolları; karşılaştırma protokolünün puanlayıcısı kullanılır. |
| `p4_synthetic_100.json`, `p4_synthetic_100.log` | Result and console output for 100 categories. | 100 kategori için sonuç ve konsol çıktısı. |
| `p4_synthetic_1000.json`, `p4_synthetic_1000.log` | Result and console output for 1000 categories. | 1000 kategori için sonuç ve konsol çıktısı. |

**More / Daha fazlası:** [EN-Code-Guide](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/EN-Code-Guide) · [EN-Reproducing-Experiments](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/EN-Reproducing-Experiments) · [TR-Kod-Rehberi](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/TR-Kod-Rehberi) · [TR-Deneyleri-Yeniden-Uretme](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/TR-Deneyleri-Yeniden-Uretme)
