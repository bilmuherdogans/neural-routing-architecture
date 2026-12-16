# NRA — Teknik ve Bilimsel Değerlendirme

Neural Routing Architecture (Sinirsel Yönlendirme Mimarisi)

| Alan | Değer |
|---|---|
| Rapor tarihi | 22 Kasım 2026 |
| İncelenen durum | Proje kökü `RAI/`; şartname 0.1.0 (dondurulmuş), 0.2.0-rc4 (taslak); kod 22 Kasım 2026 |
| Kanıt kimlikleri | Köşeli ayraçtaki kimlikler `NRA_EVIDENCE_REGISTER.md` satırlarıdır |
| Kanıt sınıfları | KODLA DOĞRULANDI · TESTLE DOĞRULANDI · DENEYLE DESTEKLENDİ · TASARIM HEDEFİ · HENÜZ DOĞRULANMADI · ÇELİŞKİLİ |

---

## 0. Kapsam, yöntem ve sınırlar

**Yapılanlar.** Klasör ağacı çıkarıldı; `nra/` altındaki 33 modülün sınıf ve fonksiyon haritası satır numaralarıyla alındı; çekirdek akışlar (tanıma, öğrenme, aday, birleştirme, dizin, bellek, hatırlama, uzantılar) kaynak koddan okundu; şartnamenin değişmezler, mesajlaşma, tanıma, bellek ve hatırlama bölümleri kodla karşılaştırıldı; testler bu inceleme sırasında yeniden çalıştırıldı; deney sonuçları ham JSON dosyalarından yeniden toplandı ve grafikler bu dosyalardan üretildi (`grafikler/grafik_uret.py`).

**İncelenen kaynaklar.**

| Klasör | İçerik | Boyut |
|---|---|---|
| `nra/` | Çekirdek ve deney kolları | 33 dosya, 8.706 satır |
| `tests/` | Çekirdek testleri | 10 dosya, 1.857 satır |
| `karsilastirma/` | COBWEB/CLASSIT, HNSW, protokol, puanlayıcılar | 18 dosya, 4.554 satır |
| `bagimsiz_denetim/` | Rapor sayılarını ayrı kodla doğrulayan betikler | 21 dosya, 3.548 satır |
| `demo_webcam/` | Kamera düzeneği (iki sunucu, iki sayfa, örnek belleği) | 10 Python dosyası, 1.877 satır |
| `iyilestirme_onerisi/` | 0.2 uzantılarının ölçüm betikleri ve sonuçları | 11 dosya, 1.025 satır |
| `results/` | Ham deney çıktıları | 9 alt klasör |
| Kök dizin | Şartnameler, simülasyon raporu, karşılaştırma raporu, makale, öneri paketi | 9 belge |

**Okunmayan ya da kısmen okunan kaynaklar.**

- `nra/envelope_dyn.py`, `envelope_dyn_exp.py`, `search_arm.py`, `search_arm_exp.py`, `lift_bounds.py`, `coverage.py` (deney kolları; toplam yaklaşık 2.700 satır): yalnızca arayüz ve test düzeyinde incelendi; sonuçları projenin kendi raporundan alındı.
- `karsilastirma/_paketler/` (üçüncü taraf kütüphane kopyaları) ve `results/karsilastirma/*/durum/` (yaklaşık 300 MB durum dosyası): açılmadı.
- `demo_webcam/goz_resimler/`, `resimler/` ve bellek yedekleri: gerçek kamera görüntüsü içerir; mahremiyet nedeniyle açılmadı.
- `NRA_Makale.md`, `NRA_Herkes_Icin_Anlatim.md`, `NRA_Webcam_Deneme_Rehberi.md`: kanıt kaynağı olarak kullanılmadı.

**Sürüm geçmişi.** Projede Git deposu yok [B-05]. Sürüm bilgisi şartname belgelerindeki değişiklik geçmişinden, `yedek_0.1.0_20261122/` klasöründen ve dosya tarihlerinden çıkarıldı.

**Literatür.** Bu inceleme sırasında güncel bir akademik veri tabanı taraması yapılmadı. Bölüm 8'deki karşılaştırmalar, alanın yerleşik çalışmalarına ilişkin genel bilgiye ve projenin kendi "Önceki çalışmalar" bölümüne dayanır; özgünlük hükmü bu sınırla okunmalıdır.

**Uyarı: incelemeyi yapanın bağımsızlığı.** 22 Kasım 2026 tarihli 0.2 uzantıları ve bunların ölçümleri, bu raporu hazırlayan aynı yapay zekâ asistanıyla yazıldı. O bölümlerdeki değerlendirme tam bağımsız sayılmamalıdır; ikinci bir gözün denetimi önerilir.

---

## 1. Modül haritası

| Katman | Modül | Görev | Ana giriş noktaları |
|---|---|---|---|
| Veri modeli | `schema.py` | Özellik şeması, nicemleme, karşılaşma kaydı | `FeatureSchema.quantize` (:42), `EncounterRecord` (:68) |
| | `stats.py` | Tam sayı yeterli istatistikler | `SuffStats` |
| | `ids.py` | Kimlik ataması, yönlendirme zinciri | `IdRegistry.resolve` (:93) |
| | `graph.py` | Düğümler ve graf durumu | `ConceptNode` (:51), `IndexNode` (:89), `EntryNode` (:104), `Background` (:123), `State` (:188) |
| Olasılık | `model.py` | Önsel, öngörü, kanıt | `posterior_predictive` (:81), `evidence` (:149) |
| | `envelope.py` | Zarf ve üst sınır | `Envelope` (:26), `EnvTable.bounds` (:146) |
| Tanıma | `messages.py` | Mesaj ve maliyet sayacı | `Message` (:31), `Cost` (:70) |
| | `recognition.py` | Mesajlaşan sorgu | `QueryState` (:141), `run_query` (:367), `recognize` (:406), `exhaustive` (:427) |
| | `selection.py` | Sonuç seçimi ve durum | `select_result` (:100), `status_from` (:156) |
| Öğrenme | `learning.py` | Üç bölge, tek sayım, sahne kapanışı | `zone_of` (:31), `learn` (:117), `close_scene` (:260) |
| Yapı | `candidates.py` | Havuz, aday, doğum | `propose_candidates` (:199), `activate` (:319), `decide_candidates` (:358) |
| | `merge.py` | Birleştirme | `propose_merges` (:93), `apply_merge` (:186) |
| | `promotion.py` | Dizin terfisi | `apply_promotion` (:107) |
| | `indexing.py` | Dizin kurma, zarf yayımı | `_fix_overflow` (:121), `propagate_envelopes` (:228) |
| | `structure.py` | Sahiplik taşıma, kavram ekleme | `move_assignment`, `new_concept` |
| Bellek | `memory.py` | Dört depo, kayıp sayacı, sahne özeti | `Reservoir` (:34), `UnresolvedStore` (:84), `EpisodeMemory` (:124) |
| Hatırlama | `recall.py` | Çağrışım ve olay | `lift_lcb` (:30), `recall_associations` (:149), `recall_episodes` (:169) |
| Orkestra | `system.py` | Gözlem döngüsü, atomik yayın, pekiştirme | `observe` (:68), `transaction` (:116), `consolidate` (:135) |
| Denetim | `invariants.py` | Değişmez denetimleri | `check_structural` (:321) |
| Yapılandırma | `config.py` | Kurallar, parametreler, uygulama seçimleri, 0.2 bayrakları | `Params` (:78), `Impl` (:112), `Ext` (:169) |
| 0.2 | `extensions.py` | İşaret, kota, ikinci aşama | `post` (:264), `agglo_clusters` (:103) |
| Deney | `world.py`, `harness.py`, `metrics.py`, `experiments.py`, `report.py` | Sentetik dünya, koşu ve ölçü | — |

```mermaid
graph TD
  schema --> model --> envelope
  schema --> stats --> model
  ids --> graph
  model --> graph
  envelope --> graph
  memory --> graph
  graph --> recognition
  messages --> recognition
  selection --> recognition
  recognition --> learning
  graph --> indexing --> structure
  structure --> candidates
  structure --> merge
  structure --> promotion
  recognition --> candidates
  learning --> system
  candidates --> system
  merge --> system
  promotion --> system
  recall --> system
  invariants --> system
  config --> graph
  extensions --> system
  extensions --> candidates
```

Bağımlılıklar tek yönlüdür; çekirdek hiçbir algılayıcıya ya da uygulama koduna bağlı değildir. Üçüncü taraf bağımlılıkları `numpy` ve `scipy`'dir.

---

## 2. Belgedeki tanımın kodla doğrulanması

| Konu | Belgedeki iddia | Koddaki durum | Sınıf | Kanıt |
|---|---|---|---|---|
| 3.1 Düğüm türleri | CONCEPT, INDEX, ENTRY, BACKGROUND | Dört ayrı sınıf; ENTRY ve BACKGROUND graf başına tek | KODLA DOĞRULANDI | [K-01] |
| 3.2 Üç ilişki | Anlamsal, yönlendirme, sahiplik ayrı | `semantic_parents/children`, `routing_table/routing_parents`, `exclusive_stats/aggregate_stats` ayrı alanlar | TESTLE DOĞRULANDI | [K-02], [T-10] INV-14 |
| 3.3 Çok ebeveynli DAG | Yönlü döngüsüz; her kavrama girişten yol | Döngü ve erişilebilirlik denetimi her yayında | TESTLE DOĞRULANDI | [K-03], INV-2, INV-3 |
| | Öğrenmeyle çok ebeveynli kavram oluşur | Öğrenilmiş graflarda hiç oluşmadı; yalnızca kurulmuş graflarda ve testlerde var | HENÜZ DOĞRULANMADI | [D-03] |
| 3.4 Olasılık modeli | Student-t ve Beta-Bernoulli; boyutlar bağımsız | Aynen | TESTLE DOĞRULANDI | [K-05], [T-02] |
| | Eksik veri maskesi | Bilinmeyen boyut kanıta 0 katkı verir | TESTLE DOĞRULANDI | [K-05], [T-02] |
| 3.5 Yönlendirme | Mesaj tipleri, TTL, bütçe, üst sınır, budama, özgüllük, rakipler, iki rejim | Hepsi var | TESTLE DOĞRULANDI | [K-07]–[K-09], [T-03], [T-04] |
| | `NEIGHBOR_HELLO` mesajı | Şartnamede ayrılmış, kodda kullanılmıyor | TASARIM HEDEFİ | [B-11] |
| 3.6 Öğrenme | Üç bölge, kanonik sahip, tek sayım, ortak ata, havuz, yeniden değerlendirme | Hepsi var | TESTLE DOĞRULANDI | [K-10], [T-05] |
| 3.7 Pekiştirme | Doğum, bölme, birleştirme, dizin, terfi, atomik yayın, ileriye dönük sınama | Hepsi var | TESTLE DOĞRULANDI | [K-11]–[K-13] |
| 3.8 Bellek | Dört depo, kotalar, kayıp sayaçları | Hepsi var | TESTLE DOĞRULANDI | [K-14], INV-13 |
| 3.9 Hatırlama | Çağrışım (iki mod), olay, lift alt güven sınırı | Mekanizma var ve sınanıyor | TESTLE DOĞRULANDI (mekanizma) | [K-15], [T-05] |
| | Hatırlamanın doğruluğu ve yararı | Ölçüt tanımlı değil; yarar ölçülmedi. Lift sınırının kapsaması nominalin altında | HENÜZ DOĞRULANMADI / kısmen olumsuz | [D-08], [B-10] |
| Merkezi tablo yok | Her kavram kendi verisini tutar | Düğümler birbirine kimlikle başvurur; INV-13 nesne başvurusunu ve tablo boylarını denetler. Simülasyon tek süreçte `State.nodes` sözlüğüyle teslim yapar | KODLA DOĞRULANDI (mantıksal); gerçek dağıtım HENÜZ DOĞRULANMADI | [K-13b], [B-12] |
| Algılama ayrımı | Çekirdek yalnızca sayısal gözlem işler | Aynen; yalnızca `VISION` türü kabul edilir | KODLA DOĞRULANDI | [K-17], [K-19] |

---

## 3. Mimari diyagramlar

### 3.1 Üst düzey sistem

```mermaid
graph LR
  S[Algılayıcı<br/>ör. ResNet-50 + izdüşüm] -->|EncounterRecord<br/>sayılar + maske + sahne| SYS[System]
  SYS --> REC[Tanıma<br/>recognition.py]
  SYS --> LRN[Hızlı öğrenme<br/>learning.py]
  SYS --> CON[Pekiştirme<br/>candidates / merge / promotion / indexing]
  SYS --> RCL[Hatırlama<br/>recall.py]
  REC --> ST[(State<br/>graf sürümü)]
  LRN --> ST
  CON -->|aşamalı kopya + değişmez denetimi| ST
  RCL --> ST
```

`System.observe` (`system.py:68`) her gözlemde sırasıyla tanıma, öğrenme ve gerektiğinde pekiştirmeyi çağırır. Durumun tamamı tek bir `State` nesnesindedir; yapısal değişiklik bu nesnenin kopyasında yapılır.

### 3.2 Düğüm ve ilişki modeli

```mermaid
graph TD
  E[ENTRY<br/>yönlendirme tablosu, havuz,<br/>kısayollar] -->|yönlendirme| I1[INDEX]
  E -->|yönlendirme| C1[CONCEPT A]
  I1 -->|yönlendirme| C2[CONCEPT B]
  I1 -->|yönlendirme| C3[CONCEPT C]
  C1 -.->|özelleşme| C4[CONCEPT A1]
  C2 -.->|özelleşme| C4
  C1 ===|çağrışım sayacı| C3
  BG[BACKGROUND<br/>genel dağılım p0, sahne sayısı N]
```

Düz ok yönlendirme, kesikli ok anlamsal özelleşme, kalın çizgi çağrışımdır. Bir kavramın birden çok anlamsal ebeveyni olabilir (A1). INDEX düğümü yalnızca yönlendirir, kavram değildir ve cevap olarak dönmez (INV-14).

### 3.3 Gözlemden tanımaya

```mermaid
sequenceDiagram
  participant A as Algılayıcı
  participant E as ENTRY (toplayıcı)
  participant N as Düğümler
  A->>E: gözlem (nicemlenmiş, maskeli)
  E->>E: anlık görüntü: log p0, N
  loop her düzey
    E->>E: üst sınır < eşik olan dalları buda; bütçeyi uygula
    E->>N: RECOGNIZE (ebeveyn üzerinden)
    N-->>E: REPORT (kanıt, ebeveynler, çocuk üst sınırları)
    E->>N: EXPAND (açılacak çocuklar)
  end
  E->>N: EVALUATE (gerekirse atalar)
  E->>E: sonuç seçimi: en iyi, özgüllük, rakipler, sahip, durum
```

Kod: `QueryState.start` (:256), `on_message` (:266), `_select` (:195), `result` (:341), `select_result` (`selection.py:100`).

### 3.4 Gözlemden öğrenmeye

```mermaid
flowchart TD
  R[Tanıma sonucu] --> Z{Bölge}
  Z -->|güçlü: tek kavram eşiği geçti, rakip yok| S[Sahibin exclusive sayacı +1<br/>sahip ve atalarının aggregate sayacı +1<br/>etkin örnek, olay belleği]
  Z -->|belirsiz: rakip var ya da arama kısmi| U[En özgül ortak ata sahip olur<br/>çözülmemiş depoya yazılır]
  Z -->|açıklanamayan: hiçbiri eşiği geçmedi| P[ENTRY havuzuna yazılır]
  S --> B[BACKGROUND güncellenir<br/>zarflar yayımlanır]
  U --> B
  P --> B
  B --> G[Gölge değerlendirmeler:<br/>adaylar, birleştirme ve terfi denemeleri]
```

Kod: `zone_of` (`learning.py:31`), `common_ancestor` (:41), `apply_stats` (:108), `learn` (:117). Gölge değerlendirme modeller güncellenmeden önce yapılır (ileriye dönük sınama).

### 3.5 Yeni kavramın oluşması

```mermaid
stateDiagram-v2
  [*] --> Havuz: açıklanamayan gözlem
  Havuz --> Aday: kümeleme, küme ≥ n_aday, ≥ 2 sahne,<br/>örnek içi kazanç > eşik
  Aday --> Aday: sonraki her gözlemde gölge kazanç ölçülür
  Aday --> Kavram: N ≥ n_min ve ortalama kazanç > δ_ayır
  Aday --> Emekli: deneme penceresi doldu<br/>(0.2: ya da küresel süre aşımı)
  Kavram --> [*]: yönlendirme tablosuna eklenir, zarf yayımlanır
```

Kod: `propose_candidates` (`candidates.py:199`), `Candidate.observe` (:49), `decide_candidates` (:358), `activate` (:319). Aynı mekanizma bir kavramın kendi örnekleri üzerinde çalışınca "bölme" olur (ev sahibi ENTRY yerine kavramdır).

### 3.6 Mesaj yönlendirme

```mermaid
graph LR
  subgraph Yürütme yolu
    E[ENTRY] -->|RECOGNIZE| I[INDEX] -->|RECOGNIZE| C[CONCEPT]
    C -->|REPORT röle| I -->|REPORT röle| E
    E -->|EXPAND röle| I
  end
  subgraph Anlamsal yol
    E2[ENTRY] -->|EVALUATE / CONFIRM| P[ata kavram]
  end
```

Her röle bir atlamadır ve `Cost` sınıfında (`messages.py:70`) mesaj tipi başına sayılır. REPORT ve EXPAND yürütme yolundan, EVALUATE ve CONFIRM anlamsal bağlantılardan taşınır. Ölçümlerde atlama maliyetinin ziyaretten hızlı büyümesinin nedeni bu rölelerdir [D-02].

### 3.7 Bellek organizasyonu

```mermaid
graph TD
  C[CONCEPT] --> ST[İstatistik<br/>exclusive + aggregate<br/>kavram başına sabit]
  C --> AS[Etkin örnek<br/>rezervuar, kota 64]
  C --> UR[Çözülmemiş kayıt<br/>kota 32, süre aşımı 2000]
  C --> EP[Olay belleği<br/>kota 20; ilk 3 kalıcı]
  C --> SK[Sahne özeti<br/>KMV, k = 512]
  E[ENTRY] --> PL[Açıklanamayan havuz<br/>rezervuar]
  ALL[Her silme] --> LC[Kayıp sayaçları]
```

Kod: `memory.py`. Kotalar `config.py:97–106`.

### 3.8 Yapısal pekiştirme döngüsü

```mermaid
flowchart LR
  T[Tetik: N yeni gözlem] --> A1[1. Aday kararları]
  A1 --> A2[2. Birleştirme kararları]
  A2 --> A3[3. Terfi kararları]
  A3 --> A4[4. Çözülmemişlerin yeniden aranması]
  A4 --> A5[5. Yeni öneriler: aday, birleştirme, terfi]
  A5 --> A6[6. Kısayol bakımı]
  A6 --> A7[7. Süre aşımları]
```

Kod: `System.consolidate` (`system.py:135`).

### 3.9 Algılayıcı ve çekirdek

```mermaid
graph LR
  CAM[Kamera görüntüsü] --> SEG[Arka plan farkı, kırpma<br/>tarayıcı]
  SEG --> RN[ResNet-50, donmuş<br/>2048 sayı]
  RN --> PR[Sabit izdüşüm<br/>64 sayı]
  RN --> VM[Örnek belleği<br/>visual_memory.py]
  PR --> NRA[NRA çekirdeği]
  VM --> ANS[Ekrandaki cevap]
  NRA --> NOTE[NRA notu]
```

Çekirdek, okun solundaki hiçbir şeyi bilmez. Kamera uygulamasında ekrandaki cevabı örnek belleği verir; NRA'nın cevabı yalnızca örnek belleği "bilmiyorum" dediğinde ya da ayrı not olarak görünür (`goz_core.py:175`) [B-04].

### 3.10 Atomik değişiklik ve doğrulama

```mermaid
sequenceDiagram
  participant S as System.transaction
  participant K as Kopya (staged)
  participant V as check_structural
  S->>K: deepcopy(State)
  S->>K: değişikliği uygula
  S->>V: INV-1, 2, 3, 4, zarflar, INV-5 sondaları, INV-7, INV-14
  alt hata yok
    V-->>S: geçti
    S->>S: sürüm +1, kopyayı yayımla
  else hata var
    V-->>S: InvariantViolation
    S->>S: değişiklik reddedilir, kayda yazılır
  end
```

Kod: `system.py:116–133`, `invariants.py:321`. Maliyeti: her yapısal değişiklikte durumun tamamı kopyalanır (Bölüm 4.4).

### 3.11 NRA neden klasik bir veritabanı, bilgi grafı ya da en yakın komşu sistemi değildir?

| Özellik | Veritabanı / bilgi grafı | En yakın komşu dizini | NRA | Kanıt |
|---|---|---|---|---|
| Kayıtların kaynağı | Dışarıdan yazılır | Dışarıdan eklenir | Kavramlar gözlemlerden kendiliğinden doğar, birleşir, bölünür | [K-11], [K-12] |
| Saklanan şey | Kayıt ya da üçlü | Tek tek vektörler | Kavram başına olasılık dağılımı + sınırlı örnek | [K-05], [K-14] |
| Erişim | Anahtar ya da sorgu dili | Vektöre uzaklık | Olasılıksal kanıt; güvenli üst sınırla budama | [K-07], [K-09] |
| "Yok" cevabı | Kayıt yoksa boş | Her zaman en yakını döner; eşik dışarıdan konur | Eşik altı durum protokolün parçası | [K-09] |
| Yapı | Şema elle | Dizin yapısı anlamsız | Öğrenilen özelleşme hiyerarşisi | [K-03] |
| Yazma tutarlılığı | İşlem (transaction) | Yok | Değişmez denetimli atomik yayın | [K-13] |
| Kesinlik | Kesin | Yaklaşık | Kesin rejimde tam aramaya eşdeğer (ölçüldü) | [D-01] |

Bu farklar mekanizma düzeyindedir ve kodla doğrulanmıştır. Farkların **yarar** sağladığı ise ayrı bir sorudur ve ölçülen işlerde henüz gösterilmemiştir [D-05], [D-06].

---

## 4. Algoritmik ve matematiksel inceleme

### 4.1 Olasılık modeli ve kanıt

- **Sürekli boyut.** Normal-Inverse-Gamma önseli; öngörü Student-t: ν = 2aₙ, konum μₙ, ölçek² = bₙ(λₙ+1)/(aₙλₙ) (`model.py:81–110`).
- **İkili boyut.** Beta önseli; öngörü Beta-Bernoulli (`model.py:111–118`).
- **Kanıt.** E(c, x) = Σ_{k ∈ bilinen} [log p_c(x_k) − log p_0(x_k)] (`model.py:149`). p_0, bütün gözlemlerden öğrenilen arka plan dağılımıdır.
- **Doğum önseli.** Ev sahibinin o andaki öngörüsü, κ sözde-gözlem ağırlığıyla (`model.py:70`).
- **Nicemleme.** Girdiler 1/256 adımla tam sayıya çevrilir; istatistikler tam sayı toplamlardır. Bu, tekrarlanabilirliği ve tek sayım denetimini kesin kılar (`schema.py:42`).

**Varsayımların sonuçları.**

1. *Boyut bağımsızlığı.* Kanıt D terimin toplamıdır; ilişkili boyutlar aynı bilgiyi birden çok kez sayar ve kanıtı aşırı keskinleştirir. ResNet özeti gibi yoğun, ilişkili girdilerde bu etki beklenir. 22 Kasım ölçümünde 2048 boyutlu ham girdiyle 24 gözlemde hiç kavram doğmadı; 64 boyutlu izdüşümle doğdu [D-13]. Boyut ağırlığı kolu bu sorunu hedefledi, ölçütü geçmedi [D-09].
2. *Sabit eşik.* T_tanı = 6 nat bütün kavramlar ve bütün boyut sayıları için aynıdır. Kanıt D ile ölçeklendiği için aynı eşik 8 boyutta ve 64 boyutta farklı sertlikte çalışır. Kavram başına ya da boyuta göre ölçeklenen bir eşik yoktur. Bu, "bilinmeyeni tanıdık sayma" sorununun olası kaynaklarından biridir (doğrulanmadı).
3. *Öğrenilen arka plan.* Tek tür nesne gösterildiğinde p_0 o nesneye yaklaşır ve kanıt sıfıra iner. Kayıtlı telefon dizisinde 24 öğretimin 7'si tanındı [D-13]. 0.2'de arka plan önselinin sözde-gözlem ağırlığı büyütülerek hafifletildi (uygulama seçimi).
4. *Tek bileşen.* Her kavram tek bir tek tepeli dağılımdır. İki farklı görünümü olan nesne, görünümler alt kavram olarak doğana kadar düşük kanıt alır (şartname 16.2).

### 4.2 Üst sınır ve budamanın güvenliği

Her düğüm, alt ağındaki bütün kavramların (ν, konum, ölçek, q) parametrelerini boyut boyut kapsayan bir kutu zarf tutar. Üst sınır, her boyutta zarf içindeki en yüksek log-olasılığın toplamıdır (`envelope.py:146`).

- **Teorik güvence (koşullu).** Zarf alt ağdaki her kavramın parametrelerini kapsıyorsa ve boyut başına sup doğru hesaplanıyorsa U_u(x) ≥ max E(c, x) olur. ν ekseni parçalara bölünerek ve kayan nokta payı eklenerek hesaplanır (`nu_pieces = 12`, `bound_eps = 1e-9`).
- **Deneysel doğrulama.** Rastgele parametre ve gözlemlerle test (`test_envelope_bound_dominates_random_parameters`), her yapısal yayında rastgele sondalarla denetim (`check_inv5_probes`), ve tam aramayla 6.100 sorguda eşdeğerlik [D-01]. İhlal görülmedi.
- **Sınır.** Güvence biçimsel bir ispatla değil, yapı gereği ve deneyle desteklenir. Kutu zarf gevşektir: aynı protokol, alt ağın gerçek maksimumuyla (kahin) çalıştırıldığında büyüme üssü 0,32 olurdu; ölçülen 0,94'tür. Darboğaz protokol değil, zarf temsilidir [D-02].
- **Budama kuralı.** Dal, U < max(T, S_best − s_min) ise açılmaz (`recognition.py:180`). Bu, kazanana s_min'den yakın her rakibin değerlendirilmesini sağlar.

### 4.3 Kesin ve bütçeli rejim

- **Kesin rejim** (bütçe sınırsız): sınanan her sorguda tam aramayla aynı en iyi aday, raporlanan kavram, rakipler, durum ve sahip [D-01]. Koşul: zarflar güncel olmalı; kod model güncellemesi ile zarf yayımını aynı sürümde yapar.
- **Bütçeli rejim:** hata riski vardır ve ölçüldü. 0.1.0'ın üretim kolunda %95 isabete ulaşan her bütçe kesin rejim kadar ya da daha pahalı çıktı; hedef sağlanmadı [D-02]. Ayrı deney kolunda (fonksiyonel zarf + en iyi dal önce) 10.000 kavramda 131 ziyaret ve 0,74 büyüme üssü elde edildi; bedeli kayıt başına yaklaşık 16 kat zarf belleğidir ve bu kol üretim yoluna alınmadı (0.2 taslağı 14.12, onay bekliyor).
- **0.2 ikinci aşaması** (geçici kavram, örnek kanıtı, boyut ağırlığı) sorgudan sonra çalışır ve bu güvencenin dışındadır (0.2 taslağı 14.18).

### 4.4 Karmaşıklık

N kavram sayısı, D boyut, d graf derinliği, b tablo kapasitesi (8), V ziyaret edilen düğüm, A aday sayısı olsun.

| İşlem | Maliyet | Açıklama | Sınıf |
|---|---|---|---|
| Tek kanıt | O(D) | | Kod |
| Düğümde üst sınırlar | O(b · D · ν-parça) | Tablo başına en çok 8 kayıt | Kod |
| Kesin sorgu | O(V · b · D); V ölçümde ≈ N^0,94 | En kötü durumda V = N; ölçülen 0,064–0,088 · N | Deney [D-02] |
| Mesaj atlaması | Ölçümde ≈ N^1,13 (birleştirmesiz), N^1,00 (birleştirmeli) | Röle yolları derinlikle uzar | Deney [D-02] |
| Tam arama | O(N · D) | Karşılaştırma tabanı | Kod |
| Hızlı öğrenme (gözlem başına) | O(d · D) istatistik + O(A · D) gölge + zarf yayımı O(d · b · D) | Aday sayısı kotayla sınırlı | Kod |
| Havuz kümeleme | Sert EM: O(K² · n · D · yineleme); toplaşmalı: O(n²) uzaklık + O(k · n²) siluet | n ≤ havuz kotası | Kod |
| Yapısal değişiklik | **O(durumun tamamı)** kopya + değişmez denetimi | `copy.deepcopy(self.state)`; tam denetimde INV-7 bütün karşılaşma kaydını yeniden toplar | Kod (`system.py:123`) |
| Bellek | O(N · (D + kota · D + olay + sahne özeti)) | Kavram başına sabit; toplam doğrusal | Kod, [D-02] |
| Çağrışım hatırlaması (DIRECT) | O(komşu sayısı) | Yerel | Kod |
| Çağrışım (SUBTREE) | O(alt ağ · özet boyu) | KMV özeti; kesilirse yaklaşık | Kod |

**Mühendislik notu.** Yapısal değişiklik başına tam durum kopyası, prototipte doğruluğu kolay sağlayan ama ölçeklenmeyen bir seçimdir. Denetim kaydı (`AuditLog`) her karşılaşmanın nicemlenmiş kopyasını tutar ve süresiz büyür; şartname bunu "modelin dışında, deney düzeneği" sayar, ama üretim kullanımında çıkarılması ya da sınırlanması gerekir. 0.2 ayarında gözlem süresi 3 ms'den 18 ms'ye, bin kategorili koşu 141 saniyeden 806 saniyeye çıktı [D-09], [D-12].

Hiçbir ölçek için "sınırsız ölçeklenebilir" denemez: ölçülen en büyük öğrenilmiş graf 145 kavram, en büyük kurulmuş graf 10.000 kavramdır.

---

## 5. Test ve kalite incelemesi

Testler bu inceleme sırasında çalıştırıldı; ham çıktılar `test-ciktisi-pytest.txt` (107 geçti, 367 sn) ve `test-ciktisi-unittest.txt` (9 geçti) dosyalarındadır. Aşağıdaki sayılar o çıktılardan sayılmıştır.

| Test grubu | Dosya | Test sayısı | Başarılı | Başarısız | Tür | Kapsadığı özellik |
|---|---|---:|---:|---:|---|---|
| Bileşen | `tests/test_components.py` | 9 | 9 | 0 | Birim | Öngörü dağılımları, eksik veri, doğum önseli, zarf sınırı, lift formülü, olay politikası, üç bölge |
| Değişmez | `tests/test_invariants.py` | 18 | 18 | 0 | Değişmez / tümleşik | INV-1 … INV-15 ve terfi sonrası tam denetim |
| 0.1.0 hükümleri | `tests/test_v010.py` | 15 | 15 | 0 | Tümleşik / regresyon | Tek sayım, sahip, atlama sayımı, sahne sayaçları, sıralama kuralları, birleşme arşivi |
| Kesin eşdeğerlik | `tests/test_exact_equivalence.py` | 7 | 7 | 0 | Uçtan uca | Kesin rejim = tam arama; ziyaret tasarrufu |
| Tekrarlanabilirlik | `tests/test_reproducibility.py` | 3 | 3 | 0 | Determinizm | Aynı tohum aynı gidişat ve maliyet |
| Zarf deney kolu | `tests/test_envelope_dyn.py` | 19 | 19 | 0 | Deney kolu / özellik | Dinamik zarfın güvenliği |
| Arama deney kolu | `tests/test_search_arm.py` | 10 | 10 | 0 | Deney kolu | Arama sıraları ve fonksiyonel zarf |
| Lift sınırları | `tests/test_lift_bounds.py` | 14 | 14 | 0 | Deney kolu | Üç güven sınırı yöntemi |
| 0.2 uzantıları | `tests/test_ext_v02.py` | 12 | 12 | 0 | Birim / tümleşik | Bayraklar, işaret, geçici kavram, kota, örnek kanıtı, boyut ağırlığı, sabit referans, kayıt |
| **Çekirdek toplamı** | | **107** | **107** | **0** | | |
| Kamera öğrenme | `demo_webcam/test_learning.py` | 8 | 8 | 0 | Birim / regresyon | Örnek belleği, telefon regresyonu, 0.2 yükseltmesi |
| Kamera HTTP | `demo_webcam/test_api.py` | 1 | 1 | 0 | Uçtan uca | Gerçek model üzerinden öğret ve tanı |

**Gözlemler.**

- Özellik tabanlı test kütüphanesi (hypothesis gibi) kullanılmıyor; "özellik" testleri tohumlu rastgele sondalarla yapılıyor.
- Ayrı bir performans testi ya da regresyon eşiği yok; performans yalnızca deney koşularında ölçülüyor.
- Kapsam (coverage) ölçümü yapılmamış.
- Sürekli tümleştirme yok; testler elle çalıştırılıyor.
- Kamera sayfasının JavaScript kodu (deney modu dahil) için otomatik test yok.
- Testlerin çoğu küçük graflarda çalışır; 10.000 kavramlık eşdeğerlik deney koşularında doğrulanmıştır, test takımında değil.

### 5.1 Mimari değişmezler

İstekte "13 değişmez" denmektedir; şartnamede ve kodda **15 değişmez** vardır [B-01]. Her biri aşağıdadır.

| No | Tanım (kısa) | Kod | Doğrulama | Test | Açık / not | Güven |
|---|---|---|---|---|---|---|
| INV-1 | Kimlik bir kez verilir, anlam taşımaz, yeniden kullanılmaz | `ids.py`; `check_inv1` (:77) | Kimlik günlüğü taraması; her yayında | `test_inv1_…` | — | Yüksek |
| INV-2 | Tanıma grafı döngüsüzdür | `check_inv2` (:141) | Döngü araması; her yayında | `test_inv2_…` | — | Yüksek |
| INV-3 | Her kavrama girişten yol vardır | `check_inv3` (:151) | Erişilebilirlik; her yayında | `test_inv3_…` | — | Yüksek |
| INV-4 | Tablolar kapasiteyi aşmaz | `check_inv4` (:163) | Tablo boyları; her yayında | `test_inv4_…` | — | Yüksek |
| INV-5 | Üst sınır alt ağın en yüksek kanıtından küçük olamaz | `check_envelopes` (:190), `check_inv5_probes` (:209) | Zarf kapsaması + rastgele sonda | `test_inv5_…`, bileşen testi | Sonda sayısı az (2–8); biçimsel ispat yok | Orta-yüksek |
| INV-6 | Kanıt yoldan bağımsız; sorgu tek anlık görüntüde | `run_query` içinde sürüm denetimi (:377) | Çalışma anında hata | `test_inv6_…` | — | Yüksek |
| INV-7 | Tek kanonik sahip; aggregate = alt ağın exclusive toplamı | `check_inv7` (:233) | Karşılaşma kaydından yeniden hesap | `test_inv7_…` (2), `test_single_count_…` | Varsayılan "cheap" kipte tam yeniden hesap yapılmaz | Yüksek (tam kipte) |
| INV-8 | Her isteğe yanıt; sorgu sonlanır | `run_query` sonu (:398), `check_inv8_result` | İstek/yanıt eşleşmesi | `test_inv8_…` | Mesaj kaybı modellenmiyor | Yüksek (kayıpsız varsayımda) |
| INV-9 | Kesin rejimde budama güvenli; NO_MATCH yalnızca sınırla | Tam aramayla karşılaştırma | Deney + test | `test_inv9_…`, eşdeğerlik testleri | — | Yüksek |
| INV-10 | Aday üretim grafını ve tanıma cevabını etkilemez | Tasarım gereği; adaylar `state.candidates` içinde | Adaylı / adaysız cevap eşitliği | `test_inv10_…` | **0.2 geçici kavramı açıkken aday ayrı bir çıktı alanında bildirilir; değişmezin metni 0.2 için güncellenmedi** [B-13] | Yüksek (0.1.0); açık (0.2) |
| INV-11 | Yeniden oynatma sayaç artırmaz | `recognize(count_cost=False)` yolu | Önce / sonra özet karşılaştırması | `test_inv11_…` | — | Yüksek |
| INV-12 | Yapısal değişiklik atomik; denetimsiz yayın yok | `System.transaction` (:116) | Kopyada uygula, denetle, yayımla | `test_inv12_…` | `verify_structural="off"` seçeneği denetimi kapatır; karşılaştırma koşularının bir bölümü bu kipte | Yüksek (denetim açıkken) |
| INV-13 | Düğüm sınırlı yerel tablo dışında dizin tutmaz | `check_inv13` (:265) | Boyut ve başvuru denetimi | `test_inv13_…` | Yayın denetiminde çağrılmaz, yalnızca testte; `AuditLog` sınırsız büyür ("modelin dışında") | Orta |
| INV-14 | INDEX cevap olmaz; dizin bağlantısı özelleşme sayılmaz | `check_inv14_state` (:294), `check_inv14_result` (:303) | Tip denetimi | `test_inv14_…` | — | Yüksek |
| INV-15 | Saklanan her sayının sayılan olayı ve okuyanı tanımlı | `COUNTER_REGISTRY`, `check_inv15` (:58) | Alan kaydı karşılaştırması | `test_inv15_…` | Belgesel bir denetimdir; 0.2'nin yeni alanları (`State.links`) kayda eklenmedi mi, ayrıca doğrulanmalı | Orta |

İncelenen bütün koşu kayıtlarında reddedilen yapısal değişiklik sayısı sıfırdır [D-03].

---

## 6. Deneysel sonuçların incelenmesi

### 6.1 Deney kataloğu

| ID | Deney | Sürüm | Veri | Tohum | Karşılaştırma | Kaynak | Tekrarlanabilirlik |
|---|---|---|---|---|---|---|---|
| D-01 | Kesin rejim eşdeğerliği | 0.1.0 | Kurulmuş graflar 100 / 1.000 / 10.000 kavram; öğrenilmiş graflar | 2000–2004 (sınama) | Tam arama | `results/run_full/*.json` | Betik ve tohum var |
| D-02 | Sorgu maliyetinin ölçeklenmesi | 0.1.0 | Aynı | Aynı | Tam arama; kahin sınır | Aynı; simülasyon raporu 9.1–9.4 | Var |
| D-03 | Artımlı öğrenme | 0.1.0 | Sentetik dünya, 100 kategori / 10.000 karşılaşma; 1.000 / 40.000 | 5 ve 3 sınama tohumu | Gerçek hiyerarşiden kurulan graf | `results/run_full/learned_*.json` | Var |
| D-04, D-05 | Öğrenme karşılaştırması | 0.1.0 | Aynı dünyalar | 9000–9009 (tek kullanım) | COBWEB/CLASSIT (iki eşleme), etiketli referans | `results/karsilastirma/sinama/ozet.json` | Protokol önceden yazılı; seçimler dondurulmuş |
| D-06 | Arama karşılaştırması | 0.1.0 + deney kolu | 100 / 1.000 / 10.000 kavram | Aynı | HNSW (iki ayar) | Aynı (soru2) | Var |
| D-07 | Eski bilginin korunması | 0.1.0 | Kategoriler akışın ilk yarısına yayılmış | 3 tohum | — | Simülasyon raporu 9.7 | Ham dosya ayrıca incelenmedi |
| D-08 | Lift sınırının kapsaması | 0.1.0 | Geliştirme dünyaları | 1000–1003 | Üç sınır yöntemi | `results/coverage/`, `results/lift_bounds/` | Yalnızca geliştirme |
| D-09, D-10 | 0.2 uzantıları, görüntü | 0.1.0 ve 0.2 | 48 + 12 sentetik nesne, gerçek ResNet-50 | Tek akış sırası | 0.1.0; uzantı kolları | `iyilestirme_onerisi/olc_sinama.json` | Betik var; tek koşu |
| D-11 | Gerçek kamera | 0.2 | 12 nesne, 72 öğretim, 47 soru | Tek oturum | Örnek belleği | `demo_webcam/deney_kayitlari/deney-20261122-203259.json` | Tekrarlanamaz (canlı) |
| D-12 | Aday kuyruğu, sentetik | 0.2 kolu | 100 ve 1.000 kategori | 1000, 1001 (geliştirme) | 0.1.0 | `iyilestirme_onerisi/p4_sentetik_*.json` | Yalnızca geliştirme |
| D-13 | Telefon dizisi | 0.1.0 ve 0.2 | Kayıtlı 24 öğretim + 1 sorgu | — | Örnek belleği | `demo_webcam/test_data/phone_regression.npz`; test | Var (test) |
| D-14 | Birleşik cevap kuralı | 0.2 | 48 nesne sınama kümesi | Tek | — | `iyilestirme_onerisi/olc_duzenek_cok_nesne_sinama.json` | Betik var |

### 6.2 İstekte anılan sayıların doğrulanması

| İddia | Bulgu | Durum |
|---|---|---|
| 100 kategoride 0,42 doğruluk | 0,424 ± 0,045 (10 sınama tohumu, karşılaştırma); 0,397 ± 0,045 (5 tohum, simülasyon). İki değer farklı tohum kümelerindendir | DENEYLE DESTEKLENDİ [D-03, D-05] |
| COBWEB 0,54–0,64 | 0,543 ± 0,037 (aynı kavram sayısı), 0,639 ± 0,031 (aynı bellek; yaklaşık 20 kat kavram) | DENEYLE DESTEKLENDİ [D-05] |
| 1.000 kategoride 0,07 | 0,069 ± 0,016 (10 tohum); 0,070 ± 0,039 (3 tohum) | DENEYLE DESTEKLENDİ [D-04] |
| Aday kuyruğuyla bir tohumda 0,18 | 0,178; geliştirme tohumu 1000; tek tohum | DENEYLE DESTEKLENDİ, zayıf [D-12] |
| 10.000 kavramda HNSW karşılaştırması | NRA 2.765 skor hesabı, HNSW 334 (oran 8,28); deney kolu 403 (oran 1,21) | DENEYLE DESTEKLENDİ [D-06] |
| 48 nesnede 0,33 → 0,88 | 0,333 → 0,875; ad verilerek; tek koşu; bağımsız sınama kümesi | DENEYLE DESTEKLENDİ, tek koşu [D-09] |
| Adsız 0,28–0,33 | 0.1.0: 0,333; 0.2: 0,281 (sınama); geliştirme kümesinde 0,276 ve 0,234 | DENEYLE DESTEKLENDİ [D-10] |
| Gerçek kamerada 35'te 32 | NRA 32, örnek belleği 30; tek oturum; yerleştirme hatası şüphesi | DENEYLE DESTEKLENDİ, zayıf [D-11] |
| Yabancı nesnede yanlış tanıma | Sentetik sınama: 0,86–0,94; gerçek kamera: NRA 12'de 6, örnek belleği 12'de 4 | DENEYLE DESTEKLENDİ [D-09, D-11] |
| "13 mimari değişmez" | Şartname ve kodda 15 | ÇELİŞKİLİ [B-01] |

### 6.3 Grafikler

Hepsi ham dosyalardan üretilmiştir; farklı koşullar aynı grafikte birleştirilmemiştir.

| Grafik | Dosya | Kaynak | Uyarı |
|---|---|---|---|
| G1 Kategori sayısı / doğruluk | `grafikler/g1_kategori_dogruluk.png` | `ozet.json` soru1 | 1.000 kategoride "aynı bellek" COBWEB ayarı 10 tohumun 8'inde ağaç kuramadı |
| G2/G7 Kavram sayısı / sorgu maliyeti ve mesaj | `grafikler/g2_g7_kavram_sorgu_maliyeti.png` | `run_full/constructed_*.json` | Kurulmuş graflar; öğrenilmiş graflar bu ölçeğe ulaşmadı |
| G3 Yöntem karşılaştırması | `grafikler/g3_yontem_karsilastirma.png` | `ozet.json` | — |
| G4 Sürüm karşılaştırması | `grafikler/g4_surum_karsilastirma.png` | `olc_sinama.json` | Tek koşu; iki panel farklı koşul |
| G5 Bilinen / bilinmeyen | `grafikler/g5_gercek_kamera.png` | Deney kaydı | Tek oturum |
| G6 Bellek / kavram sayısı | `grafikler/g6_bellek_kavram.png` | `run_full/learned_*.json` | Kayıt sayısı; dar aralık |
| G8 Öğrenme süreci | `grafikler/g8_ogrenme_sureci.png` | Aynı | Ham kayıtta zaman içinde doğruluk eğrisi yok; kavram sayısı ve ziyaret gösterildi |
| G9 Aday kuyruğu | `grafikler/g9_aday_kuyrugu.png` | `p4_sentetik_*.json` | Yalnızca geliştirme tohumları |

![G1](grafikler/g1_kategori_dogruluk.png)
![G2](grafikler/g2_g7_kavram_sorgu_maliyeti.png)
![G5](grafikler/g5_gercek_kamera.png)

### 6.4 Sürekli öğrenme sorusu

- **Mekanizma olarak evet:** her gözlem anında işlenir, yeni kavram yeni düğümdür, eski düğümlerin sayaçlarına dokunulmaz [K-10].
- **Sonuç olarak belirsiz:** yeni kategoriler geldikçe erken kategorilerin doğruluğu düştü (esnek ölçüde 0,74 → 0,52) [D-07]. Projenin raporu bunun bir bölümünü yeni kavramların eski kavramların bölgesini paylaşmasına bağlıyor ve kalıcı bozulmanın ayrıştırılmadığını belirtiyor. "Eskiyi bozmadan öğrenir" iddiası bu veriyle desteklenmiyor; "ağırlık üzerine yazma türünde unutma yok" iddiası mekanizma düzeyinde doğru.

### 6.5 Hangi iddialar desteklendi, hangileri desteklenmedi

| İddia | Durum |
|---|---|
| Şartname çalışan koda çevrilebilir | Desteklendi |
| Kesin arama tam aramayla aynı sonucu verir | Desteklendi (sınanan aralıkta) |
| Kesin arama tam aramadan az düğüm ziyaret eder | Desteklendi (%6–9'u) |
| Ziyaret doğrusal altı büyür | Zayıf (üs 0,94) |
| Kontrol mesajı maliyeti kabul edilebilir | Desteklenmedi (üs 1,13) |
| Bütçeli arama %95 isabeti daha ucuza verir | Üretim kolunda desteklenmedi |
| Artımlı öğrenme anlamlı kavramlar kurar | Zayıf (0,42; kavramların yarısı yinelenen) |
| Var olan yöntemlerden daha iyi öğrenir ya da arar | Desteklenmedi |
| Ad verilerek öğretimde iyi çalışır (0.2) | Tek koşuyla desteklendi |
| Bilinmeyeni reddeder | Desteklenmedi |
| Çağrışım ve olay belleği yararlıdır | Ölçülmedi |
| Dağıtık çalışır | Ölçülmedi |

---

## 7. 0.1.0 ve 0.2 karşılaştırması

0.1.0 15 Kasım 2026'da donduruldu. 0.2.0-rc4 taslaktır; içinde iki grup madde vardır: 14.7–14.12 (onay bekliyor) ve 14.13–14.18 (22 Kasım'da onaylandı, koda işlendi). Taslak dondurulmadı. Kodda 0.2 davranışı `Config.ext` bayraklarıyla açılır; bayraklar kapalıyken 0.1.0'ın 95 testi değişmeden geçer [T-09].

| Uzantı | Amaç | Değişen dosyalar | Mekanizma | Test | Deneysel sonuç | Risk | Durum |
|---|---|---|---|---|---|---|---|
| "Aynı şey" işareti | Kullanıcının verdiği adın çekirdeğe ulaşması | `schema.py`, `memory.py`, `graph.py`, `learning.py`, `candidates.py`, `system.py`, `extensions.py` | İşaretli gözlem bağlı kavramın üyesidir; işaretli küme deneme beklemeden doğar; aynı işaret iki kavramı birleştirir | 2 test | Tek kavram oranı 0,33 → 1,00; doğruluk 0,33 → 0,88 | Hatalı işaret kavramı bozar ve yakalanamaz; "etiketsiz öğrenme" iddiasından uzaklaşma | Hüküm (14.13), kamera düzeneğinde açık |
| Geçici kavram | İlk tanımanın öne çekilmesi | `extensions.py`, `candidates.py`, `selection.py` | Deneme süresindeki aday eşiği geçerse ayrı alanda bildirilir | 1 test | Telefonda ilk tanıma: hiç → 5. öğretim | INV-10 metniyle gerilim; güvencenin dışında | Hüküm (14.14), açık |
| Aday kuyruğu | Aday yuvalarının tıkanması | `candidates.py`, `extensions.py` | Küresel süre aşımı; havuzla orantılı kota | 2 test | 1.000 kategoride açıklanamayan oran 0,61 → 0,06; doğruluk 0,06 → 0,18 (tek geliştirme tohumu) | Süre yaklaşık 6 kat; daha çok kavram | Hüküm (14.15), açık |
| Büyük havuz | Çok nesnede havuzun dolması | `graph.py`, `config.py` | ENTRY havuz kotası ayrı | 1 test | Ayrı ölçülmedi | Bellek | Uygulama seçimi |
| Toplaşmalı kümeleme | Küçük kümelerin ayrılması | `extensions.py`, `candidates.py` | Ortalama bağlantı, siluetle küme sayısı | Dolaylı | Görüntüde biraz iyi; sentetik dünyada sert EM'den kötü (0,478'e karşı 0,518) | Genel tercih yok | Uygulama seçimi |
| Güçlü arka plan önseli | Tek nesnede kanıtın çökmesi | Yalnızca yapılandırma | Arka plan önseline 50 sözde-gözlem | Kamera testi | Telefon 7/24 → 24/24 (adlı) | Bilinmeyeni reddetmeyi iyileştirmedi | Uygulama seçimi |
| Kavram içi örnek kanıtı | Aynı sorun, başka yol | `extensions.py` | Saklı örneklere yakınlıkla kabul | 2 test | Ölçütü geçmedi; adsız akışta zarar | — | Kabul edilmedi, kapalı |
| Boyut ağırlığı | İlişkili boyutların etkisi | `extensions.py` | Ayırt etmeyen boyutların katkısı azalır | 1 test | Adlıda değişim yok; adsızda 0,28 → 0,39 | Güvence dışı | Kabul edilmedi, kapalı |
| Tam sabit referans | Tek nesne sorunu | `graph.py` | Arka plan öğrenmez | 1 test | Yeni nesnede yanlış tanıma 0,97–1,00 | — | Kabul edilmedi, kapalı |

**Uyarılar.** 0.2 görüntü sonuçları tek koşudur. Geliştirme ve sınama kümeleri aynı üreteçten gelir; "bağımsız" olan nesne kataloğudur, veri türü değil. Ad verilerek öğretim ile ad verilmeden öğretim farklı problemlerdir; 0,33 → 0,88 farkının büyük bölümü, 0.1.0'ın kullanamadığı bir bilginin (ad) kullanılmasından gelir ve "aynı koşulda daha iyi öğrenme" olarak okunmamalıdır. Aynı koşulda (adsız) 0.2 biraz daha kötüdür.

---

## 8. Bilimsel özgünlük ve rakip yaklaşımlar

*Bu bölüm güncel bir literatür taramasına değil, yerleşik çalışmalara ilişkin genel bilgiye dayanır.*

| Yaklaşım | Karşılaştırılabilir olduğu problem | Bilgi temsili | Yeni kavram | NRA'nın olası avantajı | NRA'nın bugünkü dezavantajı | Deneyle kanıt |
|---|---|---|---|---|---|---|
| COBWEB / CLASSIT | Artımlı kavram hiyerarşisi | Olasılıksal kavram ağacı | Kategori yararı ölçüsüyle | Çok ebeveyn, yönlendirme, çağrışım; çok daha az kavram | Doğruluk düşük | Evet: NRA geride [D-05] |
| ART | Çevrimiçi kümeleme, kararlılık-esneklik | Prototip + uyanıklık eşiği | Eşleşme yoksa yeni birim | Hiyerarşi, olasılıksal kanıt | Karşılaştırma yok | Hayır |
| Artımlı kümeleme (BIRCH, akış kümeleme) | Akışta küme özeti | Küme özellikleri | Eşik aşımı | İleriye dönük sınama, hiyerarşi | Karşılaştırma yok | Hayır |
| Çevrimiçi Bayes (Dirichlet süreci karışımları) | Bileşen sayısı bilinmeyen kümeleme | Karışım modeli | Önselle | Yapı ve yönlendirme | İlkesel dayanağı daha zayıf: doğum kuralı sezgisel | Hayır |
| Sürekli öğrenme (ağırlık tabanlı) | Eskiyi unutmadan yeni görev | Ağ ağırlıkları | Yeniden eğitim | Ağırlık üzerine yazma yok; anında | Kendi algısını öğrenemez | Hayır |
| Açık dünya tanıma / yenilik saptama | Bilinmeyeni reddetme | Sınıflandırıcı + ret eşiği | Etiketleme sonrası | "Eşleşme yok" protokolün parçası | Ölçümde bilinmeyenin çoğunu tanıdık saydı | Evet: olumsuz [D-09] |
| Prototip tabanlı az örnekle öğrenme | Donmuş omurga + prototip | Sınıf ortalaması | Etiketli örnekle | Etiketsiz kavram, hiyerarşi | Etiketli durumda eşdeğer bir yapı; üstünlük gösterilmedi | Kısmen: örnek belleğiyle başa baş [D-11] |
| Hiyerarşik kümeleme | Toplu veri | Dendrogram | Yok (toplu) | Artımlı | — | Hayır |
| Bilgi grafları | Elle ya da çıkarımla ilişki | Üçlüler | Dışarıdan | İlişkiyi gözlemden öğrenir | Zengin ilişki türü yok (yalnızca "türüdür" ve "birlikte görülür") | Hayır |
| Vektör veritabanları / HNSW | Benzerlik araması | Tek tek vektörler | Eklemeyle | Kavram başına sabit bellek; kesin rejim güvencesi | Büyük kümelerde 8 kat pahalı | Evet: NRA geride [D-06] |
| RAG | Dil modeline dış bilgi | Metin parçaları + dizin | Belge ekleme | Kavram ve çağrışım | Metin algılayıcısı yok; ada göre erişim yok | Hayır |
| Bellek eklenmiş sinir ağları | Öğrenilen okuma/yazma | Türevlenebilir bellek | Eğitimle | Açıklanabilir, eğitimsiz | Görev öğrenemez | Hayır |
| Bilişsel mimariler (ör. HTM) | Beyinden esinli bellek | Seyrek dağıtık temsiller | Çevrimiçi | Açık olasılık modeli | Sıra ve zaman yok | Hayır |

**Özgünlük değerlendirmesi (üç düzey).**

1. *Bilinen yöntemlerin yeni birleşimi:* **Evet.** Artımlı olasılıksal kavram oluşturma, sınırla budanan arama, çağrışım ve olay belleği ile atomik yapısal değişikliğin tek bir sözleşmede birleştirilmesi.
2. *Farklı teknik mekanizma:* **Kısmen.** Tanımanın ağ protokolü terimleriyle (mesaj tipleri, TTL, röle yolları, atlama maliyeti) tanımlanması ve olasılık dağılımları üzerinde güvenli zarfla kesin budama, incelenen kaynaklarda bu biçimde bir arada görülmedi. Bunun gerçekten yeni olup olmadığı literatür taramasıyla doğrulanmalıdır.
3. *Bilimsel olarak doğrulanmış yeni katkı:* **Hayır.** Karşılaştırmalı bir üstünlük sonucu yok. Şartname de bunu açıkça yazıyor (Bölüm 16.3).

Patentlenebilirlik bu değerlendirmenin dışındadır; ayrı bir uzman görüşü gerekir.

---

## 9. Kullanım alanları

Sıralama mevcut mimariye yakınlık ve doğrulama maliyetine göredir.

| Sıra | Alan | Çözülen problem | NRA'nın rolü | Doğrudan kullanılabilir kod | Gereken yeni yetenek | En ucuz pilot | Başlıca risk |
|---|---|---|---|---|---|---|---|
| 1 | Kamerayla yerinde nesne öğretme | Yeniden eğitim olmadan yeni parça / ürün tanıtma | Öğrenen bellek | Çekirdek + `demo_webcam` | Bilinmeyeni reddetme; daha iyi nesne ayırma | Tek istasyon, 20–50 nesne, kayıtlı sınav | Basit örnek belleği aynı işi görebilir |
| 2 | Uç cihaz (edge) kişiselleştirme | Cihazda, veri çıkmadan öğrenme | Hafif bellek motoru | Çekirdek | Performans, paketleme, bellek tavanı | Tek cihazda süre ve bellek ölçümü | Kaynak sınırları |
| 3 | Yapay zekâ asistanı belleği | Oturumlar arası kalıcı, düzeltilebilir bellek | Vektör dizininin yanında kavram ve çağrışım katmanı | Çekirdek, hatırlama | Metin algılayıcısı, ada göre erişim, sıra | Tek kullanıcı notlarıyla çağrışım sorgusu | Olgun rakipler |
| 4 | Endüstriyel IoT | Makine durumlarının kendiliğinden kavramlaşması | Durum belleği | Çekirdek | Zaman ve sıra modeli | Kayıtlı sensör verisiyle çevrimdışı | Etiketsiz öğrenme zayıf |
| 5 | Akıllı tarım | Bitki / zararlı türlerinin yerinde öğretimi | Alan 1 ile aynı | Alan 1 | Dış ortam görüntüsü | Sera, sınırlı tür | Görüntü çeşitliliği |
| 6 | Telekomünikasyon | Ağ olaylarının kavramlaşması ve birlikteliği | Çağrışım | Hatırlama | Olay akışı algılayıcısı | Kayıtlı alarm verisi | Alan uzmanlığı; ölçek |
| 7 | Robotik | Ortamın sürekli öğrenilmesi | Uzun süreli bellek | Çekirdek | Gerçek zaman, eylem, çok duyu | Benzetim | Büyük yatırım |
| 8 | Güvenlik / insan izleme | — | — | — | Kişi algılayıcısı | Önerilmez | Biyometrik veri mevzuatı; yanlış tanımanın bedeli |

Hiçbir alan için müşteri görüşmesi ya da pazar verisi projede yoktur; ticari değer varsayımdır.

---

## 10. Mühendislik olgunluğu

| Boyut | Puan (1–5) | Gerekçe |
|---|---|---|
| Modülerlik | 4 | Tek yönlü bağımlılıklar; açık katmanlar; algılayıcı ayrı |
| Kod kalitesi | 4 | Tutarlı, yorumlu, şartname maddesine atıflı; tip ipuçları kısmi |
| Test edilebilirlik | 4 | Deterministik; kurulabilir graflar; değişmez denetimi |
| Dokümantasyon | 4 | Şartname ve raporlar çok ayrıntılı; kurulum ve API kılavuzu yok |
| Genişletilebilirlik | 3 | Bayraklı uzantı çalıştı; ikinci aşama güvencenin dışında kaldı |
| Performans | 2 | Saf Python; gözlem başına 3–18 ms küçük grafta; yapısal değişiklikte tam kopya |
| Ölçeklenebilirlik | 2 | Öğrenilmiş en büyük graf 145 kavram; maliyet üsleri olumsuz |
| Bellek yönetimi | 3 | Kotalar ve kayıp sayaçları örnek niteliğinde; denetim kaydı sınırsız |
| Hata yönetimi | 3 | Değişmez ihlali reddediliyor; girdi doğrulaması var; kurtarma senaryoları sınanmadı |
| Eşzamanlılık | Ölçülmedi | Tek iş parçacıklı olay kuyruğu; kamera sunucusunda tek kilit |
| Dağıtık çalışmaya hazırlık | 1 | Mantıksal ayrım var; ağ, serileştirme, kayıp ve hata modeli yok |
| Determinizm | 5 | Tohumlu; tam sayı istatistik; testle doğrulandı |
| Algılayıcı bağımsızlığı | 4 | Arayüz temiz; yalnızca bir duyu türü kabul ediliyor |
| Gözlemlenebilirlik | 4 | Karar günlüğü, maliyet ve kayıp sayaçları; izleme arayüzü yok |
| Güvenlik | Ölçülmedi | Çekirdek için tehdit modeli yok; durum dosyaları `pickle` (güvenilmeyen kaynaktan yüklenmemeli) |
| Üretime hazırlık | 1 | Sürüm denetimi, paket, sürekli tümleştirme, sürümleme, izleme yok |

**TRL.** Mevcut: **TRL 3**. Gerekçe: kritik işlevlerin analitik ve deneysel kanıtı var (benzetim, karşılaştırma); bileşenler laboratuvar ortamında birlikte çalışıyor ama ilgili ortamda doğrulanmadı. Kamera düzeneği tek işlev için TRL 4'e yakın. Hedef: 12 ayda seçilen tek kullanım alanında TRL 5.

---

## 11. Riskler

| Kategori | Risk | Olasılık | Etki | Mevcut kanıt | Önerilen çözüm | Doğrulama deneyi | Öncelik |
|---|---|---|---|---|---|---|---|
| Bilimsel | Kendiliğinden kavram oluşumu yetersiz kalır | Yüksek | Yüksek | [D-03, D-10] | Sahne içi sürekliliği zayıf işaret olarak kullanmak; kümelemeyi yeniden ele almak | Adsız akışta etiketli referansa yaklaşma | 1 |
| Bilimsel | Bilinmeyeni tanıdık sayma | Yüksek | Yüksek | [D-09, D-11] | Kavram başına eşik; tipik kanıta göre normalleştirme; örnek tabanlı veto | Benzer ve farklı yabancılarla ret oranı | 1 |
| Bilimsel | Basit tabanlara karşı üstünlük hiç gösterilemez | Orta | Çok yüksek | [D-05, D-06, D-11] | Çağrışım ve olay belleği için görev ve ölçü tanımlamak | Örnek belleğinin cevaplayamadığı sorularla karşılaştırma | 1 |
| Bilimsel | Boyut bağımsızlığı yüksek boyutta bozulur | Orta | Orta | [D-13] | Boyut ağırlığı ya da düşük ranklı kovaryans | Boyut taraması | 2 |
| Bilimsel | Yanlış birleşme ya da yinelenen kavram | Orta | Orta | Yinelenen kavram oranı ≈ 0,5 | Unutma / budama operatörü (0.1'de yok) | Yinelenme oranı | 2 |
| Mimari | Atlama maliyeti doğrusalın üstünde | Yüksek | Orta | [D-02] | Röle birleştirme; fonksiyonel zarf (14.12) | Ölçek deneyi | 2 |
| Mimari | Yapısal değişiklikte tam kopya | Kesin | Orta (ölçekte yüksek) | Kod | Artımlı yayın / kalıcı veri yapısı | Süre ölçümü | 2 |
| Mimari | Gerçek dağıtıma geçiş zor | Orta | Orta | [B-12] | Mesaj katmanını süreçler arası yapmak | İki süreçli deneme | 3 |
| Mimari | Sınırlı bellekte kayıp öğrenmeyi bozar | Orta | Orta | Kayıp sayaçları yüksek (10.000 karşılaşmada ≈ 5.300 rezervuar kaybı) | Kota duyarlılık analizi | Kota taraması | 3 |
| Ürün | Algılayıcının ayıramadığını NRA da ayıramaz | Yüksek | Orta | Küçük nesnelerin karışması [D-11] | Nesne ayırma ve ölçek normalizasyonu | Gerçek veri | 2 |
| Ürün | Hatalı kullanıcı işareti | Orta | Orta | 0.2 taslağı 16.2 | Geri alma ve çelişki uyarısı | Hatalı etiket deneyi | 3 |
| Ürün | Tek gerçek dünya oturumu | Kesin | Yüksek | [D-11] | Tekrarlı, kayıtlı deneyler | Çok oturum, çok kullanıcı | 1 |
| Ticari | Müşteri ihtiyacı doğrulanmadı | Yüksek | Yüksek | Veri yok | Aday müşteri görüşmeleri | — | 2 |
| Ticari | Olgun rakipler (vektör veritabanları) | Kesin | Yüksek | [D-06] | Rakibin yapamadığı işe odaklanmak | — | 2 |
| Ticari | Tek kişiye bağımlılık; sürüm denetimi yok | Kesin | Yüksek | [B-05] | Git, yedek, ikinci geliştirici | — | 1 (hemen) |
| Ticari | Fikrî mülkiyet belirsiz | Orta | Orta | — | Uzman görüşü | — | 3 |

---

## 12. Geliştirme yol haritası

İş gücü rakamları **varsayımdır**; projede kişi-ay kaydı yoktur.

### Aşama A — Bilimsel doğrulama (0–3 ay)

| İş paketi | Öncelik | Uzmanlık | İş gücü (varsayım) | Başarı ölçütü |
|---|---|---|---|---|
| A0. Sürüm denetimi, yedek, tek komutla test | Hemen | Yazılım | 2–3 gün | Depo ve otomatik test |
| A1. 0.2 sonuçlarının bağımsız doğrulaması: yedek sınama tohumları (9100–9109), çok tohumlu görüntü sınavı | 1 | Araştırma mühendisi | 3 hafta | Aday kuyruğu kazancı 10 sınama tohumunda eşiğin üstünde |
| A2. Çağrışım ve olay belleği için görev ve ölçü; basit tabanla karşılaştırma | 1 | Araştırmacı + danışman | 5 hafta | Önceden yazılmış en az bir ölçüde tabanı geçmek |
| A3. Bilinmeyeni reddetme | 1 | Araştırmacı | 4 hafta | Benzer yabancıda yanlış tanıma, örnek belleğinin düzeyine inmek |
| A4. Gerçek kamerada tekrarlı deney (resimli yönerge, çok oturum) | 2 | Mühendis | 2 hafta | En az 5 oturum; güven aralığıyla sonuç |
| A5. Literatür taraması ve konumlandırma | 2 | Akademik danışman | 2 hafta | Yazılı özgünlük değerlendirmesi |

**Karar noktası (3. ay):** A2 ya da A3'te tabana karşı üstünlük var mı? **Durdurma ölçütü:** hiçbirinde yoksa ürün hedefi bırakılır; çalışma yayın ya da açık araştırma kodu olarak kapatılır.

### Aşama B — Teknik olgunlaştırma (3–6 ay)

| İş paketi | Başarı ölçütü |
|---|---|
| B1. Etiketsiz kavram oluşumunun iyileştirilmesi | 100 kategoride COBWEB'in aynı kavram sayısındaki değerine eşiğin (0,05) içinde yaklaşmak |
| B2. Performans: tam kopyanın kaldırılması, sıcak yolların vektörleştirilmesi | 1.000 kavramda gözlem başına < 20 ms |
| B3. Arama çekirdeği kararı (14.12) ve röle birleştirme | Atlama üssü < 1 |
| B4. Paketleme, API, kalıcılık biçimi (`pickle` yerine) | Kurulabilir paket, sürümlü durum dosyası |
| B5. Ada göre erişim ve basit sorgu arayüzü | "Bununla ne görülür / en son ne zaman" sorguları |

**Karar noktası (6. ay):** pilot alanının seçimi. **Yön değiştirme ölçütü:** B1 başarısızsa ürün "etiketli yerinde öğretim" ile sınırlandırılır.

### Aşama C — Pilot (6–12 ay)

Tek alan, tek ortam, gerçek kullanıcı. Önceden yazılmış doğruluk ve yanlış tanıma sınırları; kullanım günlüğü; sonunda TRL 5 değerlendirmesi. **Durdurma ölçütü:** pilot sınırları iki yinelemede tutmuyorsa.

---

## 13. Yöneticilerin sorabileceği zor sorular

1. **Bu mimari gerçekten yeni mi?** Parçaları yeni değil; birleşimi ve protokol çerçevesi özgün görünüyor. Doğrulanmış bir bilimsel katkı henüz yok (Bölüm 8).
2. **Neden hazır yöntemler kullanılmıyor?** Kullanılıyor: görme hazır bir sinir ağından geliyor. NRA, o yöntemlerin yapmadığı işi (yerinde, kalıcı, açıklanabilir bellek) hedefliyor.
3. **NRA bir sinir ağı mı?** Hayır. Olasılık dağılımları tutan düğümlerden oluşan bir çizgedir [B-08].
4. **Büyük dil modellerinden farkı ne?** Dil modeli üretir ve akıl yürütür ama donuktur; NRA yalnızca tanır ve hatırlar ama sürekli öğrenir. Rakip değil, tamamlayıcıdır.
5. **Bir grafik veritabanından farkı ne?** Veritabanına kayıt yazılır; NRA'da kavramlar gözlemden doğar, birleşir, bölünür ve erişim olasılıksal kanıtla yapılır (Bölüm 3.11).
6. **Yeni kavramı nasıl öğreniyor?** Tanınmayan gözlemler havuzda birikir, kümelenir, aday olur; aday sonraki gözlemleri daha iyi açıklarsa kavrama dönüşür [K-11].
7. **Ne öğrendiğini nasıl biliyoruz?** Her kavramın üyeleri, doğum kararı ve kazancı kayıtlıdır; tanımada kanıt, rakipler ve yol bildirilir.
8. **Neden 1.000 kategoride doğruluk düşüyor?** Aday yuvaları tıkanıyor ve karşılaşmaların yarısından fazlası hiçbir kavrama gitmiyor. Aday kuyruğu bunu tek tohumda 0,06'dan 0,18'e çıkardı; hâlâ düşük [D-04, D-12].
9. **Bilinmeyen nesneleri neden yanlış tanıyor?** Tek bir sabit eşik var ve kavram dağılımları genişledikçe yabancı gözlemler de eşiği geçiyor. Kök nedeni kesinleşmedi (Bölüm 4.1).
10. **Güçlü yanlar deneyle kanıtlandı mı?** Kesin arama ve yapısal bütünlük evet. Çağrışım, olay belleği ve dağıtık çalışma hayır.
11. **Ne kadar ölçeklenebilir?** Ölçülen en büyük öğrenilmiş graf 145, kurulmuş graf 10.000 kavram. Maliyet üsleri 0,94 (ziyaret) ve 1,13 (atlama); yani bugün iyi ölçeklenmiyor.
12. **En büyük teknik engel?** Etiketsiz kavram oluşumunun kalitesi ve bilinmeyeni reddetme.
13. **Kaç kişilik ekip gerekir?** A aşaması için kurucuya ek bir araştırma mühendisi ve yarı zamanlı bir akademik danışman (varsayım).
14. **Ticari ürün olabilir mi?** Bugünkü kanıtla söylenemez. En yakın biçim, donmuş bir modelin yanında çalışan yerinde öğrenen bellek bileşenidir.
15. **Kim satın alır?** Doğrulanmadı. Aday: yeniden eğitim yapamayan ve verisini dışarı çıkaramayan küçük üretim ve laboratuvar ortamları.
16. **Yatırımı hangi veri haklı çıkarır?** Bugün yalnızca küçük, kapılı bir doğrulama yatırımını: çalışan kod, disiplin ve 0.2'deki olumlu sinyal. Büyük yatırım için tabana karşı üstünlük gerekir.
17. **Benzer araştırmalar var mı?** Evet, çok: artımlı kavram oluşturma, prototip tabanlı öğrenme, bellek eklenmiş sistemler (Bölüm 8).
18. **Patentlenebilir bir katkı var mı?** Bu rapor hüküm vermez; uzman görüşü gerekir.
19. **Altı ay sonra başarıyı nasıl ölçeceğiz?** Önceden yazılmış ölçütlerle: en az bir işte tabana üstünlük (3. ay), 1.000 kavramda kabul edilebilir doğruluk ve süre (6. ay).
20. **Hangi durumda durdurmayı önerirsiniz?** Üç ayın sonunda hiçbir işte basit bir tabanı geçemiyorsa.
21. **Sonuçlara güvenebilir miyiz?** 0.1.0 sonuçlarına büyük ölçüde: protokol önceden yazılı, sınama verisi tek kullanım, bağımsız denetim betikleri var. 0.2 sonuçları daha zayıf: tek koşu ve aynı gün içinde geliştirilip ölçüldü.
22. **Kamera demosu NRA'nın başarısını mı gösteriyor?** Kısmen. Ekrandaki cevabı örnek belleği veriyor; NRA aynı sorularda başa baş [B-04, D-11].
23. **Tek kişiye bağımlılık ne kadar ciddi?** Ciddi. Sürüm denetimi bile yok. İlk yapılacak iş budur.
24. **Açık kaynak yapılmalı mı?** Araştırma senaryosunda güven ve iş birliği kazandırır; ticari senaryoda fikrî mülkiyet kararından sonra değerlendirilmeli.
25. **En kötü senaryoda elde ne kalır?** İyi belgelenmiş bir şartname, çalışan bir referans uygulama, olumsuz sonuçlarıyla birlikte yayımlanabilir bir karşılaştırma çalışması ve yeniden kullanılabilir bir deney disiplini.
26. **"İnsan beyni gibi" denebilir mi?** Hayır. Beyinden esinlenmiştir; şartname de böyle bir iddiada bulunmaz.
27. **Rakipler aynı şeyi ekleyemez mi?** Vektör veritabanlarına kümeleme ve birliktelik eklemek mümkündür. NRA'nın farkı tek sözleşmede bütünlüktür; bunun savunulabilir bir üstünlük olup olmadığı gösterilmedi.

---

## 14. Belge-kod tutarsızlıkları ve açık noktalar

| ID | Konu | Açıklama |
|---|---|---|
| B-01 | Değişmez sayısı | İstekte 13; şartname ve kodda 15 |
| B-02 | Kod boyutu | Simülasyon raporu "yaklaşık 8.100 satır, 95 sınama" der; 0.2 eklemeleriyle 8.706 satır, 107 test. Rapor güncellenmedi |
| B-03 | Yürürlükteki şartname ile kod | 0.1.0 dondurulmuş; kod bayrakla açılan, 0.1.0'da tanımlı olmayan altı uzantı içeriyor. 0.2 taslağı dondurulmadı |
| B-04 | Kamera uygulamasında cevabı kim veriyor | Uygulama "NRA ile nesne öğrenme" olarak sunuluyor; ekrandaki cevap örnek belleğinden geliyor (`goz_core.py:175–193`) |
| B-05 | Sürüm denetimi | Git yok; sürüm geçmişi belgelerde |
| B-08 | Ad | "Neural" kelimesi yapıyı değil esini anlatır; içinde sinir ağı yok |
| B-10 | Ölçülmeyen yetenekler | Çağrışım ve olay belleğinin yararı, dağıtık çalışma, mesaj kaybına dayanıklılık |
| B-11 | Ayrılmış mesaj tipi | `NEIGHBOR_HELLO` şartnamede var, kodda kullanılmıyor (şartname de "ayrılmıştır" der) |
| B-12 | "Merkezi tablo yok" | Mantıksal olarak doğru ve denetleniyor; simülasyon tek süreçte bir sözlükle teslim yapıyor. Dağıtık kanıt yok |
| B-13 | INV-10 ile geçici kavram | 0.2'de aday tanıma çıktısında ayrı alanda bildiriliyor; değişmezin metni güncellenmedi |
| B-14 | Canlı test kayıtları | 22 Kasım'daki iki ön test (şişe/kupa ve plastik şişe) dosyaya yazılmadı; yalnızca tam deney kaydı var |
| B-15 | Çok ebeveynli öğrenme | Mimari destekliyor; öğrenilmiş graflarda hiç oluşmadı |

---

## 15. Sonuç

NRA, bağımsız bir araştırma mimarisi olarak tutarlı ve eksiksiz uygulanmış durumdadır; yeniden kullanılabilir bir bellek motoru olma yolunda mühendislik temeli vardır; ürünleşebilir bir teknoloji olduğu ise henüz gösterilmemiştir.

- **Bugün kodda çalışan:** şartnamedeki mekanizmaların tamamı ve altı 0.2 uzantısı.
- **Deneyle doğrulanan:** kesin aramanın tam aramaya eşdeğerliği, yapısal bütünlük, tekrarlanabilirlik; ad verilerek öğretimde iyi doğruluk (tek koşu).
- **Olumsuz çıkan:** karşılaştırmalı doğruluk ve arama maliyeti, etiketsiz öğrenme, bilinmeyeni reddetme, maliyetin ölçeklenmesi.
- **Hedef olarak kalan:** çağrışım ve olay belleğinin yararı, dağıtık çalışma, çok duyu, ada göre erişim.

Önerilen karar, sınırlı ve ölçütleri önceden yazılmış bir doğrulama aşamasıdır.
