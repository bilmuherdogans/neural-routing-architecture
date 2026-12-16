# experiments/v02-measurements/ — Improvement proposal: measurements

*Türkçe: İyileştirme önerisi: ölçümler*

**English.** *İyileştirme önerisi* means "improvement proposal". This folder holds the measurement scripts and raw results behind the NRA 0.2 extension package P1–P6, described in `docs/reports/v0.2-improvement-proposal.tr.md` (approved and implemented on 22 November 2026; all extensions are switched on with `Config.ext` flags and the behaviour is 0.1.0 when the flags are off). The measurements use 2048-number ResNet-50 feature vectors: a recorded phone sequence from the webcam demo and a synthetic multi-object image stream. The scripts never touch the live demo memory. `ASAMA0_dondurma.json` freezes the development and test sets by SHA-256 before tuning; the test set was used once, for the final report. The input arrays (`cok_nesne.npz`, `cok_nesne_sinama.npz`, `apps/webcam-demo/test_data/phone_regression.npz`) are not distributed, so most scripts here cannot be re-run from a fresh clone; the result files are kept. Commands as given in the scripts (run inside this folder):

```bash
python olc.py gelistirme          # development: phone sequence + cok_nesne.npz
python olc.py sinama              # final test set, once
python olc_duzenek.py cok_nesne.npz
python p4_sentetik.py 100 10000   # synthetic world, development seeds 1000, 1001
python -I kalibrasyon_genis.py <proxy_emb.npz> <output folder>
```

**Türkçe.** Bu klasör, `docs/reports/v0.2-improvement-proposal.tr.md` belgesinde anlatılan NRA 0.2 uzantı paketinin (P1–P6) ölçüm betiklerini ve ham sonuçlarını tutar (22 Kasım 2026'da onaylandı ve uygulandı; bütün uzantılar `Config.ext` bayraklarıyla açılır, bayraklar kapalıyken davranış 0.1.0'dır). Ölçümler 2048 sayılık ResNet-50 öznitelik vektörlerini kullanır: webcam düzeneğinden kayıtlı bir telefon dizisi ve sentetik çok nesneli bir görüntü akışı. Betikler canlı belleğe dokunmaz. `ASAMA0_dondurma.json`, ayar yapılmadan önce geliştirme ve sınama kümelerini SHA-256 ile dondurur; sınama kümesi final raporda bir kez kullanıldı. Girdi dizileri (`cok_nesne.npz`, `cok_nesne_sinama.npz`, `apps/webcam-demo/test_data/phone_regression.npz`) dağıtılmaz; bu yüzden betiklerin çoğu yeni bir kopyadan yeniden koşulamaz, sonuç dosyaları saklanır. Komutlar yukarıdaki gibidir (bu klasörün içinden).

| File | What it does (EN) | Ne yapar (TR) |
|---|---|---|
| `ASAMA0_dondurma.json` | *aşama 0 dondurma* = stage-0 freeze. Approval record and SHA-256 hashes of the development and test sets, fixed before any tuning. | Onay kaydı ve geliştirme ile sınama kümelerinin SHA-256 özetleri; ayar yapılmadan önce sabitlendi. |
| `cok_nesne_uret.py` | *çok nesne üret* = generate multi-object data. Synthetic multi-object image stream; every image passes through the real ResNet-50 and only the 2048 numbers are saved (no image is written to disk). Arguments: `<out.npz> [base]`. | Sentetik çok nesneli görüntü akışı; her görüntü gerçek ResNet-50'den geçer, yalnızca 2048 sayı kaydedilir (diske görüntü yazılmaz). |
| `cok_nesne_sinama_uret.log` | Progress log of generating the separate test set (`cok_nesne_sinama.npz`). | Ayrı sınama kümesinin (`cok_nesne_sinama.npz`) üretim günlüğü. |
| `cok_nesne_sinav.py` | *sınav* = exam. Multi-object exam: example memory (unnamed / named), NRA alone (64 dims), combined setup; grouping accuracy, user-facing errors, false "I know this" on new objects, association recall. Arguments: `<npz> <out.json>`. | Çok nesneli sınav: örnek belleği (adsız / adlı), yalnız NRA (64), birleşik düzenek; gruplama doğruluğu, kullanıcıya dönen hatalar, yeni nesnede yanlış "tanıyorum", çağrışım. |
| `cok_nesne_sinav.json` | Result of `cok_nesne_sinav.py`. | `cok_nesne_sinav.py` sonucu. |
| `kalibrasyon_genis.py` | *kalibrasyon geniş* = wider calibration. P5(b): calibration files for wider input (D = 128 and 256) with the same recipe as v1; first checks that D = 64 reproduces v1. | P5(b): daha geniş girdi için (D = 128 ve 256) v1 ile aynı tarifle kalibrasyon dosyaları; önce D = 64 ile v1'in yeniden üretildiği denetlenir. |
| `nra2048_olcum.py` | *ölçüm* = measurement. NRA alone at 2048 dimensions on the recorded phone sequence; setups A (NRA 64, reference), B (2048, self-calibrated), C (2048, uncalibrated). | Kayıtlı telefon dizisiyle yalnız NRA, 2048 boyut; A (NRA 64, referans), B (2048, kendinden kalibre), C (2048, kalibrasyonsuz) düzenekleri. |
| `nra2048_olcum.json` | Result of `nra2048_olcum.py`. | `nra2048_olcum.py` sonucu. |
| `nra2048_ikinci_tur.py` | *ikinci tur* = second round. Replays the 24 teaching views twice to see whether a candidate born at 2048 dims is accepted; the second round is not new data. | 24 öğretim görüntüsünü iki kez oynatır; 2048 boyutta doğan adayın kabul edilip edilmediğini görmek için. İkinci tur gerçek yeni veri değildir. |
| `nra2048_ikinci_tur.json` | Result of `nra2048_ikinci_tur.py`. | `nra2048_ikinci_tur.py` sonucu. |
| `olc.py` | *ölç* = measure. Measurement rig of the 0.2 extensions (NRA only, no example memory): phone sequence and multi-object unnamed/named teaching. Mode `gelistirme` (development) or `sinama` (test); writes `olc_<mode>.json`. | 0.2 uzantılarının ölçüm düzeneği (örnek belleği yok, yalnız NRA): telefon dizisi ve çok nesne adsız/adlı öğretim. Kip `gelistirme` ya da `sinama`; `olc_<kip>.json` yazar. |
| `olc_gelistirme.json`, `olc_gelistirme.log` | Development-set result and console output of `olc.py`. | `olc.py` geliştirme kümesi sonucu ve konsol çıktısı. |
| `olc_sinama.json`, `olc_sinama.log` | Final test-set result and console output of `olc.py`. | `olc.py` final sınama sonucu ve konsol çıktısı. |
| `olc_duzenek.py` | *düzenek* = setup/rig. Combined answer of the real application (example memory + NRA) with named teaching; arms 0.1.0 and 0.2. Writes `olc_duzenek_<npz name>.json`. | Gerçek uygulamanın birleşik cevabı (örnek belleği + NRA), adlı öğretim; 0.1.0 ve 0.2 kolları. `olc_duzenek_<npz adı>.json` yazar. |
| `olc_duzenek_cok_nesne.json`, `olc_duzenek_cok_nesne_sinama.json` | Results of `olc_duzenek.py` on the development and test sets. | `olc_duzenek.py` geliştirme ve sınama kümesi sonuçları. |
| `ornek_bellegi_olcum.py` | *örnek belleği ölçüm* = example-memory measurement. Phone sequence with the example memory on (combined setup); setups D, E, F (named/unnamed, 64/2048). | Örnek belleği açıkken (birleşik düzenek) telefon dizisi; D, E, F düzenekleri (adlı/adsız, 64/2048). |
| `ornek_bellegi_olcum.json` | Result of `ornek_bellegi_olcum.py`. | `ornek_bellegi_olcum.py` sonucu. |
| `ozet.py` | *özet* = summary. Shortens the output of `olc.py` read from stdin into brief lines. | `olc.py` çıktısını (stdin) kısa satırlara indirir. |
| `p1_on_olcum.py` | *ön ölçüm* = pre-measurement. P1 pre-measurement: nearness to a concept's stored examples added as an outer layer on top of NRA recognition; fixed rule, not tuned. | P1 ön ölçümü: kavramın saklı örneklerine yakınlık, NRA tanımasına dış katman olarak eklenir; kural ayarlanmadı. |
| `p1_on_olcum.json` | Result of `p1_on_olcum.py`. | `p1_on_olcum.py` sonucu. |
| `p4_sentetik.py` | *sentetik* = synthetic. Effect of P4 in the synthetic world, development seeds only (1000, 1001); arms 0.1.0, P4, P4a; scored with the comparison protocol's scorer. Arguments: `<K> <n_enc> [seeds]`. | P4'ün sentetik dünyadaki etkisi, yalnızca geliştirme tohumları (1000, 1001); 0.1.0, P4, P4a kolları; karşılaştırma protokolünün puanlayıcısı kullanılır. |
| `p4_sentetik_100.json`, `p4_sentetik_100.log` | Result and console output for 100 categories. | 100 kategori için sonuç ve konsol çıktısı. |
| `p4_sentetik_1000.json`, `p4_sentetik_1000.log` | Result and console output for 1000 categories. | 1000 kategori için sonuç ve konsol çıktısı. |

**More / Daha fazlası:** [EN-Code-Guide](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/EN-Code-Guide) · [EN-Reproducing-Experiments](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/EN-Reproducing-Experiments) · [TR-Kod-Rehberi](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/TR-Kod-Rehberi) · [TR-Deneyleri-Yeniden-Uretme](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/TR-Deneyleri-Yeniden-Uretme)
