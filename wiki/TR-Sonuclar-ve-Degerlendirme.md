# Sonuçlar ve Değerlendirme

Bu sayfa NRA için bugüne kadar ölçülen sonuçları, sayının geldiği dosyayla birlikte toplar. Sonuçlar dört gruptadır: v0.1 simülasyonu (sentetik dünyalar), COBWEB/CLASSIT ve HNSW ile önceden yazılmış protokolle karşılaştırma (sentetik), v0.2 uzantıları (sentetik görüntü sınavı) ve gerçek kamera denemeleri (tek oturumlar). Kısa hüküm: yönlendirme sınanan bütün sorgularda doğru çalışıyor; ad verilerek öğretim belirgin kazanç sağlıyor; ama NRA'nın yerleşik yöntemlerden daha iyi olduğu **gösterilmedi** ve ad verilmeden öğrenme zayıf. Gruplar farklı koşullarda ölçüldü; sayıları birbirine doğrudan bağlamayın.

Köşeli ayraçtaki kimlikler (örneğin [D-05]) [`docs/management-review/NRA_EVIDENCE_REGISTER.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/management-review/NRA_EVIDENCE_REGISTER.md) dosyasındaki kanıt satırlarıdır. Yeniden üretim için: [[Deneyleri Yeniden Üretme|TR-Deneyleri-Yeniden-Uretme]].

---

## 0. Okuma kuralları

| Kanıt grubu | Veri | Tekrar | Güven |
|---|---|---|---|
| A. v0.1 simülasyonu | Sentetik dünyalar, 16 elle tanımlı özellik | 5 sınama tohumu (2000–2004), öğrenmede 5 ve 3 | Yüksek |
| B. Karşılaştırma | Aynı sentetik dünyalar | 10 sınama tohumu (9000–9009), tek kullanım | Yüksek |
| C. v0.2 uzantıları | ResNet-50'den geçirilmiş sentetik nesne biçimleri (48 + 12) | Tek koşu, tek akış sırası | Orta |
| D. Gerçek kamera | Masa başı, tek kullanıcı | Her biri tek oturum | Düşük |

- "Doğruluk" her yerde aynı şey değildir. Sentetik dünyada "gerçek kategori doğruluğu" (katı) bir kavramı **çoğunluk eşleme kuralıyla** bir kategoriye bağlar (Bölüm 2.3). Görüntü sınavında doğruluk, adın doğru verilmesidir.
- Sentetik sonuçlar gerçek veriye genellenemez ([`docs/reports/comparison-report.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/reports/comparison-report.tr.md), Bölüm 7).

---

## 1. v0.1 simülasyonu

Kaynak: [`docs/reports/v0.1-simulation-report.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/reports/v0.1-simulation-report.tr.md) (Bölüm 1, 8, 9); ham çıktılar `results/run_full/` (`summary.md` ve JSON). Şartname 0.1.0, parametreler donmuş; sınama dünyalarında hiçbir parametre ayarlanmadı.

### 1.1 Kesinlik: tam aramayla aynı sonuç [D-01]

Kesin rejimde (bütçe sınırsız) NRA'nın sonucu, bütün kavramlara tek tek bakan tam aramayla karşılaştırıldı.

| Graf | Kavram | Tohum × sorgu | Eşdeğer |
|---|---|---|---|
| Kurulmuş (DAG) | 100 | 5 × 300 | 1500 / 1500 |
| Kurulmuş | 1.000 | 5 × 300 | 1500 / 1500 |
| Kurulmuş | 10.000 | 5 × 300 | 1500 / 1500 |
| Öğrenilmiş, 100 kategorili dünya | 79–92 | 5 × 200 | 1000 / 1000 |
| Öğrenilmiş, 1.000 kategorili dünya | 89–145 | 3 × 200 | 600 / 600 |
| **Toplam** | | | **6100 / 6100** |

Kaynak: simülasyon raporu Bölüm 8; `results/run_full/constructed_*.json` (`exact.equivalent_rate = 1.0`).

### 1.2 Ölçekleme: ziyaret ve atlama [D-02]

Kesin rejim, kurulmuş graflar, 5 tohum ortalaması (simülasyon raporu 9.1):

| Kavram | Sorgu başına ziyaret | Tam aramaya oranı | Atlama (birleştirmesiz) | Atlama (tam birleştirmeli) |
|---|---|---|---|---|
| 100 | 8,8 | %8,8 | 33,9 | 30,7 |
| 1.000 | 72,4 | %7,2 | 441,7 | 302,3 |
| 10.000 | 642,1 | %6,4 | 5.819,6 | 2.916,2 |

- Ziyaretin büyüme üssü **α = 0,94 ± 0,07**: tam aramadan çok az, ama kavram sayısıyla neredeyse doğrusal büyüyor.
- Kontrol mesajlarının atlama üssü **1,13 ± 0,08** (birleştirmesiz, dondurulmuş varsayılan): doğrusalın üstünde. Röleler tam birleştirilirse 1,00.
- Aynı protokol gerçek alt ağ maksimumuyla (kahin sınır) α ≈ 0,32 verirdi. Rapora göre darboğaz protokol değil, kutu zarfının gevşekliği.
- **Deney kolu** (bölmeli fonksiyonel zarf, en iyi dal önce; 0.2 taslağında 14.12, onay bekliyor): 10.000 kavramda ziyaret 640'tan **131**'e, üs 0,94'ten 0,74'e iniyor. Bedeli kayıt başına 16,5 kat zarf belleği (rapor Bölüm 1, madde 8).

![G2/G7 Kavram sayısı ve sorgu maliyeti](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/management-review/charts/g2_g7_concept_query_cost.png)

*G2/G7: kurulmuş graflar; kaynak `results/run_full/constructed_*.json`.*

### 1.3 Bütçeli rejim

Hedef "≥ %95 Recall@1, daha düşük maliyet" **üretim kolunda tutmadı**. Örneğin 10.000 kavramda bütçe 128 ile Recall@1 0,012; %100'e ulaşan bütçe (32→1024, yinelemeli) 1.563 ziyaretle kesin rejimden (642) pahalı. Kaynak: simülasyon raporu 9.3.

### 1.4 Artımlı (adsız) öğrenme [D-03, D-04]

| Dünya | Karşılaşma | Öğrenilen kavram | DCR | Doğruluk (katı) | Kaynak |
|---|---|---|---|---|---|
| 100 kategori (5 tohum) | 10.000 | 86,4 ± 5,7 | 0,497 | 0,397 ± 0,045 | Rapor 9.5 |
| 1.000 kategori (3 tohum) | 40.000 | 124,7 ± 31,0 | 0,305 | 0,070 ± 0,039 | Rapor 9.5 |

- Aynı dünyalarda gerçek hiyerarşiden **kurulan** grafın doğruluğu 0,855 (100 kategori). Düşük doğruluk aramadan değil, öğrenilen kavramlardan geliyor.
- DCR ≈ 0,50: doğan kavramların yaklaşık yarısı zaten kavramı olan bir kategori için açılmış (yinelenen kavram).
- 1.000 kategoride karşılaşmaların %49'u açıklanamayan bölgede kaldı.
- Öğrenilmiş graflarda çok ebeveynli kavram hiç oluşmadı [B-15].
- 100 kategori için karşılaştırma raporundaki değer 0,424'tür; fark tohum kümesinden gelir (simülasyon 5 tohum, karşılaştırma 10 ayrı sınama tohumu) — `NRA_TECHNICAL_ASSESSMENT.md` 6.2.

![G8 Öğrenme süreci](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/management-review/charts/g8_learning_process.png)

*G8: kavram sayısı ve ziyaret; ham kayıtta zaman içinde doğruluk eğrisi yok. Kaynak `results/run_full/learned_*.json`.*

### 1.5 Eski bilginin korunması [D-07]

Kategoriler akışın ilk yarısına yayıldı (3 tohum). Erken tanıtılan kategorilerin esnek doğruluğu yeni kategoriler geldikçe **0,735 → 0,523**'e düştü (3.000 → 12.000 karşılaşma). Rapor, bunun bir bölümünü yeni kavramların eski kavramların bölgesini paylaşmasına bağlıyor; kalıcı bozulma olup olmadığı ayrıştırılmadı (rapor 9.7). "Eskiyi bozmadan öğrenir" iddiası bu veriyle desteklenmiyor.

### 1.6 Çağrışım ve lift sınırı [D-08, B-10]

- Lift alt güven sınırının kapsaması nominal %95'in altında: `DIRECT` 0,71, `SUBTREE` 0,86 (yalnızca geliştirme dünyaları; rapor 9.9).
- Çağrışım ve olay belleğinin **yararı** ölçülmedi; şartnamede bunun için bir ölçüt tanımlı değil (rapor 9.8).

### 1.7 Simülasyonun kendi hükmü

> "Birincil hipotez bu deneylerde güçlü biçimiyle desteklenmedi." — `v0.1-simulation-report.tr.md`, Bölüm 1

Kesinlik ve "daha az ziyaret" sağlandı; doğrusal altı büyüme zayıf, koordinasyon maliyeti olumsuz, bütçeli hedef sağlanmadı.

---

## 2. COBWEB/CLASSIT ve HNSW ile karşılaştırma

Kaynak: [`docs/reports/comparison-report.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/reports/comparison-report.tr.md); ham sayılar `results/comparison/test/summary.json`; protokol `src/comparison/PROTOCOL.md`.

### 2.1 Protokol

- **Tabanlar:** COBWEB/CLASSIT (artımlı kavram hiyerarşisi), HNSW (yaklaşık en yakın komşu araması) ve ikisinin birleşimi (COBWEB kavramları üzerinde HNSW).
- **Tabanların doğrulanması:** İki taban bu iş için yazıldı ve koşulardan önce hazır kütüphanelerle çapraz denetlendi. COBWEB kodu `concept_formation` (0.3.9) ile `cutoff = 0` iken birebir aynı ağacı kurdu; HNSW kodu faiss (1.16.0) ile aynı düzeyde sonuç verdi (rapor 2.2).
- **Tohumlar:** geliştirme 1000–1003; sınama 9000–9009, **ilk ve tek kullanım**.
- **Dondurma:** seçimler 16 Kasım 2026, 16:50:12'de donduruldu. Sınamadan sonra hiçbir ayar değiştirilmedi, hiçbir sonuç görülüp yeniden koşulmadı.
- **NRA'nın hiçbir parametresi ayarlanmadı.** NRA, `src/nra/` paketiyle değiştirilmeden koşuldu.
- **Eşikler (koşulardan önce yazıldı):** doğrulukta ± 0,05; maliyet oranında 0,80 ve 1,25; büyüme üssünde ± 0,10.
- **Eşit koşul:** aynı karşılaşmalar aynı sırayla; aynı puanlayıcı (her hiyerarşi NRA biçimli grafa çevrilir ve NRA'nın kanıtıyla puanlanır). Öğrenmede iki okuma: **K1** eşit kavram sayısı (COBWEB ağacı NRA'nın kavram sayısına indirilir), **K2** eşit bellek. Taban NRA'dan çok kaynak kullanamaz.

### 2.2 Hüküm tablosu: öğrenme [D-04, D-05]

10 sınama tohumunun ortalaması ± standart sapma; katı doğruluk.

| Dünya | NRA | COBWEB K1 (eşit kavram) | COBWEB K2 (eşit bellek) | Etiketli referans (çoğunluk eşlemesi) | Protokol hükmü |
|---|---|---|---|---|---|
| 100 kategori, 10.000 karşılaşma | **0,424 ± 0,045** (86 kavram) | 0,543 ± 0,037 | 0,639 ± 0,031 (1.678 kavram) | 0,515 ± 0,036 | **NRA daha kötü** |
| 1.000 kategori, 40.000 karşılaşma | **0,069 ± 0,016** (122 kavram) | 0,115 ± 0,023 | 0,063 ± 0,076 (557 kavram) | 0,497 ± 0,018 | **eşit** (bkz. uyarı) |

**1.000 kategorideki "eşit" etiketi denklik göstermez** (rapor Bölüm 1 ve 3.2):

- K2 ayarındaki COBWEB **10 tohumun 8'inde kökte kilitlendi**: 40.000 karşılaşmanın 39.494–39.928'i kökte kaldı, ağaç kurulamadı. Bu satır çalışan bir COBWEB ağacıyla karşılaştırma değildir.
- K1 okumasında NRA'nın 122 kavramı doğruluğa en çok 0,122 tavanı koyuyor. COBWEB yine 10 tohumun 10'unda NRA'nın üstünde (fark −0,046 [−0,053; −0,039]); fark eşiğin altında kaldığı için "eşit" etiketi aldı.
- Dondurulmuş öteki COBWEB ağacı aynı bellek sınırıyla **0,562 ± 0,024** veriyor (hükme girmez; aynı eşikle "NRA daha kötü").
- Bu ölçekte ayrıca ayarlanan COBWEB aynı bellekle 0,424 ± 0,136 veriyor. Bu eşit koşul değildir; NRA bu ölçekte ayarlanmadı.
- Hüküm "puanlayıcıya bağlı" işaretlidir: COBWEB'in kendi sınıflandırması 0,116 ± 0,077 verir.

![G3 Yöntem karşılaştırması](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/management-review/charts/g3_method_comparison.png)

*G3: kaynak `results/comparison/test/summary.json` (soru1); sınama tohumları 9000–9009.*

![G1 Kategori sayısı ve doğruluk](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/management-review/charts/g1_category_accuracy.png)

*G1: 1.000 kategoride "aynı bellek" COBWEB ayarı 10 tohumun 8'inde ağaç kuramadı.*

### 2.3 Doğruluk sayıları eşleme kuralına bağlıdır

Bu bölümdeki bütün "doğruluk" sayıları, bir kavramı **alt ağına yazılan karşılaşmaların en kalabalık kategorisine** eşleyen çoğunluk kuralıyla ölçüldü. Bu kural sayıları belirgin biçimde etkiler (rapor Bölüm 3.3 ve 7):

- Etiketleri bilen referans, aynı veride **kimlik eşlemesiyle 0,659**, **çoğunluk eşlemesiyle 0,515** alıyor (100 kategori); 1.000 kategoride 0,658'e karşı 0,497.
- Sondaların %28'i (100 kategori) ve %31'i (1.000 kategori) akışta hiç görünmeyen kategorilerden geliyor; bu kuralla öğrenilmiş hiçbir grafta doğru sayılamaz. Bu yüzden doğruluğun üst sınırı 0,721 ve 0,694'tür.
- Kural, çok sayıda küçük düğüm tutan yöntemi ödüllendirir. K2'de COBWEB'in yüksek doğruluğunun bedeli 1.678 kavram ve 0,96 yinelenen kavram oranıdır; NRA'da bu oran 0,43.
- Kural bütün yöntemlere aynı uygulandı. Yine de "NRA %42 doğru" gibi bir sayı, kuralı söylemeden aktarılmamalıdır.

Rapordaki yöntem/veri ayrıştırması: 100 kategoride NRA, aynı kavram sayısındaki COBWEB'in 0,119 altında; düşük doğruluğun **en az 0,119'u yöntemden** geliyor.

### 2.4 Hüküm tablosu: arama maliyeti [D-06]

10.000 kavram, 0,95 Recall@1 noktası (rapor Bölüm 1, madde 5–8):

| Düzen | Skor hesabı / sorgu | HNSW (334) karşısında oran [%95 GA] | Hüküm |
|---|---|---|---|
| NRA-Ü (şimdiki tasarım) | 2.765 | 8,28 [7,92; 8,65] | **NRA daha kötü** |
| NRA-D (deney kolu) | 403 | 1,21 [1,16; 1,26] | Skor hesabında eşit; düğüm açmada NRA daha iyi (0,27). **Birime bağlı** |

- Büyüme üssü (skor hesabı, 100–10.000 kavram): NRA-Ü 0,93, NRA-D 0,57, HNSW 0,33. İki NRA düzeni de HNSW'den daha hızlı büyüyor.
- Kavram başına dizin belleği: NRA-Ü 68, NRA-D 1.112, HNSW 50 sayı. NRA-D, HNSW'ye yetişmek için yaklaşık 22 kat dizin belleği kullanıyor.
- NRA-D'nin düğüm açma sonucu HNSW'nin nasıl sayıldığına bağlı; ikinci HNSW ayarıyla düğüm açma oranı 3,97 (NRA daha kötü).
- **Kesin rejim:** NRA tam aramayla aynı sonucu güvenceyle veriyor; HNSW yaklaşık bir aramadır. HNSW'nin 0,99 noktasına göre kesin rejimin maliyeti: NRA-Ü 2,66 (daha kötü), NRA-D 0,56 (daha iyi). Güvencenin kendisi sayısal hükme girmedi.

### 2.5 Birleşim (COBWEB + HNSW)

| Dünya | Doğruluk farkı (NRA − birleşim) | Skor hesabı oranı | Hüküm |
|---|---|---|---|
| 100 kategori | −0,221 (NRA-Ü), −0,217 (NRA-D) | 0,25 / 0,21 | Ödünleşim |
| 1.000 kategori | 0,002 / 0,005 | 0,35 / 0,27 | NRA daha iyi — ama iki tarafın doğruluğu da çok düşük (0,065 ve 0,063) ve birleşimin ağacı 10 tohumun 8'inde kökte kilitli |

### 2.6 Raporun sonucu

Raporun Bölüm 1'deki sonuç paragrafına göre NRA bu karşılaştırmada var olan yöntemlere doğrulukta üstün gelmedi; büyük kavram kümelerinde arama maliyetinde de üstün gelmedi. NRA'nın öne geçtiği yerler: kesin rejim güvencesi; yüz kavram dolayında sorgu maliyeti; aynı bellekteki COBWEB'e göre çok daha az ve daha az yinelenen kavram. NRA'ya özgü yetenekler (çağrışım, olay belleği, dağıtık çalışma) bu karşılaştırmada ölçülmedi.

---

## 3. v0.2 uzantıları (P1–P6)

Kaynak: [`docs/reports/v0.2-improvement-proposal.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/reports/v0.2-improvement-proposal.tr.md), Bölüm 8; ham sonuçlar `experiments/v02-measurements/measure_test.json`, `measure_development.json`, `measure_demo_multi_object_test.json`, `p4_synthetic_100.json`, `p4_synthetic_1000.json`; önceden yazılmış ölçütler `experiments/v02-measurements/STAGE0_freeze.json`.

**Nasıl ölçüldü:** 48 sentetik nesne + öğretilmemiş 12 yeni nesne. Görüntüler ResNet-50 gözünden geçirildi; nesneler gerçek değil, üretilmiş biçimlerdir. Sınama kümesi ayrı bir katalogdan üretildi ve **bir kez** koşuldu. Ölçülen yalnızca NRA'dır (örnek belleği yok). Tek koşu, tek akış sırası.

### 3.1 Ana sonuç [D-09, D-10]

| Ölçü | 0.1.0 | 0.2 (düzenekteki ayar) |
|---|---|---|
| **Adlı öğretim:** sınama doğruluğu | 0,333 | **0,875** |
| Adlı: nesne başına tek kavram oranı | 0,333 | 1,000 |
| Adlı: yeni nesnede yanlış "tanıyorum" | 0,889 | 0,861 |
| **Adsız öğretim:** sınama doğruluğu | 0,333 | **0,281** |
| Adsız: yeni nesnede yanlış "tanıyorum" | 0,889 | 0,944 |
| Gözlem süresi, ortalama / en uzun (adlı) | 3 ms / 38 ms | 18 ms / 155 ms |

Geliştirme kümesinde: adlı 0,276 → 0,885; adsız 0,276 → 0,234.

![G4 Sürüm karşılaştırması](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/management-review/charts/g4_version_comparison.png)

*G4: kaynak `experiments/v02-measurements/measure_test.json`; tek koşu; 0.1.0 adı kullanamaz, "adlı" sütunundaki 0.1.0 değeri adsız ile aynıdır.*

**Nasıl okunmalı** (`NRA_TECHNICAL_ASSESSMENT.md`, Bölüm 7): 0,33 → 0,88 farkının büyük bölümü, 0.1.0'ın kullanamadığı bir bilginin (adın) kullanılmasından gelir. Bu, "aynı koşulda daha iyi öğrenme" değildir. Aynı koşulda (adsız) 0.2 biraz daha kötüdür. Öğretilmemiş nesneyi reddetme iki sürümde de zayıftır.

### 3.2 Madde madde

| Madde | Ne | Sonuç | Düzenekte |
|---|---|---|---|
| P2 | Ad = "aynı şey" işareti | Geçti (tek kavram oranı 1,00) | açık |
| P3 | Hızlı geçici kavram | Geçti (telefon dizisinde ilk tanıma 5. öğretimde) | açık |
| P4 | Aday kuyruğu | Kısmen (aşağıda) | açık |
| P6 | Güçlü arka plan önseli | Kısmen: telefon geçti; yeni nesnede yanlış tanıma ölçütü aşıldı (0,861) | açık |
| P1 | Kavram içi örnek kanıtı | Geçmedi; adsız akışta zarar | kapalı |
| P5(a), P5(b) | Boyut ağırlığı, girdi genişliği | Geçmedi | kapalı |

**Telefon dizisi** (geliştirme verisi, tek kayıtlı dizi) [D-13]: öğretim sonrası tanınan 7/24 (0.1.0) → 20/24 (0.2 adsız) → 24/24 (0.2 adlı).

**Aday kuyruğu (P4), sentetik dünya** [D-12] — yalnızca geliştirme tohumları:

| Dünya | Tohum | Önce → sonra |
|---|---|---|
| 100 kategori | 1000 | doğruluk 0,454 → 0,518 |
| 100 kategori | 1001 | doğruluk 0,406 → 0,480 |
| 1.000 kategori | 1000 (tek tohum) | açıklanamayan oran 0,613 → 0,057; kavram 94 → 259; doğruluk 0,055 → 0,178; süre 141 sn → 806 sn |

Sınama tohumlarıyla doğrulanmadı. Çok nesneli adsız görüntü sınavında P4'ün kazancı yok (0,333 → 0,333).

![G9 Aday kuyruğu](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/management-review/charts/g9_candidate_queue.png)

*G9: kaynak `experiments/v02-measurements/p4_sentetik_*.json`; yalnızca geliştirme tohumları.*

### 3.3 Uzlaşma kuralı neden kapalı? [D-14]

Kamera uygulamasında ekrandaki cevap örnek belleğinden gelir. `eye_core.py` içindeki `NRA_AGREEMENT_UPGRADE` kuralı açılırsa, örnek belleği ile NRA aynı adı verdiğinde "emin değilim" cevabı "tanıyorum"a yükseltilir. Ölçüm (`measure_demo_multi_object_test.json`, sentetik sınama kümesi, adlı öğretim):

| Ölçü | Kural kapalı (teslim edilen) | Kural açık |
|---|---|---|
| "Tanıyorum" ve ad doğru | 0,531 | 0,870 |
| "Emin değilim" | 0,469 | 0,125 |
| **Yeni nesnede yanlış "tanıyorum"** | **0,028** | **0,472** |

Doğru tanıma artıyor, ama hiç öğretilmemiş nesneye "tanıyorum" deme oranı yaklaşık 17 kat çıkıyor. Bu yüzden kural kapalı teslim edildi; açılması belge sahibinin kararıdır.

---

## 4. Gerçek kamera denemeleri

Hepsi **tek kullanıcının tek oturumlarıdır**. Sonuçlar yön gösterir, hüküm vermez. Kamera görüntüleri ve deney kayıtları kişisel veri olduğu için depoda yoktur.

### 4.1 İlk 12 nesnelik deney (deney modu, 22 Kasım 2026) [D-11]

- **Düzen:** gerçek göz (8766), 0.2 ayarı, adlı öğretim; 12 öğretilen nesne, 72 öğretim; sınavda 47 soru (öğretilenlere 35, öğretilmemiş 6 nesneye 12).
- **Kaynak:** `apps/webcam-demo/deney_kayitlari/deney-20261122-203259.json` (yerel kayıt; depoda yok). Sayılar yönetim değerlendirme paketinden ve G5 grafiğinden alınmıştır.

| | NRA | Örnek belleği |
|---|---|---|
| Öğretilen nesneler, 35 soru: doğru tanıdı | **32** | 30 |
| Öğretilen nesneler: yanlış "tanıyorum" | 3 | 2 |
| Öğretilen nesneler: emin değilim | 0 | 3 |
| Öğretilmemiş nesneler, 12 soru: yanlış "tanıyorum" | **6** | 4 |
| Öğretilmemiş nesneler: emin değilim | 0 | 3 |
| Öğretilmemiş nesneler: tanımıyorum (doğru davranış) | 6 | 5 |

![G5 Gerçek kamera deneyi](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/management-review/charts/g5_real_camera.png)

*G5: tek oturum; nesne yerleştirmede en az bir hata şüphesi var; istatistiksel güç düşük.*

**Sınırlar:** tek oturum; soru sayısı küçük; kullanıcı gruplandırmanın hatalı olduğunu bildirdi [D-11]. Yorum: NRA öğretilen nesnelerde örnek belleğiyle başa baş, öğretilmemiş nesneleri reddetmede daha zayıf. Teknik değerlendirme bunu "kısmen: örnek belleğiyle başa baş" diye özetler.

### 4.2 Öteki gerçek kamera gözlemleri

| Gözlem | Sayı | Düzen | Kaynak |
|---|---|---|---|
| İlk canlı deneme: şişe ve kupa öğrenildi; kalem güvenilir bir kavram olmadı | sayı yok | 0.2, 22 Kasım | `docs/article/celsushub/article.tr.html` §9–10; kayıt dosyası yok [B-14] |
| Öğretilmemiş benzer nesnede (plastik şişe) örnek belleği yanıldı, NRA reddetti | sayı yok | 0.2 | Yalnızca oturum notu; D-11 ile çelişen tek gözlem [D-15] |
| Yalnızca el gösterilen ders: 24 gösterimin 7'si tanındı; araya kalem öğretilince 19'u | 7/24 → 19/24 | 8765, 0.1.0 | `webcam-trial-guide.tr.md`, ikinci perde |
| Kendiliğinden öğrenme: aynı kalem 32 kez öğrenildi, iki kavram doğdu, 12'si tanındı | 12/32 | 8765 | Aynı rehber, "Takılırsanız" |
| Mavi bölge karenin %29–60'ını kapladı; 26 gösterimde kavram doğmadı | 0 kavram | 8765 | Aynı rehber, "Takılırsanız" |
| Zemini maskelemek, iki ders arası kalem tanımayı artırdı | %18–20 → %42–48 | Gerçek göz, küçük resimlerden; öteki kalemler resimde boyandı; maske düzeneğe eklenmedi | Aynı rehber, "Deneme: gerçek göz" |

Sonuncu satırda yalnızca mavi kalem gerçektir; karşılaştırılan öteki kalemler aynı resmin boyanmış kopyalarıdır. Gerçek ikinci bir nesneyle doğrulanmadı.

### 4.3 Örnek görüntülerle iki gözün karşılaştırması (gerçek kamera değil)

47 yerel örnek görüntüden üretilen 2.632 gösterimle sekiz sayılık göz ve gerçek göz aynı derste ölçüldü (rehber, "Deneme: gerçek göz"). Öğretilenlerin yeni gösterimlerinde doğruluk sekiz sayılık gözde %84–89, gerçek gözde %98–99; hiç öğretilmeyen nesneye "tanımıyorum" %59–81'e karşı %78. Bunlar fotoğraf ve doku örnekleridir, kamera görüntüsü değildir.

---

## 5. Hangi iddia nerede duruyor?

`NRA_TECHNICAL_ASSESSMENT.md`, Bölüm 6.5'ten:

| İddia | Durum |
|---|---|
| Kesin arama tam aramayla aynı sonucu verir | Desteklendi (sınanan aralıkta) |
| Kesin arama tam aramadan az düğüm ziyaret eder | Desteklendi (%6–9'u) |
| Ziyaret doğrusal altı büyür | Zayıf (üs 0,94) |
| Kontrol mesajı maliyeti kabul edilebilir | Desteklenmedi (üs 1,13) |
| Bütçeli arama %95 isabeti daha ucuza verir | Üretim kolunda desteklenmedi |
| Artımlı öğrenme anlamlı kavramlar kurar | Zayıf |
| Var olan yöntemlerden daha iyi öğrenir ya da arar | **Desteklenmedi** |
| Ad verilerek öğretimde iyi çalışır (0.2) | Tek koşuyla desteklendi |
| Bilinmeyeni reddeder | Desteklenmedi |
| Çağrışım ve olay belleği yararlıdır | Ölçülmedi |
| Dağıtık çalışır | Ölçülmedi |

Bu ölçümlerin bir bölümü (0.2 uzantıları ve ölçümleri) yönetim değerlendirmesini hazırlayan aynı asistanla aynı gün yazıldı [B-16]; bağımsız doğrulama gerekiyor.

---

## Ayrıca bakınız

- [[Standart Veri Kümelerinde Kıyaslama|TR-Kiyaslama-Testleri]]: CORe50 ve OpenLORIS'te klasik yöntemlerle kıyas ve Gelişmiş NRA uzantısı (Aralık 2026)
- [[Durum ve Sınırlılıklar|TR-Durum-ve-Sinirliliklar]]
- [[Deneyleri Yeniden Üretme|TR-Deneyleri-Yeniden-Uretme]]
- [[Kamera Düzeneği Kullanım Kılavuzu|TR-Kamera-Duzenegi-Kullanim-Kilavuzu]]
- [[Şartname ve Değişmezler|TR-Sartname-ve-Degismezler]]
- [[Yol Haritası ve Katkı|TR-Yol-Haritasi-ve-Katki]]
- [[Kaynaklar|TR-Kaynaklar]]
- [[Ana Sayfa|TR-Ana-Sayfa]]
