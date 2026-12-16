# NRA ve Yapay Sinir Ağları

Bu sayfa NRA'nın klasik yapay sinir ağlarından ve büyük dil modellerinden (LLM) nasıl ayrıldığını karşılaştırma tablolarıyla açıklar: bilginin nerede durduğu, nasıl öğrenildiği, yeni kavramın nasıl eklendiği, bilinmeyen bir şeyle karşılaşıldığında ne olduğu ve kararın izlenip izlenemediği. İçerik makalenin 5. ve 8. bölümlerine dayanır. Bu karşılaştırma **"hangisi daha iyi?" sorusunun yanıtı değildir**: sinir ağlarının bugün ulaştığı başarı ortadadır; NRA ise farklı bir soruya farklı bir yoldan yaklaşan, araştırma aşamasındaki bir prototiptir.

> **Adı yanıltmasın:** Adında "sinirsel" sözcüğü geçse de NRA bir yapay sinir ağı değildir. Aradaki fark, bilginin **nerede durduğu** ve **nasıl değiştiği** sorularında ortaya çıkar.

## İçindekiler

1. [Dört benzetme](#1-dört-benzetme)
2. [Özet karşılaştırma: klasik YSA ve NRA](#2-özet-karşılaştırma-klasik-ysa-ve-nra)
3. [Eğitim ve öğrenme: YSA, LLM ve NRA](#3-eğitim-ve-öğrenme-ysa-llm-ve-nra)
4. [Klasik bir sinir ağında hazır bulunmayan özellikler](#4-klasik-bir-sinir-ağında-hazır-bulunmayan-özellikler)
5. [Sinir ağı alanındaki yakın yöntemler](#5-sinir-ağı-alanındaki-yakın-yöntemler)
6. [NRA bir LLM'in yerini almaz](#6-nra-bir-llmin-yerini-almaz)
7. [NRA düzeneğinde bir sinir ağı da var](#7-nra-düzeneğinde-bir-sinir-ağı-da-var)

---

![Şekil 7. Yapay sinir ağında bilgi ağırlıklara dağılır; NRA'da her kavram ayrı bir düğümdür.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-07-ann-vs-nra.png)

*Şekil 7. Yapay sinir ağında bilgi ağırlıklara dağılır; NRA'da her kavram ayrı bir düğümdür.*

## 1. Dört benzetme

Makale farkı dört benzetmeyle anlatır.

### 1.1 Çorba ve kütüphane — bilgi nerede?

| Yapay sinir ağı: çorba | NRA: kütüphane |
|---|---|
| Bilgi çorbadaki tuza benzer: her kaşıkta tadı vardır, ancak tuzu gösteremez ve çorbadan geri çıkaramazsınız | Her kavram rafta ayrı bir kitaptır ve bir kimliği vardır |
| "Araba" bilgisi milyonlarca ağırlığa dağılmıştır | Rafa yeni bir kitap koymak için diğer kitapları yeniden yazmak gerekmez |

### 1.2 Heykel ve şehir — yeni bir şey nasıl eklenir?

| Klasik sinir ağı: heykel | NRA: şehir |
|---|---|
| Büyük bir veri kümesiyle ve **geri yayılımla** birçok turda eğitilir ve eğitim tamamlanır | Bir şehir gibi büyür: yeni bir mahalle kurulur, girişine tabela dikilir |
| Yeni bir figür eklenmek istenirse heykelin çoğunlukla **yeniden yontulması** gerekir | Eski sokaklar yerinde kalır |
| Aksi hâlde ağ, önceden öğrendiklerinin bir bölümünü **unutabilir** [7] | İnternete yeni ağ eklendiğinde de internet yeniden başlatılmaz; yalnızca yeni rota duyurulur |

**Geri yayılım:** Hatanın çıkıştan girişe doğru geri taşınarak bütün ağırlıkların azar azar düzeltilmesi. Yeni öğrenmenin eskisini bozması olgusu literatürde "felaket düzeyinde unutma / girişim" olarak bilinir (McCloskey ve Cohen, 1989; bkz. [[Kaynaklar|TR-Kaynaklar]]).

### 1.3 Çoktan seçmeli sınav ve "adres bulunamadı" — bilinmeyenle karşılaşınca

| Standart sınıflandırıcı | NRA |
|---|---|
| Çoktan seçmeli sınava giren bir öğrenciye benzer: daha önce hiç görmediği bir nesne gösterildiğinde de **seçeneklerden birini işaretler** | **"Tanımıyorum"** yanıtı tasarımın bir parçasıdır; ağdaki **"hedefe ulaşılamıyor"** mesajının karşılığıdır |

Bilmediğini söyleyebilmek, yeni bir kavram öğrenmenin de ilk adımıdır: NRA'da tanınmayan gözlemler aday kavramların kaynağı olan havuzda birikir (bkz. [[Mimari|TR-Mimari]]).

### 1.4 Kara kutu ve traceroute — karar izlenebilir mi?

| Sinir ağı: kara kutu | NRA: traceroute |
|---|---|
| Belirli bir yanıtın **neden** verildiğini açıklamak zordur | Bir sorgunun hangi düğümlerden geçtiği, hangi dalın neden açılmadığı ve kazanan kavramın en yakın rakibinin hangisi olduğu **kayıt altına alınır** |

Bu, bir düşüncenin izlediği yolu `traceroute` komutuyla izlemeye benzer (bkz. [[Ağ Temelleri|TR-Ag-Temelleri]]).

## 2. Özet karşılaştırma: klasik YSA ve NRA

| | Klasik yapay sinir ağı | NRA |
|---|---|---|
| **Bilgi nerede?** | Bütün ağırlıklara dağılmış | Her kavram ayrı bir düğümde |
| **Nasıl öğrenir?** | Büyük veriyle, geri yayılımla, toplu eğitim | Her karşılaşmada, yerel sayaç güncellemesiyle |
| **Yeni kavram** | Çoğunlukla yeniden eğitim | Yeni düğüm; eskiler değişmez |
| **Bilmediği şey** | Yine de bir sınıf seçer | "Tanımıyorum" diyebilir |
| **İzlenebilirlik** | Zor | Sorgunun yolu adım adım görülür |
| **Olgunluk** | Onlarca yıllık, kanıtlanmış başarı | Araştırma aşamasında bir prototip |

> **Tablonun son satırı önemlidir.** Bu karşılaştırma "hangisi daha iyi?" sorusunun yanıtı değildir. Sinir ağlarının bugün ulaştığı başarı ortadadır. NRA farklı bir soruya farklı bir yoldan yaklaşmaktadır ve bu yaklaşımın değerinin **deneylerle gösterilmesi gerekir**.

## 3. Eğitim ve öğrenme: YSA, LLM ve NRA

### 3.1 Bir sinir ağı nasıl eğitilir?

1. Binlerce, çoğu zaman milyonlarca örnek toplanır.
2. Ağ her örnek için bir tahmin üretir.
3. Hata hesaplanır ve geri yayılımla **bütün ağırlıklar** küçük miktarlarda düzeltilir.
4. İşlem, veri kümesinin üzerinden **defalarca geçilerek** yinelenir.
5. Eğitim tamamlandığında ağırlıklar **dondurulur** ve model kullanıma alınır.
6. Yeni bir sınıf eklenmek istendiğinde çoğunlukla modelin **yeniden eğitilmesi** ya da **ince ayar** (fine-tuning: eğitilmiş ağın yeni veriyle kısa bir süre daha eğitilmesi) gerekir.

### 3.2 Büyük dil modelleri (LLM)

- LLM'ler (Large Language Model) aynı yöntemin **çok büyük ölçekte** uygulanmış hâlidir: milyarlarca ağırlık, internet ölçeğinde metin ve veri merkezlerinde haftalarca süren bir eğitim.
- Modelin öğrendiği görev **"sıradaki sözcük parçasını tahmin etmek"**tir; dil, bilgi ve akıl yürütme becerisi bu görevin yan ürünü olarak ortaya çıkar.
- Eğitim tamamlandıktan sonra ağırlıklar kullanım sırasında **değişmez**; bir sohbette modele söylenen bilgi yalnızca o sohbetle sınırlı kalır.

### 3.3 NRA'da öğrenme

- Her karşılaşmada yalnızca **ilgili düğümün sayaçları** güncellenir (sayım, toplam, kareler toplamı). Geri yayılımla eğitilen ağırlık yoktur.
- Yeni kavram, yeni bir düğüm olarak eklenir; eski düğümlere dokunulmaz.
- Öğrenme ve kullanım aynı anda olur: sistem çalışırken öğrenir.

Ayrıntı: [[Mimari|TR-Mimari]] (iki hızlı öğrenme) ve [[Göz, ResNet ve Bellek|TR-Goz-ResNet-ve-Bellek]] (düğümde tutulanlar).

### 3.4 Üçlü karşılaştırma tablosu

| | Sinir ağı eğitimi | LLM eğitimi | NRA'da öğrenme |
|---|---|---|---|
| **Ne değişir?** | Bütün ağırlıklar | Milyarlarca ağırlık | Yalnızca ilgili düğümün sayaçları |
| **Ne kadar veri?** | Sıfırdan eğitimde sınıf başına yüzlerce, binlerce örnek | İnternet ölçeğinde metin | İlk denemede kavram başına birkaç gösterim (adı söylenerek); **sistematik ölçüm henüz yapılmadı** |
| **Ne zaman öğrenir?** | Kullanımdan önce, ayrı bir eğitim aşamasında | Kullanımdan önce | Kullanım sırasında, her karşılaşmada |
| **Donanım** | Çoğunlukla ekran kartı | Veri merkezi | Sıradan bir bilgisayar |
| **Yeni bir şey eklemek** | Yeniden eğitim ya da ince ayar | Yeniden eğitim, ince ayar ya da dışarıdan belge vermek | Yeni bir düğüm; eskilere dokunulmaz |
| **Yapabildiği** | Sınıflandırma, algılama, kestirim | Dil üretme, akıl yürütme, kod yazma | Kavram öğrenme ve tanıma |

## 4. Klasik bir sinir ağında hazır bulunmayan özellikler

| Özellik | NRA'da | Klasik sinir ağında |
|---|---|---|
| **Kavramın kimliği** | "Kupa" bilgisi doğrudan gösterilebilir, içeriği incelenebilir, kaç kez görüldüğü okunabilir | Son katmanda kupa sınıfına ait ağırlıklar bulunur, ancak kupayı kupa yapan bilgi önceki katmanların tamamına dağılmıştır |
| **Tek bir kavramı silmek ya da düzeltmek** | Yanlış öğrenilmiş bir kavram için ilgili düğümü kaldırmak yeterlidir; diğer kavramlar etkilenmez | Tek bir sınıfı "unutturmak" başlı başına bir araştırma konusudur |
| **Kanıt miktarını bilmek** | Her düğüm kaç gözleme dayandığını bilir; iki kez görülmüş bir kavramla iki yüz kez görülmüş bir kavram aynı güven düzeyiyle yanıt vermez | — |
| **Tasarımın parçası olan "tanımıyorum"** | Eşleşme yoksa gözlem bir sınıfa zorla atanmaz | Yine de bir sınıf seçilir |
| **Eğitim ve kullanımın ayrı olmaması** | Sistem çalışırken öğrenir; yeniden eğitip yeniden yükleme adımı yoktur | Eğitim ve kullanım ayrı aşamalardır |
| **Kararın izi** | Sorgunun hangi düğümlerden geçtiği ve hangi dalın neden açılmadığı kayıt altındadır | Kara kutu |

## 5. Sinir ağı alanındaki yakın yöntemler

Sinir ağı alanında da bu eksikleri gidermeyi amaçlayan yöntemler vardır:

| Yöntem | Hedeflediği eksik |
|---|---|
| Örnek tabanlı öğrenme | Kavramın örneklerle açıkça temsil edilmesi |
| Az örnekle öğrenme (few-shot) | Az veriyle yeni sınıf öğrenme |
| Açık küme tanıma (open-set) | Bilinmeyeni "bilinmiyor" olarak ayırma |
| Sürekli öğrenme (continual) | Eskiyi unutmadan yeni öğrenme |

> **NRA'nın farkı**, bu özellikleri sonradan eklenen çözümler olarak değil, **mimarinin temel kuralları** olarak ele almasıdır. Bu farkın ölçülebilir bir kazanç sağlayıp sağlamadığı henüz gösterilmemiştir; dondurulmuş bir göz üzerine kurulan basit yöntemlerle (örneğin en yakın komşu) doğrudan karşılaştırma, makalenin "sonraki adımlar" listesindedir. Bkz. [[Durum ve Sınırlılıklar|TR-Durum-ve-Sinirliliklar]].

## 6. NRA bir LLM'in yerini almaz

> **Önemli noktalar**
>
> - NRA, bir LLM'in yerini alacak bir sistem **değildir**. Cümle kurmaz, soru yanıtlamaz ve metin özetlemez.
> - Çok daha dar bir görevi yerine getirir: **gördüklerinden kavramlar oluşturur** ve sonraki bir gözlemin hangi kavrama ait olduğunu ya da **hiçbirine ait olmadığını** bildirir.
> - Bir LLM gücünü çok büyük veriden alır. NRA'nın sorusu bunun tam tersidir: **büyük veri ve ayrı bir eğitim aşaması olmadan, sistem çalışırken ne kadarı öğrenilebilir?**
> - NRA'nın yerleşik yöntemlerden daha iyi olduğu gösterilmemiştir.

## 7. NRA düzeneğinde bir sinir ağı da var

NRA'nın kameralı deneme düzeneğinde görüntüyü sayılara çevirmek için önceden eğitilmiş ve dondurulmuş bir sinir ağı (ResNet-50) kullanılır. Bu bir çelişki değildir: ResNet **algılar**, NRA **öğrenir ve tanır**. Ayrıntı: [[Göz, ResNet ve Bellek|TR-Goz-ResNet-ve-Bellek]].

## Ayrıca bakınız

- [[Mimari|TR-Mimari]]
- [[Göz, ResNet ve Bellek|TR-Goz-ResNet-ve-Bellek]]
- [[Beyin ve Yönlendirme Benzetmesi|TR-Beyin-ve-Yonlendirme-Benzetmesi]]
- [[Kullanım Alanları|TR-Kullanim-Alanlari]]
- [[Durum ve Sınırlılıklar|TR-Durum-ve-Sinirliliklar]]
- [[Sözlük|TR-Sozluk]]
- [[Kaynaklar|TR-Kaynaklar]]
