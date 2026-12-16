# Göz, ResNet ve Bellek

Bu sayfa, NRA'nın kameralı deneme düzeneğinde iki soruyu yanıtlar: (1) Düzenekte neden bir sinir ağı (ResNet-50) var ve görevi ne? (2) Bir kavram öğrenildiğinde bu bilgi nerede, hangi biçimde duruyor ve program kapanınca ne oluyor? İçerik makalenin 6. ve 7. bölümlerine, ayrıntılar `apps/webcam-demo/` ve `src/nra/` kodundaki açıklamalara dayanır. Kısaca: **ResNet algılar, NRA öğrenir ve tanır**; öğrenilen şey bir resim değil, kavram düğümünün kendi içinde tuttuğu küçük bir sayaç ve toplam özetidir.

## İçindekiler

1. [ResNet'in görevi: göz](#1-resnetin-görevi-göz)
2. [Görüntüden 64 sayıya](#2-görüntüden-64-sayıya)
3. [Göz değiştirilebilir bir parçadır](#3-göz-değiştirilebilir-bir-parçadır)
4. [Bir kupa öğrenildi: bilgi nerede?](#4-bir-kupa-öğrenildi-bilgi-nerede)
5. [Bir kavram düğümünde tutulanlar](#5-bir-kavram-düğümünde-tutulanlar)
6. [Kupa yeniden gösterildiğinde](#6-kupa-yeniden-gösterildiğinde)
7. [Kalıcılık: program kapanınca ne olur?](#7-kalıcılık-program-kapanınca-ne-olur)
8. [Dosya boyutları ve donanım](#8-dosya-boyutları-ve-donanım)
9. ["Merkezsiz" ne demek, ne demek değil?](#9-merkezsiz-ne-demek-ne-demek-değil)

---

## 1. ResNet'in görevi: göz

NRA'nın kameralı deneme düzeneğinde bir yapay sinir ağı da bulunur: **ResNet-50** [6]. Bu ağ, görüntü tanıma amacıyla milyonlarca fotoğrafla önceden eğitilmiş, **50 katmanlı** ve yaygın olarak kullanılan bir ağdır. İki bileşenin görevi birbirinden ayrı olduğu için bu bir çelişki değildir.

![Şekil 8. ResNet algılar, NRA öğrenir ve tanır.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-08-resnet.png)

*Şekil 8. ResNet algılar, NRA öğrenir ve tanır.*

### Ağ kartı benzetmesi

| Ağ kartı | ResNet (göz) |
|---|---|
| Kablodaki elektrik sinyalini alır ve bitlere çevirir | Kameradan gelen görüntüyü alır ve 2048 sayıya çevirir (düzenek bu sayıyı 64'e indirir) |
| Paketin nereye gideceğine **karar vermez** | Görüntünün hangi kavrama ait olduğuna **karar vermez** |

### Kullanılan ResNet'in özellikleri

| Özellik | Durum |
|---|---|
| Eğitim | Hazır eğitilmiş (kod açıklamasına göre ImageNet'te) |
| Ağırlıklar | **Dondurulmuş**; düzenek çalışırken değişmez |
| Son sınıflandırma katmanı | **Çıkarılmış**; nesnelere ad veren katman yok |
| "Bu bir kupadır" der mi? | Hayır |
| Gösterilen nesnelerden öğrenir mi? | Hayır |

### Görev paylaşımı

| Bileşen | Yaptığı |
|---|---|
| **Göz (ResNet-50)** | Görüntüyü sayılara çevirir |
| **NRA** | Kavramı oluşturur, hangi gözlemin hangi kavrama ait olduğuna karar verir, "tanıyorum" ya da "tanımıyorum" yanıtını verir |

## 2. Görüntüden 64 sayıya

`apps/webcam-demo/eye.py` dosyasının açıklamasına göre işlem hattı:

1. Kırpılmış nesne görüntüsü **224×224** boyutuna getirilir.
2. ResNet-50 (sınıflandırıcı katmanı çıkarılmış) görüntüyü **2048 sayıya** çevirir.
3. Bu vektör birim uzunluğa ölçeklenir.
4. **Sabit bir izdüşümle** (sınıflandırıcı ağırlıklarının ilk ana bileşenleri; 64×2048) **64 sayıya** indirilir.
5. Sabit merkez ve ölçekle standartlaştırılır.

NRA'ya **yalnızca bu 64 sayı** gider; NRA'nın kendisi (`nra` paketi) değişmez. Görmeyi NRA öğrenmez: görmeyi hazır model yapar, NRA onun verdiği sayıların üstünde kavram kurar. Kod açıklamasına göre görüntü diske yazılmaz ve bilgisayardan çıkmaz.

> **Not:** İzdüşümün kalibrasyonu, kod açıklamasına göre gerçek kamera verisiyle değil, yerel örnek görüntülerden üretilen vekil gösterimlerle hesaplanmıştır.

## 3. Göz değiştirilebilir bir parçadır

| Sürüm | Göz | NRA'ya giden |
|---|---|---|
| İlk sürüm | ResNet **yoktu**; görüntüden çıkarılan basit ölçümler (renk payı, parlaklık, büyüklük, kenar yoğunluğu gibi) | **8 sayı** |
| Bugünkü "gerçek göz" denemesi | Dondurulmuş ResNet-50 + sabit izdüşüm | **64 sayı** |

> **Önemli noktalar**
>
> - Gözün kalitesi sonucu **doğrudan** etkiler: iyi bir göz NRA'nın işini kolaylaştırır; **zayıf bir gözün ayırt edemediği nesneleri NRA da ayırt edemez.**
> - NRA görüntüyü değil, **sayı dizisini** işler. Bu nedenle göz yerine başka bir algılayıcı (titreşim, ses, sıcaklık) konulabileceği düşünülmektedir; bu henüz sınanmamıştır. Bkz. [[Kullanım Alanları|TR-Kullanim-Alanlari]].
> - Şartname de algılayıcıyı NRA'nın dışında tanımlar: "NRA ham görüntü işlemez" (`docs/spec/nra-v0.1-specification.tr.md`, §2.1).

## 4. Bir kupa öğrenildi: bilgi nerede?

Senaryo: Kameraya bir kupa gösterildi, adı söylendi ve sistem bu kavramı öğrendi. Ertesi gün aynı kupa gösterildiğinde sistem "kupa" yanıtını veriyor.

Akla gelen sorular: Merkezi bir veritabanı yoksa bu bilgi nerede duruyor? Kupanın resmi bir yerde saklanıp yeni görüntüyle mi karşılaştırılıyor?

**Yanıt: Resimler karşılaştırılmıyor.**

| İfade | Anlamı | Anlamı değil |
|---|---|---|
| "Merkezi tablo yok" | Bütün kavramları tek yerde eşleştiren bir kayıt yok | "Hiçbir şey saklanmıyor" |
| Ağdaki karşılığı | Yönlendiricilerin de belleği vardır; bulunmayan şey, bütün internetin tek bir yerde tutulan listesidir | — |
| NRA'daki karşılığı | Saklanan bilgi vardır; bulunmayan şey, **"şu resim = kupa"** biçiminde eşleştirme yapan merkezi bir kayıt tablosudur | — |

![Şekil 9. Öğrenilen şey bir resim değil, kupa düğümünün kendi içinde tuttuğu küçük bir özettir.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-09-where-is-the-mug.png)

*Şekil 9. Öğrenilen şey bir resim değil, kupa düğümünün kendi içinde tuttuğu küçük bir özettir.*

## 5. Bir kavram düğümünde tutulanlar

Göz kupanın görüntüsünü 64 sayıya çevirir. Bu sayılar "kupa" düğümüne ulaşır ve düğüm kendi sayaçlarını günceller. Bir kavram düğümünde tutulan bilgilerin tamamı:

| Düğümde tutulan | Ne işe yarar | Şartname / kod alanı |
|---|---|---|
| **Karşılaşma sayısı** | Kavramın kaç kez görüldüğünü ve kanıtın ne kadar güçlü olduğunu gösterir | `count` ([`stats.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/stats.py)) |
| **Her özellik için toplam ve kareler toplamı** | Ortalama ve yayılım bu değerlerden hesaplanır: kupanın genellikle nasıl göründüğünü ve görünümünün ne kadar değiştiğini verir | `s1`, `s2` (`exclusive_stats`, `aggregate_stats`) |
| **Doğum önseli** | Kavram ilk oluştuğunda onun hakkında varsayılan başlangıç bilgisi | `birth_prior` ([`model.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/model.py)) |
| **Zarf** | Ebeveyn düğüme duyurulan özet; yönlendirme bununla yapılır | `envelope` ([`envelope.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/envelope.py)) |
| **Yerel yönlendirme tablosu** | Yalnızca kendi çocuklarının özetleri | `routing_table` ([`indexing.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/indexing.py)) |
| **Bağlantı sayaçları** | Her bağlantı için iki sayı: kaç kez denendi, kaç kez işe yaradı | `LinkCounter` ([`graph.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/graph.py)) |
| **En çok 64 örnek gözlem** | Sayı olarak saklanan örnekler; kavramın bölünmesi ya da birleşmesi gerekirse kullanılır | `active_sample`, `reservoir_quota = 64` ([`memory.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/memory.py)) |
| **En çok 20 olay kaydı** | Kavramın en son ne zaman ve hangi sahnede görüldüğünü kaydeder | `episodes`, `episode_capacity = 20` ([`memory.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/memory.py)) |

> **Önemli noktalar**
>
> - Bu listede **geri yayılımla eğitilmiş ağırlık yoktur**; tutulan değerlerin tamamı **sayaç ve toplamdır**.
> - Yeni bir gözlem geldiğinde değerleri ilgili sayaçlara eklenir.
> - Ad ("kupa"), düğümün kimliğine eklenmiş bir **etikettir**; kimliğin kendisi anlamsız ve kalıcı bir numaradır.
> - Şartnameye göre istatistikler örnekten değil sayaçlardan gelir; örnek silinse de istatistik bozulmaz (§10.2).

Kodda sayaçlar tam sayıdır: `stats.py` açıklamasına göre boyut başına üç tam sayı sayaç tutulur (`n`, `s1`, `s2`) ve bütün işlemler tam sayı olduğu için ekleme/çıkarma sırası sonucu değiştirmez.

## 6. Kupa yeniden gösterildiğinde

1. Göz, 64 sayıdan oluşan **yeni bir dizi** üretir.
2. Bu sayılar ağa girer ve zarflara göre yönlendirilerek **kupa düğümüne ulaşır** (bkz. [[Mimari|TR-Mimari]]).
3. Düğüm şu soruyu yanıtlar: *Bu sayılar, hiçbir kavrama ait olmayan sıradan bir görüntüye kıyasla benim ortalamama ve yayılımıma belirgin biçimde daha iyi uyuyor mu?*
4. Uyuyorsa yanıt **"kupa"**, uymuyorsa **"tanımıyorum"** olur.

Sistem tek bir kupa görüntüsünü **ezberlemez**; kupanın genellikle nasıl göründüğünün ve görünümünün ne kadar değiştiğinin özetini tutar. Bu sayede kupa biraz farklı bir açıdan gösterildiğinde de tanınabilir. (Teknik olarak bu karşılaştırma, kavramın öngörü dağılımı ile arka plan dağılımı arasındaki log-olabilirlik oranıdır ve tanıma eşiğiyle karşılaştırılır.)

## 7. Kalıcılık: program kapanınca ne olur?

**Bilgi silinmez.** Bugünkü düzenekte durum şöyledir:

| Aşama | Ne olur |
|---|---|
| **Çalışırken** | Bütün düğümler bilgisayarın belleğinde (RAM) tutulur. Tanıma ve öğrenme bellekte yapılır |
| **Her gösterimden sonra** | Ağın tamamı diskte **tek bir dosyaya** yazılır (`durum.pkl`) |
| **Yeniden açıldığında** | Program bu dosyayı okur ve kaldığı yerden devam eder |
| **Dosya silinirse** | Sistem hiçbir şey bilmeden, **sıfırdan** başlar |
| **Dosya başka bilgisayara kopyalanırsa** | Aynı kod sürümüyle, öğrenilenler de o bilgisayara taşınır |

### Atomik yazma

1. Durum önce **geçici bir dosyaya** yazılır.
2. Ardından bu dosya **asıl dosyanın yerine konur** (kodda `os.replace`).
3. Sonuç: yazma sırasında elektrik kesilse bile **önceki kayıt bozulmaz**.

### Zorla kapatma sınaması

Program zorla kapatılıp yeniden açılarak sınanmıştır: **kavramlar, adlar ve verilen yanıtlar birebir aynı kalmıştır.**

> **Dosya adı hakkında not:** Makale durum dosyasını `durum.pkl` olarak adlandırır. Kodda 8 sayılık ilk düzenek `apps/webcam-demo/durum.pkl`, ResNet gözüyle çalışan düzenek ise ayrı bir dosya olan `goz_durum.pkl` kullanır; iki düzeneğin belleği birbirinden ayrıdır. Yazma yöntemi (geçici dosya + yerine koyma) ikisinde de aynıdır.

### Önizleme resimleri

Düzenek, kavramları ekranda gösterebilmek için küçük **önizleme resimlerini ayrı bir klasörde** tutar. Bu resimler:

- NRA'nın parçası **değildir**,
- tanımada **kullanılmaz**,
- silinmeleri tanımayı **etkilemez**.

## 8. Dosya boyutları ve donanım

Dosya küçüktür, çünkü içinde görüntü bulunmaz:

| Durum | Dosya boyutu |
|---|---|
| İlk gösterimden sonra | **88 KB** |
| 48 gösterimden sonra | **114 KB** |
| Yapay veriyle yapılan 20.000 gösterimden sonra | **4–5 MB** |

**Donanım:** Düzenek, **ekran kartı bulunmayan sıradan bir bilgisayarda** çalışmaktadır.

Düzeneğin kurulumu ve kullanımı için bkz. [[Kamera Düzeneği Kullanım Kılavuzu|TR-Kamera-Duzenegi-Kullanim-Kilavuzu]].

## 9. "Merkezsiz" ne demek, ne demek değil?

> **Sınır:** "Merkezsiz" sözcüğü bugün **donanımı değil, mimariyi** tanımlar.

| Merkezsiz olan | Merkezsiz olmayan (bugün) |
|---|---|
| Karar verme biçimi: hiçbir düğüm ağın tamamını görmez | Düğümler tek bir bilgisayarda, tek bir programın içinde çalışan bir simülasyonun parçalarıdır |
| Hiçbir işlem bütün kavramları taramaz | Hepsi tek bir dosyaya yazılır |
| Her düğüm yalnızca kendi durumunu ve komşularının özetini bilir | — |

Bu yapı, düğümlerin ileride **ayrı makinelere dağıtılmasına uygundur**; ancak bu **henüz yapılmamıştır** (makalenin "sonraki adımlar" listesinde yer alır; bkz. [[Yol Haritası ve Katkı|TR-Yol-Haritasi-ve-Katki]]).

## Ayrıca bakınız

- [[Mimari|TR-Mimari]]
- [[NRA ve Yapay Sinir Ağları|TR-NRA-ve-Yapay-Sinir-Aglari]]
- [[Kamera Düzeneği Kullanım Kılavuzu|TR-Kamera-Duzenegi-Kullanim-Kilavuzu]]
- [[Kullanım Alanları|TR-Kullanim-Alanlari]]
- [[Durum ve Sınırlılıklar|TR-Durum-ve-Sinirliliklar]]
- [[Sözlük|TR-Sozluk]]
- [[Kaynaklar|TR-Kaynaklar]]
