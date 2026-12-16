# Yol Haritası ve Katkı

Bu sayfa NRA'nın bundan sonra neye ihtiyaç duyduğunu ve nasıl katkı verebileceğinizi anlatır. Yol haritası üç kaynaktan derlenmiştir: makalenin "Sonraki adımlar" listesi, yönetim değerlendirme paketinin önerdiği kapılı aşamalar ve 0.2 şartname taslağında açık kalan maddeler. NRA bir araştırma prototipidir; en değerli katkılar eleştiri, sonuçların bağımsız olarak yeniden üretilmesi ve kendi verinizle yapılan denemelerdir. Aşağıdaki takvimler öneridir; projede kişi-ay kaydı yoktur.

---

## 1. Sonraki adımlar (makale)

Makalenin §10 "Sonraki adımlar" bölümü eksikleri aynı zamanda iş listesi olarak verir (`docs/article/celsushub/article.tr.html`):

1. Sistematik bir literatür taraması ve NRA'nın ilişkili çalışmalar arasındaki yerinin belirlenmesi.
2. Gerçek görüntülerde, dondurulmuş göz üzerine kurulan basit yöntemlerle (örneğin en yakın komşu) doğrudan karşılaştırma.
3. Çok sayıda nesneyle ve birden çok kullanıcıyla gerçek kamera sınaması.
4. Kavram sayısı arttıkça yönlendirme maliyetinin doğrusal altı tutulup tutulamayacağının gösterilmesi.
5. Ad verilmeden öğrenmenin iyileştirilmesi.
6. Düğümlerin ayrı makinelere dağıtılması ve görüntü dışındaki verilerle deneme.

## 2. Kapılı aşamalar (yönetim değerlendirmesi)

Kaynak: `docs/management-review/NRA_EXECUTIVE_REPORT.md` (Bölüm 11) ve `NRA_TECHNICAL_ASSESSMENT.md` (Bölüm 12).

### Aşama A — Bilimsel doğrulama (0–3 ay)

| İş paketi | Başarı ölçütü |
|---|---|
| A0. Sürüm denetimi, yedek, tek komutla test | Depo ve otomatik test |
| A1. 0.2 sonuçlarının bağımsız doğrulaması (yedek sınama tohumları 9100–9109, çok tohumlu görüntü sınavı) | Aday kuyruğu kazancı 10 sınama tohumunda eşiğin üstünde |
| A2. Çağrışım ve olay belleği için görev ve ölçü; basit tabanla karşılaştırma | Önceden yazılmış en az bir ölçüde tabanı geçmek |
| A3. Bilinmeyeni reddetme | Benzer yabancıda yanlış tanıma, örnek belleğinin düzeyine inmek |
| A4. Gerçek kamerada tekrarlı deney | En az 5 oturum; güven aralığıyla sonuç |
| A5. Literatür taraması ve konumlandırma | Yazılı özgünlük değerlendirmesi |

**Karar noktası:** A2 ya da A3'te bir tabana karşı üstünlük var mı? **Durdurma ölçütü:** yoksa ürün hedefi bırakılır; çalışma akademik yayın ya da açık araştırma kodu olarak sürer.

### Aşama B — Teknik olgunlaştırma (3–6 ay)

| İş paketi | Başarı ölçütü |
|---|---|
| B1. Etiketsiz kavram oluşumunun iyileştirilmesi | 100 kategoride COBWEB'in aynı kavram sayısındaki değerine eşiğin (0,05) içinde yaklaşmak |
| B2. Performans: tam kopyanın kaldırılması, sıcak yolların vektörleştirilmesi | 1.000 kavramda gözlem başına 20 ms'nin altı |
| B3. Arama çekirdeği kararı (taslak 14.12) ve röle birleştirme | Atlama üssü 1'in altında |
| B4. Paketleme, API, `pickle` yerine sürümlü kalıcılık biçimi | Kurulabilir paket, sürümlü durum dosyası |
| B5. Ada göre erişim ve basit sorgu arayüzü | "Bununla ne görülür / en son ne zaman" sorguları |

**Yön değiştirme ölçütü:** B1 başarısızsa ürün "etiketli yerinde öğretim" ile sınırlandırılır.

### Aşama C — Pilot (6–12 ay)

Tek alan, tek ortam, gerçek kullanıcı; önceden yazılmış doğruluk ve yanlış tanıma sınırları; sonunda TRL 5 değerlendirmesi. En düşük maliyetli pilot adayı: tek bir tesiste, 20–50 nesne türüyle, etiketli öğretim ve kayıtlı sınav. **Durdurma ölçütü:** pilot sınırları iki yinelemede tutmuyorsa. Aday alanlar: [[Kullanım Alanları|TR-Kullanim-Alanlari]].

## 3. Şartnamede açık kalanlar

Kaynak: `docs/spec/nra-v0.2-specification-draft.tr.md` (sürüm 0.2.0-rc4, dondurulmadı) ve `docs/reports/v0.2-improvement-proposal.tr.md` (Bölüm 8.8).

- **Onay bekleyen altı madde (14.7–14.12):** `ALREADY_VISITED` kime döner; `EVALUATE` ve `CONFIRM`'un yolu; sahne-sahiplik günlüğü; sahiplik taşınınca sayaçlar; `NO_MATCH` durumunda en iyi aday; arama çekirdeği (arama sırası ve zarf gösterimi).
- **Onaylanan 14.13–14.18:** koda işlendi; hüküm metinleri belge sahibinin son okumasını bekler.
- **Dondurma:** bütün maddeler karara bağlanınca belge 0.2.0 olarak dondurulur. O zamana kadar yürürlükteki sürüm 0.1.0'dır.
- **Belge güncellemeleri:** INV-10 metni 0.2'deki geçici kavram bildirimiyle uyumlu hâle getirilmeli [B-13]; simülasyon raporundaki kod boyutu ve test sayısı güncel değil [B-02].
- **0.2 paketinden açık kalanlar:** adsız öğretim düzelmedi; yeni nesneyi reddetme zayıf; çok nesneli 0.2 sayıları için gerçek kamera ölçümü yok; aday kuyruğunun bin kategorili kazancı sınama tohumlarıyla doğrulanmadı; P5(a) adsız akışta 0,281 → 0,385 verdi ve ayrıca incelenmeye değer.
- **Kamera düzeneğinde:** zemin maskeleme küçük resimlerde yarar gösterdi, ama gerçek ikinci bir nesneyle doğrulanmadı ve düzeneğe eklenmedi (`webcam-trial-guide.tr.md`). Uzlaşma kuralının (`NRA_AGREEMENT_UPGRADE`) açılıp açılmayacağı belge sahibinin kararıdır.

Şartname süreci: [[Şartname ve Değişmezler|TR-Sartname-ve-Degismezler]].

## 4. Nasıl katkı verebilirim?

Ayrıntılı kurallar depodaki [`CONTRIBUTING.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/CONTRIBUTING.md) dosyasındadır.

### 4.1 Bir sonucu yeniden üretin

1. [[Sonuçlar ve Değerlendirme|TR-Sonuclar-ve-Degerlendirme]] sayfasından bir sayı seçin.
2. [[Deneyleri Yeniden Üretme|TR-Deneyleri-Yeniden-Uretme]] sayfasındaki adımlarla yeniden koşun.
3. Bulduğunuzu bir issue olarak yazın: komut, ortam (Python ve paket sürümleri), beklenen sayı, bulduğunuz sayı. **Uyuşan sonuç da değerlidir.**

### 4.2 Bağımsız değerlendirme yapın

- Ölçüm tuzaklarını, haksız kurulmuş tabanları ya da değişmez ihlallerini arayın. Küçük bir örnekle issue açın.
- Özellikle şunlar bağımsız bir göze ihtiyaç duyuyor: 0.2 uzantılarının ölçümü (aynı gün, aynı asistanla yapıldı [B-16]), karşılaştırmadaki eşleme kuralının etkisi, bilinmeyeni reddetme.
- Sistematik literatür taraması yapılmadı. NRA'ya benzeyen önceki çalışmaları gösteren kaynaklar memnuniyetle karşılanır.

### 4.3 Kendi verinizle deneyin

- Gerçek kamerada çok nesneli ve çok kullanıcılı oturumlar (deney modu bunun için var: [[Kamera Düzeneği Kullanım Kılavuzu|TR-Kamera-Duzenegi-Kullanim-Kilavuzu]]).
- Görüntü dışı veriler: titreşim, ses ya da sıcaklık ölçümlerini sayıya çeviren bir algılayıcı. Makaleye göre bu henüz sınanmadı.
- Sonuçları paylaşırken **kamera görüntülerini, kişisel kayıtları ve bellek dosyalarını paylaşmayın**; yalnızca sayıları ve yöntemi yazın.

### 4.4 Kod değişikliği

- Pull request açmadan önce `python -m pytest tests` ve `apps/webcam-demo/` testlerini çalıştırın ([[Kurulum ve Testler|TR-Kurulum-ve-Testler]]).
- Yeni davranış için test ekleyin.
- **Değişmezleri koruyun.** INV-1 … INV-15 her zaman geçmelidir.
- **Dondurulmuş şartnameyi değiştirmeyin.** 0.1.0 pull request ile değişmez. Davranış değişikliği önerileri önce issue olarak açılır; kabul edilirse sonraki şartname taslağına girer. Hiçbir hüküm belge sahibinin onayı olmadan değişmez (taslak, Bölüm 20).
- **Yeni uzantılar varsayılan olarak kapalı eklenir.** Varsayılan yapılandırma 0.1.0 sonuçlarını üretmeye devam etmelidir.
- **Sınama tohumlarını ayar için kullanmayın.** Geliştirme ve sınama tohumları protokolde ayrı listelenir; görülmüş sınama tohumlarında yeniden koşmak yeni bir sınama sayılmaz.
- Kamera görüntüsü, kayıt, bellek durumu ya da model ağırlığı commit etmeyin.

### 4.5 Lisans

Katkı verdiğinizde, katkınızın projenin lisanslarıyla dağıtılmasını kabul edersiniz: kod için PolyForm Noncommercial 1.0.0, belgeler için CC BY-NC-SA 4.0. Ticari kullanım izinli değildir. Bkz. [[Sıkça Sorulan Sorular|TR-SSS]].

## 5. Davranış kuralları

- Saygılı ve somut olun.
- Kişileri değil, fikirleri ve ölçümleri eleştirin.
- İddia ederken kaynağını gösterin: dosya, komut, tohum.
- Olumsuz sonuçları da paylaşın; proje olumsuz sonuçları raporlama disiplinine dayanır.
- Başkalarının kişisel verisini (görüntü, kayıt, ad) issue'lara ve pull request'lere koymayın.

---

## Ayrıca bakınız

- [[Durum ve Sınırlılıklar|TR-Durum-ve-Sinirliliklar]]
- [[Sonuçlar ve Değerlendirme|TR-Sonuclar-ve-Degerlendirme]]
- [[Deneyleri Yeniden Üretme|TR-Deneyleri-Yeniden-Uretme]]
- [[Şartname ve Değişmezler|TR-Sartname-ve-Degismezler]]
- [[Kurulum ve Testler|TR-Kurulum-ve-Testler]]
- [[Ana Sayfa|TR-Ana-Sayfa]]
