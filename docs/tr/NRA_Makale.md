# NRA: Sinirsel Yönlendirme Mimarisi

15 Kasım 2026

NRA (Neural Routing Architecture, Sinirsel Yönlendirme Mimarisi), öğrenilmiş kavramları merkezi bir tablo olmadan bulan ve büyüten bir hesaplama mimarisi hipotezidir. Her kavram, yalnızca komşularıyla mesajlaşan bir düğümdür. Şartnamesi 0.1.0 sürümüyle donduruldu ve bir simülasyonla sınandı.

Simülasyonda NRA, 6.100 sorgunun tamamında tam aramayla aynı sonucu verdi; bunun için tam aramanın yaptığı ziyaretin yalnızca %6–9'u yetti. Maliyet ise kavram sayısıyla neredeyse doğrusal büyüdü (büyüme üssü 0,94) ve sıfırdan öğrenme zayıf kaldı. Ayrı bir deney kolunda, hazır kurulmuş graflarda, daha sıkı bir zarf ve farklı bir arama sırasıyla bu üs 0,74 ölçüldü.

## Sorun: merkez olmadan doğru kavramı bulmak

NRA tek bir soruya cevap arar: binlerce öğrenilmiş kavram arasından doğru olanı, her şeyi bilen bir tablo olmadan bulmak mümkün mü?

Çevresini gözlemleyerek öğrenen bir sistem zamanla binlerce kavram biriktirir. Yeni bir gözlem geldiğinde en basit yol, onu bütün kavramlarla tek tek karşılaştırmaktır. Buna tam arama denir ve maliyeti kavram sayısıyla birlikte büyür.

İkinci yol, her kavramın yerini bilen merkezi bir dizin tutmaktır. NRA bu yolu bilerek seçmez ve bilgisayar ağlarından bir fikir ödünç alır. Ağlarda paketler tek bir merkezden geçmez; her yönlendirici kendi sınırlı tablosuna bakar ve paketi bir sonraki durağa iletir.

NRA'da her kavram bir düğümdür. Düğümler yalnızca bağlı oldukları komşularla mesajlaşır ve altlarındaki bölgenin bir özetini yayımlar. Bir gözlem bu özetlere bakılarak umut vadeden dallara yönlendirilir; umut vadetmeyen dallar hiç açılmaz.

Şartname sınanacak iddiayı şu soruyla sabitler:

> NRA, artımlı olarak oluşturulmuş kavram grafında merkezi bir kavram yönlendirme tablosu kullanmadan, tam hiyerarşik aramanın sonucunu koruyarak, sorgu başına ziyaret edilen düğüm ve gönderilen mesaj sayısında sınanan kavram ölçekleri boyunca doğrusal altı büyüme sağlayabilir mi?

Bu bir sınama hedefidir, elde edilmiş bir sonuç değildir. Şartname ölçeklenebilirliğin, öğrenme başarısının ya da bilimsel özgünlüğün kanıtlandığını iddia etmez; beynin böyle çalıştığını da iddia etmez.

Uzun vadeli hedef daha geniştir: başlangıçta hiçbir dil ve nesne bilgisi olmayan bir sistem. Bu sistem çevresini gözlemleyerek kavram oluşturur, ilişki kurar, davranış öğrenir, deneyimlerini hatırlar ve öğrendiklerini başka sistemlerle paylaşır. v0.1 bu hedefin ilk sınanabilir parçasını tanımlar: tek robot, tek duyu (görme) ve durağan nesneler.

### Altı ilke

1. **Kimlik, anlam ve erişim ayrıdır.** Kavramın kimliği değişmeyen bir numaradır; ona nasıl ulaşılacağını öğrenilmiş bağlantılar belirler.
2. **Erişim dağıtıktır.** Yapılı mesajlar, güvenli üst sınırlar ve sınırlı yerel tablolar kullanılır; merkezi bir kavram tablosu yoktur.
3. **Öğrenme iki hızlıdır.** Her karşılaşma yerel istatistikleri günceller; yapısal değişiklikler ayrıca, bağımsız kanıtla sınanır.
4. **Bellek seçicidir.** İstatistikler, öğrenme örnekleri, korunan kanıtlar ve olay belleği ayrı tutulur.
5. **Başarı deneyle belirlenir.** NRA'nın mevcut yöntemlerden iyi çıkmaması da geçerli bir deney sonucudur.
6. **Üç ilişki ayrıdır.** Anlam bağı, yönlendirme maliyeti ve istatistiksel sahiplik aynı bağlantıya ya da aynı sayaca yüklenmez.

## Bir bakışta NRA

Sorgu `ENTRY`'den başlar ve yalnızca üst sınırı yeterli olan dallara iner; üst sınırı eşiğin altında kalan dal hiç açılmaz.

![Bir sorgu yalnızca üst sınırı yeterli dallara iner](NRA_Makale_sekiller/sekil-1-tanima-grafi.svg)

*Şekil 1. Tanıma grafı · bir sorgunun yolu, budanan dal ve en iyi aday*

Şemada `ENTRY` üç kayda bakar. Kavram A ve `INDEX` açılır; Kavram B'nin dalı budanır ve altındaki hiçbir düğüme mesaj gitmez. En yüksek kanıt Kavram C'den gelir; Kavram D yakın rakip olarak sonuçta yer alır.

## Yapı taşları: gözlem, düğümler, bağlantılar ve mesajlar

NRA beş tür düğümden ve dört tür bağlantıdan oluşur. Bütün düğümler aynı protokolü çalıştırır; düğümden düğüme değişen yalnızca durumdur.

### Girdi: karşılaşma

NRA ham görüntü işlemez. Dışarıdaki bir algılayıcı, izlediği her varlık için sabit uzunlukta bir özellik vektörü üretir. Aynı varlığın kesintisiz izlenmesine karşılaşma denir ve öğrenmenin birimi budur. Birlikte gözlemlenen karşılaşmalar bir sahne oluşturur.

Her kayıt, hangi boyutların ölçüldüğünü gösteren bir maske taşır. Bilinmeyen sıfır değildir: 0 "özellik gözlendi ve yok" demektir, bilinmeyen ise "ölçülmedi".

### Düğümler

| Tür | Görevi | Kavram mı |
| --- | --- | --- |
| `ENTRY` | Sorguyu başlatır ve sonuçları toplar; sınırlı bir giriş tablosu tutar | Hayır |
| `BACKGROUND` | Bütün karşılaşmaların ortak dağılımını ve toplam sahne sayısını tutar | Hayır |
| `CONCEPT` | Öğrenilmiş kavram; gözlemi kendi başına puanlar | Evet |
| `INDEX` | Yalnızca yönlendirir; altındakilerin özetini taşır | Hayır |
| `CANDIDATE` | Deneme süresindeki aday; üretim grafını etkilemeden sınanır | Henüz değil |

Her kavram bir düğümdür; her düğüm kavram değildir. Kimlik düz, anlamsız ve kalıcı bir numaradır: kategori ya da konum bilgisi taşımaz ve yeniden kullanılmaz. Kavramın anlamı kimliğinde değil, zamanla öğrendiği dağılımda ve bağlantılarında durur.

Bir kavram düğümü yalnızca yerel bilgi tutar:

- kendi karşılaşmalarının ve alt ağının istatistikleri,
- çocuklarının kayıtlarını ve özetlerini içeren sınırlı bir yönlendirme tablosu,
- ebeveynlerine yayımladığı kendi özeti (zarf),
- sahip olduğu karşılaşmalardan sınırlı bir örnek (havuz),
- çağrışım bağlantıları ve olay belleği.

### Bağlantılar

| Bağlantı | Anlamı | Kullanıldığı yer |
| --- | --- | --- |
| Özelleşme A → B | B, A'nın daha özel halidir | Tanıma grafı; cevabın özgüllük düzeyi |
| Çağrışım A → B | A görüldüğünde B de aynı sahnede görülür | Hatırlama |
| Dizin P → X | Anlam taşımaz; yalnızca yönlendirir | Tanıma grafı |
| Kısayol `ENTRY` → X | Anlam taşımaz; aramaya erken iyi aday sağlar | Tanıma |

Tanıma grafı özelleşme ve dizin bağlantılarından oluşur ve döngü içermez. Bir kavramın birden çok ebeveyni olabilir. Çağrışım bağlantıları tanımada kullanılmaz.

Dizin bağlantısı dışındaki her bağlantı iki sayaç taşır: deneme ve başarı. Oran bağlantının gücünü, deneme sayısı güvenini verir. Benzerlik bağlantıda saklanmaz; gerektiğinde iki dağılımdan hesaplanır.

### Mesajlar

Düğümler birbiriyle yapılı mesajlarla konuşur. v0.1 kayıpsız ve deterministiktir: mesaj kaybolmaz, düğüm düşmez, rastgelelik tohumludur.

| Mesaj | Yön | Görevi |
| --- | --- | --- |
| `RECOGNIZE` | Ebeveyn → çocuk | Düğümden kendi kanıtını ve çocuklarının üst sınırlarını ister |
| `REPORT` | Düğüm → toplayıcı | Kimliği, kanıtı ve çocuk kayıtlarının üst sınırlarını bildirir |
| `EXPAND` | Toplayıcı → düğüm | Sonraki düzeyde açılacak çocukları bildirir |
| `EVALUATE` | Toplayıcı → ata | En iyi adayın henüz değerlendirilmemiş atasından kanıt ister |
| `CONFIRM` | Toplayıcı → sahip ve ataları | Öğrenme güncellemesini bildirir |
| `PROTOTYPE_UPDATE` | Düğüm → ebeveynler | Yeni zarfı yayımlar |
| `RECALL_ASSOCIATIONS`, `RECALL_EPISODES` | Kavramdan başlar | Çağrışım ve olay hatırlaması |

`RECOGNIZE` mesajının hedef adresi yoktur; içerikle yönlenir. Ücretsiz bir kanal da yoktur: her mesajın yolu tanımlıdır ve düğümden düğüme her aktarım bir atlama olarak sayılır.

## Tanıma: bir gözlem doğru kavramı nasıl bulur

Tanıma üç fikre dayanır: her kavram gözlemi kendi başına puanlar, her düğüm altındakiler için güvenli bir üst sınır yayımlar ve bu sınırı geçemeyen dallar hiç açılmaz.

### Kanıt

Her kavramın tek bir öngörü dağılımı vardır: sürekli boyutlarda Student-t, ikili boyutlarda Beta-Bernoulli. Kanıt, kavramın gözlemi arka plana göre ne kadar iyi açıkladığını ölçen log-olabilirlik oranıdır.

```text
E(c, x) = Σ_{k ∈ K_x} [ log p_c(x_k) − log p_0(x_k) ]
```

Burada K_x gözlemde bilinen boyutlar, p_c kavramın öngörü dağılımı, p_0 ise `BACKGROUND`'un bütün karşılaşmalardan öğrendiği dağılımdır. Kanıt, kavrama hangi yoldan gelinirse gelinsin aynıdır.

Yeni doğan bir kavram, doğduğu ebeveynin o andaki dağılımını önsel olarak alır. Model boyutları koşullu bağımsız sayar; birbirine güçlü bağlı özellikler kanıtı iki kez sayar.

### Zarf ve üst sınır

Her düğüm, alt ağındaki bütün kavramların dağılım parametrelerini boyut boyut kapsayan bir zarf yayımlar. Zarftan, o alt ağdaki hiçbir kavramın aşamayacağı bir kanıt değeri hesaplanır: üst sınır.

```text
U_u(x) ≥ max_{c ∈ T_u} E(c, x)
```

T_u, u düğümünün alt ağıdır. Şartnamenin kuralı açıktır: gevşek ama güvenli bir sınır kabul edilir, sıkı ama güvensiz bir sınır kabul edilmez.

Bir kavramın modeli değişince zarfı da aynı sürümde güncellenir. Zarf genişlediğinde düğüm bunu bütün ebeveynlerine `PROTOTYPE_UPDATE` ile duyurur; bu mesajlar da maliyete sayılır.

### Sorgunun akışı

1. `ENTRY` karşılaşmayı alır ve `BACKGROUND`'dan o anın anlık görüntüsünü ister. Sorgu baştan sona bu sabit görüntüde çalışır.
2. `ENTRY`, giriş tablosundaki her kayıt için üst sınırı hesaplar. Bu kayıtlar ilk düzeydir.
3. Her düzeyde budanmayan düğümlere ebeveynlerinden `RECOGNIZE` gider. Düğüm, kavramsa kendi kanıtını, ayrıca tablosundaki her çocuğun üst sınırını hesaplar ve sonucu `REPORT` ile bildirir.
4. Düzeyin bütün raporları gelince toplayıcı o ana kadarki en yüksek kanıtı günceller ve açılacak çocukları `EXPAND` ile bildirir.
5. Açılacak dal kalmayınca sonuç seçilir.

Toplayıcı, sorguyu başlatan `ENTRY`'dir ve yalnızca kendi sorgusunun durumunu tutar; hiçbir kavramın ağdaki yerini bilmek zorunda değildir. Bir düğüm aynı sorguyu yalnızca bir kez hesaplar.

### Budama

Bir dal, üst sınırı şu eşiğin altında kalırsa hiç açılmaz:

```text
U_u(x) < max( T, S_best − s_min )
```

T tanıma eşiği, S_best sorguda o ana kadar bulunan en yüksek kanıt, s_min ise ayrışma payıdır. Üst sınır güvenli olduğu için budanan dalda kazanana s_min'den yakın bir kavram bulunamaz. Bu yüzden arama bütün sıralamayı değil, en iyi adayı ve yakın rakiplerini eksiksiz verir.

### Sonuç seçimi

En yüksek kanıtlı kavram her zaman raporlanan kavram değildir. En iyi adayın, kanıtı ona δ_iniş kadar yakın olan ve tanıma eşiğini geçen ataları "nitelikli" sayılır; bunların en geneli raporlanır. Şartnamenin örneğinde A'nın kanıtı 5,00, çocuğu B'nin kanıtı 5,06 ve δ_iniş 0,20'dir: en iyi aday B, raporlanan kavram A olur.

Sonuç ayrıca yakın rakipleri, karşılaşmanın sayılacağı tek düğümü (kanonik sahip) ve sorgunun durumunu içerir.

| Durum | Anlamı |
| --- | --- |
| `COMPLETED` | Budanmayan bütün dallar açıldı |
| `PARTIAL_TTL` | Bir dal derinlik sınırı (TTL) yüzünden açılamadı |
| `PARTIAL_BUDGET` | Bir dal ziyaret bütçesi bittiği için açılamadı |
| `NO_MATCH` | Hiçbir kavramın tanıma eşiğini geçemeyeceği sınırlarla gösterildi |

### İki rejim

| Rejim | Koşul | Beklenen |
| --- | --- | --- |
| Kesin | Bütçe sınırsız, zarflar güvenli | Tam aramayla aynı en iyi aday |
| Bütçeli | Sorgu başına ziyaret sınırlı | Daha düşük maliyet; kavram kaçırmak mümkün |

Kavram yalnızca kısmi aramada kaçırılabilir. Bütçe ya da derinlik sınırı yüzünden biten arama başarılı sayılmaz.

## Öğrenme: hızlı güncelleme ve yapısal pekiştirme

NRA iki hızda öğrenir: her karşılaşma yerel istatistikleri hemen günceller, grafın yapısı ise ayrı bir adımda ve ancak kanıtla değişir.

### Hızlı öğrenme: üç bölge

Her sorgu bittikten sonra karşılaşma üç bölgeden birine düşer.

| Bölge | Koşul | Ne güncellenir |
| --- | --- | --- |
| Güçlü | Arama tamamlandı, en iyi adayın kanıtı eşiğin üstünde, yakın rakip yok | Karşılaşmanın sahibi ve bütün anlamsal ataları |
| Belirsiz | Kanıt eşiğin üstünde, ama yakın rakip var ya da arama kısmi | Rakiplerin en özgül ortak atası ve onun ataları; karşılaşma "çözülmemiş" işaretiyle saklanır |
| Açıklanamayan | Hiçbir kavram eşiği geçemedi (`NO_MATCH`) | Hiçbir kavram; karşılaşma `ENTRY` havuzuna gider |

Tablonun dışında bir durum daha vardır: kanıt eşiğin altında ama arama kısmiyse karşılaşma "bilinmeyen" sayılmaz. Çözülmemiş olarak saklanır ve yeni kavram havuzuna girmez.

Dışarıdan gelen bir doğrulama yoktur: sistem kendi seçimini onaylar. Bu yüzden kendinden emin ama yanlış bir tanımayı hiçbir kural o anda yakalayamaz. Onu ancak pekiştirmedeki denetim araması ve birleştirme sonradan onarabilir.

### Tek sayım

Her karşılaşmanın tek bir kanonik sahibi vardır ve hiçbir karşılaşma iki kez sayılmaz. Bir kavramın toplu istatistiği, kendisinin ve benzersiz torunlarının sahip olduğu karşılaşmalardan oluşur.

Çok ebeveynli grafta bu ayrım önem kazanır. Kökün çocukları A ve B, ikisinin ortak çocuğu C olsun. C'ye ait tek bir karşılaşma kökte 2 değil 1 sayılır.

### Yapısal pekiştirme: tek ölçü

Yapısal değişiklikler, sayaçlarla tetiklenen ayrı bir adımda sınanır. Doğum, bölme, birleştirme ve terfi aynı ölçüyle sınanır: karşılaşma başına ortalama log-öngörü kazancı.

```text
G = (1/N) Σ_t [ log p_iki(x_t) − log p_tek(x_t) ]
```

p_iki ayrı yapının, p_tek tek yapının öngörüsüdür. Her karşılaşmanın olasılığı, model o karşılaşmayla güncellenmeden önce ölçülür. Kazanç ayırma eşiğini aşarsa ayrı yapı, birleştirme eşiğinin altına düşerse birleşik yapı seçilir; arada mevcut yapı korunur.

Üç kural bu ölçüyü dürüst tutar:

- Adayı oluşturan veri ile onu sınayan veri ayrıdır.
- Aday gölgede sınanır; etkinleşene kadar hiçbir cevabı etkilemez.
- Değişiklik, değişmezler doğrulandıktan sonra yeni bir graf sürümü olarak tek seferde uygulanır.

### Bir kavram nasıl doğar

1. **Havuz.** Her düğüm, sahip olduğu karşılaşmalardan bir örnek saklar. Hiçbir kavramın açıklayamadığı karşılaşmalar `ENTRY` havuzunda birikir.
2. **Aday.** Pekiştirmede havuz kümelenir. En az n_aday karşılaşma ve en az iki farklı sahne içeren bir küme aday olur.
3. **Deneme.** Aday yalnızca kendisinden sonra gelen karşılaşmalarla sınanır. Yeterli sayıda karşılaşmada kazanç eşiği aşarsa aday bir sonraki graf sürümünde kavram olur. Aşamazsa kimliği emekli edilir ve karşılaşmaları havuza döner.

İlk kavram da bu yolla doğar; elle oluşturulmaz. Bölme ayrı bir mekanizma değildir: aynı düğümde birden çok doğumdur.

### Birleştirme, dizin ve terfi

- **Birleştirme.** Tekrar tekrar rakip kalan iki kavram birleştirme adayı olur. Birleşmeleri için ayrı tutmanın kazancı iki kanalda da (görünüm ve sahne bağlamı) eşiğin altında kalmalıdır. Karşılaşması çok olan kimlik kalır; öteki `MERGED_INTO` kaydıyla yaşar.
- **`INDEX` kurulması.** Bir tablo kapasitesini aşınca kayıtlar, toplam zarf büyümesi en az olacak biçimde gruplanır. Amaç anlam değil, üst sınırların sıkı kalmasıdır.
- **Terfi.** Bir `INDEX`'in üyeleri ortak ve öngörülebilir bir yapı paylaşıyorsa `INDEX` yeni bir kavrama terfi eder. Bu da aynı kazanç ölçüsüyle, her üye için ayrı sınanır.

## Bellek ve hatırlama

Kavram başına bellek sabittir; toplam bellek kavram sayısıyla doğrusal büyür. Bellek dört ayrı parçadan oluşur ve her parçanın görevi farklıdır.

| Parça | Görevi | Sınırı |
| --- | --- | --- |
| Kavram istatistikleri | Olasılık modeli | Kavram başına sabit |
| Etkin örnek (havuz) | Yeni kavram adayları üretmek | Düğüm başına kota |
| Korunan kanıt deposu | Çözülmemiş karşılaşmaları ve deneme verilerini saklamak | Giriş denetimi ve süre aşımı |
| Olay belleği | Hatırlama | Kavram başına üst sınır |

İstatistikler örnekten değil sayaçlardan gelir; örnek silinse de model bozulmaz. Sınır yüzünden silinen her kayıt bir kayıp sayacına yazılır.

Hatırlama bir kavram düğümünden başlar ve iki türdür:

- **Çağrışım hatırlaması**, o kavramla aynı sahnelerde beklenenden sık görülen kavramları getirir. Ölçü lift'tir: Lift(A, B) = (n_AB × N) / (n_A × n_B). Burada N toplam sahne sayısı, n_A ve n_B kavramların bulunduğu sahneler, n_AB birlikte bulundukları sahnelerdir.
- **Olay hatırlaması**, kavramın saklanan olaylarını zaman ve sahne bilgisiyle döndürür. Olay belleği seçicidir: ilk karşılaşmalar, belirsiz kalanlar ve kanıtı alışılmadık düşük olanlar saklanır; eksiksiz geçmiş iddia edilmez.

Çağrışımlar lift'in kendisine göre değil, yaklaşık alt güven sınırına göre sıralanır; böylece az gözlemli çağrışımlar geriye düşer. Soru iki modda sorulabilir: yalnızca kavramın doğrudan sahip olduğu karşılaşmalar (`DIRECT`) ya da bütün alt ağı (`SUBTREE`).

Çağrışımlar yerel bağlantı olduğu için hatırlama da merkezi bir tablo gerektirmez. Lift nedensellik göstermez; yalnızca birlikte görülmeyi ölçer. v0.1'de hatırlamayı yalnızca tanıma tetikler.

## Çalışma nasıl yürütüldü

Çalışmanın üç ayağı var: şartname, simülasyon ve kuralları önceden yazılmış ölçümler. Bunlar iç içe ilerledi: kod önce şartnamenin rc1 sürümüne göre yazıldı, şartname çalışma sürerken donduruldu, ardından kod 0.1.0'a taşındı ve bütün deneyler yeniden koşuldu.

### Şartname

Şartname 38 soruyu karara bağlayan turların, bir teorik kavram notunun ve bir incelemenin ürünüdür. İncelemeden geçen altı ayrıntı belge sahibinin onayıyla hükme dönüştü ve belge 15 Kasım 2026'da 0.1.0 sürümüyle donduruldu. Hiçbir hüküm belge sahibinin onayı olmadan değişmez.

Şartname 15 değişmez tanımlar ve her biri simülasyonda otomatik bir sınamaya karşılık gelir. Bunlardan dördü:

- Tanıma grafı döngü içermez.
- Her etkin kavrama `ENTRY`'den en az bir yol vardır.
- Üst sınır her anlık görüntüde güvenlidir.
- Hiçbir düğüm, sınırlı yerel tablosu dışında bir kavram dizini tutmaz.

### Simülasyon

Simülasyon Python'da yazıldı: `nra/` altında yaklaşık 8.100 satır kod, `tests/` altında 95 sınama. Sınamaların hepsi geçiyor ve 15 değişmezin her birinin ayrı bir sınaması var. Şartnamenin açık bıraktığı 40 nokta için verilen kararlar raporda tek tek kayıtlıdır.

Deney dünyaları sentetiktir. Bir üreteç hiyerarşik bir kategori ağacı kurar: kökler birbirinden uzak ve geniştir, çocuklar ebeveyn bölgesinin içinde ve daha dardır. Her karşılaşma 8 sürekli ve 8 ikili özellik taşır; sahneler 3–6 karşılaşmadan oluşur.

İki tür graf ölçüldü:

- **Kurulmuş graflar.** Gerçek hiyerarşiden kurulur; 100, 1.000 ve 10.000 kavram. Arama maliyetinin ölçekle nasıl büyüdüğünü gösterir.
- **Öğrenilmiş graflar.** Sistem sıfırdan başlar ve kavramları kendi doğurur. Öğrenmenin kalitesini gösterir.

Mimariyi elle denemek için bir webcam düzeneği de kuruldu (`demo_webcam/`). Öğretme ve sınama adımları `NRA_Webcam_Deneme_Rehberi.md` dosyasında anlatılıyor.

### Deney disiplini

- Parametreler yalnızca geliştirme dünyalarında (tohum 1000–1003) seçildi ve sınamadan önce donduruldu.
- Sınama, başka tohumlarla kurulan bağımsız dünyalarda yapıldı. Sonuç kötü çıktığında hiçbir parametre yeniden ayarlanmadı.
- Arama ve zarf güncelleme kollarında seçim kuralları sınama koşularından önce yazılıp donduruldu ve sınama yeni tohumlarda yapıldı. Zarf güncelleme kolunda başarı ölçütü de önceden yazıldı.
- Deney kolları üretim yolunu değiştirmedi. Bu, iki işin yeniden koşulup saklanan sonuçlarla karşılaştırılmasıyla üç kez denetlendi; süre alanları ve sonradan eklenen sayım alanları dışında 0 fark çıktı. Arama kolunda da üretimle aynı ayarı kullanan kol, üretimle sorgu sorgu aynı sonucu verdi.
- Sonuçlar birden çok tohumla, ortalama ± standart sapma olarak verildi.
- Simülasyonun raporları ayrıca, simülasyon oturumundan ayrı yazılmış betiklerle yeniden denetleniyor; bu betikler kanıtı şartnameden ayrıca hesaplar, dünyaları ve grafları ise simülasyonun modülleriyle kurar (`bagimsiz_denetim/`).

## Bulgular

Simülasyon kesinliği tam olarak doğruladı, ama ölçeklenme hedefini güçlü biçimiyle desteklemedi.

| Hedef | Sonuç |
| --- | --- |
| Kesin arama: tam aramayla aynı sonuç | Sağlandı: 6.100 / 6.100 sorgu |
| Kesin arama: daha az ziyaret | Sağlandı: tam aramanın %6,4–8,8'i |
| Ziyaret ve mesajda doğrusal altı büyüme | Zayıf: büyüme üssü 0,94 ± 0,07 |
| Kontrol mesajlarının maliyeti | Olumsuz: atlama ziyaretten hızlı büyüyor (üs 1,13 ± 0,08) |
| Bütçeli arama: en az %95 Recall@1, daha düşük maliyet | Sağlanmadı: %95'e ulaşan her ayar kesin rejim kadar ya da daha pahalı |
| Ölçeğin artımlı öğrenilmiş grafta gösterilmesi | Kısmen: öğrenilmiş graflar en çok yaklaşık 145 kavrama ulaştı |

### Kesinlik tam

Kesin rejimde her sorgu tam aramayla karşılaştırıldı. Tam arama aynı modelleri, aynı kanıt formülünü ve aynı sonuç seçimini kullanır; tek farkı bütün grafı gezmesidir. 6.100 sorgunun tamamında sonuç aynı çıktı: kurulmuş graflarda 4.500, öğrenilmiş graflarda 1.600 sorgu.

### Maliyet neredeyse doğrusal büyüyor

Sorgu başına ziyaret 100, 1.000 ve 10.000 kavramda 8,8, 72 ve 642 oldu. Büyüme V(N) ≈ a·N^α biçiminde uydurulduğunda α = 0,94 çıkıyor; α = 1 tam doğrusal büyümedir. Ardışık ölçekler arasındaki eğim 0,92'den 0,95'e çıkıyor; sonuç "zayıf biçimde doğrusal altı" diye okunmalı.

![Üretim kolunda maliyet neredeyse doğrusal büyüyor (α = 0,94)](NRA_Makale_sekiller/sekil-2-olcekleme.svg)

*Şekil 2. Simülasyon raporu 9.1, 9.2 ve 9.2.1 · tohumlar: üretim 2000–2004, deney kolları 3000–3004, kahin sınır 2000–2002*

Üretim kolunun çizgisi tam aramaya neredeyse paralel; kahin sınırın çizgisi belirgin biçimde yatık. Aradaki iki gri çizgi, "Deney kolları" bölümünde anlatılan iki değişikliğin etkisidir.

### Darboğaz protokol değil, zarf

Aynı protokol, zarf sınırı yerine alt ağdaki gerçek en yüksek kanıtla çalıştırıldığında ziyaret 3,5, 7,3 ve 15,3'e düşüyor (α ≈ 0,32). Bu "kahin sınır" gerçek bir sistemde hesaplanamaz; yalnızca protokolün ne kadar iyi olabileceğini gösterir. Demek ki arama protokolü güçlü biçimde doğrusal altı ölçeklenebiliyor; maliyeti büyüten, boyut boyut kutu biçimindeki zarfın gevşekliği.

Nedeni hiyerarşinin kendisi: çocuk kavramlar ebeveyn bölgesinin içinde ve daha dar. Bir alt ağın kutusu gözlemi neredeyse her zaman içeriyor ve sınır, budama için fazla iyimser kalıyor.

Bileşen çıkarma deneyinde `INDEX` düğümleri aramayı hızlandırmadı; yalnızca tablo sınırını korudu.

### Koordinasyon maliyeti ziyaretten hızlı büyüyor

`REPORT` ve `EXPAND` mesajları toplayıcıyla düğümler arasında elden ele aktarılarak taşınır. Graf derinleştikçe bu yollar uzar: ortalama `REPORT` yolu 2,1 atlamadan 5,2 atlamaya çıkıyor. Sonuçta atlama sayısı doğrusalın üstünde büyüyor (α = 1,13) ve 10.000 kavramda sorgu başına yaklaşık 5.800 atlamaya ulaşıyor.

Aynı kenardan geçen aktarımlar birleştirilirse atlama yaklaşık doğrusal büyür (α = 1,00; yaklaşık 2.900 atlama). Bu birleştirme protokolde uygulanmadı; yalnızca sayıldı.

### Bütçeli rejim tasarruf sağlamadı

Düzey düzey aramada en iyi aday en derin düzeylerde bulunur. Bütçe üst düzeylerin genişliğine harcanır ve isabet, bütçe kesin aramanın ziyaret sayısına yaklaşana kadar düşük kalır. 10.000 kavramda 128 ziyaretlik bütçeyle Recall@1 yalnızca 0,012'dir. Bütçeyi artırarak baştan yinelemek isabeti 1'e çıkarıyor, ama maliyeti kesin rejimin 2,4 katına çıkarıyor.

### Sıfırdan öğrenme zayıf

| Dünya | Karşılaşma | Öğrenilen kavram | Gereksiz kavram oranı (DCR) | Gerçek kategori doğruluğu |
| --- | --- | --- | --- | --- |
| 100 kategori | 10.000 | 86 ± 6 | 0,50 | 0,40 |
| 1.000 kategori | 40.000 | 125 ± 31 | 0,31 | 0,07 |

Aynı dünyalarda gerçek hiyerarşiden kurulan grafın doğruluğu 0,86 (100 kategori) ve 0,82'dir (1.000 kategori). NRA ile tam aramanın doğruluğu aynı çıktığı için düşük doğruluk aramadan değil, öğrenilen kavramların kendisinden geliyor.

Rapor bu sonucu üç gözlemle yorumluyor:

- **Erken doğan kirli kökler.** İncelenen geliştirme dünyalarında, arka plan dağılımı henüz genişken karışık kümelerden doğan kök kavramlar sonradan hiç karşılaşma almadı; v0.1'de unutma olmadığı için kalıcı oldular. Sınama dünyalarında da 100 kategoride gerçekte 5 kök varken yaklaşık 22 kök kavram oluştu.
- **Kendinden emin yanlış tanıma.** Kavramı henüz olmayan bir kategorinin güçlü bölgeye düşen karşılaşmaları çoğunlukla benzer bir kardeş kavrama yazılıyor (100 kategoride oran 0,87; 1.000 kategoride 0,98). Dış geri bildirim olmadığı için bunu yakalayan bir kural yok.
- **Nadir alt kavram.** 1.000 kategorili dünyada karşılaşmaların %49'u açıklanamayan bölgede kaldı ve koşu başına ortalama 151 aday kazanç eşiğini geçemeyip emekli edildi.

Şartname son iki sınırı önceden yazmıştı; simülasyon bunların ölçekte ne kadar ağır bastığını gösterdi. Yeni kategoriler geldikçe erken öğrenilen kategorilerin doğruluğu 0,56 ± 0,13'ten 0,47 ± 0,09'a indi (3 tohum). Rapor bunun bir kısmını yeni ve daha özgül kavramlara bağlıyor; kalıcı bir bozulma olup olmadığı açık.

### Çağrışım sıralamasının güven sınırı tutucu değil

Lift'in alt güven sınırı tek taraflı %95 düzeyi için yazıldı, ama yalnızca geliştirme dünyalarında ölçülen kapsama bunun altında: `DIRECT` modunda 0,71, `SUBTREE` modunda 0,86. Şartname bu sınırı zaten "yaklaşık" diye niteliyor.

## Deney kolları: darboğazı arayan üç ölçüm

Üç ayrı deney kolu, şartnameyi ve üretim yolunu değiştirmeden "daha iyisi mümkün mü?" sorusunu ölçtü. Hiçbirinde kazanan ilan edilmedi; hepsi yalnızca ölçümdür.

### Arama çekirdeği: daha sıkı zarf, farklı sıra

Bu kol iki şeyi değiştirdi. Zarf, parametre kutusu yerine "fonksiyonel" oldu: her sürekli boyut 128 bölmeye ayrılır ve her bölmede olabilecek en yüksek yoğunluk saklanır. Arama sırası da düzey düzey yerine "en iyi dal önce" oldu: her turda üst sınırı en yüksek dal açılır.

10.000 kavramlık hazır kurulmuş graflarda, yeni sınama tohumlarıyla:

| Kol | Sorgu başına ziyaret | Tur | Büyüme üssü α |
| --- | --- | --- | --- |
| Kutu zarfı + düzey düzey (üretim) | 640 | 8,1 | 0,94 |
| Kutu zarfı + en iyi dal önce | 405 | 405 | 0,92 |
| Fonksiyonel zarf + düzey düzey | 333 | 7,9 | 0,88 |
| Fonksiyonel zarf + önce dalış, sonra düzey düzey | 249 | 16,5 | 0,88 |
| Fonksiyonel zarf + en iyi dal önce | 131 | 131 | 0,74 |

Bütün kollar her sorguda tam aramayla aynı sonucu verdi. Ölçümler şunu gösteriyor:

- En büyük kazanç iki değişiklik birlikteyken geliyor: ziyaret 640'tan 131'e, büyüme üssü 0,94'ten 0,74'e iniyor. Atlama büyümesi de ilk kez doğrusalın altına iniyor (0,89; üretimde 1,13).
- Bütçeli rejim bu kolda çalışıyor: %95 Recall@1, beş tohumun dördünde 128 ziyaretlik bütçeyle ve ortalama 82 ziyaretle sağlanıyor.
- Bedeli var. Fonksiyonel zarf kayıt başına 16,5 kat bellek ister (512 bayt yerine 8.448 bayt). Katı "en iyi dal önce" sırasında tur sayısı ziyaret sayısına eşittir: 8 yerine 131 tur. Turda 8 dal açan toplu tür aynı işi 135 ziyaret ve 18 turla yapıyor.
- Kahin sınırın 15 ziyareti hâlâ uzakta.

"En iyi dal önce" sırası şartnamenin düzey düzey arama hükmüne aykırıdır; kalıcı olması yeni sürümde belge sahibinin onayını gerektirir.

### Zarfın öğrenme sırasında güncellenmesi

Sıkı zarfın bir bedeli daha olabilirdi. Her karşılaşma, sahibinin ve atalarının dağılımını değiştirir ve zarflar yeniden yayımlanır; fonksiyonel kayıt ise kutu kaydının 16,5 katıdır. Bu kol iki soruyu ölçtü: güncelleme maliyeti aramadaki kazancı geri alıyor mu, ve zarf her sürümde güvenli kalıyor mu?

Öğrenmeyi üretim yürüttü; fonksiyonel zarf aynı grafın yanında gölge olarak tutuldu. Üç yayım politikası ve iki yük kodlaması denendi. Geliştirme tohumlarında seçilen ayar "tembel daralma" ve "fark yükü" oldu: genişleme hemen, daralma 50 karşılaşmada bir yayımlanır ve mesaj yalnızca değişen girdileri taşır.

Karşılaşma başına toplam maliyet (arama + güncelleme), hazır kurulmuş graflarda ve yeni sınama tohumlarıyla. Fonksiyonel kol, fonksiyonel zarfı turda 8 dal açan "en iyi dal önce" sırasıyla kullanır:

| Kavram | Ölçü | Fonksiyonel kol | Üretim | Oran |
| --- | --- | --- | --- | --- |
| 1.000 | Atlama | 201,4 | 442,5 | 0,46 |
| 1.000 | Bağlantı baytı (kB) | 46,1 | 72,4 | 0,64 |
| 1.000 | Mesaj baytı (kB) | 32,8 | 39,8 | 0,82 |
| 10.000 | Atlama | 707,1 | 5.700,7 | 0,12 |
| 10.000 | Bağlantı baytı (kB) | 120,8 | 867,2 | 0,14 |
| 10.000 | Mesaj baytı (kB) | 66,4 | 344,0 | 0,19 |

Bağlantı baytı bir mesajı her aktarımda yeniden sayar; mesaj baytı her mesajı bir kez sayar.

Sonuç, koşulardan önce yazılan ölçüte göre "geçti":

- **Güvenlik tam.** Sıfırdan öğrenilen graflarda 52.675 sürümün hiçbirinde yayımlanan zarf gerçek zarfın altına düşmedi; doğum, terfi ve `INDEX` kurulması dahil. Denetim noktalarındaki 20.000 sorgunun hepsi tam aramayla aynı.
- **Aynı graf.** 99.750 karşılaşmanın hepsinde fonksiyonel kolun cevabı ve öğrenme kararı üretiminkiyle aynı çıktı.
- **Maliyet düşük.** İki ölçekte, üç ölçüde ve beş tohumun beşinde toplam maliyet üretimin altında kaldı.

İki çekince sonucu sınırlıyor:

- **Kodlamaya bağlı.** Mesaj bütün kaydı taşırsa fonksiyonel kol 1.000 kavramda üretimden pahalı: bağlantı baytında 1,47 kat.
- **Ölçeğe bağlı.** Yaklaşık 90 kavramlık öğrenilmiş graflarda fonksiyonel kolun baytı üretimin 2 katı. Başabaş noktası 100 ile 1.000 kavram arasında görünüyor; daha ince ölçülmedi.

Ölçülen kol ayrıca şartnamede olmayan bir arama sırası kullanıyor; fonksiyonel zarfın düzey düzey sırayla toplam maliyeti ölçülmedi.

Bellek bedeli de sürüyor: 10.000 kavramda zarf belleği 10,5 MB yerine 173,6 MB.

### Lift sınırı için üç yöntem

Üçüncü kol, çağrışım sıralamasındaki güven sınırı için üç yöntemi aynı veride karşılaştırdı: şartnamedeki formül, Clopper–Pearson ve bootstrap. Yalnızca geliştirme dünyalarında koşuldu. Bağlantısı olan çiftlerde kapsama sırasıyla 0,72–0,91, 0,95–1,00 ve 0,94–0,96 çıktı.

Şartnamedeki formül en sıkı sınırı veriyor, ama nominal kapsamanın altında kalıyor. Öteki iki yöntem ilk beş sırada daha çok gerçekten ilişkili kavram getiriyor, ama seyrek çiftlerde sınırları neredeyse sıfır. Üretimdeki formül değişmedi.

Bu ölçümlerin hiçbiri şartnameyi değiştirmedi. Arama sırası ve zarf gösterimi, 0.2 taslağında onay bekleyen maddelerden biridir.

## Beyinle ilişkisi ve önceki çalışmalar

NRA beyinden ve bilgisayar ağlarından esinlenir, ama beynin böyle çalıştığını iddia etmez; şartname bunu ilk sayfasında yazar.

### Benzeyen ilkeler

Benzerlikler kuram düzeyindedir; beynin kavramları nasıl sakladığı ve bulduğu sinirbilimde de çözülmüş değildir.

- **İki hızlı öğrenme.** Yeni deneyimin hızla kaydedilip ayrı bir süreçte pekiştirildiği fikri bellek kuramlarında da vardır.
- **Birlikte görülen bağlanır.** NRA'nın çağrışım sayaçları, birlikte etkinleşen hücrelerin bağlantısının güçlenmesi fikrinin istatistik karşılığıdır.
- **Merkez yok.** Beyinde her şeyi bilen bir dizin yoktur; hücreler yalnızca bağlı olduklarıyla haberleşir.
- **Dizin fikri.** Hipokampüsün içeriği değil, içeriğe giden bir dizini tuttuğunu öne süren kuram şartnamenin kaynakları arasındadır.

### Benzemeyen mekanizmalar

- **Bir kavram tek bir düğümdür.** Beyinde bir kavramın, çok sayıda hücreye dağılmış bir etkinlik örüntüsü olduğu düşünülür.
- **Arama tur tur ilerler.** Toplayıcı, başlıklı mesajlar ve ziyaret bütçesi mühendislik araçlarıdır.
- **Kesinlik güvencesi vardır.** "Tam aramayla aynı cevap" bir bilgisayar bilimi hedefidir; beyin yaklaşık ve gürültülü çalışır.
- **İstatistikler açık sayaçlardır.** Her kavram kendi sayım ve dağılım istatistiklerini tutar.
- **Dış geri bildirim yoktur.** v0.1 ödül ya da hata sinyali almaz.

"Beyinde paket anahtarlama" üzerine bir çalışma da şartnamenin kaynak listesindedir; bu bir hipotezdir, kanıtlanmış bir olgu değildir.

### Mühendislikteki akrabaları

| NRA'daki fikir | Yakın çalışma |
| --- | --- |
| Sınırlı yerel tablolarla yönlendirme | Ağ yönlendirme protokolleri (OSPF) |
| Güvenli üst sınırla budama; tablo taşınca gruplama | R-ağacı ve M-ağacı |
| Artımlı kavram hiyerarşisi | COBWEB ve CLASSIT |
| Graf üzerinde arama | HNSW |
| İleriye dönük kazançla yapısal karar | Sıralı öngörü değerlendirmesi |
| Havuzdaki sınırlı örnek | Rezervuar örneklemesi |
| Öğrenilmiş yönlendirme (v0.1 dışında) | Q-routing |

Şartname yenilik konusunda temkinlidir: bu parçalar ayrı ayrı yeni değildir. Araştırmaya değer olası katkı, dağıtık mesaj yönlendirmenin, öğrenilen kavram hiyerarşisinin, çağrışımsal belleğin ve yapısal değişimin birlikte çalışmasıdır. Bunun ölçülebilir bir avantaj sağladığı deneyle gösterilmelidir.

Bu çalışmada NRA yalnızca tam aramayla karşılaştırıldı. COBWEB, CLASSIT ve HNSW ile karşılaştırma şartnamede planlıdır, ama henüz yapılmadı.

## Sınırlar ve açık sorular

Sonuçlar sentetik dünyalarda, elle tanımlı özelliklerle ve yalnızca tam aramaya karşı elde edildi; bütün bulgular bu çerçevede okunmalı.

### Ölçümün sınırları

- **Veri sentetik.** Özellikler elle tanımlı ve yalnızca 16 boyutlu. Şartnamenin uyarısı açık: böyle bir deneyin başarısı "robot dünyayı kendi başına anlamayı öğrendi" diye yorumlanamaz. Önceden eğitilmiş bir algılayıcının çıktısıyla deney yapılmadı.
- **Karşılaştırma eksik.** Mevcut yöntemlerle (COBWEB, CLASSIT, HNSW) karşılaştırma yapılmadı.
- **Büyük ölçek yalnızca kurulmuş graflarda.** 1.000 ve 10.000 kavram ölçeği, sistemin kendi öğrendiği graflarda sınanamadı.
- **Üs yalnızca sınanan aralık için.** Büyüme üssü 100–10.000 kavram arasında ölçüldü; daha büyük ölçek için kanıt değildir.
- **Maliyet mantıksal.** Mesaj ve atlama sayıldı; gerçek ağ gecikmesi, paralellik ve mesaj kaybı modellenmedi.

### Mimarinin bilinen sınırları

| Sınır | Sonucu |
| --- | --- |
| Kendini doğrulama | Kendinden emin ama yanlış tanımalar dış geri bildirim olmadan yakalanamaz |
| Kavram başına tek bileşen | İki farklı görünümü olan kavramda, görünümler alt kavram olarak doğana kadar kanıt düşük kalır |
| Nadir alt kavram | Kazanç ebeveynin bütün karşılaşmaları üzerinden ortalandığı için nadir bir alt kavram zor doğar |
| Unutma yok | Erken doğan hatalı kavramlar kalıcıdır |
| Yüksek boyut | Güvenli zarflar bazı dağılımlarda neredeyse bütün kavramların ziyaret edilmesine yol açabilir |
| Koordinasyon maliyeti | Yönlendirmede kazanılan, kontrol mesajlarıyla kaybedilebilir |
| Ayırt edici bilgi | Görünümde ve bağlamda aynı dağılımı taşıyan iki tür ayrılamaz |
| Yeniden ebeveynleme | Zayıf kalan bir özelleşme bağlantısı yalnızca raporlanır; onu düzelten bir işlem tanımlı değildir |

### Karar bekleyenler

Yürürlükteki sürüm 0.1.0'dır. 0.2 taslağı dondurulmadı; altı madde belge sahibinin onayını bekliyor:

1. `ALREADY_VISITED` yanıtının kime döneceği
2. `EVALUATE` ve `CONFIRM` mesajlarının yolu
3. Sahne-sahiplik günlüğü
4. Sahiplik taşınınca sayaçların durumu
5. `NO_MATCH` durumunda en iyi adayın tanımı
6. Arama sırası ve zarf gösterimi

Raporun önerdiği sonraki adımlar da ayrı kararlar gerektirir: daha sıkı ama güvenli bir zarf, bütçeli modda en iyi dal önce sıralama, kontrol mesajlarının birleştirilmesi ve öğrenme için ölçeğe uygun bir geliştirme dünyası.

## Sonuç

NRA bugün simülasyonda uçtan uca çalışan bir mimaridir; ölçeklenme iddiası ise henüz gösterilmiş değildir.

- **Gösterilen.** Merkezi bir tablo olmadan, yalnızca yerel tablolar ve mesajlarla, her sorguda tam aramanın cevabı bulundu. On beş değişmezin hepsi otomatik sınamalardan geçiyor.
- **Gösterilemeyen.** Maliyet kavram sayısıyla doğrusala yakın büyüyor ve kontrol mesajları bu büyümeyi ağırlaştırıyor. Darboğaz arama protokolü değil, zarfın gevşekliği.
- **En zayıf halka.** Sıfırdan öğrenmede gerçek kategori doğruluğu 100 kategorili dünyada 0,40 (hazır kurulan grafta 0,86), 1.000 kategorili dünyada 0,07 (hazır kurulan grafta 0,82).
- **Ölçülen seçenek.** Hazır kurulmuş graflarda daha sıkı bir zarf ve farklı bir arama sırasıyla büyüme üssü 0,94 yerine 0,74 ölçüldü. Fark kodlamasıyla güncelleme maliyeti 1.000 ve 10.000 kavramda aramadaki kazancı geri almadı; tam yükle 1.000 kavramda ve yaklaşık 90 kavramlık öğrenilmiş graflarda ise bayt maliyeti üretimi aşıyor.

Bu değişikliklerin şartnameye girip girmeyeceği belge sahibinin kararıdır. Şartnamenin beşinci ilkesi bu tabloyu baştan kabul eder: NRA'nın mevcut yöntemlerden iyi çıkmaması da geçerli bir deney sonucudur.

## Kaynaklar

Künyeler şartnamenin 18. bölümünden alındı. İlk altısı şartname yazılırken çevrimiçi doğrulanmıştı. Kalan altısı bu makale için 15 Kasım 2026'da kontrol edildi: DOI'si olanlar Crossref kayıtlarından, diğer ikisi bildiri kitaplarının kendi sayfalarından. Şartnamedeki durum sütunu değişmedi.

| Konu | Kaynak | Durum |
| --- | --- | --- |
| OSPF | J. Moy, *OSPF Version 2*, RFC 2328 (1998) | Şartnamede doğrulandı |
| Sinaptik plastisite | Magee ve Grienberger, *Annu. Rev. Neurosci.* 43:95–117 (2020) | Şartnamede doğrulandı |
| Hipokampal indeksleme | Teyler ve DiScenna, *Behav. Neurosci.* 100(2):147–154 (1986) | Şartnamede doğrulandı |
| Beyinde paket anahtarlama | Graham ve Rockmore, *J. Cogn. Neurosci.* 23:267–276 (2011) | Şartnamede doğrulandı |
| Beyin ağlarında iletişim | Avena-Koenigsberger, Mišić ve Sporns, *Nat. Rev. Neurosci.* 19:17–33 (2018) | Şartnamede doğrulandı |
| Artımlı kavram hiyerarşisi (COBWEB) | Fisher, *Machine Learning* 2(2):139–172 (1987) | Şartnamede doğrulandı |
| Sayısal özelliklerde kavram oluşumu (CLASSIT) | Gennari, Langley ve Fisher, [*Artificial Intelligence* 40(1–3):11–61 (1989)](https://doi.org/10.1016/0004-3702%2889%2990046-5) | Bu makale için doğrulandı |
| Graf tabanlı yaklaşık arama (HNSW) | Malkov ve Yashunin, [*IEEE TPAMI* 42(4):824–836 (2020)](https://doi.org/10.1109/TPAMI.2018.2889473) | Bu makale için doğrulandı |
| Öğrenilmiş yönlendirme (Q-routing) | Boyan ve Littman, [*Advances in Neural Information Processing Systems 6* (NIPS 1993)](https://papers.nips.cc/paper_files/paper/1993/hash/4ea06fbc83cdd0a06020c35d50e1e89a-Abstract.html) | Bu makale için doğrulandı; şartname yılı 1994 yazıyor |
| Sınırla budama | Guttman, [R-trees, *SIGMOD '84*](https://doi.org/10.1145/602259.602266) (1984); Ciaccia, Patella ve Zezula, [M-tree, *VLDB '97*, 426–435](https://vldb.org/dblp/db/conf/vldb/CiacciaPZ97.html) (1997) | Bu makale için doğrulandı |
| Sıralı öngörü değerlendirmesi | Dawid, [*J. R. Stat. Soc. A* 147(2):278–292 (1984)](https://doi.org/10.2307/2981683) | Bu makale için doğrulandı; bitiş sayfası teyit edilemedi |
| Rezervuar örneklemesi | Vitter, [*ACM TOMS* 11(1):37–57 (1985)](https://doi.org/10.1145/3147.3165) | Bu makale için doğrulandı |

Bu makaledeki bütün sayılar proje klasöründeki belgelerden alındı:

| Dosya | İçerik |
| --- | --- |
| `NRA_v0.1_Sozlesme.md` | Şartname, sürüm 0.1.0 (dondurulmuş) |
| `NRA_v0.2_Sozlesme_taslak.md` | 0.2.0-rc3 taslağı (dondurulmadı) |
| `NRA_v0.1_Simulasyon_Raporu.md` | Simülasyon raporu: bütün ölçümler ve tablolar |
| `results/` | Deney çıktıları |
| `NRA_Webcam_Deneme_Rehberi.md` | Webcam düzeneğiyle öğretme ve sınama rehberi |
