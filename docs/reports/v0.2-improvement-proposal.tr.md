# NRA — İyileştirme Önerisi Paketi

| Alan | Değer |
|---|---|
| Tarih | 22 Kasım 2026 |
| Statü | **Onaylandı ve uygulandı (22 Kasım 2026).** Belge sahibi: "hepsini onaylıyorum eksiksiz uygula ve finalde test et". Uygulama ve final sınama Bölüm 8'dedir. Bütün maddeler çekirdekte bayrakla açılır; bayraklar kapalıyken davranış 0.1.0'dır. Hüküm metinleri 22 Kasım 2026'da `NRA_v0.2_Sozlesme_taslak.md` (0.2.0-rc4) Bölüm 14.13–14.18'e yazıldı; taslak dondurulmadı |
| Dayanak | Bu oturumda yapılan dört ölçüm (Bölüm 2) ve 16 Kasım karşılaştırma raporu |
| Ölçüm dosyaları | `iyilestirme_onerisi/` klasörü (betikler, ham sonuçlar, sentetik akışın sayıları) |
| Dokunulmayanlar | `nra/` paketi, şartname dosyaları, `demo_webcam` kodu, kullanıcının bellek dosyaları |

Bu belge altı öneriyi tek pakette sunar. Her öneri için sorun, önerilen değişiklik, etkilediği şartname bölümü, sınama yolu, kabul ölçütü ve risk yazılıdır. Onay kutuları Bölüm 6'dadır. Bölüm numaraları `NRA_v0.1_Sozlesme.md` dosyasına göredir; hüküm metinleri onaydan sonra yazılır.

---

## 1. Özet

1. Kamera uygulamasında tanımayı bugün NRA değil, ayrı duran örnek belleği yapıyor. NRA'nın cevabı ekrana neredeyse hiç ulaşmıyor.
2. Örnek belleği tek nesnede çok iyi, ad verilmeden çok nesne öğretilince çöküyor (48 nesne 5 gruba yığıldı).
3. NRA aynı koşulda ayakta kalıyor ama zayıf: 48 nesneden 17 kavram, doğruluk %27.
4. Ön ölçüm, ilk önerimin (kavram içi örnek kanıtı) tek başına yetmediğini gösterdi. Soğuk başlangıcı düzeltiyor, ama kavramlar karışıkken yeni nesneleri reddetmeyi bozuyor.
5. Bu yüzden paket iki aşamalıdır: önce kavram oluşumunu düzelten maddeler (P2, P3, P4), sonra örnek kanıtı (P1).

## 2. Dayanak ölçümler

Hepsi kayıtlı veriyle, canlı belleğe dokunmadan yapıldı.

**2.1 Tek nesne (kayıtlı telefon dizisi, 24 öğretim + 1 ayrı sorgu)**

| Düzenek | Tanınan öğretim | Sorgu |
|---|---|---|
| Yalnız NRA, 64 boyut | 7 / 24 | tanınmadı |
| Yalnız NRA, 2048 boyut | 0 / 24 (kavram doğmadı) | tanınmadı |
| NRA + örnek belleği (bugünkü uygulama) | 24 / 24 | tanındı |
| NRA + P1 ön ölçümü (melez) | 21 / 24 | tanındı |

**2.2 Çok nesne (48 sentetik nesne, ResNet-50'den geçmiş; 6 öğretim, 4 sınama görünümü; 12 hiç öğretilmemiş nesne)**

| Düzenek | Grup / kavram | Sınama doğru | Yeni nesnede yanlış "tanıyorum" |
|---|---|---|---|
| Örnek belleği, adsız (bugünkü uygulama) | 5 | %10 | %81 |
| Yalnız NRA, adsız | 17 | %27 | %58 |
| NRA + P1 ön ölçümü (melez), adsız | 17 | %29 | %100 |
| P1 + P2 ön ölçümü, adlı, 64 boyut | 48 | %70 | %78 |
| Örnek belleği, adlı, 2048 boyut (en yakın nesne) | 48 | %95 | %6 |

**2.3 Çağrışım.** Dört nesne çifti üçer sahnede birlikte gösterildi; NRA dördünde de eşi hatırladı. Örnek belleğinde bu yetenek yok.

**2.4 Bu ölçümlerin sınırları**

- Çok nesneli veri sentetiktir; gerçek kamerayla yinelenmedi.
- P1 ön ölçümünün kabul kuralı ayarlanmadı; tek bir seçimle koşuldu. Kural: sorgunun, kavramın saklı örneklerine en yakın üç uzaklığının ortalaması, kavramın kendi örnekleri arasındaki aynı ölçünün en büyüğünü aşmıyorsa kabul.
- Ön ölçümler dış katmanla yapıldı; çekirdeğe gömülü bir uygulamanın sonucu farklı çıkabilir.
- Adlı ölçümlerde öğretim görünümleri kendi örnek listesindedir; yalnızca ayrı tutulan sınama ve sorgu sayıları bağımsızdır.

## 3. Ölçümlerin gösterdiği dört kök neden

| No | Kök neden | Kanıt |
|---|---|---|
| K1 | Kavram az ve karışık doğuyor | 48 nesneden 17 kavram; bin kategorili dünyada karşılaşmaların %52'si açıklanamayan bölgede |
| K2 | Kavram geç doğuyor | Telefon dizisinde ilk kavram 24. gözlemde; 2048 boyutta 28. gözlemde |
| K3 | Tek nesnede kanıt çöküyor | Karşılaştırma tabanı o nesneden oluşuyor; 24 öğretimin 7'si tanınıyor |
| K4 | Kullanıcının verdiği ad çekirdeğe ulaşmıyor | Aynı telefon iki turda üç kavrama bölündü; ad yalnızca düzeneğin dışında tutuluyor |

## 4. Öneriler

### P1 — Kavram içi örnek kanıtı

- **Sorun:** K3. Dağılım portresi, az örnekle kurulduğunda aynı nesnenin yeni görünümünü reddediyor.
- **Öneri:** Tanıma kanıtına ikinci bir bileşen eklenir: sorgunun, aday kavramın zaten saklanan öğrenme örneklerine yakınlığı. Arama yine yönlendirmeyle daralır; örnek karşılaştırması yalnızca açılan kavramlarda yapılır. Ayrı örnek belleği katmanı gereksizleşir.
- **Etkilenen bölümler:** 5.2 (kanıt), 7.5 (sonuç seçimi), 10 (bellek: örneklerin tanımada okunması), 13 (yeni eşik parametresi).
- **Ön ölçüm:** Telefon 7/24'ten 21/24'e çıktı, sorgu tanındı. Çok nesnede doğruluk değişmedi (%27'den %29'a), yeni nesnede yanlış tanıma %58'den %100'e çıktı.
- **Yorum:** Kavramlar temizken işe yarıyor, karışıkken zarar veriyor. Tek başına onaylanması önerilmez; P2–P4'ten sonra gelmelidir. Kabul kuralı kavramın yayılımına değil, komşu kavramlarla farka dayanmalıdır.
- **Kabul ölçütü:** Telefon dizisinde en az 20/24 ve sorgu tanınır; çok nesneli sınavda yeni nesnede yanlış tanıma yalnız NRA'nın değerini aşmaz; karşılaştırma protokolünün geliştirme tohumlarında doğruluk 0,05'ten fazla düşmez.
- **Risk:** Sorgu maliyeti açılan kavram başına örnek sayısı kadar artar; kesin rejim güvencesinin (7.7) yeni bileşenle nasıl korunacağı ayrıca yazılmalıdır.

### P2 — Adın kanıt olarak çekirdeğe girmesi

- **Sorun:** K4 ve K1. Kullanıcı "bu da telefon" dediğinde NRA bunu duymuyor.
- **Öneri:** Karşılaşma kaydına isteğe bağlı bir "aynı şey" işareti eklenir. Aynı işareti taşıyan gözlemler aynı kavramın üyesi sayılır: aday kümelerde birlikte tutulur, ayrı kavramlara düşmüşse birleştirme adayı olur. İşaret yoksa davranış 0.1.0 ile aynıdır.
- **Etkilenen bölümler:** 2.2 (karşılaşma kaydı), 8.2 (kanonik sahip), 9.2 ve 9.3 (doğum, birleştirme), 1.1 ile uyum (sistem dilsiz başlar; işaret dil değil, eşitlik bildirimidir).
- **Ön ölçüm:** Adlı öğretimde 64 boyutta doğruluk %70 (adsız NRA %27). Aynı adlı veriyle 2048 boyutlu örnek belleği %95; aradaki fark P5'e işaret ediyor.
- **Kabul ölçütü:** Adlı çok nesneli sınavda nesne başına tek kavram oranı en az %80; adsız akışta bütün mevcut testler ve tekrarlanabilirlik testi değişmeden geçer.
- **Risk:** İlke değişikliğine en yakın madde budur; "etiketsiz öğrenme" iddiasını sulandırmamak için işaretin isteğe bağlı kalması ve etiketsiz sonuçların ayrı raporlanması gerekir.

### P3 — Hızlı geçici kavram

- **Sorun:** K2. Doğum için altı üyeli küme, iki sahne ve sekiz deneme gerekiyor.
- **Öneri:** Üç tutarlı gözlemden sonra "geçici" statüde kavram açılır; tanımada kullanılır ama raporda geçici diye işaretlenir. Mevcut deneme koşulunu geçerse kalıcı olur, geçemezse üyeleri havuza döner.
- **Etkilenen bölümler:** 3.1 ve 3.3 (düğüm statüsü), 9.2 (doğum), 7.5 (geçici sonucun bildirimi), 12 (yeni değişmez: geçici kavram yapısal ebeveyn olamaz).
- **Ön ölçüm:** Yok.
- **Kabul ölçütü:** Telefon dizisinde ilk tanıma en geç 6. öğretimde; sentetik dünyada geri alınan geçici kavram oranı raporlanır ve doğruluk 0,05'ten fazla düşmez.
- **Risk:** Geri alma yolu yeni bir yapısal işlemdir; tek sayım değişmezi (8.2) için ayrıca kanıtlanmalıdır.

### P4 — Aday tıkanmasının giderilmesi

- **Sorun:** K1. Sekiz aday yuvası doluyor; adayın süresi ev sahibinin karşılaşmasıyla sayıldığı için seyrek görülen adaylar yuvayı bırakmıyor.
- **Öneri:** Adaya küresel bir süre aşımı eklenir ve kota, açıklanamayan bölgenin büyüklüğüyle orantılanır. Bu, 16 Kasım'da "şartname sahibi için gözlem" olarak not edilen konudur.
- **Etkilenen bölümler:** 9.1 ve 9.2, 13 (iki parametre).
- **Ön ölçüm:** Yok. Dayanak: karşılaştırma raporundaki %52 ve bu oturumdaki 17 kavram, 10 bekleyen aday.
- **Kabul ölçütü:** Bin kategorili geliştirme tohumlarında açıklanamayan bölge oranı %52'den en az 10 puan düşer; yüz kategoride doğruluk düşmez.
- **Risk:** Daha çok kavram, bellek ve arama maliyetini büyütür; karşılaştırmadaki "az kavram" üstünlüğü azalabilir.

### P5 — Boyutlar arası ilişki ve girdi genişliği

- **Sorun:** Model her boyutu bağımsız sayıyor. 2048'den 64'e inişte bilgi kayboluyor: aynı adlı veride 64 boyut %70, 2048 boyut %95.
- **Öneri:** İki seçenek ayrı ayrı sınanır. (a) Kavram başına boyut ağırlığı: kavramı arka plandan ayırmayan boyutların kanıta katkısı azaltılır. (b) Düzenekte girdi 64 yerine 128 veya 256 boyuta çıkarılır; bu şartnameyi değil yalnızca kalibrasyonu değiştirir.
- **Etkilenen bölümler:** (a) 5.1 ve 5.2; (b) yok, uygulama seçimi (17).
- **Ön ölçüm:** 2048 boyut ham haliyle kavram doğumunu geciktirdi; ara değerler ölçülmedi.
- **Kabul ölçütü:** Çok nesneli adlı sınavda doğruluk en az 0,10 artar; gözlem süresi 50 ms'yi aşmaz.
- **Risk:** (b) yeni kalibrasyon ve yeni göz kimliği gerektirir; eski bellek kenara konur.

### P6 — Sabit arka plan önseli

- **Sorun:** K3. Tek tür nesne gösterildiğinde karşılaştırma tabanı o nesneye kayıyor.
- **Öneri:** Arka planın taban önseli geniş ve sabit tutulur. 15 Kasım'da ölçüldü, kararı bekliyor.
- **Etkilenen bölümler:** 3.6 (BACKGROUND), 5.2.
- **Bilinen bedel:** Benzer renkli öğretilmemiş nesne daha kolay "tanınıyor".
- **Kabul ölçütü:** Telefon dizisinde tanıma artar; çok nesneli sınavda yeni nesnede yanlış tanıma %58'i aşmaz.
- **Not:** P1 onaylanırsa bu maddeye gerek kalmayabilir; ikisi aynı sorunu hedefliyor.

## 5. Önerilen sıra

| Aşama | Maddeler | Gerekçe |
|---|---|---|
| 0 | Ölçüm tabanını dondurmak | Telefon dizisi ve 48 nesneli akış bu paketin sınama kümesi olur; kabul ölçütleri koşudan önce yazılı |
| 1 | P4, sonra P3 | Kavram oluşumu düzelmeden öteki maddeler ölçülemiyor; ikisi de etiketsiz ilkeyi korur |
| 2 | P2 | En büyük ön ölçüm kazancı; ilke tartışması gerektirir |
| 3 | P1 | Kavramlar temizlendikten sonra anlamlı; ayrı örnek belleği o zaman kaldırılabilir |
| 4 | P5, gerekirse P6 | Kalan farkı kapatmak için |

Her madde ayrı deney kolu olarak yazılır, 0.1.0 davranışı varsayılan kalır ve sonuçlar karşılaştırma protokolündeki disiplinle (eşikler önceden, sınama tohumları tek kullanım) raporlanır. Bu paket, v0.2 taslağında bekleyen 14.7–14.12 maddelerinden bağımsızdır; onların yerine geçmez.

Şartnameye dokunmayan iki küçük iş bu sıradan bağımsız yapılabilir: sayfada NRA'nın ve örnek belleğinin cevabını yan yana göstermek, ve çok nesneli sınavı gerçek kamerayla yinelemek.

## 6. Onay kaydı

Bir madde, belge sahibi açıkça onaylayana kadar hüküm değildir.

| Madde | Karar | Tarih |
|---|---|---|
| Aşama 0: sınama kümesinin dondurulması | onaylandı, yapıldı | 22.11.2026 |
| P1 Kavram içi örnek kanıtı | onaylandı, uygulandı; düzenekte kapalı (ölçütü geçmedi) | 22.11.2026 |
| P2 Adın kanıt olarak girmesi | onaylandı, uygulandı; düzenekte açık | 22.11.2026 |
| P3 Hızlı geçici kavram | onaylandı, uygulandı; düzenekte açık | 22.11.2026 |
| P4 Aday tıkanması | onaylandı, uygulandı; düzenekte açık | 22.11.2026 |
| P5 (a) boyut ağırlığı / (b) girdi genişliği | onaylandı, uygulandı ve ölçüldü; düzenekte kapalı (ölçütü geçmedi) | 22.11.2026 |
| P6 Sabit arka plan önseli | onaylandı, uygulandı; düzenekte "güçlü önsel" biçimiyle açık | 22.11.2026 |

## 7. Dosyalar

`iyilestirme_onerisi/` klasöründe:

- `nra2048_olcum.py`, `nra2048_ikinci_tur.py` — yalnız NRA, 64 ve 2048 boyut, telefon dizisi.
- `ornek_bellegi_olcum.py` — örnek belleği açıkken aynı dizi.
- `cok_nesne_uret.py`, `cok_nesne.npz` — 48 + 12 sentetik nesnenin ResNet sayıları (görüntü saklanmadı).
- `cok_nesne_sinav.py` — adsız ve adlı sınav, yeni nesne, çağrışım.
- `p1_on_olcum.py` — P1 ve P1 + P2 ön ölçümü.
- Aynı adlı `.json` dosyaları ham sonuçlardır.

---

## 8. Uygulama ve final sınama (22 Kasım 2026)

### 8.1 Ne yapıldı

- **Çekirdek (`nra/`).** Yeni `Config.ext` bloğu (`nra/config.py`, sınıf `Ext`) ve yeni modül `nra/extensions.py`. Dokunulan öteki dosyalar: `candidates.py`, `learning.py`, `system.py`, `recognition.py`, `selection.py`, `graph.py`, `memory.py`, `schema.py`, `invariants.py`. Bütün bayraklar varsayılan olarak kapalıdır.
- **Kamera düzeneği.** `goz_core.py` P2, P3, P4 ve P6'yı açar; yazılan ad NRA'ya "aynı şey" işareti olarak gider; kayıtlı eski durum ilk açılışta yedeklenip yerinde yükseltilir. Sayfa, sonucun yanında NRA'nın kendi cevabını gösterir.
- **Yedek.** Değişiklik öncesi kod `yedek_0.1.0_20261122/` klasöründedir.
- **Testler.** Çekirdekte 107 test geçti (95 eski + 12 yeni, `tests/test_ext_v02.py`). Düzenekte 9 test geçti (öğrenme 8, HTTP 1). Kullanıcının canlı durum dosyasının bir kopyasında yükseltme, değişmez denetimi, gösterim ve kaydet/yükle sınandı.

### 8.2 Aşama 0

`iyilestirme_onerisi/ASAMA0_dondurma.json` dosyası kümelerin SHA-256 özetlerini, kabul ölçütlerini ve final öncesi dondurulan yapılandırmayı tutar. Geliştirme kümesi: telefon dizisi ve `cok_nesne.npz`. Sınama kümesi: ayrı katalogdan üretilen `cok_nesne_sinama.npz`; uygulama ve ayar seçimi bitene kadar değerlendirilmedi, bir kez koşuldu. Telefon dizisinin bağımsız bir eşi yoktur; telefon sayıları geliştirme verisidir.

### 8.3 Final sınama: yalnız NRA (örnek belleği yok), 48 nesne + 12 yeni nesne

| Ölçü | 0.1.0 | 0.2 (düzenekteki ayar) |
|---|---|---|
| **Adlı öğretim:** kavram sayısı | 24 | 48 |
| Adlı: sınama doğruluğu | 0,333 | **0,875** |
| Adlı: nesne başına tek kavram oranı | 0,333 | 1,000 |
| Adlı: yeni nesnede yanlış "tanıyorum" | 0,889 | 0,861 |
| **Adsız öğretim:** kavram sayısı | 24 | 14 |
| Adsız: sınama doğruluğu | 0,333 | 0,281 |
| Adsız: yeni nesnede yanlış "tanıyorum" | 0,889 | 0,944 |
| Gözlem süresi, ortalama / en uzun (adlı) | 3 ms / 38 ms | 18 ms / 155 ms |

Geliştirme kümesinde aynı ölçüler: adlı doğruluk 0,276 → 0,885; adsız 0,276 → 0,234; yeni nesnede yanlış tanıma 0,583 → 0,528 (adlı), 0,778 (adsız).

### 8.4 Telefon dizisi (geliştirme verisi), yalnız NRA

| Ölçü | 0.1.0 | 0.2 adsız | 0.2 adlı |
|---|---|---|---|
| İlk tanıma (kaçıncı öğretimden önce) | hiç | 5 | 5 |
| Öğretim sonrası tanınan (kalıcı kavramla) | 7 / 24 | 20 / 24 | 24 / 24 |
| Ayrı tutulan sorgu | tanınmadı | tanınmadı | tanındı |

### 8.5 Uygulamanın birleşik cevabı (örnek belleği + NRA), final sınama, adlı öğretim

| Ölçü | 0.1.0 | 0.2, uzlaşma kuralı kapalı (teslim edilen) | 0.2, uzlaşma kuralı açık |
|---|---|---|---|
| "Tanıyorum" ve ad doğru | 0,531 | 0,531 | 0,870 |
| "Tanıyorum" ve ad yanlış | 0,000 | 0,000 | 0,005 |
| "Emin değilim" | 0,469 | 0,469 | 0,125 |
| Yeni nesnede yanlış "tanıyorum" | 0,028 | 0,028 | 0,472 |
| NRA'nın kendi cevabı doğru | 0,000 | 0,865 | 0,865 |

Uzlaşma kuralı (iki yol aynı adı verirse "emin değilim" yerine "tanıyorum") paketteki maddelerin dışındadır ve belirgin bir bedeli vardır; bu yüzden kapalı teslim edildi (`goz_core.py`, `NRA_AGREEMENT_UPGRADE`). Açılması belge sahibinin kararıdır.

### 8.6 Madde madde hüküm

| Madde | Kabul ölçütü | Sonuç | Düzenekte |
|---|---|---|---|
| P2 | Tek kavram oranı en az 0,80; işaretsiz akışta testler değişmeden geçer | **Geçti** (1,00; 95 eski test geçti) | açık |
| P3 | Telefonda ilk tanıma en geç 6. öğretimde | **Geçti** (5) | açık |
| P4 | Kavram oluşumu ve doğruluk artar | **Kısmen.** Sentetik dünyada (100 kategori, geliştirme tohumları 1000 ve 1001) doğruluk 0,454 → 0,518 ve 0,406 → 0,480; kavram 96 → 104 ve 84 → 97. Bin kategoride (tohum 1000) açıklanamayan oran 0,613 → 0,057, doğruluk 0,055 → 0,178. Çok nesneli adsız görüntü sınavında kazanç yok (0,333 → 0,333) | açık |
| P6 | Telefon tanıması artar; yeni nesnede yanlış tanıma 0,583'ü aşmaz | **Kısmen.** Telefon geçti (sorgu tanındı). Yanlış tanıma sınama kümesinde 0,861; ölçüt aşıldı, ama aynı kümede 0.1.0 da 0,889 veriyor | açık (güçlü önsel) |
| P1 | Telefon en az 20/24 ve sorgu; yeni nesnede yanlış tanıma 0.1.0'ı aşmaz | **Geçmedi.** Tek başına sorguyu tanımadı; adsız akışta yanlış tanımayı artırdı (0,944 → 0,972), doğruluğu düşürdü (0,281 → 0,245) | kapalı |
| P5(a) | Adlı doğruluk en az 0,10 artar | **Geçmedi** (0,875 → 0,865). Adsız akışta 0,281 → 0,385 verdi; ayrıca incelenmeye değer | kapalı |
| P5(b) | Aynı ölçüt; süre 50 ms altında | **Geçmedi.** 128 boyut geliştirme kümesinde 0,885 → 0,932, 256 boyut 0,906; telefon sorgusu kayboldu. 64 boyutta kalındı, canlı bellek taşınmadı | kapalı |

### 8.7 Önerideki metinden sapmalar ve eklemeler

1. **P6 "sabit" değil "güçlü" önsel olarak açıldı.** Tam sabit referans çok nesnede her şeyi tanıdık saydı (yeni nesnede yanlış tanıma 1,00). Düzenekte referans, kalibrasyon evreninin 50 sözde-gözlemiyle başlar ve öğrenmeye devam eder. Tam sabit biçim `Ext.bg_fixed` ile çekirdekte durur.
2. **P4'e iki uygulama seçimi eklendi:** açıklanamayan havuzun kotası (64 → 512) ve havuz için toplaşmalı kümeleme (`cluster_method="agglo"`). İkisi de şartnamenin Bölüm 17 kapsamındadır. Sentetik dünyada toplaşmalı kümeleme 0.1.0'ın kümelemesinden iyi çıkmadı (0,478 ve 0,430); orada P4 eski kümelemeyle daha iyi.
3. **P2'de işaretli aday deneme süresi beklemez.** Aynı adı taşıyan altı gözlem biriktiğinde kavram doğar; eşitliği kullanıcı bildirdiği için gölge sınama aranmaz. İşaretli havuz kayıtları tazelemede düşürülmez.
4. **P3'te geçici kavram grafa girmez.** Geçici kavram, deneme süresindeki adayın kendisidir; tanımada bildirilir, kalıcı olunca aynı kimliği taşır. Böylece "geçici kavram yapısal ebeveyn olamaz" değişmezi kendiliğinden sağlanır.
5. **İkinci aşama güvencenin dışında.** P1, P3 ve P5(a) sorgu bittikten sonra çalışır; zarf ve kesin rejim güvencesi (7.2, 7.7) bu aşamayı kapsamaz. 256 kavrama kadar bütün kavramlara bakar.

### 8.8 Açık kalanlar

- **Adsız öğretim düzelmedi.** Ad verilmeden çok nesne öğretildiğinde NRA hâlâ zayıf ve seçilen ayar 0.1.0'dan biraz kötü. Paketin en büyük kazancı kullanıcının ad verdiği durumdadır.
- **Yeni nesneyi reddetme zayıf.** NRA öğretilmemiş nesnelerin çoğuna "tanıyorum" diyor; örnek belleği bu konuda çok daha iyi.
- **Gerçek kamera ölçümü yok.** Bütün çok nesneli sayılar sentetik biçimlerden gelir.
- **Şartname metni.** Maddeler 0.2 taslağına (rc4) 14.13–14.18 olarak yazıldı: P2, P3, P4 hüküm; havuz, kümeleme ve arka plan önseli uygulama seçimi; P1, P5 ve tam sabit referans kabul edilmeyen deney kolu. Taslaktaki 14.7–14.12 hâlâ onay bekliyor ve taslak dondurulmadı.
- **Bin kategorili sentetik dünya (P4 ölçütü): geçti.** Geliştirme tohumu 1000, 40.000 karşılaşma: açıklanamayan oran 0,613 → 0,057 (ölçüt: en az 10 puan düşüş), kavram 94 → 259, doğruluk 0,055 → 0,178. Toplaşmalı kümelemeyle 0,053, 251 kavram, 0,164. Tek tohumdur; koşu süresi 141 sn'den 806 sn'ye çıktı (toplaşmalı kümelemeyle 377 sn). Sınama tohumlarıyla doğrulanmadı.
