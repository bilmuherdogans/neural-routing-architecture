# Beyin ve Yönlendirme Benzetmesi

Bu sayfa, NRA'nın çıkış sorusunu ve bu soruyu doğuran benzetmeyi açıklar: bilgisayar ağları ile insan beyni arasında, "merkezi bir tablo yokken doğru hedef nasıl bulunur?" sorusu üzerinden kurulan benzerlik. Sayfa, makalenin 3. bölümüne dayanır ve benzetmenin **geçerli olduğu** yerleri kadar **geçerli olmadığı** yerleri de açıkça listeler. NRA beynin böyle çalıştığını iddia etmez; yalnızca ağların merkezsiz yönlendirme mantığının, adres yerine içerikle çalışan bir öğrenme modeline dönüştürülüp dönüştürülemeyeceğini sorar.

> **Yazarın açık uyarısı:** "Bu yazıda beynin böyle çalıştığını iddia etmiyoruz; yalnızca şu soruyu ciddiye alıyoruz: ağların merkezsiz yönlendirme mantığı, adres yerine içerikle çalışacak biçimde bir öğrenme modeline dönüştürülebilir mi?" (Makale, §3)

## İçindekiler

1. [Çıkış gözlemi: kırmızı araba, yeşil erik](#1-çıkış-gözlemi-kırmızı-araba-yeşil-erik)
2. [Beyin hakkında kullanılan bilgiler](#2-beyin-hakkında-kullanılan-bilgiler)
3. [Ağ ile beyin arasındaki ortak nokta](#3-ağ-ile-beyin-arasındaki-ortak-nokta)
4. [Benzetmenin geçerli olmadığı noktalar](#4-benzetmenin-geçerli-olmadığı-noktalar)
5. [Benzetmeden NRA'ya: sorulan soru](#5-benzetmeden-nraya-sorulan-soru)
6. [Benzeyen ilkeler ve benzemeyen mekanizmalar](#6-benzeyen-ilkeler-ve-benzemeyen-mekanizmalar)

---

## 1. Çıkış gözlemi: kırmızı araba, yeşil erik

Kırmızı bir araba hayal edildiğinde görüntü hemen zihinde belirir; onunla birlikte belki bir yol, bir motor sesi ya da çocukluktan bir oyuncak da akla gelir. **Yeşil bir erik ise gelmez.**

Bu sıradan olay aslında bir **ağ sorusudur**: çok sayıda birimden oluşan ve hiçbir birimin bütünü bilmediği bir yapıda, istenen bilgiye nasıl ve neden doğru biçimde ulaşılıyor?

İnternette de durum benzerdir: `abc.com` yazan kişi `xyz.org` adresine ulaşmaz, oysa yol üzerindeki hiçbir cihaz internetin tamamını bilmez. Ağ tarafının ayrıntıları için bkz. [[Ağ Temelleri|TR-Ag-Temelleri]].

## 2. Beyin hakkında kullanılan bilgiler

Makale, beyin hakkında yalnızca aşağıdaki genel bilgilere dayanır. Her birinin kaynağı [[Kaynaklar|TR-Kaynaklar]] sayfasındadır.

| Bilgi | Makaledeki ifade | Kaynak |
|---|---|---|
| Ölçek | Beyinde yaklaşık **seksen altı milyar nöron** (sinir hücresi) ve bunları birbirine bağlayan, sayıca çok daha fazla **sinaps** (bağlantı noktası) vardır | [1] Azevedo ve ark. (2009) |
| Kavramın temsili | Sinirbilimde yaygın görüşe göre bir kavram, **birlikte etkinleşen dağınık bir nöron topluluğunun örüntüsüdür**; anı ve bilgi de nöronlar arasındaki **bağlantıların gücünde** saklanır | [2] Hebb (1949) |
| Dizin fikri | Hipokampusun anılar için bir tür **dizin** görevi gördüğünü öne süren kuramlar vardır; ancak bu dizin, yönlendirme tablosu gibi satır satır okunan bir liste değildir | [3] Teyler ve DiScenna (1986) |
| Merkezin yokluğu | Bilindiği kadarıyla beyinde her kavramın yerini gösteren, veritabanı tablosuna benzer merkezi bir kayıt yoktur | — |
| Yerellik | Hiçbir nöron beynin tamamını bilmez; her nöron yalnızca bağlı olduğu komşularıyla haberleşir | — |

### "Bilgi nerede?" sorusunun iki yönü

"Araba" bilgisi bu yapının içindedir, ancak bir dosya gibi tek bir hücrede durmaz. Bu yüzden "bilgi şurada tutuluyor" demek **hem doğru hem yanlıştır**: bilgi bir yerdedir, ancak tek bir yerde değildir.

## 3. Ağ ile beyin arasındaki ortak nokta

![Şekil 5. Ağda adres, zihinde içerik hedefi belirler.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-05-network-and-mind.png)

*Şekil 5. Ağda adres, zihinde içerik hedefi belirler.*

| Özellik | İnternet | Beyin (makalenin aktardığı yaygın görüş) |
|---|---|---|
| Merkezi tablo | Yok; bütün adresleri içeren tek bir tablo bulunmaz | Bilindiği kadarıyla yok |
| Birimlerin bilgisi | Her durak yalnızca komşusunu tanır | Her nöron yalnızca bağlı olduğu komşularıyla haberleşir |
| Sonuç | Paket doğru hedefe ulaşır | Düşünce hedefine ulaşır |
| Yanlış hedef | `abc.com` yazan `xyz.org`'a ulaşmaz | "Kırmızı araba" düşüncesi "yeşil erik"e gitmez |

Ortak nokta şudur: **merkezi bir tablo yoktur, her durak yalnızca komşusunu tanır, yine de doğru hedefe ulaşılır.**

## 4. Benzetmenin geçerli olmadığı noktalar

Makale benzetmenin sınırlarını açıkça belirtir. Bu sınırlar, NRA'nın nasıl tasarlandığını da doğrudan etkiler.

| Sınır | Ağda | Zihinde |
|---|---|---|
| Hedefi ne belirler? | Bir **adres** | **İçerik** |
| Sorulan soru | "Nerede?" | "Bu özelliklere ne uyuyor?" |
| Örnek | Paket `203.0.113.80` adresine gider | "Kırmızı, tekerlekli, camlı" denince bu özelliklere uyan kavram etkinleşir |
| Numarayla çağırma | Olağan | Hiç kimse beynine "**4.817 numaralı kavramı getir**" demez |

Ek olarak:

- **Bilimsel belirsizlik:** Beynin kavramları tam olarak nasıl sakladığı ve bulduğu, sinirbilimde **hâlâ açık bir sorudur**.
- **Dizin ≠ tablo:** Hipokampus için öne sürülen "dizin" kuramı bile, yönlendirme tablosu gibi satır satır okunan bir liste anlamına gelmez.

> **Önemli noktalar**
>
> - Benzetme bir **soru kaynağıdır**, bir iddia değildir.
> - Ağda yönlendirme adrese göre, NRA'da ise **içeriğe göre** yapılır. Bu fark NRA'nın tasarımına doğrudan yansır: NRA'daki tanıma mesajının bir hedef adresi yoktur. Bkz. [[Mimari|TR-Mimari]].
> - NRA, beynin nasıl çalıştığına dair bir model olarak sunulmaz.

## 5. Benzetmeden NRA'ya: sorulan soru

Makalenin bu bölümden çıkardığı tek soru şudur:

> Ağların merkezsiz yönlendirme mantığı, **adres yerine içerikle** çalışacak biçimde bir öğrenme modeline dönüştürülebilir mi?

NRA bu soruya yanıt arayan somut bir denemedir. Ağdan alınanlar ile değiştirilenler:

| Ağdan alınan | NRA'da nasıl değiştirildi |
|---|---|
| Merkezsiz yapı, yalnızca komşularla haberleşme | Her kavram bir düğümdür; düğümler yalnızca bağlı oldukları komşularla mesajlaşır |
| Rota özeti | Zarf: düğümün altındaki kavramların bir gözleme verebileceği en yüksek puan için güvenli üst sınır |
| "Hedefe ulaşılamıyor" | "Tanımıyorum" yanıtı |
| Hedef adres | **Kaldırıldı**: tanıma mesajı içeriğine göre yönlendirilir |

Şartname de aynı temkini taşır: belge, mimarinin kendi içinde tanımlı ve simülasyona aktarılabilir olduğunu iddia eder; ölçeklenebilirliğin, öğrenme başarısının ya da bilimsel özgünlüğün kanıtlandığını ve **beynin böyle çalıştığını iddia etmez** (bkz. `docs/spec/nra-v0.1-specification.tr.md`, giriş).

## 6. Benzeyen ilkeler ve benzemeyen mekanizmalar

Proje belgelerinden `docs/article/nra-article-draft.tr.md` ("Beyinle ilişkisi ve önceki çalışmalar" bölümü), NRA ile beyin arasındaki benzerliğin **kuram düzeyinde** kaldığını ayrıca listeler.

### Benzeyen ilkeler

| İlke | NRA'daki karşılığı |
|---|---|
| İki hızlı öğrenme | Yeni deneyimin hızla kaydedilip ayrı bir süreçte pekiştirildiği fikri bellek kuramlarında da vardır; NRA'da istatistik güncellemesi hızlı, yapısal değişiklik ayrı bir adımdadır |
| Birlikte görülen bağlanır | NRA'nın çağrışım sayaçları, birlikte etkinleşen hücrelerin bağlantısının güçlenmesi fikrinin istatistik karşılığıdır |
| Merkez yok | Hiçbir düğüm ağın tamamını görmez |
| Dizin fikri | Hipokampusun içeriği değil, içeriğe giden bir dizini tuttuğunu öne süren kuram şartnamenin kaynakları arasındadır |

### Benzemeyen mekanizmalar

| NRA'da | Beyinde (yaygın görüş) |
|---|---|
| Bir kavram **tek bir düğümdür** | Bir kavram, çok sayıda hücreye dağılmış bir etkinlik örüntüsüdür |
| Arama tur tur ilerler; toplayıcı, başlıklı mesajlar ve ziyaret bütçesi kullanılır | Bunlar mühendislik araçlarıdır |
| "Tam aramayla aynı cevap" gibi bir **kesinlik güvencesi** vardır | Beyin yaklaşık ve gürültülü çalışır |
| İstatistikler **açık sayaçlardır** | — |
| v0.1 ödül ya da hata sinyali almaz (dış geri bildirim yok) | — |

> **Not:** "Beyinde paket anahtarlama" üzerine bir çalışma da şartnamenin kaynak listesindedir (Graham ve Rockmore, 2011). Bu bir hipotezdir, kanıtlanmış bir olgu değildir.

## Ayrıca bakınız

- [[Ağ Temelleri|TR-Ag-Temelleri]]
- [[Mimari|TR-Mimari]]
- [[NRA ve Yapay Sinir Ağları|TR-NRA-ve-Yapay-Sinir-Aglari]]
- [[Durum ve Sınırlılıklar|TR-Durum-ve-Sinirliliklar]]
- [[Sözlük|TR-Sozluk]]
- [[Kaynaklar|TR-Kaynaklar]]
