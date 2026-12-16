# NRA v0.2 — Temel Tasarım Sözleşmesi (taslak)

Neural Routing Architecture (Sinirsel Yönlendirme Mimarisi) · Teknik şartname

| Alan | Değer |
|---|---|
| Sürüm | 0.2.0-rc4 (taslak; dondurulmadı) |
| Tarih | 22 Kasım 2026 |
| Kaynak | Q1–Q38 karar turları, "NRA — Teorik kavram notu", Bölüm 14 incelemesi, 0.1.0 simülasyonunun gösterdiği beş belirsizliğin incelemesi (Q39–Q43), arama çekirdeği deneyi (Q44), zarfın öğrenme sırasında güncellenmesi deneyi ve iyileştirme önerisi paketi (Q45–Q50; `NRA_Iyilestirme_Onerisi.md`) |
| Statü | Dondurulmadı. Bölüm 14'teki altı madde (14.7–14.12) hâlâ onay bekliyor. 14.13–14.18 maddeleri belge sahibince 22 Kasım 2026'da onaylandı ve koda işlendi; bu taslaktaki hüküm metinleri belge sahibinin son okumasını bekler. Bütün maddeler karara bağlanınca belge 0.2.0 olarak dondurulur. Yürürlükteki sürüm 0.1.0'dır (`NRA_v0.1_Sozlesme.md`) |

Bu belge, mimarinin kendi içinde tanımlı ve simülasyona aktarılabilir olduğunu iddia eder. Ölçeklenebilirliğin, öğrenme başarısının ya da bilimsel özgünlüğün kanıtlandığını ve beynin böyle çalıştığını iddia etmez.

Belgede hüküm olmayan yerler açıkça "uygulama seçimi" (Bölüm 17), "onay bekliyor" (Bölüm 14.7–14.12) ya da "deney kolu" (Bölüm 14.17) diye işaretlidir. Geri kalan her cümle sözleşme hükmüdür. Değişiklik geçmişi Bölüm 20'dedir.

**Bu taslakta 0.1.0'a göre değişen yerler Bölüm 14 ve ona bağlı kayıtlardır** (başlık, 16.1 ve 16.2'ye eklenen satırlar, Bölüm 17'ye eklenen seçimler, Bölüm 19, Bölüm 20). Gövdedeki öteki bölümler (1–13, 15, 18) 0.1.0 ile aynıdır. Onaylanan maddeler (14.13–14.18) ve onay bekleyenler (14.7–14.12) dondurma sırasında ilgili bölümlere taşınır; o zamana kadar gövdede 0.1.0 metni durur ve 14.13–14.18 onun üzerine okunur.

---

## 1. Amaç ve kapsam

### 1.1 Amaç

NRA, bilgisayar ağlarının yönlendirme mantığından ve beynin çağrışımsal bellek ilkelerinden esinlenen bir hesaplama mimarisi hipotezidir.

Nihai hedef, başlangıçta hiçbir dil ve nesne bilgisi bulunmayan; çevresini gözlemleyerek kavram oluşturan, ilişki kuran, davranış öğrenen, deneyimlerini hatırlayan ve ileride öğrendiklerini başka sistemlerle paylaşabilen bir sistemdir. v0.1 bu hedefin sınırını değil, ilk sınanabilir mekanizmalarını tanımlar.

### 1.2 Temel ilkeler

1. **Kimlik, anlam ve erişim ayrıdır.** Kavramın adresi kimliğini belirler; öğrenilmiş bağlantılar ona nasıl erişileceğini belirler.
2. **Erişim dağıtıktır.** Yapılı mesajlar, güvenli üst sınırlar ve sınırlı yerel tablolar kullanılır; merkezi bir kavram tablosu yoktur.
3. **Öğrenme iki hızlıdır.** Karşılaşmalar yerel istatistikleri günceller; yapısal değişiklikler bağımsız kanıtla sınanır.
4. **Bellek seçicidir.** İstatistikler, öğrenme örnekleri, korunan kanıtlar ve olay belleği birbirinden ayrıdır.
5. **Başarı deneyle belirlenir.** NRA'nın mevcut yöntemlerden iyi çıkmaması da geçerli bir deney sonucudur.
6. **Üç ilişki ayrıdır.** Anlamsal ilişki (kavramın başka kavramlarla anlam bağı), yönlendirme ilişkisi (sorgunun kavrama hangi maliyetle ulaştığı) ve istatistiksel sahiplik (hangi modelin hangi veriden sorumlu olduğu) aynı bağlantıya ya da aynı sayaca yüklenmez.

### 1.3 Karar seviyeleri

| Seviye | Anlamı |
|---|---|
| İlke | Üzerinde uzlaşılan temel tasarım kararı |
| Koşul | İlkenin tutarlı çalışması için gereken teknik kısıt |
| Hipotez | Henüz doğrulanmamış, deneyle sınanacak iddia |

### 1.4 v0.1 kapsamı

| Kapsam içinde | Kapsam dışında (sonraki sürümler) |
|---|---|
| Tek robot, tek `ENTRY` | Çok robot, kavram paylaşımı (BGP benzeri), çoklu `ENTRY` |
| Tek duyu: görme | Çok duyu, duyu alanlarının ayrımı (VLAN benzeri) |
| Durağan nesneler | Davranış: gözlem dizilerinden kavram |
| Kayıpsız, deterministik, tek süreçli simülasyon | Mesaj kaybı, zaman aşımı, yeniden deneme (dayanıklılık deneyi) |
| Kavram başına tek bileşen | Çoklu prototip |
| Tanımadan başlayan hatırlama | Kelime ya da içsel sorgudan hatırlama; dil bağlama (DNS benzeri) |
| Toplam bellek kavram sayısıyla büyür | Sabit toplam bellek, kavram unutma |
| Sert (tam sayılı) güncelleme, önsel olasılık kapalı | Yumuşak güncelleme, önsel olasılık, öğrenilmiş kapı (Q-routing), bağlamdan giriş |

Deney kapsamı sınırlıdır; nihai araştırma hedefi sınırlı değildir. Kapsam dışındaki hiçbir madde mimarinin teorik kapsamından silinmiş sayılmaz.

### 1.5 Terimler

| Terim | Anlamı |
|---|---|
| Kavram | Öğrenilmiş, kalıcı kimlikli bir kategori; `CONCEPT` düğümü |
| Karşılaşma | Aynı varlığın kesintisiz izlendiği gözlemler; tek bir öğrenme örneği |
| Sahne | Birlikte gözlemlenen karşılaşmaların bağlamı |
| Kanıt | Kavramın gözlemi arka plana göre ne kadar iyi açıkladığı (log-olabilirlik oranı) |
| Zarf | Bir alt ağdaki bütün kavramların dağılım parametrelerini kapsayan aralıklar |
| Üst sınır | Zarftan hesaplanan, alt ağdaki hiçbir kavramın aşamayacağı kanıt değeri |
| Kanonik sahip | Karşılaşmanın sayıldığı tek düğüm (atama düğümü) |
| Havuz | Bir düğümün sahip olduğu karşılaşmaların saklanan örneği; yeni kavram adaylarının kaynağı |
| Pekiştirme | Yapısal değişikliklerin sınandığı ve uygulandığı ayrı işlem adımı |
| Gölge değerlendirme | Adayın, üretim grafını etkilemeden yan tarafta sınanması |
| Anlık görüntü | Bir sorgunun baştan sona kullandığı sabit graf ve model sürümü |

---

## 2. Algılama arayüzü

### 2.1 Sınır

NRA ham görüntü işlemez. Algılayıcı NRA'nın dışındadır ve her karşılaşma için bir kayıt üretir. Mimari, ham piksellerle çalışan algılayıcıların ileride bağlanmasına açıktır.

### 2.2 Karşılaşma kaydı

| Alan | İçerik |
|---|---|
| `observation_id` | Kaydın benzersiz kimliği |
| `encounter_id` | Aynı varlığın kesintisiz izlenmesini belirten kimlik |
| `scene_id` | Karşılaşmanın ait olduğu sahne |
| `timestamp` | Zaman damgası |
| `sensor_type` | v0.1'de `VISION` |
| `schema_version` | Özellik şemasının sürümü |
| `features` | Sabit uzunlukta özellik vektörü |
| `known_mask` | Hangi boyutların ölçüldüğü (1 = ölçüldü) |

### 2.3 Özellik şeması

- Şema sürümlüdür (`feature_schema_version`). Her boyutun tipi (ikili ya da sürekli) ve normalizasyonu şemada yazılıdır.
- Bir sürüm içinde özellik tanımı değişmez.
- **Bilinmeyen sıfır değildir.** 0, "özellik gözlendi ve yok" demektir; bilinmeyen, "ölçülmedi" demektir.
- Yeni sürümde eklenen boyut, eski kavramlarda bilinmeyen sayılır.
- Bir boyutun ölçeği ya da anlamı değişirse ya da başka bir embedding modeline geçilirse maskeleme yetmez: dönüştürme, yeniden kodlama ya da sürümler arası uyumluluk doğrulaması zorunludur.

### 2.4 Birimler

| Birim | Anlamı | Sayılır mı |
|---|---|---|
| Kare | Kameranın ürettiği tek görüntü | Hayır |
| Gözlem | Belirli özelliklerin ölçümü | Hayır |
| Karşılaşma | Aynı varlıkla belirli bir karşılaşma | Kavram istatistiklerinde |
| Sahne | Birlikte gözlemlenen varlıkların bağlamı | Çağrışım sayaçlarında |
| Olay | Zamansal olarak anlamlı değişim ya da ilişki | Olay belleğinde |

### 2.5 Algılayıcının yükümlülükleri

- `encounter_id` üretmek (izleme).
- Bir karşılaşmadaki gözlemleri tek bir sabit uzunluklu vektöre özetlemek; özet kuralı algılayıcı sözleşmesinde yazılıdır.
- `scene_id` vermek ve sahnenin kapandığını bildirmek.

### 2.6 v0.1 varsayımları

- Her karşılaşma ayrı bir bireydir.
- Her sahne tam gözlenmiştir; bir kavramın sahnede görünmemesi olumsuz kanıt sayılır.
- İzleme hatasızdır.

İzleme hatası, tekrar eden birey ve kısmi gözlem sonraki deney koşullarıdır. Karşılaşma sayısı, istatistiksel olarak bağımsız örnek sayısına eşit olmak zorunda değildir.

### 2.7 İki girdi rejimi

| Deney | Girdi | Ölçülen yetenek |
|---|---|---|
| Kontrollü | İnsan tarafından tanımlanmış özellikler | Kavram yönlendirme ve graf öğrenme |
| İleri | Önceden eğitilmiş algılayıcının embedding'i | Daha az yapılandırılmış girdiden kavram keşfi |

İnsan tanımlı özellikler güçlü bir ön bilgi taşır. Kontrollü deneyin başarısı "robot dünyayı kendi başına anlamayı öğrendi" diye yorumlanamaz.

---

## 3. Düğümler, kimlik ve statü

### 3.1 Düğüm türleri

| Tür | Görev | Kavram mı | Kimlik alanı |
|---|---|---|---|
| `ENTRY` | Sorguyu başlatır ve toplar; sınırlı bir giriş tablosu tutar | Hayır | `ENTRY-n` |
| `BACKGROUND` | Bütün karşılaşmaların dağılımını ve toplam sahne sayısını tutar | Hayır | Yok |
| `CONCEPT` | Öğrenilmiş kavram; etkin işlem düğümü | Evet | `CONCEPT_n` |
| `INDEX` | Yalnızca yönlendirme; özet zarf taşır | Hayır | `INDEX_n` |
| `CANDIDATE` | Deneme süresindeki aday; gölgede değerlendirilir | Henüz değil | `CONCEPT_n` (ayrılmış) |

Her kavram bir düğümdür; her düğüm kavram değildir.

`ENTRY` ile `BACKGROUND` iki ayrı roldür; ilk simülasyonda aynı süreçte çalışabilirler. `BACKGROUND` bir kavram değildir, kök tanımına girmez ve cevap olarak raporlanmaz.

### 3.2 Kimlik kuralları

- Kimlik düz, anlamsız ve kalıcı bir numaradır; kategori ya da konum bilgisi taşımaz.
- Bir kez verilir ve yeniden kullanılmaz. Emekli edilen adayın ve birleşen kavramın kimliği de yeniden kullanılmaz.
- Birleşmede eski kimlik `MERGED_INTO` kaydıyla yaşar; ona gelen referanslar yeni kimliğe çözümlenir.
- `INDEX` kimlikleri ayrı bir ad alanındadır. Terfide yeni bir `CONCEPT_ID` açılır ve `INDEX_ID` ona yönlendirilir.
- İsim kimliğin parçası değildir. Kelime bağlama v0.1 dışındadır.

| Kavram | Açıklama |
|---|---|
| Kimlik | Değişmeyen numara |
| Konum | Ağdaki o anki bağlantısal yeri |
| Anlam | Zaman içinde öğrenilen dağılım ve ilişkiler |

### 3.3 `CONCEPT` düğümünün durumu

| Alan | İçerik |
|---|---|
| `concept_id`, `status` | Kimlik; `ACTIVE` ya da `MERGED_INTO:<id>` |
| `birth_prior` | Doğumda alınan ve sonra değişmeyen önsel (Bölüm 5) |
| `exclusive_stats` | Doğrudan bu düğümün sahip olduğu karşılaşmaların yeterli istatistikleri |
| `aggregate_stats` | Bu düğüm ile bütün benzersiz torunlarının karşılaşmalarının yeterli istatistikleri |
| `prototypes` | Liste; v0.1'de uzunluğu 1'dir ve `aggregate_stats` ile `birth_prior`'dan türer |
| `semantic_parents`, `semantic_children` | Özelleşme bağlantılarının gelen ve giden indeksleri |
| `association_out` | Giden çağrışım bağlantıları ve sayaçları |
| `routing_table` | Çocuk kayıtları (kavram ya da `INDEX`) ve her birinin zarf kopyası |
| `envelope` | Ebeveynlere yayımlanan alt ağ zarfı |
| `active_sample` | Bu düğümün sahip olduğu karşılaşmalardan rezervuar örneği |
| `scene_count` | Sahip olarak bulunduğu benzersiz sahne sayısı |
| `aggregate_scene_count` | Alt ağında en az bir sahip bulunan benzersiz sahne sayısı |
| `typical_evidence` | Tipik kanıt düzeyi |
| `episodes` | Olay belleği kayıtları (Bölüm 11.3) |

Protokol kuralları düğümde durmaz. Bütün düğümler aynı protokolü çalıştırır; düğümden düğüme değişen şey durumdur.

### 3.4 `INDEX` düğümü

- Kendi yönlendirme kimliği ve `routing_table`'ı vardır; üyelerinin zarflarını kapsayan bir zarf yayımlar.
- `RECOGNIZE` mesajlarını iletir; cevap olarak dönmez.
- Kavram adı ya da anlamı taşımaz; bağlantıları özelleşme sayılmaz; karşılaşma sahibi olamaz.

### 3.5 `ENTRY`

- Giriş tablosu iki bölümdür: zorunlu kayıtlar (bütün kök kavramlar ya da onları gruplayan `INDEX` düğümleri) ve sınırlı sayıda kısayol.
- Kök kavram, özelleşme ebeveyni olmayan etkin kavramdır.
- Sorgu süresince yalnızca kendi sorgusunun durumunu tutar (toplayıcı).
- Hiçbir kavramın yeterince açıklayamadığı karşılaşmalar `ENTRY` havuzunda birikir.

### 3.6 `BACKGROUND`

- Bütün karşılaşmaların öngörü dağılımını (`p_0`) ve toplam benzersiz sahne sayısını (`N`) tutar; her karşılaşmayla güncellenir.
- Her sorguya bir anlık görüntü verir. Ortak bir istatistiksel referanstır; kavram dizini değildir.

### 3.7 Tek bileşen

v0.1'de her kavram tek bileşen taşır. Farklı görünümler alt kavramlarla temsil edilir. Çoklu prototipin sınır kuralı sonraki sürüme aittir: aynı bireyin iki kümede de görülmesi o kümelerin görünüm bileşeni olduğunu gösterir; hiçbir bireyi paylaşmayan kümeler alt kavram adayıdır.

---

## 4. Bağlantılar ve sayaçlar

| Tür | Anlam | Döngü | Deneme | Başarı | Okuyan kural |
|---|---|---|---|---|---|
| Özelleşme A → B | B, A'nın daha özel halidir | Yasak | B'nin alt ağına atanan yeni karşılaşma | Karşılaşma, A'nın B dışındaki istatistiklerinden kurulan modelle referanstan iyi açıklanır | Bağlantının güveni; yapısal inceleme |
| Çağrışım A → B | A görüldüğünde B de aynı sahnede görülür | Serbest | A'nın sahip olarak bulunduğu sahne | A ile B'nin sahip olarak birlikte bulunduğu sahne | Hatırlama sıralaması |
| Dizin P → X | Anlam taşımaz; yönlendirir | Yasak | Yok | Yok | Tanıma keşfi |
| Kısayol `ENTRY` → X | Anlam taşımaz; erken iyi aday sağlar | Yok | Kısayolun kullanımı | Arama X'in alt ağında sonuçlandı | Kısayolu tutma ya da atma |

Kurallar:

- Bağlantılar yönlüdür. Çağrışım iki ayrı yönlü bağlantıyla temsil edilir; güçleri eşit olmak zorunda değildir.
- Her bağlantı, tipine özgü tek bir olasılığı iki sayaç (deneme, başarı) olarak taşır. Oran gücü, deneme sayısı güveni verir; yorum Beta önseliyle yapılır.
- Benzerlik bağlantıda saklanmaz; iki dağılımdan hesaplanır.
- İlişki kanıtı ile yönlendirme performansı aynı alana yüklenmez. İleride yönlendirme performansı gerekirse ayrı bir alan açılır.
- Özelleşme bağlantıları ters yönde de gezilebilir; bunun için yeni bir ilişki tipi açılmaz.
- Özelleşme sayacı ilişkinin tutarlılığına kanıttır; alt tür ilişkisinin anlamsal olarak doğru olduğunu tek başına ispatlamaz. Sınama döngüsel olmamalıdır: A'nın modeli B'nin kendi verisi çıkarılarak kurulur.
- Benzerlik tek başına özelleşme bağlantısı kurmaz.
- Çağrışım sayaçları yalnızca kanonik sahipler arasında tutulur (Bölüm 8.3).

---

## 5. Olasılık modeli ve kanıt

### 5.1 Kanonik öngörü dağılımı

Her kavramın tek, kendi kendine yeten bir öngörü dağılımı vardır: `p_c(x)`.

- Dağılım, düğümün `aggregate_stats`'ı ile `birth_prior`'ından oluşur.
- `birth_prior`, doğduğu ebeveynin o andaki öngörü dağılımıdır ve sözde-sayaç (`κ`) kadar ağırlık taşır. Kök kavramın önseli `BACKGROUND`'un o andaki dağılımıdır. Önsel doğumdan sonra değişmez.
- Sürekli boyutlarda Normal-Inverse-Gamma temelli (Student-t) öngörü, ikili boyutlarda Beta-Bernoulli öngörü kullanılır.
- Kavramın hiç gözlemediği boyutta doğum önselinin öngörüsü kullanılır; önsel de o boyutu kapsamıyorsa arka plan kullanılır. Bilinmeyen boyut için rastgele bir ortalama ya da sıfır konmaz.
- **Açık varsayım:** boyutlar koşullu bağımsızdır. Birbirine güçlü bağlı özellikler kanıtı iki kez sayar.

### 5.2 Kanıt

```text
E(c, x) = Σ_{k ∈ K_x} [ log p_c(x_k) − log p_0(x_k) ]

K_x : gözlemde bilinen boyutlar
p_c : kavramın kanonik öngörü dağılımı
p_0 : BACKGROUND'un sorgu anlık görüntüsündeki dağılımı
```

- Kanıt, kavrama hangi yoldan gelinirse gelinsin aynıdır.
- Bütün adaylar aynı boyutlar (`K_x`) üzerinden değerlendirilir.
- İki kavramın farkında arka plan terimi sadeleşir: `E(B, x) − E(A, x) = log p_B(x) − log p_A(x)`.
- Kanıtın büyüklüğü ile yeterliliği ayrıdır. Tanıma eşiği (`T_tanı`) deneyle kalibre edilir; sıfırın yeterli olduğu varsayılmaz.

### 5.3 Anlık görüntü

Bir sorgu, graf ve modellerin tek bir anlık görüntüsünde çalışır. v0.1'de bütün güncellemeler sorgu bittikten sonra uygulanır.

---

## 6. Mesajlaşma sözleşmesi

### 6.1 Genel

- Mesajlar mantıksaldır; işletim sisteminin TCP/IP paketleri olmak zorunda değildir. v0.1'de bir olay kuyruğunda işlenir.
- v0.1 kayıpsız ve deterministiktir: mesaj kaybolmaz, düğüm düşmez, eşitlikler sabit bir sırayla çözülür, rastgelelik tohumludur.
- Ücretsiz, sınırsız bir iletişim kanalı varsayılmaz: her mesajın izlediği yol tanımlıdır ve maliyeti sayılır.

### 6.2 Başlık

| Alan | İçerik |
|---|---|
| `query_id` | Bütün sorguyu ayırır |
| `message_id` | Tekil mesajı ayırır |
| `branch_id` | Yanıtın hangi isteğe ait olduğunu ayırır |
| `message_type` | Bölüm 6.3 |
| `source_id` | Sorguyu başlatan düğüm (toplayıcı) |
| `destination_id` | Hedef; tanıma mesajında `null` olabilir |
| `ttl` | Kalan derinlik |
| `priority` | Öncelik |
| `schema_version`, `graph_version` | Özellik şeması ve sorgunun anlık görüntüsü |
| `payload` | Mesaja özgü içerik |

`RECOGNIZE` mesajının hedef adresi yoktur; içerikle yönlenir.

### 6.3 Mesaj tipleri (v0.1)

| Tip | Yön | Taşıma | Görev |
|---|---|---|---|
| `RECOGNIZE` | Ebeveyn → çocuk | Tanıma grafı | Düğümden kendi kanıtını ve çocuk sınırlarını ister |
| `REPORT` | Düğüm → toplayıcı | Yürütme yolu, röleyle | Kimlik, tür, kanıt, anlamsal ebeveynler, çocuk kayıtlarının üst sınırları |
| `EXPAND` | Toplayıcı → düğüm | Yürütme yolu, röleyle | Sonraki düzeyde açılacak çocuklar |
| `ALREADY_VISITED` | Düğüm → gönderen | Geldiği bağlantı | Aynı sorgunun ikinci gelişine özet yanıt (kimlik, kanıt) |
| `EVALUATE` | Toplayıcı → ata | Anlamsal bağlantılar | En iyi adayın henüz değerlendirilmemiş anlamsal atasından kanıt ister |
| `CONFIRM` | Toplayıcı → sahip ve ataları | Anlamsal bağlantılar | Öğrenme güncellemesini bildirir |
| `PROTOTYPE_UPDATE` | Düğüm → ebeveynler | Ebeveyn bağlantıları | Yeni zarfı yayımlar |
| `NEIGHBOR_HELLO` | Komşular arası | Komşu bağlantısı | Komşuluğu yaşatır; kayıpsız v0.1'de ayrılmıştır, kullanılmaz |
| `RECALL_ASSOCIATIONS` | Kavram → çağrışım komşuları | Çağrışım bağlantıları | Çağrışım hatırlaması |
| `RECALL_EPISODES` | Kavrama | Yerel | Olay hatırlaması |

Her röle bir atlamadır. Mesaj sayısı ve atlama sayısı ayrı raporlanır.

### 6.4 Sorgu durumları

| Durum | Anlamı |
|---|---|
| `COMPLETED` | Budanmayan bütün dallar açıldı |
| `PARTIAL_TTL` | Budanmayan bir dal TTL bittiği için açılamadı |
| `PARTIAL_BUDGET` | Budanmayan bir dal bütçe bittiği için açılamadı |
| `NO_MATCH` | Hiçbir kavramın tanıma eşiğini geçemeyeceği sınırlarla gösterildi |

TTL ya da bütçe yüzünden biten arama başarılı arama değildir.

### 6.5 Kurallar

- Alınan her isteğe tam bir yanıt verilir.
- Bir düğüm aynı sorguyu bir kez hesaplar. Sonraki gelişlere `ALREADY_VISITED` ile yalnızca kendi özetini döndürür; alt ağı yeniden dolaşılmaz.
- Adaylar `concept_id` ile tekilleştirilir.
- `execution_parent` (isteği ilk gönderen düğüm) ile `semantic_parents` (kavramın gerçek özelleşme ebeveynleri) ayrıdır. İlk gelen yol anlamsal olarak daha doğru sayılmaz.
- Sorgu düzey düzey işlenir; bütün girişler aynı başlangıç TTL'sini kullanır ve her kenar bir atlama sayılır. Bu koşulda bir düğüme ilk geliş en büyük kalan TTL'ye sahiptir.

---

## 7. Tanıma

### 7.1 Yönlendirme tabloları ve erişilebilirlik

- Hiçbir düğümün (`ENTRY` dahil) yönlendirme tablosu `index_capacity` kaydı aşmaz; aşınca `INDEX` kurulur (Bölüm 9.4).
- Tanıma grafı özelleşme ve dizin bağlantılarından oluşur ve yönlü döngüsüz bir çizgedir. Çağrışım bağlantıları tanımada kullanılmaz.
- Her etkin kavrama `ENTRY`'den tanıma grafı üzerinden en az bir yol vardır.
- **İki ayrı garanti:** yapısal erişilebilirlik yolun varlığıdır; algoritmik erişilebilirlik aramanın hedefi bulmasıdır. Birincisi ikincisini gerektirmez; bütçeli arama var olan bir kavramı kaçırabilir.

### 7.2 Zarf ve üst sınır

Her düğüm, alt ağındaki bütün kavramların öngörü parametrelerini boyut boyut kapsayan bir zarf yayımlar. Doğum önsellerinden gelen parametreler zarfa dahildir.

```text
U_u(x) = Σ_{k ∈ K_x} [ sup_{θ ∈ Θ_{u,k}} log p(x_k | θ) − log p_0(x_k) ]

Θ_{u,k} : u'nun alt ağındaki bütün kavramların k boyutundaki parametrelerini kapsayan küme
T_u     : u'nun alt ağı

Zorunlu özellik:   U_u(x) ≥ max_{c ∈ T_u} E(c, x)
```

- Gevşek ama güvenli bir sınır kabul edilir; sıkı ama güvensiz bir sınır kabul edilmez.
- Bir model güncellemesi ile gerektirdiği zarf değişikliği aynı sürümde birlikte uygulanır. Bayat zarfla kesinlik iddia edilmez.
- Zarf genişlediğinde düğüm bütün ebeveynlerine `PROTOTYPE_UPDATE` yollar; bu mesajlar maliyete sayılır.

### 7.3 Sorgu akışı

1. `ENTRY` karşılaşmayı alır ve `BACKGROUND`'dan anlık görüntüyü ister: bilinen her boyut için `log p_0(x_k)` ve `N`.
2. `ENTRY` bir sorgu açar. Giriş tablosundaki her kayıt için üst sınır hesaplanır; bu kayıtlar ilk düzeydir. `S_best` başlangıçta tanımsızdır.
3. Her düzeyde:
   1. Toplayıcı budama kuralını (7.4) ve bütçeyi uygular.
   2. Açılan her düğüme ebeveyninden `RECOGNIZE` gider.
   3. Düğüm sorguyu daha önce aldıysa gönderene `ALREADY_VISITED` döner. Almadıysa, kavramsa kendi kanıtını hesaplar, tablosundaki her kayıt için üst sınır hesaplar ve toplayıcıya `REPORT` yollar.
   4. Düzeyin bütün raporları gelince toplayıcı `S_best`'i günceller ve açılacak çocukları düğümlere `EXPAND` ile bildirir.
4. Açılacak dal kalmayınca sonuç seçilir (7.5).

TTL her `RECOGNIZE`'da bir azalır. Bütçe (`query_budget`) sorgu başına en çok düğüm ziyaretidir; bütçe dolarken budanmamış dallar üst sınıra göre azalan sırayla açılır.

Toplama ve taşıma:

- Adayların birleştirilmesi toplayıcıda yapılır. Toplayıcı yalnızca kendi sorgusunun durumunu tutar; hiçbir kavramın ağdaki yerini bilmek zorunda değildir.
- Kontrol mesajları ücretsiz bir kanaldan gitmez. `REPORT` ve `EXPAND` yürütme yolu üzerinden röleyle, `EVALUATE` ve `CONFIRM` anlamsal bağlantılar üzerinden taşınır; her röle bir atlamadır.
- Bu mekanizma mümkün olan tek çözüm değildir. v0.1'de, algoritmanın deterministik biçimde ölçülmesini kolaylaştırdığı için seçilmiştir.

### 7.4 Budama

```text
u dalı budanır  ⇔  U_u(x) < max( T_tanı , S_best − s_min )

S_best : sorgunun tamamında o ana kadar hesaplanmış en yüksek kavram kanıtı
s_min  : ayrışma payı
```

- `S_best` sorguya özgüdür, yol bazında değil sorgu genelinde tutulur ve yalnızca daha yüksek bir kanıt bulunduğunda artar.
- Düzey düzey aramada her düzey tamamlandığında güncellenir.
- Bir düğümün bildiği `S_best` eski olabilir; eski değer gerçek en iyiyi aşamayacağı için yalnızca daha az budatır, güvenliği bozmaz.
- Kural, kazanana `s_min`'den yakın olabilecek her rakibin eksiksiz değerlendirilmesini sağlar. Arama çıktısı bütün sıralama değil, **en iyi aday ve yakın rakip kümesidir**.
- `s_min` ile `δ_iniş` ayrı parametrelerdir: ilki yakın rakipleri korur, ikincisi cevabın özgüllük düzeyini belirler.

### 7.5 Sonuç seçimi

Girdi: ziyaret edilen kavramların tekilleştirilmiş kanıtları.

1. **En iyi aday:** `best_evidence_concept` (b), kanıtı en yüksek kavramdır.
2. **Ata değerlendirmesi:** b'nin henüz değerlendirilmemiş anlamsal atalarının kanıtı `EVALUATE` ile istenir; maliyete sayılır.
3. **Nitelikli atalar:** `Q = { a ∈ Atalar(b) ∪ {b} : E(a, x) ≥ max(T_tanı, E(b, x) − δ_iniş) }`.
4. **En genel nitelikliler:** `M`, `Q` içinde daha genel bir nitelikli atası bulunmayan düğümlerdir. Çok ebeveynli grafta `M` birden çok düğüm içerebilir.
5. **Raporlanan kavram:** `reported_concept`, `M` tek elemanlıysa o elemandır. Değilse `M` içinde deterministik sıralamayla seçilir; diğerleri `reported_alternatives` olarak korunur.
6. **Rakipler:** b'nin atası ya da torunu olmayan ve kanıtı `max(T_tanı, E(b, x) − s_min)` değerinin üstünde olan kavramlar.
7. **Kanonik sahip:** karşılaşmanın sayılacağı tek düğüm (Bölüm 8.2).

**Deterministik sıralama:** önce kanıtı yüksek olan, sonra onaylanmış karşılaşması çok olan, sonra kimliği küçük olan. Belgede "deterministik sıralama" denen her yerde bu sıra uygulanır.

- Raporlanan düğüm tanıma eşiğini kendisi de sağlar. Eşiğin altındaki bir ata, yalnızca güçlü bir toruna yakın olduğu için raporlanmaz.
- `BACKGROUND` ve `INDEX` düğümleri raporlanabilir kavram değildir.
- Kimlik karşılaştırması kalıcı sayısal kimliğe göre yapılır, isme göre değil.

Çıktı:

```text
best_evidence_concept   : en yüksek kanıtlı kavram
reported_concept        : raporlanan özgüllük düzeyi
reported_alternatives   : aynı ölçütü sağlayan diğer en genel atalar
canonical_owner         : karşılaşmanın sayıldığı düğüm
evidence_score          : en iyi adayın kanıtı
rivals                  : yakın rakip kümesi
execution_path          : sorgunun izlediği yol
valid_semantic_paths    : b'nin bütün geçerli özelleşme yolları (ya da eşdeğeri olan ata alt çizgesi)
status                  : Bölüm 6.4
```

Örnek: `E(A) = 5.00`, `E(B) = 5.06`, `δ_iniş = 0.20` ve B, A'nın çocuğuysa `best_evidence_concept = B`, `reported_concept = A` olur.

Aynı sonuç seçimi tam aramaya ve bütün karşılaştırma tabanlarına da uygulanır.

### 7.6 Durumların belirlenmesi ve yeniden arama

- `NO_MATCH`: hiçbir ziyaret edilen kavram `T_tanı`'yı geçmedi ve açılmayan her dalın üst sınırı `T_tanı`'nın altında.
- `PARTIAL_*`: budama eşiğinin üstünde sınırı olan bir dal açılamadı.
- `COMPLETED`: bunların dışındaki durum.
- Kısmi kalan sorgu, bütçe artırılarak üst sınıra kadar yinelenir. Yinelemelerin maliyeti sayılır.
- Bir alt ağın mevcut kazananı geçemeyeceğinin gösterilmesi, o alt ağda geçerli kavram olmadığını göstermez. `NO_MATCH` yalnızca tanıma eşiğine göre verilir.

### 7.7 İki arama rejimi

| Rejim | Koşul | Beklenen |
|---|---|---|
| Kesin | Bütçe sınırsız, zarflar güvenli | Tam aramayla aynı en iyi aday |
| Bütçeli | Bütçe sınırlı | Daha düşük maliyet; kaçırma mümkün |

Kaçırılan kavram yalnızca kısmi aramada mümkündür.

### 7.8 Sonlanma

Kayıpsız, sonlu ve döngüsüz bir tanıma grafında; sonlu dallanma, sınırlı TTL ve her isteğe tam bir yanıt koşullarıyla sorgu sonlanır. Gerçek zamanlı zaman aşımı v0.1'de gerekmez; protokol alanları dayanıklılık deneyi için ayrılmıştır.

---

## 8. Hızlı öğrenme

Her karşılaşmada, sorgu bittikten sonra çalışır. `CONFIRM`, sistemin kendi aday seçiminin sonucudur; dış dünyadan gelen doğrulama değildir.

### 8.1 Üç bölgeli kural

| Bölge | Koşul | Güncelleme | Karşılaşma nereye yazılır |
|---|---|---|---|
| Güçlü | Durum `COMPLETED`, en iyi adayın kanıtı `T_tanı`'nın üstünde, rakip kümesi boş | Kanonik sahip ve bütün anlamsal ataları | Sahibin örneğine |
| Belirsiz | Kanıt `T_tanı`'nın üstünde, ama rakip var ya da arama kısmi | Sahip (rakiplerin en özgül ortak atası) ve bütün anlamsal ataları | Sahibe, "çözülmemiş" işaretiyle; korunan depoda tutulur |
| Açıklanamayan | Durum `NO_MATCH` | Hiçbir kavram | `ENTRY` havuzuna |

- Belirsiz bölgede rakip kümesi, yakın rakiplerle birlikte, eşiğin üstünde sınırı olup açılamayan dalları da içerir. Ortak ata yoksa sahip yoktur, hiçbir kavram güncellenmez ve karşılaşma `ENTRY`'nin çözülmemiş deposuna yazılır.
- Belirsiz karşılaşma hiçbir alt kavrama kesin olarak atanmaz.
- Kanıt `T_tanı`'nın altında ama arama kısmiyse karşılaşma "bilinmeyen" sayılmaz; çözülmemiş olarak saklanır ve yeni kavram havuzuna girmez.
- `BACKGROUND` her karşılaşmayla güncellenir.
- Kendinden emin ama yanlış bir tanımayı dış geri bildirim olmadan hiçbir kural yakalayamaz. Böyle hataları yalnızca pekiştirmedeki denetim araması ve birleştirme sonradan onarır.

### 8.2 Kanonik sahip ve tek sayım

**İki kural:**

```text
1) Her karşılaşmanın tek bir kanonik sahibi vardır.
2) aggregate(A) = Σ_{u ∈ BenzersizTorunlar(A) ∪ {A}} exclusive(u)

Eşdeğeri:  N_A = | ∪_{u ∈ Torunlar(A) ∪ {A}}  H_u |
H_u : kanonik sahibi u olan onaylı karşılaşmaların kümesi
```

- `exclusive_stats`, doğrudan bu düğümün sahip olduğu karşılaşmaları; `aggregate_stats`, bu düğüm ile bütün benzersiz torunlarının karşılaşmalarını kapsar.
- **Çift sayımı iki kural birlikte önler.** Tek sahip kuralı tek başına yetmez.
- Hiçbir karşılaşma birden fazla düğümün `exclusive_stats` alanına yazılmaz.
- İstatistikler çocukların `aggregate_stats` değerlerinin toplamından elde edilmez. Çok ebeveynli grafta aynı torun farklı yollardan erişilse de bir kez hesaba katılır.

Örnek: `ROOT`'un çocukları A ve B, ikisinin ortak çocuğu C; karşılaşma C'ye ait.

| Düğüm | `exclusive` | `aggregate` |
|---|---|---|
| C | 1 | 1 |
| A | 0 | 1 |
| B | 0 | 1 |
| `ROOT` | 0 | 1 (A ve B'nin toplamı olan 2 değil; C bir kez sayılır) |

**Sahibin seçimi:**

| Durum | Kanonik sahip | Güncellenen küme |
|---|---|---|
| Güçlü, `M` tek elemanlı | `reported_concept` | Sahip ve bütün anlamsal ataları |
| Güçlü, `M` birden çok elemanlı | `M`'nin bütün elemanlarının altında kalan en genel nitelikli düğüm | Sahip ve bütün anlamsal ataları |
| Belirsiz | Rakiplerin en özgül ortak atası | Sahip ve bütün anlamsal ataları |
| Belirsiz, ortak ata yok | Sahip yok | Hiçbir kavram; karşılaşma `ENTRY`'nin çözülmemiş deposunda bekler |
| Açıklanamayan | Sahip yok | Hiçbir kavram; karşılaşma `ENTRY` havuzuna gider |

- "En genel ortak alt düğüm" ya da "en özgül ortak ata" tekil olmayabilir. Birden çok aday varsa deterministik sıralama (Bölüm 7.5) uygulanır.
- Raporlanan kavram ile kanonik sahip farklı olabilir; ikisi de sonuçta yer alır.
- Çok ebeveynli grafta sahibin atası olmayan başka ortak atalar bulunabilir. Onlar bu karşılaşmayla güncellenmez; kaç kez olduğu sayaçla raporlanır.

**Güncelleme:**

- Çevrimiçi güncellemede karşılaşma, sahibin `exclusive_stats`'ına ve sahip ile bütün anlamsal atalarının `aggregate_stats`'ına birer kez eklenir. Bu, yukarıdaki toplamla aynı sonucu verir.
- Çözülme: çözülmemiş bir karşılaşma sonradan daha özgül bir kavrama çözülürse sahipliği taşınır. Eski sahibin `exclusive_stats`'ından çıkar, yenisine girer; aradaki düğümlerin `aggregate_stats`'ı güncellenir. İkinci kez eklenmez. Süresi dolarsa mevcut sahibinde kalır.
- Yapısal değişiklikte `exclusive_stats` yalnızca sahiplik taşınınca değişir; `aggregate_stats` yeni graf üzerinde yeniden türetilir.
- Yeniden oynatma, birleştirme ve yapısal değişiklik hiçbir karşılaşmayı yeni veri saymaz.

### 8.3 Sayaç güncellemeleri

- **Çağrışım:** sahne kapandığında, o sahnede kanonik sahip olarak bulunan kavram çiftleri için güncellenir. Sayaçlar yalnızca kanonik sahipler arasında tutulur; bir sahnedeki her kavramın bütün atalarıyla çift kurulmaz. Aynı kavramın bir sahnedeki birden çok karşılaşması bir kez sayılır.
- **Sahne sayaçları:** sahne kapanışında `scene_count`, sahnedeki her sahip için bir kez; `aggregate_scene_count`, sahnedeki sahiplerin ata kümelerinin birleşimindeki her düğüm için bir kez artar.
- **Kısayol:** her kullanımda deneme, arama o kavramın alt ağında sonuçlandıysa başarı artar.
- **Özelleşme:** Bölüm 4'teki bağımsız sınamayla güncellenir.

### 8.4 Sürüm atomikliği

İstatistik güncellemesi ve gerektirdiği zarf yayını tek bir sürümde birlikte görünür olur.

---

## 9. Yapısal pekiştirme

### 9.1 Ortak kurallar

- Pekiştirme, tanımadan ayrı bir adımdır ve sayaçlarla tetiklenir. Her karşılaşmada bütün ağ yeniden yapılandırılmaz.
- **Tek ölçü:** karşılaşma başına ortalama log-öngörü kazancı. Her karşılaşmanın olasılığı, model o karşılaşmayla güncellenmeden önce ölçülür.

```text
G = (1/N) Σ_t [ log p_ayrı(x_t) − log p_tek(x_t) ]

G > δ_ayır                 → ayrı yapı tercih edilir
G < δ_birleş               → birleşik yapı tercih edilir
δ_birleş ≤ G ≤ δ_ayır      → mevcut yapı korunur
```

- **Veri ayrımı:** adayı oluşturan veri ile onu sınayan veri ayrıdır. Kazanç yalnızca aday oluşturulduktan sonra gelen karşılaşmalarda ölçülür.
- **Etiket bedavaya bilinmez:** ayrı model bir karışım olarak puanlanır; hangi gözlemin hangi bileşene ait olduğunu önceden bildiği varsayılmaz.
- **Gölge değerlendirme:** aday, etkinleşene kadar üretim grafına girmez ve hiçbir karşılaşmanın yönlendirilmesini ya da cevabını etkilemez.
- **Eş koşul:** iki alternatif model aynı karşılaşmaları aynı sırada görür ve her biri her tahminden sonra kendi kuralıyla güncellenir.
- **Karmaşıklık:** ek bir karmaşıklık cezası uygulanmaz; tek koruma eşiklerdir.
- **Bekleme süresi:** bir yapısal işlemden sonra aynı düğümlerde ters işlem bir süre yapılamaz. İki eşik gidip gelmeyi tek başına engellemez.
- **Atomik uygulama:** bir yapısal değişiklik, Bölüm 12'deki değişmezler doğrulandıktan sonra yeni bir graf sürümü olarak tek seferde uygulanır.
- **Tek ölçü, farklı tetikler:** dört mekanizma aynı kazancı kullanır, ama aday üretme koşulları farklıdır.
- Her yapısal karar, kazancı ve kullandığı karşılaşma kimlikleriyle kaydedilir.

### 9.2 Doğum ve bölme

Çocuğa inilememesi tek başına yeni kavram kanıtı değildir. Yeni kavram üç aşamada doğar.

1. **Havuz.** Bir düğümün sahip olduğu karşılaşma o düğümün örneğine eklenir; düğüm açılmaz. Hiçbir kavramın açıklayamadığı karşılaşmalar `ENTRY` havuzuna gider.
2. **Aday.** Pekiştirmede havuz yerel olarak kümelenir. Bir küme, en az `n_aday` karşılaşma ve en az iki farklı sahne içeriyorsa `CANDIDATE` olarak önerilir. Adayın doğum önseli, altında doğduğu düğümün o andaki dağılımıdır.
3. **Deneme süresi.** Aday oluşturulduktan sonra A'nın güncelleme kümesine giren bütün karşılaşmalarda:

```text
G = (1/N) Σ_t [ log( π · p_aday(x_t) + (1 − π) · p_kalan(x_t) ) − log p_A(x_t) ]

p_kalan : A'nın, adaya ayrılanlar dışındaki karşılaşmalarından kurulan dağılım
π       : adayın o ana kadarki sayım oranı
```

- `N ≥ n_min` ve `G > δ_ayır` ise aday bir sonraki graf sürümünde A'nın çocuğu olarak etkinleşir.
- Deneme penceresi dolduğunda koşul sağlanmamışsa adayın kimliği emekli edilir ve karşılaşmaları havuza döner.
- `ENTRY` düzeyindeki adaylar için `p_A` yerine `p_0` kullanılır. İlk kavram bu yolla doğar; elle oluşturulmaz.
- **Bölme ayrı bir mekanizma değildir:** aynı düğümde birden çok doğumdur. Ebeveynin kimliği korunur.
- Etkinleşmede adayın karşılaşmalarının sahipliği A'dan çocuğa taşınır: A'nın `exclusive_stats`'ından çıkar, çocuğun `exclusive_stats`'ına girer. A'nın `aggregate_stats`'ı değişmez.

### 9.3 Birleştirme

**Aday çifti iki kaynaktan gelir:** aynı iki kavramın hızlı öğrenmede tekrar tekrar rakip kalması ve pekiştirmedeki denetim aramasının farklı dallarda aynı karşılaşmalara aday bulması.

**Üç koşulun hepsi gerekir:**

1. **Kapasite.** Birleşik model tek bileşendir ve iki kavramın benzersiz karşılaşmalarının istatistiklerinden kurulur. İki dağılımı kopyalayabilen bir birleşik modelle sınama yapılmaz.
2. **İki kanalda eşdeğerlik.** Öneriden sonra iki kavramdan birine atanan karşılaşmalarda iki kazanç da kendi eşiğinin altında olmalıdır.

```text
G_görünüm = (1/N) Σ_t [ log( π₁·p₁(x_t) + π₂·p₂(x_t) ) − log p_birleşik(x_t) ]
G_bağlam  = (1/N) Σ_t [ log p_ayrı(z_t) − log p_birleşik(z_t) ]

z_t : karşılaşmanın sahne arkadaşları

Koşul:  G_görünüm < δ_birleş_görünüm   ve   G_bağlam < δ_birleş_bağlam
```

3. **Yapısal uygunluk.** Aralarında ata-torun ilişkisi olan ya da birleşince döngü oluşturan çiftler aday olamaz.

**Uygulama:**

- Daha çok karşılaşması olan kimlik kalır; diğeri `MERGED_INTO` olur.
- İstatistikler tek sayım kuralıyla (8.2) birleştirilir; ortak torunlar iki kez sayılmaz.
- Çağrışım bağlantıları, eski kimlik referansları ve olay kayıtları korunur.
- İki kanalın sayısal ölçekleri eşit değildir; eşikleri ayrı kalibre edilir.

**Sınır:** iki ayrı tür, mevcut görünüm ve bağlam özelliklerinin tamamında aynı dağılıma sahipse ayırt edilemez. Bu, gözlemlerde ayırt edici bilgi bulunmamasının sonucudur.

### 9.4 `INDEX`'in kurulması

- Bir düğümün ya da `ENTRY`'nin tablosu `index_capacity`'yi aşınca kayıtlar, toplam zarf büyümesi en az olacak biçimde gruplanır ve her grup bir `INDEX` düğümünün altına alınır.
- Amaç anlam değil, üst sınırların sıkı kalması ve doğru alt bölgenin elenmemesidir.
- Üyelerin anlamsal ebeveynleri değişmez; `INDEX` anlamsal olarak saydamdır.
- `INDEX` kurulması tek başına ölçeklenebilirlik garantisi vermez.

### 9.5 `INDEX`'in kavrama terfisi

Bir `INDEX`'in aramayı hızlandırması, anlamlı bir üst kavram keşfettiğini göstermez. Terfi ayrı bir hipotezle sınanır: bu üyeler ortak ve öngörülebilir bir yapı paylaşıyor mu?

```text
Her üye j için:
G_j = (1/N_j) Σ_t [ log p_{−j}(x_{j,t}) − log p_ref,j(x_{j,t}) ]

p_{−j}   : j dışındaki üyelerin, öneri anındaki verilerinden kurulan tek bileşenli ortak model
x_{j,t}  : öneriden sonra j'nin alt ağına atanan karşılaşmalar
p_ref,j  : önceden tanımlı referans; INDEX'in en yakın kavram atası, yoksa p_0
```

- Bütün üyelerde `N_j ≥ n_min` ve `G_j > δ_ayır` ise terfi edilir.
- Yeni bir `CONCEPT_ID` açılır; `INDEX_ID` ona yönlendirilir. Kimlikler karıştırılmaz.
- Yeni özelleşme bağlantılarının sayaçları, geçen sınamalarla başlar.
- Terfiden sonra döngüsüzlük ve erişilebilirlik yeniden doğrulanır.
- Terfi, gözlemlenebilir ortak bir dağılımın öğrenildiğini gösterir; anlamın eksiksiz keşfedildiğini kanıtlamaz.

---

## 10. Bellek

### 10.1 Dört parça

| Parça | Evren | Görev | Sınır |
|---|---|---|---|
| Kavram istatistikleri | Düğümün alt ağındaki bütün onaylı karşılaşmalar | Olasılık modeli | Kavram başına sabit |
| Etkin örnek | Yalnızca o düğümün sahip olduğu karşılaşmalar | Aday üretimi | Düğüm başına kota; rezervuar örneklemesi |
| Korunan kanıt deposu | Çözülmemiş karşılaşmalar ve deneme verileri | İleriye dönük sınama | Giriş denetimi; diskte tutulabilir |
| Olay belleği | Dikkate değer karşılaşmalar | Hatırlama | Kavram başına üst sınır |

### 10.2 Kurallar

- İstatistikler örnekten değil sayaçlardan gelir. Örnek silinse de istatistik bozulmaz.
- Kavram başına bellek sabittir; toplam bellek kavram sayısıyla doğrusal büyür. Sabit toplam bellek vaat edilmez.
- Sabit toplam bellek, asgari kota ve sınırsız koruma birlikte garanti edilemez: `M_gerekli ≥ N · q_min + P`.
- Korunan depo giriş denetimiyle sınırlanır: aynı anda sınırlı sayıda aday, her adaya sınırlı deneme penceresi, düğüm başına sınırlı çözülmemiş kayıt ve süre aşımı.
- Sınır yüzünden silinen her kayıt bir kayıp sayacına yazılır; kayıpların öğrenme ve kavram keşfi üzerindeki etkisi raporlanır.
- Her saklanan örnek kümesinin hangi karşılaşma evrenini temsil ettiği veri modelinde yazılıdır.
- Alt ağın tamamından örnek gerekirse torunların örneklerinden sayım ağırlıklı derlenir; ayrıca saklanmaz.
- Öğrenme örneği ile olay belleği ayrı depolardır ve ayrı politikalarla yönetilir.

---

## 11. Hatırlama

### 11.1 Başlangıç

`RECALL` bir kavram düğümünden başlar; o düğüme nasıl gelindiği protokolün parçası değildir. v0.1'de tek tetikleyici tanımadır. İleride bir kelime, içsel bir sorgu ya da başka bir duyu aynı protokolü başlatabilir.

Çağrışımlar yerel bağlantı olduğu için kimliği konuma çeviren merkezi bir tablo gerekmez.

### 11.2 Çağrışım hatırlaması

```text
Lift(A, B) = ( n_AB · N ) / ( n_A · n_B )
```

| Değer | Anlamı | Kaynağı |
|---|---|---|
| `N` | Toplam benzersiz sahne | `BACKGROUND`; pakette taşınır |
| `n_A` | A'nın bulunduğu sahneler | A düğümü |
| `n_B` | B'nin bulunduğu sahneler | B düğümü; yanıtına ekler |
| `n_AB` | A ile B'nin birlikte bulunduğu sahneler | A → B çağrışım sayacı |

**İki sorgu modu:**

| Mod | Üyelik tanımı | `n_A` | `n_AB` |
|---|---|---|---|
| `DIRECT` | A'nın doğrudan sahip olduğu karşılaşmalar | `scene_count` | A ile B'nin sahip olarak birlikte bulunduğu benzersiz sahneler |
| `SUBTREE` | A ile bütün benzersiz torunlarının karşılaşmaları | `aggregate_scene_count` | İki alt ağdan da en az bir sahip bulunan benzersiz sahneler |

- **Üyelik tutarlılığı:** bir lift hesabındaki `n_A`, `n_B` ve `n_AB` aynı modun üyelik tanımıyla ölçülür. Modlar karıştırılmaz.
- **Tekilleştirme:** `SUBTREE` modunda aynı sahne birden çok alt kavram üzerinden gelirse bir kez sayılır. Çift sayaçlarının düz toplamı kullanılmaz. Mekanizması uygulama seçimidir (Bölüm 17); yaklaşık bir yöntem kullanılırsa sonuç "yaklaşık" olarak işaretlenir.
- Yanıt hangi modla hesaplandığını belirtir. Genel bir kavramdan başlayan hatırlama, `DIRECT` modunun sonucunu eksiksizmiş gibi sunmaz.
- A ile B arasında ata-torun ilişkisi varsa çağrışım hesaplanmaz.
- Lift çağıran düğümde hesaplanır. Dört değer aynı anlık görüntüden gelir.
- Lift simetriktir; yönlü olasılıklar değildir (`P(B|A) ≠ P(A|B)`). Yönlü sayaçlar korunur; lift yalnızca sıralama için hesaplanan ek bir istatistiktir.
- Lift nedensellik göstermez.
- İstenirse TTL ile ikinci halkaya yayılır; her düğüm sorguya bir kez yanıt verir.

**Sıralama, lift'in yaklaşık alt güven sınırına göre yapılır;** böylece az gözlemli çağrışım geriye düşer.

```text
a  = n_AB + 0.5
b  = n_A − n_AB + 0.5
c  = n_B − n_AB + 0.5
d  = N − n_A − n_B + n_AB + 0.5
N' = a + b + c + d

L   = a · N' / ( (a + b) · (a + c) )
SE  = sqrt( 1/a − 1/(a + b) − 1/(a + c) + (2·L − 1)/N' )
LCB = exp( ln L − 1.645 · SE )            tek taraflı %95
```

- Bu bir yaklaşık alt güven sınırıdır. 0.5 düzeltmesi ve normal yaklaşım her örneklem büyüklüğünde tutucu bir sınır garanti etmez; kapsama başarısı geliştirme dünyasında farklı sahne sıklıklarında ayrıca sınanır.
- Standart hatanın son terimi `1/N'` değildir. O biçim yalnızca lift = 1 iken doğrudur; lift büyüdükçe belirsizliği küçük gösterir ve karekök içini negatif yapabilir.

### 11.3 Olay hatırlaması

`RECALL_EPISODES`, kavramın olay belleğindeki kayıtları zaman ve sahne bilgisiyle döndürür.

```text
concept_id        : CONCEPT_101
total_encounters  : 1000
stored_episodes   : 20
complete_history  : false
```

- Eksiksizlik iddia edilmez. Sınırlı örnek belleği eksiksiz olay geçmişi değildir.
- `scene_id` fiziksel konum değildir.
- Olay belleği seçicidir: bir kavramın ilk karşılaşmaları, belirsiz ve açıklanamayan karşılaşmalar ve kanıtı o kavram için alışılmadık düşük olanlar yazılır. Bilinen örüntü için gereksiz olay kaydı açılmaz.
- Önemli diye işaretlenen her olayın sonsuza kadar saklandığı iddia edilmez.

**Eleme politikası:**

```text
episode_capacity           : kavram başına toplam olay yuvası
first_encounters_reserved  : bu yuvaların içinden, kavramın ilk karşılaşmalarına ayrılan kalıcı yuvalar
şaşırtıcılık yuvaları       : episode_capacity − first_encounters_reserved
```

- Ayrılan ilk karşılaşmalar silinmez.
- Kalan yuvalar şaşırtıcılığa göre doldurulur: öncelik, kavramın tipik kanıtı ile karşılaşmanın kanıtı arasındaki farktır.
- Kota dolunca en düşük öncelikli kayıt silinir; eşitlikte `observation_id`'si küçük olan silinir. Silinen her kayıt sayaca yazılır.
- Şaşırtıcılık, hesaplandığı andaki model sürümüyle birlikte saklanır ve sonradan yeniden hesaplanmaz.
- Birleşen kavramın eski kimliği ve ilk olay kayıtları arşiv kaydı olarak korunur ve eski kimlik üzerinden erişilebilir kalır.

---

## 12. Değişmezler

Her değişmez, simülasyonda otomatik bir sınamaya karşılık gelir.

| No | Değişmez | Nasıl sınanır |
|---|---|---|
| INV-1 | Kimlik bir kez verilir, anlam taşımaz ve yeniden kullanılmaz; `MERGED_INTO` ve emekli kayıtları çözümlenebilir | Bütün kimlik atamalarının günlüğü taranır |
| INV-2 | Tanıma grafı (özelleşme ve dizin bağlantıları) yönlü döngüsüzdür | Her graf sürümünde döngü araması |
| INV-3 | Her etkin kavrama `ENTRY`'den tanıma grafı üzerinden en az bir yol vardır | Her graf sürümünde erişilebilirlik taraması |
| INV-4 | Hiçbir düğümün yönlendirme tablosu `index_capacity`'yi aşmaz | Her graf sürümünde tablo boyları |
| INV-5 | Her anlık görüntüde `U_u(x) ≥ max E(c, x)` (u'nun alt ağındaki bütün c için) | Rastgele gözlemlerle özellik sınaması |
| INV-6 | Kanıt yoldan bağımsızdır; bir sorgu tek anlık görüntüde çalışır | Aynı kavrama farklı yollardan gelen sorguların karşılaştırılması |
| INV-7 | Her karşılaşmanın tek bir kanonik sahibi vardır; `aggregate(A)`, A ile benzersiz torunlarının `exclusive` toplamına eşittir | İstatistiklerin sahiplik kayıtlarından yeniden hesaplanması; çok ebeveynli örneklerle |
| INV-8 | Alınan her isteğe tam bir yanıt verilir ve her sorgu sonlanır | İstek ve yanıt sayılarının eşleşmesi |
| INV-9 | Kesin rejimde budanan dal, en iyi adaya `s_min`'den yakın bir kavram içermez; `NO_MATCH` yalnızca sınırla gösterilince verilir | Tam aramayla karşılaştırma |
| INV-10 | `CANDIDATE` üretim grafını ve tanıma cevabını etkilemez; kazancı yalnızca kendisinden sonra gelen karşılaşmalarda ölçülür | Adaylı ve adaysız koşuların cevap eşitliği |
| INV-11 | Yeniden oynatma hiçbir sayacı ya da istatistiği artırmaz | Oynatma öncesi ve sonrası karşılaştırma |
| INV-12 | Yapısal değişiklik atomiktir; INV-1 ile INV-7 doğrulanmadan yeni graf sürümü yayımlanmaz | Her yayından önce denetim |
| INV-13 | Hiçbir düğüm sınırlı yerel tablosu dışında bir kavram dizini tutmaz; toplayıcı yalnızca kendi sorgusunun durumunu tutar | Düğüm durumlarının boyut denetimi |
| INV-14 | `INDEX` düğümü cevap olarak dönmez; dizin bağlantısı özelleşme sayılmaz | Sonuç ve bağlantı tiplerinin denetimi |
| INV-15 | Saklanan her sayının tanımlı bir sayılan olayı ve okuyan kuralı vardır | Veri modeli gözden geçirmesi |

---

## 13. Parametreler

Bütün parametreler Bölüm 15.5'teki disiplinle ayarlanır ve sınamadan önce dondurulur.

| Parametre | Görevi |
|---|---|
| `κ` | Doğum önselinin sözde-sayaç ağırlığı |
| Beta önseli (`α`, `β`) | Bağlantı sayaçlarının yorumu |
| `T_tanı` | Tanıma eşiği |
| `s_min` | Ayrışma payı: yakın rakiplerin korunması |
| `δ_iniş` | Raporlanan özgüllük düzeyi |
| `δ_ayır` | Yeni kavramsal ayrımın kabul eşiği |
| `δ_birleş_görünüm`, `δ_birleş_bağlam` | Birleştirme eşikleri (iki kanal) |
| `n_aday` | Aday önermek için asgari karşılaşma |
| `n_min` | Yapısal karar için asgari sınama karşılaşması |
| Deneme penceresi | Adayın sınanacağı en çok karşılaşma |
| Bekleme süresi | Ters yapısal işlemin yasak olduğu süre |
| Pekiştirme tetiği | Pekiştirmeyi başlatan yeni karşılaşma sayısı |
| `TTL` | Sorgu derinliği |
| `query_budget` | Sorgu başına en çok düğüm ziyareti ve yineleme üst sınırı |
| `index_capacity` | Yönlendirme tablosu üst sınırı |
| Kısayol kotası | `ENTRY` tablosundaki kısayol sayısı |
| `reservoir_quota` | Düğüm başına etkin örnek |
| Çözülmemiş kotası ve süre aşımı | Düğüm başına çözülmemiş kayıt sınırı |
| Aday kotası | Aynı anda sınanan aday sayısı |
| `episode_capacity`, `first_encounters_reserved` | Kavram başına olay yuvası; içinden ilk karşılaşmalara ayrılan kalıcı yuvalar |

Lift'in güven düzeyi parametre değildir: tek taraflı %95'tir (`z = 1.645`).

---

## 14. Onay kaydı ve bekleyen netleştirmeler

### Onaylananlar (0.1.0)

Aşağıdaki altı ayrıntı rc1'de öneri olarak yazıldı, incelemeyle rc2'de revize edildi ve belge sahibince 15 Kasım 2026'da onaylandı. Hükümlerin kendisi ilgili bölümlerdedir; bu bölüm yalnızca kayıttır.

| Madde | İnceleme sonucu | Hükmün yeri |
|---|---|---|
| 14.1 `S_best`'in dağıtımı ve kontrol mesajlarının yolu | Koşullu kabul; koşullar işlendi | 6.1, 6.3, 7.3, 7.4 |
| 14.2 `reported_concept` için deterministik sıralama | Kabul | 7.5 |
| 14.3 Kanonik sahip ve tek sayım | Revizyon gerekli; yeniden yazıldı | 8.1, 8.2 |
| 14.4 Lift'in yaklaşık alt güven sınırı | Koşullu kabul; son terim düzeltildi | 11.2 |
| 14.5 Olay belleğinin eleme politikası | Kabul | 11.3 |
| 14.6 Çağrışım sayaçlarının kapsamı ve iki sorgu modu | Koşullu kabul; modlar tanımlandı | 8.3, 11.2 |

14.1, Q12 ve Q24'teki "adaylar her düğümde birleştirilerek yukarı toplanır" ifadesinin yerini almıştır: birleştirme toplayıcıda yapılır, taşıma yine yürütme yolundandır. O kararların özü korunur: sorguyu başlatan toplar, her düğüm bir kez hesaplar, adaylar kimlikle tekilleştirilir, yürütme yolu kaydedilir.

### Onaylananlar (22 Kasım 2026; 0.2.0'a girecek)

Aşağıdaki altı madde `NRA_Iyilestirme_Onerisi.md` paketinden gelir. Belge sahibi paketin tamamını 22 Kasım 2026'da onayladı ("hepsini onaylıyorum eksiksiz uygula ve finalde test et") ve hükümlerin bu taslağa yazılmasını istedi. Kod işlendi: her madde `Config.ext` içindeki bir bayrakla açılır; bayraklar kapalıyken davranış 0.1.0 ile birebir aynıdır (0.1.0'ın 95 testi değişmeden geçer). Ölçümler ve kabul ölçütleri paketin 8. bölümündedir.

Hüküm olanlar yalnızca 14.13, 14.14 ve 14.15'tir. 14.16 uygulama seçimlerini, 14.17 kabul edilmeyen deney kollarını, 14.18 bir güvence kaydını yazar.

| Madde | Konu | Tür | Taşınacağı yer | Kodda bayrak |
|---|---|---|---|---|
| 14.13 | "Aynı şey" işareti | Kapsam değişikliği | 1.4, 2.2, 8.1, 8.2, 9.2, 9.3 | `links` |
| 14.14 | Geçici kavram | Hüküm eklemesi | 7.5, 9.2 | `provisional` |
| 14.15 | Aday süre aşımı ve orantılı kota | Hüküm eklemesi | 9.1, 9.2, 13 | `cand_global_timeout`, `cand_quota_dynamic` |
| 14.16 | Havuz kotası, kümeleme yöntemi, arka plan önselinin gücü | Uygulama seçimi | 17 | `entry_pool_quota`, `cluster_method`, `cluster_k_dynamic`; `bg_*` |
| 14.17 | Kabul edilmeyen deney kolları | Kayıt | 16.2 | `exemplar`, `dim_weights`, `bg_fixed` |
| 14.18 | Tanımanın ikinci aşaması ve güvencenin sınırı | Kayıt | 7.7 | — |

14.13, karşılaşma kaydına alan eklediği ve kanonik sahip kuralını değiştirdiği için Bölüm 20'ye göre 0.2 sürümüdür.

#### 14.13 "Aynı şey" işareti

Kaynak: paket P2 (Q45).

- Karşılaşma kaydı (2.2) isteğe bağlı bir `same_as` alanı taşıyabilir. Alan bir işarettir: aynı işareti taşıyan karşılaşmaların aynı şeye ait olduğunu bildirir. İşaret dil değildir; sistem onun içeriğini yorumlamaz, yalnızca eşit olup olmadığına bakar. 1.1'deki "başlangıçta dil ve nesne bilgisi bulunmayan sistem" ilkesi bu yüzden korunur: işaret verilmezse davranış 0.1.0'dır.
- İşaret tanımada kullanılmaz. Sorgu yine içerikle yönlenir; işaret yalnızca öğrenmede okunur.
- **Bağlı işaret.** Bir işaret en çok bir etkin kavrama bağlıdır; bir kavram en çok bir işaret taşır. İşareti bir kavrama bağlı olan karşılaşmanın kanonik sahibi (8.2) o kavramdır; tanımanın sonucu ne olursa olsun karşılaşma güçlü bölgedeymiş gibi işlenir: `exclusive_stats` o kavramda, `aggregate_stats` o kavramda ve bütün atalarında birer kez güncellenir. Tek sayım kuralı değişmez.
- **Bağlanma.** Bağlı olmayan bir işaret üç yoldan bağlanır: (a) işaretli karşılaşma güçlü bölgede, başka işareti olmayan bir kavrama düşerse işaret ona bağlanır; (b) işaretli bir aday etkinleşince işaret doğan kavrama bağlanır; (c) kullanıcı var olan bir kavrama işareti doğrudan verir.
- **Bağlı olmayan işaretli karşılaşma.** (a) sağlanmıyorsa karşılaşma, tanıma sonucundan bağımsız olarak açıklanamayan bölgeye yazılır ve işaretiyle birlikte `ENTRY` havuzuna girer.
- **Havuzda ve adayda.** Aynı işareti taşıyan havuz kayıtları kümelemeye sokulmadan tek küme sayılır. Bu kümeden doğan aday işareti taşır. İşaretli aday, işareti eşleşen açıklanamayan karşılaşmaları üye alır; başka işaret taşıyan karşılaşmayı üye almaz. İşaretli havuz kaydı havuz tazelemesinde düşürülmez.
- **Doğum.** İşaretli aday `n_aday` üyeye ulaştığında bir sonraki pekiştirmede etkinleşir. İleriye dönük gölge sınama (9.1) ve iki sahne koşulu aranmaz; eşitliği kullanıcı bildirmiştir. İşaretli küme ve aday, aday kotasına takılmaz.
- **Birleştirme.** Kullanıcı bir işareti, o işaret başka bir kavrama bağlıyken ikinci bir kavrama verirse iki kavram birleştirilir (9.3'ün uygulama kuralıyla; ata-torun ilişkisi varsa birleştirilmez ve işaret yeni kavrama geçer). Deneme süresi aranmaz.
- İşareti sonradan bir kavrama bağlanan havuz kayıtları bir sonraki pekiştirmede o kavrama taşınır (sahiplik taşıması, 8.2; ikinci kez sayılmaz).
- Deney raporlarında işaretli ve işaretsiz akışların sonuçları ayrı verilir. İşaretli sonuç "etiketsiz öğrenme" başarısı olarak sunulmaz.

Koda etkisi: `EncounterRecord.same_as`, `State.links`, `learning.learn` içinde zorlanmış sahiplik, `candidates` içinde işaretli küme ve üye alma, `System.bind_link`, `System.sweep_linked_pool`.

Ölçüm: final sınamada (48 nesne, altışar görünüm) işaretli öğretimde nesne başına tek kavram oranı 1,00, doğruluk 0,333 → 0,875.

#### 14.14 Geçici kavram

Kaynak: paket P3 (Q46).

- Deneme süresindeki bir aday (9.2), en az `n_geçici` üyesi varsa tanımada "geçici kavram" olarak bildirilebilir. Geçici kavram tanıma grafına girmez, yönlendirme tablosunda kaydı olmaz ve hiçbir kavramın ebeveyni ya da çocuğu olamaz.
- Bildirim yalnızca sorgu durumu `NO_MATCH` olduğunda yapılır. Adayın modelinin kanıtı (5.2'deki formülle, adayın kendi önseli ve istatistiğiyle) `T_tanı`'yı geçiyorsa çıktıya `provisional_concept` ve `provisional_evidence` yazılır; birden çok aday geçiyorsa kanıtı en yüksek olan seçilir.
- `reported_concept` ve `canonical_owner` bu durumda da boştur; karşılaşma hiçbir kavrama sayılmaz ve 0.1.0'daki gibi açıklanamayan bölgede işlenir. Bu, bekleyen 14.11 önerisiyle uyumludur.
- **Küçük kümeden doğan aday.** Aday üretiminde küme büyüklüğü alt sınırı `n_aday` yerine `n_geçici`, sahne alt sınırı iki yerine bir olabilir. Böyle doğan aday, etkinleşmeden önce 0.1.0'ın doğum koşulunu üyeleriyle sağlamalıdır: en az `n_aday` üye ve en az iki sahne. Gölge sınama koşulu (`N ≥ n_min`, kazanç > `δ_ayır`) aynen geçerlidir.
- **Üye alma.** Aday `ENTRY`'de bekliyorsa, gölge değerlendirmede adaya atanan açıklanamayan karşılaşmalar adayın üyeleri arasına girer ve etkinleşmede kavrama taşınır. Bir karşılaşma en çok bir adayın üyesi olur.
- Aday emekli olursa geçici kavram ortadan kalkar; üyeleri havuzda kalır, kimliği yeniden kullanılmaz.
- Etkinleşen aday aynı kimlikle kavram olur; geçici bildirimde verilen kimlik değişmez.

Yeni parametre: `n_geçici` (13; kodda `provisional_min_members`, geliştirme değeri 3).

Koda etkisi: `extensions.post` içinde geçici bildirim, `candidates._ready`, `Candidate.observe` içinde üye alma, çıktıda iki alan.

Ölçüm: telefon dizisinde ilk tanıma 0.1.0'da hiç, bu maddeyle 5. öğretimden önce.

#### 14.15 Aday süre aşımı ve orantılı kota

Kaynak: paket P4 (Q47).

- **Küresel süre aşımı.** Bir aday, oluşturulmasından sonra `aday_süre_aşımı` karşılaşma geçtiği halde etkinleşmemişse emekli edilir. 0.1.0'da adayın süresi yalnızca kendi gölge denemeleriyle sayılıyordu; seyrek gözlenen bir aday yuvasını süresiz tutabiliyordu.
- **Orantılı kota.** Aynı anda sınanan aday sayısının üst sınırı sabit `candidate_quota` yerine `min(aday_kota_tavanı, candidate_quota + ⌊|havuz| / k⌋)` olur; `|havuz|` `ENTRY`'nin açıklanamayan havuzundaki kayıt sayısı, `k` aday üretimindeki küme büyüklüğü alt sınırıdır. `ENTRY`'de aynı anda bekleyebilecek aday sayısı bu kotanın yarısına kadar çıkar; kavram ev sahiplerinde sınır değişmez.
- Bellek sözleşmesi (10.2) korunur: kota üstten sınırlıdır ve süre aşımıyla emekli edilen her aday karar günlüğüne yazılır.

Yeni parametreler: `aday_süre_aşımı` (kodda `cand_global_timeout`) ve `aday_kota_tavanı` (`cand_quota_max`, geliştirme değeri 64).

Koda etkisi: `candidates.decide_candidates`, `extensions.candidate_quota`, `extensions.host_cap`.

Ölçüm (yalnızca geliştirme tohumları; sınama tohumlarıyla doğrulanmadı): 100 kategoride doğruluk 0,454 → 0,518 ve 0,406 → 0,480; 1.000 kategoride (tohum 1000) açıklanamayan karşılaşma oranı 0,613 → 0,057, kavram 94 → 259, doğruluk 0,055 → 0,178. Koşu süresi 1.000 kategoride yaklaşık altı katına çıktı.

#### 14.16 Uygulama seçimleri

Aşağıdakiler hüküm değildir (Bölüm 17).

- **`ENTRY` havuzunun kotası.** Düğüm başına etkin örnek kotasından ayrı seçilebilir (kodda `entry_pool_quota`; kamera düzeneğinde 512).
- **Kümeleme yöntemi ve küme sayısı.** `ENTRY` havuzu için sert EM (0.1.0) ya da ortalama bağlantılı toplaşmalı kümeleme (`cluster_method = "agglo"`; küme sayısı siluetle seçilir). Küme sayısının üst sınırı havuz büyüklüğüyle büyüyebilir (`cluster_k_dynamic`). Geliştirme ölçümünde toplaşmalı kümeleme görüntü verisinde biraz iyi, sentetik dünyada sert EM'den kötü çıktı; genel bir tercih yazılmaz.
- **Arka plan önselinin gücü.** Paketin P6 maddesi "sabit arka plan önseli" olarak onaylandı. Tam sabit biçim çok nesneli sınavda öğretilmemiş nesnelerin hepsini tanıdık saydı ve hüküm olarak alınmadı (14.17). Yerine `BACKGROUND`'un taban önselinin sözde-gözlem ağırlığı büyütüldü (kamera düzeneğinde konum için 50, yayılım için 100 sözde-gözlem; referans, kalibrasyon evreninin birim ölçeğidir). Önsel öğrenmeye devam eder. Bu değerler 0.1.0'da da uygulama seçimiydi.

#### 14.17 Kabul edilmeyen deney kolları

Aşağıdaki kollar onaylandı, uygulandı ve önceden yazılan ölçütle sınandı; ölçütü geçmedi. Kodda bayrakla durur, hüküm değildir ve hiçbir düzenekte açık değildir.

| Kol | Bayrak | Ölçüt | Sonuç |
|---|---|---|---|
| Kavram içi örnek kanıtı (P1) | `exemplar`, `ex_veto` | Telefon dizisinde 20/24 ve ayrı sorgu; yeni nesnede yanlış tanıma 0.1.0'ı aşmaz | Tek başına sorguyu tanımadı; işaretsiz akışta yanlış tanımayı artırdı (0,944 → 0,972), doğruluğu düşürdü (0,281 → 0,245) |
| Kavram başına boyut ağırlığı (P5a) | `dim_weights` | İşaretli doğruluk en az 0,10 artar | 0,875 → 0,865. İşaretsiz akışta 0,281 → 0,385; ayrıca incelenmeye değer |
| Daha geniş girdi (P5b) | — (algılayıcı tarafı) | Aynı ölçüt | 128 boyutta 0,885 → 0,932, 256 boyutta 0,906 (geliştirme); telefon sorgusu kayboldu |
| Tam sabit arka plan referansı (P6) | `bg_fixed` | Yeni nesnede yanlış tanıma 0,583'ü aşmaz | 0,97–1,00 |

#### 14.18 Tanımanın ikinci aşaması ve güvencenin sınırı

- 14.14'teki geçici bildirim ve 14.17'deki iki kol (örnek kanıtı, boyut ağırlığı) mesajlaşan sorgu bittikten sonra çalışır. Zarf ve üst sınır güvencesi (7.2) bu aşamayı kapsamaz.
- 7.7'deki "kesin rejimde tam aramayla aynı en iyi aday" güvencesi yalnızca sorgunun kendisi için, yani `best_evidence_concept`, `reported_concept`, `rivals` ve durum için geçerlidir. `provisional_concept` bu güvencenin dışındadır.
- Geçici bildirim adaylara doğrudan bakar; maliyeti aday sayısıyla doğrusaldır ve aday kotasıyla (14.15) sınırlıdır. Bu maliyet mesaj ve atlama sayımına girmez, ayrı bir sayaçla raporlanır.

### Onay bekleyenler (0.2.0)

0.1.0 simülasyonu, şartnamenin beş noktada sustuğunu gösterdi. Aşağıdaki ilk beş madde (14.7–14.11) incelemeye göre yazılmış **önerilerdir**. Altıncı madde (14.12) bir belirsizlik değil, deneyle desteklenen bir protokol değişikliği önerisidir. Belge sahibi onaylayana kadar hiçbiri hüküm değildir; gövdedeki bölümler 0.1.0'daki haliyle yürürlüktedir.

| Madde | Konu | Tür | Taşınacağı yer | Kodda değişen |
|---|---|---|---|---|
| 14.7 | `ALREADY_VISITED` kime döner | Açıklık | 6.2, 6.3, 7.3 | Yok |
| 14.8 | `EVALUATE` ve `CONFIRM`'un yolu | Açıklık | 6.3, 7.5, 8.2 | `CONFIRM` atlama sayımı; `encounter_id` denetimi |
| 14.9 | Sahne-sahiplik günlüğü (Seçenek A) | Kapsam değişikliği | 1.4, 3.3, 10, 12 | Yeni depo; yeni değişmez |
| 14.10 | Sahiplik taşınınca sayaçlar | Kapsam değişikliği; 14.9'a bağlı | 8.2, 8.3, 9.2, 9.3 | Sahne ve çağrışım sayaçlarının taşınması |
| 14.11 | `NO_MATCH` durumunda en iyi aday | Açıklık | 7.5, 7.6, 7.7 | Bir çıktı alanı |
| 14.12 | Arama sırası ve zarf gösterimi | Hüküm değişikliği (7.3) | 6.5, 7.3, 7.4, 13, 15.2 | Üretimdeki arama sırası; zarf alınırsa onunla birlikte yayım politikası ve yük kodlaması; deneyler yeniden koşulur |

14.9 ve 14.10, kapsam tablosundaki "Toplam bellek kavram sayısıyla büyür" satırını ve Bölüm 10'u değiştirdiği, ayrıca yeni bir değişmez eklediği için Bölüm 20'ye göre 0.2 sürümüdür. 14.12 de bir hükmü (7.3) değiştirdiği için 0.2 sürümüdür. Yalnızca 14.7, 14.8 ve 14.11 onaylanırsa sürüm 0.1.1 olur.

#### 14.7 `ALREADY_VISITED` kime döner

- `ALREADY_VISITED`, aynı sorguyu ikinci kez gönderen düğüme, isteğin geldiği bağlantıdan döner; ilk isteği gönderen `execution_parent`'a değil. Bir atlamadır.
- İkinci isteği gönderen düğüm bu yanıtı yürütme yolundan toplayıcıya bildirir; bu röle maliyete sayılır. Toplayıcı bir düzeyi, o düzeydeki bütün isteklerin yanıtını öğrenince kapatır.
- Yanıt yalnızca düğümün özetini taşır: kimlik, kanıt, anlamsal ebeveynler. Alt ağ yeniden dolaşılmaz; alt ağın adayları ilk yürütme yolundan toplayıcıya zaten bildirilmiştir.
- `ALREADY_VISITED`, isteği gönderen bağlantının anlamsal olarak geçersiz olduğunu söylemez. `semantic_parents` değişmez; `execution_parent` yalnızca o sorgunun yürütme ağacına aittir.
- Toplayıcı adayları kimlikle tekilleştirdiği için aynı düğümü ikinci kez açtırmayabilir; o durumda `ALREADY_VISITED` hiç oluşmaz. Bu bir ihlal değildir.
- Başlığa `sender_id` eklenir: mesajı fiilen gönderen düğüm. `source_id` toplayıcı olarak kalır. Yanıtı isteğe `branch_id` bağlar; ayrı bir `request_id` açılmaz.

İncelemeden ayrılan nokta: yok. İnceleme toplayıcının yanıtı nasıl öğrendiğini belirtmiyordu; ikinci madde bunu tamamlar.

Koda etkisi: yok. Simülasyon bu davranışı zaten seçmişti; varsayılan ayarda mesaj hiç oluşmuyor.

#### 14.8 `EVALUATE` ve `CONFIRM`'un yolu

- `EVALUATE` ve `CONFIRM` protokolün kontrol mesajlarıdır. Grafa bağlantı eklemezler ve hiçbir bağlantının sayacını değiştirmezler.
- Üç graf ayrıdır:

| Graf | Bağlantılar | Görevi |
|---|---|---|
| Yönlendirme grafı | Dizin ve özelleşme | Hedef kavramların keşfi |
| Anlamsal graf | Yalnızca özelleşme | Kavramın gerçek üst-alt ilişkileri |
| Sorgunun yürütme ağacı | O sorguda kullanılan bağlantılar | Mesaj ve yanıtların taşınması |

- `INDEX` düğümü anlamsal ata değildir ve `EVALUATE` almaz.
- `EVALUATE` arama bittikten sonra çalışır. Toplayıcıdan en iyi adaya yürütme yolundan iner, oradan anlamsal ebeveyn bağlantılarıyla henüz değerlendirilmemiş ataya gider. Yanıt aynı yoldan döner; yanıtın tipi `REPORT`'tur ve çocuk sınırı taşımaz. Her bağlantı bir atlamadır.
- `CONFIRM` karar verildikten sonra toplayıcıdan kanonik sahibe, sahibin o sorguda ulaşıldığı yoldan iner. Sahip karşılaşmayı `exclusive_stats`'ına ve `aggregate_stats`'ına ekler, sonra mesajı anlamsal ebeveynlerine iletir. Her ata karşılaşmayı `aggregate_stats`'ına bir kez ekler ve kendi ebeveynlerine iletir. Her bağlantı bir atlamadır.
- Aynı `encounter_id` bir düğümde ikinci kez uygulanmaz. Çok ebeveynli grafta iki yoldan gelen aynı `CONFIRM`'un ikincisi yok sayılır.
- `CONFIRM` dış dünyadan gelen doğrulama değildir; sistemin kendi tanıma kararını öğrenme için kesinleştirir. Kısmi arama yeni kavram öğrenimi başlatmaz (8.1).
- Sonuç kaydına (7.5) `decision` alanı eklenir: `STRONG`, `UNCERTAIN`, `UNEXPLAINED` ya da `UNRESOLVED` (kısmi arama ve kanıt eşiğin altında). Değerler 8.1'deki bölgelerdir.

İncelemeden ayrılan iki nokta:

1. İnceleme, ataların `CONFIRM` almasının gerekmediğini ve istatistiklerin sahiplikten türetilebileceğini söylüyor. Ataların öngörü dağılımı `aggregate_stats`'a bağlıdır (5.1) ve güncelleme aynı sürümde görünür olmalıdır (8.4); bu yüzden güncelleme atalara ulaşmak zorundadır. Öneri bunu tek mesajın sahipten yukarı bir kez yayılması olarak yazar. Sahiplikten türetme bir değişmez olarak korunur: `aggregate`, her an benzersiz torunların `exclusive` toplamına eşittir (INV-7).
2. İnceleme akışta bir "CANDIDATE" adımı ve `EVALUATION_RESULT` mesajı kullanıyor. `CANDIDATE` şartnamede bir düğüm türüdür (3.1); düğümden toplayıcıya giden mesaj `REPORT` olarak kalır. `EVALUATION_RESULT` ayrı bir mesaj değildir; içeriği 7.5'teki sonuç kaydıdır.

Koda etkisi: tanıma ve öğrenme davranışı değişmez. `CONFIRM` atlama sayımı değişir: simülasyon şimdi toplayıcıdan her ataya ayrı mesaj sayıyor, bu bir üst sınırdır. Tekrar denetimi `observation_id` yerine `encounter_id` ile yapılır.

#### 14.9 Sahne-sahiplik günlüğü

**Karar belge sahibinindir.** İki seçenek var:

| Seçenek | İçerik | Sonuç |
|---|---|---|
| A | Karşılaşma, sahne ve kanonik sahip kaydı kalıcı olarak tutulur | Sayaçlar her graf sürümünde kesin; kalıcı depo karşılaşma sayısıyla büyür |
| B | Bütün depolama sınırlı kalır; sayaçlar sahne kapanışındaki sahipliği sayar | Bellek sözleşmesi değişmez; sahiplik taşındıkça sayaçlar şimdiki sahiplikten uzaklaşır |

İnceleme A'yı öneriyor. Aşağıdaki ölçüm de A'yı destekliyor.

**Ölçüm.** Simülasyonun şimdiki davranışı B'ye karşılık gelir: sayaçlar sahne kapanışında sayılır ve sahiplik taşınınca düzeltilmez. Dört geliştirme dünyasında (tohum 1000–1003, 100 kategori, 10.000 karşılaşma, yaklaşık 2.220 sahne) şimdiki kanonik sahipliğe göre kesin değerlerle karşılaştırıldı:

| Sayaç | Kesin değerle aynı olan | Ağırlıklı göreli sapma | Not |
|---|---|---|---|
| `scene_count` | Kavramların %0–2'si | %29–34 | Ev sahibi kavramlarda fazla, yeni doğanlarda eksik |
| `aggregate_scene_count` | %0 | %11–12 | Her kavramda eksik sayım; yalnızca 0–2 kavram "yaklaşık" işaretli |
| Çağrışım `n_AB` | Bağlantıların %17–25'i | %38–48 | Birlikte görülen çiftlerin %26–33'ünün bağlantısı yok |

- Sapmanın kaynağı: karşılaşmaların %23–26'sının sahipliği, sahnesi kapandıktan sonra taşınıyor. Çoğu, yeni doğan kavrama geçen aday üyeleridir.
- Hatırlama sıralamasına etkisi: en çok sahneli on kavramda, `DIRECT` modunun ilk beş çağrışımından ortalama biri değişiyor.
- Tanıma ve öğrenme ölçümleri bu sayaçları okumaz; rapordaki arama sonuçları etkilenmez.

**Öneri (A):**

```text
ScenesOwned(v)            : kanonik sahibi v olan en az bir karşılaşmanın bulunduğu sahneler (şimdiki sahipliğe göre)
scene_count(c)            = | ScenesOwned(c) |
aggregate_scene_count(c)  = | ∪_{v ∈ Torunlar(c) ∪ {c}} ScenesOwned(v) |
n_AB (DIRECT)             = | ScenesOwned(A) ∩ ScenesOwned(B) |
```

- Bu sayılar çocukların sayaçlarının toplamı değildir. Tekil ve ikili sayaçlardan da türetilemez: üç ve daha çok alt kavramın birleşimindeki benzersiz sahne sayısı onlardan belirlenemez.
- Beşinci bellek parçası eklenir: **sahne-sahiplik günlüğü.** Her onaylı karşılaşma için `encounter_id`, `scene_id` ve kanonik sahibi tutar. Özellik vektörü ya da görüntü tutmaz. Sahibi olmayan karşılaşma sahipsiz kayıtla durur ve sonradan bir kavrama taşınabilir.
- Bellek sözleşmesi iki bütçeye ayrılır:

| Kaynak | Büyüme |
|---|---|
| Kavram istatistikleri, etkin örnek, korunan depo, olay belleği | Kavram sayısıyla doğrusal (değişmedi) |
| Sahne-sahiplik günlüğü | Karşılaşma sayısıyla doğrusal |

- Günlüğü yalnızca üç işlem okur: sahiplik taşıma (14.10), yapısal değişiklikten sonra sayaçların yeniden türetilmesi ve değişmez denetimi. Tanıma ve yönlendirme günlüğü okumaz. Hatırlama düğümlerdeki sayaçları okur.
- Yapısal değişiklikten (doğum, birleştirme, terfi, çok ebeveynli bağlantı değişikliği) sonra etkilenen düğümlerin `scene_count`, `aggregate_scene_count` ve çağrışım sayaçları günlükten kesin olarak yeniden türetilir. Alt ağ, o sürümdeki özelleşme bağlantıları izlenerek bulunur; her torun bir kez sayılır.
- Kavramların geçişli kapanışı saklanmaz ve kimliği konuma çeviren merkezi bir tablo kurulmaz (ilke 2, INV-13). Günlüğün fiziksel yeri (tek depo ya da sahiplere dağıtılmış kayıtlar) uygulama seçimidir.
- Yeni değişmez **INV-16:** her graf sürümünde `scene_count`, `aggregate_scene_count` ve çağrışım sayaçları, günlükten yeniden hesaplanan değerlerle aynıdır. Sınama: sayaçların günlükten yeniden kurulması.
- `SUBTREE` modunda `n_AB`'nin hatırlama anındaki tekilleştirme mekanizması uygulama seçimi olarak kalır (11.2); yaklaşıksa işaretlenir.

**B seçilirse:** 8.3'teki sayaçlar sahne kapanışındaki sahipliği sayar ve sonradan düzeltilmez. 11.2'deki üyelik tanımı "sahne kapanışındaki sahiplik" olarak okunur. Hatırlama yanıtı, sahipliği sonradan taşınan karşılaşmaların oranını raporlar. 14.10 uygulanmaz.

İncelemeden ayrılan nokta: inceleme, kavramların geçişli kapanışını (`CONCEPT_CLOSURE`) ve karşılaşma atamalarını model içinde tablo olarak gösteriyor. Saklanan bir kapanış tablosu merkezi bir kavram dizinidir; ilke 2 ve INV-13 ile çelişir. Öneri kapanışı saklamaz, bağlantılardan türetir; günlüğü de okuyan işlemlerle sınırlar.

Koda etkisi: yeni depo ve INV-16 sınaması. Simülasyondaki sahne özeti (`SceneSketch`) yalnızca `SUBTREE` hatırlamasında kalır.

#### 14.10 Sahiplik taşınınca sayaçlar

14.9'da A onaylanırsa geçerlidir.

- Sahiplik taşıma atomiktir. Sahiplik kaydı, kavram istatistikleri, sahne üyelikleri ve çağrışım sayaçları aynı graf sürümünde birlikte değişir. Adımlardan biri başarısız olursa eski sürüm yürürlükte kalır (INV-12).

```text
Present(c, s) = 1   c'nin alt ağında s sahnesine ait en az bir sahipli karşılaşma varsa
              = 0   aksi halde

Δn_c = Present_sonra(c, s) − Present_önce(c, s)        yalnızca −1, 0 ya da +1
```

- Etkilenen düğümler, eski ve yeni sahibin kendileri ile anlamsal atalarının birleşimidir. `aggregate_scene_count` bu düğümlerde `Δn_c` kadar değişir.
- `scene_count`, sahibin o sahnedeki son karşılaşması gidince bir azalır, ilk karşılaşması gelince bir artar. Aynı sahnede başka karşılaşması duran sahip için değişmez.
- Çağrışım sayaçları için sahnenin benzersiz sahip kümesi yeniden değerlendirilir; yalnızca küme değişirse çiftler güncellenir. Eski sahip sahneden çıktıysa sahnedeki diğer sahiplerle çift sayaçları bir azalır. Yeni sahip sahneye ilk kez girdiyse bir artar. Sahnede zaten bulunan sahip için ikinci artış yapılmaz.
- Yalnızca özelleşme bağlantıları değişip sahipler değişmiyorsa doğrudan sahiplik çağrışımları değişmez; `aggregate_scene_count` yeniden türetilir.
- Geçmişe dönük yeniden atama yalnızca özellik vektörü saklı karşılaşmalar için yapılır: aday üyeleri ve çözülmemiş kayıtlar. Vektörü saklanmayan eski karşılaşmalar yeniden sınıflandırılmaz. Günlük sahipliği korur ama kaybolmuş kanıtı yeniden yaratmaz.
- 8.3'teki "sahne kapanışında" kuralı ilk sayımı tanımlar; sonraki taşımalar bu maddeyle yansıtılır.

İncelemeden ayrılan nokta: yok.

Koda etkisi: etkinleşme, çözülme ve birleştirme sahne ve çağrışım sayaçlarını da taşır. Şimdi taşımıyor.

#### 14.11 `NO_MATCH` durumunda en iyi aday

- En yüksek kanıtlı görülen kavram, tanınmış kavram değildir. `NO_MATCH` durumunda `reported_concept` ve `canonical_owner` boştur; karşılaşma hiçbir kavrama sayılmaz.
- `best_evidence_concept` bu durumda da ziyaret edilen kavramlar içinde kanıtı en yüksek olandır ve yalnızca tanısal bilgidir. Hiçbir kavram ziyaret edilmediyse o da boştur.
- Çıktıya `best_evidence_scope` eklenir: `GLOBAL` (durum `COMPLETED`; en iyi aday bütün graf için en iyidir) ya da `VISITED` (diğer durumlar; yalnızca ziyaret edilenler içinde en iyidir).
- `NO_MATCH`, bütün kavramların kanıtının hesaplandığını göstermez; yalnızca hiçbirinin `T_tanı`'yı geçemeyeceğini gösterir. Budanmış bir dalda, ziyaret edilen en iyi adaydan yüksek ama eşiğin altında kanıtlı bir kavram bulunabilir.
- 7.7'deki "tam aramayla aynı en iyi aday" güvencesi durum `COMPLETED` olduğunda geçerlidir. `NO_MATCH` durumunda kesin rejimin güvencesi durumun kendisidir: tam arama da `NO_MATCH` verir.
- Bütçe ya da TTL yüzünden açılamayan ve eşiği geçebilecek bir dal varsa durum `NO_MATCH` değil `PARTIAL_*` olur (7.6). Kısmi arama bilinmeyen nesne sayılmaz ve yeni kavram havuzuna girmez (8.1).

İncelemeden ayrılan nokta: inceleme `best_evidence_score`, `assigned_concept_ids` ve `recognition_success` adlarını kullanıyor. Dondurulmuş çıktıda karşılıkları `evidence_score` ve `canonical_owner`'dır; tanıma başarısı durumdan okunur. Öneri var olan adları korur ve yalnızca `best_evidence_scope` ekler.

Koda etkisi: bir çıktı alanı. Davranış zaten böyledir; saklanan sonuçlarda 100 kavramlık bir grafta 300 sorgunun birinde, `NO_MATCH` altında ziyaret edilen en iyi aday tam aramanınkinden farklıydı.

#### 14.12 Arama çekirdeği: arama sırası ve zarf gösterimi

Bu madde bir belirsizlik değil, deneyle desteklenen bir protokol değişikliği önerisidir. İki parçası vardır; yalnızca ilki hüküm değiştirir.

**Arama sırası (7.3 ve 7.4'ü değiştirir):**

- Toplayıcı açılmamış dalları üst sınıra göre sıralar. Her turda, sınırı `max(T_tanı, S_best − s_min)` değerinin altında olmayan dallardan sınırı en yüksek en çok `b` tanesini açar. Eşitlik deterministik sıralamayla, kimliğe göre çözülür.
- Turun bütün raporları gelince `S_best` güncellenir ve açılan düğümlerin çocuk kayıtları açılmamış dallara eklenir.
- Kalan en yüksek sınır eşiğin altına düşünce arama biter. Budama kuralı (7.4) ve kesin rejimin güvencesi (7.7, INV-9) değişmez.
- `b`, tur başına açılan dal sayısıdır ve Bölüm 13'e parametre olarak eklenir. `b` sınırsızken akış 0.1.0'daki düzey düzey akışla aynıdır; `b = 1` iken katı "en iyi dal önce" aramadır.
- Bütçe dolduğunda eşiğin üstünde açılmamış dal kalırsa durum `PARTIAL_BUDGET`'tir (7.6 değişmez).
- Taşıma ve sayım kuralları (6.3) değişmez. Tur sayısı da raporlanır (15.2).
- 6.5'teki "bir düğüme ilk geliş en büyük kalan TTL'ye sahiptir" cümlesi yalnızca `b` sınırsızken geçerlidir. `b` sonluyken bir düğüme önce daha uzun bir yoldan gelinebilir. TTL yüzünden açılamayan dal olursa durum yine `PARTIAL_TTL`'dir; yanlış cevap verilmez.

**Zarf gösterimi (hüküm değiştirmez):**

- Zarfın gösterimi ve `sup` teriminin hesabı uygulama seçimi olarak kalır (Bölüm 17). 7.2'deki güvenlik koşulu aynıdır.
- Ölçümde kullanılan gösterim: tablo kaydı başına, her sürekli boyut için 128 bölmeli parçalı sabit üst zarf.
- Kayıt başına bellek 512 bayttan 8.448 bayta çıkar (16,5 kat). Kavram başına bellek yine sabittir (10.2).
- **Yayım zamanı.** 7.2 yayımı zarf genişlediğinde zorunlu kılar; daralmanın ne zaman yayımlanacağını belirlemez. Ölçümde kullanılan politika: büyüyen değerler aynı sürümde, küçülen değerler pekiştirme tetiğinde (ölçümde 50 karşılaşmada bir) toplu yayımlanır. Yayımlanan zarf arada gerçek zarftan gevşek kalabilir, ama hiçbir sürümde altına inmez.
- **Yük kodlaması.** 6.3 `PROTOTYPE_UPDATE`'in görevini tanımlar ("yeni zarfı yayımlar"); yükün kodlamasını belirlemez. Ölçümde kullanılan kodlama yalnızca değişen değerleri taşır; alıcının tablosu, kaydın tamamı yollanmış gibi olur.
- **Onaya bağlı okuma.** 7.2'deki "bayat zarfla kesinlik iddia edilmez" cümlesi burada güvenliği bozan bayatlık olarak okunmuştur: geç daraltılan zarf gevşektir ama 7.2'nin zorunlu özelliğini sağlar. Bu okuma kabul edilmezse zarf her değişiklikte yayımlanır; o politika da ölçüldü (Ölçüm 2'nin koşulları).

**Ölçüm 1 — durağan graf.** Ayrı deney kolunda yapıldı. Seçimler (128 bölme, `b = 8`) geliştirme tohumlarında yapılıp donduruldu; sınama daha önce görülmemiş tohumlarda (3000–3004), hazır kurulmuş graflarda. 10.000 kavramda sorgu başına:

| Düzen | Ziyaret | Tur | Büyüme üssü: ziyaret / mesaj / atlama |
|---|---|---|---|
| 0.1.0 (kutu zarfı, düzey düzey) | 640 | 8 | 0,94 / 0,96 / 1,13 |
| Sıkı zarf, düzey düzey | 333 | 8 | 0,88 / 0,89 / 1,03 |
| Sıkı zarf, `b = 8` | 135 | 18 | 0,68 / 0,71 / 0,84 |
| Sıkı zarf, `b = 1` | 131 | 131 | 0,74 / 0,76 / 0,89 |

- Bütün kollarda her sorgu tam aramayla aynı sonucu verdi.
- Sıra tek başına yetmez: kutu zarfıyla `b = 8` ziyareti yalnızca 405'e indirir (üs 0,84).
- Bütçeli rejim: sıkı zarf ve `b = 8` ile 10.000 kavramda Recall@1 0,96, ortalama 87 ziyaretle (bütçe 128). 0.1.0 düzeninde %95'e ancak kesin aramanın maliyetinde ulaşılıyordu.
- Kahin sınırla aynı protokol 15 ziyaretle yetinir. Aradaki fark boyutlar arası gevşekliktir ve bu maddenin kapsamı dışındadır.

**Ölçüm 2 — öğrenme sürerken.** Ayrı deney kolunda yapıldı. Soru: zarfın öğrenme sırasında yeniden yayımlanması, aramada kazanılanı geri alıyor mu?

- Öğrenmeyi 0.1.0 düzeni (kutu zarfı, düzey düzey) yürüttü. Sıkı zarf aynı grafın yanında, üretim durumunu yalnızca okuyan bir gölge olarak tutuldu ve `b = 8` sırasıyla arandı.
- İki düzen:
  - hazır kurulmuş graflar: 1.000 ve 10.000 kavram, 5.000 karşılaşma, hızlı öğrenme açık, yapısal değişiklik kapalı;
  - sistemin sıfırdan öğrendiği graflar: 100 kategori, 10.000 karşılaşma, yapısal değişiklik açık.
- Ölçüt, yayım politikası adayları ve seçim kuralı koşulardan önce yazıldı. Politika ve kodlama geliştirme tohumlarında (1000–1003) seçilip donduruldu; sınama hiç kullanılmamış tohumlarda (4000–4004) yapıldı.
- Ölçüt iki koşuldur:
  - (i) her sürümde güvenlik, her sorguda kesinlik tam;
  - (ii) hazır kurulmuş grafların iki ölçeğinde de karşılaşma başına toplam maliyet (arama + güncelleme) üç ölçüde 0.1.0 düzenininkinden düşük.
- Üç ölçü: atlama, bağlantı baytı (mesaj boyutu × geçtiği bağlantı sayısı) ve mesaj baytı (her mesaj bir kez).

Sonuç: ölçüt karşılandı. Karşılaşma başına toplam; sıkı zarf ve `b = 8` / 0.1.0 düzeni, parantez içinde oran:

| Graf | Atlama | Bağlantı baytı (kB) | Mesaj baytı (kB) |
|---|---|---|---|
| 10.000 kavram, hazır kurulmuş | 707,1 / 5.700,7 (0,12) | 120,8 / 867,2 (0,14) | 66,4 / 344,0 (0,19) |
| 1.000 kavram, hazır kurulmuş | 201,4 / 442,5 (0,46) | 46,1 / 72,4 (0,64) | 32,8 / 39,8 (0,82) |
| 77–99 kavram, sistemin öğrendiği | 26,6 / 29,3 (0,91) | 11,9 / 5,9 (2,0) | 11,1 / 5,0 (2,2) |

- **Güvenlik.** Yayımlanan zarf hiçbir denetimde gerçek zarfın altına inmedi: sistemin öğrendiği graflarda 52.675 sürümün hepsinde (doğum, birleştirme, terfi, `INDEX` kurulması ve bölünmesi dahil), hazır kurulmuş graflarda 100 denetim noktasının hepsinde.
- **Kesinlik.** Ölçülen 99.750 karşılaşmanın hepsinde cevap 0.1.0 düzeninin cevabıyla aynıydı.
- **Tohumlar.** Hazır kurulmuş graflarda sonuç beş tohumun beşinde, üç ölçüde de tuttu.
- **Öğrenme kararı.** Bölge, kanonik sahip ve güncelleme kümesi her karşılaşmada 0.1.0 düzenininkiyle aynıydı; kavramlar ve istatistikler değişmez.
- **Yola bağlı ikincil girdiler.** Arama yolu değiştiği için iki girdi farklılaşabilir: kısayol kullanımı (öğrenilen graflarda karşılaşmaların %2,8'i) ve tanınmayan karşılaşmada ziyaret edilen en iyi aday (%1,2; 14.11). Bunlar `ENTRY`'nin kısayol sayaçlarını ve tanınmayan olayların önceliğini etkiler; cevapları etkilemez.

**Ölçüm 2'nin koşulları:**

- **Kodlama.** Kazanç, güncellemenin yalnızca değişen değerleri taşımasına bağlıdır. Her güncellemede kaydın tamamı yollanırsa 1.000 kavramda toplam, 0.1.0 düzeninin bağlantı baytında 1,47, mesaj baytında 2,33 katıdır; 10.000 kavramda yine düşüktür (0,23 ve 0,43). Fark kodlaması kayıpsız ve sıralı teslimata dayanır (6.1); mesaj kaybı kapsam dışıdır (1.4).
- **Ölçek.** Güncelleme maliyeti ölçekle neredeyse büyümez (karşılaşma başına 14,6 ve 15,9 kB); aramadaki kazanç büyür. Yaklaşık 90 kavramlık öğrenilmiş graflarda toplam bayt 0.1.0 düzeninin yaklaşık 2 katıdır. Başabaş 100 ile 1.000 kavram arasındadır; daha ince ölçülmedi.
- **Bayt modeli.** Değer başına 8 bayt sayan basit bir modeldir; sıkıştırma ve nicemleme yoktur. 1.000 kavramdaki mesaj baytı kazancı (0,82) modele duyarlıdır: sıkı zarfın güncelleme baytı modeldekinin 1,5 katı olsaydı kazanç kalmazdı. 10.000 kavramda aynı sınır 18 kattır.
- **Yayım politikası.** Her değişiklikte yayımlayan politikayla da toplam, ortalamada 0.1.0 düzenininkinden düşüktür. Pay 1.000 kavramda daralır: mesaj baytı oranı 0,94'tür ve beş tohumun dördünde tutar.
- **0.1.0 düzeninin güncellemesi.** Kutu zarfının güncellemesi sıfır sayılsa da sonuç değişmez.

**Ölçütün dışında kalan bedeller:**

- Zarf belleği 16,5 kattır: 10.000 kavramda 10,5 MB yerine 173,6 MB.
- Yerel hesap artar: zarflar birleştirilirken karşılaştırılan değer sayısı 21–22 kattır.
- Tur sayısı 10.000 kavramda 8,1'den 12,7'ye çıkar; 1.000 kavramda değişmez (5,8 ve 5,7).

**Sınırlar:**

- Büyük ölçek yalnızca hazır kurulmuş graflarda ölçüldü. Sistemin kendi öğrendiği graflar 77–99 kavramda kaldı; o ölçekte sıkı zarf bayt olarak daha pahalıdır.
- Öğrenilen graflarda yapısal işlem sayısı küçüktür: beş tohumda 447 doğum, 7 birleştirme, 5 terfi.
- Sıkı zarf öğrenme sırasında yalnızca `b = 8` sırasıyla ölçüldü. `b = 8` sırasının kutu zarfıyla öğrenme sırasındaki toplam maliyeti ölçülmedi.
- 0.1.0 düzeni olduğu gibi ölçüldü; kutu zarfına geç yayım uygulanmadı.
- Hazır kurulmuş graflar gençtir (kavram başına 30 karşılaşma); 5.000 karşılaşmadan uzun akışlar ölçülmedi.
- `INDEX` gruplaması (9.4) kutu zarfının büyümesine göre yapıldı; sıkı zarf aynı yapıyı kullandı. Gruplama sıkı zarfa göre yapılırsa ne olacağı ölçülmedi.
- Üsler 100–10.000 kavram aralığı içindir (15.2).

**Öneri:** bu maddenin dondurulması, zarfın öğrenme sırasında güncellenmesinin ölçülmesine bağlanmıştı. Ölçüm yapıldı ve önceden yazılan ölçütü karşıladı; konan koşul yerine geldi. Madde belge sahibinin kararını bekler. Onay yalnızca arama sırasını hükme bağlar. Zarf gösterimi, yayım zamanı ve yük kodlaması hüküm olmaz; küçük graflarda kutu zarfını korumak hükme aykırı düşmez.

İncelemeden ayrılan nokta: bu madde için inceleme yok; öneri simülasyon ölçümüne dayanır.

Kaynak: simülasyon raporu 9.2.1 (Ölçüm 1) ve 9.2.2 (Ölçüm 2); `results/search_arm/`, `results/envelope_dyn/`. İki ölçüm de ayrı yazılmış betiklerle yeniden denetlendi (`bagimsiz_denetim/`).

Düzeltme kaydı: rapor 9.2.2 önce öğrenilen graflarda birleştirme oluşmadığını yazıyordu; sayım, birleştirmeyi kaydetmeyen bir kayıttan türetilmişti. Bağımsız sayımda beş sınama tohumunda 7 birleştirme bulundu (`bagimsiz_denetim/verify_envdyn_merges.py`) ve rapor 16 Kasım 2026'da düzeltildi. Güvenlik denetimi o sürümleri de kapsar; sonuç değişmedi.

Koda etkisi: üretimdeki arama `b = 8` sırasına geçer. Arama yolu değiştiği için `ENTRY`'nin kısayol sayaçları 0.1.0 düzenindekinden farklılaşabilir. Sıkı zarf da üretime alınırsa geç yayım politikası ve fark kodlaması onunla birlikte gelir ve `INDEX` gruplama ölçütü yeniden seçilir. Deneyler yeniden koşulur. Deney kollarının kodu hazırdır; üretim yolu değişmedi.

---

## 15. Deney protokolü

### 15.1 Birincil hipotez

> NRA, artımlı olarak oluşturulmuş kavram grafında merkezi bir kavram yönlendirme tablosu kullanmadan, tam hiyerarşik aramanın sonucunu koruyarak, sorgu başına ziyaret edilen düğüm ve gönderilen mesaj sayısında sınanan kavram ölçekleri boyunca doğrusal altı büyüme sağlayabilir mi?

Bu, önceden tanımlanmış bir sınama hedefidir; elde edilmiş bir sonuç değildir.

| Rejim | Hedef |
|---|---|
| Kesin arama | Tam aramayla aynı sonuç; daha az ziyaret |
| Bütçeli arama | Tam aramaya göre en az %95 Recall@1; daha düşük işlem maliyeti |

Elle tanımlı özelliklerde doğrusal altı büyüme beklenir. Yüksek boyutlu embedding'lerde üst sınırlar gevşeyebilir ve ziyaret sayısı doğrusala yaklaşabilir; bunu deney gösterir.

### 15.2 Ölçümler

```text
Recall@1   = doğru ilk aday sayısı / değerlendirilen bilinen kavram sorguları   (tam aramaya göre)
V_toplam   = V_kavram + V_dizin                                                 (ayrı ayrı ve toplam raporlanır)
V(N) ≈ a · N^α                                                                  (α: ampirik büyüme üssü)
DCR        = gereksiz oluşturulmuş kavram kimlikleri / toplam yeni kavram oluşturma
```

| Ölçüm | Not |
|---|---|
| Ziyaret, mesaj ve atlama sayıları | Ayrı raporlanır; `REPORT`, `EXPAND`, `EVALUATE`, `CONFIRM`, `PROTOTYPE_UPDATE` ve yinelemeler dahil |
| Ölçekleme | En az üç büyüklük: 100, 1.000, 10.000 kavram. `α < 1` yalnızca sınanan aralık için kanıttır |
| Gerçek kategori doğruluğu | Tam aramaya göre doğruluktan ayrı ölçülür; tam aramanın bulduğu da yanlış olabilir |
| Yanlış yeni kavram (DCR) | Var olan kavrama erişilemedi, gereksiz kimlik açıldı |
| Yanlış mevcut kavram | Gerçekten yeni örüntü, var olan kavrama eklendi |
| Bellek ve kayıp sayacı | Kullanım ve bellek baskısıyla silinen kanıtlar |
| Öğrenme maliyeti | Pekiştirme, dizin kurma ve güncelleme dahil |
| Eski bilginin korunması | Önceden öğrenilmiş kavramlarda bozulma |
| `INDEX` terfi oranı | İkincil ölçüttür; doğru kavram keşfinin ölçüsü değildir |

Gerçek kategori kimlikleri deney düzeneğinde bilinir; NRA'ya verilmez. Deney düzeneği puanlama için eksiksiz bir karşılaşma kaydı tutabilir; bu kayıt modelin dışındadır ve hatırlamaya açık değildir.

NRA yönlendirme maliyetini azaltırken koordinasyon maliyetini aşırı artırmamalıdır; bu yüzden kontrol mesajlarının maliyeti birincil ölçümün parçasıdır.

### 15.3 Karşılaştırma tabanları

| Taban | Karşılaştırdığı şey |
|---|---|
| Tam arama | Aynı prototipler, aynı kanıt formülü, aynı sonuç seçimi; tek fark bütün grafın aranması |
| COBWEB / CLASSIT | Artımlı kavram hiyerarşisi oluşturma |
| HNSW | Graf tabanlı yaklaşık arama maliyeti ve doğruluğu |
| COBWEB/CLASSIT + HNSW | NRA'nın avantajının iki mevcut yöntemi birleştirmekten ibaret olup olmadığı |

Bütün yöntemler aynı girdi verisini, aynı işlem bütçesini ve karşılaştırılabilir bellek sınırlarını kullanır.

### 15.4 Koşullar ve ek deneyler

- Graf yapıları: dengeli, dengesiz, çok köklü, çok ebeveynli.
- Veri dağılımları: kolay ayrışan ve güçlü örtüşen kavramlar.
- Girdi: elle tanımlı özellikler ve embedding.
- Bileşen çıkarma: tipli bağlantılar olmadan, ayrışma payı olmadan, olay belleği olmadan, kısayollar olmadan, `INDEX` olmadan.
- Sonraki ek deneyler: önsel olasılık, yumuşak güncelleme, izleme hatası, tekrar eden birey, mesaj kaybı.

### 15.5 Disiplin

1. Bütün eşikler ve parametreler ayrı bir geliştirme dünyasında ayarlanır: farklı rastgele tohum, farklı kavram envanteri.
2. Parametreler, ölçütler, tabanlar, bütçeler, durma kuralları ve başarısızlık ölçütleri sınamadan önce yazılır ve dondurulur.
3. Sınama bağımsız dünyalarda yapılır.
4. Sonuçlar birden çok tohumla, belirsizlik aralığıyla ve başarısızlıklarla birlikte raporlanır.

---

## 16. Varsayımlar, sınırlar ve kanıtlanmamış iddialar

### 16.1 Kanıtlanmamış iddialar

| Konu | Henüz kanıtlanmayan |
|---|---|
| Olasılıksal kanıt | Tek skorun bütün kavram ve eksik veri koşullarında yeterli olması |
| Hiyerarşik yönlendirme | Her kavrama az sayıda düğüm ziyaret edilerek ulaşılabilmesi |
| Özelleşme bağlantısı | İstatistiksel kapsamanın gerçek anlamsal alt tür ilişkisini ortaya çıkarması |
| Aday kuyruğu (14.15) | Geliştirme tohumlarında görülen kazancın sınama tohumlarında da görülmesi |
| "Aynı şey" işareti (14.13) | Sentetik biçimlerle ölçülen kazancın gerçek kamera görüntüsünde de görülmesi |

Bunların açık bırakılması neyin deneyle kanıtlanması gerektiğini belirler.

### 16.2 Bilinen sınırlar

- **Tek bileşen:** iki farklı görünümü olan bir kavramda erişim başarılı, tanıma başarısız olabilir. Görünümler alt kavram olarak doğana kadar kanıt düşük kalır ve "görünüm" ile "alt tür" karışır. Etkisi raporlanır.
- **Kendini doğrulama:** kendinden emin ama yanlış tanımalar dış geri bildirim olmadan yakalanamaz.
- **Yüksek boyut:** güvenli zarflar bazı dağılımlarda neredeyse bütün kavramların ziyaret edilmesine yol açabilir.
- **Nadir alt kavram:** doğum kazancı ebeveynin bütün karşılaşmaları üzerinden ortalandığı için nadir bir alt kavramın kazancı küçük kalır; `δ_ayır` kalibrasyonu bunu dikkate almalıdır.
- **Ayırt edici bilgi:** görünüm ve bağlamda aynı dağılımı taşıyan iki tür ayrılamaz.
- **Yeniden ebeveynleme:** özelleşme sayacı düşük kalan bağlantı v0.1'de yalnızca raporlanır; onu düzelten bir operatör tanımlı değildir.
- **Belirsiz karşılaşma:** çok ebeveynli grafta sahibin atası olmayan ortak atalar o karşılaşmayı öğrenmez.
- **Genel kavramda çağrışım:** `SUBTREE` modundaki birlikte görülme sayımı yaklaşık bir yöntemle yapılabilir; öyleyse sonuç işaretlenir.
- **Lift sınırı:** yaklaşık bir alt güven sınırıdır; tutuculuğu garanti edilmez.
- **Koordinasyon maliyeti:** sorgu geneli `S_best` için kontrol mesajları gerekir; yönlendirmede kazanılan bu mesajlarla kaybedilebilir.
- **Olay belleği:** eksiksiz geçmiş değildir.
- **Elle tanımlı özellikler:** modele kullanışlı bir kavramsal sözlük verir.
- **İşaretsiz öğrenme (22 Kasım 2026 ölçümü):** işaret verilmeden çok nesne öğretildiğinde 14.13–14.15 kazanç sağlamadı (48 nesnede doğruluk 0,333 → 0,281).
- **Bilinmeyeni reddetme (aynı ölçüm):** öğretilmemiş nesnelerin büyük bölümü var olan bir kavrama tanındı sayıldı (0,86–0,94); 14.13–14.15 bunu düzeltmez.
- **Hatalı işaret:** 14.13'te eşitliği kullanıcı bildirir; yanlış verilen işaret kavramın dağılımını bozar ve sistem bunu kendiliğinden yakalayamaz.

### 16.3 Yenilik hakkında

Yapılı paket, artımlı graf, hiyerarşik kavram oluşturma, sınırla budama ve öğrenilmiş yönlendirme ayrı ayrı yeni değildir. Araştırmaya değer olası katkı, dağıtık mesaj yönlendirme, öğrenilen kavram hiyerarşisi, çağrışımsal bellek ve yapısal değişimin birlikte çalışmasıdır. Bunun mevcut yaklaşımlara göre ölçülebilir bir avantaj ya da farklı bir yetenek sağladığı deneyle gösterilmelidir.

---

## 17. Uygulama seçimleri

Aşağıdakiler sözleşme hükmü değildir. Geliştirme dünyasında seçilir ve sınamadan önce dondurulur.

- Havuzun kümelenme yöntemi.
- Zarfın parametre gösterimi ve `sup` teriminin hesabı.
- `INDEX` gruplama sezgiseli.
- Bütçeli modda dalların sıralanması.
- Gölgedeki karışım modelinin güncelleme kuralı (örneğin sorumluluğu yüksek bileşene sert atama).
- Bağlam kanalının model ailesi.
- Kısayolların seçimi ve elenmesi.
- Aynı kenarda aynı düzeye ait kontrol mesajlarının tek mesajda birleştirilmesi.
- `SUBTREE` modunda sahne tekilleştirmesinin mekanizması (sahne kimlik kümeleri ya da birleştirilebilir bir özet).
- Karşılaşmanın tek vektöre özetlenmesi (algılayıcı tarafı).
- Sentetik dünyanın üreteci.
- `ENTRY` havuzunun kotası ve kümelemede küme sayısının üst sınırı (14.16).
- `BACKGROUND`'un taban önselinin sözde-gözlem ağırlığı (14.16).

---

## 18. Önceki çalışmalar

Karşılaştırma tabanları ve yöntemlerin kaynakları. "Doğrulandı" işaretli künyeler bu çalışma sırasında çevrimiçi kontrol edilmiştir; diğerleri başka bir belgeye alınmadan önce kontrol edilmelidir.

| Konu | Kaynak | Durum |
|---|---|---|
| OSPF | J. Moy, *OSPF Version 2*, RFC 2328 (1998) | Doğrulandı |
| Sinaptik plastisite | Magee & Grienberger, *Annu. Rev. Neurosci.* 43:95–117 (2020) | Doğrulandı |
| Hipokampal indeksleme | Teyler & DiScenna, *Behav. Neurosci.* 100(2):147–154 (1986) | Doğrulandı |
| Beyinde paket anahtarlama | Graham & Rockmore, *J. Cogn. Neurosci.* 23:267–276 (2011) | Doğrulandı |
| Beyin ağlarında iletişim | Avena-Koenigsberger, Mišić & Sporns, *Nat. Rev. Neurosci.* 19:17–33 (2018) | Doğrulandı |
| Artımlı kavram hiyerarşisi (COBWEB) | Fisher, *Machine Learning* 2(2):139–172 (1987) | Doğrulandı |
| Sayısal özelliklerde kavram oluşumu (CLASSIT) | Gennari, Langley & Fisher, *Artificial Intelligence* 40:11–61 (1989) | Kontrol edilmeli |
| Graf tabanlı yaklaşık arama (HNSW) | Malkov & Yashunin, *IEEE TPAMI* 42(4):824–836 (2020) | Kontrol edilmeli |
| Öğrenilmiş yönlendirme (Q-routing) | Boyan & Littman, *NIPS 6* (1994) | Kontrol edilmeli |
| Sınırla budama | Guttman, R-trees, *SIGMOD* (1984); Ciaccia, Patella & Zezula, M-tree, *VLDB* (1997) | Kontrol edilmeli |
| Sıralı öngörü değerlendirmesi | Dawid, *J. R. Stat. Soc. A* 147(2):278–292 (1984) | Kontrol edilmeli |
| Rezervuar örneklemesi | Vitter, *ACM TOMS* 11(1):37–57 (1985) | Kontrol edilmeli |

---

## 19. İzlenebilirlik

| Soru | Nihai karar | Bölüm |
|---|---|---|
| Q1 | Girdi özellik vektörüdür; algı NRA'nın dışındadır | 2 |
| Q2 | Yapılı mesajlar; mesajlaşma sözleşmesi | 6 |
| Q3 | Her kavram etkin bir düğümdür; Q28 ile genişletildi | 3 |
| Q4 | Tek robot ve tek duyu yalnızca deney kapsamıdır | 1.4 |
| Q5 | Düz, kalıcı kimlik; birleştirme kaydı | 3.2 |
| Q6 | Sınırlı giriş tablosu; Q13 ve Q28 ile tamamlandı | 3.5, 7.1 |
| Q7 | İçerikle iletim; Q29 ve Q36 ile zarf sınırlı budamaya dönüştü | 7 |
| Q8 | Yönlü bağlantılar; özelleşme ve çağrışım | 4 |
| Q9 | Şema sürümü, maske, bilinmeyen ≠ sıfır | 2.3 |
| Q10 | Log-olabilirlik oranı olarak kanıt | 5.2 |
| Q11 | Tipine özgü olasılık, iki sayaç | 4 |
| Q12 | Sorguyu başlatan toplar; birleştirme toplayıcıda, taşıma yürütme yolundan | 6, 7.3 |
| Q13 | Kökler ve kısayollar; yapısal ve algoritmik erişim ayrımı | 7.1 |
| Q14 | Durağan nesneler; zaman damgası ve sahne kimliği | 2 |
| Q15 | Tek birincil iddia; karşılaştırma tabanları | 15 |
| Q16 | Yol ve durma; Q29 ve Q36 ile sonuç seçimine dönüştü | 7.5 |
| Q17 | Q23 ile değiştirildi | 5 |
| Q18 | Kayıpsız v0.1; her isteğe yanıt; sorgu durumları | 6.4, 7.8 |
| Q19 | Karşılaşma ve sahne sayımı | 2.4–2.6 |
| Q20 | İki hızlı öğrenme | 8, 9.1 |
| Q21 | Tek ölçü: sıralı öngörü kazancı | 9.1 |
| Q22 | Ölçekleme eğrisi | 15.1, 15.2 |
| Q23 | Kanonik, yoldan bağımsız dağılım | 5 |
| Q24 | Sorgu başına tek hesaplama; kimlikle tekilleştirme | 6.5 |
| Q25 | Üç bölgeli güncelleme | 8.1 |
| Q26 | Doğum: havuz, aday, ileriye dönük deneme | 9.2 |
| Q27 | Birleştirme; Q30 ile tamamlandı | 9.3 |
| Q28 | `INDEX` statüsü | 3.1, 3.4 |
| Q29 | Zarf sınırıyla keşif; iki rejim | 7.2, 7.7 |
| Q30 | Birleştirmenin üç koşulu | 9.3 |
| Q31 | Kavram başına tek bileşen | 3.7, 16.2 |
| Q32 | Saklama; Q37 ile tamamlandı | 10 |
| Q33 | `INDEX`'in kurulması ve terfisi | 9.4, 9.5 |
| Q34 | Hatırlama; Q38 ile tamamlandı | 11 |
| Q35 | Parametrelerin ayarı ve dondurulması | 13, 15.5 |
| Q36 | Arama sözleşmesi | 7.3–7.6 |
| Q37 | Bellek sözleşmesi ve tek sayım | 8.2, 10 |
| Q38 | Hatırlama sözleşmesi | 8.3, 11 |
| Q39 | `ALREADY_VISITED` ikinci isteği gönderene döner; gönderen toplayıcıya bildirir | 14.7 (onay bekliyor) |
| Q40 | `EVALUATE` ve `CONFIRM` kontrol mesajıdır; `CONFIRM` sahipten yukarı bir kez yayılır | 14.8 (onay bekliyor) |
| Q41 | Sahne-sahiplik günlüğü; sayaçlar şimdiki sahipliğe göre kesin | 14.9 (onay bekliyor) |
| Q42 | Sahiplik taşıma atomiktir; sahne ve çağrışım sayaçları farkla güncellenir | 14.10 (onay bekliyor) |
| Q43 | `NO_MATCH` durumunda en iyi aday tanı değil, tanısal bilgidir | 14.11 (onay bekliyor) |
| Q44 | Arama sırası tur başına en iyi dallardır; zarf gösterimi uygulama seçimi olarak kalır | 14.12 (onay bekliyor) |
| Q45 | İsteğe bağlı "aynı şey" işareti; bağlı işaretin karşılaşması o kavramındır; işaretli aday deneme beklemez | 14.13 (onaylandı, 22 Kasım 2026) |
| Q46 | Deneme süresindeki aday tanımada geçici kavram olarak bildirilir; grafa girmez | 14.14 (onaylandı, 22 Kasım 2026) |
| Q47 | Adaya küresel süre aşımı; kota açıklanamayan havuzla orantılı | 14.15 (onaylandı, 22 Kasım 2026) |
| Q48 | Havuz kotası, kümeleme yöntemi ve arka plan önselinin gücü uygulama seçimidir | 14.16, 17 |
| Q49 | Örnek kanıtı, boyut ağırlığı, geniş girdi ve tam sabit referans ölçütü geçmedi; hüküm olmaz | 14.17 |
| Q50 | Sorgu sonrası ikinci aşama zarf güvencesinin dışındadır | 14.18 |

---

## 20. Sürüm ve değişiklik kuralı

- Bu belge 0.2.0-rc4'tür ve dondurulmamıştır. Yürürlükteki sürüm 0.1.0'dır (`NRA_v0.1_Sozlesme.md`); simülasyon ve sınamalar o sürüme göredir.
- Açıklık getiren düzeltmeler 0.1.x, kapsamı ya da bir değişmezi değiştiren kararlar 0.2 olarak sürümlenir. Hiçbir hüküm belge sahibinin onayı olmadan değişmez.
- Simülasyon ve bağımsız sınamalar aynı sürümden üretilir ve hangi sürüme göre yazıldıklarını belirtir.
- Uygulama sırasında ortaya çıkan hatalar ayrı bir mühendislik süreci olarak ele alınır; sözleşmeyi değiştirmeleri gerekiyorsa yeni sürüm açılır.

### Değişiklik geçmişi

| Sürüm | Değişiklik |
|---|---|
| 0.1.0-rc1 | Q1–Q38 tek belgede toplandı; altı ayrıntı öneri olarak işaretlendi |
| 0.1.0-rc2 | Altı öneri incelemeye göre revize edildi. `own_stats` → `exclusive_stats`, `subtree_stats` → `aggregate_stats`. Altıncı ilke eklendi. Lift standart hatasının son terimi `(2·L − 1)/N'` oldu. `DIRECT` ve `SUBTREE` modları tanımlandı |
| 0.1.0 | Altı ayrıntı onaylandı ve ilgili bölümlere taşındı (Bölüm 14). Hükümlerin içeriği rc2 ile aynıdır. Veri modeline üç ad eklendi: `aggregate_scene_count`, `episodes`, çıktıda `canonical_owner` |
| 0.2.0-rc1 | 0.1.0 simülasyonunun gösterdiği beş belirsizlik için netleştirme önerileri Bölüm 14'e eklendi (14.7–14.11). Gövdedeki hükümler değişmedi; öneriler onaylanınca ilgili bölümlere taşınır |
| 0.2.0-rc2 | Arama çekirdeği deneyinin sonucu üzerine altıncı öneri eklendi (14.12): tur başına en iyi dallar sırası; zarf gösterimi uygulama seçimi olarak kalır. Gövdedeki hükümler değişmedi |
| 0.2.0-rc3 | 14.12'ye zarfın öğrenme sırasında güncellenmesi ölçümü işlendi (Ölçüm 2): sonuç, bağlı olduğu koşullar, ölçütün dışında kalan bedeller ve sınırlar. Maddenin dondurulması için konan koşul yerine geldi; madde yine onay bekliyor. 7.2'nin geç daraltmaya ilişkin okuması onaya bağlı olarak işaretlendi. Simülasyon raporundaki bir sayım yanlışı kaydedildi (öğrenilen graflarda 7 birleştirme); rapor aynı gün düzeltildi. Önerilen hüküm metni (arama sırası) ve gövdedeki hükümler değişmedi |
| 0.2.0-rc4 | İyileştirme önerisi paketi (belge sahibi 22 Kasım 2026'da onayladı) Bölüm 14'e işlendi: 14.13 "aynı şey" işareti, 14.14 geçici kavram, 14.15 aday süre aşımı ve orantılı kota (hüküm); 14.16 uygulama seçimleri; 14.17 ölçütü geçmeyen dört deney kolunun kaydı; 14.18 ikinci aşamanın güvence dışında olduğu kaydı. 16.1, 16.2 ve 17'ye satırlar eklendi. Gövdedeki hükümler (1–13) değişmedi; maddeler dondurmada taşınır. 14.7–14.12 hâlâ onay bekliyor |
