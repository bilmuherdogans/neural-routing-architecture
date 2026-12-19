# Kamera Düzeneği Kullanım Kılavuzu

Bu sayfa, `apps/webcam-demo/` klasöründeki kamera düzeneğiyle NRA'ya nesne öğretmeyi ve öğrendiğini sınamayı adım adım anlatır. Düzenekte iki ayrı sunucu vardır: sekiz renk/şekil sayısıyla çalışan eski deney (kapı 8765) ve hazır eğitilmiş ResNet-50 modelini "göz" olarak kullanan sürüm (kapı 8766). Nesne öğretmek için önerilen sürüm 8766'dır. Her şey yerel bilgisayarda çalışır; kamera görüntüsü bilgisayardan çıkmaz. Düzenek bir araştırma prototipidir: ekrandaki sonuçlar tek kişinin masa başı denemelerinden gelir ve genel bir doğruluk garantisi değildir.

Kaynaklar: [`apps/webcam-demo/README.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/README.md), [`docs/guides/webcam-trial-guide.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/guides/webcam-trial-guide.tr.md), `apps/webcam-demo/eye.html`, `apps/webcam-demo/index.html`, `apps/webcam-demo/eye_server.py`.

---

## 1. İki sunucu: hangisini açmalıyım?

> **NRA'yı denemek için Göz düzeneğini (ResNet-50) kullanın: `apps/webcam-demo` klasöründe `python eye_server.py` (ya da `start.cmd` dosyasını çift tıklayın), sonra http://localhost:8766 adresini açın.** 8765 kapısındaki sekiz sayılık düzenek kayıt için tutulan eski bir deneydir; deneme için onu kullanmayın.

| | Sekiz sayılık göz | Gerçek göz (önerilen) |
|---|---|---|
| Sunucu | `apps/webcam-demo/server.py` | `apps/webcam-demo/eye_server.py` |
| Adres | `http://localhost:8765` | `http://localhost:8766` |
| Sayfa | `index.html` | `eye.html` |
| Göz | Tarayıcı nesneyi 8 sayıya indirir (renk, parlaklık, büyüklük, uzunluk oranı, doluluk, kenar yoğunluğu, renk çeşitliliği) | ResNet-50 kırpılmış görüntüyü 2048 sayıya çevirir; düzenek bunu 64 sayıya indirir |
| Cevabı kim verir | NRA | Ekrandaki ana cevabı **örnek belleği** verir; NRA'nın kendi cevabı `[NRA: …]` notu olarak yanında görünür |
| Bellek dosyası | `apps/webcam-demo/durum.pkl` | `apps/webcam-demo/goz_durum.pkl` |
| Kavram resimleri | `apps/webcam-demo/resimler/` | `apps/webcam-demo/goz_resimler/` |
| Aynı anda sınanan aday | en çok 8 | en çok 64 |
| Deney modu | yok | var |

- İki sunucu birbirinden bağımsızdır. Birinde öğrettiğiniz şey ötekinde yoktur.
- İkisi aynı anda açık kalabilir; kapıları farklıdır.
- Sunucular yalnızca bu bilgisayardan erişilebilir (`127.0.0.1` / `::1`; `eye_server.py` başka adresten gelen isteği reddeder).
- Gerçek gözde "cevabı örnek belleği verir" ayrıntısı için: [[Göz, ResNet ve Bellek|TR-Goz-ResNet-ve-Bellek]] ve kanıt kaydı [B-04], [K-22] (`docs/management-review/NRA_EVIDENCE_REGISTER.md`).

## 2. Başlatma

Önce kurulumu yapın: [[Kurulum ve Testler|TR-Kurulum-ve-Testler]]. Gerçek göz için `numpy`, `scipy`, `torch`, `torchvision`, `Pillow` ve üst klasördeki `nra` paketi gerekir. Model ağırlıkları depoda yoktur; `apps/webcam-demo/eye_model/resnet50-0676ba61.pth` yoluna indirmeniz gerekir (kök `README.md` bağlantıyı verir). Kalibrasyon dosyası `eye_calibration_v1.npz` depodadır.

**Windows'ta:** `apps/webcam-demo` klasöründeki `start.cmd` dosyasını çift tıklayın. Bu dosya `python eye_server.py` komutunu çalıştırır.

**Komut satırında:**

```bash

**Arayüz dili.** İki sayfanın da sağ üstünde dil seçici vardır: Türkçe, English, Deutsch, Français, Español, 中文, العربية (sağdan sola), 日本語. Seçim tarayıcıda hatırlanır. Yalnızca görünüm değişir: öğrettikleriniz, bellek ve sunucu her dilde aynıdır; yazdığınız adlar yazdığınız gibi gösterilir.
cd apps/webcam-demo
python eye_server.py        # gerçek göz  -> http://localhost:8766
python server.py            # sekiz sayı  -> http://localhost:8765
```

1. Sunucu "hazır" deyince tarayıcıda adresi açın. Gerçek gözün açılması birkaç saniye sürer (model yüklenir).
2. Sunucu penceresini kapatmayın. Kapatırsanız sayfa "Sunucuya ulaşılamadı" der.
3. HTML dosyasını doğrudan (çift tıklayarak) açmayın; her zaman `localhost` adresini kullanın.
4. Kod değiştiyse sunucuyu `Ctrl+C` ile kapatıp yeniden başlatın, sonra sayfayı yenileyin.

## 3. İlk öğretim (adım adım, 8766)

8766'da **Ne yapmak istiyorsun?** başlığının altındaki üç kart sayfanın ne yapacağını seçer: **Öğret** yalnızca siz düğmeye basınca örnek kaydeder; **Tanı** kadraja gireni sürekli söyler ve hiçbir şey kaydetmez; **Kendi kendine öğren** tanımadıklarını da kendisi kaydeder. Kart seçmek bir şey başlatmaz: **Tanı** ve **Kendi kendine öğren**, yeşil düğmeye (**Tanımayı başlat** ya da **Öğrenmeyi başlat**) basınca çalışır; kırmızıya dönen aynı düğmeyle durur. Aynı düğme kamera görüntüsünün üstünde de vardır; çalışırken orada kırmızı noktalı bir etiket görünür. Aşağıdaki adımlarda **Öğret** kartı seçili kalsın.

1. **Kamerayı aç**'a basın ve tarayıcının kamera iznini verin. Birden fazla kamera varsa **Kamerayı değiştir** ile seçin.
2. Sabit ışık ve sade, tek renk bir arka plan kullanın.
3. Kadrajı boşaltın. **Boş arka planı kaydet**'e basın. Sayfa nesneyi bu boş görüntüden farka bakarak bulur.
4. Nesneyi gösterin. Görüntüde **maviye boyanan bölge** nesneyi kaplamalı. Kolunuz ve gölgeniz bu bölgenin dışında kalsın.
5. Mavi bölge nesneyi kaplamıyorsa ya da zemine taşıyorsa **Ayarlar** bölümündeki **Mavi alan** sürgüsünü oynatın: sağa kaydırınca alan daralır, sola kaydırınca genişler.
6. **Nesnenin adı** alanına bir ad yazın (örneğin `kupa`).
7. **Göster ve öğret**'e en az 3 kez basın. Her basışta nesneyi biraz çevirin ya da kaydırın. Aynı adla 6–10 farklı açı, mesafe ve görünüm öğretmek önerilir.
8. Başka bir nesneye geçerken adı değiştirin. Eski bir nesneyi geliştirmek için onun adını yeniden yazın ya da nesne kartındaki **Bu nesneye örnek ekle** düğmesini kullanın.

Notlar:

- Üç örnek alt sınırdır; her açıdan tanıma garantisi değildir.
- **Ayarlar** → **Sahne** bölümünde sahne başına öğretim sayısını 1–30 arasında seçebilirsiniz (varsayılan 3). Değer tarayıcıda hatırlanır.
- **Sahneyi kendiliğinden kapat** kutusu işaretliyse sahneler kendiliğinden kapanır. Kaldırırsanız **Sahneyi şimdi kapat** ile elle kapatırsınız.
- **Varsayılana dön** düğmesi ayarı ilk değerine getirir.
- Bir derste tek kamera kullanın. Aynı nesne farklı kameralarda farklı sayılar üretir.

## 4. Tanıma ve sınama

- **Bu ne?** yalnızca sorar; hiçbir şey öğretmez. 8766'da **Öğret** kartının altındadır; **Tanı** kartı aynı işi düğmesiz yapar.
- **Göster ve öğret** ile sınamayın: her soru aynı zamanda bir ders olur ve sonucu kirletir.
- Olası cevaplar:

| Cevap | Anlamı |
|---|---|
| "Tanıyorum: kupa" | Tek ve açık bir eşleşme var |
| "Emin değilim: A olabilir, ama B de yakın" | İki kavram arasında kaldı; yanlış öğrenmemek için bu karşılaşmayı hiçbirine yazmaz |
| "Tanımıyorum" | Hiçbir kavrama yeterince benzemiyor. Dersin başında normaldir |
| `[NRA: …]` notu (8766) | NRA'nın kendi cevabı; ana cevap örnek belleğinden gelir |
| "tanıyorum (geçici)" (8766) | 0.2 uzantısı P3: NRA üç tutarlı gösterimden sonra geçici kavramı bildirir; birkaç gösterim daha kalıcı yapar |

Sınavı tekrarlanabilir kılmak için her soruyu üçer kez sorun ve "3'te kaç doğru" diye not edin.

## 5. Ad vermek

- Gerçek gözde (8766) yazdığınız ad NRA'ya "aynı şey" işareti olarak gider (0.2 uzantısı P2). Aynı adla öğretilen görüntüler tek kavramda toplanır. Bir NRA kavramına sonradan aynı adı verirseniz iki kavram birleşir.
- Ad alanı boşsa benzer görüntüler kendiliğinden gruplanır. Sonra **Öğrettiğin nesneler** bölümünden ad verebilirsiniz.
- Sekiz sayılık sayfada (8765) ad yalnızca sayfadaki bir etikettir. Kavram doğduktan sonra **Kavramlar** kutusunda o satıra adını yazarsınız. Aynı nesneden iki kavram doğduysa ikisine aynı adı verebilirsiniz.
- Ad vermenin etkisi ölçüldü: sentetik 48 nesnelik sınavda NRA'nın doğruluğu adlı öğretimde 0,333'ten 0,875'e çıktı, adsız öğretimde çıkmadı. Ayrıntı: [[Sonuçlar ve Değerlendirme|TR-Sonuclar-ve-Degerlendirme]].

## 6. Sürekli tanıma ve kendiliğinden öğrenme

| | 8766 sayfasında | 8765 sayfasında |
|---|---|---|
| Sürekli tanıma | **Tanı** kartı | **Sürekli bak** kutusu |
| Kendiliğinden öğrenme | **Kendi kendine öğren** kartı | **Tanımadığını kendiliğinden öğren** kutusu |

**Sürekli tanıma:**

1. Kartı seçip **Tanımayı başlat**'a basın (8766) ya da kutuyu işaretleyin (8765). Kadraja giren nesneye yaklaşık bir saniye içinde, düğmesiz bir etiket yazılır.
2. Yeşil etiket tanıdı, kehribar "emin değilim", koyu "tanımıyorum" demektir.
3. Bu kip yalnızca sorar; hiçbir şey öğretmez.

**Kendiliğinden öğrenme** (yalnızca sürekli tanıma açıkken):

1. Her açılışta kapalı başlar; siz açarsınız. 8766'da **Öğrenmeyi başlat**'a basın; **Öğrenmeyi durdur**'a basana kadar köşedeki etikette **Öğreniyor** yazar. Düğmenin üstünde her gösterişte kaç görüntü kaydedileceğini seçersiniz: 1–20, varsayılan 10; çalışırken de değiştirilebilir. Üç görüntüden sonra nesne zaten tanınır; bundan sonra yalnızca o gösterişte öğrenmeye başladığı nesneyi öğrenmeyi sürdürür, önceden bildiğini değil.
2. Cevap "tanımıyorum" ise ve nesne duruyorsa, her kadraja girişte seçilen sayı kadar (varsayılan 10) görüntü kaydedilir.
3. Devam etmek için nesneyi kadrajdan çıkarıp yeniden gösterin. Nesne çıkınca sahne kapanır.
4. Tanıdığı ya da emin olmadığı şeye dokunmaz. Kararsız sonuçta doğru adı yazıp elle öğretin.
5. Nesne hareket ederken, mavi bölge karenin dörtte birinden büyükken ya da bekleme alanı veya aday yuvaları doluyken öğrenmez. Nedenini etiketin parantez içinde yazar.
6. **Geri alınamaz ve seçici değildir.** Kadraja giren ve tanınmayan her şeyi (elinizi, kolunuzu) yazabilir. Neyin yazıldığını son gösterimler şeridinden denetleyin.
7. Bir şeyi öğretmeden sınarken bunu kapalı tutun: 8766'da **Tanı** kartını ya da **Bu ne?** düğmesini kullanın.

Kendiliğinden öğrenme gerçek kamerada çalıştı (8765, bir kalem, 32 gösterim), ama aynı kalemden iki kavram doğdu; gösterimlerin 12'si tanındı. Benzetimde gerçek gözle bir nesnenin tanınır olması 10–15 giriş sürdü (sekiz sayılık gözde 4–7). Kaynak: `docs/guides/webcam-trial-guide.tr.md`, "Takılırsanız" ve "Deneme: gerçek göz" bölümleri.

## 7. Kavram resimleri

- Sayfa her gösterimde nesnenin kırpılmış küçük bir resmini saklar. Kavramın yanında birkaç resim görünür; "kavram 3"ün ne olduğunu buradan anlarsınız.
- Resimler **yalnızca bu bilgisayarda** durur: 8765 için `apps/webcam-demo/resimler/` (96×96 piksel, en çok 400 resim), 8766 için `apps/webcam-demo/goz_resimler/` (en çok 160 piksel, 20 kB JPEG).
- Resimler yalnızca sayfanın yardımıdır. NRA resmi görmez; yalnızca sayıları görür.
- Mavi bölgeye yüzünüz ya da başka bir şey girdiyse o da resimde olur. Silmek için tüm belleği silin ya da klasörü boşaltın.
- 2048 özellikli ayrı ölçüm kaydı varsayılan olarak kapalı. `NRA_LOG_SAMPLES=1` → `apps/webcam-demo/goz_ornekler.f32`, `goz_ornekler.jsonl`
  Sunucuyu başlatmadan önce PowerShell’de `$env:NRA_LOG_SAMPLES="1"` ile açılır. Tekil sorgular ve öğretimler kaydedilir. Canlı sorgular kaydedilmez. Nesne silme bu günlükleri silmez. Örnek belleği ve küçük resimler ayrıca saklanır.

## 8. Bellek bölümü

8766'da **Teknik ayrıntılar ve bellek**, 8765'te **Bellek** bölümü şunları gösterir:

- kaç gösterim ve kaç kavram öğrenildiği,
- bellek dosyasının yeri, boyutu ve son kayıt zamanı,
- bekleme alanı (tanınmayıp bekleyen gözlem, en çok 64) ve aday yuvalarının doluluğu.

Bilmeniz gerekenler:

- Bellek her öğretimden sonra diske yazılır. Sunucuyu, tarayıcıyı ya da bilgisayarı kapatmak onu silmez.
- Boş arka plan kaydı kalıcı değildir. Sayfayı her açışınızda yeniden kaydedin.
- Durum dosyaları `pickle` biçimindedir [M-02]. Yalnızca kendi oluşturduğunuz dosyaları yükleyin.
- Asıl sınır disk değil, **aday yuvalarıdır**. 8765'te aynı anda en çok 8 aday sınanır; sekizi dolunca yeni şeyler kavram olamaz. Sahte veriyle ölçümde bu, 30–96 nesne arasında oldu (`docs/guides/webcam-trial-guide.tr.md`, "Bellek" maddesi). 8766'da yuva sayısı 64'tür.
- Gerçek gözde ilk açılışta eski durum otomatik yedeklenir (`goz_durum.pkl.before-v02-*.bak`).
- **Tüm öğrenilenleri sil** (8766) ya da **Her şeyi sil ve baştan başla** (8765) belleği, günlüğü ve kavram resimlerini siler. Geri alınamaz. 8766'da nesne listesinin altındaki **Baştan başla** kutusundadır. Tek bir nesneyi silmek için kartındaki **Bu nesneyi sil** düğmesine basın: örnekleri ve resimleri silinir, çoğunlukla ondan doğan NRA kavramları artık cevap vermez, öteki nesneler kalır. Bu da geri alınamaz.

## 9. Deney modu (yalnızca 8766)

**Teknik ayrıntılar ve bellek** bölümündeki **Deney modu** düğmesi kılavuzlu bir sınav başlatır. Nesneler adla değil, **grup ve sıra numarasıyla** istenir. Kaynak: `apps/webcam-demo/eye.html`, "deney modu" bölümü.

**Gruplar:**

| Grup | Nesne | Öğretilir mi? | Ne seçmeli |
|---|---|---|---|
| KOLAY | 4 | Evet | Birbirine hiç benzemeyen dört nesne |
| ÇİFT A, B, C, D | 2'şer (toplam 8) | Evet | Her çiftte birbirine benzeyen iki nesne (örneğin iki kupa) |
| BENZER YABANCI | 3 | Hayır | Öğrettiklerinize benzeyen ama hiç öğretmediğiniz nesneler |
| FARKLI YABANCI | 3 | Hayır | Öğrettiklerinizin hiçbirine benzemeyen nesneler |

**Akış:**

1. Kamerayı açın. Deney modunda sürekli tanıma kendiliğinden kapanır.
2. Masayı boşaltın ve **Hazır**'a (ya da boşluk tuşuna) basın: arka plan kaydedilir.
3. **Birinci öğretim turu:** öğretilecek 12 nesnenin her biri 3 kez gösterilir. İlk gösterimde nesneyi koyun, sonrakilerde biraz çevirin. Her seferinde elinizi çekin.
4. **İkinci öğretim turu:** aynı nesneler aynı sırayla bir kez daha; bu kez farklı yüzlerini gösterin. Toplam 72 öğretim.
5. **Sınav:** öğretilen her nesne 3 kez, her yabancı nesne 2 kez, rastgele sırada sorulur. Tam bir deneyde bu 36 + 12 = **48 soru** eder. Sınavda hiçbir şey öğretilmez ve cevap ekranda gösterilmez.
6. Elinizde olmayan bir nesne ya da grup için **Bu nesne yok, atla** / **Bu grup yok, atla** düğmesini kullanın.
7. Sonunda sonuç tablosu örnek belleği ve NRA için ayrı ayrı çıkar: doğru tanıdı, emin değilim, yanlış "tanıyorum", çift eşiyle karıştırma, tanımıyorum.
8. Sonuç **yalnızca yerel olarak** `apps/webcam-demo/deney_kayitlari/` klasörüne JSON olarak yazılır. Sunucu yazamazsa sonuç tarayıcıda kalır.

Yarım kalan bir deney, sayfa yeniden açılınca kaldığı yerden sürer. Yabancı gruplarda doğru davranış "tanımıyorum"dur.

Bu modla yapılan ilk gerçek kamera oturumunun sonuçları: [[Sonuçlar ve Değerlendirme|TR-Sonuclar-ve-Degerlendirme]] ([D-11]).

## 10. Pratik ipuçları

- **Işığı sabit tutun.** Pencereden gelen değişken ışık ölçümleri oynatır. Akşam öğrettiğiniz şeyi gündüz sorarsanız tanımayabilir.
- **Sade bir zemin kullanın.** Düz bir masa, kâğıt ya da duvar.
- **Elinizi mavi bölgenin dışında tutun.** Gerçek kamera denemesinde kalem yumruğun içindeyken ya da el belirginken iki göz de kalemi neredeyse hiç tanımadı (56 sorudan 1–2 doğru).
- **Tek nesneyle başlamayın.** En az 2–3 farklı nesneyi dönüşümlü gösterin. Tanımak, ayırt etmektir: yalnızca tek bir şey gösterilen sistem onu çok dar tanır. Gerçek kamerada yalnızca el gösterilen 24 gösterimlik derste 24 gösterimin 7'si tanınıyordu; araya bir kalem öğretildikten sonra aynı 24 gösterimin 19'u tanındı (8765, `webcam-trial-guide.tr.md`, ikinci perde).
- **Büyük nesneleri kameradan uzak tutun.** Mavi bölge karenin dörtte birini geçerse sayfa uyarır ve kendiliğinden öğrenme o bakışı almaz. Mavi bölgenin karenin %29–60'ını kapladığı bir gerçek kamera dersinde hiç kavram doğmadı.
- **Her gösterimde biraz farklı gösterin.** Başka açı, duruş, uzaklık. Sistem, gördüğü çeşitlilik kadar geniş tanır.
- **İnce, parlak nesneler zordur.** Kalem gibi nesneler kırpılan karenin küçük bir bölümünü (ortanca %5,5) kaplar.
- **Benzer nesneleri ayırmayı beklemeyin.** Göz iki nesneyi farklı sayılarla görmüyorsa NRA da ayıramaz.

## 11. Gizlilik

- Kamera görüntüsü **bilgisayarınızdan çıkmaz.** İnternete hiçbir şey gönderilmez.
- Sunucular yalnızca `localhost` üzerinden erişilebilir.
- Gerçek gözde modele giden 224×224'lük parça diske yazılmaz.
- Diske yazılanlar: bellek dosyası (sayılar), kavram resimleri (küçük kırpılmış resimler), 8766'da ham özellik sayıları ve deney kayıtları. Hepsi `apps/webcam-demo/` altında, yerelde durur.
- Bu yüzden depoda hiçbir kamera görüntüsü, bellek durumu ya da deney kaydı yoktur. Bunlar kişisel veridir.
- Paylaşmadan önce `resimler/`, `goz_resimler/`, `deney_kayitlari/` ve `*.pkl` dosyalarını kendiniz gözden geçirin.

## 12. Sorun giderme

| Belirti | Ne yapmalı |
|---|---|
| "Sunucuya ulaşılamadı" | Sunucu penceresi hâlâ açık mı? `python eye_server.py` (ya da `server.py`) yeniden çalıştırın |
| Sunucu açılmıyor: model dosyası bulunamadı | `apps/webcam-demo/eye_model/resnet50-0676ba61.pth` dosyasını indirin ([Kurulum ve Testler](TR-Kurulum-ve-Testler)) |
| "Nesneyi göremedim" / "Nesne görünmüyor" yazıyor | Kamera ya da ışık kaydı. Kadrajı boşaltıp arka planı yeniden kaydedin |
| "Çok büyük bir alan değişti" / "Mavi bölge büyük" | Nesneyi uzaklaştırın ya da arka planı yeniden kaydedin |
| Otuz gösterimden sonra hâlâ kavram yok (8765) | Gösterimler birbirine benzemiyor olabilir. **Ölçülen sayılar** kutusuna bakın; ışığı ve zemini sabitleyin |
| Tek nesneden iki üç kavram doğdu | Kavram resimlerine bakın; aynı nesneyse ikisine aynı adı verin |
| Tanıdığını tanımıyor | Başka açılardan birkaç örnek daha öğretin; araya başka nesneler koyun |
| Öğretilmemiş nesneye "tanıyorum" diyor | Bilinen bir zayıflık ([D-09], [D-11]). Benzer nesneleri ayırmak için daha çok örnek öğretin |
| "Aday yuvaları dolu" (8765) | Bağlı kavramları yeniden gösterin ya da baştan başlayın |
| Kendiliğinden öğrenme hiçbir şey öğrenmiyor | Etiketteki nedeni okuyun: nesne sabit değil, mavi bölge büyük ya da yuvalar dolu |
| "Kamerayı değiştir" basılamıyor | Tarayıcı tek kamera görüyor |
| "Öteki kamera açılamadı" | Kamerayı başka bir program kullanıyor olabilir; o programı kapatın |
| Gerçek göz çok yavaş | Bilgisayar başka ağır işle meşgulken bir bakış 0,03 saniye yerine 6–11 saniye sürdü. Ağır işleri kapatın |
| Eski kayıt okunamadı (8765) | Sunucu dosyayı `durum.pkl.okunamadi` adıyla kenara koyar ve boş başlar |

Bilinen sınırlar: "yanlış" diye düzeltme düğmesi yoktur; yanlış öğrenilen şey ancak silinip yeniden öğretilerek düzelir. Sekiz sayılık göz gerçek nesne tanıma değildir; aynı renk ve biçimdeki iki nesne onun için aynıdır. Sekiz sayılık düzenekte parametreler canlı deneme için küçültülmüştür (aday için 6, sınama için 8 gösterim; şartnamenin dondurulmuş değerleri 10 ve 30); bu yüzden düzenekteki davranış rapordaki deneylerle birebir karşılaştırılamaz.

---

## Ayrıca bakınız

- [[Göz, ResNet ve Bellek|TR-Goz-ResNet-ve-Bellek]]
- [[Kurulum ve Testler|TR-Kurulum-ve-Testler]]
- [[Sonuçlar ve Değerlendirme|TR-Sonuclar-ve-Degerlendirme]]
- [[Durum ve Sınırlılıklar|TR-Durum-ve-Sinirliliklar]]
- [[Sıkça Sorulan Sorular|TR-SSS]]
- [[Ana Sayfa|TR-Ana-Sayfa]]
