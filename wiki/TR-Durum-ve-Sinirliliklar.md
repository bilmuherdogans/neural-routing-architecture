# Durum ve Sınırlılıklar

NRA bugün çalışan bir araştırma prototipidir, ürün değildir. Yönetim değerlendirme paketi projenin teknoloji hazırlık seviyesini **TRL 3** (kavramın analitik ve deneysel olarak kanıtlanması) olarak değerlendirir. Kanıtlanmış en güçlü sonuç yönlendirmenin doğruluğudur: kesin rejim, sınanan 6.100 sorgunun hepsinde tam aramayla aynı sonucu verdi. Buna karşılık ad verilmeden öğrenme zayıftır, yerleşik yöntemlere karşı bir üstünlük gösterilmemiştir, ölçekleme sorusu açıktır ve sahada hiç denenmemiştir. Bu sayfa neyin çalıştığını, neyin henüz çalışmadığını ve önerilen sonraki adımı kaynaklarıyla birlikte özetler.

Kaynaklar: [`docs/management-review/NRA_EXECUTIVE_REPORT.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/management-review/NRA_EXECUTIVE_REPORT.md), [`NRA_TECHNICAL_ASSESSMENT.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/management-review/NRA_TECHNICAL_ASSESSMENT.md), [`NRA_EVIDENCE_REGISTER.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/management-review/NRA_EVIDENCE_REGISTER.md) (22 Kasım 2026) ve makalenin §10 ile "Sonuç" bölümü (`docs/article/celsushub/article.tr.html`).

---

## 1. Bugünkü durum

| Kalem | Durum | Kanıt |
|---|---|---|
| Teknik şartname | 0.1.0 dondurulmuş; 0.2.0-rc4 taslak, dondurulmadı (14.7–14.12 onay bekliyor) | [B-03] |
| Çekirdek kod | `src/nra/` altında 33 modül, 8.706 satır Python | [K-00] |
| Otomatik testler | Çekirdekte 107, kamera düzeneğinde 9; inceleme sırasında hepsi geçti | [T-01, T-11] |
| Mimari değişmezler | 15 değişmezin her biri otomatik denetleniyor | [T-10] |
| Bağımsız denetim betikleri | Rapor sayılarını ayrı kodla yeniden hesaplayan 21 betik (incelemede çalıştırılmadı) | [K-20] |
| Karşılaştırmalı deney | COBWEB/CLASSIT ve HNSW ile; protokol koşulardan önce yazıldı | [D-05, D-06] |
| Çalışan uygulama | Kamerayla nesne öğretme düzeneği, kılavuzlu deney modu | [K-17, D-11] |
| Paketleme, API belgesi, sürekli tümleştirme | Yönetim değerlendirmesi tarihinde yoktu | [M-01] |
| Sürüm denetimi | Değerlendirme tarihinde yoktu [B-05]; kod bugün bu GitHub deposunda yayımlanıyor | [B-05] |

**Teknoloji hazırlık seviyesi: TRL 3.** Gerekçe: kritik işlevlerin analitik ve deneysel kanıtı var (benzetim, karşılaştırma); bileşenler laboratuvar ortamında birlikte çalışıyor ama ilgili ortamda doğrulanmadı. Kamera düzeneği tek, dar bir işlev için TRL 4'e yaklaşıyor. Önerilen on iki aylık hedef, seçilecek tek bir kullanım alanında TRL 5'tir (`NRA_TECHNICAL_ASSESSMENT.md`, Bölüm 10; `NRA_EXECUTIVE_REPORT.md`, Bölüm 5).

Yönetim değerlendirmesinin hükmü: NRA bugün bir ürün adayı değil, iyi belgelenmiş bir araştırma mimarisidir. Sınırlı ve ölçütleri önceden yazılmış bir doğrulama yatırımını hak eder; daha büyük bir yatırım için gereken karşılaştırmalı kanıt yoktur.

## 2. Çalışanlar

- **Yönlendirme doğru.** Kesin rejim 6.100/6.100 sorguda tam aramayla aynı sonucu verdi [D-01]. 10.000 kavramlık hazır ağda bunun için sorgu başına ortalama 642 düğüm ziyaret edildi (tam aramanın %6,4'ü); deney kolunda 131.
- **Yapısal bütünlük.** On beş değişmez her yapısal değişiklikten önce denetleniyor; incelenen koşularda reddedilen değişiklik sayısı sıfır [T-10, D-03].
- **Tekrarlanabilirlik.** Tohumlu ve deterministik; aynı girdi aynı sonucu veriyor [T-07].
- **Ad verilerek öğretim.** Sentetik 48 nesnelik sınavda doğruluk 0,333 → 0,875 (tek koşu) [D-09].
- **Algılayıcıdan bağımsız çekirdek.** Kamera düzeneğinde göz, sekiz elle tanımlı özellikten ResNet-50 özetine geçirildi; çekirdek değişmedi [K-17].
- **Geriye uyumlu genişleme.** 0.2 uzantıları bayrakla açılıyor; kapalıyken 0.1.0'ın 95 testi değişmeden geçiyor [T-09].

Ayrıntı ve sayılar: [[Sonuçlar ve Değerlendirme|TR-Sonuclar-ve-Degerlendirme]].

## 3. Henüz çalışmayanlar ve gösterilmeyenler

| Sınırlılık | Ne ölçüldü | Kanıt |
|---|---|---|
| **Ad verilmeden öğrenme zayıf** | Sentetik dünyada 100 kategoride 0,40–0,42, 1.000 kategoride 0,07; görüntü sınavında adsız 0,333 (0.1.0) ve 0,281 (0.2) | [D-03, D-04, D-10] |
| **Yerleşik yöntemlere karşı üstünlük yok** | 100 kategoride COBWEB 0,543/0,639, NRA 0,424; 10.000 kavramda NRA 2.765, HNSW 334 skor hesabı | [D-05, D-06] |
| **Standart veri kümelerinde klasik yöntemlerin gerisinde** | Adlı öğretimde (k = 10) CORe50 NC, CORe50 NI ve OpenLORIS'te Gelişmemiş NRA 0,25 / 0,40 / 0,63, deneysel Gelişmiş NRA 0,73 / 0,73 / 0,61; Streaming LDA 0,82 / 0,82 / 0,98. Adsız öğrenmede Gelişmiş NRA, DP-means'in 12–16 puan gerisinde | [[Kıyaslama Testleri|TR-Kiyaslama-Testleri]] |
| **Ölçekleme açık** | Ziyaret üssü 0,94 (neredeyse doğrusal); atlama üssü 1,13 (doğrusalın üstünde); bütçeli rejim hedefi tutmadı | [D-02] |
| **Bilinmeyeni reddetme zayıf** | Sentetik sınamada öğretilmemiş nesneye yanlış "tanıyorum" 0,86–0,94; gerçek kamerada 12 sorunun 6'sı | [D-09, D-11] |
| **Eski bilginin korunması kanıtlanmadı** | Erken kategorilerin esnek doğruluğu 0,74 → 0,52 | [D-07] |
| **Ayırt edici yetenekler ölçülmedi** | Çağrışım ve olay belleğinin yararı, dağıtık çalışma, mesaj kaybına dayanıklılık | [B-10] |
| **Sahada denenmedi** | Kanıtlar simülasyonlardan ve masa başı kamera düzeneğinden geliyor; gerçek kamera kanıtı tek oturum | Makale §9; [D-11] |
| **Literatür taraması yapılmadı** | Özgünlük değerlendirmesi genel bilgiye dayanıyor | Makale §10; `NRA_TECHNICAL_ASSESSMENT.md` Bölüm 0 ve 8 |
| **Dağıtık değil** | "Merkezsiz" mimarinin karar biçimidir; simülasyon tek süreçte, tek dosyaya yazar | [B-12]; makale |
| **Kamerada cevabı NRA vermiyor** | 8766 sayfasında ekrandaki ana cevap örnek belleğinden gelir | [B-04, K-22] |

### 3.1 Bağımsızlık sınırı

0.2 uzantıları (P1–P6) ve ölçümleri, yönetim değerlendirme raporunu hazırlayan **aynı asistanla aynı gün** (22 Kasım 2026) tasarlandı, uygulandı ve ölçüldü [B-16]. Kabul ölçütleri koşulardan önce yazıldı ve sınama kümesi bir kez kullanıldı (`experiments/v02-measurements/STAGE0_freeze.json`); yine de bu, bağımsız bir değerlendirme değildir. Ayrıca:

- 0.2 görüntü sonuçları tek koşudur.
- Geliştirme ve sınama kümeleri aynı üreteçten gelir; "bağımsız" olan nesne kataloğudur, veri türü değil.
- Aday kuyruğunun sentetik kazancı yalnızca geliştirme tohumlarında ölçüldü; 1.000 kategoride tek tohum [D-12].
- Gerçek kamera sonucu tek oturumdur ve yerleştirme hatası şüphesi taşır [D-11].

### 3.2 Mühendislik açıkları

- Durum dosyaları `pickle` biçimindedir [M-02]; güvenilmeyen dosya yüklenmemelidir.
- Kapsam ölçümü ve performans regresyon testi yok [M-03].
- Kamera sayfasının JavaScript kodu (deney modu dahil) için otomatik test yok.
- Yapısal değişiklik başına tam durum kopyası alınıyor [K-21]; prototipte doğruluğu kolaylaştırır ama ölçeklenmez.
- 0.2 ayarında gözlem süresi 3 ms'den 18 ms'ye, bin kategorili koşu 141 sn'den 806 sn'ye çıktı [D-09, D-12].

## 4. Açık sorular

Makalenin "Sonuç" bölümü üç soruyu öne çıkarır:

1. **Basit tabanlara göre kazanç var mı?** Bu yapı, dondurulmuş bir göz üzerine kurulan basit yöntemlere (örneğin en yakın komşu) kıyasla ölçülebilir bir kazanç sağlıyor mu?
2. **Ölçekleme doğrusal altı tutulabilir mi?** Kavram sayısı arttıkça yönlendirme maliyeti doğrusal altı düzeyde tutulabilir mi?
3. **Adsız öğrenme kullanılabilir olur mu?** Ad verilmeden öğrenme kullanılabilir bir düzeye çıkarılabilir mi?

Yönetim değerlendirmesi buna iki soru ekler: çağrışım ve olay belleği ölçülebilir bir yarar sağlıyor mu, ve bilinmeyeni reddetme düzeltilebilir mi (`NRA_EXECUTIVE_REPORT.md`, Bölüm 11).

## 5. Önerilen sonraki adım: kapılı doğrulama aşaması

Yönetim değerlendirmesi ürün yatırımı değil, **üç aylık, kapılı bir bilimsel doğrulama aşaması** önerir (Aşama A). Aşamanın başarı ve durdurma ölçütleri önceden yazılır.

| İş paketi | Başarı ölçütü |
|---|---|
| A0. Sürüm denetimi, yedek, tek komutla test | Depo ve otomatik test |
| A1. 0.2 sonuçlarının bağımsız doğrulaması (yedek sınama tohumları 9100–9109, çok tohumlu görüntü sınavı) | Aday kuyruğu kazancı 10 sınama tohumunda eşiğin üstünde |
| A2. Çağrışım ve olay belleği için görev ve ölçü; basit tabanla karşılaştırma | Önceden yazılmış en az bir ölçüde tabanı geçmek |
| A3. Bilinmeyeni reddetme | Benzer yabancıda yanlış tanıma, örnek belleğinin düzeyine inmek |
| A4. Gerçek kamerada tekrarlı deney | En az 5 oturum; güven aralığıyla sonuç |
| A5. Literatür taraması ve konumlandırma | Yazılı özgünlük değerlendirmesi |

Kaynak: `NRA_TECHNICAL_ASSESSMENT.md`, Bölüm 12. İş gücü tahminleri belgede varsayım olarak işaretlidir.

- **Karar noktası (3. ay):** A2 ya da A3'te bir tabana karşı üstünlük var mı?
- **Durdurma ölçütü:** Hiçbir işte basit bir tabanı (örnek belleği, COBWEB ya da vektör arama) geçemiyorsa proje ürün hedefinden çıkarılır; akademik yayın ya da açık araştırma kodu olarak sürer.
- Üç ay sonraki tek soru: NRA en az bir işte, basit bir alternatife göre ölçülebilir biçimde daha iyi mi?

Sonraki aşamalar (teknik olgunlaştırma, pilot) ve katkı yolları: [[Yol Haritası ve Katkı|TR-Yol-Haritasi-ve-Katki]].

---

## Ayrıca bakınız

- [[Sonuçlar ve Değerlendirme|TR-Sonuclar-ve-Degerlendirme]]
- [[Yol Haritası ve Katkı|TR-Yol-Haritasi-ve-Katki]]
- [[Kullanım Alanları|TR-Kullanim-Alanlari]]
- [[Şartname ve Değişmezler|TR-Sartname-ve-Degismezler]]
- [[Sıkça Sorulan Sorular|TR-SSS]]
- [[Ana Sayfa|TR-Ana-Sayfa]]
