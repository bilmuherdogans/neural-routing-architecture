# NRA v0.1 — deney özeti (otomatik)

### Kesin rejim — kurulmuş graflar (tohum başına 300 sorgu; ortalama ± tohumlar arası ss)

| N kavram | tohum | INDEX | eşdeğerlik | b aynı (tanınan) | V_kavram | V_dizin | V_toplam | V/N | mesaj | atlama | tam arama V |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 100 | 5 | 0 ± 0 | 1.0000 | 1.0000 | 8.8 ± 2.9 | 0.0 ± 0.0 | 8.8 ± 2.9 | 0.088 | 21.8 ± 7.7 | 33.9 ± 13.1 | 100 |
| 1000 | 5 | 6 ± 1 | 1.0000 | 1.0000 | 68.3 ± 7.9 | 4.1 ± 0.1 | 72.4 ± 7.9 | 0.072 | 186.7 ± 21.1 | 441.7 ± 62.7 | 1000 |
| 10000 | 5 | 26 ± 6 | 1.0000 | 1.0000 | 622.2 ± 22.6 | 20.0 ± 1.9 | 642.1 ± 23.0 | 0.064 | 1680.3 ± 61.6 | 5819.6 ± 226.5 | 10000 |

Mesaj türlerine göre sorgu başına ortalama — mesaj / atlama (kesin rejim; 6.3):

| N | RECOGNIZE | REPORT | EXPAND | EVALUATE | REPORT_EVAL | ALREADY_VISITED |
|---|---|---|---|---|---|---|
| 100 | 8.8 / 8.8 | 8.8 / 18.2 | 4.2 / 7.0 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| 1000 | 72.4 / 72.4 | 72.4 / 247.9 | 41.9 / 121.4 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |
| 10000 | 642.1 / 642.1 | 642.1 / 3340.8 | 396.0 / 1836.7 | 0.0 / 0.0 | 0.0 / 0.0 | 0.0 / 0.0 |

Ampirik büyüme üssü V(N) ≈ a·N^α (tohum başına log–log uydurma; aralık: ortalama ± ss, n=5 tohum; yalnızca sınanan 100–10000 aralığı için geçerli):

| ölçü | α | a (havuzlanmış) |
|---|---|---|
| V_total | 0.942 ± 0.070 | 0.11 |
| V_concept | 0.935 ± 0.070 | 0.11 |
| messages | 0.954 ± 0.074 | 0.26 |
| hops | 1.129 ± 0.077 | 0.18 |

Ardışık ölçekler arasındaki yerel eğim (V_toplam): 100→1000: 0.917, 1000→10000: 0.948

### Bütçeli rejim — Recall@1 (tam aramaya göre, bilinen kavram sorguları) ve maliyet

Bütçe gösterimi `ilk→üst`: kısmi kalan sorgu bütçe 2 katına çıkarılarak üst sınıra kadar baştan yinelenir; yinelemelerin ziyaretleri toplama dahildir.

| N | bütçe | Recall@1 | V_toplam | mesaj | atlama | deneme sayısı |
|---|---|---|---|---|---|---|
| 100 | kesin (∞) | 1.000 | 8.8 | 21.8 | 33.9 | 1.00 |
| 100 | 32->32 | 1.000 ± 0.000 | 9.2 ± 3.0 | 22.9 ± 7.9 | 36.1 ± 13.5 | 1.00 |
| 100 | 64->64 | 1.000 ± 0.000 | 9.2 ± 3.0 | 22.9 ± 7.9 | 36.1 ± 13.5 | 1.00 |
| 100 | 128->128 | 1.000 ± 0.000 | 9.2 ± 3.0 | 22.9 ± 7.9 | 36.1 ± 13.5 | 1.00 |
| 100 | 8->64 | 1.000 ± 0.000 | 14.0 ± 7.0 | 34.4 ± 17.5 | 52.3 ± 28.2 | 1.54 |
| 100 | 16->256 | 1.000 ± 0.000 | 9.9 ± 4.4 | 24.7 ± 11.5 | 39.1 ± 19.9 | 1.04 |
| 100 | 32->1024 | 1.000 ± 0.000 | 9.2 ± 3.0 | 22.9 ± 7.9 | 36.1 ± 13.5 | 1.00 |
| 1000 | kesin (∞) | 1.000 | 72.4 | 186.7 | 441.7 | 1.00 |
| 1000 | 32->32 | 0.047 ± 0.008 | 32.1 ± 0.1 | 76.9 ± 0.6 | 130.6 ± 2.3 | 1.00 |
| 1000 | 64->64 | 0.491 ± 0.193 | 61.0 ± 2.3 | 154.3 ± 5.7 | 334.1 ± 16.0 | 1.00 |
| 1000 | 128->128 | 1.000 ± 0.000 | 72.7 ± 8.3 | 187.2 ± 21.9 | 442.3 ± 64.4 | 1.00 |
| 1000 | 8->64 | 0.491 ± 0.193 | 117.1 ± 2.3 | 285.3 ± 5.7 | 535.8 ± 19.6 | 4.00 |
| 1000 | 16->256 | 1.000 ± 0.000 | 163.2 ± 22.0 | 407.1 ± 56.1 | 852.5 ± 141.2 | 3.66 |
| 1000 | 32->1024 | 1.000 ± 0.000 | 147.2 ± 22.0 | 371.0 ± 56.1 | 803.4 ± 139.9 | 2.66 |
| 10000 | kesin (∞) | 1.000 | 642.1 | 1680.3 | 5819.6 | 1.00 |
| 10000 | 32->32 | 0.001 ± 0.002 | 32.0 ± 0.0 | 74.8 ± 0.6 | 124.3 ± 2.4 | 1.00 |
| 10000 | 64->64 | 0.001 ± 0.002 | 64.0 ± 0.0 | 146.2 ± 1.6 | 267.6 ± 1.2 | 1.00 |
| 10000 | 128->128 | 0.012 ± 0.008 | 128.2 ± 0.1 | 307.1 ± 1.4 | 685.8 ± 8.7 | 1.00 |
| 10000 | 8->64 | 0.001 ± 0.002 | 120.0 ± 0.0 | 274.2 ± 2.7 | 462.0 ± 3.2 | 4.00 |
| 10000 | 16->256 | 0.044 ± 0.009 | 496.5 ± 0.3 | 1192.5 ± 1.9 | 2777.4 ± 41.5 | 5.00 |
| 10000 | 32->1024 | 1.000 ± 0.000 | 1563.2 ± 43.3 | 3958.8 ± 111.1 | 12055.7 ± 321.5 | 5.87 |

### Bileşen çıkarma (kesin rejim, 150 sorgu)

b aynı = tam aramayla aynı b, NO_MATCH sorguları DAHİL (B-1: eşik altında b yola bağlıdır).

| N | tam model V | tam model b aynı | s_min=0 V | s_min=0 b aynı | INDEX yok V | INDEX yok mesaj | INDEX yok ENTRY tablo boyu |
|---|---|---|---|---|---|---|---|
| 100 | 8.8 ± 2.9 | 0.987 | 8.5 ± 2.9 | 0.989 | 8.8 ± 2.9 | 21.8 ± 7.6 | 5 ± 0 |
| 1000 | 72.4 ± 7.9 | 1.000 | 70.0 ± 8.3 | 1.000 | 68.2 ± 8.3 | 174.5 ± 22.3 | 16 ± 0 |
| 10000 | 642.1 ± 23.0 | 1.000 | 619.9 ± 24.9 | 1.000 | 620.0 ± 25.3 | 1614.7 ± 66.5 | 50 ± 0 |

Gerçek kategori doğruluğu (kurulmuş = dünyanın gerçek hiyerarşisinden kurulan graf; üst sınır referansı): N=100: 0.855 ± 0.048, N=1000: 0.821 ± 0.021, N=10000: 0.809 ± 0.016

### Öğrenilmiş graflar (sınama dünyaları)

| gerçek kategori | tohum | karşılaşma | öğrenilen kavram | INDEX | kök | derinlik | DCR | son durumda yinelenen | kavramı olan kategori | doğruluk (b, katı) | doğruluk (raporlanan, esnek) | yanlış mevcut oranı |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 100 | 5 | 10000 | 86.4 ± 5.7 | 5.0 ± 1.2 | 22.2 ± 5.6 | 3.4 ± 0.9 | 0.497 ± 0.024 | 38.8 ± 5.5 | 47.4 ± 3.4 | 0.397 ± 0.045 | 0.462 ± 0.078 | 0.869 ± 0.133 |
| 1000 | 3 | 40000 | 124.7 ± 31.0 | 5.3 ± 2.1 | 19.7 ± 6.5 | 4.3 ± 0.6 | 0.305 ± 0.055 | 24.3 ± 3.5 | 100.0 ± 27.7 | 0.070 ± 0.039 | 0.086 ± 0.050 | 0.979 ± 0.010 |

| gerçek kategori | kesin eşdeğerlik | V_toplam (son) | mesaj (son) | Recall@1 (16→256) | V (16→256) | bölgeler (güçlü/belirsiz/açıklanamayan) | yapısal işlemler | reddedilen yayın |
|---|---|---|---|---|---|---|---|---|
| 100 | 1.0000 | 7.9 ± 1.1 | 18.8 ± 3.1 | 1.000 ± 0.000 | 8.4 ± 1.0 | 0.85/0.06/0.09 | birth=86.8, promotion=0.8, retire=8.2 | 0 |
| 1000 | 1.0000 | 8.8 ± 2.4 | 20.7 ± 5.1 | 1.000 ± 0.000 | 10.5 ± 2.0 | 0.49/0.02/0.49 | birth=124.3, promotion=0.7, retire=151.3 | 0 |

Öğrenme maliyeti ve bellek (karşılaşma başına / son durum):

| gerçek kategori | CONFIRM/karş. (mesaj / atlama) | PROTOTYPE_UPDATE/karş. | gölge değerlendirme/karş. | pekiştirme mesajı/karş. | süre (sn/1000 karş.) | havuz | çözülmemiş | olay | kayıplar |
|---|---|---|---|---|---|---|---|---|---|
| 100 | 2.14 ± 0.40 / 9.50 ± 2.89 | 3.24 ± 0.56 | 1.58 ± 0.39 | 29.1 ± 15.8 | 17.5 ± 3.4 | 3932 ± 282 | 86 ± 53 | 893 ± 40 | episode_evicted=1444, pool_stale_dropped=463, reservoir_evicted=2695, reservoir_merge_overflow=26, reservoir_not_stored=2594, unresolved_quota=153, unresolved_timeout=119 |
| 1000 | 1.30 ± 0.72 / 6.32 ± 4.29 | 1.92 ± 1.03 | 2.15 ± 0.69 | 19.3 ± 12.2 | 10.4 ± 4.8 | 6420 ± 1735 | 24 ± 12 | 1548 ± 488 | episode_evicted=20811, pool_stale_dropped=442, reservoir_evicted=6148, reservoir_not_stored=26439, unresolved_quota=63, unresolved_timeout=473 |

INDEX terfi oranı (ikincil ölçüt): N=100: terfi 0.8 / sınama 17.2 / kurulan INDEX 5.8; N=1000: terfi 0.7 / sınama 34.7 / kurulan INDEX 6.0

Öğrenme sırasında sorgu başına ziyaretin öğrenilen kavram sayısına göre büyümesi (bütün öğrenme eğrisi noktaları, 14–145 kavram): α ≈ 0.958

### Eski bilginin korunması (erken tanıtılan %30 kategori; kategoriler akışın ilk yarısına yayılarak tanıtılır)

| karşılaşma | kavram | doğruluk (b, katı) | doğruluk (raporlanan, esnek) |
|---|---|---|---|
| 3000 | 40.3 ± 6.7 | 0.564 ± 0.127 | 0.735 ± 0.072 |
| 6000 | 58.3 ± 3.1 | 0.531 ± 0.055 | 0.611 ± 0.055 |
| 9000 | 72.3 ± 0.6 | 0.469 ± 0.104 | 0.508 ± 0.108 |
| 12000 | 87.3 ± 0.6 | 0.472 ± 0.091 | 0.523 ± 0.093 |

Başarısız iş yok.

