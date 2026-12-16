# Kamerayla nesne öğretme

> **NRA'yı denemek için Göz düzeneğini (ResNet-50) kullanın: `apps/webcam-demo` klasöründe `python eye_server.py` (ya da `start.cmd` dosyasını çift tıklayın), sonra http://localhost:8766 adresini açın.** 8765 kapısındaki sekiz sayılık düzenek kayıt için tutulan eski bir deneydir; deneme için onu kullanmayın.

Bu klasörde **start.cmd** dosyasını çift tıklayın veya PowerShell'de çalıştırın:

```powershell
cd <repo>\apps/webcam-demo
python eye_server.py
```

Sunucu hazır olunca **http://localhost:8766** adresini açın. Sunucu penceresi açık kalmalı.
HTML dosyasını doğrudan açmayın. Değişikliklerden sonra eski sunucuyu Ctrl+C ile kapatıp yeniden başlatın ve sayfayı yenileyin.

`server.py` → 8765, yalnızca sekiz renk/şekil özelliğini kullanan eski deneydir; belleği ayrıdır.
Nesne öğretmek için `eye_server.py` → 8766 sürümünü kullanın.

## İlk öğretim

1. **Kamerayı aç**. Sabit ışık ve sade bir arka plan kullanın.
2. Nesneyi kadrajdan çıkarıp **Boş arka planı kaydet** düğmesine basın.
3. Nesneyi gösterin. Mavi alan nesneyi kaplamalı; kolunuz ve gölgeleriniz mümkün olduğunca dışında kalsın.
4. **Nesnenin adı** alanına örneğin `cep telefonu` yazın.
5. **Göster ve öğret** düğmesine en az 3 kez basın. Tercihen aynı adla 6–10 farklı açı, mesafe ve görünüm öğretin.
6. **Bu ne?** ile sınayın. **Ne yapmak istiyorsun?** altındaki kartlar sayfanın ne yapacağını seçer: **Öğret** yalnızca düğmeye basınca kaydeder, **Tanı** kadraja gireni sürekli söyler ve hiçbir şey kaydetmez, **Kendi kendine öğren** tanımadıklarını da kaydeder. Son ikisi yeşil düğmeyle (**Tanımayı başlat**, **Öğrenmeyi başlat**) çalışır ve aynı düğmeyle durur. Öğretmeden sınarken **Tanı** kartını kullanın.
7. Başka nesne öğretirken adı değiştirin. Önceki nesneyi geliştirmek için onun adını yeniden seçin.

Ad boşsa benzer görüntüler otomatik gruplanır. Öğretilen nesneler bölümünden ad verilebilir.
Nesne kartındaki **Bu nesneye örnek ekle** düğmesi, öğretim alanına o nesnenin adını getirir.
**Ayarlar** → **Sahne** bölümünde sahne başına öğretim sayısını kaydırıcıyla
1–30 arasında seçebilirsiniz (varsayılan 3). Değer tarayıcıda hatırlanır ve bir sonraki elle öğretimde
uygulanır. Otomatik sahne kapatma kutusunu kaldırırsanız sahneyi elle kapatabilirsiniz.
Otomatik öğretim, kararlı görüntüde ve her kadraja girişte seçilen sayı kadar (1–20, varsayılan 10) örnek alır;
devam etmek için nesneyi çıkarıp yeniden gösterin. Kararsız sonuçta doğru adı seçip elle öğretin.
Öğretilenler **Başka bir sistemde kullan** bölümünden dosya olarak indirilir ve `nra_objects.py` ile başka programlarda kullanılır: [Entegrasyon Kılavuzu](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/TR-Entegrasyon-Kilavuzu).
Üç örnek alt sınırdır; her açıdan tanıma garantisi değildir. Benzer nesneler ve farklı kameralar ek örnek gerektirebilir.

## Düzeltilen davranış

NRA'nın tanıma kanıtı, kavram dağılımını öğrenilen genel dağılımla karşılaştırır.
Tek nesne ağırlıklı öğretimde bu karşılaştırma aynı nesnenin başka görünümlerini reddedebiliyordu.
Kayıtlı telefon kavramı 24 öğretimin yalnızca 7'sini tanıyor, sonraki soruyu tanımıyordu.

Gerçek göz sürümüne, ResNet'in 2048 özelliğini kullanan kalıcı bir örnek belleği eklendi.
Bu katman en yakın görüntülerin kosinüs benzerliğini, en az 3 örneğin desteğini ve rakip nesnelerle farkı denetler.
ResNet ağırlıkları yeniden eğitilmez. NRA'nın kavram/çağrışım deneyi ayrıca çalışmaya devam eder.
Benzerlik eşikleri bütün nesnelerde doğrulanmış bir doğruluk garantisi değildir.

Öğretim yanıtı artık öğretim **sonrasındaki** tanıma sonucunu gösterir.
Her iki arayüzde de NRA'nın döner örnek havuzu dolunca otomatik öğretimin durması giderildi.

## NRA 0.2 ayarı (22 Kasım 2026)

`v0.2-improvement-proposal.tr.md` paketindeki maddeler çekirdeğe (`src/nra/`) bayraklı olarak eklendi. Bu uygulamada açık olanlar:

- **Ad = "aynı şey" işareti (P2).** "Nesnenin adı" alanına yazılan ad artık NRA'ya da gider: aynı adla öğretilen
  görüntüler tek kavramda toplanır. Bir NRA kavramına sonradan aynı adı verirseniz iki kavram birleşir.
- **Geçici kavram (P3).** NRA üç tutarlı gösterimden sonra "tanıyorum (geçici)" diyebilir; birkaç gösterim daha kalıcı yapar.
- **Aday kuyruğu (P4)** ve **güçlü arka plan önseli (P6).** Tek nesneyle başlamak artık NRA'yı kilitlemez.

Sonuç satırının sonundaki `[NRA: …]` notu NRA'nın kendi cevabıdır; asıl cevap yine örnek belleğinden gelir.
Final sınamada (48 adlı sentetik nesne) NRA tek başına %33'ten %88 doğruluğa çıktı; ad verilmeden öğretimde gelişme yok.
`eye_core.py` içindeki `NRA_AGREEMENT_UPGRADE` kuralı kapalıdır: açılırsa iki yol aynı adı verdiğinde "emin değilim"
"tanıyorum"a döner (doğru tanıma %53 → %87, ama hiç öğretilmemiş nesnede yanlış tanıma %3 → %47).

İlk açılışta eski durum `goz_durum.pkl.before-v02-*.bak` olarak yedeklenir ve yerinde yükseltilir; kavramlar,
örnek belleği ve küçük resimler korunur. Eski koda dönmek için `yedek_0.1.0_20261122/` klasörü ve bu yedek yeterlidir.

## Bellek ve eski kayıtlar

Örnek belleği ve NRA durumu `goz_durum.pkl` dosyasındadır. Her öğretimden sonra kaydedilir.
İlk açılışta eski durum `goz_durum.pkl.before-visual-*.bak` olarak yedeklenir.
Eski günlükteki, adı verilmiş NRA kavramına gerçekten atanmış öğretimler yeni örnek belleğine alınır;
sorgu kayıtları ve kavramsız görüntüler öğretim olarak kullanılmaz. Görüntü özellikleriyle eski kayıt eşleşmesi denetlenir.
Orijinal günlük ve küçük resimler korunur. **Her şeyi sil** mevcut belleği, günlüğü ve küçük resimleri siler;
geçiş yedeği ayrı kalır.

Python ortamında `numpy`, `scipy`, `torch`, `torchvision`, `Pillow` ve üst klasörde `nra` paketi gereklidir.
Yerel model `eye_model/resnet50-0676ba61.pth`, kalibrasyon `eye_calibration_v1.npz` dosyasından yüklenir.

## Arayüz dili / Interface language

**Arayüz dili.** İki sayfanın da sağ üstünde dil seçici vardır: Türkçe, English, Deutsch, Français, Español, 中文, العربية (sağdan sola), 日本語. Seçim tarayıcıda hatırlanır. Yalnızca görünüm değişir: öğrettikleriniz, bellek ve sunucu her dilde aynıdır; yazdığınız adlar yazdığınız gibi gösterilir.

**Interface language.** Both pages have a language selector at the top right: Türkçe, English, Deutsch, Français, Español, 中文, العربية (right to left), 日本語. The choice is remembered by the browser. Only the display changes: what you teach, the memory and the server are the same in every language, and names you type are shown as you typed them.

`i18n.js` sayfada görünen Türkçe metni `i18n-strings.js` içindeki şablon kataloğuyla çevirir; sayfa kodu, sunucular ve NRA değişmez. / `i18n.js` translates the Turkish text shown in the page with the template catalog in `i18n-strings.js`; the page code, the servers and NRA are unchanged. `test_i18n.py` checks the catalog and that the messages the servers really produce are translated (needs Node.js).

## Kontrol

```powershell
python -m unittest -v test_learning test_api test_i18n
```

Telefon regresyon testi `test_data/phone_regression.npz` içindeki 24 öğretim ve ayrı sorgu özelliklerini yeniden oynatır;
mevcut kullanıcı belleğini değiştirmez. Sentetik testler tek nesne öğretimini, ayırt etmeyi,
kararsızlığı, sınırları ve kaydet/yükle akışını denetler. Gerçek kamerada son kontrol kullanıcı tarafından yapılmalıdır.
HTTP testi yerel örnek resmini gerçek ResNet modelinden geçirir; test öğretimleri geçici klasöre yazılır.
