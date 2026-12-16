# NRA — Yönetici Değerlendirme Raporu

Neural Routing Architecture (Sinirsel Yönlendirme Mimarisi)

| Alan | Değer |
|---|---|
| Rapor tarihi | 22 Kasım 2026 |
| İncelenen sürüm | Şartname 0.1.0 (dondurulmuş) + 0.2.0-rc4 taslağı; kod: `nra/` (22 Kasım 2026 durumu) |
| Yöntem | Kaynak kod, testler ve ham deney çıktıları üzerinden bağımsız inceleme; testler bu inceleme sırasında yeniden çalıştırıldı |
| Kanıt kaydı | Köşeli ayraçtaki kimlikler (örn. [D-05]) `NRA_EVIDENCE_REGISTER.md` dosyasındaki satırlara karşılık gelir |
| Ayrıntı | `NRA_TECHNICAL_ASSESSMENT.md` |

---

## İlk bakışta beş bilgi

**NRA nedir?** Gözlemlerden kendiliğinden kavram kuran, her kavramı kalıcı kimlikli ayrı bir düğümde saklayan ve bu kavramlara içerik temelli mesaj yönlendirmesiyle ulaşan, sürekli öğrenen bir bellek mimarisidir. Algılamayı kendisi yapmaz; bir algılayıcının (örneğin hazır bir görme modelinin) ürettiği sayıları işler [K-01, K-17].

**Neden önemlidir?** Bugünkü yapay zekâ modelleri bilgiyi ağırlıklarına gömer: yeni şeyi anında öğrenemez, neyi nereden bildiğini gösteremez, tek bir bilgiyi düzeltemez. NRA bu üç eksiğe yönelen bir bellek bileşeni adayıdır. Başarılı olursa, donmuş bir modelin yanında çalışan, yerinde öğrenen ve denetlenebilir bir bellek sağlar.

**Bugün neyi yapabiliyor?** Tasarım baştan sona çalışan koda dönüşmüş durumda (yaklaşık 8.700 satır çekirdek, 107 otomatik test, 15 mimari değişmezin hepsi otomatik denetleniyor) [T-01, T-10]. Kesin arama rejimi, sınanan 6.100 sorgunun hepsinde tam aramayla aynı sonucu verdi [D-01]. Kullanıcı ad vererek öğrettiğinde, 48 nesnelik görüntü sınavında doğruluk 0,33'ten 0,88'e çıktı [D-09]; gerçek kamerada 12 nesnelik tek bir oturumda 35 sorunun 32'si doğru bilindi [D-11].

**Henüz neyi yapamıyor?** Karşılaştırmalı deneylerde var olan yöntemleri geçemedi: doğrulukta COBWEB, büyük kümelerde arama maliyetinde HNSW öndedir [D-05, D-06]. Ad verilmeden öğrenme zayıftır (0,28–0,33) [D-10]. Öğretilmemiş nesnelerin önemli bir bölümünü tanıdık sayar [D-09, D-11]. Mimariyi rakiplerinden ayırması beklenen çağrışım ve olay belleği ile dağıtık çalışma hiç ölçülmedi [B-10].

**Yönetimden ne isteniyor?** Ürün yatırımı değil, sınırlı ve kapılı bir araştırma desteği: üç aylık bir bilimsel doğrulama aşaması için küçük bir çekirdek ekip ve bir akademik danışman; aşamanın sonunda önceden yazılmış ölçütlere göre "devam, yön değiştir ya da durdur" kararı (Bölüm 12).

---

## 1. Yönetici özeti

NRA, tek bir kurucunun yürüttüğü, şartnameye dayalı bir araştırma projesidir. Proje üç şeyi bir arada sunuyor: ayrıntılı bir teknik sözleşme (şartname), bu sözleşmenin eksiksiz bir Python simülasyonu ve sonuçları olumsuz çıktığında da raporlayan bir deney disiplini.

İncelemenin ana bulguları şunlardır:

1. **Mühendislik sağlam, bilimsel iddia henüz kanıtlanmadı.** Kod, belgede tarif edilen mekanizmaların hepsini içeriyor ve testlerle doğrulanıyor. Ancak "var olan yöntemlerden daha iyi" denebilecek karşılaştırmalı bir sonuç yok.
2. **Kanıtlanmış tek güvence aramadadır.** Kesin rejim, bütün kavramlara bakmadan tam aramayla aynı sonucu veriyor. Bunun bedeli de ölçüldü: ziyaret sayısı kavram sayısıyla neredeyse doğrusal büyüyor (büyüme üssü 0,94) [D-02].
3. **En güçlü olumlu sinyal 22 Kasım uzantılarından geldi.** Kullanıcının verdiği adın çekirdeğe girmesi ve aday kuyruğunun açılması, görüntü sınavında ve bin kategorili sentetik dünyada belirgin kazanç sağladı. Bu sonuçların bir bölümü tek koşuya ve geliştirme verisine dayanıyor; bağımsız doğrulama gerekiyor [D-09, D-12].
4. **Mimarinin asıl ayırt edici vaadi sınanmadı.** Çağrışım, olay belleği ve dağıtık çalışma kodda var ve mekanizma düzeyinde test ediliyor; yararları ölçülmedi.
5. **Proje altyapısında bir açık var.** Sürüm denetimi (Git) kullanılmıyor; sürüm geçmişi yalnızca belgelerde ve elle alınmış yedeklerde [B-05].

**Hüküm:** NRA bugün bir ürün adayı değil, iyi belgelenmiş bir araştırma mimarisidir. Teknoloji hazırlık seviyesi TRL 3 olarak değerlendirildi. Sınırlı, ölçütleri önceden yazılmış bir doğrulama yatırımını hak ediyor; daha büyük bir yatırım için gereken karşılaştırmalı kanıt henüz yok.

## 2. Problem ve fırsat

**Problem.** Derin öğrenme modelleri eğitildikten sonra donar. Yeni bir kavramı öğretmek yeniden eğitim ister ve eski bilgiyi bozabilir. Modelin neden o cevabı verdiği çoğu zaman gösterilemez. Yanlış öğrenilmiş tek bir bilgiyi silmek pratikte çok zordur. Model bilmediği bir şeyi de çoğu zaman bildiği sınıflardan birine sokar.

**Bugünkü çözümler.** Bu açığı kapatmak için modellerin yanına dış bellek ekleniyor: vektör veritabanları, yaklaşık en yakın komşu dizinleri, bilgi grafları. Bunlar "benzerini getir" işini iyi yapar; kavram kurma, kavramlar arası ilişki öğrenme ve olayları seçerek hatırlama işini yapmaz.

**Fırsat.** Donmuş bir algılama modelinin yanında duran; yerinde, tek tük örnekle öğrenen; her kararının gerekçesini kaydeden ve elle düzeltilebilen bir bellek bileşeni. Bu ihtiyaç özellikle veri dışarı çıkaramayan, yeniden eğitim yapamayan ve kararını açıklamak zorunda olan ortamlarda belirgindir.

NRA bu fırsata yönelen adaylardan biridir. Aday olması, çözüm olduğu anlamına gelmez; aşağıdaki bölümler hangi kısmın kanıtlandığını ayırır.

## 3. NRA'nın temel yaklaşımı

- **Kavram başına bir düğüm.** Her kavramın kendi istatistiği, sınırlı sayıda saklı örneği, olay kayıtları ve bağlantıları vardır. Merkezi bir kavram tablosu yoktur [K-01, K-13b].
- **Üç ilişki birbirinden ayrıdır.** Anlamsal ilişki ("türüdür"), yönlendirme ilişkisi (kime hangi yoldan ulaşılır) ve istatistiksel sahiplik (hangi gözlem kimin) ayrı tutulur [K-02].
- **İçerikle erişim.** Sorgunun adresi yoktur; gözlemin kendisi yolu belirler. Her düğüm, altındaki kavramların ulaşabileceği en yüksek kanıt için güvenli bir üst sınır yayımlar ve umut vermeyen dallar açılmaz [K-07, K-09].
- **İki hızlı öğrenme.** Her gözlem ilgili sayaçları anında günceller. Yeni kavram, birleşme gibi yapısal değişiklikler ise sonraki gözlemlerle sınandıktan sonra ve bütün değişmezler denetlenerek uygulanır [K-10, K-11, K-13].
- **Seçici bellek.** İstatistik, öğrenme örneği, çözülmemiş kanıt ve olay belleği ayrı depolardır; her birinin üst sınırı vardır ve sınır yüzünden silinen her kayıt sayılır [K-14].

Adındaki "Neural" kelimesi esin kaynağını anlatır; mimarinin içinde sinir ağı yoktur [B-08].

## 4. Sistemin nasıl çalıştığı

Bir gözlem geldiğinde üç şey olur:

1. **Tanıma.** Gözlem giriş düğümüne gelir. Arama düzey düzey iner; her düzeyde üst sınırı eşiğin altında kalan dallar budanır. En yüksek kanıtlı kavram eşiği geçiyorsa sonuç odur; hiçbiri geçmiyorsa sonuç "eşleşme yok" olur. Sistem ayrıca cevabın özgüllük düzeyini seçer ve kazanana yakın rakipleri bildirir [K-08, K-09].
2. **Hızlı öğrenme.** Gözlem güçlü biçimde tanındıysa o kavramın sayaçlarına eklenir. Belirsizse ortak üst kavrama gider ve sonra yeniden değerlendirilir. Tanınmadıysa "açıklanamayanlar" havuzuna düşer [K-10].
3. **Yapısal pekiştirme.** Arada bir, havuzda birbirine benzeyen gözlemler kümelenir ve kavram adayı olur. Aday, sonraki gözlemleri gerçekten daha iyi açıkladığını gösterirse kavrama dönüşür. Bütün yapısal değişiklikler bir kopyada uygulanır; değişmezler geçerse yayımlanır [K-11, K-13].

Hatırlama iki türlüdür: bir kavramla birlikte en çok görülen kavramlar (çağrışım) ve o kavramın saklanan dikkate değer karşılaşmaları (olay) [K-15].

Kamera uygulamasında görmeyi hazır bir ResNet-50 modeli yapar; NRA onun çıktısının 64 sayılık bir özetini alır. Bu uygulamada ekrandaki cevabı bugün NRA değil, yanındaki basit bir örnek belleği verir; NRA'nın cevabı ayrıca gösterilir [B-04].

## 5. Mevcut geliştirme durumu

| Kalem | Durum | Kanıt |
|---|---|---|
| Teknik şartname | 0.1.0 dondurulmuş; 0.2.0-rc4 taslak, dondurulmadı | [B-03] |
| Çekirdek kod | 33 modül, yaklaşık 8.700 satır Python | [K-00] |
| Otomatik testler | Çekirdekte 107, kamera düzeneğinde 9; bu incelemede yeniden çalıştırıldı, hepsi geçti | [T-01, T-11] |
| Mimari değişmezler | 15 değişmezin her biri için otomatik denetim ve test | [T-10] |
| Bağımsız denetim betikleri | Raporlardaki sayıları ayrı kodla yeniden hesaplayan 21 betik | [K-20] |
| Karşılaştırmalı deney | COBWEB/CLASSIT ve HNSW ile; protokol ve eşikler koşulardan önce yazıldı | [D-05, D-06] |
| Çalışan uygulama | Kamerayla nesne öğretme düzeneği; kılavuzlu deney modu | [K-17, D-11] |
| Sürüm denetimi | Yok | [B-05] |
| Paketleme, kurulum, API belgesi | Yok | [M-01] |

**Teknoloji hazırlık seviyesi: TRL 3** (kavramın analitik ve deneysel olarak kanıtlanması). Kamera düzeneği, dar bir işlev için TRL 4'e (laboratuvar ortamında bileşen doğrulaması) yaklaşıyor. On iki aylık hedef, seçilecek tek bir kullanım alanında TRL 5'tir.

## 6. Önemli deneysel sonuçlar

Sonuçlar üç gruba ayrılmalıdır; koşulları farklıdır ve doğrudan birbirine bağlanamaz.

**A. Sentetik dünya, 0.1.0, bağımsız sınama tohumları (en güvenilir grup)**

| Ölçü | NRA | Karşılaştırma | Hüküm |
|---|---|---|---|
| Doğruluk, 100 kategori | 0,424 ± 0,045 | COBWEB 0,543 (aynı kavram sayısı), 0,639 (aynı bellek) | NRA geride [D-05] |
| Doğruluk, 1.000 kategori | 0,069 ± 0,016 | COBWEB 0,115; etiketleri bilen referans 0,497 | Protokol etiketi "eşit", ama iki taraf da çok düşük [D-04, D-05] |
| Arama, 10.000 kavram, %95 isabet | 2.765 skor hesabı | HNSW 334 | NRA 8,3 kat pahalı [D-06] |
| Aynı, deney kolu | 403 skor hesabı | HNSW 334 | Başa baş; dizin belleği 22 kat büyük [D-06] |
| Kesin arama | 6.100 sorguda tam aramayla aynı | HNSW yaklaşık bir aramadır | NRA'nın güvencesi var [D-01] |

![Yöntem karşılaştırması](grafikler/g3_yontem_karsilastirma.png)

**B. Görüntü, 48 sentetik nesne, 0.1.0 ve 0.2 (tek koşu; bağımsız sınama kümesi)**

| Ölçü | 0.1.0 | 0.2 |
|---|---|---|
| Ad verilerek öğretimde doğruluk | 0,333 | 0,875 [D-09] |
| Ad verilmeden öğretimde doğruluk | 0,333 | 0,281 [D-10] |
| Öğretilmemiş nesnede yanlış "tanıyorum" | 0,889 | 0,861 [D-09] |

![Sürüm karşılaştırması](grafikler/g4_surum_karsilastirma.png)

**C. Gerçek kamera, 12 nesne, 0.2, tek oturum (en zayıf kanıt düzeyi)**

Öğretilen nesnelerde NRA 35 sorunun 32'sini, yanındaki örnek belleği 30'unu doğru bildi. Öğretilmemiş 12 nesne sorusunda NRA 6, örnek belleği 4 kez yanlışlıkla "tanıyorum" dedi [D-11]. Oturumda en az bir yerleştirme hatası şüphesi var ve soru sayısı küçük; sonuç yön gösterir, hüküm vermez.

## 7. Güçlü yönler

1. **Şartnameye dayalı geliştirme ve izlenebilirlik.** Her mekanizmanın belgede bir maddesi, kodda bir karşılığı ve bir testi var. Bu, erken dönem araştırma projelerinde nadirdir.
2. **Ölçüm dürüstlüğü.** Eşikler ve protokol koşulardan önce yazıldı, sınama verisi bir kez kullanıldı, olumsuz sonuçlar raporlandı. Ana hipotezin "güçlü biçimiyle desteklenmediği" projenin kendi raporunda yazılıdır [D-02].
3. **Güvenceli kesin arama.** Sınanan bütün sorgularda tam aramayla aynı sonuç [D-01].
4. **Yapısal bütünlük.** On beş değişmez her yapısal değişiklikten önce denetleniyor; incelenen koşularda reddedilen değişiklik sayısı sıfır [T-10, D-03].
5. **Tam tekrarlanabilirlik.** Tohumlu ve deterministik; aynı girdi aynı sonucu veriyor [T-07].
6. **Algılayıcıdan bağımsız çekirdek.** Kamera düzeneğinde algılayıcı, elle tanımlı sekiz özellikten ResNet-50 özetine geçirildi; çekirdek aynı kaldı [K-17].
7. **Geriye uyumlu genişleme.** 0.2 uzantıları bayrakla açılıyor; kapalıyken 0.1.0'ın 95 testi değişmeden geçiyor [T-09].

## 8. Zayıf yönler

1. **Karşılaştırmalı üstünlük yok.** Ölçülen hiçbir işte var olan yöntemleri geçmedi [D-05, D-06].
2. **Kendiliğinden kavram oluşturma zayıf.** Projenin temel iddiası olan etiketsiz öğrenme, sentetik dünyada 0,42, görüntüde 0,28–0,33 doğruluk veriyor [D-03, D-10].
3. **Bilinmeyeni tanıdık sayma.** Öğretilmemiş nesnelerin büyük bölümüne "tanıyorum" diyor [D-09, D-11].
4. **Ölçekle maliyet.** Ziyaret neredeyse doğrusal, kontrol mesajlarının atlama maliyeti doğrusalın üstünde büyüyor [D-02].
5. **Eski bilginin korunması kanıtlanmadı.** Yeni kategoriler geldikçe erken kategorilerin doğruluğu düştü (0,74 → 0,52); kalıcı bozulma olup olmadığı ayrıştırılmadı [D-07].
6. **Ayırt edici yetenekler ölçülmedi.** Çağrışım, olay belleği, dağıtık çalışma [B-10].
7. **Tek kişiye bağımlılık ve altyapı eksikleri.** Sürüm denetimi, paketleme ve sürekli tümleştirme yok [B-05, M-01].
8. **Gerçek dünya kanıtı çok az.** Tek bir kamera oturumu.

## 9. Ticari kullanım alanları

Alanlar, mevcut mimariye yakınlıklarına ve doğrulama maliyetlerine göre sıralanmıştır. Hiçbiri için müşteri ihtiyacı doğrulanmadı.

| Sıra | Alan | Mimariye yakınlık | Önündeki engel |
|---|---|---|---|
| 1 | Kamerayla yerinde nesne öğretme (atölye, depo, laboratuvar) | Yüksek; çalışan düzenek var | Bilinmeyeni reddetme; gerçek veride doğrulama |
| 2 | Uç cihazda (edge) kişiye ya da yere özel tanıma | Yüksek; çekirdek hafif | Performans ölçümü; paketleme |
| 3 | Yapay zekâ asistanları için uzun süreli bellek | Orta; metin algılayıcısı ve ada göre erişim gerekir | Olgun rakipler (vektör veritabanları); çağrışımın ölçülmesi |
| 4 | Endüstriyel IoT'de durum ve anormallik kavramları | Orta; zaman ve sıra modeli yok | Sıralı veriye uyarlama |
| 5 | Robotik ve otonom sistemler | Düşük-orta; gerçek zaman ve eylem yok | Büyük mühendislik yatırımı |
| 6 | Güvenlik ve insan içeren izleme | Düşük; hukuki ve etik kısıtlar ağır | Biyometrik veri mevzuatı; yanlış tanıma riski |

En düşük maliyetli pilot birinci alandadır: tek bir tesiste, 20–50 nesne türüyle, etiketli öğretim ve kayıtlı sınavla.

## 10. Stratejik potansiyel

- **Konum.** NRA, büyük modellerle yarışmaz; onların yanında çalışacak bir bellek bileşenidir. Bu, alanın bugün aktif olarak çözmeye çalıştığı bir boşluktur.
- **Bağımlılık.** Çekirdek yalnızca yaygın açık kaynak sayısal kütüphanelere dayanır; kapalı bir servise ya da büyük bir modele bağlı değildir. Algılayıcı tarafında hazır bir modele ihtiyaç duyar.
- **Bilimsel katkı düzeyi.** Bugün için "bilinen yöntemlerin yeni bir birleşimi ve bazı farklı teknik mekanizmalar" düzeyindedir. "Bilimsel olarak doğrulanmış yeni katkı" denebilmesi için karşılaştırmalı bir üstünlük sonucu gerekir.
- **Ortaklık uygunluğu.** Açık soruları net, ölçüm disiplini kurulu ve kodu çalışır durumda olduğu için bir üniversite araştırma grubuyla ortak çalışmaya uygundur.
- **Fikrî mülkiyet.** Patentlenebilirlik bu raporun kapsamı dışındadır ve ayrı bir uzman değerlendirmesi gerektirir.

## 11. Önerilen yol haritası

İş gücü tahminleri varsayımdır; projede kişi-ay kaydı yoktur.

| Aşama | Süre | Hedef | Karar ölçütü |
|---|---|---|---|
| A. Bilimsel doğrulama | 0–3 ay | Üç soruyu cevaplamak: (1) 0.2 kazançları bağımsız sınamada tutuyor mu, (2) çağrışım ve olay belleği ölçülebilir bir yarar sağlıyor mu, (3) bilinmeyeni reddetme düzeltilebilir mi | En az bir işte basit bir tabana (örnek belleği, COBWEB ya da vektör arama) karşı önceden yazılmış eşikle üstünlük |
| B. Teknik olgunlaştırma | 3–6 ay | Sürüm denetimi, paketleme, performans; etiketsiz öğrenmenin iyileştirilmesi; ölçek | 1.000 kavramda kabul edilebilir doğruluk ve sorgu süresi; kurulabilir paket |
| C. Pilot | 6–12 ay | Tek bir kullanım alanında gerçek kullanıcıyla pilot | Pilot ortamında önceden belirlenmiş doğruluk ve yanlış tanıma sınırları |

**Durdurma ölçütü:** A aşamasının sonunda NRA hiçbir işte basit bir tabanı geçemiyorsa, proje ürün hedefinden çıkarılıp akademik yayın ya da açık kaynak araştırma kodu olarak sonlandırılmalıdır.

## 12. Talep edilen yönetim kararı

Üç seçenek değerlendirildi:

| Senaryo | Kaynak (varsayım) | Avantaj | Risk |
|---|---|---|---|
| 1. Araştırma olarak sürdürme | Kurucu + yarı zamanlı bir mühendis | Düşük maliyet; yön korunur | Yavaş; tek kişiye bağımlılık sürer |
| 2. Üniversite-sanayi Ar-Ge ortaklığı | Kurucu, bir mühendis, bir akademik danışman, bir yüksek lisans ya da doktora öğrencisi; kamu Ar-Ge desteği başvurusu | Bilimsel doğrulama ve yayın; bağımsız göz | Koordinasyon yükü; takvim |
| 3. Teknoloji girişimine dönüştürme | Tam zamanlı ekip, ürün ve satış kaynağı | Hız | Karşılaştırmalı kanıt olmadan erken; yatırım riski yüksek |

**Öneri: Senaryo 1 ile başlayıp A aşaması boyunca Senaryo 2'nin hazırlığını yapmak.** Senaryo 3 bugünkü kanıtla önerilmez.

Yönetimden istenen somut kararlar:

1. Üç aylık A aşamasının onaylanması ve bu süre için bir mühendislik kaynağının ayrılması.
2. Sürekli öğrenme ya da kavram oluşturma alanında çalışan bir akademik danışmanla temas kurulması.
3. A aşamasının başarı ve durdurma ölçütlerinin bugünden yazılı olarak kabul edilmesi.
4. Proje kodunun sürüm denetimine alınması ve yedeklenmesi (hemen; maliyeti ihmal edilebilir).
5. Patentlenebilirlik için ayrı bir uzman görüşü alınıp alınmayacağına karar verilmesi.

Üç ay sonra yönetimin önüne gelecek soru tek olmalıdır: NRA en az bir işte, basit bir alternatife göre ölçülebilir biçimde daha iyi mi?
