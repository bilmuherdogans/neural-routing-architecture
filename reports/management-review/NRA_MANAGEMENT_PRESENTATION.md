# NRA — Yönetim Sunumu Taslağı

20 slayt · her slaytın altında konuşmacı notu · köşeli ayraçtaki kimlikler `NRA_EVIDENCE_REGISTER.md` satırlarıdır

---

## Slayt 1 — NRA: Neural Routing Architecture

**Sürekli öğrenen, açıklanabilir bir bellek mimarisi adayı**

- Teknik ve stratejik değerlendirme
- 22 Kasım 2026
- Kaynak: kod, testler ve ham deney çıktıları

> **Konuşmacı notu:** Bu bir tanıtım değil, bir değerlendirme. Bugün üç şeyi ayıracağız: kodda çalışan, deneyle doğrulanan ve henüz hedef olan. Sunumun sonunda sizden tek bir karar isteyeceğim: üç aylık, ölçütleri önceden yazılmış bir doğrulama aşaması.

---

## Slayt 2 — Çözülmek istenen problem

- Bugünkü yapay zekâ modelleri eğitildikten sonra **donar**
- Yeni bir şeyi **anında** öğrenemez
- Neyi nereden bildiğini **gösteremez**
- Tek bir bilgiyi **düzeltemez ya da silemez**
- Bilmediğini çoğu zaman **bildiğini sanır**

> **Konuşmacı notu:** Bunlar akademik sorunlar değil; sahada karşılaşılan sorunlar. Yeni bir ürün türünü tanıtmak için modeli yeniden eğitmek, hatalı bir bilgiyi çıkarmak için her şeyi baştan yapmak gerekiyor. NRA bu boşluğa yöneliyor.

---

## Slayt 3 — Mevcut çözümlerin sınırları

| Çözüm | İyi yaptığı | Yapmadığı |
|---|---|---|
| Yeniden eğitim | Doğruluk | Hız, maliyet, eskiyi koruma |
| Vektör veritabanı | Benzerini bulma | Kavram kurma, ilişki öğrenme |
| Bilgi grafı | İlişkileri saklama | Kendiliğinden öğrenme |

> **Konuşmacı notu:** Dış bellek fikri yeni değil ve pazarda olgun ürünler var. Hepsi "sakla ve benzerini getir" yapıyor. Hiçbiri gözlemden kendi kendine kavram kurmuyor ve kavramlar arasındaki birlikteliği öğrenmiyor. NRA'nın iddiası tam bu noktada.

---

## Slayt 4 — NRA'nın temel fikri

- Her kavram **ayrı bir düğüm**: kendi istatistiği, örnekleri, olayları, bağlantıları
- Erişim **içerikle**: adres yok, gözlemin kendisi yolu belirler
- Öğrenme **iki hızlı**: anında sayaç, sınanarak yapı
- Bellek **seçici**: her deponun sınırı var, her silme sayılır

> **Konuşmacı notu:** İsimdeki "Neural" yanıltmasın: içinde sinir ağı yok [B-08]. Bir ağ protokolü gibi çalışan, olasılık dağılımları tutan düğümlerden oluşan bir çizge. Görmeyi kendisi yapmıyor; hazır bir modelin çıktısını alıyor.

---

## Slayt 5 — Mimari bileşenler

- **Dört düğüm türü:** kavram, dizin, giriş, arka plan [K-01]
- **Üç ayrı ilişki:** anlamsal, yönlendirme, sahiplik [K-02]
- **Dört bellek deposu:** istatistik, örnek, çözülmemiş kanıt, olay [K-14]
- **On beş değişmez:** her yapısal değişiklikten önce denetlenir [T-10]

> **Konuşmacı notu:** Burada vurgulamak istediğim şey disiplin. Her yapısal değişiklik bir kopyada uygulanıyor, on beş kural denetleniyor, geçerse yayımlanıyor. İncelediğim bütün koşularda reddedilen değişiklik sayısı sıfır. Not: bazı belgelerde "on üç değişmez" geçiyor; doğrusu on beş [B-01].

---

## Slayt 6 — Bir nesne nasıl öğrenilir?

1. Tanınmayan gözlem **havuza** düşer
2. Benzerleri birikince **aday** olur
3. Aday, sonraki gözlemleri daha iyi açıklarsa **kavram** olur
4. 0.2 ile: kullanıcı ad verirse gözlemler **tek kavramda** toplanır

> **Konuşmacı notu:** Kritik nokta üçüncü adım: aday kendi doğduğu veriyle değil, ondan sonra gelen veriyle sınanıyor. Bu, uydurma kavramları azaltmak için. Dördüncü adım 22 Kasım'da eklendi ve en büyük kazancı o getirdi; birazdan sayıları göreceğiz.

---

## Slayt 7 — Bir kavram nasıl hatırlanır?

- **Tanıma:** "Bu ne?" — üst sınırla budanan arama
- **Çağrışım:** "Bununla ne görülür?" — birlikte görülme sayaçları
- **Olay:** "Bunu ne zaman gördüm?" — ilk ve şaşırtıcı karşılaşmalar

> **Konuşmacı notu:** İlk soru ölçüldü. İkinci ve üçüncü soru için mekanizma kodda var ve test ediliyor, ama ne kadar işe yaradığı hiç ölçülmedi [B-10]. Mimarinin rakiplerinden ayrılacağı yer büyük olasılıkla bu ikisi; bu yüzden önerdiğim ilk aşamanın merkezinde bunlar var.

---

## Slayt 8 — Mevcut prototip

- Şartname: 0.1.0 dondurulmuş, 0.2 taslak [B-03]
- Çekirdek: 33 modül, yaklaşık 8.700 satır [K-00]
- Karşılaştırma altyapısı: COBWEB ve HNSW ile
- Çalışan uygulama: kamerayla nesne öğretme
- **Teknoloji hazırlık seviyesi: TRL 3**

> **Konuşmacı notu:** Tek kişilik bir proje için olağanüstü derecede eksiksiz. Ama iki eksik var ve ikisi de önemli: sürüm denetimi yok [B-05], ve kamera uygulamasında ekrandaki cevabı aslında NRA değil yanındaki basit bir örnek belleği veriyor [B-04]. İkincisini saklamamak gerekiyor.

---

## Slayt 9 — Test altyapısı

- Çekirdekte **107 test**, kamera düzeneğinde **9 test** — bu incelemede çalıştırıldı, hepsi geçti [T-01, T-11]
- Tam tekrarlanabilir: aynı tohum, aynı sonuç [T-07]
- Raporlardaki sayıları ayrı kodla doğrulayan 21 denetim betiği [K-20]
- Eksik: sürekli tümleştirme, kapsam ölçümü, performans testi [M-03]

> **Konuşmacı notu:** Test sayısını belgeden okumadım, çalıştırdım. Yeni eklenen uzantılar kapalıyken eski 95 test hiç değişmeden geçiyor; yani yeni kod eski davranışı bozmuyor [T-09].

---

## Slayt 10 — Deney sonuçları: karşılaştırma

![Yöntem karşılaştırması](grafikler/g3_yontem_karsilastirma.png)

- 100 kategori: NRA **0,42**, COBWEB **0,54–0,64** [D-05]
- 1.000 kategori: NRA **0,07** [D-04]
- 10.000 kavramda arama: HNSW'den **8 kat pahalı** [D-06]

> **Konuşmacı notu:** Dürüst tablo bu. NRA, var olan yöntemleri bu deneylerde geçemedi. Bu sayılara güveniyorum çünkü kurallar deneyden önce yazıldı, sınama verisi bir kez kullanıldı ve sonuçlar aleyhte çıktığı halde raporlandı.

---

## Slayt 11 — Başarılı bulgular

- Kesin arama: **6.100 sorgunun hepsinde** tam aramayla aynı sonuç [D-01]
- Ad verilerek öğretim: doğruluk **0,33 → 0,88** [D-09]
- Aday kuyruğu: açıklanamayan gözlem oranı **%61 → %6** [D-12]
- Gerçek kamera: 35 soruda **32 doğru** [D-11]

> **Konuşmacı notu:** İlk madde sağlam. Diğer üçü olumlu ama zayıf kanıt: tek koşu, tek tohum ya da tek oturum. Bunları "kanıtlandı" diye değil "doğrulanmaya değer sinyal" diye okuyun. Ayrıca 0,33'ten 0,88'e çıkışın büyük bölümü, sisteme ad bilgisinin verilmesinden geliyor; aynı koşulda bir iyileşme değil.

---

## Slayt 12 — Henüz çözülmemiş sorunlar

- **Kendi kendine kavram kurma zayıf:** ad verilmeden 0,28–0,33 [D-10]
- **Bilinmeyeni tanıdık sayıyor** [D-09, D-11]
- **Maliyet ölçekle kötü büyüyor:** atlama üssü 1,13 [D-02]
- **Eski bilginin korunması kanıtlanmadı** [D-07]
- **Çağrışım, olay belleği, dağıtık çalışma ölçülmedi** [B-10]

![Sürüm karşılaştırması](grafikler/g4_surum_karsilastirma.png)

> **Konuşmacı notu:** İlk iki madde ürünleşmenin önündeki asıl engeller. Bir tanıma sistemi öğretilmemiş bir şeye "tanıyorum" diyorsa sahada kullanılamaz. Grafikte sağ panel önemli: ad verilmediğinde yeni sürüm biraz daha kötü.

---

## Slayt 13 — Alternatif yöntemlerle karşılaştırma

| | NRA | COBWEB | HNSW / vektör veritabanı |
|---|---|---|---|
| Kendiliğinden kavram | Var, zayıf | Var, daha iyi | Yok |
| Arama maliyeti (büyük küme) | Yüksek | — | Düşük |
| Kesinlik güvencesi | Var | — | Yok |
| Çağrışım ve olay | Var, ölçülmedi | Yok | Yok |
| Olgunluk | Prototip | Araştırma | Ürün |

> **Konuşmacı notu:** NRA'nın bugün öne geçtiği yer kesinlik güvencesi ve küçük kümelerde sorgu maliyeti. Ayırt edici olabilecek satır dördüncüsü, ve orada "ölçülmedi" yazıyor.

---

## Slayt 14 — Bilimsel katkı hipotezi

- **Bilinen yöntemlerin yeni birleşimi:** evet
- **Farklı teknik mekanizma:** kısmen (protokol çerçevesi, güvenli zarfla kesin budama)
- **Doğrulanmış yeni katkı:** henüz hayır

> **Konuşmacı notu:** "Dünyada ilk" ya da "benzersiz" demiyoruz ve dememeliyiz. Parçaların her biri literatürde var. Özgün olabilecek şey birleşim ve protokol bakışı. Bunun gerçekten yeni olup olmadığı için güncel bir literatür taraması gerekiyor; bu inceleme onu yapmadı. Patent konusu ayrı bir uzmanlık.

---

## Slayt 15 — Uygulama alanları

Mimariye yakınlığa göre sıralı:

1. Kamerayla yerinde nesne öğretme
2. Uç cihazda kişiselleştirme
3. Yapay zekâ asistanları için kalıcı bellek
4. Endüstriyel IoT
5. Robotik
6. İnsan içeren izleme — **önerilmez**

> **Konuşmacı notu:** Sıralamayı potansiyele göre değil, bugünkü koda yakınlığa ve doğrulama maliyetine göre yaptım. Birinci alan için çalışan bir düzenek var. Altıncı alan teknik olarak mümkün görünse de biyometrik veri mevzuatı ve yanlış tanımanın bedeli nedeniyle önermiyorum.

---

## Slayt 16 — Ticari potansiyel

- Konum: büyük modellerin **rakibi değil, yanındaki bellek bileşeni**
- Olası değer: yeniden eğitim yok, veri dışarı çıkmıyor, karar açıklanabiliyor
- **Müşteri ihtiyacı doğrulanmadı**
- Olgun rakipler var

> **Konuşmacı notu:** Burada ölçülü olmalıyız. Projede tek bir müşteri görüşmesi ya da pazar verisi yok. Ticari değer bir varsayım. Yol haritasında bunu sınayan bir adım var.

---

## Slayt 17 — Geliştirme ihtiyaçları

- **Hemen:** sürüm denetimi ve yedek
- **Bilimsel:** çağrışımın ölçülmesi, bilinmeyeni reddetme, etiketsiz öğrenme
- **Mühendislik:** performans, paketleme, kalıcılık biçimi
- **İnsan:** ikinci bir geliştirici, bir akademik danışman

> **Konuşmacı notu:** İlk madde bir günlük iş ve bugün yapılmalı; şu an tek bir disk arızası projeyi götürebilir. İnsan kaynağı ihtiyacı küçük ama kritik: tek kişiye bağımlılık en büyük operasyonel risk.

---

## Slayt 18 — Yol haritası

| Aşama | Süre | Soru | Kapı |
|---|---|---|---|
| A. Doğrulama | 0–3 ay | En az bir işte basit bir alternatifi geçiyor mu? | Evet → B; Hayır → durdur |
| B. Olgunlaştırma | 3–6 ay | 1.000 kavramda kullanılabilir mi? | Evet → C; Kısmen → kapsam daralt |
| C. Pilot | 6–12 ay | Gerçek ortamda sınırları tutuyor mu? | TRL 5 |

> **Konuşmacı notu:** Her aşamanın bir durdurma ölçütü var. A aşamasının sonunda NRA hiçbir işte basit bir tabanı geçemiyorsa, ürün hedefini bırakıp çalışmayı yayın ya da açık araştırma kodu olarak kapatmayı öneriyorum. İş gücü rakamları varsayımdır.

---

## Slayt 19 — Talep edilen destek

1. Üç aylık **A aşamasının onayı**
2. Bir **araştırma mühendisi** (tam zamanlı, üç ay)
3. Yarı zamanlı bir **akademik danışman**
4. Başarı ve durdurma **ölçütlerinin bugünden kabulü**
5. Patentlenebilirlik için **uzman görüşü** kararı

> **Konuşmacı notu:** Büyük bir yatırım istemiyorum, çünkü bugünkü kanıt onu haklı çıkarmıyor. İstediğim, doğru soruyu ucuza cevaplayacak kadar kaynak. Girişim senaryosunu bugün önermiyorum.

---

## Slayt 20 — Sonuç ve karar

- **Bugün:** iyi tasarlanmış, eksiksiz uygulanmış bir araştırma mimarisi
- **Kanıtlanan:** kesin arama, yapısal bütünlük, tekrarlanabilirlik
- **Kanıtlanmayan:** var olan yöntemlere üstünlük
- **Karar:** üç aylık, kapılı doğrulama aşaması

**Üç ay sonra tek soru: NRA en az bir işte, basit bir alternatife göre ölçülebilir biçimde daha iyi mi?**

> **Konuşmacı notu:** Bu projenin en değerli yanı kodu değil, soruları dürüstçe sorma alışkanlığı. Aynı alışkanlıkla üç ay sonra karşınıza ya açık bir "evet" ya da açık bir "hayır" ile geleceğiz. İkisi de bir sonuçtur.
