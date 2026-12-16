# Göz ve NRA: Görsel Temsil, Kavram Öğrenme ve Örnek Belleği

> Mimari inceleme • 16 Kasım 2026 • Çalışan yerel prototipin koduna dayalı teknik makale

### Öz

Bu makale, bir web kamerasından alınan görüntülerle nesne öğretmeyi ve yeniden tanımayı amaçlayan Göz uygulamasının mimarisini inceler. Sistem üç bileşeni bir araya getirir: görüntüden özellik çıkaran sabit bir ResNet-50 omurgası, özellikler üzerinde kavram ve ilişki oluşturan NRA (Neural Routing Architecture; Sinirsel Yönlendirme Mimarisi) ve öğretilen görüntü örneklerini saklayan bir benzerlik belleği. Öğrenme sırasında ResNet ağırlıkları değiştirilmez; yeni bilgi, kavram istatistiklerinde ve örnek belleğinde birikir.

Çalışmanın odağı, bu bileşenlerin görevlerini, veri akışını ve karar kurallarını açıklamaktır. Önceden kaydedilmiş bir telefon dizisinin yeniden oynatılması, kavram tabanlı yanıtın reddettiği bir sorgunun örnek belleğiyle tanınabildiğini gösterir. Bu gözlem bir hata tekrarı kontrolüdür; genel nesne tanıma doğruluğu veya bilimsel üstünlük ölçümü olarak yorumlanamaz.

![Şekil 1. Çalışan sistemin iki tanıma yolu. Aynı görsel temsil, 64 boyutlu NRA yoluna ve 2048 boyutlu örnek belleğine ayrılır. Sonuçlar bir öncelik kuralıyla birleştirilir.](sekiller/01-genel-mimari.png)

*Şekil 1. Çalışan sistemin iki tanıma yolu. Aynı görsel temsil, 64 boyutlu NRA yoluna ve 2048 boyutlu örnek belleğine ayrılır. Sonuçlar bir öncelik kuralıyla birleştirilir.*

**Anahtar kelimeler:** görsel temsil, artımlı öğrenme, kavram grafı, örnek tabanlı tanıma, ResNet, NRA.

Bu prototipte “model” sözcüğü tek bir yapıyı karşılamaz. ResNet bir sinir ağıdır; NRA olasılıksal kavram modelleri ve mesajlaşan düğümlerden oluşur; görüntü belleği ise saklanan örnekleri karşılaştırır. Mimariyi doğru değerlendirmek için bu üç öğrenme ve hesaplama düzeyini birbirinden ayırmak gerekir. [1–5]

## 1. Görüntüden özellik uzayına

Tarayıcı önce boş arka planı kaydeder. Yeni görüntü, 160 × 120 piksellik bir çalışma alanında bu kayıtla karşılaştırılır. RGB farkının karesi eşikle sınanır; 3 × 3 çoğunluk süzgecinden sonra en büyük bağlı bölge seçilir. Bölgenin çevresi pay bırakılarak kameranın görüntüsünden kare biçiminde kırpılır ve 224 × 224 piksele dönüştürülür. Bu yöntem, genel amaçlı bir nesne dedektörü değildir: gölge, el veya hareketli arka plan da seçilen bölgeye girebilir. [3]

![Şekil 2. ResNet-50 omurgası ve artık bağlantı fikri. Evrelerdeki blok sayıları 3, 4, 6 ve 3'tür. Alttaki blok çizimi açıklayıcıdır; normalizasyon ve aktivasyon katmanları sadeleştirilmiştir.](sekiller/02-resnet-omurga.png)

*Şekil 2. ResNet-50 omurgası ve artık bağlantı fikri. Evrelerdeki blok sayıları 3, 4, 6 ve 3'tür. Alttaki blok çizimi açıklayıcıdır; normalizasyon ve aktivasyon katmanları sadeleştirilmiştir.*

ResNet'in artık bağlantısı, bir bloğun çıktısını giriş ile öğrenilen dönüşümün toplamı üzerinden kurar. Torchvision uygulamasında kullanılan ResNet-50, sınıflandırıcı başlığı çıkarıldığında 2048 bileşenli bir temsil üretir. Buradaki uygulama yerel IMAGENET1K_V1 ağırlık dosyasını yükler, ağı değerlendirme kipine alır ve çıkarımı gradyan hesaplamadan yürütür. Bu nedenle kullanıcının öğretimi ağın ağırlıklarını güncellemez. [1, 2, 4]

```text
h = f(I) ∈ R^2048
u = h / max(||h||₂, 10⁻¹²)
z = (R u − merkez) / ölçek       R: 64 × 2048
```

Birim vektör u örnek belleğinde kullanılır. Sabit R izdüşümü, merkez ve ölçek dosyası NRA için 64 boyutlu z vektörünü üretir. Kod açıklamasına göre kalibrasyon, sınıflandırıcı ağırlıklarının ana bileşenleri ve vekil görüntülerle hazırlanmıştır; burada yeniden hesaplanmamıştır. NRA girdisi ayrıca [−15, 15] aralığına kırpılır ve 1/256 çözünürlükte nicemlenir. Kamera öğretimi bu kalibrasyonu değiştirmez. [4, 5]

> Uygulama RGB kanallarını ImageNet ortalama ve standart sapmalarıyla normalize eder; kırpmayı ise kendi nesne maskesine göre yapar. Bu, hazır ağırlıkların standart merkez kırpma akışının birebir kopyası değildir.

## 2. NRA: kavramlar arasında yönlendirme

NRA'nın temel sorusu, bir gözlemi öğrenilmiş kavramlara ulaştırırken her kavramı tek tek ziyaret etmek zorunda kalmadan doğru arama sonucunu koruyabilmektir. Her kavram, kendisine atanmış gözlemleri özetleyen olasılıksal bir model taşır. ENTRY sorguyu başlatır ve sonuçları toplar; INDEX düğümleri kavram olmadan yönlendirir. BACKGROUND ise bütün karşılaşmaların genel dağılımını temsil eder. [6, 7]

```text
E(c, x) = Σk∈Kx [log p_c(x_k) − log p_0(x_k)]
```

Burada p_c kavramın, p_0 genel arka planın öngörü dağılımıdır; Kx gözlenen boyutları belirtir. Genel NRA şemasında sürekli boyutlar Student-t, ikili boyutlar Beta-Bernoulli ile modellenir. Gerçek göz sürümünün 64 boyutu süreklidir. Yüksek kanıt, gözlemin ilgili kavramla genel arka plandan daha iyi açıklandığını ifade eder; tek başına kalibre edilmiş bir doğru tanıma olasılığı değildir. [7]

![Şekil 3. Yerel yönlendirme ve güvenli budama için şematik örnek. U, bir dalın kanıt üst sınırıdır. Gösterilen E ve U sayıları açıklama amaçlıdır; deney ölçümü değildir.](sekiller/03-nra-yonlendirme.png)

*Şekil 3. Yerel yönlendirme ve güvenli budama için şematik örnek. U, bir dalın kanıt üst sınırıdır. Gösterilen E ve U sayıları açıklama amaçlıdır; deney ölçümü değildir.*

Yönlendirme kayıtları, altlarındaki kavramların dağılımlarını kapsayan zarflar taşır. Sorgu bu zarflardan hesaplanan üst sınırlarla umut vadeden dallara ilerler. Yeterli kanıta ulaşamayacağı belirlenen dallar budanır. RECOGNIZE, REPORT ve EXPAND gibi mesajlar bu süreci düzenler. Kesin arama rejimi ile süre veya ziyaret bütçesi sınırlı arama aynı değerlendirme koşulu değildir. [7]

**Anlam ile erişim ayrıdır.** Özelleşme bağı bir kavramın başka bir kavramın daha özel hali olmasını anlatır; dizin ve kısayol bağlantıları erişimi düzenler. Çağrışım bağlantıları ise sahne birlikteliğini saklar ve tanıma aramasının yerine geçmez. Mevcut uygulama, bu mesajlaşmayı tek Python sürecinde simüle eder; fiziksel olarak dağıtık bir ağ üzerinde çalışmaz.

## 3. NRA'da öğrenme ve kavram doğumu

Öğretim iki zaman ölçeğinde ilerler. Hızlı yol, her yeni karşılaşmada tanıma sonucuna göre istatistikleri günceller. Güçlü eşleşme, belirsizlik ve açıklanamayan gözlem farklı biçimde işlenir. Kanonik sahiplik, bir karşılaşmanın çok ebeveynli bir grafta tekrar tekrar sayılmasını engeller. Bir kavrama henüz bağlanamayan örnekler, daha sonra değerlendirilebilmek üzere havuzlarda tutulur. [7]

![Şekil 4. Canlı demo ayarlarıyla kavram doğumunun aşamaları. Adayı oluşturan örnekler ile adayın ilerideki öngörü kazancını sınayan gözlemler farklı rollerdedir.](sekiller/04-kavram-dogumu.png)

*Şekil 4. Canlı demo ayarlarıyla kavram doğumunun aşamaları. Adayı oluşturan örnekler ile adayın ilerideki öngörü kazancını sınayan gözlemler farklı rollerdedir.*

Yavaş yol, pekiştirme sırasında yapısal önerileri değerlendirir. Havuz kümelerinden bir aday oluşabilmesi için canlı demoda en az altı üye ve en az iki farklı sahne gerekir; bunlara ek olarak model kazancı denetimi yapılır. Aday, üretim grafının cevabını değiştirmeden yeni gözlemler üzerinde sınanır. En az sekiz sınama ve 0,05'in üzerinde ortalama kazanç etkinleşme koşuludur. Gerekli kazancı üretemeyen aday, sınama sayısı 80'e ulaştığında emekliye ayrılabilir. [7]

| Ayar | Canlı demo | Görevi |
| --- | --- | --- |
| Doğum önseli ağırlığı κ | 0,05 | Yeni kavramın önsel etkisi |
| Aday / sınama alt sınırı | 6 / 8 | Küme ve ileriye dönük sınama |
| Pekiştirme tetiği | 4 karşılaşma | Yapısal değerlendirme sıklığı |
| Sınama penceresi | 80 gözlem | Başarısız aday için üst pencere |
| Eşzamanlı aday kotası | 64 | Gerçek göz demosundaki sınır |

Etkinleştirme, birleştirme ve terfi gibi yapısal işlemler, durumun aşamalı bir kopyasında uygulanıp değişmez denetimlerinden sonra yayımlanır. Böylece döngüsüzlük, erişilebilirlik ve tutarlı sayım korunmaya çalışılır. Bu, bütün öğretim isteğinin tüm yan etkilerinin tek veritabanı işlemi olduğu anlamına gelmez. Canlı demo ayarları, dondurulmuş NRA şartnamesinin deney parametrelerinden ayrıdır. [5–7]

## 4. Görüntü örnek belleği ve karar kuralları

Örnek belleği, bir nesneyi tek bir olasılıksal dağılıma indirgemek yerine farklı görünümlerinin 2048 boyutlu birim vektörlerini saklar. Bir sorgu, her nesnenin örnekleriyle kosinüs benzerliği üzerinden karşılaştırılır. En yüksek tek örnek benzerliği aday nesneyi seçer; en yakın üç örneğin ortalaması destek ölçüsü olur. İkinci nesnenin en iyi benzerliği de kararsızlık kontrolünde kullanılır. [8]

```text
s(c) = max_j (u · v_cj)
a(c) = en yüksek üç benzerliğin ortalaması
Δ = s(en iyi nesne) − s(ikinci nesne)
```

Belleğin known yanıtı için en az üç kayıt, s ≥ 0,80, a ≥ 0,76 ve varsa rakibe karşı Δ ≥ 0,04 gerekir. Bunlar uygulama eşikleridir; kapsamlı bir doğrulama kümesinde optimize edilmiş veya olasılığa dönüştürülmüş değerler değildir. Üç kayıt da üç bağımsız bakış garantilemez: aynı görünümün tekrarı sayıyı artırabilir. [8]

![Şekil 5. GozBrain içindeki gerçek sonuç önceliği. Örnek belleğinin unknown yanıtı tek başına son yanıt değildir; bu durumda önceden hesaplanan NRA cevabı korunur.](sekiller/05-sonuc-onceligi.png)

*Şekil 5. GozBrain içindeki gerçek sonuç önceliği. Örnek belleğinin unknown yanıtı tek başına son yanıt değildir; bu durumda önceden hesaplanan NRA cevabı korunur.*

Örnek belleği en fazla 64 nesne ve nesne başına 48 vektör saklar. Kapasite aşılınca ilk üç örnek korunur, sonraki örnekler sırayla yenilenir. Kullanıcı aynı adı verdiğinde yeni görünüm o nesneye eklenir. Ad boş bırakıldığında benzerlik ve rakip farkı üzerinden otomatik eşleştirme yapılır; yakın iki aday varsa belirsiz örnek otomatik atanmaz. Adlı öğretimde kullanıcının doğru nesneyi seçtiği varsayılır. [8]

> Bu ek katman, NRA'nın dağıtık yönlendirme iddiasının parçası değildir. Örnekleri merkezi bir koleksiyonda karşılaştırır. NRA için ölçülen arama özellikleri, karma uygulamaya doğrudan mal edilemez.

## 5. Öğretim, sahneler ve kalıcı bellek

### Bir öğretim isteği nasıl işlenir?

Göster ve öğret işlemi, kırpılmış görüntüyü, isteğe bağlı nesne adını ve küçük önizlemeyi yerel sunucuya gönderir. ResNet temsili ve 64 boyutlu vektör hesaplanır. GozBrain, örnek belleğinin bir kopyasında eşleştirmeyi ve temel girdi denetimlerini hazırlar. Ardından NRA gözlemi işler. Başarılı akışta örnek belleği güncellenir, görüntü yeniden sorgulanır ve arayüze öğretim sonrasındaki sonuç döner. Durum dosyası kaydedilir. [3–5, 9]

```text
görüntü → h, z
örnek belleği kopyasında öğretimi hazırla
NRA.observe(z)
başarılıysa örnek belleğini güncelle
NRA + örnek belleği ile yeniden tanı → kaydet → yanıtla
```

Nesne adını kullanarak örnek eklemek, görüntü belleğinde denetimli bir ilişki kurar. Aynı ad, NRA'ya bir sınıf etiketi olarak verilmez. Bu nedenle görüntü belleğindeki OBJECT kimlikleri ile NRA'nın CONCEPT kimlikleri aynı şey değildir. Ekranda bir nesnenin tanınması, ona karşılık gelen bir NRA kavramının doğduğunu veya sahne çağrışımlarının öğrenildiğini tek başına kanıtlamaz.

### Sahne, zaman çizgisinde kullanıcı tarafından belirlenen bir bağlamdır

Bir sahne içinde sırayla gösterilen nesneler, NRA tarafından ortak bağlamda karşılaşılmış kabul edilebilir; aynı kamera karesinde görünmeleri gerekmez. Arayüz, elle öğretimde sahneyi her 1–30 gösterimde kapatacak biçimde ayarlanabilir; varsayılan değer üçtür. Kaydırıcı tercihi tarayıcıda tutulur. Otomatik öğretim ayrı davranır: kararlı ve tanınmayan nesneden bir girişte en fazla üç örnek alır, nesne kadrajdan çıkınca sahneyi kapatır. Sahne sınırını değiştirmek ResNet'i veya benzerlik eşiklerini değiştirmez. [3]

| Dosya / bileşen | Saklanan bilgi |
| --- | --- |
| goz_durum.pkl | NRA durumu, isimler ve görüntü örnek belleği |
| goz_resimler/ | Kullanıcıya gösterilen küçük JPEG önizlemeler |
| goz_ornekler.f32 + .jsonl | Seçili öğretim/sorguların 2048 ham özelliği ve işlem açıklamaları |
| goz_modeli/ + kalibrasyon | Sabit model ağırlıkları ve 64 boyuta dönüşüm |
| Tarayıcı yerel depolaması | Kamera ve sahne sınırı gibi arayüz tercihleri |

Tanıma isteği yeni öğretim örneği eklemez; bununla birlikte elle yapılan sorgu, ölçüm günlüğüne özellik kaydı yazabilir. Sürekli tanıma sorguları bu günlüğe yazılmaz. Görüntünün model için kullanılan büyük kırpımı diske kaydedilmez; küçük önizleme ve özellik kayıtları yereldir. Uygulama sunucusu geri döngü adreslerini dinler. [9]

## 6. Telefon kaydı: hata neden oluştu?

Eski telefon kaydında bir NRA kavramı oluşmuş olmasına karşın farklı görünümlerin çoğu tanınmıyordu. Olası mekanizma, kanıtın göreli tanımıdır: aynı nesne genel gözlem dağılımında baskınlaştığında BACKGROUND da o nesneye benzemeye başlar. Kavramın yalnızca dar bir görünüm kümesini özetlemesi ve değişken kırpma, başka açılarda kanıtı daha da düşürebilir. Kod ve kayıt bu açıklamayla tutarlıdır; tek veri dizisi bu etkenlerin paylarını nedensel olarak ayırmaz.

Bu makale için sabit regresyon dosyasındaki 24 öğretim, kayıtlı sahne sırasıyla yeniden oynatıldı. Eski NRA kavramına atanmış yedi örnek, görüntü belleğine aktarıldı. Ardından öğretim kayıtları ve ayrı sorgu özellikleri yeniden değerlendirildi. Sorgu örneği aktarımda kullanılmadı. Aktarılan gözlem kimlikleri 4, 11, 12, 13, 14, 15 ve 16'dır. [10]

![Şekil 6. Sabit telefon kaydının yeniden oynatılması. Sütunlar eğitim geçmişindeki kayıtların yeniden tanınmasını gösterir; bağımsız test doğruluğunu göstermez. Sağdaki sorgu belleğe eklenmemiştir.](sekiller/06-telefon-regresyonu.png)

*Şekil 6. Sabit telefon kaydının yeniden oynatılması. Sütunlar eğitim geçmişindeki kayıtların yeniden tanınmasını gösterir; bağımsız test doğruluğunu göstermez. Sağdaki sorgu belleğe eklenmemiştir.*

Yalnız NRA ile eski öğretimlerden 7/24'üne known yanıtı verildi. Karma cevapta bu sayı 21/24 oldu. Ayrı sorgu, önce unknown iken sonrasında “cep telefonu” olarak döndü; en yakın örnek benzerliği 0.8184, ilk üç örnek desteği 0.8097 olarak hesaplandı. Bu değerler olcumler.json dosyasına yazıldı ve şekil doğrudan bu dosyayı üreten yeniden oynatmadan oluşturuldu.

> Yorum sınırı: Bu sorgu daha önce hata ayıklamada görülmüştür. Belleğe eklenmemesi, onu bağımsız ve hiç kullanılmamış bir değerlendirme kümesine dönüştürmez. Sonuç, belirli bir hatanın tekrar üretilebildiğini ve yeni yolun bu kayıt üzerinde çalıştığını gösterir; genel başarı oranı vermez.

Bir başka öğrenme kesintisi arayüzdeydi: NRA'nın döner örnek havuzu veya aday kotası dolunca otomatik öğretim tamamen duruyordu. Bu engelin kaldırılması, sonraki gözlemlerin aday sınamalarını ilerletebilmesini sağlar. Bu düzeltme, benzerlik belleğinin eklenmesinden ayrı bir değişikliktir. [3]

## 7. Sınırlar ve değerlendirme tasarımı

Mevcut uygulama, yeni nesne örneklerini yerel olarak ekleyebilen bir prototiptir. Genel amaçlı bir görsel anlayış sistemi, dil modeli veya fiziksel dünyayı kavrayan bir ajan olarak değerlendirilmemelidir. Sınırların çoğu, hangi bileşenin neyi öğrendiğiyle ilişkilidir.

| Sınır | Etkisi | Uygun ölçüm |
| --- | --- | --- |
| Arka plan farkıyla bölütleme | El, gölge ve zemin temsile karışabilir | Kırpma kalitesi ve arka plan değişimi |
| Sabit ResNet / kalibrasyon | Yeni kamera alanına kendiliğinden uyum sağlamaz | Kamera ve ışık bazında ayrılmış sorgular |
| Tek bileşenli NRA kavramı | Çok farklı görünümler dar veya karışık modele dönüşebilir | Görünüm çeşitliliği ve kavram çoğalması |
| Sabit benzerlik eşikleri | Benzer nesneler karışabilir; yabancı nesne kabul edilebilir | Yanlış kabul, yanlış ret ve kararsızlık |
| Adlı öğretime güven | Yanlış adla eklenen örnek nesne belleğini kirletebilir | Kontrollü yanlış etiket deneyi |
| Merkezi örnek araması | Nesne ve örnek sayısıyla hesap artar | Gecikme, bellek ve doluluk ölçümü |

### Hesap ve bellek maliyeti

C nesne, nesne başına M örnek ve D = 2048 boyut için benzerlik hesabı yaklaşık O(CMD) maliyetindedir; mevcut kod ayrıca nesne içindeki benzerlikleri sıralar. Üst sınırda 64 × 48 × 2048 float32 değer yaklaşık 24 MiB ham vektör belleği tutar. Bu hesap model ağırlıklarını, Python nesnelerini, NRA durumunu ve günlükleri içermez. Öğretimde bellek kopyası oluşturulduğundan geçici kullanım da artabilir. Günlüklerin ve bütün sistemin toplam belleği 24 MiB ile sınırlı değildir. [5, 8, 9]

### Bağımsız deney nasıl kurulmalı?

Öğretim ve sorgu dizileri ayrı çekim oturumlarından alınmalıdır; ardışık çok benzer kareler iki kümeye bölünmemelidir. Bilinen nesnelerin yeni açıları yanında, hiç öğretilmemiş ve görsel olarak yakın nesneler de sınanmalıdır. Eşik seçimi bir geliştirme kümesinde bitirilmeli, son değerlendirme kümesi daha sonra açılmalıdır. Nesne doğruluğu, yabancı nesne kabul oranı, kararsız yanıt oranı ve yüzde 50/95 gecikmeleri birlikte raporlanmalıdır.

Karşılaştırma en az üç kol içermelidir: yalnız NRA, yalnız örnek belleği ve mevcut karma öncelik. Böylece iyileşmenin yönlendirmeden mi, temsilden mi, örnek saklamadan mı kaynaklandığı ayrılabilir. NRA'nın önceki simülasyon raporlarında verilen arama eşdeğerliği ve ölçekleme sonuçları, yeni kamera uygulamasının doğruluk veya hız sonuçları olarak sunulmamalıdır. [6, 11]

## 8. Son değerlendirme ve kaynaklar

Göz uygulamasının temel yaklaşımı, görsel temsil çıkarımını yeni bilgi biriktirmeden ayırmaktır. ResNet görüntüyü sayısal bir temsile dönüştürür; NRA bu temsilin indirgenmiş biçiminden kavram grafı kurar; örnek belleği ise farklı görünümleri saklayarak nesne adlarını yakın örneklerle ilişkilendirir. İki tanıma yolu olasılıksal bir birleşimle değil, açık bir sonuç önceliğiyle bağlanır.

Bu yapı, dar bir kavramın reddettiği bazı görünümleri örnekler üzerinden tanıyabilmektedir. Buna karşılık, merkezi örnek aramasının maliyeti, sabit eşiklerin genellenebilirliği ve görüntü belleği ile NRA kimliklerinin ayrılığı devam eden tasarım konularıdır. Bir sonraki araştırma adımı, daha güçlü başarı iddiaları kurmaktan önce bağımsız çekimler üzerinde yanlış kabul ve yanlış ret davranışını ölçmektir.

### Kaynaklar ve uygulama dayanakları

[1] He, K., Zhang, X., Ren, S. ve Sun, J. (2016). Deep Residual Learning for Image Recognition. CVPR, 770–778. [Özgün makale](https://arxiv.org/abs/1512.03385). Artık bağlantı yaklaşımının kaynağı.

[2] PyTorch / Torchvision. [ResNet-50 belgeleri](https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.resnet50.html) ve [resnet.py kaynak kodu](https://github.com/pytorch/vision/blob/main/torchvision/models/resnet.py). Erişim: 16 Kasım 2026. Uygulamanın yerel model yükleme davranışı ayrıca goz.py üzerinden denetlendi.

[3] Yerel kaynak: demo_webcam/goz.html. Görüntü bölütleme, kırpma, otomatik öğretim ve sahne sınırı arayüzü.

[4] Yerel kaynak: demo_webcam/goz.py ve goz_kalibrasyon_v1.npz. Sabit ResNet çıkarımı ve 2048 → 64 dönüşümü.

[5] Yerel kaynak: demo_webcam/goz_core.py ve core.py. Karşılaşma işleme, sonuç önceliği, nicemleme, parametreler ve kalıcılık.

[6] NRA v0.1 — Temel Tasarım Sözleşmesi, sürüm 0.1.0 (15 Kasım 2026). Yerel dosya: NRA_v0.1_Sozlesme.md. Mimari ilkeler ve kavramsal sınırlar.

[7] Yerel nra paketi: graph.py, model.py, recognition.py, selection.py, learning.py, candidates.py, system.py, invariants.py ve schema.py. Olasılıksal modeller, yönlendirme, aday sınaması ve yapısal denetimler.

[8] Yerel kaynak: demo_webcam/visual_memory.py. Benzerlik, destek ve rakip farkı eşikleri; örnek kapasitesi ve adla eşleştirme.

[9] Yerel kaynak: demo_webcam/goz_server.py. HTTP uçları, geri döngü bağlantısı, öğretim/sorgu günlükleri ve kayıt akışı.

[10] Yerel regresyon: test_data/phone_regression.npz, test_learning.py ve test_api.py. Bu makalenin yeniden oynatma kodu: makale/build_article.py; ölçümleri: makale/olcumler.json.

[11] NRA v0.1 Simülasyon Raporu ve NRA_Makale.md, yerel proje belgeleri. Önceki araştırma bağlamı; bu makaledeki kamera deneyiyle aynı değerlendirme değildir.

> Yeniden üretim: demo_webcam klasöründe python makale/build_article.py komutu şekilleri, ölçümleri ve belgeleri üretir. Çalışan kullanıcı belleği okunmaz veya değiştirilmez. Kaynak dosyaların SHA-256 özetleri kaynak-surumleri.json içinde bulunur. Şekiller bu inceleme için kodla üretilmiştir.
