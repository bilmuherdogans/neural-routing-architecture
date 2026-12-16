# NRA karşılaştırma protokolü: COBWEB/CLASSIT, HNSW ve ikisinin birleşimi

| Alan | Değer |
|---|---|
| Durum | **Onaylandı.** Kullanıcı 16 Kasım 2026'da "Onayla, paketlerle" yanıtını verdi: Bölüm 12'deki dokuz nokta önerildiği gibi kabul edildi, iki paket çapraz denetim için kurulacak. Bu tarihten sonra protokol değişmez; uygulamada çıkan ayrıntılar Ek C'ye yazılır |
| Tarih | 16 Kasım 2026 |
| Dayanak | `NRA_v0.1_Sozlesme.md` 0.1.0: 15.3 (tabanlar), 15.5 (disiplin), 15.2 (ölçümler), 7.5 ("aynı sonuç seçimi bütün karşılaştırma tabanlarına da uygulanır") |
| NRA sayıları | `nra` paketi içe aktarılıp çalıştırılarak üretilir. `nra/` altında hiçbir dosya değiştirilmez |
| Yazılacak yerler | `karsilastirma/`, `results/karsilastirma/`, sonunda `NRA_Karsilastirma_Raporu.md` |

Bu belge, karşılaştırmanın nasıl yapılacağını koşulardan **önce** sabitler: hangi yöntem nasıl kurulur, ne sayılır, hangi tohumlar kullanılır, hangi sonuç nasıl okunur. NRA kaybedebilir; sonuç ne çıkarsa o yazılır. Sınamadan sonra ayar değiştirip yeniden denemek yoktur.

---

## 1. Sorular ve karşılaştırılan düzenler

Üç soru:

1. **Öğrenme.** Aynı karşılaşma akışında COBWEB/CLASSIT'in kurduğu hiyerarşi, NRA'nın öğrendiğine göre nasıl? NRA'nın 0,40'lık doğruluğu yöntemin zayıflığı mı, verinin zorluğu mu?
2. **Arama.** Aynı kavram kümelerinde HNSW, tam aramanın bulduğu kavramı hangi doğrulukla ve kaç değerlendirmeyle buluyor? NRA'nın iki düzenine göre nerede duruyor, büyüme üssü ne?
3. **Birleşim.** COBWEB/CLASSIT hiyerarşisi ile HNSW araması birlikte NRA'nın yaptığını yapıyor mu?

Düzenler ve kısaltmalar:

| Kısaltma | Düzen |
|---|---|
| NRA-Ü | Şimdiki tasarım: kutu zarfı, düzey düzey arama (şartname 0.1.0) |
| NRA-D | Deney kolu: sıkı zarf (128 bölme) ve tur başına en iyi 8 dal (`nra.search_arm`; 0.2 taslağında 14.12, onay bekliyor) |
| Tam arama | Bütün kavramların kanıtı hesaplanır (`System.exhaustive`). Doğruluğun ölçütüdür |
| CW | COBWEB/CLASSIT ile kurulan hiyerarşi |
| HNSW | Bir kavram kümesi üzerine kurulan HNSW dizini |
| CW+HNSW | CW'nin kurduğu kavramlar üzerinde HNSW araması |

Öğrenmeyi her zaman NRA-Ü yürütür. NRA-D yalnızca bir arama düzenidir; rapora göre öğrenme kararlarını değiştirmez.

---

## 2. Uygulama seçimi

| Taban | Seçim | Neden |
|---|---|---|
| Tam arama | Var olan kod (`nra.recognition.exhaustive`) | Simülasyonda hazır |
| COBWEB/CLASSIT | Kendi yazacağım kod (Python, numpy) | Aşağıda |
| HNSW | Kendi yazacağım kod (Python, numpy) | Aşağıda |
| CW+HNSW | Yukarıdaki iki kodun birlikte kullanımı | — |

**Öneri: paket kurmadan, kendi kodumla.** Bu yol indirme gerektirmez. İki hazır paket yalnızca çapraz denetim için işe yarar; kurulup kurulmayacakları kullanıcının kararıdır (Bölüm 12).

### 2.1 COBWEB/CLASSIT neden kendi kodumla

- Hazır paket `concept_formation` (0.3.9; saf Python; COBWEB ve sayısal özellikli COBWEB/3) incelediğim sürümde **kesme eşiği (`cutoff`) içermiyor**: her karşılaşma ayrı bir yaprak olur. 10.000 karşılaşmada bu 10.000'den çok düğüm demektir; NRA ile karşılaştırılabilir bellek sınırı kurulamaz. Duyarlık tabanı (`acuity`) da ayarlanamıyor; sabit bir değer olarak gömülü.
- CLASSIT makalesi iki parametreyi de tanımlar (Gennari, Langley ve Fisher 1989, Bölüm 4.2–4.3). Bu ikisini uygulamak zorundayım; hazır pakette olmadığına göre kodu yazmak gerekiyor.
- Kendi kodumda düğümler NRA'nın tuttuğu istatistiklerle aynı sayaçları tutar (boyut başına gözlenme sayısı, toplam, kareler toplamı; tam sayı). Böylece bir COBWEB ağacı kayıpsız biçimde NRA biçimli bir grafa çevrilir ve iki yöntem aynı puanlayıcıdan geçer (Bölüm 4.2).
- Sayaçlar (skor hesabı sayısı, bellek) kodun içinden alınır.

### 2.2 HNSW neden kendi kodumla

- Hazır kütüphaneler yalnızca yerleşik vektör uzaklıklarıyla çalışır (L2, iç çarpım, kosinüs ve benzerleri). NRA'nın kanıtı maskeli bir olabilirlik oranıdır; onunla doğrudan arama hazır kütüphanede yapılamaz (Bölüm 3).
- Karşılaştırmanın temel ölçüsü değerlendirme sayısıdır. Kendi kodumda bunu ben sayarım.
- `hnswlib` (0.8.0) PyPI'de yalnızca kaynak paket olarak duruyor; Windows ve Python 3.13'te C++ derleyicisi ister.
- Algoritma kısa ve açık tanımlıdır (Malkov ve Yashunin 2020, Algoritma 1, 2, 4, 5). 10.000 kavramda Python'la bir dizin yaklaşık bir dakikada kuruluyor (Ek A).

### 2.3 Kendi kodun riski ve denetimi

Kendi yazdığım taban, olgun bir kütüphaneden zayıf olabilir. Bu, tabanı zayıf kurmak anlamına gelir ve NRA'yı haksız yere iyi gösterir. Önlemler:

- Her tabanın birim sınamaları koşulardan önce yazılır (Bölüm 8.6).
- İsteğe bağlı çapraz denetim (indirme gerektirir; karar kullanıcının):

| Paket | Ne için | Boyut ve bağımlılık |
|---|---|---|
| `faiss-cpu` 1.16.0 | Kendi HNSW kodumun L2 kipinde aynı vektörlerde kütüphaneyle benzer doğruluk–maliyet eğrisi verdiğini görmek | Python 3.13 / Windows tekerleği 16,6 MB; `numpy`, `packaging` |
| `concept_formation` 0.3.9 | Kendi COBWEB kodumun `cutoff = 0` iken aynı veride aynı kategori yararı değerlerini verdiğini görmek | 0,3 MB; `py-search`, `munkres`. Python 3.13'te çalışıp çalışmadığı denenmedi |

Paketler kurulursa yalnızca denetimde kullanılır; sonuç tablolarındaki sayılar yine kendi kodumdan gelir.

---

## 3. Kanıt ile uzaklık farkı

NRA'nın kanıtı bir olabilirlik oranıdır ve yalnızca gözlemde bilinen boyutlar üzerinden hesaplanır:

```text
E(c, x) = Σ_{k ∈ K_x} [ log p_c(x_k) − log p_0(x_k) ]
```

HNSW ise iki şey ister: dizini **kurarken** kavramdan kavrama bir uzaklık, **ararken** sorgudan kavrama bir uzaklık. Burada sorgu bir noktadır, kavram bir dağılımdır; ikisi aynı türden nesne değildir.

Farkı kapatmanın birden çok yolu var ve hangisinin iyi olduğu baştan belli değil. Duman denemesinde, 10.000 kavramlık aynı kümede ve en yüksek çabada (`ef` = 128), Recall@1 seçilen yola göre 0,72 ile 0,99 arasında değişti (Ek A). Bu yüzden yolu akıl yürütmeyle seçmiyorum; aşağıdaki türlerin hepsi arama uzayına girer ve en iyisi geliştirme tohumlarında seçilir.

**Ararken:**

| Tür | Sorgudan kavrama skor | Kime yarar |
|---|---|---|
| Doğrudan kanıt | `E(c, x)`'in kendisi, maskeyle | HNSW'ye yarar: ölçütle aynı skoru kullanır, eksik özellik sorunu kalmaz. Hata yalnızca çizgede yol bulmaktan gelir |
| Merkez uzaklığı + yeniden sıralama | Ölçekli merkezlere maskeli Öklid uzaklığı; en yakın `k` aday kanıtla yeniden sıralanır | HNSW'ye zarar verir: Öklid sırası kavramların farklı genişliklerini görmez, `k` büyümek zorunda kalır. Ama hazır kütüphaneyle yapılabilecek olan budur |

**Kurarken (kavramdan kavrama):**

| Tür | Tanım |
|---|---|
| Merkez uzaklığı | Kavramın merkezi (sürekli boyutta konum, ikili boyutta olasılık), arka planın ölçeğine bölünür; kare Öklid uzaklığı |
| KL-geri | `d(a, b) = KL(p_b ‖ p_a)`: b'den gelen bir gözlemi a ne kadar iyi açıklar |
| KL-ileri | `d(a, b) = KL(p_a ‖ p_b)` |
| Jeffreys | İkisinin toplamı (simetrik) |

KL hesabında sürekli boyutlar aynı ortalama ve varyanslı Gauss ile, ikili boyutlar Bernoulli ile temsil edilir. Bu yaklaşım yalnızca çizgenin biçimini etkiler; arama skoru kesindir.

**Bu köprünün kime avantaj sağlayabileceği:**

- **HNSW lehine.** Doğrudan kanıt türünde HNSW, NRA'nın kanıt formülünü ve maskesini hazır alır. Kendi başına bir vektör dizini bunu yapamazdı.
- **HNSW aleyhine.** Kanıt ve KL bir metrik değildir (simetri ve üçgen eşitsizliği yok). HNSW çoğunlukla metrik uzaklıklarla kullanılır ve öyle sınanmıştır; metrik olmayan bir uzaklıkla da çalıştırılabilir ama iyi sonuç vereceğinin güvencesi yoktur.
- **NRA lehine.** NRA'nın zarfı eksik boyutları ve farklı genişlikleri doğuştan taşır. HNSW için bunlar sonradan eklenmiş bir uyarlamadır.
- **Sayımda.** Her HNSW skor hesabı bir NRA kanıt hesabıyla aynı sayılır. Merkez uzaklığı gerçekte daha ucuzdur ama o da bir sayılır; bu, yeniden sıralamalı türün aleyhinedir.

COBWEB'de benzer bir fark var: COBWEB olabilirlik değil kategori yararı kullanır. Bu fark ortak puanlayıcıyla kapatılır (Bölüm 4.2).

---

## 4. Ortak kurallar

### 4.1 Veri

Bütün yöntemler aynı dünyayı, aynı karşılaşmaları aynı sırayla ve aynı sorguları görür. Hepsi `nra` paketinin üreteçlerinden gelir; rapordaki kurulumla aynıdır.

| Veri | Üretim | Not |
|---|---|---|
| Dünya | `make_world(WorldConfig(n_categories=K), seed)` | 8 sürekli + 8 ikili özellik, %5 bilinmeyen boyut |
| Öğrenme akışı | `Stream(w, seed, n)` | 100 kategori ve 10.000 karşılaşma; 1.000 kategori ve 40.000 karşılaşma |
| Sondalar (doğruluk) | `query_set(w, seed + 7, 1000, novel_frac=0)` | İlk 300'ü rapordaki sondalarla aynı kuraldandır; ayrıca verilir |
| Kurulmuş graf (arama) | `build_constructed(w, cfg, seed + 1, extra_parents_frac=0.05)` | 100, 1.000 ve 10.000 kavram |
| Arama sorguları | `query_set(w, seed + 2, 1000, novel_frac=0.1)` | %10'u kategori dışı gürültü; ilk 300'ü rapordaki kuraldan |
| Öğrenilmiş graflarda arama sorguları | `query_set(w, seed + 8, 1000, novel_frac=0.1)` | Soru 3 |

- Her karşılaşma her yönteme **bir kez** verilir. Akışı yeniden okumak, karıştırmak ya da toplu yeniden kurmak yoktur.
- Gerçek kategori hiçbir yönteme verilmez; yalnızca puanlamada kullanılır.
- Sahne kimliği her yönteme açıktır. NRA kullanır; COBWEB'in sahne kavramı olmadığı için kullanmaz.

### 4.2 Ortak puanlayıcı

Şartname 7.5: "Aynı sonuç seçimi tam aramaya ve bütün karşılaştırma tabanlarına da uygulanır." Bu yüzden her hiyerarşi NRA biçimli bir grafa çevrilir ve NRA'nın kendi ölçüm kodundan geçer.

Çevirme kuralı:

1. Kök dışındaki her düğüm bir kavram olur. COBWEB'in kökü bütün karşılaşmaları tutar; NRA'da karşılığı arka plandır ve kavram değildir.
2. Kavramın `aggregate_stats`'ı düğümün altındaki bütün karşılaşmaların, `exclusive_stats`'ı yalnızca o düğümde duranların istatistiğidir.
3. Öngörü dağılımı NRA'daki gibi kurulur: `aggregate_stats` ile ebeveynin öngörüsünden alınan doğum önseli (κ = 4); en üstteki kavramların önseli arka plandır.
4. Arka plan akıştaki bütün karşılaşmalardır.
5. Yönlendirme tabloları ve zarflar NRA'nın kendi işlemleriyle kurulur.

Puanlama, NRA'nın donmuş değerleriyle yapılır: `T_tanı = 6`, `δ_iniş = 1`, `s_min = 1,5`. **Puanlayıcının tabana göre ayarlanan hiçbir parametresi yoktur.**

Bu seçimin riski: puanlayıcı NRA'nın olasılık modelidir ve COBWEB'e yabancıdır. Bunu görmek için COBWEB'in kendi sınıflandırması (ağaçtan yukarıdan aşağı inmek) ayrı bir satır olarak ölçülür. Kendi sınıflandırması ortak puanlayıcıdan 0,05 ya da daha yüksek doğruluk verirse hüküm "puanlayıcıya bağlı" diye işaretlenir ve iki sonuç yan yana yazılır.

### 4.3 İşlem ölçüleri: iki birim

Arama maliyeti iki birimle sayılır. İkisi de raporlanır.

**Birim A — skor hesabı.** Sorgu ile saklı tek bir kayıt arasında yapılan her skor ya da sınır hesabı. "Değerlendirme sayısı" dendiğinde bu birim kastedilir.

| Yöntem | Ne sayılır |
|---|---|
| NRA | Ziyaret edilen her kavramın kanıt hesabı (`V_kavram`, `EVALUATE` dahil) **artı** her tablo kaydı için hesaplanan üst sınır (`ENTRY` tablosu dahil) |
| HNSW | Sorguya uzaklığı hesaplanan farklı kavram sayısı, üst katmanlar dahil. Bir kavram sorgu başına en çok bir kez sayılır. Yeniden sıralamalı türde yeniden sıralanan adaylar eklenir |
| COBWEB'in kendi sınıflandırması | Skoru hesaplanan düğüm sayısı |
| Tam arama | Kavram sayısı |

**Birim B — düğüm açma.** Şartnamenin "ziyaret" ölçüsü (15.2).

| Yöntem | Ne sayılır |
|---|---|
| NRA | `V_toplam = V_kavram + V_dizin` |
| HNSW | Komşu listesi okunan düğüm sayısı, üst katmanlar dahil |

Birim B'nin bir koşulu var. NRA'da bir düğüm çocuklarının sınırını yerinde hesaplar, çünkü zarflarının kopyasını tutar. HNSW'de bir düğümün komşularının skorunu yerinde hesaplayabilmesi için komşu prototiplerinin kopyasını tutması gerekir (bağlantı başına 32 sayı). Kural:

- Bu kopyaların belleği HNSW'nin dizin belleğine eklenir.
- Toplam, karşılaştırılan NRA kolunun dizin belleğini aşmıyorsa HNSW'nin Birim B değeri açılan düğüm sayısıdır.
- Aşıyorsa kopya tanınmaz: her komşu kendi skorunu kendisi hesaplar, yani ziyaret edilmiş olur. O karşılaştırmada HNSW'nin Birim B değeri Birim A değerine eşit alınır.

Beklenen sonuç: NRA-Ü'nün dizin belleği küçüktür (kavram başına yaklaşık 67 sayı), kopya sığmaz. NRA-D'ninki büyüktür (yaklaşık 1.110 sayı), `M ≤ 16` iken kopya sığar. Kesin sayılar koşuda ölçülür.

Birim A'da NRA'nın sınır hesabı bir kanıt hesabıyla aynı sayılır. Gerçekte kutu zarfının sınırı bir kanıt hesabından pahalı, sıkı zarfınki ucuzdur; bu fark `yerel hesap` sayacıyla ayrıca verilir.

**Öğrenme maliyeti** için ortak bir sayaç yok: NRA'nın sayaçları pekiştirmedeki kümeleme hesabını saymıyor. Bu yüzden iki şey raporlanır: aynı makinede, tek iş parçacığında ölçülen işlemci süresi (1.000 karşılaşma başına saniye) ve her yöntemin kendi sayacı. İşlemci süresi uygulamaya bağlıdır; yalnızca büyüklük sırası için okunur.

### 4.4 Bellek ölçüsü

Birim: saklanan sayı (her biri 8 bayt). Kimlikler ve bağlantılar da birer sayı sayılır.

| Kalem | Sayı |
|---|---|
| NRA kavramı | `exclusive_stats` 49 + `aggregate_stats` 49 + doğum önseli 64 + kendi zarfı |
| NRA tablo kaydı | Zarf kopyası (kutu 64; sıkı zarf 1.056) + kimlik |
| NRA öğrenme depoları | Etkin örnek ve giriş havuzu (kayıt başına 35), çözülmemiş kayıtlar, sınanan adaylar ile süren birleştirme ve terfi sınamaları |
| COBWEB düğümü | İstatistik 49 + iki bağlantı |
| HNSW | Bağlantı başına 1, düğüm başına 1 (düzey); Birim B için kopya tanınırsa bağlantı başına 32 daha |

- **Arama karşılaştırmasında** kavramın dağılım parametreleri (32 sayı) her yöntemde aynıdır ve sayılmaz; karşılaştırılan "dizin belleği"dir.
- **Öğrenme karşılaştırmasında** NRA'nın yalnızca tanıma ve öğrenmeye yarayan belleği sayılır. Çağrışım bağlantıları, sahne sayaçları ve özetleri ile olay belleği sayılmaz: tabanlarda karşılığı olan bir işlev yok.
- Deney düzeneğinin kayıtları (gerçek kategoriler, karşılaşma günlüğü) hiçbir yöntemde sayılmaz.
- Bellek akışın sonunda ölçülür.

### 4.5 Eşit koşul kurallarının karşılığı

| Şartname 15.3 | Bu protokolde |
|---|---|
| Aynı girdi | Aynı dünya, aynı akış ve sıra, aynı sorgular; tek geçiş (4.1) |
| Aynı işlem bütçesi | Öğrenme: taban, NRA'nın işlemci süresini aşan bir ayarla seçilemez (8.3). Arama: maliyet eşit Recall@1'de karşılaştırılır; tam eğriler de verilir (6.3) |
| Karşılaştırılabilir bellek | Öğrenme: iki okuma, eşit kavram sayısı ve eşit bellek (5.3). Arama: HNSW'nin dizin belleği NRA-Ü'nünkini aşamaz (8.2) |
| Aynı puanlama | Ortak puanlayıcı (4.2) |

Sınırlar tek yönlüdür: taban hiçbir zaman NRA'dan çok kaynak kullanamaz. Tersi olabilir ve raporlanır.

---

## 5. Soru 1 — Öğrenme

### 5.1 Düzen

- İki dünya boyu: 100 kategori ve 10.000 karşılaşma; 1.000 kategori ve 40.000 karşılaşma.
- NRA, rapordaki kurulumla koşar: `Config(seed)`, `verify_structural="cheap"`, `verify_probes=2`; parametreler donmuş.
- COBWEB/CLASSIT aynı akışı aynı sırayla bir kez görür.
- İkisinin kurduğu hiyerarşi ortak puanlayıcıdan geçer.

### 5.2 COBWEB/CLASSIT'in tanımı

**Düğüm.** Karşılaşma sayısı ve boyut başına üç sayaç (gözlenme sayısı, toplam, kareler toplamı).

**Skor.** Bir düğümün "beklenen doğru tahmin"i, boyutların ortalamasıdır:

```text
ikili boyut   : P(1)² + P(0)²
sürekli boyut : (gözlenme oranı)² · 1 / (2·√π · σ')
```

- Olasılıklar düğümün karşılaşma sayısına bölünerek bulunur. Eksik bir özellik hiçbir değere sayılmaz (bilinmeyen sıfır değildir); yalnızca o boyutun katkısını küçültür.
- `σ'`: düğümün standart sapması, bütün karşılaşmaların o anki standart sapmasının iki katına bölünür (ölçekleme), sonra `acuity` uygulanır.

**Kategori yararı.** Bir düğümün çocuklarına bölünmesinin değeri:

```text
CU = [ Σ_k P(C_k) · BDT(C_k) − BDT(ebeveyn) ] / K        (BDT: beklenen doğru tahmin, K: çocuk sayısı)
```

**Denetim** (Fisher 1987). Karşılaşma kökten aşağı iner. Her düğümde dört işlemin kategori yararı hesaplanır ve en yükseği uygulanır:

1. en iyi çocuğa yerleştir ve oradan devam et,
2. yeni bir çocuk aç,
3. en iyi iki çocuğu yeni bir düğüm altında birleştir ve oradan devam et,
4. en iyi çocuğu çocuklarına böl ve aynı düğümde yeniden değerlendir.

Yaprağa gelindiğinde yaprak ikiye ayrılır: eski içerik ve yeni karşılaşma. Eşitlikler kimlikle, deterministik çözülür.

**`acuity`** (CLASSIT). `σ'` için alt sınır. İki biçimi var; ikisi de arama uzayındadır: alt sınıra kırpma (CLASSIT makalesi) ve karesel toplam (`concept_formation`).

**`cutoff`** (CLASSIT). En iyi işlemin kategori yararı `cutoff`'un altındaysa iniş durur; karşılaşma o düğümün istatistiklerine katılır ve ayrı bir düğüm açılmaz. Yaprakta aynı kural ikiye ayırma için uygulanır. Makale kuralı sözle tanımlıyor, formül vermiyor; bu yüzden iki okuma arama uzayındadır: yalnızca durmak (makalenin anlatımı) ve durup o düğümün alt ağını kapatmak (Weka'daki uygulama).

### 5.3 Bellek eşitliğinin iki okuması

Duman denemesi, "karşılaştırılabilir bellek"in nasıl okunduğunun sonucu belirlediğini gösterdi (Ek A). NRA belleğinin çoğunu örnek depolarına harcar ve az kavram tutar; COBWEB örnek saklamaz ve çok düğüm tutar. İki okuma da savunulabilir, bu yüzden ikisi de ölçülür ve hüküm ikisine birlikte bakar (9.2).

| Okuma | COBWEB tarafı | Sorduğu soru |
|---|---|---|
| **K1 — eşit kavram sayısı** | Ağaç, aynı dünyada NRA'nın öğrendiği kavram sayısına indirilir | Aynı sayıda kavramla kim daha doğru? |
| **K2 — eşit bellek** | Ağacın tamamı; belleği aynı dünyada NRA'nın öğrenme belleğini aşamaz | Aynı baytla kim daha doğru? |

K1'de ağacı `n` düğüme indirmenin iki yolu arama uzayındadır:

- **En kalabalık `n` düğüm.** Hiyerarşi korunur. Bir düğüm çocuklarından kalabalık olduğu için seçilen küme atalarını da içerir.
- **`n` düğümlü kesit.** Kökün çocuklarından başlanır; en kalabalık düğüm çocuklarıyla değiştirilir, sayı `n`'yi aşmayacak biçimde sürdürülür. Sonuç düzdür (hiyerarşi yok).

İki yolda da atılan düğümlerin karşılaşmaları en yakın tutulan ataya geçer; ata yoksa sahipsiz kalır. Ağaç zaten `n` düğümden küçükse olduğu gibi kullanılır.

K2'de ağaç bellek sınırını aşarsa en kalabalık düğümler tutularak sınıra indirilir ve aşım raporlanır.

### 5.4 Referans satırları

"Yöntem mi, veri mi" sorusu yalnızca iki yöntemi yan yana koyarak yanıtlanamaz. Üç referans eklenir. Bunlar taban değildir; ayarlanacak parametreleri yoktur.

| Referans | Tanım | Ne gösterir |
|---|---|---|
| **Etiketli referans** | Aynı akış; her karşılaşma gerçek kategorisine yazılır, gerçek hiyerarşi kullanılır; kategori başına bir kavram | Etiketleri bilen bir öğrencinin bu akışta, bu ölçüyle aldığı |
| **Akışın kapsaması** | Akışta hiç görünmeyen ve en az 30 kez görünen kategorilerin payı; sondaların bu gruplara dağılımı | Hiçbir öğrencinin öğrenemeyeceği kısım |
| **Kurulmuş graf** | Rapordaki düzen: gerçek hiyerarşi, kategori başına 30 örnek | Dengeli veriyle ulaşılan (raporda 0,86) |

Etiketli referans iki eşlemeyle puanlanır: kavramın kendi kategorisiyle (kimlik) ve öğrenilmiş graflarda kullanılan çoğunluk kuralıyla. İkincisi, eşleme kuralının kendisinin ne kadar puan götürdüğünü gösterir. Etiketli referans kesin bir üst sınır değildir; çok sayıda küçük düğüm tutan bir yöntem onu geçebilir.

### 5.5 Ölçüler

Hepsi rapor 9.5'teki tanımlarla ve `nra.metrics` işlevleriyle hesaplanır.

| Ölçü | Tanım |
|---|---|
| **Gerçek kategori doğruluğu (b, katı)** — birincil | En yüksek kanıtlı kavram `b`; kanıtı `T_tanı`'yı geçiyorsa ve `b`'nin eşlemesi sondanın gerçek kategorisiyse doğru. Eşleme: kavramın alt ağına atanmış karşılaşmaların çoğunluk kategorisi |
| Doğruluk (raporlanan, esnek) | Raporlanan kavramın eşlemesi sondanın kategorisi ya da atası |
| Kavram sayısı, kök sayısı, derinlik | — |
| Kavramı olan kategori | Kavramların doğrudan sahip oldukları karşılaşmalara göre çoğunluk kategorilerinin farklı sayısı |
| Yinelenen kavram oranı (son durum) | 1 − kavramı olan kategori / kavram sayısı |
| DCR | Gereksiz oluşturma / toplam oluşturma. COBWEB'de her düğüm oluşturma bir doğumdur; doğumdaki üyelerin çoğunluk kategorisi daha önceki bir doğumun çoğunluk kategorisiyse gereksiz sayılır. Yalnızca K2 için |
| Öğrenme maliyeti | İşlemci süresi (sn / 1.000 karşılaşma); yöntemin kendi sayacı |
| Bellek | Saklanan sayı (4.4) |

İkincil, her yönteme aynı biçimde:

- eşiksiz doğruluk (`T_tanı` uygulanmadan `b`'nin eşlemesi),
- akışta en az 30 kez görülen kategorilerden gelen sondalardaki doğruluk,
- COBWEB'in kendi sınıflandırmasıyla doğruluk ve sorgu başına skor hesabı.

"Yanlış mevcut kavram oranı" yalnızca NRA için verilir. Tanımı NRA'nın "güçlü bölge" ayrımına dayanır; COBWEB'de karşılığı yoktur ve tanımı eğmeden uygulanamaz.

---

## 6. Soru 2 — Arama

### 6.1 Düzen

- Kavram kümeleri: rapordaki kurulmuş graflar, 100, 1.000 ve 10.000 kavram (%5 ek ebeveyn).
- Ölçüt: her sorguda tam aramanın en yüksek kanıtlı kavramı.
- NRA-Ü ve NRA-D aynı graf üzerinde, `nra.search_arm.arm_recognize` ile ölçülür. Rapor, kutu zarfı ve düzey düzey kolun üretimdeki aramayla sorgu sorgu aynı olduğunu göstermişti; her graf ve tohumda ilk 100 sorguda yeniden denetlenir.
- HNSW aynı kavramların öngörü dağılımları üzerine kurulur.

### 6.2 HNSW'nin tanımı

Malkov ve Yashunin (2020):

- Ekleme: Algoritma 1. Katman araması: Algoritma 2. Komşu seçimi: Algoritma 4 (sezgisel). Arama: Algoritma 5.
- Düzey çarpanı `mL = 1 / ln M`; taban katmanda en çok `2M`, üst katmanlarda `M` bağlantı.
- Kavramlar tohumlu rastgele bir sırayla eklenir.
- Sonuç, taban katmandaki aday listesinin en yüksek kanıtlı kavramıdır.
- Uzaklık türleri Bölüm 3'tedir.

### 6.3 Çalışma noktaları ve eşit koşul

NRA'nın kesin rejimi ayarsızdır ve her sorguda tam aramayla aynı sonucu verir. Öteki düzenlerin birer çaba düğmesi vardır: NRA'nın bütçeli rejiminde ziyaret bütçesi, HNSW'de `ef`.

- **Izgaralar** (yaklaşık 1,5 katlık adımlar; iki yönteme aynı incelikte):
  - bütçe: 8, 12, 16, 24, 32, 48, 64, 96, 128, 192, 256, 384, 512, 768, 1.024, 1.536, 2.048;
  - `ef`: 1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64, 96, 128, 192, 256.
- **Çalışma noktası kuralı** iki yönteme aynıdır: her kavram ölçeği için, geliştirme tohumlarında ortalama Recall@1'i hedefe ulaştıran en küçük ızgara değeri. İki hedef: 0,95 (şartnamenin bütçeli rejim hedefi) ve 0,99.
- Bütçeli NRA yinelemesiz ölçülür (rapor 9.2.1'deki gibi).
- Sınamada ızgaranın tamamı ölçülür ve eğriler verilir. Hüküm, geliştirmede seçilen noktayla verilir. O nokta sınamada 0,95'in altında kalırsa, o yöntem için sınama eğrisinde 0,95'e ulaşan en küçük nokta kullanılır; iki sayı da yazılır. Kural mekaniktir ve iki yönteme aynıdır.

### 6.4 Ölçüler

| Ölçü | Tanım |
|---|---|
| **Recall@1** | Tam aramayla aynı en iyi kavramı bulan sorgu / bilinen kavram sorgusu. Bilinen: tam aramanın `NO_MATCH` demediği sorgu (15.2) |
| **Skor hesabı / sorgu** (Birim A) | 4.3. Bütün sorguların ortalaması (gürültü sorguları dahil); bilinen sorguların ortalaması ayrıca |
| **Düğüm açma / sorgu** (Birim B) | 4.3 |
| **Büyüme üssü α** | Tohum başına 100, 1.000 ve 10.000 kavramdaki maliyete log–log doğru uydurması (`harness.fit_alpha`); iki birim için; NRA'nın kesin rejimi ve her düzenin 0,95 noktası için |
| Rakip kümesi | Tam aramanın rakip kümesinin (7.5) eksiksiz bulunduğu sorgu oranı |
| Dizin belleği | Kavram başına saklanan sayı (4.4) |
| Kurulum maliyeti | HNSW: kurulumdaki uzaklık hesabı sayısı ve süre. NRA: kurulum süresi. Bilgi içindir; hüküm verilmez |
| Mesaj, atlama, tur | Yalnızca NRA için; HNSW'de karşılığı yok |

Ayrı bir satır olarak yazılır, sayısal hükme girmez: NRA'nın kesin rejimi tam aramayla aynı sonucu **güvenceyle** verir; HNSW'nin böyle bir güvencesi yoktur.

---

## 7. Soru 3 — Birleşim

### 7.1 Düzen

Soru 1'in sınama dünyalarında, akış bittikten sonraki durum kullanılır. İki etken çaprazlanır:

| | NRA'nın araması | HNSW araması |
|---|---|---|
| **NRA'nın öğrendiği hiyerarşi** | NRA (sistemin kendisi) | NRA kavramları + HNSW |
| **COBWEB hiyerarşisi** | COBWEB kavramları + NRA araması | **CW+HNSW** (şartnamedeki taban) |

- Hüküm köşegenle verilir: NRA ile CW+HNSW. Öteki iki hücre farkın hiyerarşiden mi aramadan mı geldiğini ayırmak içindir.
- COBWEB tarafı iki satırdır: K2 ağacı (asıl) ve K1 ağacı.
- NRA'nın araması iki düzenle ölçülür: NRA-Ü ve NRA-D.
- Ek satır: COBWEB'in kendi sınıflandırması (HNSW'siz).
- HNSW dizini akışın sonundaki kavramlar üzerine bir kez kurulur. `ef`, 6.3'teki kuralla geliştirme tohumlarının öğrenilmiş kümelerinde seçilir.

### 7.2 Ölçüler

| Ölçü | Tanım |
|---|---|
| Uçtan uca doğruluk (katı) | 5.5'teki tanım; `b`, her düzenin kendi aramasının bulduğu kavramdır |
| Skor hesabı ve düğüm açma / sorgu | 4.3 |
| Recall@1 | Düzenin kendi kavram kümesindeki tam aramaya göre |
| Öğrenme maliyeti, bellek | 5.5 ve 4.4; birleşimde hiyerarşi + dizin |

### 7.3 Ölçülmeyen yetenekler

Rapora, sayısız bir yetenek tablosu konur: hangi düzen neyi yapıyor, neyi yapmıyor. Örnek satırlar: kesinlik güvencesi, yapının akış sırasında güncel tutulması, sınırlı yerel tablo, çok ebeveynli hiyerarşi, çağrışım belleği ve hatırlama, mesajlaşmayla dağıtık çalışma. Bu tablo ölçüm değildir ve hükme girmez.

---

## 8. Tohumlar ve ayar

### 8.1 Tohumlar

`results/` altındaki bütün dosyalar ve `tests/` tarandı.

| Küme | Tohumlar | Bu işte kullanımı |
|---|---|---|
| Duman | 801–803 | Bu protokol yazılırken kod denemesi (Ek A); 2. aşamada kod denemesi |
| Geliştirme | 1000–1003 | Ayar ve seçim. NRA da burada ayarlanmıştı |
| Görülmüş sınama | 2000–2004, 3000–3004, 4000–4004 | Kullanılmaz. Tek istisna: düzenek doğrulaması için 2000 (saklanan sonuçların yeniden üretimi; ayar ya da sınama değil) |
| **Yeni sınama** | **9000–9009** | Bir kez |
| Yedek sınama | 9100–9109 | Yalnızca 8.5'teki hata durumunda |
| Birim sınamaları | 3001–3005, 5100–7522 arası (var olanlar) | Kullanılmaz; kendi birim sınamalarım 810–829'u kullanır |

- Türetilmiş tohumlar rapordaki kuralla aynıdır (`seed + 1`, `+ 2`, `+ 7`, `+ 8`). HNSW'nin ekleme sırası ve düzeyleri `[seed, 505]` akışından gelir.
- Kod, aşamaya uymayan tohumu reddeder (geliştirme aşamasında sınama tohumu ve tersi).
- Raporda 100 kategoride 5, 1.000 kategoride 3 tohum vardı. Burada her deneyde 10 sınama tohumu kullanılır; farkları ayırt etmek için.

### 8.2 Arama uzayı

Ayar yalnızca geliştirme tohumlarında (1000–1003) aranır. Aranan her ayarın sonucu, seçilmeyenler dahil, `results/karsilastirma/gelistirme/` altına yazılır.

**HNSW** (100, 1.000 ve 10.000 kavramlık kurulmuş graflar):

| Değişken | Değerler |
|---|---|
| Tür | Merkez uzaklığı + kanıt; KL-geri + kanıt; KL-ileri + kanıt; Jeffreys + kanıt; merkez uzaklığı + yeniden sıralama (`k` = 5, 10, 20, 50) |
| `M` | 4, 8, 16, 32 |
| `efConstruction` | 100, 200, 400 |
| Aday genişletme (`extendCandidates`) | hayır, evet |
| Budananları tutma (`keepPrunedConnections`) | evet, hayır |

- 1\. tur: tür × `M`; `efConstruction = 200`, genişletme yok, budananlar tutulur (makalenin varsayılanları). 20 kurulum.
- 2\. tur: 1. turun en iyi üç (tür, `M`) çifti için öteki üç değişken tek tek değiştirilir. 12 kurulum.
- Bellek koşulu: ortalama bağlantı belleği, NRA-Ü'nün dizin belleğini aşan ayar seçilemez.

**COBWEB/CLASSIT** (100 kategori, 10.000 karşılaşma):

| Değişken | Değerler |
|---|---|
| `acuity` | 0,03; 0,05; 0,1; 0,15; 0,2; 0,3 (ölçekli birimde) |
| `cutoff` | 0; 0,003; 0,01; 0,02; 0,03; 0,05; 0,07; 0,1 |
| `acuity` biçimi | karesel toplam, kırpma |
| `cutoff` biçimi | dur, dur ve alt ağı kapat |
| K1 için indirme yolu | en kalabalık `n` düğüm, `n` düğümlü kesit |

- 1\. tur: `acuity` × `cutoff`; karesel toplam, dur. 48 ayar.
- 2\. tur: K1 ve K2 için en iyi üçer ayarda iki biçim tek tek değiştirilir. En çok 12 ayar.
- Izgara aralıkları duman dünyasında belirlendi: ağaç boyu bu aralıkta onlarca düğümden on binlerce düğüme geçiyor (Ek A).

**NRA.** Hiçbir parametresi ayarlanmaz. Geliştirme tohumlarında yalnızca şunlar ölçülür: bütçeli rejimin çalışma noktaları (6.3) ve COBWEB'in sınırlarını belirleyen kavram sayısı, bellek ve işlemci süresi.

**COBWEB yalnızca 100 kategorili dünyada ayarlanır.** NRA da yalnızca orada ayarlanmıştı; 1.000 kategorili dünyaya iki yöntem de aynı bilgiyle girer. COBWEB'i 1.000 kategoride ayrıca ayarlamak NRA'ya tanınmamış bir avantaj olurdu. İstenirse işaretli bir ek satır olarak eklenebilir (Bölüm 12).

### 8.3 Seçim kuralları

**HNSW.** 10.000 kavramda, geliştirme tohumlarının ortalamasında, 0,95 çalışma noktasındaki skor hesabı (Birim A) en düşük olan ayar. %2 içindeki eşitlikte `M`'si küçük olan. Hiçbir ayar 0,95'e ulaşmıyorsa en yüksek Recall@1'e ulaşan ayar seçilir. Yapı ayarı bütün ölçeklerde aynıdır (NRA'nın parametreleri de öyle); yalnızca `ef` ölçeğe göre seçilir.

**COBWEB/CLASSIT.**

1. Seçilebilir ayarlar: geliştirme ortalamasında belleği NRA'nın öğrenme belleğini ve işlemci süresi NRA'nınkini aşmayanlar.
2. **K2 ayarı:** seçilebilirler içinde, ağacın tamamının katı doğruluğu en yüksek olan. 0,005 içindeki eşitlikte düğümü az olan.
3. **K1 ayarı ve indirme yolu:** seçilebilirler içinde, NRA'nın o dünyadaki kavram sayısına indirilmiş ağacın katı doğruluğu en yüksek olan.

K1 ve K2 için ayrı ayar seçilebilir: COBWEB her karşılaştırmaya kendi en iyi haliyle girer.

### 8.4 Dondurma

Sınamadan önce `results/karsilastirma/donmus_secimler.json` yazılır: seçilen ayarlar, çalışma noktaları, geliştirme ortalamaları, tarih ve saat, `karsilastirma/` ile `nra/` dosyalarının SHA-256 özetleri. Bu dosya yazıldıktan sonra ayar değişmez.

### 8.5 Sınama kuralları

- Sınama, yeni tohumlarda (9000–9009) **bir kez** koşulur.
- Bütün tohumların sonuçları, başarısız işler dahil, tek tek yazılır.
- Sonuç kötü çıkarsa hiçbir ayar değiştirilmez ve yeniden koşulmaz.
- Sınamadan sonra kodda hata bulunursa: hata ve etkisi rapora yazılır. Düzeltme hiçbir seçimi değiştirmiyorsa aynı tohumlarda yeniden koşulur ve iki sonuç da verilir. Bir seçimi değiştiriyorsa seçim geliştirme tohumlarında yenilenir ve sınama yedek tohumlarda (9100–9109) bir kez koşulur.
- Aynı klasörde başka bir oturum `nra/` üzerinde çalışıyor. `nra/` dosyalarının özeti geliştirme ile sınama arasında değişirse durulur ve başlatan oturuma sorulur.

### 8.6 Tabanların doğrulanması

Koşulardan önce yazılır; duman tohumları ve birim sınama tohumlarıyla çalışır.

| Ne | Sınama |
|---|---|
| HNSW | `ef` = kavram sayısı iken her sorguda tam aramayla aynı sonuç; bağlantı sayısı sınırları; aynı tohumla aynı dizin; rastgele vektörlerde L2 kipinde beklenen doğruluk |
| COBWEB/CLASSIT | İyi ayrışan kümelerde üst düzeyde kümelerin bulunması; CLASSIT makalesindeki dikdörtgen örneği; elle hesaplanmış küçük bir örnekte kategori yararı; her düğümde istatistik = çocukların toplamı + düğümde duranlar; aynı sırayla aynı ağaç |
| Çevirici | Çevrilen grafta NRA'nın kesin araması her sorguda tam aramayla aynı; `nra.invariants` denetimleri geçiyor |
| Düzenek | Görülmüş tohum 2000'de saklanan sonuçların birebir üretimi (`learned_100_2000_10000`: 92 kavram, doğruluk 0,400; `constructed_1000_2000`: ziyaret 82,2) |
| İsteğe bağlı | Paketler kurulursa 2.3'teki çapraz denetimler |

---

## 9. Sonucun okunması

Eşikler koşulardan önce burada yazılıdır.

### 9.1 İstatistik

- Her karşılaştırma eşlidir: aynı tohumda aynı dünya, aynı akış, aynı sorgular.
- Tohum başına fark (ya da oran) hesaplanır; 10 tohumun ortalaması, standart sapması ve %95 güven aralığı (t dağılımı, 9 serbestlik derecesi) verilir. Oranlarda logaritma üzerinden.
- Eşikler yuvarlanmamış ortalamaya uygulanır.
- Dört etiket:

| Etiket | Koşul |
|---|---|
| NRA daha iyi | Ortalama eşiği NRA lehine geçiyor ve güven aralığı farksızlığı içermiyor |
| NRA daha kötü | Ortalama eşiği NRA aleyhine geçiyor ve güven aralığı farksızlığı içermiyor |
| Eşit | Ortalama iki eşiğin arasında |
| Kararsız | Ortalama bir eşiği geçiyor ama güven aralığı farksızlığı içeriyor |

### 9.2 Soru 1

Ölçü: katı doğruluk farkı, `Δ = doğruluk(NRA) − doğruluk(COBWEB)`. **Eşik: ± 0,05.** (Raporda NRA'nın doğruluğunun tohumlar arası standart sapması 0,045'ti.)

K1 ve K2 için ayrı etiket verilir, iki dünya boyu için ayrı ayrı. Birlikte okuma:

| K1 ve K2'nin etiketleri | Yazılacak hüküm |
|---|---|
| İkisi aynı | O etiket |
| Biri "eşit", öteki "NRA daha iyi" ya da "NRA daha kötü" | Ötekinin etiketi; yalnızca hangi okumada geçerli olduğu kaydıyla |
| Biri "NRA daha iyi", öteki "NRA daha kötü" | Ödünleşim. İki okuma yan yana yazılır; kavram sayıları ve yinelenen kavram oranı yanında verilir |
| Biri "kararsız" | Kararsız olan öyle yazılır; öteki kendi etiketiyle |

Yardımcı ölçüler aynı kuralla etiketlenir ama hükmü değiştirmez: kavramı olan kategori sayısı (eşik: NRA'nınkinin ± %10'u), yinelenen kavram oranı (± 0,05), DCR (± 0,05; yalnızca K2).

**"Yöntem mi, veri mi" için okuma.** `R`: etiketli referansın çoğunluk eşlemesiyle doğruluğu (öğrenilmiş graflarla aynı kural).

| Bulgu | Yazılacak cümle |
|---|---|
| `1 − R` | Bu kadarı veriden ve ölçüden gelir: akışta görünmeyen kategoriler, iç kategoriler, eşleme kuralı. Etiketleri bilen öğrenci de alamıyor |
| `R − doğruluk(NRA) < 0,05` | NRA etiketli referansa yakın; 0,40 esas olarak verinin ve ölçünün sınırı |
| K1'de NRA daha kötü | Aynı kavram sayısıyla var olan bir yöntem daha doğru: farkın en az bu kadarı NRA'nın öğrenmesinden geliyor |
| K1'de eşit ya da NRA daha iyi | Bu kavram sayısında NRA, var olan yöntemden geride değil; düşük doğruluk bu kavram sayısında yönteme özgü değil |
| K2'de NRA daha kötü | Aynı bellekle daha yüksek doğruluk mümkün; NRA'nın az kavramda kalması yöntemin bir özelliği. Bedeli (kavram sayısı, yinelenen kavram oranı) yanında verilir |

Cümleler birbirini dışlamaz; tutanların hepsi yazılır.

### 9.3 Soru 2

Ölçü: maliyet oranı, `r = maliyet(NRA) / maliyet(HNSW)`, eşit Recall@1'de (0,95 çalışma noktaları). **Eşikler: `r ≤ 0,80` NRA daha iyi; `r ≥ 1,25` NRA daha kötü.**

- NRA-Ü ve NRA-D için ayrı; Birim A ve Birim B için ayrı; 100, 1.000 ve 10.000 kavram için ayrı etiket verilir. Hepsi tabloda yer alır.
- **Asıl hüküm 10.000 kavramdadır** (sınanan en büyük ölçek), her NRA düzeni için:
  - iki birimde de "NRA daha iyi" ise: NRA daha iyi;
  - iki birimde de "NRA daha kötü" ise: NRA daha kötü;
  - iki birimde de "eşit" ise: eşit;
  - birimler ayrışıyorsa: "birime bağlı"; iki etiket de yazılır.
- **Büyüme üssü:** `Δα = α(NRA) − α(HNSW)`. **Eşik: ± 0,10.** `Δα ≤ −0,10` NRA daha iyi ölçekleniyor; `Δα ≥ +0,10` daha kötü. İki birim için ayrı.
- Ek satır, aynı eşiklerle: NRA'nın kesin rejimi ile HNSW'nin 0,99 noktası.
- HNSW hiçbir `ef` değerinde 0,95'e ulaşamazsa: "HNSW bu ölçekte hedef doğruluğa ulaşmadı" yazılır, ulaştığı en yüksek Recall@1 verilir ve o ölçekte NRA daha iyi sayılır.
- Üsler yalnızca 100–10.000 kavram aralığı için geçerlidir (15.2).

### 9.4 Soru 3

İki eksen, köşegen üzerinde (NRA ile CW+HNSW; COBWEB tarafı K2 ağacı):

- uçtan uca katı doğruluk, eşik ± 0,05 (9.2'deki gibi);
- sorgu başına skor hesabı (Birim A), her düzenin 0,95 çalışma noktasında, eşikler 0,80 ve 1,25 (9.3'teki gibi).

| Bulgu | Yazılacak hüküm |
|---|---|
| NRA iki eksende de daha iyi değil (eşit ya da daha kötü) | Ölçülen eksenlerde birleşim, NRA'nın yaptığını en az onun kadar iyi yapıyor. NRA'nın bir üstünlüğü varsa ölçülmeyen yeteneklerdedir (7.3) |
| NRA en az bir eksende daha iyi, ötekinde daha kötü değil | NRA birleşimden daha iyi; hangi eksende olduğu yazılır |
| Bir eksende daha iyi, ötekinde daha kötü | Ödünleşim; iki eksen yan yana yazılır |

- NRA-Ü ve NRA-D için ayrı hüküm verilir.
- Öğrenilmiş graflar küçüktür (NRA için 80–150 kavram). Aramanın ölçeklenmesi için Soru 2'nin 10.000 kavramdaki sonucu yanına yazılır.
- Öğrenme maliyeti ve bellek tabloda verilir; hükme girmez (ortak birimleri kaba).

---

## 10. Sınırlar ve yanıtlanamayacak sorular

**Verinin sınırları**

- Bütün ölçümler yapay bir dünyadan gelir: 16 elle tanımlı özellik, hiyerarşik kategoriler. Gerçek veriye ya da embedding'lere genellenemez.
- NRA'nın kendi öğrendiği graflar küçüktür. Büyük ölçekte yalnızca arama karşılaştırılabilir, o da hazır kurulmuş graflarda.

**Ölçünün sınırları**

- Doğruluk ölçüsü çok sayıda küçük düğüm tutan yöntemi ödüllendirir: küçük ve saf bir düğüm doğru eşlenir. K2'de COBWEB bundan yararlanabilir. Kavram sayısı ve yinelenen kavram oranı bu yüzden doğruluğun yanında verilir.
- DCR'nin tanımı, bir kategorinin üst ve alt düzeyde iki düğümünü "gereksiz" sayar. Bir ağaç bundan yapısı gereği zarar görür; COBWEB'in DCR'si yüksek çıkacaktır. Tanım değiştirilmez; yanına son durumdaki yinelenen kavram oranı konur.
- Ortak puanlayıcı NRA'nın olasılık modelidir. COBWEB'e haksızlık edip etmediği yalnızca kendi sınıflandırması satırıyla denetlenir.
- Öğrenme maliyetinin ortak bir sayacı yok; işlemci süresi iki Python uygulamasını karşılaştırır.
- Birim B, HNSW için komşu kopyası varsayımına dayanır. NRA'nın mesaj, atlama ve tur ölçülerinin HNSW'de karşılığı yoktur; koordinasyon maliyeti karşılaştırılamaz.

**Tabanların sınırları**

- İki taban da kendi yazdığım koddur. Olgun kütüphanelerden zayıf olabilirler; çapraz denetim kullanıcının paket kararına bağlı.
- COBWEB sıraya duyarlıdır; tek bir sırayla ölçülür (akışın sırası).
- CLASSIT'in `cutoff` kuralı makalede formül olarak verilmiyor; iki okuma denenir, başka okumalar olabilir.
- HNSW dizini akışın sonunda bir kez kurulur. Kavramlar değişirken dizini güncel tutmanın maliyeti ölçülmez; bu birleşimin lehinedir.
- HNSW metrik olmayan uzaklıkla çalıştırılır; başka bir köprü daha iyi sonuç verebilir.

**Eşitliğin sınırları**

- NRA 1.000 kategorili dünyada ayarlanmadı; COBWEB de ayarlanmayacak. O ölçekteki sonuç, iki yöntemin de küçük ölçekte seçilmiş ayarlarla ne yaptığını gösterir.
- K1'de COBWEB'in ağacı, NRA'nın bellek sınırı içinde ama daha çok düğümle öğrenilir, sonra indirilir. "Aynı sayıda kavramla öğrenme" değil, "aynı sayıda kavramla okuma"dır.
- 1.000 kategoride COBWEB'in ağacı bellek sınırını aşabilir. O zaman akış sonunda sınıra indirilir; öğrenme sırasında kullandığı bellek sınırın üstünde kalmış olur ve bu yazılır.

**Bu karşılaştırmanın yanıtlayamayacağı sorular**

- NRA gerçek algılayıcı verisinde ya da embedding'lerde var olan yöntemleri geçer mi?
- 10.000 kavramın ötesinde ne olur?
- Burada olmayan yöntemler (çevrimiçi kümeleme, ağaç tabanlı kesin arama yapıları, başka yaklaşık arama dizinleri) NRA'ya göre nerede durur?
- NRA'nın tabanlarda karşılığı olmayan yetenekleri (çağrışım ve olay hatırlama, dağıtık çalışma, kesinlik güvencesi) ne kadar değerlidir?
- NRA'nın parametreleri büyük ölçekte ayarlansaydı sonuç değişir miydi?

---

## 11. Süre

Makine: 16 çekirdek, 64 GB bellek. Tahminler duman denemelerindeki ve saklanan sonuçlardaki sürelere dayanır (Ek A); aynı makinede başka bir oturum çalışıyorsa uzar.

| Adım | İçerik | Tahmini süre |
|---|---|---|
| Düzenek doğrulaması | Görülmüş tohum 2000'de iki işin yeniden üretimi | 5 dk |
| Geliştirme, arama | 4 tohum × 3 ölçek; HNSW için 32 kurulum (10.000 kavramda her biri yaklaşık 1 dk) ve NRA'nın bütçe ızgarası | 45–75 dk |
| Geliştirme, öğrenme | NRA 4 tohum; COBWEB en çok 60 ayar × 4 tohum (ayar başına yaklaşık 1 dk) | 20–35 dk |
| Geliştirme, birleşim | Öğrenilmiş kümelerde `ef` seçimi | 5 dk |
| Sınama, öğrenme | 10 tohum × 2 dünya boyu; NRA, COBWEB, referanslar | 25–40 dk |
| Sınama, arama | 10 tohum × 3 ölçek | 30–45 dk |
| Sınama, birleşim | 10 tohum × 2 dünya boyu | 10 dk |
| **Toplam koşu** | | **yaklaşık 2,5–4 saat** |

Kodun yazılması, birim sınamaları ve raporun yazılması bu sürenin dışındadır.

---

## 12. Kullanıcının kararını bekleyen noktalar

| No | Karar | Önerim | Onaylanmazsa |
|---|---|---|---|
| 1 | **Paket kurma.** `faiss-cpu` (16,6 MB) ve `concept_formation` (0,3 MB + iki küçük bağımlılık), yalnızca çapraz denetim için | İkisi de kurulsun: tabanların zayıf kurulmadığına bağımsız kanıt olur | Paketsiz devam; doğrulama yalnızca 8.6'daki sınamalarla |
| 2 | **Bellek eşitliğinin iki okuması** (K1 ve K2) ve 9.2'deki birlikte okuma tablosu | İkisi de | Tek okuma seçilirse hangisi olduğu kullanıcıdan alınır |
| 3 | **İki maliyet birimi** (skor hesabı ve düğüm açma) ve "iki birim aynı yöndeyse hüküm" kuralı | İkisi de | Tek birim seçilirse hangisi olduğu kullanıcıdan alınır |
| 4 | **Eşikler:** doğrulukta ± 0,05; maliyet oranında 0,80 ve 1,25; üste ± 0,10 | Yazıldığı gibi | Yeni değerler koşulardan önce yazılır |
| 5 | **Referans satırları** (etiketli referans, akışın kapsaması). Görev tanımında yoktu; birinci soruyu yanıtlamak için ekledim | Eklensin | Soru 1'in "yöntem mi, veri mi" kısmı yanıtsız kalır |
| 6 | **Soru 3'teki çapraz tablo.** Şartname yalnızca birleşimi istiyor; öteki iki hücreyi ben ekledim | Eklensin | Yalnızca köşegen ölçülür |
| 7 | **Sınama tohumu sayısı:** 10 (raporda 5 ve 3); sonda ve sorgu sayısı 1.000 (raporda 300 ve 200) | 10 ve 1.000 | Rapordaki sayılarla |
| 8 | **COBWEB'in 1.000 kategoride ayrıca ayarlanması** (NRA'ya tanınmamış avantaj) | Asıl karşılaştırmada hayır; "eşit koşul değil" diye işaretli bir ek satır olarak evet | Yalnızca asıl karşılaştırma |
| 9 | **Duman kodu** `karsilastirma/duman/` altında kalsın mı | Kalsın; süre tahminlerinin dayanağı | Silinir |

---

## Ek A. Duman denemeleri

Bu protokol yazılırken, yolun çalıştığını ve ne kadar sürdüğünü görmek için küçük denemeler yapıldı. **Bunlar sonuç değildir:** tek bir duman dünyası (tohum 801), tek tohum, taslak kod. Geliştirme ve sınama tohumları kullanılmadı. Kod `karsilastirma/duman/`, çıktılar `results/karsilastirma/duman/` altındadır. Bu denemeler iki şeye yaradı: süre tahminlerine ve arama uzayındaki aralıkların seçimine.

**Arama** (kurulmuş graf, 200 sorgu):

| | 1.000 kavram | 10.000 kavram |
|---|---|---|
| NRA-Ü, kesin: ziyaret / skor hesabı | 71 / 290 | 614 / 2.721 |
| NRA-D, kesin: ziyaret / skor hesabı | 32 / 134 | 124 / 558 |
| HNSW, merkez uzaklığı + kanıt | `M` = 8, `ef` = 8: Recall@1 0,97, skor hesabı 124, açılan düğüm 16 | `M` = 16, `ef` = 16: Recall@1 0,96, skor hesabı 355, açılan düğüm 26 |
| HNSW, KL-geri + kanıt | `M` = 8, `ef` = 8: 0,97, skor hesabı 94, açılan düğüm 16 | `M` = 16, `ef` = 64: 0,95, skor hesabı 607, açılan düğüm 72 |
| HNSW, Jeffreys + kanıt | `M` = 8, `ef` = 32: 0,97, skor hesabı 166 | `M` = 16, `ef` = 128: 0,82 |
| HNSW, merkez uzaklığı + yeniden sıralama (`k` = 20) | 0,95'te kalıyor | 0,79'da kalıyor |

- 10.000 kavramda bir HNSW dizini 28–74 saniyede kuruldu; kavramdan kavrama uzaklıkların toplu hesabı 49 saniye sürdü.
- Uzaklık türü sonucu belirgin biçimde değiştiriyor. Türün akıl yürütmeyle değil geliştirme tohumlarında seçilmesinin nedeni bu.

**Öğrenme** (100 kategori, 10.000 karşılaşma):

| | Kavram | Doğruluk (b, katı) | Süre |
|---|---|---|---|
| Etiketli referans, kimlik eşlemesi | 76 | 0,650 | — |
| Etiketli referans, çoğunluk eşlemesi | 76 | 0,523 | — |
| NRA | 87 | 0,393 (DCR 0,52) | 38 sn |
| COBWEB, `acuity` 0,1, `cutoff` 0,03: ağacın tamamı | 1.557 | 0,590 | 9 sn |
| Aynı ağaç, en kalabalık 87 düğüm | 87 | 0,447 | |
| Aynı ağaç, 87 düğümlü kesit | 87 | 0,283 | |
| COBWEB, `acuity` 0,1, `cutoff` 0,01: 87 düğümlü kesit | 87 (ağaç 12.561) | 0,447 | 15 sn |
| COBWEB, `acuity` 0,1, `cutoff` 0,1 | 41 | 0,103 | 2 sn |

- Bu akışta 100 kategorinin 70'i görünüyor. Sondaların %25'i akışta hiç görünmeyen, %33'ü iç kategorilerden geliyor.
- Etiketleri bilen öğrenci de bu ölçüyle 0,52–0,65 alıyor. Referans satırlarının eklenme nedeni bu.
- COBWEB'in sonucu ağacın boyuna çok bağlı. İki bellek okumasının ayrı tutulma nedeni bu.

**Öğrenme** (1.000 kategori, 40.000 karşılaşma; NRA koşulmadı):

- Akışta 1.000 kategorinin 688'i görünüyor. Etiketli referans 0,683 (kimlik) ve 0,473 (çoğunluk).
- COBWEB (`acuity` 0,1, `cutoff` 0,03): 5.740 düğüm, 52 saniye; ağacın tamamı 0,570; 90 düğüme indirilince 0,06–0,09.

**Süreler** (tek başına koşarken): NRA öğrenme 100 kategoride 1.000 karşılaşma başına 3,8 sn; COBWEB 0,9–1,5 sn. Saklanan sonuçlarda, 20 iş birlikte koşarken, NRA 100 kategoride 120–210 sn, 1.000 kategoride 200–560 sn sürmüştü.

## Ek B. Kaynaklar

| Konu | Kaynak | Bu işte bakılan |
|---|---|---|
| COBWEB | Fisher, *Machine Learning* 2(2):139–172 (1987) | Denetim yapısı; CLASSIT makalesindeki Tablo 5 ve 6'dan |
| CLASSIT | Gennari, Langley ve Fisher, *Artificial Intelligence* 40:11–61 (1989) | UCI teknik rapor sürümü okundu: 1/σ değerlendirme işlevi, `acuity`, `cutoff` (Bölüm 4.2–4.3) |
| HNSW | Malkov ve Yashunin, *IEEE TPAMI* 42(4):824–836 (2020); arXiv:1603.09320 | arXiv sürümü okundu: Algoritma 1, 2, 4, 5; `M` için 5–48 aralığı; taban katmanda `2M` |
| `concept_formation` | github.com/cmaclell/concept_formation (0.3.9) | Kaynak kodun özeti okundu: `cutoff` yok; sayısal özellikte karesel toplam; ölçekleme varsayılanı 0,5 |
| Weka `Cobweb` | github.com/Waikato/weka-3.8 | Kaynak kodun özeti okundu: `acuity` alt sınır olarak; `cutoff` altında alt ağ kapatılıyor |
| Paket bilgileri | pypi.org (`hnswlib`, `faiss-cpu`, `concept-formation`) | Sürüm, dosya ve boyutlar 16 Kasım 2026'da okundu |

## Ek C. Uygulama ayrıntıları (onaydan sonra)

Bu ek, protokol onaylandıktan sonra uygulama sırasında verilen kararları kaydeder. Protokolün gövdesi değişmedi. Buradaki her karar, ilgili geliştirme koşusundan önce verildi; sınama tohumları görülmeden yazıldı.

| No | Konu | Karar |
|---|---|---|
| C-1 | Paketlerin yeri | `faiss-cpu` 1.16.0 ve `concept_formation` 0.3.9 genel Python ortamına değil, `karsilastirma/_paketler/` altına kuruldu (`pip install --target`, bağımlılıksız). `py-search` ve `munkres` gerekmedi, kurulmadı. Paketler yalnızca `karsilastirma/capraz/` betiklerinde içe aktarılır |
| C-2 | COBWEB'in standart sapması | Başvuru uygulamasındaki (`concept_formation`) gibi: yansız kestirim (n − 1 ve küçük örneklem düzeltmesi), tek örnekte 0. Ölçek, o karşılaşma dahil bütün karşılaşmaların standart sapmasının iki katıdır |
| C-3 | COBWEB'de ortalamanın böleni | Protokol 5.2: "boyutların ortalaması" (bütün boyutlar). Başvuru uygulaması, düğümde en az bir kez gözlenen boyutlara böler; fark yalnızca eksik özellikli veride ve küçük düğümlerde doğar. İkinci kural, 2. turda üçüncü bir biçim olarak arama uzayına **eklendi** (tabanın lehine bir genişletme). Çapraz denetim: iki kuralla da ağaçlar beklendiği gibi (aşağıda) |
| C-4 | Yaprakta tam eşleşme | Yaprak, gelen karşılaşmayla bütün özelliklerde aynıysa karşılaşma o yaprağa katılır (başvuru uygulamasındaki kural) |
| C-5 | HNSW sayaçları | Uzaklıklar önceden toplu hesaplanır; algoritma istediği değerleri okur, sayaçlar istenen değerleri sayar. Gezilen yol ve sayılar değişmez |
| C-6 | HNSW'nin ekleme sırası | Tohumlu rastgele sıra (`[seed, 505]`); düzeyler `[seed, 506]` |
| C-7 | Bütçeli NRA'da kısayol | Bütçe, o sorguda kesin aramanın ziyaret sayısından büyükse bütçe hiç devreye girmez; kesin aramanın sonucu kullanılır. Hesap süresini kısaltır, sonucu değiştirmez |
| C-8 | Tam arama ve puanlayıcı | Tam arama toplu (vektörel) hesaplanır; sonuç seçimi şartname 7.5'in aynısıdır. Her arama işinde ilk 50 sorguda `System.exhaustive` ile, her NRA öğrenme işinde ilk 300 sondada `nra.metrics.true_accuracy` ile birebir karşılaştırılır |
| C-9 | NRA kolları | İki kol da `nra.search_arm.arm_recognize` ile ölçülür. Her arama işinde kutu zarfı + düzey düzey kolun ilk 100 sorguda üretimdeki aramayla aynı olduğu denetlenir |
| C-10 | K1'de eşitlik | "En kalabalık `n` düğüm" seçilirken eşit kalabalıklıkta üstteki düğüm önce gelir |
| C-11 | K1 ve K2'nin sınırları | `n`, aynı dünyada (aynı tohumda) NRA'nın öğrendiği kavram sayısıdır; bellek sınırı, aynı dünyada NRA'nın öğrenme belleğidir. Geliştirmede seçilebilirlik koşulu dört tohumun ortalamasıyla uygulanır |
| C-12 | Soru 3'ün çalışma noktaları | Her dünya boyu, her kavram kümesi (NRA, COBWEB K2, COBWEB K1) ve her arama (NRA-Ü, NRA-D, HNSW) için ayrı; kural 6.3'teki ile aynı |
| C-13 | Soru 3'te doğruluk ve maliyet | Uçtan uca doğruluk sondalarda (`seed + 7`), Recall@1 ve maliyet arama sorgularında (`seed + 8`, %10 gürültü) ölçülür. HNSW dizini akış sonundaki kavramlar üzerine bir kez kurulur |
| C-14 | Sınamada COBWEB | Sınamadaki COBWEB ölçüleri birleşim işinin içinde, donmuş ayarlarla öğrenilen ağaçlardan alınır (ağaç bir kez öğrenilir) |
| C-15 | Bellek sayımı | NRA'nın öğrenme belleği: kavram istatistikleri (`exclusive`, `aggregate`, doğum önseli), yönlendirme (zarflar ve tablo kayıtları), etkin örnekler ve giriş havuzu (kayıt başına 35 sayı), çözülmemiş kayıtlar (55), sınanan adaylar ile süren birleştirme ve terfi sınamaları, bağlantı sayaçları. Kod: `karsilastirma/olcu.py`, `nra_ogrenme_bellegi` |
| C-16 | Bayt kodu | Koşular `PYTHONDONTWRITEBYTECODE=1` ile yapılır; `nra/__pycache__` altına yazılmaz |
| C-17 | Ek satırın arama uzayı (Bölüm 12, madde 8) | COBWEB'in 1.000 kategorili geliştirme dünyasında ayrıca seçimi için: `acuity` 0,05; 0,1; 0,15; 0,2 ve `cutoff` 0,02; 0,025; 0,03; 0,035; 0,04; 0,05. Yalnızca 1. tur. Duman denemesinde bu dünya boyunda ağaç, `cutoff` 0,03 ile 0,05 arasında binlerce düğümden yüz düğüme iniyordu; ızgara bu aralıkta daha ince tutuldu. Asıl karşılaştırmayı etkilemez; ek satır raporda "eşit koşul değil" diye işaretlenir |
| C-18 | Tam 0 ya da 1'e yuvarlanan olasılık | Derin COBWEB ağaçlarında bir ikili boyutun olasılığı kayan noktada tam 1'e (ya da 0'a) yuvarlanabiliyor; o kavramın, o boyutu ters gelen bir gözlemdeki kanıtı −∞ olur. Puanlamayı değiştirmez (kavram o gözlem için zaten seçilemezdi). HNSW'nin kurulum uzaklığında olasılık 10⁻¹² ile 1 − 10⁻¹² arasına kırpılır (KL'de 0 × ∞ çıkmasın diye); arama skoru kırpılmaz |
| C-20 | Düğüm açma birimi için ikinci HNSW ayarı | Protokol tek bir HNSW ayarı seçer, skor hesabına göre (8.3). Geliştirmenin 1. turunda görüldü: o kurala göre öne çıkan ayarın (`M` = 32) komşu kopyaları NRA-D'nin dizin belleğine sığmıyor, daha küçük `M`'li ayarlarınki sığıyor. Yalnızca tek ayarla kalınsaydı HNSW, düğüm açma biriminde kendi en iyi haliyle karşılaştırılmamış olurdu. Bu yüzden **ikinci bir ayar** da dondurulur: komşu kopyalarıyla birlikte belleği NRA-D'nin dizin belleğini aşmayan ayarlar içinde, 10.000 kavramda 0,95 noktasında açılan düğüm sayısı en düşük olan. Asıl hüküm protokoldeki tek ayarla verilir; ikinci ayarın sonucu ayrı bir tabloda yazılır ve asıl hükümle çelişiyorsa bu açıkça belirtilir. Tabanın lehine bir eklemedir; sınama tohumları görülmeden karar verildi |
| C-21 | 2. turda yeniden sıralamalı tür | Merkez uzaklığı + yeniden sıralama türü 2. turda ölçülmedi. 1. turda 10.000 kavramda hiçbir ayarda 0,95'e ulaşamadı (en yüksek 0,92; `k` = 50); sınırı çizgenin kalitesi değil Öklid sırasının kendisi olduğu için 2. turun değişkenleri bunu değiştiremez |
| C-22 | Birleşim işinin ön koşusu | HNSW'nin 2. turu sürerken boştaki çekirdekleri kullanmak için birleşim işinin geliştirme koşusu, olası iki HNSW seçimiyle ayrı klasörlere önceden koşuldu (`gelistirme/birlesim_on*`). 2. tur bitince kesinleşen seçimle aynı olan ön koşu kullanıldı; öteki atıldı. Seçimi ön koşu belirlemedi; yalnızca hesap öne alındı |
| C-23 | Geliştirmede yakalanan hata | COBWEB sonuç dosyalarını toplayan dosya deseni, 1.000 kategori için arama yaparken 100 kategorinin 1000 numaralı tohumuna ait dosyaları da yakalıyordu. Dondurmadan önce bulundu ve düzeltildi (dosya içindeki kategori sayısına bakılıyor). 100 kategorideki seçim etkilenmemişti (o desen başka dosya yakalamıyor); 1.000 kategorideki ek satır seçimi düzeltmeden sonra yeniden yapıldı. Ayrıca yalnızca dört geliştirme tohumunun hepsinde koşulmuş ayarlar seçilebilir kılındı |
| C-19 | Seçilebilir ayar kalmazsa | Hiçbir COBWEB ayarı bellek ve süre sınırlarına sığmıyorsa belleği en küçük olan alınır; sınamada K2 kuralıyla sınıra indirilir (5.3) |

**Doğrulama sonuçları** (koşulardan önce; `results/karsilastirma/dogrulama/`):

- **Birim sınamaları:** 22 sınamanın hepsi geçti (`python -m pytest karsilastirma/sinamalar -q`).
- **COBWEB çapraz denetimi** (`capraz_cobweb.json`): `cutoff = 0` ve `acuity = 1/(2√π)` iken kendi kodum, `concept_formation` ile aynı veride aynı sırayla **birebir aynı ağacı** kurdu: iki ayrı dünyada 600'er karşılaşma, 860/860 ve 852/852 düğüm, 50 karşılaşmada bir yapılan 12 denetimin 12'sinde aynı; kök kategori yararı farkı 2 × 10⁻¹⁶. Eksik özellikli veride, başvuru uygulamasının bölen kuralıyla (C-3) yine birebir aynı (829/829). Protokoldeki bölen kuralıyla ağaçlar ayrışıyor (856 ve 829 düğüm, 650'si ortak); bu beklenen farktır.
- **HNSW çapraz denetimi** (`capraz_hnsw.json`): L2 kipinde, 10.000 vektörde, aynı `M` ve `efConstruction` ile kendi kodum faiss ile aynı düzeyde. Örnek (kavram merkezleri, `M` = 8): `ef` = 16'da faiss Recall@1 0,988 ve sorgu başına 181 uzaklık hesabı; kendi kodum 0,990 ve 182. `M` = 16, `ef` = 16: faiss 0,994 ve 236; kendi kodum 0,996 ve 258.
- **Düzenek doğrulaması** (`duzenek_dogrulamasi.json`): görülmüş tohum 2000'de saklanan 14 sayının hepsi birebir üretildi (92 kavram, DCR 0,5376, doğruluk 0,400, bölge sayıları, ziyaret 82,24, mesaj 212,62, atlama 496,36 ve ötekiler).
