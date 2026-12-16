# Mimari: Yönlendirme Mantığını Öğrenmeye Taşımak

Bu sayfa NRA'nın (Neural Routing Architecture, Sinirsel Yönlendirme Mimarisi) nasıl çalıştığını başvuru düzeyinde anlatır: kavram = düğüm ilkesi, yalnızca komşularla mesajlaşma, içerikle yönlendirme, zarf ve güvenli üst sınır, doğru kavramı kaçırmadan budama, tanıma eşiği ve "tanımıyorum" yanıtı, iki hızlı öğrenme (istatistik güncellemesi ve aday kavramın doğumu, sınanması, kalıcılaşması). Temel anlatım makalenin 4. bölümüne, kesin tanımlar dondurulmuş şartnameye (`docs/spec/nra-v0.1-specification.tr.md`, sürüm 0.1.0) ve `src/nra/` paketindeki koda dayanır. NRA bir araştırma prototipidir (TRL 3); yönlendirme bölümü sınamalarda doğru çalışmaktadır, ancak yerleşik yöntemlerden daha iyi olduğu gösterilmemiştir.

## İçindekiler

1. [Genel bakış](#1-genel-bakış)
2. [Ağdan NRA'ya eşleme tablosu](#2-ağdan-nraya-eşleme-tablosu)
3. [Temel ilkeler](#3-temel-ilkeler)
4. [Düğüm türleri ve kimlik](#4-düğüm-türleri-ve-kimlik)
5. [Bağlantılar ve sayaçlar](#5-bağlantılar-ve-sayaçlar)
6. [Girdi: karşılaşma ve özellik vektörü](#6-girdi-karşılaşma-ve-özellik-vektörü)
7. [Kanıt ve tanıma eşiği](#7-kanıt-ve-tanıma-eşiği)
8. [Mesajlaşma: yalnızca komşularla, içerikle yönlendirme](#8-mesajlaşma-yalnızca-komşularla-içerikle-yönlendirme)
9. [Zarf ve güvenli üst sınır](#9-zarf-ve-güvenli-üst-sınır)
10. [Tanıma akışı ve budama](#10-tanıma-akışı-ve-budama)
11. [Sonuç seçimi ve "tanımıyorum"](#11-sonuç-seçimi-ve-tanımıyorum)
12. [İki hızlı öğrenme](#12-iki-hızlı-öğrenme)
13. [Değişmezler](#13-değişmezler)
14. [Parametreler](#14-parametreler)
15. [Kod haritası (`src/nra/`)](#15-kod-haritası-nra)
16. [Ölçülen durum ve sınırlar](#16-ölçülen-durum-ve-sınırlar)

---

## 1. Genel bakış

NRA'da:

- **Her kavram bir düğümle temsil edilir.**
- Düğümler **yalnızca bağlı oldukları komşularla** mesajlaşır.
- Bir gözlem (örneğin kameradan gelen bir nesnenin sayısal özellikleri) ağa girer ve bir paket gibi **durak durak ilerleyerek** ait olduğu kavramı arar.
- Ağ paketinden farkı: **tanıma mesajının bir hedef adresi yoktur; mesaj içeriğine göre yönlendirilir.**

![Şekil 6. NRA'da tanıma: üst sınırı tanıma eşiğinin altında kalan dal açılmaz. Sayılar temsilîdir.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-06-recognition.png)

*Şekil 6. NRA'da tanıma: üst sınırı tanıma eşiğinin altında kalan dal açılmaz. Sayılar temsilîdir.*

Bu yapının temel fikri **özettir**: Her düğüm, altındaki kavramların bir gözleme verebileceği en yüksek puan için **güvenli bir üst sınır** yayımlar. Bu sınır tanıma eşiğinin altında kalıyorsa ilgili dala girilmez, çünkü doğru kavramın o dalda bulunamayacağı kesindir. Böylece kırmızı araba gözlemi "meyve" dalına hiç uğramaz; bu eleme **doğru kavramı kaçırma riski olmadan** yapılır.

Öğrenme de **yereldir** ve **iki farklı hızda** gerçekleşir: her karşılaşma ilgili düğümlerin istatistiklerini anında günceller; yeni bir kavramın doğması gibi yapısal değişiklikler ise ayrı bir aşamada yapılır. **Hiçbir aşamada sistemin tamamı baştan eğitilmez.**

## 2. Ağdan NRA'ya eşleme tablosu

Makaledeki eşleme tablosu (ağ kavramlarının ayrıntısı için bkz. [[Ağ Temelleri|TR-Ag-Temelleri]]):

| Bilgisayar ağında | NRA'da | Şartnamedeki karşılığı |
|---|---|---|
| Yönlendirici (router) | Düğüm (kavram ya da yalnızca yönlendiren dizin düğümü) | `CONCEPT`, `INDEX` düğümleri (§3.1) |
| Yönlendirme tablosu | Düğümün yalnızca kendi çocuklarını içeren sınırlı yerel tablosu | `routing_table`, en çok `index_capacity` kayıt (§7.1) |
| Rota özeti ("`10.20.0.0/16` benim arkamda") | Zarf: düğümün altındaki bütün kavramları kapsayan özet | `envelope` (§7.2) |
| En uzun önek eşleşmesiyle çıkış kapısını seçmek | Zarftan hesaplanan güvenli üst sınıra göre açılacak dalları seçmek | Budama kuralı (§7.4) |
| Yönlendirme güncellemesi (OSPF LSA) | Bir kavram değişince özetini ebeveynlerine duyurması | `PROTOTYPE_UPDATE` mesajı (§6.3, §7.2) |
| TTL | Sorgunun derinlik sınırı | `ttl` başlık alanı; her `RECOGNIZE`'da bir azalır (§6.2, §7.3) |
| "Hedefe ulaşılamıyor" (ICMP) | "Bunu tanımıyorum" yanıtı | Sorgu durumu `NO_MATCH` (§6.4) |
| Yeni bir ağın duyurulması | Yeni bir kavramın doğması | Doğum: havuz → aday → deneme süresi → etkinleşme (§9.2) |

Şartnamede ve kodda geçen ek benzetmeler:

| Ağda | NRA'da | Not |
|---|---|---|
| OSPF Hello | `NEIGHBOR_HELLO` mesajı | Şartnamede ayrılmıştır; kayıpsız v0.1'de **kullanılmaz** (§6.3) |
| Kullanılmayan ARP/MAC kaydının silinmesi | Sınamayı geçemeyen adayın emekli edilmesi | §9.2 |
| `traceroute` | Sorgu çıktısındaki `execution_path`, açılmayan dallar ve rakipler | §7.5 |
| BGP benzeri kavram paylaşımı, VLAN benzeri duyu ayrımı, DNS benzeri dil bağlama | v0.1 **kapsamı dışında**; sonraki sürümlere bırakılmıştır | §1.4 |

## 3. Temel ilkeler

Şartnamenin (§1.2) altı ilkesi:

| # | İlke | Anlamı |
|---|---|---|
| 1 | Kimlik, anlam ve erişim ayrıdır | Kavramın adresi kimliğini belirler; öğrenilmiş bağlantılar ona nasıl erişileceğini belirler |
| 2 | Erişim dağıtıktır | Yapılı mesajlar, güvenli üst sınırlar ve sınırlı yerel tablolar kullanılır; **merkezi bir kavram tablosu yoktur** |
| 3 | Öğrenme iki hızlıdır | Karşılaşmalar yerel istatistikleri günceller; yapısal değişiklikler bağımsız kanıtla sınanır |
| 4 | Bellek seçicidir | İstatistikler, öğrenme örnekleri, korunan kanıtlar ve olay belleği birbirinden ayrıdır |
| 5 | Başarı deneyle belirlenir | NRA'nın mevcut yöntemlerden iyi çıkmaması da geçerli bir deney sonucudur |
| 6 | Üç ilişki ayrıdır | Anlamsal ilişki, yönlendirme ilişkisi ve istatistiksel sahiplik aynı bağlantıya ya da sayaca yüklenmez |

## 4. Düğüm türleri ve kimlik

| Tür | Görev | Kavram mı? | Kimlik alanı |
|---|---|---|---|
| `ENTRY` | Sorguyu başlatır ve toplar (toplayıcı); sınırlı bir giriş tablosu tutar | Hayır | `ENTRY-n` |
| `BACKGROUND` | Bütün karşılaşmaların dağılımını (`p_0`) ve toplam sahne sayısını (`N`) tutar | Hayır | Yok |
| `CONCEPT` | Öğrenilmiş kavram; etkin işlem düğümü | Evet | `CONCEPT_n` |
| `INDEX` | Yalnızca yönlendirme; özet zarf taşır | Hayır | `INDEX_n` |
| `CANDIDATE` | Deneme süresindeki aday; gölgede değerlendirilir | Henüz değil | `CONCEPT_n` (ayrılmış) |

> **Kural:** Her kavram bir düğümdür; her düğüm kavram değildir. `INDEX` düğümü yalnızca yönlendirir, kavram adı ya da anlamı taşımaz ve cevap olarak dönmez. `BACKGROUND` ortak bir istatistiksel referanstır, **kavram dizini değildir**.

### Kimlik kuralları

- Kimlik **düz, anlamsız ve kalıcı** bir numaradır; kategori ya da konum bilgisi taşımaz.
- Bir kez verilir ve **yeniden kullanılmaz** (emekli edilen adayın ve birleşen kavramın kimliği dahil).
- Birleşmede eski kimlik `MERGED_INTO` kaydıyla yaşar; ona gelen referanslar yeni kimliğe çözümlenir.
- **İsim kimliğin parçası değildir.** Kamera düzeneğinde kullanıcının verdiği ad ("kupa" gibi), düğümün kimliğine eklenmiş bir etikettir.

| | Açıklama |
|---|---|
| Kimlik | Değişmeyen numara |
| Konum | Ağdaki o anki bağlantısal yeri |
| Anlam | Zaman içinde öğrenilen dağılım ve ilişkiler |

### Bir `CONCEPT` düğümünün tuttuğu durum

| Alan | İçerik |
|---|---|
| `concept_id`, `status` | Kimlik; `ACTIVE` ya da `MERGED_INTO:<id>` |
| `birth_prior` | Doğumda alınan ve sonra değişmeyen önsel |
| `exclusive_stats` | Doğrudan bu düğümün sahip olduğu karşılaşmaların yeterli istatistikleri |
| `aggregate_stats` | Bu düğüm ile bütün benzersiz torunlarının karşılaşmalarının yeterli istatistikleri |
| `semantic_parents`, `semantic_children` | Özelleşme bağlantılarının gelen ve giden indeksleri |
| `association_out` | Giden çağrışım bağlantıları ve sayaçları |
| `routing_table` | Çocuk kayıtları (kavram ya da `INDEX`) ve her birinin zarf kopyası |
| `envelope` | Ebeveynlere yayımlanan alt ağ zarfı |
| `active_sample` | Bu düğümün sahip olduğu karşılaşmalardan rezervuar örneği (varsayılan en çok 64) |
| `scene_count`, `aggregate_scene_count` | Sahne sayaçları (hatırlama için) |
| `typical_evidence` | Tipik kanıt düzeyi |
| `episodes` | Olay belleği kayıtları (varsayılan en çok 20) |

> **Protokol kuralları düğümde durmaz.** Bütün düğümler aynı protokolü çalıştırır; düğümden düğüme değişen şey durumdur. Düğümün tuttuklarının sade anlatımı için bkz. [[Göz, ResNet ve Bellek|TR-Goz-ResNet-ve-Bellek]].

## 5. Bağlantılar ve sayaçlar

| Tür | Anlam | Döngü | Tanımada kullanılır mı? |
|---|---|---|---|
| Özelleşme A → B | B, A'nın daha özel hâlidir | Yasak | Evet |
| Çağrışım A → B | A görüldüğünde B de aynı sahnede görülür | Serbest | **Hayır** (hatırlamada kullanılır) |
| Dizin P → X | Anlam taşımaz; yönlendirir | Yasak | Evet |
| Kısayol `ENTRY` → X | Anlam taşımaz; erken iyi aday sağlar | Yok | Evet |

- Bağlantılar **yönlüdür**.
- Her bağlantı, tipine özgü tek bir olasılığı **iki sayaç** olarak taşır: kaç kez denendi, kaç kez işe yaradı. Oran gücü, deneme sayısı güveni verir; yorum Beta önseliyle yapılır.
- Benzerlik bağlantıda saklanmaz; iki dağılımdan hesaplanır.
- Tanıma grafı (özelleşme + dizin bağlantıları) **yönlü döngüsüz** bir çizgedir.

## 6. Girdi: karşılaşma ve özellik vektörü

- NRA **ham görüntü işlemez.** Algılayıcı ("göz") NRA'nın dışındadır ve her karşılaşma için sabit uzunlukta bir **özellik vektörü** üretir. Kamera düzeneğinde bu vektör 64 sayıdır (bkz. [[Göz, ResNet ve Bellek|TR-Goz-ResNet-ve-Bellek]]).
- **Karşılaşma:** aynı varlığın kesintisiz izlendiği gözlemler; tek bir öğrenme örneği.
- **Sahne:** birlikte gözlemlenen karşılaşmaların bağlamı.
- **Bilinmeyen sıfır değildir:** `known_mask` hangi boyutların ölçüldüğünü belirtir; 0, "gözlendi ve yok" demektir.

| Karşılaşma kaydı alanı | İçerik |
|---|---|
| `observation_id`, `encounter_id`, `scene_id` | Kayıt, karşılaşma ve sahne kimlikleri |
| `timestamp`, `sensor_type`, `schema_version` | Zaman, duyu türü (v0.1'de `VISION`), şema sürümü |
| `features`, `known_mask` | Özellik vektörü ve ölçülen boyutlar |

## 7. Kanıt ve tanıma eşiği

Her kavramın tek, kendi kendine yeten bir **öngörü dağılımı** `p_c(x)` vardır. Sürekli boyutlarda Normal-Inverse-Gamma temelli Student-t, ikili boyutlarda Beta-Bernoulli öngörüsü kullanılır; boyutlar koşullu bağımsız varsayılır (açık varsayım).

**Kanıt**, kavramın gözlemi arka plana göre ne kadar iyi açıkladığıdır (log-olabilirlik oranı):

```text
E(c, x) = Σ_{k ∈ K_x} [ log p_c(x_k) − log p_0(x_k) ]

K_x : gözlemde bilinen boyutlar
p_c : kavramın kanonik öngörü dağılımı
p_0 : BACKGROUND'un sorgu anlık görüntüsündeki dağılımı
```

Sade anlatımla düğüm şu soruyu yanıtlar: *"Bu sayılar, hiçbir kavrama ait olmayan sıradan bir görüntüye kıyasla benim ortalamama ve yayılımıma belirgin biçimde daha iyi uyuyor mu?"*

| Özellik | Açıklama |
|---|---|
| Yoldan bağımsızlık | Kanıt, kavrama hangi yoldan gelinirse gelinsin aynıdır |
| Tanıma eşiği `T_tanı` | Kanıtın büyüklüğü ile yeterliliği ayrıdır; eşik deneyle kalibre edilir, sıfırın yeterli olduğu varsayılmaz. Kodda `T_recog`, varsayılan 6,0 nat |
| Anlık görüntü | Bir sorgu, graf ve modellerin tek bir anlık görüntüsünde çalışır; güncellemeler sorgu bittikten sonra uygulanır |

## 8. Mesajlaşma: yalnızca komşularla, içerikle yönlendirme

- Mesajlar mantıksaldır; v0.1'de bir **olay kuyruğunda** işlenir. Simülasyon kayıpsız ve deterministiktir.
- Ücretsiz, sınırsız bir kanal varsayılmaz: her mesajın izlediği yol tanımlıdır ve **maliyeti sayılır**. Her röle bir atlamadır.
- `RECOGNIZE` mesajının **hedef adresi yoktur** (`destination_id` boş olabilir); içerikle yönlenir.

### Başlık alanları

| Alan | İçerik |
|---|---|
| `query_id`, `message_id`, `branch_id` | Sorgu, tekil mesaj ve dal kimlikleri |
| `message_type` | Mesaj tipi |
| `source_id` | Sorguyu başlatan düğüm (toplayıcı) |
| `destination_id` | Hedef; tanıma mesajında `null` olabilir |
| `ttl` | Kalan derinlik |
| `priority` | Öncelik |
| `schema_version`, `graph_version` | Özellik şeması ve sorgunun anlık görüntüsü |
| `payload` | Mesaja özgü içerik |

### Mesaj tipleri (v0.1)

| Tip | Yön | Görev |
|---|---|---|
| `RECOGNIZE` | Ebeveyn → çocuk | Düğümden kendi kanıtını ve çocuk sınırlarını ister |
| `REPORT` | Düğüm → toplayıcı | Kimlik, tür, kanıt, anlamsal ebeveynler, çocuk kayıtlarının üst sınırları |
| `EXPAND` | Toplayıcı → düğüm | Sonraki düzeyde açılacak çocuklar |
| `ALREADY_VISITED` | Düğüm → gönderen | Aynı sorgunun ikinci gelişine özet yanıt |
| `EVALUATE` | Toplayıcı → ata | En iyi adayın henüz değerlendirilmemiş anlamsal atasından kanıt ister |
| `CONFIRM` | Toplayıcı → sahip ve ataları | Öğrenme güncellemesini bildirir |
| `PROTOTYPE_UPDATE` | Düğüm → ebeveynler | Yeni zarfı yayımlar (OSPF LSA benzeri) |
| `NEIGHBOR_HELLO` | Komşular arası | Ayrılmıştır; v0.1'de kullanılmaz |
| `RECALL_ASSOCIATIONS`, `RECALL_EPISODES` | Kavramdan | Çağrışım ve olay hatırlaması |

### Sorgu durumları

| Durum | Anlamı |
|---|---|
| `COMPLETED` | Budanmayan bütün dallar açıldı |
| `PARTIAL_TTL` | Budanmayan bir dal TTL bittiği için açılamadı |
| `PARTIAL_BUDGET` | Budanmayan bir dal bütçe bittiği için açılamadı |
| `NO_MATCH` | Hiçbir kavramın tanıma eşiğini geçemeyeceği sınırlarla gösterildi ("tanımıyorum") |

> TTL ya da bütçe yüzünden biten arama **başarılı arama değildir.**

## 9. Zarf ve güvenli üst sınır

Her düğüm, alt ağındaki bütün kavramların öngörü parametrelerini **boyut boyut kapsayan** bir zarf yayımlar (sürekli boyutta parametre kutusu, ikili boyutta olasılık aralığı). Doğum önsellerinden gelen parametreler de zarfa dahildir.

```text
U_u(x) = Σ_{k ∈ K_x} [ sup_{θ ∈ Θ_{u,k}} log p(x_k | θ) − log p_0(x_k) ]

Zorunlu özellik:   U_u(x) ≥ max_{c ∈ T_u} E(c, x)
(T_u: u'nun alt ağındaki bütün kavramlar)
```

| Kural | Açıklama |
|---|---|
| Güvenlik önce gelir | **Gevşek ama güvenli** bir sınır kabul edilir; **sıkı ama güvensiz** bir sınır kabul edilmez |
| Atomiklik | Bir model güncellemesi ile gerektirdiği zarf değişikliği aynı sürümde uygulanır; bayat zarfla kesinlik iddia edilmez |
| Duyuru | Zarf genişlediğinde düğüm bütün ebeveynlerine `PROTOTYPE_UPDATE` yollar; bu mesajlar maliyete sayılır |
| Tablo sınırı | Hiçbir tablo `index_capacity` kaydı aşmaz; aşınca kayıtlar toplam zarf büyümesi en az olacak biçimde gruplanıp `INDEX` düğümlerinin altına alınır (R-ağacı benzeri; Guttman'ın ikinci dereceden bölmesi) |

> **Neden "doğru kavramı kaçırmadan"?** Üst sınır, alt ağdaki hiçbir kavramın aşamayacağı bir değerdir. Sınır eşiğin altındaysa, o daldaki hiçbir kavram eşiği geçemez. Bu nedenle böyle bir dalı açmamak sonucu değiştirmez. Ağdaki karşılığı: rota özeti hedefi kapsamıyorsa paket o yöne gönderilmez.

## 10. Tanıma akışı ve budama

### Akış adımları

1. `ENTRY` karşılaşmayı alır; `BACKGROUND`'dan anlık görüntüyü ister (bilinen her boyut için `log p_0(x_k)` ve `N`).
2. `ENTRY` bir sorgu açar. Giriş tablosundaki her kayıt için üst sınır hesaplanır; bunlar ilk düzeydir. En iyi kanıt `S_best` başlangıçta tanımsızdır.
3. Her düzeyde:
   1. Toplayıcı budama kuralını ve bütçeyi uygular.
   2. Açılan her düğüme ebeveyninden `RECOGNIZE` gider (TTL bir azalır).
   3. Düğüm sorguyu daha önce aldıysa `ALREADY_VISITED` döner. Almadıysa, kavramsa kendi kanıtını hesaplar, tablosundaki her kayıt için üst sınır hesaplar ve toplayıcıya `REPORT` yollar.
   4. Düzeyin bütün raporları gelince toplayıcı `S_best`'i günceller ve açılacak çocukları `EXPAND` ile bildirir.
4. Açılacak dal kalmayınca sonuç seçilir.

### Budama kuralı

```text
u dalı budanır  ⇔  U_u(x) < max( T_tanı , S_best − s_min )

S_best : sorgunun tamamında o ana kadar hesaplanmış en yüksek kavram kanıtı
s_min  : ayrışma payı (yakın rakipleri korur)
```

- Kural, kazanana `s_min`'den yakın olabilecek **her rakibin eksiksiz değerlendirilmesini** sağlar. Arama çıktısı bütün sıralama değil, **en iyi aday ve yakın rakip kümesidir**.
- Bir düğümün bildiği `S_best` eski olabilir; eski değer yalnızca daha az budatır, güvenliği bozmaz.

### Tanıma akış şeması

```mermaid
flowchart TD
    A["Göz: görüntü → özellik vektörü (64 sayı)"] --> B["ENTRY: sorgu açılır, BACKGROUND anlık görüntüsü alınır"]
    B --> C["Giriş tablosundaki her kayıt için zarftan üst sınır U hesaplanır"]
    C --> D{"U < max(T_tanı, S_best − s_min)?"}
    D -- "Evet" --> E["Dal budanır: o alt ağda eşiği geçebilecek kavram yok"]
    D -- "Hayır" --> F{"TTL ya da bütçe kaldı mı?"}
    F -- "Hayır" --> G["Dal açılamadı: sorgu PARTIAL_TTL / PARTIAL_BUDGET"]
    F -- "Evet" --> H["RECOGNIZE: düğüm kanıtını ve çocuk sınırlarını REPORT eder"]
    H --> I["Toplayıcı S_best'i günceller, açılacak çocukları EXPAND ile bildirir"]
    I --> D
    E --> J{"Açılacak dal kaldı mı?"}
    I --> J
    J -- "Hayır" --> K{"En iyi kanıt ≥ T_tanı?"}
    K -- "Evet" --> L["Sonuç: tanınan kavram + yakın rakipler + izlenen yol"]
    K -- "Hayır" --> M["NO_MATCH: 'Bunu tanımıyorum'"]
    L --> N["Hızlı öğrenme: sahip ve atalarının sayaçları güncellenir"]
    M --> O["Gözlem ENTRY havuzuna: aday kavram kaynağı"]
```

### İki arama rejimi

| Rejim | Koşul | Beklenen |
|---|---|---|
| Kesin | Bütçe sınırsız, zarflar güvenli | Tam aramayla aynı en iyi aday |
| Bütçeli | Bütçe sınırlı | Daha düşük maliyet; kaçırma mümkün |

Kaçırılan kavram **yalnızca kısmi aramada** mümkündür.

## 11. Sonuç seçimi ve "tanımıyorum"

1. **En iyi aday** (`best_evidence_concept`): kanıtı en yüksek kavram.
2. **Ata değerlendirmesi:** en iyi adayın henüz değerlendirilmemiş anlamsal atalarının kanıtı `EVALUATE` ile istenir.
3. **Nitelikli atalar:** kanıtı hem `T_tanı`'yı hem de `E(b, x) − δ_iniş` değerini geçen atalar.
4. **Raporlanan kavram** (`reported_concept`): nitelikliler içinde en genel olan; birden çoksa deterministik sıralamayla seçilir (önce kanıt, sonra onaylı karşılaşma sayısı, sonra küçük kimlik).
5. **Rakipler:** en iyi adayın atası ya da torunu olmayan ve kanıtı `max(T_tanı, E(b, x) − s_min)` üstünde olan kavramlar.
6. **Kanonik sahip:** karşılaşmanın sayılacağı tek düğüm.

Şartnamedeki örnek: `E(A) = 5.00`, `E(B) = 5.06`, `δ_iniş = 0.20` ve B, A'nın çocuğuysa en iyi aday B, raporlanan kavram A olur.

**Sonuç çıktısı** şu alanları içerir: `best_evidence_concept`, `reported_concept`, `reported_alternatives`, `canonical_owner`, `evidence_score`, `rivals`, `execution_path`, `valid_semantic_paths`, `status`. Sorgunun hangi düğümlerden geçtiğinin ve en yakın rakibin kayıt altında olması, kararın `traceroute` gibi izlenebilmesini sağlar.

> **"Tanımıyorum" bir hata değil, tasarımın parçasıdır.** `NO_MATCH`, hiçbir ziyaret edilen kavram `T_tanı`'yı geçmediğinde **ve** açılmayan her dalın üst sınırı `T_tanı`'nın altında kaldığında verilir. Sistem gözlemi bir sınıfa zorla atamaz. Bilmediğini söyleyebilmek, yeni bir kavram öğrenmenin de ilk adımıdır: tanınmayan gözlemler aday kavramların kaynağı olan havuzda birikir.

## 12. İki hızlı öğrenme

| | Hızlı öğrenme | Yapısal pekiştirme |
|---|---|---|
| Ne zaman | Her karşılaşmada, sorgu bittikten sonra | Ayrı bir adımda; sayaçlarla tetiklenir |
| Ne değişir | İlgili düğümlerin sayaçları ve zarfları | Graf yapısı: doğum, birleştirme, `INDEX` kurma ve terfi |
| Ölçü | — | Karşılaşma başına ortalama log-öngörü kazancı `G` |
| Kod | [`learning.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/learning.py) | [`candidates.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/candidates.py), [`merge.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/merge.py), [`promotion.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/promotion.py), [`system.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/system.py) |

### 12.1 Hızlı öğrenme: üç bölgeli kural

| Bölge | Koşul | Güncelleme | Karşılaşma nereye yazılır |
|---|---|---|---|
| Güçlü | Durum `COMPLETED`, en iyi kanıt `T_tanı` üstünde, rakip yok | Kanonik sahip ve bütün anlamsal ataları | Sahibin örneğine |
| Belirsiz | Kanıt `T_tanı` üstünde, ama rakip var ya da arama kısmi | Sahip (rakiplerin en özgül ortak atası) ve ataları | Sahibe, "çözülmemiş" işaretiyle |
| Açıklanamayan | Durum `NO_MATCH` | Hiçbir kavram | `ENTRY` havuzuna |

- **Tek sayım:** her karşılaşmanın tek bir kanonik sahibi vardır; çok ebeveynli grafta bir torun farklı yollardan erişilse de bir kez sayılır.
- Güncelleme bir **sayaç ve toplam güncellemesidir**: geri yayılım yoktur, ağırlık düzeltilmez.
- `BACKGROUND` her karşılaşmayla güncellenir.
- **Sınır:** Kendinden emin ama yanlış bir tanımayı dış geri bildirim olmadan hiçbir kural yakalayamaz.

### 12.2 Yapısal pekiştirme: tek ölçü

```text
G = (1/N) Σ_t [ log p_ayrı(x_t) − log p_tek(x_t) ]

G > δ_ayır                 → ayrı yapı tercih edilir
G < δ_birleş               → birleşik yapı tercih edilir
δ_birleş ≤ G ≤ δ_ayır      → mevcut yapı korunur
```

Ortak kurallar:

- **Veri ayrımı:** adayı oluşturan veri ile onu sınayan veri ayrıdır; kazanç yalnızca aday oluşturulduktan **sonra** gelen karşılaşmalarda ölçülür.
- **Gölge değerlendirme:** aday, etkinleşene kadar üretim grafına girmez ve hiçbir cevabı etkilemez.
- **Atomik uygulama:** yapısal değişiklik, değişmezler doğrulandıktan sonra yeni bir graf sürümü olarak tek seferde uygulanır.
- **Bekleme süresi:** bir yapısal işlemden sonra aynı düğümlerde ters işlem bir süre yapılamaz.

### 12.3 Yeni bir kavram nasıl doğar?

Makaledeki sade anlatım: birbirine benzeyen ancak tanınmayan gözlemler biriktiğinde bir **aday kavram** oluşur; bu aday yeni gözlemlerle **sınanır** ve gerçekten işe yaradığı görülürse **kalıcı bir düğüme** dönüşür.

Şartnamedeki adımlar:

1. **Havuz.** Bir düğümün sahip olduğu karşılaşma o düğümün örneğine eklenir. Hiçbir kavramın açıklayamadığı karşılaşmalar `ENTRY` havuzuna gider.
2. **Aday.** Pekiştirmede havuz yerel olarak kümelenir. En az `n_aday` karşılaşma ve en az iki farklı sahne içeren küme `CANDIDATE` olarak önerilir. Adayın doğum önseli, altında doğduğu düğümün o andaki dağılımıdır.
3. **Deneme süresi.** Adaydan sonra gelen karşılaşmalarda karışım kazancı ölçülür:
   ```text
   G = (1/N) Σ_t [ log( π · p_aday(x_t) + (1 − π) · p_kalan(x_t) ) − log p_A(x_t) ]
   ```
4. **Etkinleşme.** `N ≥ n_min` ve `G > δ_ayır` ise aday bir sonraki graf sürümünde çocuk olarak etkinleşir; karşılaşmalarının sahipliği ona taşınır.
5. **Emeklilik.** Deneme penceresi dolduğunda koşul sağlanmamışsa adayın kimliği emekli edilir ve karşılaşmaları havuza döner.

> **İlk kavram da bu yolla doğar; elle oluşturulmaz.** Bölme ayrı bir mekanizma değildir: aynı düğümde birden çok doğumdur.

### 12.4 Diğer yapısal işlemler

| İşlem | Özeti |
|---|---|
| **Birleştirme** | Sürekli rakip kalan iki kavram, hem görünüm hem bağlam kanalında eşdeğerse birleşir; çok karşılaşması olan kimlik kalır, diğeri `MERGED_INTO` olur |
| **`INDEX` kurma** | Tablo `index_capacity`'yi aşınca kayıtlar gruplanır; amaç anlam değil, sıkı üst sınırlardır |
| **`INDEX` terfisi** | Üyeler ortak ve öngörülebilir bir yapı paylaşıyorsa `INDEX` yeni bir kavrama terfi eder |

### 12.5 Kamera düzeneğinde adlandırma

Makaleye göre kullanıcının nesneye ad vererek öğrettiği kipte, yapay sınamadaki doğruluk %33'ten %88'e çıkmaktadır; ad verilmeden, kendi başına öğrenme ise henüz zayıftır. Bu ad verme özelliği, 0.1.0 şartnamesinin üzerine eklenen 0.2 uzantılarıyla gelir (bkz. `docs/reports/v0.2-improvement-proposal.tr.md` ve [`extensions.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/extensions.py); bayraklar kapalıyken davranış 0.1.0'dır).

## 13. Değişmezler

Şartnamede 15 değişmez vardır; her biri simülasyonda otomatik bir sınamaya karşılık gelir ([`invariants.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/invariants.py), `tests/test_invariants.py`). Mimariyi en doğrudan tanımlayanlar:

| No | Değişmez |
|---|---|
| INV-2 | Tanıma grafı yönlü döngüsüzdür |
| INV-3 | Her etkin kavrama `ENTRY`'den en az bir yol vardır |
| INV-4 | Hiçbir yönlendirme tablosu `index_capacity`'yi aşmaz |
| INV-5 | Her anlık görüntüde `U_u(x) ≥ max E(c, x)` (zarf güvenliği) |
| INV-9 | Kesin rejimde budanan dal, en iyi adaya `s_min`'den yakın bir kavram içermez; `NO_MATCH` yalnızca sınırla gösterilince verilir |
| INV-10 | `CANDIDATE` üretim grafını ve tanıma cevabını etkilemez |
| INV-13 | Hiçbir düğüm sınırlı yerel tablosu dışında bir kavram dizini tutmaz; toplayıcı yalnızca kendi sorgusunun durumunu tutar |

Tam liste: [[Şartname ve Değişmezler|TR-Sartname-ve-Degismezler]].

## 14. Parametreler

Varsayılanlar `src/nra/config.py` içindeki `Params` sınıfındadır. Bu değerler **yalnızca geliştirme dünyalarında** seçilmiş ve sınamadan önce dondurulmuştur; kamera düzeneği bazılarını kendi ayarıyla değiştirir.

| Parametre (şartname / kod) | Görevi | Varsayılan |
|---|---|---|
| `T_tanı` / `T_recog` | Tanıma eşiği | 6,0 (nat) |
| `s_min` | Ayrışma payı: yakın rakiplerin korunması | 1,5 |
| `δ_iniş` / `delta_descend` | Raporlanan özgüllük düzeyi | 1,0 |
| `δ_ayır` / `delta_split` | Yeni ayrımın kabul eşiği | 0,05 |
| `κ` / `kappa` | Doğum önselinin sözde-sayaç ağırlığı | 4,0 |
| `n_aday` / `n_candidate` | Aday önermek için asgari karşılaşma | 10 |
| `n_min` | Yapısal karar için asgari sınama karşılaşması | 30 |
| `TTL` / `ttl` | Sorgu derinliği | 64 |
| `index_capacity` | Yönlendirme tablosu üst sınırı | 8 |
| `reservoir_quota` | Düğüm başına etkin örnek | 64 |
| `candidate_quota` | Aynı anda sınanan aday sayısı | 8 |
| `episode_capacity` | Kavram başına olay yuvası | 20 |

## 15. Kod haritası (`src/nra/`)

| Modül | Görevi | Şartname |
|---|---|---|
| [`graph.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/graph.py) | Düğümler (`ConceptNode`, `IndexNode`, `EntryNode`, `Background`), bağlantı sayaçları, durum; düğümler birbirine yalnızca kimlikle başvurur | §3–4 |
| [`ids.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/ids.py) | Kimlik atama ve kimlik günlüğü (`MERGED_INTO`, `RETIRED`, `PROMOTED_TO`) | §3.2 |
| [`schema.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/schema.py) | Özellik şeması ve karşılaşma kaydı | §2 |
| [`stats.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/stats.py) | Yeterli istatistikler: sayım, toplam, kareler toplamı (tam sayı sayaçlar) | §3.3, §8.2 |
| [`model.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/model.py) | Olasılık modeli ve kanıt (Student-t, Beta-Bernoulli, doğum önseli) | §5 |
| [`messages.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/messages.py) | Mesaj başlığı ve maliyet sayaçları | §6 |
| [`envelope.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/envelope.py) | Zarf ve güvenli üst sınır hesabı | §7.2 |
| [`indexing.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/indexing.py) | Yönlendirme tabloları, `INDEX` kurulması, zarf yayını | §7.2, §8.4, §9.4 |
| [`recognition.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/recognition.py) | Mesajlaşan tanıma sorgusu (`run_query`, `recognize`) ve karşılaştırma için tam arama (`exhaustive`) | §6–7 |
| [`selection.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/selection.py) | Sonuç seçimi ve sorgu durumları; aynı seçim tam aramaya da uygulanır | §7.5, §8.2 |
| [`learning.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/learning.py) | Hızlı öğrenme: üç bölgeli kural, tek sayım, sayaç güncellemeleri | §8 |
| [`candidates.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/candidates.py) | Doğum ve bölme: havuz → aday → deneme süresi → etkinleşme/emeklilik | §9.2 |
| [`merge.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/merge.py) | Birleştirme | §9.3 |
| [`promotion.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/promotion.py) | `INDEX`'in kavrama terfisi | §9.5 |
| [`structure.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/structure.py) | Yapısal değişikliklerin ortak yardımcıları | §8–9 |
| [`memory.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/memory.py) | Etkin örnek (rezervuar), korunan kanıt deposu, olay belleği | §10, §11.3 |
| [`recall.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/recall.py) | Çağrışım ve olay hatırlaması | §11 |
| [`invariants.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/invariants.py) | Değişmezlerin denetimleri | §12 |
| [`config.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/config.py) | Parametreler, onaylı kurallar, uygulama seçimleri, 0.2 bayrakları | §13, §17 |
| [`system.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/system.py) | Bütün sistem: tanıma + hızlı öğrenme + pekiştirme + hatırlama; yapısal değişiklikler aşamalı kopyada uygulanır | — |
| [`extensions.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/extensions.py) | 0.2 önerileri (bayrakla açılır) | v0.2 taslağı |
| [`world.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/world.py), [`harness.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/harness.py), [`experiments.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/experiments.py), [`metrics.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/metrics.py), [`report.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/report.py) | Sentetik dünya, deney düzeneği, deneyler, ölçümler ve rapor tabloları | §15 |

Ayrıntılı kod rehberi: [[Kod Rehberi|TR-Kod-Rehberi]].

## 16. Ölçülen durum ve sınırlar

Makalenin 10. bölümündeki özet (ayrıntı: [[Sonuçlar ve Değerlendirme|TR-Sonuclar-ve-Degerlendirme]]):

![Şekil 10. Hazır kurulmuş 10.000 kavramlık ağda sorgu başına ziyaret edilen ortalama düğüm sayısı.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-10-visits.png)

*Şekil 10. Hazır kurulmuş 10.000 kavramlık ağda sorgu başına ziyaret edilen ortalama düğüm sayısı.*

| Konu | Durum |
|---|---|
| Yönlendirmenin doğruluğu | Sınanan **6.100 sorgunun tamamında** NRA, tam aramayla aynı tanıma sonucunu verdi |
| Ziyaret maliyeti | 10.000 kavramlık hazır ağda sorgu başına ortalama **642** düğüm; daha sıkı özet kullanan deney kolunda **131** |
| Ad vererek öğretme | Yapay sınamada doğruluk **%33 → %88** |
| Ad verilmeden öğrenme | Yaklaşık **%40** (100 kategori), **%7** (1.000 kategori): henüz zayıf |
| Ölçekleme | Ziyaret sayısı kavram sayısıyla neredeyse aynı oranda artıyor; hedeflenen doğrusal altı büyüme ana sürümde **henüz sağlanamadı** |
| Üstünlük | NRA'nın yerleşik yöntemlerden daha iyi olduğu **gösterilmemiştir** |

> **Önemli noktalar**
>
> - "Merkezsiz" sözcüğü bugün **donanımı değil mimariyi** tanımlar: düğümler tek bir bilgisayarda, tek bir programın içinde çalışan bir simülasyonun parçalarıdır. Merkezsiz olan karar verme biçimidir.
> - Zarf güvenli olduğu sürece budama doğru kavramı kaçırmaz; kaçırma yalnızca bütçeli ya da TTL'si biten kısmi aramada mümkündür.
> - Kullanılan bileşenlerin çoğu tek başına yeni değildir; denenen, bunları tek bir merkezsiz mimaride birlikte çalıştırmaktır.

## Ayrıca bakınız

- [[Ağ Temelleri|TR-Ag-Temelleri]]
- [[Beyin ve Yönlendirme Benzetmesi|TR-Beyin-ve-Yonlendirme-Benzetmesi]]
- [[NRA ve Yapay Sinir Ağları|TR-NRA-ve-Yapay-Sinir-Aglari]]
- [[Göz, ResNet ve Bellek|TR-Goz-ResNet-ve-Bellek]]
- [[Şartname ve Değişmezler|TR-Sartname-ve-Degismezler]]
- [[Kod Rehberi|TR-Kod-Rehberi]]
- [[Sonuçlar ve Değerlendirme|TR-Sonuclar-ve-Degerlendirme]]
- [[Durum ve Sınırlılıklar|TR-Durum-ve-Sinirliliklar]]
- [[Sözlük|TR-Sozluk]]
