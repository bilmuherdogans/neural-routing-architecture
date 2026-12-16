# Kullanım Alanları

Bu sayfa, NRA'nın mimari özelliklerinin hangi tür işlerde değer sağlayabileceğini ve bunun için hangi koşulların gerektiğini özetler. İçerik makalenin 9. bölümüne dayanır. **NRA bugüne kadar bir fabrikada, bir üretim hattında ya da başka bir gerçek sahada denenmemiştir.** Elimizdeki kanıtlar simülasyonlardan ve masa başında kurulan bir kamera düzeneğinden elde edilmiştir. Aşağıda sayılanlar kanıtlanmış kullanım alanları değil, mimarinin özelliklerinin işaret ettiği **aday alanlardır**.

> **Uyarı:** Bu sayfadaki hiçbir madde bir ürün vaadi değildir. NRA araştırma aşamasında bir prototiptir (TRL 3) ve yerleşik yöntemlerden daha iyi olduğu gösterilmemiştir. Bkz. [[Durum ve Sınırlılıklar|TR-Durum-ve-Sinirliliklar]].

## İçindekiler

1. [Örnek senaryo: verinin az olduğu bir fabrika](#1-örnek-senaryo-verinin-az-olduğu-bir-fabrika)
2. [Klasik yöntem ile NRA'nın önerdiği yöntem](#2-klasik-yöntem-ile-nranın-önerdiği-yöntem)
3. [Operatörün öğretim akışı](#3-operatörün-öğretim-akışı)
4. [NRA'nın değer sağlayabileceği durumlar](#4-nranın-değer-sağlayabileceği-durumlar)
5. [Büyük eğitim verisi olmadan hangi koşullarda çalışır?](#5-büyük-eğitim-verisi-olmadan-hangi-koşullarda-çalışır)
6. [Henüz yapılmamış olanlar](#6-henüz-yapılmamış-olanlar)

---

## 1. Örnek senaryo: verinin az olduğu bir fabrika

| Durum | Ayrıntı |
|---|---|
| Ürün çeşitliliği | Üretim hattında **kırk çeşit parça** dolaşmaktadır |
| Veri | Her parça için binlerce etiketli fotoğraf toplayacak **zaman yoktur** |
| Ekip | Bu veriyi işleyecek bir **veri bilimi ekibi yoktur** |
| Değişim hızı | Hatta **her ay yeni bir parça** eklenmektedir |

## 2. Klasik yöntem ile NRA'nın önerdiği yöntem

| Adım | Klasik yöntem | NRA'nın önerdiği yöntem |
|---|---|---|
| Veri | Veri toplanır ve etiketlenir | Operatör parçayı kameraya **birkaç kez** ve birkaç farklı açıdan gösterir |
| Öğretim | Model eğitilir ve sahaya yüklenir | Operatör parçanın **adını söyler**; sistem bu parça için bir düğüm oluşturur |
| Yeni parça | Süreç **baştan başlar** | Aynı işlem yinelenir; **eski parçalar için hiçbir işlemin yeniden yapılması gerekmez** |
| Bilinmeyen parça | En yakın sınıfa atanır | Sistem **"tanımıyorum"** der ve operatöre sorar |

Bu farkın mimarideki karşılıkları: yeni kavram = yeni düğüm, eskiler değişmez; eşleşme yoksa `NO_MATCH`. Bkz. [[Mimari|TR-Mimari]] ve [[NRA ve Yapay Sinir Ağları|TR-NRA-ve-Yapay-Sinir-Aglari]].

## 3. Operatörün öğretim akışı

Makaledeki senaryonun adım listesi:

1. Operatör yeni parçayı kameranın önüne koyar.
2. Parçayı **birkaç kez** ve **birkaç farklı açıdan / uzaklıktan** gösterir.
3. Parçanın **adını söyler**.
4. Sistem bu parça için bir **düğüm** oluşturur.
5. Sonraki gösterimlerde sistem parçayı adıyla tanır.
6. Sistem tanımadığı bir parçayla karşılaştığında **"tanımıyorum"** yanıtını verir ve **operatöre sorar**.
7. Hatta yeni bir parça geldiğinde 1–4. adımlar yalnızca o parça için yinelenir.

Bugünkü kamera düzeneğinde bu akışın nasıl yapıldığı için bkz. [[Kamera Düzeneği Kullanım Kılavuzu|TR-Kamera-Duzenegi-Kullanim-Kilavuzu]].

## 4. NRA'nın değer sağlayabileceği durumlar

| Durum | Örnekler | İlgili NRA özelliği |
|---|---|---|
| **Az örnekli ve sık değişen ürün yelpazesi** | Parça, ambalaj, etiket ve takım tanıma | Yeni kavram = yeni düğüm; yeniden eğitim yok |
| **"Bilmiyorum" demenin yanlış bir karardan daha az maliyetli olduğu işler** | Ayıklama, ön eleme, operatöre yönlendirme | Tasarımın parçası olan "tanımıyorum" yanıtı |
| **Verinin kurum dışına çıkarılamadığı ortamlar** | Askerî birimler ve savunma kurumları gibi kapalı ağlarda çalışan yerler | Öğrenme cihazın üzerinde yapılır; buluta veri göndermek ya da ekran kartı kullanmak gerekmez |
| **Kararın açıklanması gereken ortamlar** | Kalite ve denetim kayıtları | "Bu karar neden verildi?" sorusunun yanıtı izlenebilir (sorgunun yolu kayıtlıdır) |
| **Sahada, uzman olmayan kişilerin öğrettiği sistemler** | Depo, laboratuvar, atölye ve eğitim amaçlı robotik | Göstererek ve ad vererek öğretim |
| **Görüntü dışındaki veriler** | Bir makinenin olağan çalışma durumunu öğrenmek | NRA görüntüyü değil sayı dizisini işler; göz yerine titreşim, ses ya da sıcaklık ölçümlerini sayıya çeviren bir algılayıcı konabilir. **Bu henüz sınanmamıştır** |

## 5. Büyük eğitim verisi olmadan hangi koşullarda çalışır?

Makaleye göre, bugünkü ölçümlerle sistem aşağıdaki koşullar sağlandığında çalışmaktadır:

| # | Koşul | Açıklama ve ölçülen durum |
|---|---|---|
| 1 | **Göz, nesneleri ayırt edebilmelidir** | NRA yalnızca gözün ürettiği sayıları görür. İki nesne bu sayılarda birbirine benziyorsa NRA da onları ayırt edemez. İlk canlı denemede **şişe ve kupa öğrenildi; kalem ise güvenilir bir kavrama dönüşemedi** |
| 2 | **Nesneye ad verilmelidir** | Kullanıcının "bu kupa" diyerek ad verdiği öğretimde, yapay sınamadaki doğruluk **%33'ten %88'e** çıkmaktadır. Sistemin ad verilmeden, kendi başına öğrenmesi ise **henüz zayıftır** |
| 3 | **Nesne birkaç farklı biçimde gösterilmelidir** | Tek bir gösterim yalnızca tek bir açıyı öğretir; nesnenin farklı açılardan ve uzaklıklardan birkaç kez gösterilmesi gerekir |
| 4 | **Kavramlar kaba ölçekte birbirinden farklı olmalıdır** | "Vida mı, somun mu?" sorusu bugün için gerçekçidir; "bu vidanın dişinde kılcal çatlak var mı?" sorusu gerçekçi değildir. İnce kusur denetimi, o kusuru görebilen özel bir göz gerektirir |

> **Önemli noktalar**
>
> - Verinin ve öğretim süresinin sınırlı olduğu ortamlar, NRA'nın **tasarlandığı** ortamlardır.
> - Sistemin bir fabrikada gerçekten çalıştığını söyleyebilmek için **sahada denenmesi gerekir; bu deneme henüz yapılmamıştır.**
> - NRA'nın başarısı gözün kalitesiyle sınırlıdır; gözün ayırt edemediğini NRA da ayırt edemez. Bkz. [[Göz, ResNet ve Bellek|TR-Goz-ResNet-ve-Bellek]].

## 6. Henüz yapılmamış olanlar

Bu sayfadaki aday alanların herhangi birinde iddiada bulunabilmek için gereken ve makalenin "Sonraki adımlar" ile "Kodu araştırmacılarla paylaşıyorum" bölümlerinde geçen işler:

- Gerçek görüntülerde, dondurulmuş göz üzerine kurulan basit yöntemlerle (örneğin en yakın komşu) doğrudan karşılaştırma.
- Çok sayıda nesneyle ve birden çok kullanıcıyla gerçek kamera sınaması.
- Ad verilmeden öğrenmenin iyileştirilmesi.
- Düğümlerin ayrı makinelere dağıtılması ve görüntü dışındaki verilerle deneme.
- Gerçek bir sahada (fabrika, üretim hattı vb.) deneme.

Ayrıntı: [[Yol Haritası ve Katkı|TR-Yol-Haritasi-ve-Katki]].

## Ayrıca bakınız

- [[Mimari|TR-Mimari]]
- [[Göz, ResNet ve Bellek|TR-Goz-ResNet-ve-Bellek]]
- [[NRA ve Yapay Sinir Ağları|TR-NRA-ve-Yapay-Sinir-Aglari]]
- [[Kamera Düzeneği Kullanım Kılavuzu|TR-Kamera-Duzenegi-Kullanim-Kilavuzu]]
- [[Sonuçlar ve Değerlendirme|TR-Sonuclar-ve-Degerlendirme]]
- [[Durum ve Sınırlılıklar|TR-Durum-ve-Sinirliliklar]]
- [[Yol Haritası ve Katkı|TR-Yol-Haritasi-ve-Katki]]
