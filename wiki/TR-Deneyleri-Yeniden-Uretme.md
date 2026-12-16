# Deneyleri Yeniden Üretme

Bu sayfa depodaki raporların dayandığı deneylerin nasıl yeniden koşulacağını anlatır: giriş noktaları ve argümanları, tohum kuralları, çıktıların yazıldığı yerler, karşılaştırma protokolünün iş akışı, bağımsız denetim betikleri ve 0.2 ölçüm betikleri. Komut biçimleri kaynak dosyaların argüman ayrıştırıcılarından ve belge dizelerinden alınmıştır. Bu wiki yazılırken gerçekten çalıştırılanlar ayrıca belirtilmiştir: hızlı deney takımı ve özet tablosu, çekirdek ve karşılaştırma sınamaları. Tam deneyler çok çekirdekli bir makinede saatler sürer ve bazıları depoda bulunmayan dosyalara dayanır. Sonuçlar bir araştırma prototipinin simülasyon ölçümleridir (TRL 3); yorumları [[Sonuçlar ve Değerlendirme|TR-Sonuclar-ve-Degerlendirme]] sayfasındadır.

## Başlamadan önce

- Bütün komutlar depo kökünden çalıştırılır. Kurulum: [[Kurulum ve Testler|TR-Kurulum-ve-Testler]].
- **Saklanan sonuçların üzerine yazmayın.** Çoğu yürütücü varsayılan olarak `results/…` altına yazar ve var olan dosyaları kullanır ya da üzerine yazar. Yeniden üretirken `--out` ile boş bir klasör verin (aşağıdaki örneklerde `yeniden/…`). Karşılaştırma yürütücüsünün çıktı yolu sabittir; onu deponun ayrı bir kopyasında koşun.
- Windows'ta Türkçe çıktılar için `PYTHONIOENCODING=utf-8` ayarlayın. Karşılaştırma koşuları `PYTHONDONTWRITEBYTECODE=1` ile yapılmıştır (protokol Ek C-16).
- Yürütücüler `ProcessPoolExecutor` ile süreç havuzu kullanır; işçi sayısı belleği ve süreyi doğrudan etkiler. Karşılaştırma yürütücüsü ve kolların bazıları `OMP_NUM_THREADS` vb. değişkenleri 1'e ayarlar (her süreç tek iş parçacığı).

## Tohum kuralları

Şartname Bölüm 15.5'e göre parametreler geliştirme tohumlarında seçilir, sınama ayrı tohumlarda yapılır ve sınama tohumları bir kez koşulur. Kodda tohum kümeleri sabittir; birkaç yürütücü aşamaya uymayan tohumu reddeder (`envelope_dyn_exp._check_seed`, `src/comparison/seeds.py`).

| Küme | Tohumlar | Kullanan |
|---|---|---|
| Geliştirme | 1000–1003 | Parametre seçimi (`results/dev_tuning/`), `coverage`, `lift_bounds`, `search_arm_exp dev`, `envelope_dyn_exp dev`, karşılaştırmanın geliştirme aşaması, `experiments/v02-measurements/p4_synthetic.py` |
| Ana sınama | 2000–2004 | `nra.experiments` (`TEST_SEEDS`); simülasyon raporundaki sayılar |
| Arama kolu sınaması | 3000–3004 | `search_arm_exp test` |
| Zarf güncelleme sınaması | 4000–4004 | `envelope_dyn_exp test`, `experiments/independent-checks/verify_envdyn_merges.py` |
| Birim sınamaları | Ayrılmış kümelerin dışında (simülasyon raporu: 3001–7003 aralığında) | `tests/` |
| Karşılaştırma: duman | 801–803 | `src/comparison/smoke/` (sonuç değildir) |
| Karşılaştırma: birim | 810–829 | `src/comparison/tests/` |
| Karşılaştırma: yeni sınama | 9000–9009 (bir kez); yedek 9100–9109 | Karşılaştırmanın sınama aşaması |

Karşılaştırma protokolü görülmüş tohumları (2000–2004, 3000–3004, 4000–4004) kullanmaz; yalnızca 2000, düzeneğin doğru kurulduğunu görmek için saklanan iki sonucun birebir üretiminde kullanılır.

## Ana deney takımı: `nra.experiments`

[`src/nra/experiments.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/experiments.py), şartname Bölüm 15'in deneyleri.

```bash
python -m nra.experiments --out yeniden/run_full --workers 8
python -m nra.experiments --out yeniden/quick --quick --workers 4
python -m nra.experiments --out yeniden/hops --suite hops
python -m nra.report yeniden/run_full > yeniden/run_full/summary.md
```

| Argüman | Anlamı |
|---|---|
| `--out` | Çıktı klasörü (her iş için `<iş>.json`, ayrıca `meta.json` ve `progress.log`) |
| `--quick` | Kısa sürüm: tek tohum (2000), 4 iş (kurulmuş 100 ve 1.000 kavram, 100 kategoride 3.000 karşılaşmalık öğrenme, eski bilginin korunması) |
| `--workers` | Süreç sayısı; verilmezse işlemci sayısının 2 eksiği |
| `--only` | Virgülle ayrılmış iş türleri, örneğin `constructed,learned` |
| `--suite hops` | Yalnızca iki atlama sayımı (kurulmuş graflar) |

Tam takımın işleri: kurulmuş graflar N ∈ {100, 1.000, 10.000} kavram × 5 tohum; öğrenilmiş graflar 100 kategoride 10.000 karşılaşma × 5 tohum ve 1.000 kategoride 40.000 karşılaşma × 3 tohum; eski bilginin korunması × 3 tohum. Raporda kullanılan çıktılar `results/run_full/` (`summary.md` dahil) ve `results/hops_merged/` altındadır. [`src/nra/report.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/report.py) bir klasördeki iş JSON'larından özet tabloları Markdown olarak yazar.

**Bu wiki için denendi:** `--quick --workers 4` boş bir klasöre yaklaşık 1 dakikada 4 işi bitirdi; `nra.report` özetinin kurulmuş graf tablosu, saklanan `results/run_full/summary.md`'deki tohum 2000 değerleriyle aynı yapıda çıktı verdi (örneğin 1.000 kavramda eşdeğerlik 1,0000, V_toplam 82,2; protokolün düzenek doğrulamasında da 2000 tohumunda 82,2 değeri beklenir).

Süre: simülasyon raporuna göre öğrenilmiş graf koşuları 20 iş paralelken 100 kategoride 120–210 s, 1.000 kategoride 200–560 s sürmüştür. Tam takımın süresi bu wiki için ölçülmedi; işçi sayısını makinenizin çekirdek ve bellek durumuna göre seçin.

### Diğer `results/` klasörleri

| Klasör | Nasıl üretildi |
|---|---|
| `results/oracle/` | `python results/oracle/oracle_script.py <N> <seed>` — kahin sınır tanısı (dosyanın kendi argüman biçimi) |
| `results/dev_tuning/` | Geliştirme tohumlarında parametre ızgaraları; betikler klasörün içindedir (`dev2.py`, `agg.py`); özet `summary.txt` |

Bu iki klasördeki betikler bu wiki için çalıştırılmadı.

## Ayrı deney kolları

Bu kollar üretim yolunu değiştirmez. Komut biçimleri argüman ayrıştırıcılarından doğrulandı (`--help`); koşuların kendisi bu wiki için tekrarlanmadı.

### Lift alt güven sınırı

```bash
python -m nra.coverage --out yeniden/coverage --seeds 1000 1001 1002 1003
python -m nra.lift_bounds --out yeniden/lift_bounds --seeds 1000 1001 1002 1003
```

İkisi de isteğe bağlı `--scenes` alır; işçi sayısı tohum sayısıdır. Yalnızca geliştirme dünyalarında koşulur. Saklanan çıktılar: `results/coverage/`, `results/lift_bounds/`. Saklanan günlüklere göre her tohum yaklaşık 150–170 s sürmüştür.

### Arama çekirdeği kolu

```bash
python -m nra.search_arm_exp dev  --out yeniden/search_arm --workers 16
python -m nra.search_arm_exp test --out yeniden/search_arm --workers 16
python -m nra.search_arm_exp seen --out yeniden/search_arm --workers 16
python -m nra.search_arm_exp test --out yeniden/search_arm --arms dive
```

- `dev`: geliştirme tohumlarında bölme sayısı G (8 … 128) ve toplu tür boyutu b (2, 4, 8) seçilir; seçim `frozen_choices.json` dosyasına yazılır.
- `test` (3000–3004) ve `seen` (2000–2004): aynı klasördeki `frozen_choices.json`'u okur; önce `dev` koşulmuş olmalıdır. Çıktı: `<aşama>_rows.json`, `<aşama>_summary.md` (`--arms dive` için sonek `_dive`).
- Saklanan seçim: `results/search_arm/frozen_choices.json`.

### Zarf güncelleme kolu

```bash
python -m nra.envelope_dyn_exp dev  --out yeniden/envelope_dyn --workers 10
python -m nra.envelope_dyn_exp test --out yeniden/envelope_dyn --workers 10
```

- Arama kolunun donmuş seçimini (`G`, `b`) `--out` klasörünün **kardeşi** olan `search_arm/frozen_choices.json`'dan okur. Yukarıdaki örnekte bu `yeniden/search_arm/frozen_choices.json` demektir; arama kolu önce aynı üst klasörde koşulmuş olmalıdır (ya da saklanan dosya oraya kopyalanmalıdır).
- `dev` (1000–1003): üç politikayı ölçer, seçimi `frozen_choice.json`'a yazar; dosya zaten varsa koşmayı reddeder.
- `test` (4000–4004): `frozen_choice.json`'u okur, `test_verdict.json` yazar; `test_rows.json` zaten varsa koşmayı reddeder ("sınama tohumları bir kez koşulur").
- Düzenler: S1 (kurulmuş graf, N ∈ {1.000, 10.000}) ve S2 (sıfırdan öğrenilen graf). Saklanan günlüklere göre 10.000 kavramlık S1 işlerinin her biri yaklaşık 930–1.060 s sürmüştür.

## Karşılaştırma protokolü (`src/comparison/`)

Protokol: [`src/comparison/PROTOCOL.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/PROTOCOL.md) (16 Kasım 2026'da onaylandı). Rapor: [`docs/reports/comparison-report.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/reports/comparison-report.tr.md). Kollar: NRA-Ü (üretimdeki kutu zarfı, düzey düzey), NRA-D (sıkı zarf, tur başına en iyi 8 dal), tam arama, COBWEB/CLASSIT, HNSW, COBWEB/CLASSIT + HNSW. Öğrenme akışları: 100 kategori ve 10.000 karşılaşma; 1.000 kategori ve 40.000 karşılaşma.

### Raporu saklanan sonuçlardan yeniden kurmak

Bu en kısa yoldur; deney koşmaz, saklanan ham dosyaları okur:

```bash
python -m pytest src/comparison/tests -q   # 22 birim sınaması
python -m comparison.analysis                 # results/comparison/test/summary.json ve summary.md
python -m comparison.audit                # bağımsız yeniden hesap → test/independent_audit.json
python -m comparison.write_report              # comparison-report.tr.md
```

Uyarılar:

- Bu üç betik depodaki dosyaların **üzerine yazar** (`summary.json`, `experiments/independent-checks.json` ve rapor). Değişiklik görmek için önce bir kopya alın ya da deponun ayrı bir kopyasında çalışın.
- `rapor_yaz` raporu depo **köküne** yazar (`comparison-report.tr.md`); depodaki kopya ise `docs/` altındadır.
- `audit.py` başlıca sayıları çözümleme kodunu kullanmadan ham tohum dosyalarından yeniden hesaplar ve disiplin koşullarını (tohumlar, başarısız iş, dondurma zamanı, dosya özetleri) sınar. Raporun kaydına göre 276 denetimde fark çıkmamıştır.
- Sınama birim sınamaları bu wiki yazılırken `22 passed` verdi (yaklaşık 20 s). `analiz`, `denetim` ve `rapor_yaz` depo dosyalarını değiştirdiği için bu wiki için çalıştırılmadı.

### Koşuları baştan yapmak

Yürütücü: [`src/comparison/run.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/run.py) ve devamı [`run2.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/run2.py). Her iş bir JSON dosyası yazar; var olan dosya yeniden koşulmaz (kaldığı yerden sürer). Çıktılar sabit olarak `results/comparison/<aşama>/` altına yazılır. İşçi sayısı `KARS_ISCI` ortam değişkeniyle verilir (varsayılan 14).

Belge dizelerindeki adımlar, protokoldeki sırayla:

```bash
python -m comparison.run dogrula                                  # düzenek doğrulaması (tohum 2000)
python -m comparison.run arama-nra    gelistirme
python -m comparison.run arama-hnsw1  gelistirme
python -m comparison.run arama-hnsw2  gelistirme
python -m comparison.run ogrenme-nra  gelistirme <K> <n_enc>
python -m comparison.run cobweb1      gelistirme <K> <n_enc>
python -m comparison.run cobweb2      gelistirme <K> <n_enc>
python -m comparison.run on-sec
python -m comparison.run birlesim     gelistirme <K> <n_enc>
python -m comparison.run dondur
python -m comparison.run arama-nra    sinama
python -m comparison.run sinama-hnsw
python -m comparison.run ogrenme-nra  sinama <K> <n_enc>
python -m comparison.run birlesim     sinama <K> <n_enc>
python -m comparison.run cobweb-ek    sinama <K> <n_enc>
```

`<K> <n_enc>` çiftleri protokoldeki iki akıştır: `100 10000` ve `1000 40000`. Ek olarak `cobweb-ek-izgara` adımı vardır (geliştirmede ek COBWEB ızgarası).

Bilinmesi gerekenler:

- **Birleşim adımı NRA'nın kaydedilmiş durumlarını okur.** Öğrenme işi bu durumları `results/comparison/<aşama>/durum/*.pkl` olarak kaydeder; bu dosyalar depoda yoktur. Saklanan sonuçların yanında birleşimi yeniden koşmak için önce aynı aşamanın `ogrenme-nra` adımı koşulmalıdır. Öğrenme JSON'u zaten varsa iş atlanacağından, durumu yeniden üretmek için o işin JSON'unu kopya depodan kaldırmanız gerekir.
- **`dondur` bir kez çalışır.** `results/comparison/frozen_choices.json` varken "dondurulmuş seçimler değiştirilemez" hatasıyla durur. Dosya `src/nra/` ve `src/comparison/` kaynaklarının SHA-256 özetlerini de içerir; 0.2 uzantıları sonradan `src/nra/` altına eklendiği için şimdiki kaynakların özetleri dondurma anındakilerle aynı olmayabilir. Bu wiki için karşılaştırılmadı.
- **Süre.** Protokolün tahmini toplam koşu süresi 16 çekirdek ve 64 GB bellekli bir makinede yaklaşık 2,5–4 saattir. Saklanan sınama günlüklerine göre 5 işçiyle NRA öğrenme işleri tohum başına 100 kategoride yaklaşık 70 s, 1.000 kategoride 110–160 s; birleşim işleri 100 kategoride 270–320 s sürmüştür.
- Çapraz denetim (`src/comparison/crosscheck/`) isteğe bağlı paketlere ihtiyaç duyar; bkz. [[Kurulum ve Testler|TR-Kurulum-ve-Testler]].

## Bağımsız denetim betikleri (`experiments/independent-checks/`)

Rapordaki iddiaları ayrı yazılmış kodla yeniden hesaplayan betikler. Doğrudan dosya olarak çalıştırılırlar (`python experiments/independent-checks/<betik>.py …`) ve sonuçlarını **kendi klasörlerine** `out_*.json` olarak yazar; saklanan çıktıların üzerine yazmamak için deponun bir kopyasında çalıştırın. Aşağıdaki argüman biçimleri betiklerin belge dizelerinden alınmıştır; betikler bu wiki için çalıştırılmadı.

| Betik | Argümanlar | Ne denetler |
|---|---|---|
| `verify_nra.py` | `repro <tür> <N> <seed> [n_enc]` · `size <N> <seed>` · `dag` · `alpha` | Saklanan deney JSON'unun şimdiki kodla yeniden üretimi; bağımsız kanıt + bağımsız tam arama + atlama sayımı; çok ebeveynli DAG'da tek sayım (INV-7); büyüme üsleri |
| `verify_owner.py` | — | Çok elemanlı `M`'de kanonik sahip |
| `verify_envelope.py`, `verify_envelope2.py`, `verify_envelope3.py` | `<N> <seed>` ya da `alpha` (v3) | Zarf sıkılığı ve fonksiyonel zarfın güvenliği |
| `verify_hybrid.py`, `verify_hybrid_order.py`, `verify_bestfirst_budget.py` | `<N> <seed>` ya da `table` | Arama sırası karşılaştırmaları ve bütçeli rejim |
| `verify_search_arm.py`, `compare_search_arm.py`, `verify_dive.py` | `<N> <seed>` | Arama çekirdeği kolunun sonuçları |
| `verify_envelope_dyn.py` | `verdict` · `repro S1\|S2 <N> <seed>` · `s1 <N> <seed> [n_enc]` · `s2 <seed> [n_enc]` | Zarf güncelleme kolunun kararı ve yeniden üretimi |
| `verify_envdyn_merges.py` | `[tohumlar]` (varsayılan 4000–4004) | Sınama koşularında birleştirme sayısı |
| `verify_lift_bounds.py` | `abc` · `D <seed>` | Lift sınırları |
| `lift_coverage.py`, `lift_bounds_preview.py`, `verify_selection.py` | — | Kapsama ön denetimleri, seçim |
| `verify_scene_counts.py` | `<seed>` | Sahne sayaçları (taslak 14.9 için ölçüm) |
| `verify_comparison_matching.py` | `[işçi] [K] [n_enc] [yalniz_nra]` | Karşılaştırmanın eşleme kuralı (yalnızca geliştirme tohumları) |
| `verify_comparison_root_lock.py`, `verify_comparison_selection.py` | — | Karşılaştırmanın kök kilidi ve seçim kuralı |

## 0.2 ölçümleri (`experiments/v02-measurements/`)

0.2 iyileştirme paketinin (P1–P6) ölçümleri. Kabul ölçütleri ve geliştirme/sınama kümelerinin SHA-256 özetleri ölçümden önce [`STAGE0_freeze.json`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/experiments/v02-measurements/STAGE0_freeze.json) dosyasına yazılmıştır. Betikler canlı kamera belleğine dokunmaz; sonuçlarını klasörün içine yazar. Bu wiki için çalıştırılmadı.

| Betik | Argümanlar | Gereken veri | Çıktı |
|---|---|---|---|
| `p4_synthetic.py` | `<K> <n_enc> [tohumlar]` (yalnızca 1000–1003) | Yok (sentetik dünya) | `p4_sentetik_<K>.json` |
| `multi_object_generate.py` | `<çıktı.npz> [BASE]` (0: geliştirme, 7: sınama) | ResNet-50 ağırlıkları | `cok_nesne*.npz` |
| `multi_object_exam.py` | `<npz> <çıktı>` | `cok_nesne*.npz` | Sınav sonucu |
| `measure.py` | `gelistirme\|sinama [kollar]` | `phone_regression.npz` ve `cok_nesne*.npz` | `olc_<aşama>.json` |
| `measure_demo.py` | `<npz>` | `cok_nesne*.npz` | Uygulamanın birleşik cevabı, 0.1.0 ve 0.2 kolları |
| `p1_pre_measurement.py`, `nra2048_measurement.py`, `nra2048_second_round.py`, `sample_memory_measurement.py` | — | `phone_regression.npz` (ve bazıları `cok_nesne*.npz`) | JSON ve günlükler |
| `calibration_wide.py` | `<vekil_gösterimler.npz> <çıktı klasörü>` | Vekil gösterimler | 128 ve 256 boyutlu kalibrasyon |
| `summary.py` | stdin | `measure.py` çıktısı | Kısa satırlar |

Özel telefon kaydı (`apps/webcam-demo/test_data/phone_regression.npz`) ve `cok_nesne*.npz` depoda yoktur. Sentetik nesne dosyaları `multi_object_generate.py` ile yeniden üretilebilir (ResNet ağırlıkları gerekir); yeniden üretilen dosyanın `STAGE0_freeze.json`'daki özetlerle aynı çıkıp çıkmadığı denenmedi. Telefon kaydına dayanan ölçümler kayıt olmadan yeniden üretilemez. Belge dizesine göre `p4_synthetic.py`'nin 1.000 kategorilik koşusu 0.1.0'da 141 s, P4 açıkken 806 s sürmüştür.

## Çıktıların özeti

| Deney | Saklanan çıktı | Rapor |
|---|---|---|
| Ana takım | `results/run_full/`, `results/hops_merged/` | [Simülasyon raporu](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/reports/v0.1-simulation-report.tr.md) |
| Kahin, geliştirme ızgaraları | `results/oracle/`, `results/dev_tuning/` | Simülasyon raporu |
| Lift sınırı | `results/coverage/`, `results/lift_bounds/` | Simülasyon raporu |
| Arama ve zarf güncelleme kolları | `results/search_arm/`, `results/envelope_dyn/` | Simülasyon raporu |
| Karşılaştırma | `results/comparison/` | [Karşılaştırma raporu](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/reports/comparison-report.tr.md) |
| Bağımsız denetim | `experiments/independent-checks/out_*.json` | Simülasyon ve karşılaştırma raporları |
| 0.2 ölçümleri | `experiments/v02-measurements/*.json`, `*.log` | [İyileştirme önerisi](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/reports/v0.2-improvement-proposal.tr.md) |
| Sınama çıktıları | `docs/management-review/test-output-pytest.txt`, `test-output-unittest.txt` | [Kanıt defteri](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/management-review/NRA_EVIDENCE_REGISTER.md) |

## Ayrıca bakınız

- [[Kurulum ve Testler|TR-Kurulum-ve-Testler]] — bağımlılıklar, sınamalar, depoda olmayan dosyalar
- [[Kod Rehberi|TR-Kod-Rehberi]] — modüllerin ve betiklerin görevleri
- [[Sonuçlar ve Değerlendirme|TR-Sonuclar-ve-Degerlendirme]] — ölçülen sonuçlar
- [[Şartname ve Değişmezler|TR-Sartname-ve-Degismezler]] — Bölüm 15.5 tohum kuralı ve onay kuralı
- [[Durum ve Sınırlılıklar|TR-Durum-ve-Sinirliliklar]]
- [[Kaynaklar|TR-Kaynaklar]]
- [[Ana Sayfa|TR-Ana-Sayfa]]
