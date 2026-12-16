# NRA v0.1 — Karşılaştırma Raporu

Var olan yöntemlerle karşılaştırma: COBWEB/CLASSIT, HNSW ve ikisinin birleşimi (şartname 15.3)

| Alan | Değer |
|---|---|
| Şartname | `NRA_v0.1_Sozlesme.md`, sürüm 0.1.0 (dondurulmuş) |
| Protokol | `karsilastirma/PROTOKOL.md`; kullanıcı 16 Kasım 2026'da onayladı. Eşikler ve okuma kuralları koşulardan önce orada yazıldı |
| NRA | `nra/` paketi, değiştirilmeden; parametreleri donmuş |
| Taban kodu | `karsilastirma/` (COBWEB/CLASSIT, HNSW, çevirici, ölçüler) |
| Sonuçlar | `results/karsilastirma/` |
| Tohumlar | Geliştirme 1000–1003; sınama 9000–9009 (ilk ve tek kullanım) |
| Seçimlerin dondurulması | 2026-11-16 16:50:12 |
| Tarih | 16 Kasım 2026 |

Bu rapor, NRA'nın şimdiye kadar yapılmamış olan karşılaştırmasını anlatır. Sonuçlar olduğu gibi verilmiştir. Sınamadan sonra hiçbir ayar değiştirilmedi ve hiçbir sonuç görülüp yeniden koşulmadı.

---

## 1. Özet

NRA ilk kez var olan yöntemlerle, aynı veride ve önceden yazılmış kurallarla karşılaştırıldı. Tabanlar: artımlı kavram hiyerarşisi için COBWEB/CLASSIT, yaklaşık arama için HNSW ve ikisinin birleşimi. Hükümler protokoldeki eşiklerle verilmiştir (doğrulukta ± 0,05; maliyet oranında 0,80 ve 1,25; büyüme üssünde ± 0,10). Sayılar 10 sınama tohumunun ortalaması ± standart sapmasıdır.

1. **Öğrenme, 100 kategori, 10.000 karşılaşma.** NRA'nın doğruluğu 0,424 ± 0,045 (86 kavram). COBWEB aynı kavram sayısıyla 0,543 ± 0,037, aynı bellekle 0,639 ± 0,031 (1.678 kavram) veriyor. Etiketleri bilen referans aynı ölçüyle 0,515 ± 0,036. **Hüküm: NRA daha kötü.**
2. **Öğrenme, 1.000 kategori, 40.000 karşılaşma.** NRA'nın doğruluğu 0,069 ± 0,016 (122 kavram). COBWEB aynı kavram sayısıyla 0,115 ± 0,023, aynı bellekle 0,063 ± 0,076 (557 kavram) veriyor. Etiketleri bilen referans aynı ölçüyle 0,497 ± 0,018. **Hüküm: eşit.** Bu etiket NRA'nın COBWEB'e denk öğrendiğini göstermiyor. Aynı bellekteki COBWEB ayarı 10 tohumun 8 tanesinde kökte kilitlendi: ağaç kurulamadı. Aynı kavram sayısındaki okumada doğruluk, NRA'nın 122 kavramının koyduğu 0,122 tavanıyla sınırlı. Dondurulmuş öteki COBWEB ağacı aynı bellek sınırıyla 0,562 ± 0,024 veriyor (hükme girmez; aynı eşikle "NRA daha kötü"). Hüküm "puanlayıcıya bağlı" işaretlidir: COBWEB'in kendi sınıflandırması 0,116 ± 0,077 veriyor (NRA ile karşılaştırması: eşit). Aynı kavram sayısındaki COBWEB ağacı öğrenme sırasında NRA'nın öğrenme belleğini aştı (10 tohumun 10 tanesinde); o satır "aynı sayıda kavramla okuma"dır, "aynı bellekle öğrenme" değil. Bu ölçekte ayrıca ayarlanan COBWEB aynı bellekle 0,424 ± 0,136 veriyor (NRA daha kötü); bu satır eşit koşul değildir, çünkü NRA bu ölçekte ayarlanmadı.
3. **Yöntem mi, veri mi (100 kategori, 10.000 karşılaşma).** Sondaların %28'i akışta hiç görünmeyen kategorilerden geliyor; ölçünün eşleme kuralıyla bunlar öğrenilmiş hiçbir grafta doğru sayılamaz. Verinin ve ölçünün kesin payı budur. Etiketleri bilen referans aynı eşleme kuralıyla 0,515 alıyor, ama bir üst sınır değil: COBWEB onu geçiyor. NRA, aynı kavram sayısındaki COBWEB'in 0,119 altında, aynı bellektekinin 0,215 altında (ikincisinde COBWEB yaklaşık 20 katı kavram tutuyor). Düşük doğruluğun bir bölümü veriden ve ölçüden, en az 0,119 kadarı yöntemden geliyor.
4. **Yöntem mi, veri mi (1.000 kategori, 40.000 karşılaşma).** Sondaların %31'i akışta hiç görünmeyen kategorilerden geliyor; ölçünün eşleme kuralıyla bunlar öğrenilmiş hiçbir grafta doğru sayılamaz. Verinin ve ölçünün kesin payı budur. Etiketleri bilen referans aynı eşleme kuralıyla 0,497 alıyor. NRA 0,069 alıyor. Düşük sonuç verinin sınırı değil. Akışta 689 kategori görünüyor; NRA ortalama 122 kavramda kalıyor ve karşılaşmaların %52'si açıklanamayan bölgede kalıyor. Dondurulmuş öteki COBWEB ağacı aynı bellek sınırıyla 0,562, bu ölçekte ayrıca ayarlanan COBWEB 0,424 veriyor. Düşük doğruluk verinin değil, NRA'nın bu ölçekteki halinin sınırı; NRA bu ölçekte ayarlanmadı. Protokolün aynı kavram sayısındaki okumasında COBWEB ile fark eşiğin altında (-0,046; COBWEB 10 tohumun 10 tanesinde daha yüksek).
5. **Arama, 10.000 kavram, NRA-Ü (şimdiki tasarım).** 0,95 Recall@1 noktasında sorgu başına 2.765 skor hesabı ve 619 düğüm açma; HNSW 334 skor hesabı. Oranlar (NRA / HNSW; köşeli ayraçta %95 güven aralığı): skor hesabında 8,28 [7,92; 8,65] (NRA daha kötü), düğüm açmada 1,85 [1,78; 1,94] (NRA daha kötü). **Hüküm: NRA daha kötü.**
6. **Arama, 10.000 kavram, NRA-D (deney kolu).** 0,95 Recall@1 noktasında sorgu başına 403 skor hesabı ve 89 düğüm açma; HNSW 334 skor hesabı. Oranlar (NRA / HNSW; köşeli ayraçta %95 güven aralığı): skor hesabında 1,21 [1,16; 1,26] (eşit), düğüm açmada 0,27 [0,26; 0,28] (NRA daha iyi). **Hüküm: birime bağlı (skor hesabı: eşit; düğüm açma: NRA daha iyi).** Düğüm açmadaki sonuç HNSW'nin nasıl sayıldığına bağlı. Seçilen HNSW ayarının komşu kopyaları NRA-D'nin dizin belleğine sığmadığı için HNSW o birimde skor hesabı sayısıyla sayıldı. Kopyaları sığan ikinci HNSW ayarıyla (protokol Ek C-20) skor hesabı oranı 0,91 (eşit), düğüm açma oranı 3,97 (NRA daha kötü).
7. **Büyüme üssü (skor hesabı, 0,95 noktaları, 100–10.000 kavram).** NRA-Ü 0,93, NRA-D 0,57, HNSW 0,33. HNSW'ye göre: NRA-Ü: NRA daha kötü; NRA-D: NRA daha kötü. Kavram başına dizin belleği: NRA-Ü 68, NRA-D 1.112, HNSW 50 sayı.
8. **Kesin rejim ve güvence.** NRA'nın kesin rejimi sınamadaki bütün sorgularda tam aramayla aynı sonucu verdi ve bunu güvenceyle yapıyor; HNSW yaklaşık bir aramadır. 10.000 kavramda kesin rejimin skor hesabı, HNSW'nin 0,99 Recall@1 noktasındaki skor hesabına bölününce: NRA-Ü 2,66 (NRA daha kötü); NRA-D 0,56 (NRA daha iyi). Güvencenin kendisi sayısal hükme girmedi.
9. **Birleşim, 100 kategori, 10.000 karşılaşma.** NRA, COBWEB + HNSW ile karşılaştırıldı. Doğruluk farkı -0,221 (NRA-Ü) ve -0,217 (NRA-D): NRA daha kötü. Sorgu başına skor hesabı oranı 0,25 ve 0,21: NRA daha iyi. **Hüküm: ödünleşim.**
10. **Birleşim, 1.000 kategori, 40.000 karşılaşma.** NRA, COBWEB + HNSW ile karşılaştırıldı. Doğruluk farkı 0,002 (NRA-Ü) ve 0,005 (NRA-D): eşit. Sorgu başına skor hesabı oranı 0,35 ve 0,27: NRA daha iyi. **Hüküm: NRA birleşimden daha iyi.** İki düzenin doğruluğu da çok düşük (0,065 ve 0,063); hüküm, daha küçük bir hiyerarşinin daha ucuza aranmasından geliyor. Birleşimin hiyerarşisi burada kökte kilitlenen COBWEB ağacıdır (10 tohumun 8 tanesinde); hüküm, çalışan bir COBWEB ağacıyla karşılaştırma değildir.

**Sonuç.** Bu karşılaştırmada NRA, var olan yöntemlere doğrulukta üstün gelmedi; büyük kavram kümelerinde arama maliyetinde de üstün gelmedi. Öğrenmede, 100 kategorili dünyada COBWEB/CLASSIT aynı kavram sayısıyla da aynı bellekle de daha doğru. 1.000 kategorili dünyada protokolün etiketi "eşit", ama bu etiket denkliği göstermiyor: karşılaştırılan COBWEB ayarı o ölçekte ağaç kuramadı, dondurulmuş öteki COBWEB ağacı ise aynı bellek sınırıyla NRA'dan çok daha doğru. Aramada şimdiki tasarım büyük kavram kümelerinde HNSW'den pahalı ve fark ölçekle açılıyor. Deney kolu skor hesabında HNSW'ye yetişiyor, ama çok daha büyük bir dizinle ve daha hızlı büyüyen bir maliyetle. NRA'nın öne geçtiği yerler şunlar: kesin rejimin tam aramayla aynı sonucu güvenceyle vermesi ve deney kolunun bunu HNSW'nin yüksek doğruluk noktasından ucuza yapması; yüz kavram dolayındaki kümelerde sorgu maliyeti (HNSW'ye ve COBWEB + HNSW birleşimine göre); aynı bellekteki COBWEB ağacına göre çok daha az ve daha az yinelenen kavram tutması. NRA'nın tabanlarda karşılığı olmayan yetenekleri (çağrışım ve olay belleği, bilinmeyeni sınırla gösterme, dağıtık çalışma) burada ölçülmedi; değerleri ayrı bir sorudur.

---

## 2. Ne karşılaştırıldı, nasıl

### 2.1 Düzenler

| Kısaltma | Düzen |
|---|---|
| NRA-Ü | Şimdiki tasarım: kutu zarfı, düzey düzey arama (şartname 0.1.0) |
| NRA-D | Deney kolu: sıkı zarf (128 bölme) ve tur başına en iyi 8 dal (0.2 taslağında 14.12, onay bekliyor) |
| Tam arama | Bütün kavramların kanıtı hesaplanır; doğruluğun ölçütüdür |
| COBWEB | COBWEB/CLASSIT ile kurulan hiyerarşi (Fisher 1987; Gennari, Langley ve Fisher 1989) |
| HNSW | Bir kavram kümesi üzerine kurulan HNSW dizini (Malkov ve Yashunin 2020) |
| COBWEB+HNSW | COBWEB'in kurduğu kavramlar üzerinde HNSW araması |

Öğrenmeyi her zaman NRA-Ü yürütür; NRA-D yalnızca bir arama düzenidir.

### 2.2 Tabanların kuruluşu ve doğrulanması

İki taban da bu iş için yazıldı (`karsilastirma/cobweb.py`, `karsilastirma/hnsw.py`). Nedeni: hazır COBWEB paketinde CLASSIT'in kesme eşiği (`cutoff`) yok, hazır HNSW kütüphaneleri de NRA'nın maskeli kanıtıyla arama yapamıyor. Tabanın zayıf kurulmuş olması NRA'yı haksız yere iyi gösterirdi; bu yüzden ikisi de koşulardan önce hazır kütüphanelerle karşılaştırıldı.

- **COBWEB.** `cutoff` = 0 iken bu işin COBWEB kodu, `concept_formation` (0.3.9) ile aynı veride aynı sırayla **birebir aynı ağacı** kurdu: iki ayrı dünyada 600'er karşılaşma, 860/860 ve 852/852 düğüm; ara denetimlerin 12/12 ve 12/12 tanesinde aynı. Eksik özellikli veride, kütüphanenin ortalama kuralıyla yine birebir aynı (829/829 düğüm). Protokoldeki ortalama kuralıyla ağaçlar ayrışıyor (856 ve 829 düğüm, 650 tanesi ortak); bu yüzden kütüphanenin kuralı da arama uzayına eklendi (protokol Ek C-3).
- **HNSW.** Öklid uzaklığında, 10.000 kavram merkezinde, aynı `M` ve `efConstruction` = 200 ile bu işin HNSW kodu faiss (1.16.0) ile aynı düzeyde (`ef` = 16):

|  | faiss: Recall@1 | faiss: uzaklık hesabı / sorgu | Bu işin kodu: Recall@1 | Bu işin kodu: uzaklık hesabı / sorgu |
|---|---|---|---|---|
| `M` = 8 | 0,988 | 181 | 0,990 | 182 |
| `M` = 16 | 0,994 | 236 | 0,996 | 258 |

- **Düzenek.** Görülmüş tohum 2000'de saklanan 16 sayının 16 tanesi birebir üretildi (öğrenilen kavram sayısı, DCR, doğruluk, bölge sayıları, ziyaret, mesaj, atlama ve ötekiler).
- **Birim sınamaları.** 22 sınamanın hepsi geçti. İçlerinde: çevrilen grafta NRA'nın kesin araması her sorguda tam aramayla aynı; hızlı puanlayıcı `nra.metrics.true_accuracy` ile aynı sayıyı veriyor.
- **Koşu içi denetimler.** Her arama işinde toplu tam arama `System.exhaustive` ile, kutu zarfı kolu üretimdeki aramayla; her öğrenme işinde puanlayıcı NRA'nın kendi ölçüm koduyla karşılaştırıldı. Sınama koşularındaki sonuç Bölüm 6'da.

### 2.3 Eşit koşul kuralları

- **Aynı girdi.** Aynı dünya, aynı karşılaşmalar aynı sırayla, aynı sorgular; her karşılaşma bir kez.
- **Aynı puanlama.** Her hiyerarşi NRA biçimli bir grafa çevrilir ve NRA'nın kanıtı, `T_tanı` eşiği ve sonuç seçimiyle puanlanır (şartname 7.5). Puanlayıcının tabana göre ayarlanan parametresi yoktur.
- **Bellek.** Öğrenmede iki okuma. **K1 (eşit kavram sayısı):** COBWEB ağacı, aynı dünyada NRA'nın öğrendiği kavram sayısına indirilir. **K2 (eşit bellek):** ağacın tamamı; belleği NRA'nın öğrenme belleğini aşamaz. Aramada HNSW'nin dizin belleği NRA-Ü'nünkini aşamaz.
- **İşlem.** Arama maliyeti eşit Recall@1'de (0,95) karşılaştırılır. İki birim: **skor hesabı** (NRA'da kanıt hesapları artı tablo kayıtları için sınır hesapları; HNSW'de uzaklığı hesaplanan kavram sayısı) ve **düğüm açma** (NRA'da ziyaret; HNSW'de komşu listesi okunan düğüm, ama yalnızca komşu kopyaları karşılaştırılan NRA kolunun dizin belleğine sığıyorsa; sığmıyorsa skor hesabı sayısı).
- Sınırlar tek yönlüdür: taban NRA'dan çok kaynak kullanamaz.

### 2.4 Geliştirmede seçilen ayarlar

Hepsi yalnızca geliştirme tohumlarında (1000–1003) seçildi ve 2026-11-16 16:50:12 tarihinde donduruldu. NRA'nın hiçbir parametresi ayarlanmadı; yalnızca bütçeli rejiminin çalışma noktası seçildi.

| Ne | Seçim | Kural |
|---|---|---|
| HNSW | KL-geri ile kurulan, kanıtla aranan dizin; `M` = 32, `efConstruction` = 200, aday genişletme açık | 10.000 kavramda 0,95 noktasındaki skor hesabı en düşük olan |
| HNSW, ikinci ayar (Ek C-20) | KL-geri ile kurulan, kanıtla aranan dizin; `M` = 32, `efConstruction` = 200, budananlar tutulmaz | Komşu kopyalarıyla belleği NRA-D'nin dizin belleğini aşmayanlar içinde, 10.000 kavramda 0,95 noktasında açılan düğüm sayısı en düşük olan |
| COBWEB, K1 | `acuity` = 0,15, `cutoff` = 0,01, dur ve alt ağı kapat; indirme yolu: kesit | NRA'nın kavram sayısına indirilmiş ağacın doğruluğu en yüksek olan |
| COBWEB, K2 | `acuity` = 0,05, `cutoff` = 0,05 | Sınırlara sığan ayarlar içinde ağacın tamamının doğruluğu en yüksek olan |

Çalışma noktaları (geliştirme tohumlarında ortalama Recall@1'i hedefe ulaştıran en küçük değer):

| Kavram | HNSW `ef` (0,95) | HNSW `ef` (0,99) | NRA-Ü bütçe (0,95) | NRA-D bütçe (0,95) |
|---|---|---|---|---|
| 100 | 1 | 1 | 24 | 16 |
| 1.000 | 3 | 16 | 128 | 48 |
| 10.000 | 6 | 64 | 768 | 128 |

---

## 3. Soru 1 — Öğrenme

Soru: aynı karşılaşma akışında COBWEB/CLASSIT'in kurduğu hiyerarşi, NRA'nın öğrendiğine göre nasıl? NRA'nın düşük doğruluğu yöntemin zayıflığı mı, verinin zorluğu mu?

Birincil ölçü rapordaki ölçüdür: gerçek kategori doğruluğu (b, katı). Bir sonda, en yüksek kanıtlı kavramın kanıtı `T_tanı`'yı geçiyorsa ve o kavramın çoğunluk kategorisi sondanın gerçek kategorisiyse doğru sayılır. Sondalar bütün kategorilerden eşit olasılıkla çekilir (1.000 sonda). Değerler 10 sınama tohumunun ortalaması ± standart sapmasıdır.

### 3.1 100 kategori, 10.000 karşılaşma

Akışta 100 kategorinin ortalama 72 tanesi görünüyor; 57 tanesi en az 30 kez. Sondaların %28'i akışta hiç görünmeyen kategorilerden, %42'si 30'dan az görünen kategorilerden (hiç görünmeyenler dahil), %30'u iç (yaprak olmayan) kategorilerden geliyor; bu kümeler örtüşür.

| Satır | Kavram | Doğruluk (b, katı) | Doğruluk (esnek) | En az 30 kez görülen kategorilerde | Kavramı olan kategori | Yinelenen kavram oranı | DCR | Bellek (sayı) | İşlemci sn / 1.000 |
|---|---|---|---|---|---|---|---|---|---|
| **NRA** | 85,8 ± 7,8 | 0,424 ± 0,045 | 0,478 ± 0,065 | 0,729 ± 0,072 | 48,3 ± 4,0 | 0,43 ± 0,05 | 0,52 ± 0,04 | 189.425 | 7,01 ± 0,59 |
| **COBWEB, K1** (eşit kavram sayısı) | 85,8 ± 7,8 | 0,543 ± 0,037 | 0,654 ± 0,056 | 0,877 ± 0,032 | 60,3 ± 4,2 | 0,29 ± 0,09 | – | 50.709 | 3,06 ± 0,48 |
| **COBWEB, K2** (eşit bellek) | 1.678,2 ± 210,9 | 0,639 ± 0,031 | 0,743 ± 0,040 | 0,944 ± 0,027 | 69,1 ± 3,6 | 0,96 ± 0,00 | 0,97 ± 0,00 | 85.639 | 3,04 ± 0,38 |
| COBWEB'in kendi sınıflandırması (K2 ağacı) | – | 0,622 ± 0,036 | – | 0,924 ± 0,033 | – | – | – | – | – |
| Etiketli referans, kimlik eşlemesi | 79,7 ± 2,7 | 0,659 ± 0,032 | 0,872 ± 0,028 | 0,904 ± 0,027 | – | – | – | – | – |
| Etiketli referans, çoğunluk eşlemesi | 79,7 ± 2,7 | 0,515 ± 0,036 | 0,534 ± 0,045 | 0,780 ± 0,050 | – | – | – | – | – |

- K1 ağacı: `acuity` = 0,15, `cutoff` = 0,01, dur ve alt ağı kapat; öğrenilen ağaç ortalama 993 düğüm, NRA'nın kavram sayısına indirildi. Hiçbir tohumda öğrenme sırasında NRA'nın öğrenme belleğini aşmadı.
- K2 ağacı: `acuity` = 0,05, `cutoff` = 0,05; öğrenilen ağaç ortalama 1.678 düğüm. Hiçbir tohumda NRA'nın öğrenme belleğini aşmadı.
- NRA'nın "yanlış mevcut kavram oranı" 0,92 ± 0,08 (NRA raporundaki tanım: kavramı olmayan bir kategoriden gelip güçlü bölgede bir kavrama yazılan karşılaşmalardan, o kategoriye ya da atasına karşılık gelmeyen bir kavrama yazılanların oranı). Karşılaşmaların %6'sı açıklanamayan bölgede kaldı. Bu iki ölçünün COBWEB'de karşılığı yok.
- COBWEB öğrenirken karşılaşma başına ortalama 82 düğüm skoru hesapladı (K2 ağacı).
- Dondurulmuş öteki ağaç (hükme girmez): K1 ayarıyla öğrenilen ağacın tamamı, K2 kuralıyla ölçüldü. Doğruluk 0,617 ± 0,040; 993 kavram, 66 kategori. Hiçbir tohumda öğrenme sırasında NRA'nın öğrenme belleğini aşmadı.

| Karşılaştırma (katı doğruluk farkı) | Ortalama fark | %95 güven aralığı | Etiket |
|---|---|---|---|
| K1: NRA − COBWEB (eşit kavram sayısı) | -0,119 | [-0,153; -0,084] | NRA daha kötü |
| K2: NRA − COBWEB (eşit bellek) | -0,215 | [-0,253; -0,177] | NRA daha kötü |
| NRA − COBWEB'in kendi sınıflandırması | -0,198 | [-0,235; -0,160] | NRA daha kötü |

**Hüküm (100 kategori, 10.000 karşılaşma): NRA daha kötü.**

COBWEB'in kendi sınıflandırması ortak puanlayıcıdan yüksek değil (fark -0,018); hüküm puanlayıcıya bağlı değil.

Yardımcı ölçüler (hükmü değiştirmez):

| Yardımcı ölçü | Ortalama fark | %95 güven aralığı | Etiket |
|---|---|---|---|
| K1: kavramı olan kategori, (NRA − COBWEB) / NRA | -0,256 | [-0,355; -0,158] | NRA daha kötü |
| K1: yinelenen kavram oranı, NRA − COBWEB | 0,144 | [0,089; 0,198] | NRA daha kötü |
| K2: kavramı olan kategori, (NRA − COBWEB) / NRA | -0,441 | [-0,556; -0,326] | NRA daha kötü |
| K2: yinelenen kavram oranı, NRA − COBWEB | -0,523 | [-0,557; -0,489] | NRA daha iyi |
| K2: DCR, NRA − COBWEB | -0,456 | [-0,488; -0,425] | NRA daha iyi |

Tohum başına katı doğruluk:

| Tohum | NRA kavram | NRA | COBWEB K1 | COBWEB K2 | K2 kavram | COBWEB kendi sınıfl. | Etiketli (çoğunluk) | Etiketli (kimlik) |
|---|---|---|---|---|---|---|---|---|
| 9000 | 84 | 0,426 | 0,579 | 0,683 | 1.847 | 0,668 | 0,515 | 0,698 |
| 9001 | 95 | 0,454 | 0,546 | 0,631 | 1.782 | 0,631 | 0,544 | 0,672 |
| 9002 | 85 | 0,441 | 0,495 | 0,588 | 1.455 | 0,567 | 0,520 | 0,676 |
| 9003 | 92 | 0,404 | 0,533 | 0,612 | 1.771 | 0,575 | 0,476 | 0,623 |
| 9004 | 78 | 0,376 | 0,551 | 0,644 | 1.957 | 0,642 | 0,548 | 0,676 |
| 9005 | 79 | 0,355 | 0,473 | 0,616 | 1.332 | 0,590 | 0,466 | 0,613 |
| 9006 | 87 | 0,443 | 0,547 | 0,621 | 1.691 | 0,601 | 0,532 | 0,662 |
| 9007 | 74 | 0,381 | 0,590 | 0,683 | 1.910 | 0,656 | 0,516 | 0,655 |
| 9008 | 99 | 0,458 | 0,535 | 0,650 | 1.531 | 0,633 | 0,462 | 0,615 |
| 9009 | 85 | 0,504 | 0,579 | 0,664 | 1.506 | 0,654 | 0,566 | 0,700 |

### 3.2 1.000 kategori, 40.000 karşılaşma

Akışta 1.000 kategorinin ortalama 689 tanesi görünüyor; 402 tanesi en az 30 kez. Sondaların %31'i akışta hiç görünmeyen kategorilerden, %60'ı 30'dan az görünen kategorilerden (hiç görünmeyenler dahil), %32'si iç (yaprak olmayan) kategorilerden geliyor; bu kümeler örtüşür.

| Satır | Kavram | Doğruluk (b, katı) | Doğruluk (esnek) | En az 30 kez görülen kategorilerde | Kavramı olan kategori | Yinelenen kavram oranı | DCR | Bellek (sayı) | İşlemci sn / 1.000 |
|---|---|---|---|---|---|---|---|---|---|
| **NRA** | 121,5 ± 20,0 | 0,069 ± 0,016 | 0,077 ± 0,014 | 0,170 ± 0,038 | 96,8 ± 19,3 | 0,21 ± 0,05 | 0,30 ± 0,04 | 278.845 | 5,79 ± 1,79 |
| **COBWEB, K1** (eşit kavram sayısı) | 121,5 ± 20,0 | 0,115 ± 0,023 | 0,133 ± 0,037 | 0,287 ± 0,054 | 121,2 ± 20,2 | 0,00 ± 0,00 | – | 634.185 | 4,06 ± 0,76 |
| **COBWEB, K2** (eşit bellek) | 557,4 ± 852,8 | 0,063 ± 0,076 | 0,073 ± 0,092 | 0,129 ± 0,145 | 133,6 ± 97,2 | 0,56 ± 0,16 | 0,69 ± 0,11 | 28.478 | 0,88 ± 0,48 |
| COBWEB'in kendi sınıflandırması (K2 ağacı) | – | 0,116 ± 0,077 | – | 0,242 ± 0,145 | – | – | – | – | – |
| Etiketli referans, kimlik eşlemesi | 784,8 ± 9,6 | 0,658 ± 0,014 | 0,907 ± 0,010 | 0,937 ± 0,010 | – | – | – | – | – |
| Etiketli referans, çoğunluk eşlemesi | 784,8 ± 9,6 | 0,497 ± 0,018 | 0,524 ± 0,020 | 0,855 ± 0,019 | – | – | – | – | – |

- K1 ağacı: `acuity` = 0,15, `cutoff` = 0,01, dur ve alt ağı kapat; öğrenilen ağaç ortalama 12.434 düğüm, NRA'nın kavram sayısına indirildi. 10 tohumun 10 tanesinde öğrenme sırasında NRA'nın öğrenme belleğini aştı.
- K2 ağacı: `acuity` = 0,05, `cutoff` = 0,05; öğrenilen ağaç ortalama 557 düğüm. Hiçbir tohumda NRA'nın öğrenme belleğini aşmadı.
- NRA'nın "yanlış mevcut kavram oranı" 0,99 ± 0,01 (NRA raporundaki tanım: kavramı olmayan bir kategoriden gelip güçlü bölgede bir kavrama yazılan karşılaşmalardan, o kategoriye ya da atasına karşılık gelmeyen bir kavrama yazılanların oranı). Karşılaşmaların %52'si açıklanamayan bölgede kaldı. Bu iki ölçünün COBWEB'de karşılığı yok.
- COBWEB öğrenirken karşılaşma başına ortalama 29 düğüm skoru hesapladı (K2 ağacı).
- Dondurulmuş öteki ağaç (hükme girmez): K1 ayarıyla öğrenilen ağacın tamamı, K2 kuralıyla ölçüldü. Doğruluk 0,562 ± 0,024; 5.466 kavram, 638 kategori. 10 tohumun 10 tanesinde öğrenme sırasında NRA'nın öğrenme belleğini aştı ve akış sonunda sınıra indirildi.

| Karşılaştırma (katı doğruluk farkı) | Ortalama fark | %95 güven aralığı | Etiket |
|---|---|---|---|
| K1: NRA − COBWEB (eşit kavram sayısı) | -0,046 | [-0,053; -0,039] | eşit |
| K2: NRA − COBWEB (eşit bellek) | 0,006 | [-0,044; 0,056] | eşit |
| NRA − COBWEB'in kendi sınıflandırması | -0,047 | [-0,097; 0,003] | eşit |

**Hüküm (1.000 kategori, 40.000 karşılaşma): eşit.**

**Bu etiketin okunması.** Protokolün etiketi değiştirilmedi. Sınama dosyaları etiketin neye dayandığını gösteriyor:

- **K2 satırı.** Dondurulmuş K2 ayarı bu ölçekte 10 tohumun 8 tanesinde kökte kilitlendi: 40.000 karşılaşmanın 39.494 ile 39.928 arası kökte kaldı, hiçbir kavrama girmedi. Neden: en iyi işlemin kategori yararı `cutoff` eşiğinin altında kalınca karşılaşma o düğümde bırakılır; kök bu duruma düşünce ağaç büyümez. Bu satır, çalışan bir COBWEB ağacıyla değil, kurulamamış bir ağaçla karşılaştırmadır.
- **K1 satırı.** NRA bu dünyada ortalama 122 kavram tutuyor. Her kavram tek bir kategoriye eşlendiği ve sondalar 1.000 kategoriden eşit olasılıkla çekildiği için, bu kadar kavramla doğruluk en çok 0,122 olabilir. COBWEB 0,115, NRA 0,069 alıyor. Eşik (0,05) bu tavanın %41'i; bu okumada eşiği aşan bir fark çıkması zaten zordu.
- **Dondurulmuş öteki ağaç.** K1 ayarıyla öğrenilen ağacın tamamı da her tohumda ölçüldü ve saklandı (K2 kuralıyla: bellek sınırını aşarsa sınıra indirilir). Protokol K2 okuması için tek ayar seçtiği için bu satır hükme girmez. Sonucu: doğruluk 0,562 ± 0,024 (5.466 kavram, 638 kategori; yinelenen kavram oranı 0,88). NRA − COBWEB = -0,493 [-0,507; -0,479]; aynı eşikle "NRA daha kötü". Bu ağaç 10 tohumun 10 tanesinde öğrenme sırasında NRA'nın öğrenme belleğini aştı ve akış sonunda sınıra indirildi.

Birlikte okununca: "eşit" etiketi, NRA'nın bu ölçekte COBWEB'e denk öğrendiğini göstermiyor.

COBWEB'in kendi sınıflandırması ortak puanlayıcıdan 0,053 yüksek: hüküm **puanlayıcıya bağlı** işaretlidir; kendi sınıflandırmasıyla karşılaştırma tablonun son satırındadır.

Yardımcı ölçüler (hükmü değiştirmez):

| Yardımcı ölçü | Ortalama fark | %95 güven aralığı | Etiket |
|---|---|---|---|
| K1: kavramı olan kategori, (NRA − COBWEB) / NRA | -0,265 | [-0,324; -0,206] | NRA daha kötü |
| K1: yinelenen kavram oranı, NRA − COBWEB | 0,206 | [0,175; 0,238] | NRA daha kötü |
| K2: kavramı olan kategori, (NRA − COBWEB) / NRA | -0,331 | [-0,892; 0,229] | kararsız |
| K2: yinelenen kavram oranı, NRA − COBWEB | -0,348 | [-0,471; -0,226] | NRA daha iyi |
| K2: DCR, NRA − COBWEB | -0,394 | [-0,482; -0,305] | NRA daha iyi |

Tohum başına katı doğruluk:

| Tohum | NRA kavram | NRA | COBWEB K1 | COBWEB K2 | K2 kavram | COBWEB kendi sınıfl. | Etiketli (çoğunluk) | Etiketli (kimlik) |
|---|---|---|---|---|---|---|---|---|
| 9000 | 108 | 0,064 | 0,096 | 0,007 | 93 | 0,049 | 0,499 | 0,654 |
| 9001 | 114 | 0,062 | 0,112 | 0,048 | 305 | 0,095 | 0,502 | 0,668 |
| 9002 | 124 | 0,055 | 0,105 | 0,046 | 221 | 0,111 | 0,492 | 0,652 |
| 9003 | 77 | 0,038 | 0,068 | 0,010 | 102 | 0,053 | 0,470 | 0,630 |
| 9004 | 140 | 0,078 | 0,128 | 0,007 | 135 | 0,055 | 0,502 | 0,687 |
| 9005 | 147 | 0,077 | 0,127 | 0,224 | 2.718 | 0,253 | 0,497 | 0,657 |
| 9006 | 126 | 0,080 | 0,124 | 0,035 | 187 | 0,098 | 0,489 | 0,664 |
| 9007 | 130 | 0,087 | 0,132 | 0,066 | 285 | 0,127 | 0,524 | 0,661 |
| 9008 | 113 | 0,064 | 0,105 | 0,013 | 131 | 0,069 | 0,472 | 0,653 |
| 9009 | 136 | 0,087 | 0,151 | 0,178 | 1.397 | 0,253 | 0,526 | 0,658 |

**Ek satır — eşit koşul değil.** COBWEB bu dünya boyunda ayrıca seçilmiş bir ayarla da koşuldu (geliştirme tohumlarında, 1.000 kategoride). NRA'ya bu olanak tanınmadı; satır asıl karşılaştırmaya girmez.

| Okuma | Ayar | Doğruluk (b, katı) | NRA − COBWEB | Etiket |
|---|---|---|---|---|
| K1 | `acuity` = 0,1, `cutoff` = 0,03 | 0,099 ± 0,041 | -0,030 [-0,054; -0,006] | eşit |
| K2 | `acuity` = 0,1, `cutoff` = 0,03 | 0,424 ± 0,136 | -0,354 [-0,449; -0,260] | NRA daha kötü |

K2 ağacı ortalama 3.905 düğüm; 1 tohumda bellek sınırını aştı.

### 3.3 Yöntem mi, veri mi

**100 kategori, 10.000 karşılaşma.**

- Etiketli referansın (öğrenilmiş graflarla aynı eşleme kuralıyla) doğruluğu 0,515. Protokoldeki okuma: kalan 0,485 veriden ve ölçüden gelir (akışta görünmeyen kategoriler, iç kategoriler, eşleme kuralı); etiketleri bilen öğrenci de bu kadarını alamıyor.
- Bu okumaya bir kayıt gerekiyor: etiketli referans bir üst sınır değil. COBWEB onu geçiyor (aynı kavram sayısıyla 0,543, aynı bellekle 0,639). Referans kategori başına tek kavram tutar; kategorileri daha ince bölen bir ağaç, aynı eşleme kuralıyla daha çok sondayı doğru eşleyebiliyor. Verinin payı bu yüzden 0,485 kadar büyük değil.
- Verinin ve ölçünün kesin payı: sondaların %28'i akışta hiç görünmeyen kategorilerden geliyor. Bir kavramın eşlendiği kategori, akışta ona yazılan karşılaşmaların çoğunluğudur; bu yüzden bu sondalar öğrenilmiş hiçbir grafta doğru sayılamaz. Bu eşleme kuralıyla doğruluğun üst sınırı 0,721.
- NRA etiketli referansın 0,090 altında (referansın %82'si).
- Aynı kavram sayısıyla COBWEB daha doğru (fark 0,119): farkın en az bu kadarı NRA'nın öğrenmesinden geliyor.
- Aynı bellekle COBWEB daha doğru (fark 0,215); bunu NRA'nın 19,6 katı kavramla yapıyor. NRA'nın az kavramda kalması yöntemin bir özelliği.

**1.000 kategori, 40.000 karşılaşma.**

- Etiketli referansın (öğrenilmiş graflarla aynı eşleme kuralıyla) doğruluğu 0,497. Protokoldeki okuma: kalan 0,503 veriden ve ölçüden gelir (akışta görünmeyen kategoriler, iç kategoriler, eşleme kuralı); etiketleri bilen öğrenci de bu kadarını alamıyor.
- Verinin ve ölçünün kesin payı: sondaların %31'i akışta hiç görünmeyen kategorilerden geliyor. Bir kavramın eşlendiği kategori, akışta ona yazılan karşılaşmaların çoğunluğudur; bu yüzden bu sondalar öğrenilmiş hiçbir grafta doğru sayılamaz. Bu eşleme kuralıyla doğruluğun üst sınırı 0,694.
- NRA etiketli referansın 0,428 altında (referansın %14'ü).
- Protokoldeki okuma: aynı kavram sayısında NRA, COBWEB'den geride değil; düşük doğruluk bu kavram sayısında yönteme özgü değil. Kayıt: fark eşiğin altında ama sıfır değil (-0,046, güven aralığı [-0,053; -0,039]); COBWEB 10 tohumun 10 tanesinde daha yüksek.

### 3.4 Okuma

**100 kategori.** COBWEB, NRA'nın kavram sayısına indirildiğinde de aynı bellekle bırakıldığında da NRA'dan daha doğru: 10 tohumun 10 tanesinde K1'de, 10 tanesinde K2'de. Aynı sayıda kavramla COBWEB ortalama 60 kategoriyi karşılıyor, NRA 48 kategoriyi; NRA'nın kavramlarının %43'ü başka bir kavramla aynı kategoriyi gösteriyor (COBWEB K1'de oran 0,29). NRA'da ayrıca karşılaşmaların %6'sı açıklanamayan bölgede kalıyor: karşılaşma anında hiçbir kavrama yazılmıyor.

Sıra, ölçünün öteki biçimlerinde de aynı (NRA, COBWEB K1, COBWEB K2): esnek doğrulukta 0,478, 0,654 ve 0,743; en az 30 kez görülen kategorilerde 0,729, 0,877 ve 0,944. Bu iki biçim için ayrı etiket verilmedi; protokolün birincil ölçüsü katı doğruluktur.

K2'deki yüksek doğruluğun bir bedeli var. COBWEB orada ortalama 1.678 kavram tutuyor ve bunların %96'sı başka bir kavramla aynı kategoriyi gösteriyor; DCR'si 0,97. Bu, kategorilerin çok ince parçalara bölünmesidir. Yinelenen kavram oranında ve DCR'de NRA açık farkla daha iyi; bu iki ölçü az ve yinelenmeyen kavram isteyen bir kullanım için belirleyici olabilir. K1 bu itirazı taşımıyor: orada kavram sayısı eşit ve COBWEB yine daha doğru.

**1.000 kategori.** Protokolün iki satırında da doğruluk çok düşük: NRA 0,069, COBWEB K1'de 0,115, K2'de 0,063; etiketleri bilen referans 0,497. Etiket "eşit", çünkü farklar ± 0,05 eşiğinin içinde; etiketin neye dayandığı yukarıda, o dünyanın bölümünde yazıldı. K1'deki fark küçük ama tutarlı: COBWEB 10 tohumun 10 tanesinde NRA'nın üstünde (fark -0,046, güven aralığı [-0,053; -0,039]). Eşik mutlak fark olarak yazıldı; doğrulukların bu kadar düşük olduğu bir ölçekte oransal fark büyük: COBWEB'in K1 doğruluğu NRA'nınkinin 1,7 katı.

K2'de COBWEB'in 100 kategoride seçilmiş ayarı bu ölçekte çöküyor: 10 tohumun 8 tanesinde kökte kilitleniyor. Ağaç ortalama 557 düğümde kalıyor (tohumdan tohuma 93 ile 2.718 arasında) ve doğruluk tohumdan tohuma çok oynuyor. K1 ağacı ise tersine büyüyor: öğrenme sırasında ortalama 12.434 düğüm tuttu ve 10 tohumun 10 tanesinde NRA'nın öğrenme belleğini aştı; sonra NRA'nın kavram sayısına indirildi. Yani bu ölçekte K1, "aynı sayıda kavramla okuma"dır, "aynı bellekle öğrenme" değil.

NRA'nın bu ölçekteki asıl sınırı kavram sayısı: akışta 689 kategori görünüyor, NRA ortalama 122 kavram kuruyor ve karşılaşmaların %52'si açıklanamayan bölgede kalıyor. Dondurulmuş öteki COBWEB ağacı 638 kategoriyi karşılıyor ve 0,562 veriyor. Bunu 5.466 kavramla (yinelenen kavram oranı 0,88) ve öğrenme sırasında NRA'dan fazla bellek kullanarak yapıyor. Az ve yinelenmeyen kavram isteyen bir kullanım için bu bir bedeldir; doğruluk farkı ise çok büyük.

Ek satır, 1.000 kategorideki düşük sonucun yalnızca veriden gelmediğini gösteriyor: COBWEB bu ölçekte ayrıca ayarlanınca aynı bellekle 0,424 veriyor. Bu eşit koşul değildir; NRA bu ölçekte ayarlanmadı ve ayarlansaydı ne olacağı ölçülmedi. Rapor 9.5'in "δ_ayır 100 kategorili geliştirme dünyasında seçildi" notu aynı soruya işaret ediyor.

---

## 4. Soru 2 — Arama

Soru: aynı kavram kümelerinde HNSW, tam aramanın bulduğu kavramı hangi doğrulukla ve kaç değerlendirmeyle buluyor? NRA'nın iki düzenine göre nerede duruyor, büyüme üssü ne?

Kavram kümeleri rapordaki hazır kurulmuş graflardır (100, 1.000 ve 10.000 kavram; %5 ek ebeveyn). Tohum başına 1.000 sorgu; %10'u kategori dışı gürültü. Recall@1 bilinen sorgularda (tam aramanın tanıdığı), maliyet bütün sorgularda ölçülür. Değerler 10 sınama tohumunun ortalaması ± standart sapmasıdır.

Ölçek tablolarında HNSW'nin "düğüm açma" sütunu, komşu listesi okunan düğüm sayısıdır. Oran hesabında bu sayının mı skor hesabı sayısının mı kullanıldığı, komşu kopyası kuralına (Bölüm 2.3) bağlıdır ve oran tablosunda yazılıdır.

Seçilen HNSW: KL-geri ile kurulan, kanıtla aranan dizin; `M` = 32, `efConstruction` = 200, aday genişletme açık.

"0,95 noktası", geliştirme tohumlarında ortalama Recall@1'i 0,95'e ulaştıran en küçük bütçe (NRA) ya da `ef` (HNSW) değeridir. Donmuş nokta sınamada 0,95'in altında kalırsa, protokoldeki kural gereği sınama eğrisinde 0,95'e ulaşan en küçük nokta kullanılır ve tabloda ikisi de yazılır. Sınamada donmuş noktaların hepsi hedefe ulaştı; yedek kural hiç kullanılmadı (Soru 3'ün noktaları dahil).

### 4.1 100 kavram

| Düzen | Çalışma noktası | Recall@1 | Skor hesabı / sorgu | Düğüm açma / sorgu | Rakip kümesi eksiksiz | Dizin belleği (sayı / kavram) |
|---|---|---|---|---|---|---|
| NRA-Ü, kesin rejim | – | 1,000 ± 0,000 | 39,2 ± 10,8 | 8,6 ± 2,4 | 1,000 ± 0,000 | 68 |
| NRA-Ü, 0,95 noktası | bütçe 24 | 1,000 ± 0,000 | 39,2 ± 10,8 | 8,6 ± 2,4 | 1,000 ± 0,000 | 68 |
| NRA-D, kesin rejim | – | 1,000 ± 0,000 | 30,2 ± 8,6 | 6,6 ± 1,9 | 1,000 ± 0,000 | 1.100 |
| NRA-D, 0,95 noktası | bütçe 16 | 1,000 ± 0,000 | 30,2 ± 8,6 | 6,6 ± 1,9 | 1,000 ± 0,000 | 1.100 |
| HNSW, 0,95 noktası | ef 1 | 0,999 ± 0,005 | 72,3 ± 5,1 | 4,2 ± 0,7 | 0,970 ± 0,011 | 52 (kopyalı 1.688) |
| HNSW, 0,99 noktası | ef 1 | 0,999 ± 0,005 | 72,3 ± 5,1 | 4,2 ± 0,7 | 0,970 ± 0,011 | 52 (kopyalı 1.688) |

Sorguların %88'i bilinen sorgu. Denetimler: toplu tam arama ile `System.exhaustive` arasında 0 fark; kutu zarfı kolu ile üretimdeki arama arasında 0 fark.

### 4.2 1.000 kavram

| Düzen | Çalışma noktası | Recall@1 | Skor hesabı / sorgu | Düğüm açma / sorgu | Rakip kümesi eksiksiz | Dizin belleği (sayı / kavram) |
|---|---|---|---|---|---|---|
| NRA-Ü, kesin rejim | – | 1,000 ± 0,000 | 336,2 ± 30,3 | 74,4 ± 6,0 | 1,000 ± 0,000 | 68 |
| NRA-Ü, 0,95 noktası | bütçe 128 | 1,000 ± 0,000 | 336,2 ± 30,3 | 74,4 ± 6,0 | 1,000 ± 0,000 | 68 |
| NRA-D, kesin rejim | – | 1,000 ± 0,000 | 156,5 ± 8,0 | 34,0 ± 1,2 | 1,000 ± 0,000 | 1.113 |
| NRA-D, 0,95 noktası | bütçe 48 | 1,000 ± 0,001 | 155,4 ± 7,1 | 33,8 ± 1,0 | 0,999 ± 0,002 | 1.113 |
| HNSW, 0,95 noktası | ef 3 | 0,977 ± 0,012 | 167,1 ± 5,4 | 7,8 ± 0,6 | 0,974 ± 0,013 | 52 (kopyalı 1.687) |
| HNSW, 0,99 noktası | ef 16 | 0,999 ± 0,002 | 309,5 ± 5,5 | 20,1 ± 0,7 | 0,998 ± 0,002 | 52 (kopyalı 1.687) |

Sorguların %90'ı bilinen sorgu. Denetimler: toplu tam arama ile `System.exhaustive` arasında 0 fark; kutu zarfı kolu ile üretimdeki arama arasında 0 fark.

### 4.3 10.000 kavram

| Düzen | Çalışma noktası | Recall@1 | Skor hesabı / sorgu | Düğüm açma / sorgu | Rakip kümesi eksiksiz | Dizin belleği (sayı / kavram) |
|---|---|---|---|---|---|---|
| NRA-Ü, kesin rejim | – | 1,000 ± 0,000 | 2.777,8 ± 99,3 | 623,9 ± 22,7 | 1,000 ± 0,000 | 68 |
| NRA-Ü, 0,95 noktası | bütçe 768 | 0,958 ± 0,022 | 2.764,7 ± 93,2 | 619,4 ± 20,9 | 0,957 ± 0,023 | 68 |
| NRA-D, kesin rejim | – | 1,000 ± 0,000 | 585,1 ± 22,3 | 129,8 ± 4,8 | 1,000 ± 0,000 | 1.112 |
| NRA-D, 0,95 noktası | bütçe 128 | 0,968 ± 0,006 | 402,9 ± 9,2 | 89,1 ± 1,8 | 0,961 ± 0,008 | 1.112 |
| HNSW, 0,95 noktası | ef 6 | 0,955 ± 0,014 | 334,2 ± 15,3 | 13,1 ± 0,9 | 0,952 ± 0,013 | 50 (kopyalı 1.608) |
| HNSW, 0,99 noktası | ef 64 | 0,994 ± 0,002 | 1.043,8 ± 22,6 | 69,6 ± 1,1 | 0,994 ± 0,003 | 50 (kopyalı 1.608) |

Sorguların %91'i bilinen sorgu. Denetimler: toplu tam arama ile `System.exhaustive` arasında 0 fark; kutu zarfı kolu ile üretimdeki arama arasında 0 fark.

### 4.4 Oranlar ve hükümler

Oran, aynı tohumda NRA'nın maliyetinin HNSW'nin maliyetine bölümüdür; ikisi de 0,95 noktasında. 1'den küçük oran NRA lehinedir. Eşikler: 0,80 ve altı "NRA daha iyi", 1,25 ve üstü "NRA daha kötü". Parantez içi %95 güven aralığıdır.

| Kavram | NRA düzeni | Skor hesabı oranı (NRA / HNSW) | Düğüm açma oranı (NRA / HNSW) | HNSW'nin düğüm açma birimi | Hüküm |
|---|---|---|---|---|---|
| 100 | NRA-Ü | 0,53 [0,42; 0,65]: NRA daha iyi | 0,12 [0,09; 0,14]: NRA daha iyi | skor hesabı (kopya sığmıyor) | NRA daha iyi |
| 100 | NRA-D | 0,40 [0,33; 0,50]: NRA daha iyi | 0,09 [0,07; 0,11]: NRA daha iyi | skor hesabı (kopya sığmıyor) | NRA daha iyi |
| 1.000 | NRA-Ü | 2,01 [1,89; 2,13]: NRA daha kötü | 0,44 [0,42; 0,47]: NRA daha iyi | skor hesabı (kopya sığmıyor) | birime bağlı (skor hesabı: NRA daha kötü; düğüm açma: NRA daha iyi) |
| 1.000 | NRA-D | 0,93 [0,91; 0,95]: eşit | 0,20 [0,20; 0,21]: NRA daha iyi | skor hesabı (kopya sığmıyor) | birime bağlı (skor hesabı: eşit; düğüm açma: NRA daha iyi) |
| 10.000 | NRA-Ü | 8,28 [7,92; 8,65]: NRA daha kötü | 1,85 [1,78; 1,94]: NRA daha kötü | skor hesabı (kopya sığmıyor) | NRA daha kötü |
| 10.000 | NRA-D | 1,21 [1,16; 1,26]: eşit | 0,27 [0,26; 0,28]: NRA daha iyi | skor hesabı (kopya sığmıyor) | birime bağlı (skor hesabı: eşit; düğüm açma: NRA daha iyi) |

Asıl hüküm sınanan en büyük ölçektedir (10.000 kavram):

- **NRA-Ü: NRA daha kötü.**
- **NRA-D: birime bağlı (skor hesabı: eşit; düğüm açma: NRA daha iyi).**

**İkinci HNSW ayarı (protokol Ek C-20).** Protokol tek bir HNSW ayarını skor hesabına göre seçer. Seçilen ayarın komşu kopyaları NRA-D'nin dizin belleğine sığmadığı için, düğüm açma biriminde HNSW skor hesabı sayısıyla sayıldı. HNSW'yi o birimde kendi en iyi haliyle de görmek için, dondurmadan önce ikinci bir ayar eklendi: KL-geri ile kurulan, kanıtla aranan dizin; `M` = 32, `efConstruction` = 200, budananlar tutulmaz. Bu ayarın komşu kopyaları NRA-D'nin belleğine sığıyor.

| Kavram | NRA düzeni | HNSW (ikinci ayar): nokta ve Recall@1 | HNSW skor hesabı | HNSW açılan düğüm | Skor hesabı oranı (NRA / HNSW) | Düğüm açma oranı (NRA / HNSW) | HNSW'nin düğüm açma birimi |
|---|---|---|---|---|---|---|---|
| 100 | NRA-Ü | ef 3: 0,973 ± 0,034 | 46,3 ± 2,4 | 6,8 ± 0,8 | 0,82 [0,68; 0,99]: eşit | 0,18 [0,15; 0,22]: NRA daha iyi | skor hesabı (kopya sığmıyor) |
| 100 | NRA-D | ef 3: 0,973 ± 0,034 | 46,3 ± 2,4 | 6,8 ± 0,8 | 0,63 [0,52; 0,76]: NRA daha iyi | 0,95 [0,77; 1,16]: eşit | açılan düğüm (kopya sığıyor) |
| 1.000 | NRA-Ü | ef 6: 0,970 ± 0,014 | 177,5 ± 8,9 | 11,4 ± 0,9 | 1,89 [1,76; 2,03]: NRA daha kötü | 0,42 [0,39; 0,45]: NRA daha iyi | skor hesabı (kopya sığmıyor) |
| 1.000 | NRA-D | ef 6: 0,970 ± 0,014 | 177,5 ± 8,9 | 11,4 ± 0,9 | 0,88 [0,84; 0,91]: eşit | 2,98 [2,79; 3,19]: NRA daha kötü | açılan düğüm (kopya sığıyor) |
| 10.000 | NRA-Ü | ef 16: 0,958 ± 0,009 | 441,7 ± 20,8 | 22,5 ± 0,9 | 6,26 [6,04; 6,49]: NRA daha kötü | 1,40 [1,35; 1,45]: NRA daha kötü | skor hesabı (kopya sığmıyor) |
| 10.000 | NRA-D | ef 16: 0,958 ± 0,009 | 441,7 ± 20,8 | 22,5 ± 0,9 | 0,91 [0,88; 0,95]: eşit | 3,97 [3,85; 4,09]: NRA daha kötü | açılan düğüm (kopya sığıyor) |

Büyüme üssü farkları (ikinci ayarla): NRA-Ü, skor hesabı: Δα 0,44 (NRA daha kötü); NRA-Ü, düğüm açma: Δα 0,45 (NRA daha kötü); NRA-D, skor hesabı: Δα 0,08 (eşit); NRA-D, düğüm açma: Δα 0,31 (NRA daha kötü).

Asıl hüküm protokoldeki tek ayarla verilir. İkinci ayarın o hükümle çeliştiği yer Özet'te ve bu bölümün sonundaki okumada ayrıca yazılmıştır.

### 4.5 Büyüme üssü

Tohum başına 100, 1.000 ve 10.000 kavramdaki maliyete log–log doğru uydurması. Üsler yalnızca bu aralık için geçerlidir.

| Düzen ve birim | Büyüme üssü α (ortalama ± ss) | %95 güven aralığı |
|---|---|---|
| NRA-Ü, kesin: skor hesabı | 0,932 ± 0,058 | [0,891; 0,973] |
| NRA-Ü, kesin: düğüm açma | 0,938 ± 0,059 | [0,895; 0,980] |
| NRA-Ü, 0,95: skor hesabı | 0,931 ± 0,058 | [0,890; 0,972] |
| NRA-Ü, 0,95: düğüm açma | 0,936 ± 0,059 | [0,894; 0,979] |
| NRA-D, kesin: skor hesabı | 0,651 ± 0,058 | [0,610; 0,693] |
| NRA-D, kesin: düğüm açma | 0,654 ± 0,058 | [0,612; 0,696] |
| NRA-D, 0,95: skor hesabı | 0,570 ± 0,060 | [0,527; 0,613] |
| NRA-D, 0,95: düğüm açma | 0,572 ± 0,061 | [0,529; 0,616] |
| HNSW, 0,95: skor hesabı | 0,333 ± 0,015 | [0,322; 0,344] |
| HNSW, 0,95: açılan düğüm | 0,249 ± 0,046 | [0,216; 0,282] |
| HNSW, 0,99: skor hesabı | 0,580 ± 0,015 | [0,569; 0,591] |
| HNSW, 0,99: açılan düğüm | 0,612 ± 0,037 | [0,585; 0,638] |

Farklar (eşik ± 0,10; negatif fark NRA lehine):

| NRA düzeni | Birim | Karşılaştırılan noktalar | Δα = α(NRA) − α(HNSW) | %95 güven aralığı | Etiket |
|---|---|---|---|---|---|
| NRA-Ü | skor hesabı | 0,95 noktaları | 0,598 | [0,553; 0,644] | NRA daha kötü |
| NRA-Ü | skor hesabı | NRA kesin rejim, HNSW 0,99 noktası | 0,352 | [0,308; 0,396] | NRA daha kötü |
| NRA-Ü | düğüm açma | 0,95 noktaları | 0,604 | [0,556; 0,651] | NRA daha kötü |
| NRA-Ü | düğüm açma | NRA kesin rejim, HNSW 0,99 noktası | 0,358 | [0,312; 0,403] | NRA daha kötü |
| NRA-D | skor hesabı | 0,95 noktaları | 0,238 | [0,191; 0,285] | NRA daha kötü |
| NRA-D | skor hesabı | NRA kesin rejim, HNSW 0,99 noktası | 0,071 | [0,028; 0,114] | eşit |
| NRA-D | düğüm açma | 0,95 noktaları | 0,240 | [0,191; 0,288] | NRA daha kötü |
| NRA-D | düğüm açma | NRA kesin rejim, HNSW 0,99 noktası | 0,074 | [0,029; 0,119] | eşit |

### 4.6 Kesin rejim ile HNSW'nin 0,99 noktası

NRA'nın kesin rejimi her sorguda tam aramayla aynı sonucu verir. Aşağıda onun maliyeti, HNSW'nin 0,99 noktasındaki maliyetine bölünmüştür.

| Kavram | NRA düzeni (kesin rejim) | Skor hesabı oranı (NRA / HNSW 0,99) | Düğüm açma oranı (NRA / HNSW 0,99) |
|---|---|---|---|
| 100 | NRA-Ü | 0,53 [0,42; 0,65]: NRA daha iyi | 0,12 [0,09; 0,14]: NRA daha iyi |
| 100 | NRA-D | 0,40 [0,33; 0,50]: NRA daha iyi | 0,09 [0,07; 0,11]: NRA daha iyi |
| 1.000 | NRA-Ü | 1,08 [1,02; 1,15]: eşit | 0,24 [0,23; 0,25]: NRA daha iyi |
| 1.000 | NRA-D | 0,51 [0,49; 0,52]: NRA daha iyi | 0,11 [0,11; 0,11]: NRA daha iyi |
| 10.000 | NRA-Ü | 2,66 [2,59; 2,73]: NRA daha kötü | 0,60 [0,58; 0,61]: NRA daha iyi |
| 10.000 | NRA-D | 0,56 [0,54; 0,58]: NRA daha iyi | 0,12 [0,12; 0,13]: NRA daha iyi |

**Güvence.** NRA'nın kesin rejimi tam aramayla aynı sonucu güvenceyle verir; sınamada bütün sorgularda Recall@1 = 1 ve rakip kümesi eksiksiz çıktı. HNSW'nin böyle bir güvencesi yoktur; ulaştığı doğruluk `ef` ile artar ama 1'e ulaşması garanti değildir. Bu fark sayısal hükme girmez.

### 4.7 Eğriler (10.000 kavram)

Izgaranın tamamı sınamada da ölçüldü.

| HNSW, `ef` | 1 | 2 | 3 | 4 | 6 | 8 | 12 | 16 | 24 | 32 | 48 | 64 | 96 | 128 | 192 | 256 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Recall@1 | 0,725 | 0,861 | 0,909 | 0,933 | 0,955 | 0,966 | 0,977 | 0,981 | 0,988 | 0,990 | 0,993 | 0,994 | 0,995 | 0,996 | 0,998 | 0,999 |
| Skor hesabı | 212 | 249 | 274 | 296 | 334 | 371 | 441 | 504 | 620 | 722 | 898 | 1.044 | 1.281 | 1.475 | 1.807 | 2.110 |
| Açılan düğüm | 8 | 9 | 10 | 11 | 13 | 15 | 19 | 23 | 30 | 38 | 54 | 70 | 101 | 133 | 197 | 261 |

| NRA-Ü, bütçe | 8 | 12 | 16 | 24 | 32 | 48 | 64 | 96 | 128 | 192 | 256 | 384 | 512 | 768 | 1024 | 1536 | 2048 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Recall@1 | 0,000 | 0,000 | 0,000 | 0,000 | 0,001 | 0,002 | 0,002 | 0,007 | 0,011 | 0,019 | 0,045 | 0,111 | 0,355 | 0,958 | 1,000 | 1,000 | 1,000 |
| Skor hesabı | 36 | 50 | 62 | 98 | 135 | 204 | 262 | 411 | 554 | 817 | 1.126 | 1.702 | 2.268 | 2.765 | 2.778 | 2.778 | 2.778 |
| Düğüm açma | 8 | 12 | 16 | 24 | 32 | 48 | 64 | 96 | 128 | 192 | 256 | 384 | 503 | 619 | 624 | 624 | 624 |

| NRA-D, bütçe | 8 | 12 | 16 | 24 | 32 | 48 | 64 | 96 | 128 | 192 | 256 | 384 | 512 | 768 | 1024 | 1536 | 2048 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Recall@1 | 0,000 | 0,000 | 0,001 | 0,005 | 0,022 | 0,337 | 0,816 | 0,933 | 0,968 | 0,987 | 0,994 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 | 1,000 |
| Skor hesabı | 37 | 50 | 71 | 108 | 145 | 218 | 278 | 352 | 403 | 472 | 522 | 575 | 585 | 585 | 585 | 585 | 585 |
| Düğüm açma | 8 | 12 | 16 | 24 | 32 | 48 | 62 | 78 | 89 | 104 | 115 | 127 | 130 | 130 | 130 | 130 | 130 |

### 4.8 NRA'ya özgü ölçüler

Mesaj, atlama ve tur yalnızca NRA'da tanımlıdır; HNSW'de karşılıkları yoktur.

| Kavram | Düzen (kesin rejim) | V_kavram | V_dizin | Sınır hesabı | Mesaj | Atlama | Tur |
|---|---|---|---|---|---|---|---|
| 100 | NRA-Ü | 8,6 ± 2,4 | 0,0 ± 0,0 | 30,6 ± 8,4 | 21,2 ± 6,1 | 32,9 ± 9,0 | 3,3 ± 0,2 |
| 100 | NRA-D | 6,6 ± 1,9 | 0,0 ± 0,0 | 23,5 ± 6,7 | 16,5 ± 4,7 | 26,4 ± 6,4 | 3,2 ± 0,2 |
| 1.000 | NRA-Ü | 70,1 ± 6,1 | 4,3 ± 0,7 | 266,0 ± 24,4 | 191,6 ± 14,9 | 441,7 ± 33,6 | 5,7 ± 0,2 |
| 1.000 | NRA-D | 30,1 ± 1,5 | 3,9 ± 0,7 | 126,4 ± 6,8 | 88,7 ± 3,8 | 187,2 ± 7,6 | 5,7 ± 0,1 |
| 10.000 | NRA-Ü | 604,5 ± 22,9 | 19,4 ± 1,7 | 2.173,4 ± 77,0 | 1.632,6 ± 59,2 | 5.602,2 ± 234,9 | 8,1 ± 0,1 |
| 10.000 | NRA-D | 112,1 ± 4,8 | 17,7 ± 1,2 | 473,0 ± 17,8 | 374,3 ± 14,9 | 1.077,9 ± 51,6 | 17,4 ± 0,6 |

### 4.9 Kurulum maliyeti

Bilgi içindir; protokol gereği hüküm verilmez.

| Kavram | HNSW (asıl ayar): uzaklık hesabı / kavram | HNSW (asıl ayar): süre (sn) | HNSW (ikinci ayar): uzaklık hesabı / kavram | HNSW (ikinci ayar): süre (sn) | NRA: grafın kurulum süresi (sn) | NRA-D: sıkı zarfın kurulum süresi (sn) |
|---|---|---|---|---|---|---|
| 100 | 1.802 ± 489 | 0 ± 0 | 315 ± 19 | 0 ± 0 | 0,5 ± 0,1 | 0,0 ± 0,0 |
| 1.000 | 64.466 ± 3.534 | 58 ± 2 | 1.941 ± 45 | 3 ± 0 | 5,5 ± 1,4 | 0,2 ± 0,1 |
| 10.000 | 314.062 ± 16.036 | 1.725 ± 190 | 3.167 ± 45 | 26 ± 2 | 42,9 ± 5,3 | 1,7 ± 0,1 |

- Uzaklık hesabı: kurulum sırasında istenen uzaklık sayısı, yinelemeler dahil, kavram başına.
- Süreler Python uygulamalarının duvar saati süreleridir ve koşular sırasında makine başka işlerle paylaşıldı; yalnızca büyüklük sırası için okunmalıdır.
- HNSW'nin asıl ayarının süresine uzaklık matrisinin hazırlanması da dahildir (10.000 kavramda ortalama 59 saniye); ikinci ayar aynı matrisi kullanır.
- NRA'nın grafları bu soruda dünyanın bilinen hiyerarşisinden hazır kurulur; kurulum süresi bir öğrenme maliyeti değildir.

### 4.10 Okuma

**Şimdiki tasarım (NRA-Ü).** 10.000 kavramda HNSW'den açık farkla pahalı: 0,95 Recall@1 için sorgu başına 2.765 skor hesabı yapıyor, HNSW 334. İki birimde de eşiğin ötesinde (oranlar 8,28 ve 1,85). Bu düzende bütçeli rejim bir kazanç sağlamıyor: 0,95 noktasının maliyeti kesin rejiminkiyle neredeyse aynı (2.765 ve 2.778 skor hesabı). Izgaranın bir alt bütçesinde (512 ziyaret) Recall@1 0,355 oluyor.

**Deney kolu (NRA-D).** Sıkı zarf ve en iyi dal sırası farkın çoğunu kapatıyor: 403 skor hesabı, HNSW 334. Oran 1,21; 1,25 eşiğinin altında kaldığı için etiket "eşit". Güven aralığının tamamı 1'in üstünde ([1,16; 1,26]): NRA-D bu ölçekte HNSW'den yaklaşık %21 daha fazla skor hesabı yapıyor. "Eşit" burada "fark önceden yazılmış eşiğin altında" demektir; "fark yok" demek değildir.

Düğüm açma biriminde etiket "NRA daha iyi": NRA-D sorgu başına 89 düğüm açıyor, HNSW 334 sayılıyor. Bu sonuç HNSW'nin nasıl sayıldığına bağlı. Seçilen HNSW ayarı, komşu kopyalarıyla birlikte kavram başına 1.608 sayı tutardı; NRA-D'nin dizin belleği 1.112 sayı. Kopyalar sığmadığı için HNSW bu birimde skor hesabı sayısıyla sayıldı (gerçekte sorgu başına 13,1 düğüm açıyor). Kopyaları sığan ikinci ayarda (954 sayı) HNSW sorgu başına 22,5 düğüm açıyor ve oran 3,97 oluyor: NRA daha kötü. Skor hesabında ikinci ayar da aynı etiketi veriyor (oran 0,91, eşit). Yani NRA-D'nin düğüm açmadaki üstünlüğü, HNSW'ye NRA-D'ninki kadar dizin belleği tanınınca tersine dönüyor; bu birimdeki hüküm sağlam değil.

**Dizin belleği.** Kavram başına NRA-D 1.112, NRA-Ü 68, HNSW'nin bağlantıları 50 sayı tutuyor. Protokol HNSW'nin belleğini NRA-Ü'nünkiyle sınırladı. Bu yüzden skor hesabı karşılaştırmasında NRA-D, HNSW'nin yaklaşık 22 katı dizin belleği kullanıyor; NRA-D'nin HNSW'ye yetişmesi bu bellekle birlikte okunmalı.

**Küçük ölçekler.** 100 kavramda iki NRA düzeni de HNSW'den ucuz (skor hesabı oranları 0,53 ve 0,40). Nedeni HNSW'nin küçük bir kümede kazandıracak bir şeyinin olmaması: 10.000 kavram için seçilen ayar 100 kavramın 72 tanesini değerlendiriyor. 1.000 kavramda NRA-Ü, HNSW'nin 2,01 katı skor hesabı yapıyor (NRA daha kötü); NRA-D eşit (oran 0,93).

**Büyüme.** Oran ölçek büyüdükçe NRA aleyhine artıyor (100, 1.000 ve 10.000 kavramda): NRA-Ü'de 0,53, 2,01, 8,28; NRA-D'de 0,40, 0,93, 1,21. Büyüme üsleri aynı şeyi söylüyor: 0,95 noktalarında NRA-Ü 0,93 (doğrusala yakın), NRA-D 0,57, HNSW 0,33. İki düzenin üssü de HNSW'ninkinden eşiğin ötesinde büyük (Δα 0,60 ve 0,24). Bu eğilim sürerse NRA-D 10.000 kavramın ötesinde skor hesabında da geride kalır; bu ölçülmedi. Üsler üç ölçekten hesaplandı ve yalnızca bu aralık için geçerli.

Ortalamalardan bakınca NRA-D'nin eğimi aralığın ikinci yarısında azalıyor: 100'den 1.000 kavrama 0,71, 1.000'den 10.000 kavrama 0,41 (HNSW'de 0,36 ve 0,30). Bu, protokolde yazılı olmayan, sonradan bakılmış bir ayrıntıdır; hükme girmez.

**Yüksek doğruluk.** NRA'nın kesin rejimi HNSW'nin 0,99 noktasıyla karşılaştırılınca tablo NRA-D lehine dönüyor. 10.000 kavramda NRA-D 585 skor hesabıyla tam aramanın sonucunu veriyor; HNSW 0,994 Recall@1 için 1.044 skor hesabı yapıyor (oran 0,56: NRA daha iyi; üç ölçekte de böyle). Bu karşılaştırmada üsler eşit (Δα 0,07). NRA-Ü'nün kesin rejimi ise HNSW'nin 0,99 noktasından da pahalı (oran 2,66).

İki yöntemin eğrileri farklı biçimde. HNSW'de doğruluk `ef` ile yavaş yavaş artıyor: en küçük değerde (`ef` = 1) bile Recall@1 0,725. NRA'nın bütçeli rejiminde bütçe kesin aramanın gerektirdiğinin altına inince doğruluk hızla düşüyor: NRA-D'de bütçe 128 iken 0,968, 96 iken 0,933, 64 iken 0,816, 48 iken 0,337. Bu yüzden NRA-D'nin 0,95 noktası kesin rejiminden çok ucuz değil (403 ve 585 skor hesabı); HNSW'de 0,95 noktası 0,99 noktasının yaklaşık üçte biri (334 ve 1.044).

**Kurulum.** HNSW'nin seçim kuralı yalnızca sorgu maliyetine bakıyordu ve kurulumu çok pahalı bir ayar seçti: aday genişletme açıkken 10.000 kavramda kavram başına 314.062 uzaklık hesabı istiyor. Bu, bütün kavram çiftlerinin uzaklığını bir kez hesaplamanın (kavram başına 10.000) yaklaşık 31 katı. İkinci ayar kavram başına 3.167 hesapla kuruluyor. Kurulum maliyeti protokol gereği hükme girmiyor; yukarıdaki tabloda verildi.

**Sorunun yanıtı.** HNSW, 10.000 kavramda tam aramanın bulduğu kavramı 0,955 Recall@1 ile, sorgu başına 334 skor hesabıyla buluyor. Şimdiki tasarım (NRA-Ü) aynı doğruluk düzeyi için bunun 8,3 katını yapıyor ve fark ölçekle açılıyor. Deney kolu (NRA-D) skor hesabında HNSW ile aynı düzeyde, ama çok daha büyük bir dizin belleğiyle ve daha hızlı büyüyen bir maliyetle; düğüm açma birimindeki hüküm HNSW'nin bellek sayımına bağlı. NRA'nın HNSW'de olmayan özelliği, tam aramayla aynı sonucun güvencesidir; deney kolu bu güvenceyi HNSW'nin 0,99 noktasından daha az skor hesabıyla veriyor.

---

## 5. Soru 3 — Birleşim

Soru: COBWEB/CLASSIT hiyerarşisi ile HNSW araması birlikte NRA'nın yaptığını yapıyor mu? NRA'nın avantajı ikisini yan yana koymaktan ibaret mi?

Soru 1'in sınama dünyalarında, akış bittikten sonraki durum kullanıldı. İki etken çaprazlandı: hiyerarşiyi kim kurdu (NRA ya da COBWEB) ve aramayı kim yaptı (NRA'nın iki düzeni ya da HNSW). Recall@1 ve maliyet arama sorgularında (%10'u gürültü), uçtan uca doğruluk sondalarda ölçüldü. Hüküm köşegenle verilir: NRA ile COBWEB (K2 ağacı) + HNSW.

### 5.1 100 kategori, 10.000 karşılaşma

| Hiyerarşi | Kavram | Arama | 0,95 noktası | Recall@1 | Skor hesabı / sorgu | Düğüm açma / sorgu | Uçtan uca doğruluk (katı) | Tam aramayla doğruluk |
|---|---|---|---|---|---|---|---|---|
| NRA'nın öğrendiği | 86 ± 8 | NRA-Ü | bütçe 12 | 0,970 ± 0,077 | 35,1 ± 7,0 | 7,2 ± 1,7 | 0,416 ± 0,044 | 0,424 ± 0,045 |
| NRA'nın öğrendiği | 86 ± 8 | NRA-D | bütçe 12 | 0,985 ± 0,042 | 29,5 ± 5,0 | 6,0 ± 1,2 | 0,420 ± 0,043 | 0,424 ± 0,045 |
| NRA'nın öğrendiği | 86 ± 8 | HNSW | ef 1 | 0,990 ± 0,026 | 69,0 ± 4,4 | 4,1 ± 0,7 | 0,421 ± 0,044 | 0,424 ± 0,045 |
| COBWEB (K2) | 1.678 ± 211 | NRA-Ü | bütçe 64 | 0,981 ± 0,018 | 122,8 ± 11,7 | 36,3 ± 2,8 | 0,638 ± 0,030 | 0,639 ± 0,031 |
| COBWEB (K2) | 1.678 ± 211 | NRA-D | bütçe 48 | 0,973 ± 0,015 | 106,8 ± 9,6 | 34,0 ± 1,9 | 0,637 ± 0,030 | 0,639 ± 0,031 |
| COBWEB (K2) | 1.678 ± 211 | HNSW | ef 2 | 0,959 ± 0,014 | 138,3 ± 3,6 | 6,9 ± 0,3 | 0,637 ± 0,031 | 0,639 ± 0,031 |
| COBWEB (K1) | 86 ± 8 | NRA-Ü | bütçe 24 | 1,000 ± 0,000 | 53,0 ± 5,3 | 12,4 ± 1,5 | 0,543 ± 0,037 | 0,543 ± 0,037 |
| COBWEB (K1) | 86 ± 8 | NRA-D | bütçe 16 | 1,000 ± 0,000 | 46,0 ± 4,5 | 10,8 ± 1,2 | 0,543 ± 0,037 | 0,543 ± 0,037 |
| COBWEB (K1) | 86 ± 8 | HNSW | ef 1 | 0,998 ± 0,006 | 68,5 ± 4,5 | 4,0 ± 0,6 | 0,542 ± 0,037 | 0,543 ± 0,037 |

- Çevrilen graflarda NRA'nın kesin araması tam aramayla karşılaştırıldı: 0 fark.
- COBWEB'in kendi sınıflandırması (HNSW'siz; K2 ağacının öğrenilmiş hali): doğruluk 0,622 ± 0,036, sorgu başına 61,7 ± 4,8 skor hesabı.
- Öğrenme (hükme girmez): NRA 1.000 karşılaşma başına 7,0 ± 0,6 işlemci saniyesi ve 189.425 sayılık bellek; COBWEB (K2 ayarı) 3,0 ± 0,4 saniye ve 85.639 sayı (indirilmeden önce). Birleşimde buna HNSW dizini eklenir: kavram başına 52 sayı.
- HNSW satırlarında "düğüm açma" sütunu, komşu listesi okunan düğüm sayısıdır; komşu kopyası kuralı (Bölüm 2.3) bu tabloda uygulanmadı. Hüküm protokol gereği yalnızca skor hesabıyla verilir.

| NRA düzeni | Doğruluk farkı (NRA − CW+HNSW) | Skor hesabı oranı (NRA / CW+HNSW) | Hüküm |
|---|---|---|---|
| NRA-Ü | -0,221 [-0,259; -0,182]: NRA daha kötü | 0,25 [0,22; 0,29]: NRA daha iyi | ödünleşim |
| NRA-D | -0,217 [-0,255; -0,179]: NRA daha kötü | 0,21 [0,19; 0,24]: NRA daha iyi | ödünleşim |

NRA-Ü ile COBWEB (K1 ağacı) + HNSW: doğruluk farkı -0,127 [-0,160; -0,093], NRA daha kötü; skor hesabı oranı 0,50 [0,45; 0,56], NRA daha iyi.

NRA-D ile COBWEB (K1 ağacı) + HNSW: doğruluk farkı -0,123 [-0,156; -0,090], NRA daha kötü; skor hesabı oranı 0,43 [0,39; 0,47], NRA daha iyi.

### 5.2 1.000 kategori, 40.000 karşılaşma

| Hiyerarşi | Kavram | Arama | 0,95 noktası | Recall@1 | Skor hesabı / sorgu | Düğüm açma / sorgu | Uçtan uca doğruluk (katı) | Tam aramayla doğruluk |
|---|---|---|---|---|---|---|---|---|
| NRA'nın öğrendiği | 122 ± 20 | NRA-Ü | bütçe 12 | 0,966 ± 0,069 | 36,4 ± 7,5 | 6,9 ± 1,5 | 0,065 ± 0,014 | 0,069 ± 0,016 |
| NRA'nın öğrendiği | 122 ± 20 | NRA-D | bütçe 12 | 0,992 ± 0,016 | 28,2 ± 6,4 | 5,2 ± 1,4 | 0,068 ± 0,014 | 0,069 ± 0,016 |
| NRA'nın öğrendiği | 122 ± 20 | HNSW | ef 1 | 0,996 ± 0,005 | 79,6 ± 10,1 | 4,4 ± 0,5 | 0,069 ± 0,015 | 0,069 ± 0,016 |
| COBWEB (K2) | 557 ± 853 | NRA-Ü | bütçe 48 | 0,972 ± 0,064 | 62,0 ± 40,2 | 14,9 ± 11,5 | 0,059 ± 0,067 | 0,063 ± 0,076 |
| COBWEB (K2) | 557 ± 853 | NRA-D | bütçe 48 | 0,990 ± 0,024 | 52,3 ± 30,2 | 12,9 ± 9,4 | 0,063 ± 0,076 | 0,063 ± 0,076 |
| COBWEB (K2) | 557 ± 853 | HNSW | ef 2 | 0,982 ± 0,030 | 106,1 ± 41,1 | 5,8 ± 1,3 | 0,063 ± 0,075 | 0,063 ± 0,076 |
| COBWEB (K1) | 122 ± 20 | NRA-Ü | bütçe 24 | 1,000 ± 0,000 | 52,4 ± 6,9 | 12,7 ± 2,2 | 0,115 ± 0,023 | 0,115 ± 0,023 |
| COBWEB (K1) | 122 ± 20 | NRA-D | bütçe 16 | 0,987 ± 0,033 | 40,2 ± 5,0 | 9,7 ± 1,7 | 0,113 ± 0,023 | 0,115 ± 0,023 |
| COBWEB (K1) | 122 ± 20 | HNSW | ef 1 | 0,984 ± 0,013 | 77,5 ± 6,0 | 4,2 ± 0,6 | 0,113 ± 0,023 | 0,115 ± 0,023 |

- Çevrilen graflarda NRA'nın kesin araması tam aramayla karşılaştırıldı: 0 fark.
- COBWEB'in kendi sınıflandırması (HNSW'siz; K2 ağacının öğrenilmiş hali): doğruluk 0,116 ± 0,077, sorgu başına 78,7 ± 12,3 skor hesabı.
- Öğrenme (hükme girmez): NRA 1.000 karşılaşma başına 5,8 ± 1,8 işlemci saniyesi ve 278.845 sayılık bellek; COBWEB (K2 ayarı) 0,9 ± 0,5 saniye ve 28.478 sayı (indirilmeden önce). Birleşimde buna HNSW dizini eklenir: kavram başına 51 sayı.
- HNSW satırlarında "düğüm açma" sütunu, komşu listesi okunan düğüm sayısıdır; komşu kopyası kuralı (Bölüm 2.3) bu tabloda uygulanmadı. Hüküm protokol gereği yalnızca skor hesabıyla verilir.

| NRA düzeni | Doğruluk farkı (NRA − CW+HNSW) | Skor hesabı oranı (NRA / CW+HNSW) | Hüküm |
|---|---|---|---|
| NRA-Ü | 0,002 [-0,052; 0,056]: eşit | 0,35 [0,29; 0,43]: NRA daha iyi | NRA birleşimden daha iyi |
| NRA-D | 0,005 [-0,045; 0,056]: eşit | 0,27 [0,23; 0,33]: NRA daha iyi | NRA birleşimden daha iyi |

NRA-Ü: daha iyi olduğu eksen sorgu başına skor hesabı (doğruluk: eşit).

NRA-D: daha iyi olduğu eksen sorgu başına skor hesabı (doğruluk: eşit).

NRA-Ü ile COBWEB (K1 ağacı) + HNSW: doğruluk farkı -0,048 [-0,061; -0,036], eşit; skor hesabı oranı 0,46 [0,40; 0,53], NRA daha iyi.

NRA-D ile COBWEB (K1 ağacı) + HNSW: doğruluk farkı -0,045 [-0,054; -0,036], eşit; skor hesabı oranı 0,35 [0,30; 0,42], NRA daha iyi.

### 5.3 Okuma

**100 kategori.** Birleşim daha doğru (0,637; NRA 0,416), NRA sorgu başına daha az skor hesabı yapıyor (35 ve 30; birleşim 138). Bu maliyet farkının büyük bölümü hiyerarşinin boyundan geliyor: NRA 86 kavramda arıyor, birleşim 1.678 kavramda.

Aynı boydaki hiyerarşide (K1, 86 kavram) COBWEB + HNSW yine daha doğru (0,542), NRA yine daha ucuz (skor hesabı oranları 0,50 ve 0,43). Burada HNSW'nin pahalı görünmesinin nedeni kümenin küçüklüğü: 86 kavramın 69 tanesini değerlendiriyor. HNSW ayarı 10.000 kavram için seçildi; yüz kavram dolayındaki bir kümede HNSW'nin kazandıracak bir şeyi yok.

Çapraz tablonun öteki hücreleri farkın nereden geldiğini gösteriyor. Aynı hiyerarşide NRA'nın araması ile HNSW aynı doğruluğu veriyor (NRA'nın hiyerarşisinde 0,416 ve 0,421; COBWEB'in K2 hiyerarşisinde 0,638 ve 0,637). Doğruluk farkı hiyerarşiden, yani öğrenmeden geliyor; arama yöntemi doğruluğu değiştirmiyor.

**1.000 kategori.** İki düzenin doğruluğu da çok düşük (NRA 0,065, birleşim 0,063). Hüküm, protokoldeki kural gereği NRA lehine çıkıyor: doğruluk eşit, NRA'nın sorgu maliyeti düşük. Bu, iki öğrencinin de başarısız olduğu bir ölçekte, daha küçük hiyerarşinin daha ucuz aranmasıdır; NRA'nın birleşimden iyi öğrendiği anlamına gelmez. Aynı boydaki COBWEB ağacıyla (K1) birleşimin doğruluğu 0,113; NRA ile farkı eşiğin altında (-0,048).

Bu hükmün dayandığı hiyerarşi sağlam değil: birleşimin hiyerarşisi K2 ağacıdır ve o ağaç 10 tohumun 8 tanesinde kökte kilitlendi (Soru 1'in 1.000 kategori bölümü). Hüküm, çalışan bir COBWEB ağacıyla karşılaştırma değildir. Dondurulmuş öteki COBWEB ağacının tam aramayla doğruluğu 0,562; o ağaç üzerinde HNSW araması ölçülmedi.

**Aramanın ölçeklenmesi.** Öğrenilmiş hiyerarşiler küçük (NRA'da yüz dolayında kavram); arama maliyetinin büyük ölçekteki karşılaştırması Soru 2'dedir. Orada, 10.000 kavramda skor hesabı oranı NRA-Ü için 8,28 (NRA daha kötü), NRA-D için 1,21 (eşit). Burada görülen sorgu maliyeti üstünlüğü büyük kavram kümelerine taşınmıyor.

**Sorunun yanıtı.** Birleşim, öğrenmenin işe yaradığı ölçekte (100 kategori) NRA'dan daha doğru; NRA'nın doğrulukta üstün olduğu bir ölçüm yok. NRA'nın ölçülen üstünlüğü sorgu başına skor hesabında ve yüz kavram dolayındaki kümelerle sınırlı. Bunun iki kaynağı var: daha az kavram tutması ve bu boydaki bir kümede HNSW'nin kazandıracak bir şeyinin olmaması (aynı boydaki hiyerarşide de NRA daha ucuz). Büyük kavram kümelerinde bu üstünlük kalmıyor. NRA'nın birleşimde olmayan özellikleri var (aşağıdaki tablo), ama bunların bir değer sağlayıp sağlamadığı bu karşılaştırmada ölçülmedi.

### 5.4 Ölçülmeyen yetenekler

Bu tablo ölçüm değildir ve hükme girmez; düzenlerin neyi yapıp neyi yapmadığını gösterir.

| Yetenek | NRA | COBWEB + HNSW |
|---|---|---|
| Kavram hiyerarşisini akıştan, tek geçişte kurma | Var | Var (COBWEB) |
| Aramada tam aramayla aynı sonucun güvencesi | Var (kesin rejim) | Yok (yaklaşık) |
| Bilinmeyeni sınırla gösterme (`NO_MATCH`) | Var | Yok; yalnızca bulunan en iyi adayın kanıtına bakılabilir |
| Arama yapısının akış sırasında güncel tutulması | Var (zarf yayını) | Ölçülmedi; dizin akış sonunda bir kez kuruldu |
| Düğüm başına sınırlı tablo | Var (8 kayıt) | HNSW'de var (`2M` bağlantı); COBWEB'de çocuk sayısı sınırsız |
| Çok ebeveynli hiyerarşi | Var | Yok (ağaç) |
| Çağrışım ve olay belleği, hatırlama | Var | Yok |
| Mesajlaşmayla dağıtık çalışma tanımı | Var | Yok |
| Yapısal kararların bağımsız kanıtla sınanması (doğum, birleştirme) | Var | Yok; her karşılaşmada kategori yararına göre yerinde karar |

---

## 6. Disiplin

**Tohumlar.** Geliştirme 1000–1003 (NRA'nın da ayarlandığı tohumlar). Sınama 9000–9009; bu iş için ayrıldı ve yalnızca bir kez koşuldu. Daha önce görülmüş tohumlardan yalnızca 2000, düzenek doğrulamasında saklanan sonuçları yeniden üretmek için kullanıldı. Kod, aşamasına uymayan tohumu reddeder.

**Sıra.** Protokol koşulardan önce yazıldı ve onaylandı. Tabanlar doğrulandı, geliştirme koşuları yapıldı, seçimler 2026-11-16 16:50:12 tarihinde `results/karsilastirma/donmus_secimler.json` dosyasına yazıldı, ardından sınama koşuldu (110 iş; sonuç dosyaları aynı gün 20:16 ile 21:11 arasında yazıldı). Sınamadan sonra hiçbir ayar değişmedi; hiçbir sonuç görülüp yeniden koşulmadı; başarısız iş yok.

**İki yürütücü.** HNSW'nin 30 sınama işi iki yürütücüyle koşuldu: ilki 10.000 kavramın ilk beş tohumunu, ikincisi (`sinama_hnsw_kalan.py`; aynı donmuş ayarlar, aynı tohumlar) kalan 25 işi. İlk yürütücü kendi beş işini bitirince kuyruğundaki, o sırada ikincinin koşmakta olduğu işlere de başladı; bu yinelenen koşular sonuç yazmadan durduruldu. Her sonuç dosyası bir kez yazıldı. İşler deterministiktir: aynı tohum ve aynı ayar aynı sonucu verir.

**`nra/` değişmedi.** `nra/` altındaki 32 dosyanın SHA-256 özeti geliştirme başında, dondurma anında ve bu rapor üretilirken aynı.

**Dondurmadan sonra değişen kod.** Ölçümleri üreten dosyalar (`__init__.py`, `tohum.py`, `cobweb.py`, `hnsw.py`, `donusum.py`, `olcu.py`, `isler.py`, `kos.py`, `kos2.py`, `secim.py`) dondurma anındaki özetleriyle aynı. Değişen dosyalar: `analiz.py`, `rapor_metni.py`, `rapor_yaz.py`, `tablolar.py`. Eklenen dosyalar: `denetim.py`, `sinama_hnsw_kalan.py`. Bunların hepsi çözümleme, rapor ve denetim kodudur:

- `rapor_metni.py`: yorum bölümleri sonuçlar görüldükten sonra yazıldı.
- `analiz.py`, `tablolar.py`: kurulum maliyeti tablosu için bilgi alanları eklendi (protokol 6.4). Dondurulmuş çözümleme kodunun ürettiği ilk özet `sinama/ozet_ilk.json` olarak saklandı; şimdiki `ozet.json` onun bütün alanlarında birebir aynı (bağımsız denetim bunu da sınar).
- `rapor_yaz.py`: bu bölümdeki özet karşılaştırması eklendi.
- `denetim.py`: bağımsız denetim.
- `sinama_hnsw_kalan.py`: yukarıdaki ikinci yürütücü.

**Bağımsız denetim.** `python -m karsilastirma.denetim`, bu rapordaki başlıca sayıları sınamanın tohum başına dosyalarından, çözümleme kodunu (`analiz.py`, `olcu.py`) kullanmadan yeniden hesaplar; disiplin koşullarını (tohumlar, dosya sayısı, başarısız iş, dondurma zamanı, dosya özetleri) denetler; bu raporun Özet bölümündeki sayıların yeniden hesaplananlarla aynı olduğuna bakar. Sonuç: 276 denetim, 0 uyuşmazlık (`results/karsilastirma/sinama/bagimsiz_denetim.json`).

**Koşu içi denetimler (sınama).** Hızlı puanlayıcı her NRA öğrenme işinde `nra.metrics.true_accuracy` ile aynı sayıyı verdi. Toplu tam arama ile `System.exhaustive` arasındaki fark: 0. Kutu zarfı kolu ile üretimdeki arama arasındaki fark: 0. Çevrilen graflarda NRA'nın kesin araması ile tam arama arasındaki fark: 0.

### 6.1 Geliştirme günlüğü: HNSW

44 ayar denendi (iki tur). Sıralama 10.000 kavramda 0,95 noktasındaki skor hesabına göre; ilk 12 satır:

| Ayar | `ef` (0,95) | Recall@1 | Skor hesabı | Açılan düğüm | Bağlantı belleği (sayı / kavram) | Kurulum: uzaklık hesabı / kavram | Seçilebilir |
|---|---|---|---|---|---|---|---|
| KL-geri ile kurulan, kanıtla aranan dizin; `M` = 32, `efConstruction` = 200, aday genişletme açık **(seçilen)** | 6 | 0,955 | 347 | 14 | 49,7 | 316.949 | evet |
| merkez uzaklığıyla kurulan, kanıtla aranan dizin; `M` = 32, `efConstruction` = 200 | 8 | 0,955 | 371 | 16 | 52,5 | 10.016 | evet |
| merkez uzaklığıyla kurulan, kanıtla aranan dizin; `M` = 32, `efConstruction` = 200, aday genişletme açık | 8 | 0,956 | 375 | 16 | 52,8 | 164.243 | evet |
| merkez uzaklığıyla kurulan, kanıtla aranan dizin; `M` = 32, `efConstruction` = 400 | 8 | 0,955 | 378 | 16 | 52,7 | 12.516 | evet |
| KL-geri ile kurulan, kanıtla aranan dizin; `M` = 32, `efConstruction` = 100 | 12 | 0,962 | 407 | 19 | 52,8 | 9.186 | evet |
| KL-geri ile kurulan, kanıtla aranan dizin; `M` = 32, `efConstruction` = 200 | 12 | 0,964 | 417 | 19 | 52,6 | 10.515 | evet |
| KL-geri ile kurulan, kanıtla aranan dizin; `M` = 32, `efConstruction` = 400 | 12 | 0,962 | 425 | 19 | 52,2 | 13.291 | evet |
| merkez uzaklığıyla kurulan, kanıtla aranan dizin; `M` = 32, `efConstruction` = 100 | 12 | 0,968 | 427 | 20 | 52,2 | 8.736 | evet |
| merkez uzaklığıyla kurulan, kanıtla aranan dizin; `M` = 16, `efConstruction` = 100 | 24 | 0,953 | 436 | 34 | 27,5 | 2.832 | evet |
| KL-geri ile kurulan, kanıtla aranan dizin; `M` = 32, `efConstruction` = 200, budananlar tutulmaz **(ikinci ayar)** | 16 | 0,955 | 437 | 23 | 30,2 | 3.218 | evet |
| merkez uzaklığıyla kurulan, kanıtla aranan dizin; `M` = 16, `efConstruction` = 200 | 24 | 0,958 | 461 | 34 | 27,6 | 4.117 | evet |
| merkez uzaklığıyla kurulan, kanıtla aranan dizin; `M` = 16, `efConstruction` = 200, aday genişletme açık | 24 | 0,953 | 471 | 34 | 27,7 | 40.598 | evet |

Seçim kuralı yalnızca skor hesabına bakar; kurulum maliyeti seçime girmez.

### 6.2 Geliştirme günlüğü: COBWEB/CLASSIT (100 kategori)

NRA'nın geliştirme ortalamaları: 88,0 kavram, doğruluk 0,421, öğrenme belleği 191.855 sayı, işlemci süresi 68 saniye. Bir ayar, belleği ve süresi bunları aşmıyorsa seçilebilir.

Birinci tur. Hücre: ağaçtaki düğüm sayısı / K2 doğruluğu / K1 doğruluğu (iki indirme yolunun iyisi); ✗: sınırlara sığmıyor. Satır `acuity`, sütun `cutoff`.

| `acuity` ↓ `cutoff` → | 0,000 | 0,003 | 0,010 | 0,020 | 0,030 | 0,050 | 0,070 | 0,100 |
|---|---|---|---|---|---|---|---|---|
| 0,03 | 12.132 / 0,64 / 0,44 ✗ | 12.132 / 0,64 / 0,44 ✗ | 12.132 / 0,64 / 0,44 ✗ | 12.108 / 0,64 / 0,44 ✗ | 11.575 / 0,64 / 0,43 ✗ | 5.041 / 0,65 / 0,41 ✗ | 2.657 / 0,65 / 0,46 | 1.232 / 0,49 / 0,36 |
| 0,05 | 12.344 / 0,65 / 0,45 ✗ | 12.344 / 0,65 / 0,45 ✗ | 12.254 / 0,65 / 0,45 ✗ | 8.972 / 0,65 / 0,44 ✗ | 4.167 / 0,67 / 0,41 ✗ | 1.698 / 0,65 / 0,46 | 1.090 / 0,63 / 0,47 | 494 / 0,53 / 0,38 |
| 0,10 | 12.860 / 0,66 / 0,44 ✗ | 12.634 / 0,66 / 0,43 ✗ | 5.853 / 0,67 / 0,42 ✗ | 1.685 / 0,64 / 0,46 | 860 / 0,61 / 0,47 | 399 / 0,54 / 0,41 | 194 / 0,44 / 0,36 | 57 / 0,19 / 0,19 |
| 0,15 | 13.422 / 0,65 / 0,43 ✗ | 11.796 / 0,65 / 0,43 ✗ | 3.560 / 0,65 / 0,45 | 856 / 0,60 / 0,46 | 408 / 0,53 / 0,40 | 106 / 0,32 / 0,31 | 41 / 0,16 / 0,16 | 15 / 0,03 / 0,03 |
| 0,20 | 13.840 / 0,64 / 0,43 ✗ | 10.640 / 0,64 / 0,43 ✗ | 3.030 / 0,64 / 0,44 | 569 / 0,55 / 0,40 | 198 / 0,38 / 0,31 | 46 / 0,18 / 0,18 | 17 / 0,04 / 0,04 | 7 / 0,00 / 0,00 |
| 0,30 | 14.294 / 0,60 / 0,39 ✗ | 8.891 / 0,60 / 0,39 ✗ | 2.283 / 0,59 / 0,39 | 326 / 0,45 / 0,31 | 73 / 0,23 / 0,23 | 18 / 0,05 / 0,05 | 7 / 0,00 / 0,00 | 3 / 0,00 / 0,00 |

İkinci tur (biçimler):

| Ayar | Düğüm | K2 | K1 | Seçilebilir |
|---|---|---|---|---|
| `acuity` = 0,03, `cutoff` = 0,07, gözlenen boyutlara bölme | 2.518 | 0,644 | 0,445 | evet |
| `acuity` = 0,03, `cutoff` = 0,07, dur ve alt ağı kapat | 369 | 0,492 | 0,413 | evet |
| `acuity` = 0,03, `cutoff` = 0,07, alt sınıra kırpma | 5.250 | 0,646 | 0,416 | hayır |
| `acuity` = 0,05, `cutoff` = 0,05, gözlenen boyutlara bölme | 1.780 | 0,642 | 0,455 | evet |
| `acuity` = 0,05, `cutoff` = 0,05, dur ve alt ağı kapat | 328 | 0,573 | 0,499 | evet |
| `acuity` = 0,05, `cutoff` = 0,05, alt sınıra kırpma | 1.620 | 0,613 | 0,422 | evet |
| `acuity` = 0,05, `cutoff` = 0,07, gözlenen boyutlara bölme | 1.170 | 0,624 | 0,452 | evet |
| `acuity` = 0,05, `cutoff` = 0,07, dur ve alt ağı kapat | 161 | 0,462 | 0,431 | evet |
| `acuity` = 0,05, `cutoff` = 0,07, alt sınıra kırpma | 925 | 0,586 | 0,425 | evet |
| `acuity` = 0,15, `cutoff` = 0,01, gözlenen boyutlara bölme | 3.552 | 0,645 | 0,423 | evet |
| `acuity` = 0,15, `cutoff` = 0,01, dur ve alt ağı kapat | 1.079 | 0,627 | 0,531 | evet |
| `acuity` = 0,15, `cutoff` = 0,01, alt sınıra kırpma | 1.998 | 0,592 | 0,369 | evet |
| `acuity` = 0,1, `cutoff` = 0,03, gözlenen boyutlara bölme | 1.102 | 0,621 | 0,448 | evet |
| `acuity` = 0,1, `cutoff` = 0,03, dur ve alt ağı kapat | 148 | 0,524 | 0,486 | evet |
| `acuity` = 0,1, `cutoff` = 0,03, alt sınıra kırpma | 453 | 0,515 | 0,358 | evet |

### 6.3 Soru 3'ün çalışma noktaları

| Dünya | Hiyerarşi | NRA-Ü bütçe | NRA-D bütçe | HNSW `ef` |
|---|---|---|---|---|
| 100 kategori, 10.000 karşılaşma | NRA'nın öğrendiği | 12 | 12 | 1 |
| 100 kategori, 10.000 karşılaşma | COBWEB (K2) | 64 | 48 | 2 |
| 100 kategori, 10.000 karşılaşma | COBWEB (K1) | 24 | 16 | 1 |
| 1.000 kategori, 40.000 karşılaşma | NRA'nın öğrendiği | 12 | 12 | 1 |
| 1.000 kategori, 40.000 karşılaşma | COBWEB (K2) | 48 | 48 | 2 |
| 1.000 kategori, 40.000 karşılaşma | COBWEB (K1) | 24 | 16 | 1 |

### 6.4 Protokolden ayrılan noktalar

Protokolün gövdesi değişmedi. Uygulama sırasında verilen kararlar protokolün Ek C'sinde, ilgili koşudan önce yazıldı. Sonucu etkileyebilecek olanlar:

- **COBWEB'in ortalama kuralı (C-3).** Protokol bütün boyutların ortalamasını yazıyordu; başvuru uygulaması düğümde gözlenen boyutlara bölüyor. İkinci kural 2. turda arama uzayına eklendi. Bu, tabanın lehine bir genişletmedir.
- **Ek satırın arama uzayı (C-17).** COBWEB'in 1.000 kategoride ayrıca seçimi için protokolde ızgara yazılmamıştı; koşudan önce Ek C'de tanımlandı.
- **İkinci HNSW ayarı (C-20).** Protokol tek bir HNSW ayarı seçiyordu. Düğüm açma birimi için ikinci bir ayar, sınama tohumları görülmeden donduruldu. Asıl hüküm tek ayarla verildi; ikinci ayarın sonucu ayrı tabloda. Bu, tabanın lehine bir eklemedir.
- **Yeniden sıralamalı tür 2. turda ölçülmedi (C-21).** 1. turda 10.000 kavramda hiçbir ayarda 0,95 Recall@1'e ulaşamadı; 2. turun değişkenleri bunu değiştiremezdi.
- **Geliştirmede yakalanan hata (C-23).** COBWEB sonuç dosyalarını toplayan desen, 1.000 kategori için 100 kategorinin 1000 numaralı tohumunu da yakalıyordu. Dondurmadan önce düzeltildi; 100 kategorideki seçim etkilenmemişti, 1.000 kategorideki ek satır seçimi yeniden yapıldı.
- **Paketlerin yeri (C-1).** İki paket genel Python ortamına değil `karsilastirma/_paketler/` altına kuruldu; `py-search` ve `munkres` gerekmedi.

Öteki uygulama kararları (C-2 ile C-22 arası) Ek C'de tek tek yazılıdır.

**Sınamadan sonra eklenenler.** Hiçbiri bir etiketi ya da hükmü değiştirmez: kurulum maliyeti tablosu (protokol 6.4'ün istediği bilgi; ilk çözümlemede yoktu), Bölüm 4'ün okumasındaki ortalamalardan eğim (protokolde yazılı olmadığı orada belirtildi) ve yorum bölümlerinin tamamı.

---

## 7. Sınırlar

**Verinin sınırları**

- Bütün ölçümler yapay bir dünyadan gelir: 16 elle tanımlı özellik, hiyerarşik kategoriler. Gerçek veriye ya da embedding'lere genellenemez.
- NRA'nın kendi öğrendiği graflar küçüktür (yüz dolayında kavram). Büyük ölçekte yalnızca arama karşılaştırılabildi, o da hazır kurulmuş graflarda.

**Ölçünün sınırları**

- Doğruluk ölçüsü çok sayıda küçük düğüm tutan yöntemi ödüllendirir: küçük ve saf bir düğüm doğru eşlenir. "Eşit bellek" okumasında COBWEB bundan yararlanır; bu yüzden kavram sayısı ve yinelenen kavram oranı doğruluğun yanında verildi.
- DCR'nin tanımı, bir kategorinin üst ve alt düzeydeki iki düğümünü "gereksiz" sayar. Bir ağaç bundan yapısı gereği zarar görür. Tanım değiştirilmedi.
- Eşleme kuralı bir kavramı, alt ağına yazılan karşılaşmaların en kalabalık kategorisine eşler. Bir iç kategorinin kavramı böylece çoğu kez bir alt kategoriye eşlenir ve o iç kategoriden gelen sondalar yanlış sayılır. Etiketleri bilen referansta bu kural tek başına doğruluğu düşürüyor: 100 kategorili dünyada kimlik eşlemesiyle 0,659, çoğunluk eşlemesiyle 0,515. Kural bütün yöntemlere aynı uygulandı; NRA raporundaki tanım değiştirilmedi.
- Ortak puanlayıcı NRA'nın olasılık modelidir. COBWEB'e haksızlık edip etmediği yalnızca COBWEB'in kendi sınıflandırması satırıyla denetlendi.
- Etiketli referans bir üst sınır değildir; kategori başına tek kavram tutar. Daha ince bölen bir yöntem onu geçebilir; 100 kategorili dünyada COBWEB geçti. Protokoldeki "1 − R veriden ve ölçüden gelir" okuması bu yüzden verinin payını olduğundan büyük gösterir.
- Doğruluk eşiği (± 0,05) mutlak farktır. Doğrulukların çok düşük olduğu 1.000 kategorili dünyada oransal olarak büyük farklar "eşit" etiketini alır.
- Maliyet eşiği (1,25) NRA-D'nin 10.000 kavramdaki skor hesabı oranına çok yakın düştü; o etiket eşiğin yerine duyarlıdır.
- Öğrenme maliyetinin ortak bir sayacı yok. İşlemci süresi iki Python uygulamasını karşılaştırır ve koşular sırasında makine başka işlerle paylaşıldı; yalnızca büyüklük sırası için okunmalıdır.
- "Düğüm açma" birimi HNSW için komşu kopyası varsayımına dayanır. NRA'nın mesaj, atlama ve tur ölçülerinin HNSW'de karşılığı yoktur; koordinasyon maliyeti karşılaştırılamadı.

**Tabanların sınırları**

- İki taban da bu iş için yazılmış koddur. İkisi de hazır kütüphanelerle çapraz denetlendi (Bölüm 2.2), ama denetim yalnızca kütüphanenin yapabildiği kipleri kapsar: COBWEB'de `cutoff` = 0, HNSW'de Öklid uzaklığı.
- COBWEB sıraya duyarlıdır; tek bir sırayla ölçüldü (akışın sırası).
- CLASSIT'in `cutoff` kuralı makalede formül olarak verilmiyor. İki okuma denendi; başka okumalar olabilir.
- HNSW dizini akışın sonunda bir kez kuruldu. Kavramlar değişirken dizini güncel tutmanın maliyeti ölçülmedi; bu, birleşimin lehinedir.
- HNSW metrik olmayan bir skorla arandı. Başka bir köprü daha iyi ya da daha kötü sonuç verebilir.
- HNSW'nin seçim kuralı kurulum maliyetine bakmaz. Seçilen ayarın kurulumu çok pahalıdır (Bölüm 4); kurulum maliyetini de gözeten bir kural başka bir ayar seçerdi.

**Eşitliğin sınırları**

- NRA 1.000 kategorili dünyada ayarlanmadı; asıl karşılaştırmada COBWEB de ayarlanmadı. O ölçekteki sonuç, iki yöntemin de küçük ölçekte seçilmiş ayarlarla ne yaptığını gösterir. COBWEB'in K2 ayarı o ölçekte çoğu tohumda ağaç kuramadı; o satırdaki "eşit" etiketi bir denklik göstergesi olarak okunmamalı (Bölüm 3).
- "Eşit kavram sayısı" okumasında COBWEB'in ağacı daha çok düğümle öğrenilir, sonra indirilir. "Aynı sayıda kavramla öğrenme" değil, "aynı sayıda kavramla okuma"dır. 1.000 kategorili dünyada bu ağaç öğrenme sırasında NRA'nın öğrenme belleğini de aştı.
- Aramada HNSW'nin belleği NRA-Ü'nün dizin belleğiyle sınırlandı. NRA-D'nin dizin belleği bunun çok üstündedir; skor hesabı karşılaştırmasında NRA-D, HNSW'den çok daha fazla dizin belleği kullanır.
- NRA'nın tabanlarda karşılığı olmayan işlevleri (çağrışım ve olay belleği, mesajlaşma) öğrenme süresine dahildir; taban yöntemler bu işleri yapmaz.

**Bu karşılaştırmanın yanıtlamadığı sorular**

- NRA gerçek algılayıcı verisinde ya da embedding'lerde var olan yöntemlere göre nerede durur?
- 10.000 kavramın ötesinde ne olur?
- Burada olmayan yöntemler (çevrimiçi kümeleme, ağaç tabanlı kesin arama yapıları, başka yaklaşık arama dizinleri) NRA'ya göre nerede durur?
- NRA'nın tabanlarda karşılığı olmayan yetenekleri ne kadar değerlidir?
- NRA'nın parametreleri büyük ölçekte ayarlansaydı sonuç değişir miydi?

---

## 8. Dosyalar ve yeniden üretim

| Yer | İçerik |
|---|---|
| `karsilastirma/PROTOKOL.md` | Onaylanan protokol; Ek C'de uygulama ayrıntıları ve doğrulama sonuçları |
| `karsilastirma/cobweb.py`, `hnsw.py` | Tabanlar |
| `karsilastirma/donusum.py`, `olcu.py` | Hiyerarşiyi NRA biçimli grafa çeviren kod; ortak puanlayıcı, bellek sayımı, etiketler |
| `karsilastirma/isler.py`, `kos.py`, `kos2.py`, `secim.py`, `tohum.py` | Deney işleri, yürütücü, geliştirme seçim kuralları, tohum kümeleri |
| `karsilastirma/on_birlesim.py`, `sinama_hnsw_kalan.py` | Yardımcı yürütücüler: birleşim işinin geliştirmedeki ön koşusu (Ek C-22); HNSW sınama işlerinin ikinci yürütücüsü (Bölüm 6) |
| `karsilastirma/ozet.py` | Dosya özetleri (SHA-256) |
| `karsilastirma/analiz.py`, `tablolar.py`, `rapor_yaz.py`, `rapor_metni.py` | Çözümleme ve bu raporun üreticisi |
| `karsilastirma/denetim.py` | Bağımsız denetim: başlıca sayıları ham dosyalardan yeniden hesaplar, disiplin koşullarını sınar |
| `karsilastirma/sinamalar/` | 22 birim sınaması |
| `karsilastirma/capraz/` | Kütüphanelerle çapraz denetim betikleri |
| `karsilastirma/_paketler/` | Çapraz denetim için kurulan iki paket (`faiss-cpu`, `concept_formation`); silinebilir |
| `karsilastirma/duman/` | Protokol yazılırken ve kod denenirken kullanılan duman betikleri |
| `results/karsilastirma/dogrulama/` | Çapraz denetim ve düzenek doğrulaması çıktıları |
| `results/karsilastirma/gelistirme/` | Geliştirme koşularının bütün çıktıları (seçilmeyen ayarlar dahil) |
| `results/karsilastirma/donmus_secimler.json` | Dondurulan seçimler, çalışma noktaları, geliştirme günlüğü, dosya özetleri |
| `results/karsilastirma/sinama/` | Sınama koşularının tohum başına çıktıları. `ozet.json` bu rapordaki sınama sayılarının kaynağıdır; `ozet_ilk.json` dondurulmuş çözümleme kodunun ilk çıktısı, `bagimsiz_denetim.json` bağımsız denetimin dökümüdür |

Yeniden üretim (koşular `PYTHONDONTWRITEBYTECODE=1` ile yapıldı):

```bash
python -m pytest karsilastirma/sinamalar -q
```

```bash
python -m karsilastirma.analiz
```

```bash
python -m karsilastirma.denetim
```

```bash
python -m karsilastirma.rapor_yaz
```

Sınama koşuları `python -m karsilastirma.kos` adımlarıyla yapıldı (adımlar `kos.py` ve `kos2.py` başında yazılı). Sınama tohumları artık görülmüştür; aynı tohumlarda yeniden koşmak yeni bir sınama sayılmaz.
