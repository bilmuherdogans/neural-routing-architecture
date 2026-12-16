# NRA v0.1 — Simülasyon Raporu

| Alan | Değer |
|---|---|
| Şartname | `NRA_v0.1_Sozlesme.md`, sürüm **0.1.0 (dondurulmuş)**. Kod ve bu rapor 0.1.0'a göredir (`nra.config.SPEC_VERSION = "0.1.0"`) |
| Kod | `nra/` (Python 3.13, numpy, scipy) · sınamalar `tests/` (pytest) |
| Deney çıktıları | `results/run_full/` (JSON + `summary.md`) · geliştirme ızgarası `results/dev_tuning/` · kahin sınır tanısı `results/oracle/` · ayrı deney kolları `results/search_arm/`, `results/lift_bounds/`, `results/envelope_dyn/` |
| Tarih | 15 Kasım 2026 |

Bu rapor, şartnamenin çalışır bir simülasyona çevrilmesini ve Bölüm 15.2 ölçümlerini anlatır. Sonuçlar olduğu gibi verilmiştir; sınama dünyalarında hiçbir parametre ayarlanmamıştır.

> **Sürüm notu.** Kodun ilk hali, işin başında okunan 0.1.0-rc1'e göre yazıldı; o sırada altı ayrıntı "onay bekliyor" durumundaydı. Şartname çalışma sırasında rc2'de revize edilip 0.1.0 olarak donduruldu. Kod bundan sonra 0.1.0'a taşındı ve bütün sınamalar ile deneyler 0.1.0 koduyla yeniden koşuldu. Geçişte nelerin değiştiği ve kalan çelişkiler Bölüm 12'de.

---

## 1. Özet

Şartname (0.1.0) Python'da çalışır bir simülasyona çevrildi: `nra/` altında ~8.100 satır (deney kolları dahil), `tests/` altında 95 sınama. Bölüm 3–11'in mekanizmalarının hepsi uygulandı:

- veri modeli, kanonik sahip ve tek sayım,
- olasılık modeli, kanıt, zarf ve güvenli üst sınır,
- düzey düzey mesajlaşma ve tanıma (kesin ve bütçeli rejim; röle yolları ve atlama sayımı),
- üç bölgeli hızlı öğrenme,
- doğum, birleştirme, `INDEX` kurulması ve terfisi,
- bellek ve hatırlama (`DIRECT` / `SUBTREE`).

Onaylanan altı ayrıntı tek bir yapılandırma noktasında toplandı. Bölüm 12'deki 15 değişmezin her biri otomatik sınanıyor ve hepsi geçiyor.

Bulgular (sınama dünyaları, dondurulmuş parametreler):

1. **Kesinlik tam.** Kesin rejimde NRA, 100, 1.000 ve 10.000 kavramlık kurulmuş graflarda ve öğrenilmiş graflarda 6100/6100 sorguda tam aramayla aynı sonucu verdi.
2. **Arama maliyeti doğrusala yakın büyüyor.** Sorgu başına ziyaret 8,8 → 72 → 642 (tam aramanın %8,8 → %6,4'ü); α = 0,94 ± 0,07. Aynı protokol gerçek alt ağ maksimumuyla (kahin sınır) α ≈ 0,32 verirdi. Darboğaz protokol değil, boyut boyut kutu zarfının gevşekliği.
3. **Kontrol mesajlarının atlama maliyeti ziyaretten hızlı büyüyor.** `REPORT` ve `EXPAND` yürütme yolundan röleyle taşınıyor. Birleştirmesiz sayımda (dondurulmuş varsayılan) atlama α = 1,13 ± 0,08 ile doğrusalın üstünde; 10.000 kavramda sorgu başına ~5.800. Aynı kenardaki aynı düzey röleler tam birleştirilirse (Bölüm 17 seçeneği; yalnızca sayım) α = 1,00 ± 0,08 ile yaklaşık doğrusal; ~2.900.
4. **Bütçeli rejim hedefi üretim kolunda tutmadı.** %95 Recall@1'e ulaşan her bütçe kesin rejim kadar ya da daha pahalı. Ayrı deney kolunda sıkı zarf + en iyi dal önce ile tasarruf var (madde 8). Düzey düzey aramada en iyi aday en derinde; baştan yineleme maliyeti katlıyor.
5. **Artımlı öğrenme zayıf.** 100 kategorili dünyada DCR ≈ 0,50, gerçek kategori doğruluğu 0,40. Gerçek hiyerarşiden kurulan grafta aynı değer 0,86. 1.000 kategorili dünyada 40.000 karşılaşmada yalnızca ~125 kavram oluştu (doğruluk 0,07). Bu, şartnamenin 16.2'de öngördüğü "nadir alt kavram" ve "kendinden emin yanlış tanıma" sınırlarının ölçekte görünmesi.
6. **Lift alt güven sınırı tutucu değil.** Geliştirme dünyalarında ölçülen kapsama nominal %95'in altında: `DIRECT` 0,71, `SUBTREE` 0,86. Aynı akış gerçek kategorilerle (durağan süreç) sayıldığında 0,83–0,87 ve 0,88–0,91. Açığın bir kısmı öğrenme sürerken sahiplerin kaymasından, kalanı formülün yaklaşıklığından (en çok seyrek çiftlerde) geliyor. 11.2 sınırı zaten "yaklaşık" diye niteliyor (Bölüm 9.9).
7. **Üç sınır yöntemi (ayrı deney kolu, yalnızca geliştirme dünyaları).** Dondurulmuş formül (CUR), Clopper–Pearson (CP) ve bootstrap (BOOT) aynı veride karşılaştırıldı; üretim formülü değişmedi, kazanan ilan edilmedi (Bölüm 9.9.1). Bağlantısı olan çiftlerde (1.000. sahne) kapsama CUR 0,72–0,91, CP 0,95–1,00, BOOT 0,94–0,96. CUR en sıkı sınırı veriyor ama hiç birlikte görülmemiş seyrek çiftlerde yanlış olumluya açık. CP ve BOOT ilk 5'te daha çok gerçekten ilişkili kavram getiriyor, ama seyrek çiftlerde LCB'leri neredeyse 0.
8. **Arama çekirdeği deney kolu (kurulmuş graflar, yeni sınama tohumları).** Kutu zarfı yerine bölmeli fonksiyonel zarf, düzey düzey yerine en iyi dal önce ve hibrit "önce dalış, sonra düzey düzey" sıraları denendi; her sorguda kesinlik korundu ve üretim yolu değişmedi (Bölüm 9.2.1). Hibrit sıra fonksiyonel zarfla 10.000 kavramda 249 ziyaret ve 16,5 turla düzey düzeyin (333; 8 tur) ile en iyi dal öncenin (131; 131 tur) arasında kalıyor; üssü düzey düzeyle aynı (0,88). 10.000 kavramda ziyaret 640'tan 131'e, büyüme üssü 0,94'ten 0,74'e iniyor; atlama üssü 1,13'ten 0,89'a. %95 Recall@1 bütçe 128'de sağlanıyor. Bedeli kayıt başına 16,5 kat zarf belleği ve (katı sırada) ziyaret kadar tur. `best_first` şartnameye (7.3) aykırıdır; kalıcı olması 0.2 onayı gerektirir.
9. **Fonksiyonel zarfın öğrenme sırasında güncellenmesi (ayrı deney kolu, yeni sınama tohumları 4000–4004).** Önceden yazılan ölçüte göre geçti (Bölüm 9.2.2). Yayımlanmış zarf, doğum, birleştirme, terfi ve `INDEX` kurulması dahil her sürümde gerçek zarfın üstünde kaldı; her sorgu tam aramayla aynı. Geliştirme tohumlarında seçilen politikayla (tembel daralma, fark yükü) arama + güncelleme toplamı üretimin, 1.000 kavramda atlamada 0,46, bağlantı baytında 0,64, mesaj baytında 0,82 katı; 10.000 kavramda 0,12 / 0,14 / 0,19 katı. Bu ölçeklerde güncelleme maliyeti aramadaki kazancı geri almıyor. İki çekince: sonuç fark kodlamasına bağlı (tam yükle 1.000 kavramda üretimden pahalı) ve yaklaşık 90 kavramlık öğrenilmiş graflarda fonksiyonel kolun baytı üretimin 2 katı. Üretim yolu değişmedi; 14.12 hakkında karar verilmedi.

Birincil hipotez bu deneylerde güçlü biçimiyle desteklenmedi. Kesinlik ve "daha az ziyaret" sağlandı; doğrusal altı büyüme zayıf, koordinasyon maliyeti olumsuz, bütçeli hedef sağlanmadı.

---

## 2. Bitti ölçütleri

| Ölçüt | Durum | Kanıt |
|---|---|---|
| Bölüm 12'deki 15 değişmezin her biri için otomatik sınama var ve hepsi geçiyor | Sağlandı | `tests/test_invariants.py` (her değişmez için bir sınama ve ekler) ile `tests/test_v010.py`; `python -m pytest tests -q` → 95 geçti (Bölüm 7) |
| Kesin rejimde, 100 ve 1.000 kavramlık sentetik dünyalarda `best_evidence_concept` her sorguda tam aramayla aynı | Sağlandı | `tests/test_exact_equivalence.py`: kurulmuş 100 ve 1.000 kavram (DAG), öğrenilmiş 100 kategorili dünya, `T_tanı = −∞` ile her sorgu. Deneylerde 6100/6100 (10.000 kavram ve 1.000 kategorili öğrenilmiş dünyalar dahil; Bölüm 8). `NO_MATCH` sorgularındaki tanım sorunu: B-1 |
| Ziyaret ve mesaj sayıları kavram sayısına göre raporlanıyor | Sağlandı | V_kavram, V_dizin, V_toplam, mesaj ve (0.1.0, 6.3) iki atlama sayımı (birleştirmesiz ve tam birleştirmeli); türlere göre, 100 / 1.000 / 10.000 kavram için; büyüme üssü α (Bölüm 9.1–9.3) |
| Sonuçlar tohum verilerek yeniden üretilebiliyor | Sağlandı | `tests/test_reproducibility.py` (aynı tohum → aynı öğrenme yolu, sayaçlar ve maliyetler); deney takımı sabit tohumlarla (`nra/experiments.py`); bütün rastgelelik tohumlu ve sıralamalar kimlikle deterministik. 0.1.0 taşımasından sonra ziyaret, Recall@1 ve öğrenme sayıları önceki koşuyla birebir aynı çıktı |
| Kod `nra/`, sınamalar `tests/`; şartname ve PDF'e dokunulmadı | Sağlandı | Bu oturum şartnameyi ve PDF'i yalnızca okudu |
| Kodun hangi sürüme göre yazıldığı belirtildi | Sağlandı | 0.1.0 (`SPEC_VERSION`, rapor başlığı; geçiş kaydı Bölüm 12) |

---

## 3. Kodun yapısı

| Modül | Şartname | İçerik |
|---|---|---|
| `config.py` | 13, 17 ve onaylanan kurallar | `Params` (Bölüm 13), `ApprovedRules` (onaylanan altı ayrıntı, tek nokta), `Impl` (uygulama seçimleri), `LIFT_Z = 1.645` |
| `ids.py` | 3.2, 11.3, INV-1 | Kimlik ataması ve günlük; `MERGED_INTO` / `RETIRED` / `PROMOTED_TO` çözümlemesi; birleşen kavramın olay arşivi |
| `schema.py` | 2 | Özellik şeması, karşılaşma kaydı, maske (bilinmeyen ≠ 0), nicemleme |
| `stats.py` | 3.3, 8.2 | Tam sayı yeterli istatistikler (`exclusive_stats` / `aggregate_stats`) |
| `model.py` | 5 | NIG → Student-t, Beta-Bernoulli, doğum önseli (κ), kanıt |
| `envelope.py` | 7.2 | Zarf (parametre kutusu) ve güvenli üst sınır |
| `graph.py` | 3, 4 | `CONCEPT`, `INDEX`, `ENTRY`, `BACKGROUND` düğümleri; bağlantı ve sahne sayaçları; deney kaydı |
| `messages.py` | 6 | Mesaj başlığı, türler, mesaj ve atlama sayaçları |
| `recognition.py` | 6, 7 | Olay kuyruğu, toplayıcı, düzey düzey sorgu, budama, bütçe, yineleme, röle atlamaları, tam arama |
| `selection.py` | 7.5, 7.6, 8.2 | Sonuç seçimi, nitelikli atalar, rakipler, kanonik sahip, durumlar |
| `learning.py` | 8 | Üç bölgeli kural, kanonik sahip ve tek sayım, `CONFIRM`, sahne ve çağrışım sayaçları |
| `indexing.py` | 7.1, 9.4, 8.4 | Yönlendirme tabloları, `INDEX` kurulması, zarf yayını (`PROTOTYPE_UPDATE`) |
| `candidates.py` | 9.2 | Havuz kümeleme, aday, gölge deneme, etkinleşme, emeklilik |
| `merge.py` | 9.3 | Birleştirme önerisi, iki kanallı gölge sınama, uygulama, arşiv |
| `promotion.py` | 9.5 | `INDEX` terfi sınaması ve uygulaması |
| `structure.py` | 8.2, 9 | Tek sayımlı birleşik istatistik, sahiplik taşıma, alt ağ sahne sayısının yeniden türetilmesi |
| `memory.py` | 10, 11.3 | Rezervuar, korunan depo, olay belleği, kayıp sayaçları, sahne özeti (KMV) |
| `recall.py` | 11 | `DIRECT` / `SUBTREE` çağrışım hatırlaması (lift LCB) ve olay hatırlaması |
| `invariants.py` | 12 | Değişmez denetimleri, INV-15 sayaç kaydı |
| `system.py` | — | Hepsini bağlayan `System`; atomik yapısal yayın (INV-12) |
| `world.py` | 17 | Sentetik dünya üreteci ve akış |
| `harness.py` | 15.3 | Kurulmuş graf düzeneği, sorgu kümeleri, karşılaştırma, α uydurma, kahin sınır tanısı |
| `metrics.py`, `experiments.py`, `report.py` | 15.2 | Ölçümler, deney takımı, özet tablolar |
| `coverage.py` | 11.2 | Lift LCB kapsama ölçümü (yalnızca geliştirme dünyaları) |
| `search_arm.py`, `search_arm_exp.py` | 7.2, 7.3, 17 (ayrı deney kolu) | Bölmeli fonksiyonel zarf ve en iyi dal önce arama; `box` + `level` üretimle aynı; seçim ve sınama yürütücüsü (üretim yolunu değiştirmez) |
| `envelope_dyn.py`, `envelope_dyn_exp.py` | 7.2, 8.4, 17 (ayrı deney kolu) | Fonksiyonel zarfın öğrenme sırasında güncellenmesi: gölge zarf, üç yayım politikası, yük modeli, bayt sayan arama motoru; seçim ve sınama yürütücüsü (üretim yolunu değiştirmez; üretim durumunu yalnızca okur) |
| `lift_bounds.py` | 11.2 (ayrı deney kolu) | CUR / CP / BOOT sınırlarının karşılaştırılması (yalnızca geliştirme dünyaları; üretim kodunu değiştirmez) |

Çalıştırma:

```bash
python -m pytest tests -q
```

```bash
python -m nra.experiments --out results/run_full --workers 20
```

```bash
python -m nra.report results/run_full > results/run_full/summary.md
```

---

## 4. Onaylanan altı ayrıntı (0.1.0'daki yerleri)

Altı kural rc1'de "onay bekliyor" olarak yazılmış, rc2'de revize edilmiş ve 0.1.0'da onaylanmıştır. Bölüm 14 artık yalnızca onay kaydıdır. Kod altısını da tek bir yapılandırma noktasında toplar: `nra/config.py` → `ApprovedRules`. Uygulanmamış bir seçenek verilirse (ör. eski rc1 lift formülü) `validate()` açık bir `NotImplementedError` verir.

| Kural (eski no) | 0.1.0'daki yer | Uygulandığı yer | Yapılandırma |
|---|---|---|---|
| `S_best`'in dağıtımı ve kontrol mesajlarının yolu (14.1) | 6.3, 7.3, 7.4 | `recognition.QueryState`: adaylar toplayıcıda birleştirilir. `REPORT`/`EXPAND` yürütme yolundan röleyle, `EVALUATE`/`CONFIRM` anlamsal bağlantılardan taşınır; her röle bir atlamadır. Mesaj ve atlama ayrı sayılır. `S_best` sorguya özgüdür ve yalnızca artar | `control_transport` |
| Deterministik sıralama (14.2) | 7.5 | `selection.order_key`: kanıt ↓, onaylanmış karşılaşma (`aggregate`) ↓, kimlik ↑. Beraberlik bulunan her yerde (raporlanan kavram, kanonik sahip) bu sıra | `deterministic_order`, `evaluate_counts_as_cost` |
| Kanonik sahip ve tek sayım (14.3) | 8.1, 8.2 | `selection.select_result`, `learning.common_ancestor`, `learning.apply_stats`. Güçlü bölgede `M` tekse sahip `reported_concept`; çoksa `M`'nin hepsinin altındaki en genel nitelikli düğüm. Belirsiz bölgede sahip, rakiplerin en özgül ortak atası. Güncellenen küme sahip ve bütün anlamsal ataları; `aggregate` benzersiz torunların `exclusive` toplamı. Sahibin atası olmayan ortak atalar sayaçla raporlanır | `canonical_owner_rule` |
| Lift'in yaklaşık alt güven sınırı (14.4) | 11.2 | `recall.lift_lcb`: 2×2 tablo, her hücreye +0,5, SE son terimi (2·L − 1)/N', LCB = exp(ln L − 1,645·SE) | `lift_interval`, `lift_pseudocount`; `LIFT_Z` |
| Olay belleğinin eleme politikası (14.5) | 11.3 | `memory.EpisodeMemory`, `learning.learn`. `episode_capacity` içinden `first_encounters_reserved` kalıcı; kalanlar şaşırtıcılığa göre; eşitlikte küçük `observation_id` silinir. Şaşırtıcılık model sürümüyle saklanır; birleşen kavramın ilk olayları eski kimlikle arşivde | `episode_policy`, `episode_tie_evict`; `Params.episode_capacity`, `first_encounters_reserved` |
| Çağrışım ve sahne sayaçları, iki sorgu modu (14.6) | 8.3, 11.2 | `learning.close_scene`: sayaçlar yalnızca kanonik sahipler arasında; `scene_count` ve `aggregate_scene_count`. `recall.recall_associations`: `DIRECT` ve `SUBTREE`; yanıt modunu belirtir | `association_scope`; `Impl.subtree_sketch_k` |

---

## 5. Bölüm 17: uygulama seçimleri

| Seçim | Uygulama | Yer |
|---|---|---|
| Havuzun kümelenme yöntemi | Sert EM (diyagonal Gauss + Bernoulli, maskeli). Bileşen sayısı 1..K arasında BIC ile seçilir (K ≤ 3 kavramda, ≤ 6 ENTRY'de). Başlangıç tohumlu k-means++. Kümelemeden önce havuz tazelenir: grafın şimdiki sürümünde artık o düğüme ait olmayacak örnekler düşer, sahiplikleri taşınmaz. Örnek içi ön süzgeç: küme modelinin ev sahibine göre ortalama log kazancı > 1 nat. Kabul kararı her zaman ileriye dönük gölge kazançla verilir | `candidates.py` |
| Zarfın gösterimi ve `sup` hesabı | Boyut başına (μ, s, ν) kutusu ve q aralığı. sup: μ → en yakın nokta; s → kırp(d) (log t, s'de tek tepeli, tepe s = d); ν → 12 geometrik parça, her parçada iki güvenli alt sınırın büyüğü. Kayan nokta için boyut başına 1e-9 güvenlik payı | `envelope.py` |
| `INDEX` gruplama sezgiseli | R-ağacı benzeri yapı. Sahibin tablosu taşınca kayıtlar Guttman ikinci dereceden bölmeyle (toplam zarf büyüklüğünü azaltan) iki `INDEX`'e ayrılır; `INDEX` taşınca ikiye bölünür. Yeni kayıt en az büyüme gerektiren `INDEX`'e iner | `indexing.py` |
| Bütçeli modda dal sırası | Düzey düzey; bütçe dolarken düzey içinde üst sınıra göre azalan, eşitlikte kimlik | `QueryState._select` |
| Gölge karışımın güncelleme kuralı | Sorumluluğu yüksek bileşene sert atama | `Candidate.observe`, `observe_merges` |
| Bağlam kanalının model ailesi | Öneri anındaki çağrışım komşuları sözlüğü (≤ 32) üzerinde bağımsız Beta-Bernoulli; z_t sahne kapanınca değerlendirilir | `merge.py` |
| Kısayolların seçimi ve elenmesi | ENTRY'deki sınırlı (16) space-saving sayacında en sık tanınan kök olmayan kavramlar. ≥ 20 denemede başarı < %30 olan kısayol atılır ve bekleme süresi boyunca geri alınmaz | `system.maintain_shortcuts` |
| Aynı kenarda aynı düzeye ait kontrol mesajlarının birleştirilmesi | Dondurulmuş varsayılan (birleştirmesiz sayım): yalnızca ebeveyn başına birleştirme; bir düzeyde aynı ebeveynin açılacak bütün çocukları tek `EXPAND`'de gider, ortak yol önekleri üzerindeki röleler ayrı sayılır. İkinci ölçü (tam birleştirmeli sayım): her düzeyde her yürütme yolu kenarı en çok bir `REPORT` ve bir `EXPAND` rölesi taşır. İkinci ölçü yalnızca sayımdır; cevapları ve ziyaretleri etkilemez. İki sayım yan yana raporlanır | `QueryState._open`, `_path_union`; `Cost.hops`, `Cost.hops_merged` |
| `SUBTREE` modunda sahne tekilleştirmesi | Her kanonik sahip, sahip olarak bulunduğu sahnelerin karmalarından en küçük 512'sini tutan birleştirilebilir bir KMV özeti saklar (düğüm başına sabit bellek). Alt ağ özeti, sahiplerin özetleri birleştirilerek hatırlama anında toplanır. Kesilme yoksa kesişim kesindir; varsa Jaccard kestirimidir ve sonuç "yaklaşık" işaretlenir | `memory.SceneSketch`, `recall._subtree` |
| Karşılaşmanın tek vektöre özetlenmesi | Algılayıcı sürekli özellikleri 1/256 çözünürlükte nicemlenmiş verir; NRA tam sayı birimlerinde sayar (INV-7 ve INV-11 kesin sınanır) | `schema.py` |
| Sentetik dünya üreteci | Hiyerarşik kategori ağacı: kökler uzak ve geniş, çocuklar ebeveyn bölgesinde daha dar ve kaymış; iç kategoriler 0,3 ağırlıkla yayar. Temalardan sahneler (3–6 karşılaşma), %5 bilinmeyen boyut, 8 sürekli + 8 ikili özellik | `world.py` |

---

## 6. Şartnamenin belirsiz bıraktığı noktalar ve verilen kararlar

Her karar kodda bir açıklamayla işaretlidir; çoğu `Impl` üzerinden değiştirilebilir. Sözleşme hükmü sayılmamalıdır. rc1'de belirsiz olup 0.1.0'ın hükme bağladığı noktalar (eski B-11 ve B-20: belirsiz bölgede sahip ve beraberlik sıralaması) artık hükümle aynıdır ve listeden çıkarıldı.

**Arama ve mesajlaşma**

| No | Belirsizlik | Karar |
|---|---|---|
| B-1 | 7.5, `best_evidence_concept`'i "ziyaret edilen kavramlar içinde en yüksek kanıt" diye tanımlıyor. `T_tanı` ile budama yapıldığında `NO_MATCH` sorgularında bu değer yola bağlı oluyor ve tam aramanınkiyle aynı olmak zorunda değil | Kesin rejim karşılaştırması: tam arama bir kavramı tanıyorsa bütün sonuç alanları aynı olmalı; tam arama `NO_MATCH` diyorsa NRA da `NO_MATCH` demeli. Ek olarak `T_tanı = −∞` ile **her sorguda** b'nin aynı olduğu sınanır |
| B-2 | "Düğüm başına üç mesaj": açılacak çocuğu olmayan düğüme de `EXPAND` gidiyor mu? | `EXPAND` yalnızca açılacak en az bir çocuğu olan ebeveyne gider. Üç mesaj üst sınır olarak okundu |
| B-3 | `ALREADY_VISITED` "gönderene, geldiği bağlantıdan" döner (6.3); toplayıcının düzeyi kapatabilmesi için bu yanıtı da öğrenmesi gerekir | Mantıksal hedef toplayıcıdır. Atlama: gönderene 1, gönderenden toplayıcıya yürütme yolu boyunca röle (toplam = alıcının yürütme derinliği). Toplayıcı ziyaret edilmiş ya da planlanmış düğümü yeniden açmadığı için (`collector_dedup`) varsayılan ayarda hiç oluşmaz; INV-8 sınaması iki durumu da kapsar |
| B-4 | `EVALUATE` isteğinin yanıt tipi 6.3'te yok | `REPORT_EVAL` (kimlik, kanıt, ebeveynler, sayım) eklendi. İsteğin geldiği yolun tersinden aynı atlama sayısıyla döner ve maliyete sayılır |
| B-5 | Başlıkta yanıtı isteğe bağlayan ve atlamayı taşıyan alan yok | `sender_id`, `in_reply_to` ve `hops` eklendi |
| B-6 | TTL'nin sayımı | Sorgu `TTL` ile açılır; her `RECOGNIZE` bir azaltır; `ttl = 0` alan düğümün çocukları açılamaz. Yürütme derinliği = TTL₀ − ttl; `REPORT` atlaması bu derinliktir |
| B-7 | TTL ve bütçe yüzünden açılamayan dallar birlikte varsa hangi durum? | `PARTIAL_BUDGET` (bütçe artırarak yinelemek yardımcı olabilir) |
| B-8 | Yinelemenin biçimi (7.6) | Sorgu yeni `query_id` ile baştan yinelenir; bütçe ×2, `budget_max`'a kadar. `PARTIAL_TTL` yinelenmez. Bütün denemelerin maliyeti toplanır |
| B-9 | Bütçeye ne sayılır? | Hesap yapan düğüm ziyaretleri (`REPORT`). `EVALUATE` bütçeye sayılmaz ama `V_kavram`, mesaj ve atlama sayılarına girer |
| B-10 | Zarf yalnız genişlerken mi yayımlanır? | Herhangi bir değişiklikte yayımlanır (`envelope_shrink=True`); daralma da sınırları sıkı tutar. Her `PROTOTYPE_UPDATE` bir mesaj ve bir atlamadır |
| B-11 | "`EVALUATE` ve `CONFIRM` anlamsal bağlantılar üzerinden taşınır": toplayıcı anlamsal grafa nereden girer? | Toplayıcıdan aramanın en iyi adayına (b) yürütme yolu, oradan anlamsal ebeveyn bağlantılarıyla hedefe. Atlama = derinlik(b) + anlamsal uzaklık(b, hedef). Her mesaj kendi yolunu sayar (birleştirme yok) |
| B-12 | `EVALUATE` ile değerlendirilen ata, ziyaret edilen en iyi adaydan yüksek kanıtlıysa | Değerlendirilen atalar da ziyaret sayılır ve b bunların içinden de seçilebilir. Kesin rejimde fark etmez: E_b ≥ T iken b'nin hiçbir atası budanamaz, hepsi aramada ziyaret edilir ve `EVALUATE` sayısı 0'dır |

**Öğrenme**

| No | Belirsizlik | Karar |
|---|---|---|
| B-13 | Açılamayan dalın ortak atası nasıl bilinir? | Dalın yürütme zincirindeki en yakın ziyaret edilmiş kavram ("çapa") ve onun ataları. Çapa yoksa ortak ata yoktur, sahip yoktur (ENTRY'nin çözülmemiş deposu) |
| B-14 | Özelleşme sayacındaki "referans" | `p_0`: başarı ⇔ E_{A∖B}(x) > 0; A∖B modeli A'nın doğum önseli + (aggregate(A) − aggregate(B)) |
| B-15 | ENTRY düzeyindeki adayın "güncelleme kümesi" | Her karşılaşma (ENTRY ve BACKGROUND her karşılaşmayı görür); `p_A := p_0`, `p_kalan := BACKGROUND − küme` |
| B-16 | π'nin başlangıcı | π = c_aday / (c_aday + c_kalan); c_aday küme büyüklüğüyle, c_kalan ev sahibi sayımı − küme ile başlar; sert atamayla artar |
| B-17 | Etkinleşmede "adayın karşılaşmaları" | Adayı oluşturan küme üyelerinin sahipliği taşınır. Deneme karşılaşmaları taşınmaz: aynı ev sahibindeki iki aday aynı karşılaşmayı sahiplenip çift taşımaya yol açabilirdi |
| B-18 | Emekli adayın karşılaşmalarının "havuza dönmesi" | Üyelerin ayrılmışlığı kalkar. Rezervuardan düşmüş olanlar yeniden eklenmez (`seen` sayımını bozmamak için) |
| B-19 | `NO_MATCH` karşılaşmaları sonradan tanınırsa | Havuz tazelemede havuzdan düşer; bir kavrama sahiplik verilmez. Çözülmemiş kayıtlar ise denetim aramasıyla çözülürse sahiplik taşınır (8.2) |
| B-20 | Tipik kanıt | Güçlü bölgede sahibin kanıtlarının koşan ortalaması |
| B-21 | Çağrışım bağlantısının deneme sayacının başlangıcı | Bağlantı ilk birlikte görülmede açılır; deneme = A'nın o ana kadarki sahne sayısı (P(B\|A) = n_AB / n_A olsun diye) |
| B-22 | ENTRY'ye yazılan olaylar | ENTRY'nin de sınırlı bir olay deposu var; öncelik −S_best |
| B-23 | Sahiplik sonradan taşınırsa (etkinleşme, çözülme) sahne sayaçları da taşınır mı? | Taşınmaz. `scene_count` ve `aggregate_scene_count` sahne kapanışındaki sahipliğe göre sayılır (8.3) |
| B-24 | Yapısal değişiklikten sonra `aggregate_scene_count` | Kavram başına sabit bellekle tam sahne kümesi tutulamaz. Birleştirme ve terfiden sonra değer sahiplerin KMV özetlerinden yeniden türetilir; özet kesildiyse düğüm "yaklaşık" işaretlenir ve bu `SUBTREE` yanıtına yansır |

**Pekiştirme**

| No | Belirsizlik | Karar |
|---|---|---|
| B-25 | Birleştirme deneme süresi ve karar anı | Görünüm kanalında N ≥ `n_min` ve bağlam kanalında N ≥ 10 olunca, iki kazanç da eşiğinin altındaysa birleştirilir; `trial_window`'da bitmezse sonlanır ve bekleme süresi başlar. Aynı anda en çok 4 çift sınanır (`merge_quota`, Impl) |
| B-26 | Birleşik modelin önseli | Kalacak kimliğin doğum önseli |
| B-27 | İki kavramın ortak torununa atanan karşılaşma | Birleştirme sınamasında kullanılmaz (iki modelde de "kendi" verisi olur) |
| B-28 | Birleşmede çağrışım sayaçları | n_birleşik = n_A + n_B − n_AB (kesin). Komşu sayımları n_Aj + n_Bj olarak alınır ve n_birleşik ile kırpılır; üçlü örtüşme bilinmediği için üst sınırdır (yaklaşım) |
| B-29 | Terfi edilebilecek `INDEX` | Yalnızca bütün kayıtları kavram olan `INDEX`'ler; üye kümesi değişirse sınama düşer |
| B-30 | Terfide üyelerin anlamsal ebeveyni | P→j bağlantısı P→C→j olur; yeni bağlantıların sayaçları geçen sınamalarla başlar (9.5) |
| B-31 | p_{−j} ve p_ref,j güncellenir mi? | İkisi de öneri anındaki verilerden kurulur ve eş koşulla j'nin yeni karşılaşmalarıyla sıralı güncellenir |
| B-32 | Kısayolun "kullanımı" | Kısayol kaydı ilk düzeyde budanmadan açıldıysa kullanılmış sayılır; başarı ⇔ b ∈ T_X |

**Hatırlama**

| No | Belirsizlik | Karar |
|---|---|---|
| B-33 | `SUBTREE` modunda aday B'ler | A'nın alt ağındaki sahiplerin çağrışım komşuları ve onların ataları; A'nın ataları, torunları ve kendisi hariç |
| B-34 | Lift formülünde d hücresi negatif çıkarsa | Tutarlı sayımlarda olamaz. Kestirimli n_AB ile olursa 0'a kırpılır; SE'nin karekök içi negatifse 0'a kırpılır ve yanıtta `se_clipped` işaretlenir |

**Model ve veri**

| No | Belirsizlik | Karar |
|---|---|---|
| B-35 | `BACKGROUND`'un kendi önseli | Zayıf NIG(μ0 = 0, λ0 = 1, a0 = 1, b0 = 1) ve Beta(1, 1) (normalize özellikler varsayımı) |
| B-36 | Bir dağılımın "κ sözde-sayaç ağırlığıyla" önsele çevrilmesi | μ0 = konum, λ0 = κ, a0 = κ/2, b0 = κ·ölçek²/2; ikili: Beta(κq, κ(1−q)). Önselin kendi öngörüsü: ν = κ, ölçek² × (κ+1)/κ |
| B-37 | Önselin kapsamadığı boyut | Kod yolu var (arka planın κ ağırlıklı kopyası kullanılır). Simülasyon tek şema sürümüyle çalıştığı için hiç tetiklenmez; şema sürümleri arası dönüştürme uygulanmadı |
| B-38 | `observation_id` benzersizliği | `System` tekrar eden kimliği reddeder (sessiz bozulma yerine) |
| B-39 | INV-13'teki "kavram dizini" | Çağrışım ve özelleşme bağlantıları yerel bağlantı sayıldı (11.1). Sınırlı olması gerekenler: yönlendirme tabloları, ENTRY'nin kısayol, rakip ve sonuç sayaçları, depolar, sahne özetleri. Düğümler birbirine yalnızca kimlikle başvurur; bu yapısal olarak denetlenir |
| B-40 | INV-12 denetiminin kapsamı | Sınamalarda "full": INV-1..5, 7 ve 14 (INV-7 sahiplik kaydından yeniden hesaplanır). Öğrenme deneylerinde "cheap": INV-7 torun toplamıyla ve 2 rastgele INV-5 gözlemiyle. Kurulmuş graf düzeneğinde kapalı. INV-6 sorgu düzeyindedir: motor sorgu sırasında sürüm değişirse hata verir |

---

## 7. Değişmezlerin ve 0.1.0 hükümlerinin sınanması

`python -m pytest tests -q` → **95 sınama, hepsi geçiyor**. On beş değişmezin her biri `tests/test_invariants.py` içinde ayrı bir sınamadır. Sınanan sistemler üç türdür: tam denetimle öğrenilmiş küçük bir sistem (her yapısal değişiklik INV-1..7 doğrulanarak yayımlanmış), %10 ek ebeveynli 300 kavramlık kurulmuş bir DAG ve gerektiğinde bunların kopyaları. Çoğu sınama ayrıca bilerek bozulmuş bir durumla negatif kontrol yapar.

| Değişmez | Sınama | Ne sınanıyor |
|---|---|---|
| INV-1 | `test_inv1_ids_once_meaningless_never_reused` | Kimlik günlüğü taraması (tekillik, ardışıklık, biçim); emekli kimlikler grafta yok; zorla birleştirmeden sonra `MERGED_INTO` çözümlenir ve yeni kimlik eskisini kullanmaz |
| INV-2 | `test_inv2_recognition_graph_acyclic` | Dizin ve özelleşme graflarında döngü araması; eklenen döngü yakalanır (negatif kontrol) |
| INV-3 | `test_inv3_every_active_concept_reachable` | Kısayollar hariç ENTRY'den erişilebilirlik; kaydı silinen kavram yakalanır |
| INV-4 | `test_inv4_table_capacity_respected` | Kapasite 5 ile 400 kavramlık dallı graf (> 10 INDEX): bütün tablo boyları |
| INV-5 | `test_inv5_upper_bound_safe_property` | Zarf kopyalarının güncelliği ve parametre kapsaması; 80 rastgele/dünya gözlemiyle her tutucu kaydı için U ≥ max E |
| INV-6 | `test_inv6_evidence_path_independent_single_snapshot` | Kesin, bütçeli ve tam aramada aynı kavramın kanıtı bit düzeyinde aynı; kısayollu ve kısayolsuz yollarda aynı; sorgu sırasında sürüm değişirse motor reddeder |
| INV-7 | `test_inv7_single_assignment_single_count`, `test_inv7_multi_parent_single_count`, `test_single_count_root_ab_common_child` | `exclusive`/`aggregate` sahiplik kaydından yeniden hesaplanıp tam sayı eşitliğiyle karşılaştırılır; birleştirmeden sonra ve çok ebeveynli DAG'da da. 8.2 örneği (ROOT → A, B → ortak C): C'ye ait tek karşılaşma ROOT'ta 1 sayılır, 2 değil |
| INV-8 | `test_inv8_every_request_answered_and_terminates[True/False]` | Her `RECOGNIZE`/`EVALUATE` için tam bir yanıt (kimlik eşleştirmesi); tekilleştirme kapalıyken `ALREADY_VISITED` de görülür; sorgu sonlanır |
| INV-9 | `test_inv9_exact_regime_pruning_safe` | Kesin rejimde budanan her dalın alt ağındaki en yüksek kanıt < max(T, E_b − s_min); `NO_MATCH` yalnızca tam aramanın maksimumu T'nin altındayken |
| INV-10 | `test_inv10_candidates_do_not_affect_answers` | Adaylı ve adaysız kopyalar 150 karşılaşma boyunca aynı cevap, aynı bölge, aynı sahip ve aynı sayaçları üretir; kazanç yalnızca adaydan sonraki karşılaşmalarda, üyeler hariç |
| INV-11 | `test_inv11_replay_does_not_increment` | Geçmiş karşılaşmaların yeniden aranması bütün sayaç ve istatistikleri değiştirmez; denetim araması yalnızca sahiplik taşır |
| INV-12 | `test_inv12_structural_change_atomic_and_verified`, `test_index_promotion_passes_full_verification` | Öğrenme boyunca hiçbir yayın reddedilmedi; kayıtsız sayım ekleyen bozuk değişiklik reddedilir ve durum ile sürüm değişmez; `INDEX` terfisi tam denetimden geçer |
| INV-13 | `test_inv13_no_central_index_bounded_local_state` | Düğümler birbirine nesneyle değil kimlikle başvurur; tablolar, ENTRY sayaçları ve sahne özetleri sınırlı; sorgu durumu düğümlerde kalmaz |
| INV-14 | `test_inv14_index_never_answer_not_specialization` | Hiçbir sonuç alanında INDEX yok (kesin ve bütçeli); INDEX hiçbir kavramın anlamsal ebeveyni değil |
| INV-15 | `test_inv15_every_stored_number_has_event_and_reader` | Düğümlerdeki her sayaç alanı (`exclusive_stats`, `aggregate_stats`, `scene_count`, `aggregate_scene_count`, …) `COUNTER_REGISTRY`'de sayılan olay ve okuyan kuralla kayıtlı |

0.1.0'a özgü ek sınamalar (`tests/test_v010.py`):

- **`M` birden çok elemanlıyken kanonik sahip** (elle verilmiş kanıtlarla, T_tanı = 6, δ_iniş = 1):
  - `test_multi_M_a_reported_and_owner`: ROOT → A, B → ortak C; best = C, M = {A, B}, reported = B, alternatif A, sahip C.
  - `test_multi_M_b_tie_on_evidence_more_confirmed_wins`: eşit kanıtta onaylanmış karşılaşması çok olan raporlanır.
  - `test_multi_M_c_tie_on_evidence_and_count_smaller_numeric_id`: kanıt ve sayım eşitse sayısal kimliği küçük olan (CONCEPT_2, CONCEPT_10'dan önce).
  - `test_multi_M_d_owner_is_most_general_qualified_below_all_M`: C'nin altında D varken sahip C.
  - `test_multi_M_e_ancestor_below_threshold_not_reported`: eşiğin altındaki ata raporlanmaz.
- `test_online_learning_on_multi_parent_graph_keeps_single_count`: %25 ek ebeveynli kurulmuş grafta `observe` ile 500 karşılaşma öğretilir (çevrimiçi `learn` yolu, tam yapısal denetim); karşılaşmaların bir kısmı çok ebeveynli zincirlerden sayılır; sonunda INV-7 sahiplik kaydından tam olarak doğrulanır.
- `test_merged_hops_second_count`: tam birleştirmeli `REPORT` atlaması yürütme yollarından bağımsız hesaplanan kenar birleşimine eşit ve birleştirmesiz sayımı aşmıyor.

- `canonical_owner` çıktısı ve sahip kuralı.
- Mesaj ve atlama sayılarının ayrı tutulması: `RECOGNIZE` 1 atlama; `REPORT` atlamaları yürütme derinliklerinin toplamına eşit; bütçeli DAG'da `EVALUATE` ve `REPORT_EVAL` atlamaları anlamsal yolu izler; `CONFIRM` ve `PROTOTYPE_UPDATE` atlamaları.
- Sahne sayaçları ve `SUBTREE` tekilleştirmesi: aynı sahnedeki iki kardeş sahip ebeveynin `aggregate_scene_count`'unu 1 artırır; `SUBTREE` modunda n_AB = 1 iken çift sayaçlarının düz toplamı 2 olurdu.
- Modların üyelik tutarlılığı ve ata-torun çiftinin dışlanması.
- Olaylarda model sürümü ve birleşmede eski kimliğin ilk olaylarına erişim.

Arama çekirdeği deney kolu (`tests/test_search_arm.py`):

- `test_functional_bound_safe_random_parameters`: özellik sınaması; 200 rastgele Student-t kümesi ve ızgarası, 50 gözlem (ızgara dışı dahil). Bölmeli üst zarf her zaman en yüksek log yoğunluğun üstünde.
- `test_functional_bound_safe_on_graph`: %10 ek ebeveynli kurulmuş DAG'da her tablo kaydı için U ≥ max E (INV-5'in fonksiyonel zarf biçimi).
- `test_all_arms_exact_on_multi_parent_graph`: altı kolda her sorguda tam aramayla eşdeğerlik.
- `test_box_level_arm_matches_production_counts`: `box` + `level` kolu üretimle aynı ziyaret, mesaj ve atlama sayıları.
- `test_best_first_requests_answered_and_terminates[…]`: kesin ve üç bütçede istek–yanıt eşleşmesi, sonlanma, bütçe sınırı; katı türde tur = ziyaret.
- `test_dive_then_level_exact_no_revisit_and_answered[box/functional]`: hibrit sırada kesinlik, dalış düğümlerinin yeniden ziyaret edilmemesi, istek–yanıt eşleşmesi ve bütçe sınırı.

Zarfın öğrenme sırasında güncellenmesi, ayrı deney kolu (`tests/test_envelope_dyn.py`; dünyalar birim sınama tohumlarında):

- `test_published_envelope_above_true_every_version[P1/P2/P3 × full/delta]`: %10 ek ebeveynli kurulmuş DAG'da 260 karşılaşma; **her sürümde** (her hızlı öğrenme adımı ve her daralma adımı) her tutucudaki yayımlanmış kopya gerçek zarfın girdi girdi üstünde. Tembel politikalarda bayat sürümlerin gerçekten oluştuğu, P1'de yayımlananın her sürümde gerçek zarfa eşit olduğu ve iki yük türünün aynı tabloyu verdiği de denetlenir.
- `test_refresh_restores_margin_band_and_height_bound`: daralma adımından sonra her düğümde yayımlanan − hesaplanan ≤ 2δ ve yayımlanan − gerçek ≤ 2δ·(yükseklik + 1).
- `test_p1_equals_static_functional_envelope_at_creation`: kuruluş anında P1 tabloları 9.2.1'deki durağan fonksiyonel zarfla aynı; aynı aramalar aynı sayaçları verir.
- `test_safety_after_promotion`: `INDEX` terfisinden (tam değişmez denetimiyle yayımlanan yapısal işlem) sonra bölme koşulu, INV-5 sondaları ve her politikada iki arama sırasıyla kesinlik; ardından hızlı öğrenme sürerken güvenlik.
- `test_safety_after_births_index_splits_and_merge`: doğumlar (kök ve çocuk), `INDEX` kurulması, `INDEX` bölünmesi ve birleşme; her yapısal işlemden sonra bölme koşulu, sonunda sondalar ve kesinlik.
- `test_learned_run_safe_at_every_version_and_exact_at_checkpoints`: sıfırdan öğrenme (S2'nin küçüğü); bölme koşulu her sürümde, denetim noktalarında kesinlik, öğrenme kararının iki kolda aynılığı.
- `test_constructed_run_exact_at_checkpoints_and_counts_match_production`: S1'in küçüğü; kesinlik, öğrenme kararının aynılığı, fark modeliyle sayılan `PROTOTYPE_UPDATE` = üretimin kendi sayacı.
- `test_shadow_does_not_change_production[S1/S2]`: aynı akış gölgesiz ve gölgeli (ölçüm aramaları ve denetimler dahil) koşulur; her karşılaşmanın cevabı, sorgu sayaçları, öğrenme sonucu, bütün istatistikler, maliyet sayaçları, yapısal karar günlüğü, kimlik sayaçları, tablolar ve kutu zarfları aynı.
- `test_byte_model_sizes`, `test_metered_box_level_equals_production_and_independent_recount`: yük modelinin boyutları; bayt sayan motorun `box` + `level` kolu üretimle aynı sayaçları verir ve baytları yürütme yolundan bağımsız yeniden sayımla aynıdır.
- `test_choose_policy_follows_preregistered_rule`, `test_verdict_requires_hops_link_bytes_and_message_bytes`: önceden yazılan seçim kuralı ve "geçti" tanımı yapay satırlarla.
- `test_experiment_refuses_reserved_seeds`: geliştirme aşaması sınama tohumunda, sınama aşaması başka tohumda, birim sınaması ayrılmış tohumda koşulamaz.

Ayrı deney kolu (`tests/test_lift_bounds.py`):

- `test_cp_matches_scipy_exact[…]`: CP alt ve üst sınırları `scipy.stats.binomtest(...).proportion_ci(method="exact")` ile 9 durumda aynı (k = 0 ve k = n dahil).
- `test_cp_lift_is_ratio_of_one_sided_bounds`
- `test_boot_reproducible_with_seed_and_edges`: aynı tohum aynı LCB'yi verir; farklı tohum farklı; n_AB = 0 ise 0.
- `test_cur_is_the_frozen_formula`
- `test_refuses_test_worlds`: tohum ≥ 2000 reddedilir.
- `test_same_setup_as_coverage_experiment`: CUR'un "sistem" kapsaması `nra.coverage` ile birebir aynı.

Diğer sınamalar:

- `test_exact_equivalence.py`: kesin rejim eşdeğerliği ve paylaşılan durumda sorgu kimliği regresyonu.
- `test_reproducibility.py`: tohumla yeniden üretim.
- `test_components.py`: Student-t ve Beta-Bernoulli öngörüsünün scipy ile karşılaştırılması; bilinmeyen ≠ 0; doğum önseli; zarf sınırının rastgele parametrelerle güvenliği; 11.2 lift formülü (eski 1/N' biçiminde karekök içinin negatif çıktığı durum dahil); 11.3 eleme politikası; üç bölgeli kural; yapılandırma noktası.

---

## 8. Kesin rejim eşdeğerliği

Kesin rejimde (bütçe sınırsız, TTL 64) her sorgu tam aramayla karşılaştırıldı. Tam arama aynı prototipleri, aynı kanıt formülünü ve aynı sonuç seçimini kullanır; tek farkı bütün grafı aramasıdır. Karşılaştırılan alanlar: `best_evidence_concept`, `reported_concept`, `reported_alternatives`, `rivals`, `status` ve `canonical_owner`.

| Graf | Kavram | Tohum × sorgu | Eşdeğer | Tanınan sorguda b aynı |
|---|---|---|---|---|
| Kurulmuş (%5 ek ebeveynli DAG) | 100 | 5 × 300 | 1500 / 1500 | hepsi |
| Kurulmuş | 1.000 | 5 × 300 | 1500 / 1500 | hepsi |
| Kurulmuş | 10.000 | 5 × 300 | 1500 / 1500 | hepsi |
| Öğrenilmiş, 100 kategorili dünya | 79–92 | 5 × 200 | 1000 / 1000 | hepsi |
| Öğrenilmiş, 1.000 kategorili dünya | 89–145 | 3 × 200 | 600 / 600 | hepsi |
| **Toplam** | | | **6100 / 6100** | **5147 / 5147** |

Sorguların ~%10'u kategori dışı gürültüdür. Tam aramanın `NO_MATCH` dediği sorgularda NRA da `NO_MATCH` dedi. Bu sorgularda b'nin tanımı yola bağlıdır (B-1). Bunun için ayrıca `T_tanı = −∞` ile **her sorguda** (gürültü %30) b ve bütün sonuç alanlarının aynı olduğu sınandı: `test_exact_best_equal_every_query_without_threshold`, 100 ve 1.000 kavram.

---

## 9. Ölçümler (Bölüm 15.2)

Tam tablolar: `results/run_full/summary.md`. Aşağıdaki değerler tohumlar arası ortalama ± standart sapmadır.

### 9.1 Ziyaret, mesaj ve atlama sayıları kavram sayısına göre (kesin rejim, kurulmuş graflar)

| N kavram | INDEX | V_kavram | V_dizin | V_toplam | V/N | mesaj | atlama (birleştirmesiz) | atlama (tam birleştirmeli) | tam arama V |
|---|---|---|---|---|---|---|---|---|---|
| 100 | 0 | 8,8 ± 2,9 | 0,0 | 8,8 ± 2,9 | 0,088 | 21,8 ± 7,7 | 33,9 ± 13,1 | 30,7 ± 11,4 | 100 |
| 1.000 | 6 ± 1 | 68,3 ± 7,9 | 4,1 ± 0,1 | 72,4 ± 7,9 | 0,072 | 186,7 ± 21,1 | 441,7 ± 62,7 | 302,3 ± 37,5 | 1.000 |
| 10.000 | 26 ± 6 | 622,2 ± 22,6 | 20,0 ± 1,9 | 642,1 ± 23,0 | 0,064 | 1680,3 ± 61,6 | 5819,6 ± 226,5 | 2916,2 ± 114,9 | 10.000 |

Mesaj türüne göre, sorgu başına mesaj / atlama (birleştirmesiz) / atlama (tam birleştirmeli):

| N | RECOGNIZE | REPORT | EXPAND | EVALUATE |
|---|---|---|---|---|
| 100 | 8,8 / 8,8 / 8,8 | 8,8 / 18,2 / 15,3 | 4,2 / 7,0 / 6,6 | 0 / 0 / 0 |
| 1.000 | 72,4 / 72,4 / 72,4 | 72,4 / 247,9 / 151,1 | 41,9 / 121,4 / 78,7 | 0 / 0 / 0 |
| 10.000 | 642,1 / 642,1 / 642,1 | 642,1 / 3340,8 / 1458,1 | 396,0 / 1836,7 / 816,0 | 0 / 0 / 0 |

**Büyüme üssü** (5 tohum, 100–10.000):

| Ölçü | α |
|---|---|
| V_toplam | 0,942 ± 0,070 |
| V_kavram | 0,935 ± 0,070 |
| Mesaj | 0,954 ± 0,074 |
| Atlama (birleştirmesiz, dondurulmuş varsayılan) | **1,129 ± 0,077** |
| Atlama (tam birleştirmeli, ikinci ölçü) | **1,001 ± 0,077** |

- Ziyarette ardışık ölçekler arası yerel eğim 0,917 (100→1.000) ve 0,948 (1.000→10.000). α < 1 yalnızca sınanan aralık için geçerlidir. Eğim büyüdükçe 1'e yaklaşıyor; ziyaret ve mesaj için sonuç "zayıf biçimde doğrusal altı" olarak okunmalı.
- **Atlama ziyaretten hızlı büyüyor.** `REPORT` ve `EXPAND` derinleşen yürütme yolları boyunca röleyle taşınıyor: ortalama `REPORT` yolu 2,1 atlamadan (100) 5,2 atlamaya (10.000) uzuyor.
  - Birleştirmesiz sayımda (dondurulmuş varsayılan) atlama doğrusalın üstünde büyüyor: α = 1,13; 10.000 kavramda sorgu başına ~5.800 atlama, tam aramanın 10.000 kavram ziyaretinin yarısından fazlası.
  - Aynı düzeyde aynı kenardan geçen röleler tam birleştirilirse (Bölüm 17 seçeneği; yalnızca sayım, cevap ve ziyaretler aynı) atlama yaklaşık doğrusal: α = 1,00; 10.000 kavramda ~2.900.
  - İki durumda da atlama ziyaretten (α = 0,94) hızlı büyüyor. Bu, 16.2'deki "koordinasyon maliyeti" sınırının (kontrol mesajlarıyla yönlendirme kazancının kaybedilebilmesi) ölçekte görünmesidir.
- Kesin rejimde `EVALUATE` hiç gerekmedi: E_b ≥ T iken b'nin bütün ataları aramada zaten ziyaret ediliyor (B-12). `ALREADY_VISITED` toplayıcı tekilleştirmesi yüzünden 0.

### 9.2 Tanı: maliyetin kaynağı protokol mü, zarf mı?

Aynı düzey düzey protokol ve aynı budama kuralı, zarf sınırı yerine alt ağdaki **gerçek** en yüksek kanıtla çalıştırıldı (`harness.oracle_bound_visits`, `results/oracle/`, 3 tohum × 150 sorgu):

| N kavram | NRA V_toplam | Kahin sınırla V | Oran |
|---|---|---|---|
| 100 | 8,8 | 3,5 | 2,5× |
| 1.000 | 74,4 | 7,3 | 10,2× |
| 10.000 | 642,6 | 15,3 | 42,1× |

Kahin sınırla büyüme üssü α ≈ 0,32. Protokol (sorgu geneli `S_best`, `s_min` payı, düzey düzey açma) güçlü biçimde doğrusal altı ölçeklenebiliyor. Doğrusala yakın büyümenin kaynağı, boyut boyut kutu biçimindeki zarfın gevşekliği. Hiyerarşik dünyada çocuklar ebeveyn bölgesinin içinde ve daha dar. Bu yüzden bir alt ağın kutusu x'i neredeyse her zaman içeriyor (d = 0) ve sınır alt ağdaki en dar ölçeği ve en büyük ν'yi bağımsız olarak seçiyor; bu da budamayı zayıflatıyor. Bu, "gevşek ama güvenli" sınırın bilinen bedelidir (7.2, 16.2 "yüksek boyut").

#### 9.2.1 Arama çekirdeği: daha sıkı zarf ve en iyi dal önce (ayrı deney kolu)

Kullanıcının onayıyla açılan ayrı deney kolu (`nra/search_arm.py`, `nra/search_arm_exp.py`, `results/search_arm/`). Üretim yolu (`recognize`, `Config` varsayılanları, `nra/envelope.py`) değişmedi. Kapsam yalnızca kurulmuş, durağan graflar.

**Donmuş seçimler** (yalnızca geliştirme tohumları 1000–1003, 100/1.000/10.000 kavram; sınama tohumlarından önce yazıldı; `results/search_arm/frozen_choices.json`, 15 Kasım 2026 13:20):

- **Izgara bölme sayısı G = 128.** Önceden yazılan ölçüt: functional + level, kesin rejim, 10.000 kavramda geliştirme ortalaması V_toplam bir sonraki G'ye geçince %5'ten fazla düşmüyorsa o G seçilir. Ölçüt 8–128 aralığında hiç tetiklenmedi; kural gereği en büyük aday seçildi. Geliştirme ortalaması V_toplam (10.000 kavram):

  | G | 8 | 16 | 32 | 64 | 128 | (kutu) |
  |---|---|---|---|---|---|---|
  | V_toplam | 694 | 509 | 409 | 355 | 325 | 632 |

  Kaba ızgarada (G = 8) fonksiyonel zarf kutudan da gevşek. Bellek: kayıt başına 8.448 bayt (G = 128), kutuda 512 bayt.
- **Toplu tür boyutu b = 8** (= `index_capacity`). Ölçüt: iki zarfta da 10.000 kavramda V_toplam, katı sıranın (b = 1) en çok %10 üstünde kalan en büyük b ∈ {2, 4, 8}. Geliştirme ortalaması V_toplam: kutu 399 (bütün b), fonksiyonel 130,1 / 130,1 / 130,5 / 134,3 (b = 1/2/4/8).
- Izgara aralığı: boyut başına arka plan konumu ± 4·ölçek, iki açık uç bölmesi. Sabit tutuldu; ayarlanmadı.
- Geliştirme koşularında bütün kollar her sorguda tam aramayla eşdeğerdi.

**Kollar.**
- Zarf: `box` (üretimdeki kutu) ya da `functional` (kayıt başına, sürekli boyut başına parçalı sabit üst zarf; bölme içi en yüksek Student-t değeri; iki açık uç bölmesi; ikili boyutlar q aralığı; kayan nokta payı korunur).
- Sıra: `level` (7.3), `best_first` ya da `dive_then_level`.
  - `best_first`'ün iki türü var: katı (tur başına bir dal) ve toplu (tur başına en çok 8 dal).
  - `dive_then_level`, kullanıcının hibrit kullanım sorusu üzerine eklendi: önce ENTRY'den üst sınırı en yüksek çocuklar boyunca tek yol dalış, sonra S_best dalıştan gelen değerle başlayan 7.3 düzey düzey tarama. Dalışta ziyaret edilen düğümler yeniden ziyaret edilmez; çocukları taramada değerlendirilir. Ayarlanacak parametresi yoktur; donmuş G = 128 ile ölçüldü.
- Taşıma ve sayım kuralları üretimle aynı.
- `best_first` ve `dive_then_level` şartnamede (7.3) değildir; burada yalnızca ölçülür. Kalıcı olması 0.2'de kullanıcı onayı gerektirir. Zarf gösterimi ise Bölüm 17'ye göre uygulama seçimidir.

**Sınama sonuçları — YENİ tohumlar 3000–3004** (kurulmuş graflar, %5 ek ebeveyn; tohum başına 300 sorgu; `results/search_arm/test_summary.md`):

- **Kesinlik:** altı kolun hepsinde her sorguda `comparable()` alanları tam aramayla aynı (100, 1.000, 10.000 kavram).
- **Doğruluk denetimi:** `box` + `level` kolu üretimdeki `recognize` ile sorgu sorgu aynı; ziyaret, mesaj, atlama ve sonuç alanlarında 0 fark.

10.000 kavram, kesin rejim (tohum ortalaması ± ss):

| kol | V_kavram | V_dizin | V_toplam | mesaj | atlama | tur | yerel hesap |
|---|---|---|---|---|---|---|---|
| box + level (üretim) | 619,6 | 20,2 | 639,8 ± 29,9 | 1678,9 | 5799,5 | 8,1 | 230.990 |
| box + best_first (katı) | 385,6 | 19,5 | 405,1 ± 20,1 | 1211,8 | 4036,9 | 405,1 | 148.594 |
| box + best_first (toplu 8) | 385,6 | 19,5 | 405,1 ± 20,1 | 1198,2 | 4014,2 | 51,8 | 148.594 |
| functional + level | 314,0 | 19,2 | 333,2 ± 18,2 | 866,7 | 2700,3 | 7,9 | 18.889 |
| functional + best_first (katı) | 113,2 | 17,3 | 130,6 ± 9,5 | 388,1 | 1127,6 | 130,6 | 7.567 |
| functional + best_first (toplu 8) | 117,1 | 17,9 | 135,0 ± 9,6 | 389,7 | 1139,4 | 18,1 | 7.825 |
| box + dive_then_level | – | – | 634,6 ± 28,9 | 1671,1 | 5811,8 | 18,3 (dalış 10,2) | 229.122 |
| functional + dive_then_level | – | – | 248,8 ± 21,9 | 652,4 | 2029,7 | 16,5 (dalış 9,0) | 14.167 |

Kesin rejimde `EVALUATE` hiçbir kolda gerekmedi. Yerel hesap: kutuda kayıt başına Dc × 12 parça + Db, fonksiyonelde Dc bölme okuması + Db.

Büyüme üssü (tohum başına uydurma, 100–10.000):

| kol | α(V_toplam) | α(mesaj) | α(atlama) | α(tur) |
|---|---|---|---|---|
| box + level | 0,939 ± 0,036 | 0,957 ± 0,040 | 1,134 ± 0,055 | 0,198 ± 0,020 |
| box + best_first (katı) | 0,916 ± 0,043 | 0,943 ± 0,046 | 1,107 ± 0,068 | 0,916 ± 0,043 |
| box + best_first (toplu 8) | 0,840 ± 0,035 | 0,884 ± 0,040 | 1,054 ± 0,055 | 0,602 ± 0,019 |
| functional + level | 0,876 ± 0,049 | 0,887 ± 0,049 | 1,029 ± 0,061 | 0,201 ± 0,017 |
| functional + best_first (katı) | 0,741 ± 0,044 | 0,762 ± 0,046 | 0,888 ± 0,063 | 0,741 ± 0,044 |
| functional + best_first (toplu 8) | 0,680 ± 0,051 | 0,713 ± 0,052 | 0,841 ± 0,066 | 0,381 ± 0,024 |
| box + dive_then_level | 0,994 ± 0,046 | 0,999 ± 0,048 | 1,171 ± 0,066 | 0,279 ± 0,037 |
| functional + dive_then_level | 0,876 ± 0,044 | 0,873 ± 0,046 | 1,007 ± 0,066 | 0,305 ± 0,039 |

Toplu türün üssünün katı türden düşük çıkması küçük ölçekten geliyor: 100 kavramda toplu tür düzey düzey akışla aynı ziyareti yapıyor (8,6 ve 6,0), 10.000 kavramda iki tür neredeyse aynı (405 ve 135).

Bütçeli rejim (yinelemesiz; Recall@1 tam aramaya göre; %95'e ulaşan en küçük bütçe, tohum başına):

| kol | 1.000 kavram: en küçük bütçe (o bütçede ort. V) | 10.000 kavram: en küçük bütçe (o bütçede ort. V) |
|---|---|---|
| box + level | 128 (72; kesin aramayla aynı) | 1.024 (634; kesin aramayla aynı) |
| box + best_first (katı) | 64 (42) | 512–1.024 (355 / 378) |
| box + best_first (toplu 8) | 64 (47) | 512–1.024 (355 / 378) |
| functional + level | 64 (42) | 512 (330) |
| functional + best_first (katı) | 32 (16) | 128; bir tohumda 256 (82; Recall@1 0,961) |
| functional + best_first (toplu 8) | 64 (34) | 128; bir tohumda 256 (87) |
| box + dive_then_level | 128 (63; kesin aramayla aynı) | 1.024 (629; kesin aramayla aynı) |
| functional + dive_then_level | 64 (23) | 512 (238; kesin aramayla aynı) |

Zarf belleği: kayıt başına 512 bayt (kutu) ve 8.448 bayt (fonksiyonel, G = 128), yani 16,5 kat. 10.000 kavramda ~10.500 tablo kaydıyla toplam ~5,4 MB'a karşı ~89 MB.

**Görülmüş tohumlar (2000–2004; yalnızca eski tablolarla karşılaştırma için).** Aynı donmuş seçimlerle (`results/search_arm/seen_summary.md`):

- `box` + `level`: eski tablolarla (9.1) birebir aynı. Ziyaret 8,8 / 72,4 / 642,1; atlama 33,9 / 441,7 / 5.819,6.
- 10.000 kavramda karşılaştırma:

| kol | V_toplam (görülmüş tohumlar) | başlatan oturumun benzetimi (aynı tohumların bir kısmı) |
|---|---|---|
| box + best_first (katı) | 400,9 | 400 |
| functional + level | 328,9 | boyut başına en sıkı zarf: 294 |
| functional + best_first (katı) | 126,5 | boyut başına en sıkı zarf: 98 |
| box + dive_then_level | 633,9 | 632 |
| functional + dive_then_level | 237,7 | boyut başına en sıkı zarf: 189 |

G = 128'li fonksiyonel zarf, kutu ile boyut başına olabilecek en sıkı zarf arasında kalıyor. Büyüme üsleri yeni tohumlardakilerle uyumlu: functional + best_first α = 0,72 (katı) ve 0,66 (toplu).

**Okuma** (kazanan ilan edilmiyor; yalnızca ölçümler):

- **Zarf.** Daha sıkı zarf, kesinliği bozmadan ziyareti 10.000 kavramda 640'tan 333'e indiriyor (düzey düzey). Ziyaret büyüme üssü 0,94'ten 0,88'e düşüyor. Bedel kayıt başına 16,5 kat bellek; yerel hesap ise 12 kat azalıyor (ν parçaları yok).
- **Sıra.** En iyi dal önce, iki zarfta da ziyareti azaltıyor. En büyük etki sıkı zarfla birlikte: 10.000 kavramda 131 ziyaret (üretimin %20'si), α = 0,74. Kahin sınırla aynı protokolün 15 ziyareti (9.2) hâlâ uzakta.
- **Hibrit sıra (`dive_then_level`).** Tablonun üçüncü sırası.
  - Fonksiyonel zarfla düzey düzey akışa göre ziyareti 10.000 kavramda 333'ten 249'a indiriyor (%25). Tur sayısını yalnızca 8'den 16,5'e çıkarıyor; bunun 9'u dalış.
  - Büyüme üssü düzey düzeyle aynı (0,88): kazanç sabit bir çarpan, ölçekleme davranışını değiştirmiyor.
  - Kutu zarfıyla kazanç yok (640'a karşı 635). Gevşek sınırla dalış en iyi adaya inemiyor, dalıştan gelen S_best taramada az budama yapıyor.
  - Bütçeli rejimde %95 ancak kesin aramaya yakın bütçede (512, 238 ziyaret) sağlanıyor. Tarama düzey düzey olduğu için bütçe yine üst düzeylerin genişliğine harcanıyor.
- **Tur.** Katı sırada tur sayısı ziyaret sayısına eşit (10.000 kavramda 131'e karşı düzey düzeyde 8). Toplu tür (8 dal) 18 turla aynı ziyareti tutuyor; tur ve gecikme ile ziyaret arasındaki dengeyi bu belirliyor.
- **Koordinasyon maliyeti.** functional + best_first ilk kez atlama büyümesini de doğrusalın altına indiriyor (α = 0,84–0,89; birleştirmesiz sayım). Üretimde bu üs 1,13.
- **Bütçeli rejim.** Sıkı zarf + en iyi dal önce ile %95 Recall@1, 10.000 kavramda 128'lik bütçede ve ~82 ziyaretle sağlanıyor; kesin aramanın (131) altında. Bu, 9.3'teki "bütçeli rejim tasarruf sağlamıyor" bulgusunun yalnızca üretim kolu için geçerli olduğunu gösteriyor.
- **Bu bölümün kapsamı dışında.** Buradaki sonuçlar yalnızca kurulmuş, durağan graflar içindir. Zarfın öğrenme sırasında güncellenmesi (`PROTOTYPE_UPDATE` yükü, öğrenilmiş graflar, zarf belleği) sonradan ayrı ölçüldü: Bölüm 9.2.2.

#### 9.2.2 Fonksiyonel zarfın öğrenme sırasında güncellenmesi (ayrı deney kolu)

Kullanıcının onayıyla açılan ayrı deney kolu (`nra/envelope_dyn.py`, `nra/envelope_dyn_exp.py`, `results/envelope_dyn/`). Şartnameler ve üretim yolu (`recognize`, `learn`, `Config` varsayılanları, `nra/envelope.py`, `nra/indexing.py`) değişmedi; `Params` ve arama kolunun donmuş seçimleri (G = 128, b = 8) aynen kullanıldı.

Soru: 9.2.1'deki kazanç yalnızca durağan graflar içindi. Öğrenme sürerken her karşılaşma sahibin ve bütün atalarının dağılımını değiştirir ve zarflar yeniden yayımlanır; fonksiyonel kayıt kutu kaydının 16,5 katı. Güncelleme maliyeti aramada kazanılanı geri alıyor mu, ve güvenlik her sürümde korunuyor mu? Bu bölüm yalnızca ölçer; 14.12 hakkında karar vermez.

**Önceden yazılan tanımlar ve ölçüt.** Bu kısım hiçbir geliştirme ya da sınama koşusundan önce yazıldı (15 Kasım 2026, 15:40; son düzeltme 15:47, ilk geliştirme koşusu başlamadan) ve koşulardan sonra değiştirilmedi. Arada yalnızca kodun çalıştığını görmek için birim sınama tohumlarında (72xx–75xx) küçük duman koşuları yapıldı; geliştirme ve sınama tohumları kullanılmadı.

*Düzenler.*

- **S1 — kurulmuş graf, yapısal değişiklik kapalı, hızlı öğrenme açık.** 9.2.1'deki grafların aynısı (gerçek hiyerarşiden kurulmuş, %5 ek ebeveyn), 1.000 ve 10.000 kavram. Tek akış: 5.000 karşılaşma; her karşılaşma tanınır ve öğrenilir, sahneler kapanır. Karşılaşma başına güncelleme maliyetinin ölçekle nasıl değiştiğini verir.
- **S2 — sıfırdan öğrenilen graf, yapısal değişiklik açık.** 9.5'teki düzen: 100 kategori, 10.000 karşılaşma. Doğum, birleşme, terfi ve `INDEX` kurulması sırasında zarfın doğru kaldığını sınar.
- İki düzende de **üretim (kutu zarfı, düzey düzey) öğrenmeyi yürütür**; fonksiyonel zarf yanında gölge olarak tutulur ve aynı graf üzerinde ölçülür. Gölge üretim durumunu yalnızca okur.
- **Aynı graf denetimi.** Her karşılaşmada fonksiyonel kolun cevabı üretimin cevabıyla karşılaştırılır ve fonksiyonel kolun cevabından `learn`'in ilk adımı (bölge, kanonik sahip, güncelleme kümesi) yeniden türetilir. İkisi her karşılaşmada aynıysa kavramlar ve istatistikleri, 14.12 benimsenseydi oluşacak grafla aynıdır. Aramanın izlediği yola bağlı ikincil girdiler (kısayol kullanımı, tanınmayan karşılaşmada ziyaret edilenlerin en yüksek kanıtı) ayrıca sayılır; bunlar yalnızca `ENTRY`'nin kısayol sayaçlarını ve tanınmayan olayların önceliğini etkiler.

*Gölge zarf.*

- Kayıt: 9.2.1'deki fonksiyonel zarfın aynısı, tek vektör olarak: sürekli boyut başına 130 bölme değeri, ikili boyut başına iki log olasılık; 1.056 girdi, 8.448 bayt.
- Bir düğümün **gerçek zarfı**, alt ağındaki bütün kavramların kendi vektörlerinin girdi girdi en büyüğüdür. **Değişmez koşul:** her sürümde, her tutucudaki yayımlanmış kopya gerçek zarfın girdi girdi üstündedir.
- Dağıtık kural: her düğüm yalnızca kendi yoğunluğunu ve tablosundaki (çocuklarının yayımladığı) kopyaları görür. Yayın, tutucu başına bir `PROTOTYPE_UPDATE` mesajı ve bir atlamadır.
- Izgara, gölge kurulduğu anda arka plan öngörüsünden (konum ± 4·ölçek) bir kez kurulur ve sabit kalır. S1'de graf kurulduktan sonra; S2'de ilk pekiştirme adımının başında (50 karşılaşma sonra, henüz hiçbir düğüm yokken). S2'de ölçüm bu andan başlar.

*Güncelleme politikaları* (7.2: genişlemede yayım zorunlu, daralmada isteğe bağlı).

| Politika | Hızlı öğrenme adımında | Pekiştirme adımında (her 50 karşılaşmada) |
|---|---|---|
| P1 — hevesli | Hesaplanan zarf yayımlanandan herhangi bir girdide farklıysa yayımlanır (üretimdeki `envelope_shrink=True`'nun karşılığı) | – |
| P2 — tembel daralma | Yalnızca aşılan girdiler (hesaplanan > yayımlanan) yayımlanır | Yayımlananın hesaplananı aştığı girdiler hesaplanana indirilir |
| P3 — paylı tembel, δ ∈ {0,02; 0,05; 0,1} nat | Aşılan girdi, hesaplanan + δ olarak yayımlanır | Yalnızca payı 2δ'yı aşan girdiler hesaplanan + δ'ya indirilir |

- P3'ün pekiştirme kuralındaki 2δ bandı uygulama seçimidir: δ'dan küçük değişiklikler için yeniden yayımı önler; δ = 0 için P2'nin kuralına iner.
- Pay her düğümün yayımladığı zarfa eklenir; bu yüzden **yükseklikle birikir**: daralma adımından hemen sonra yüksekliği h olan düğümün kaydı gerçek zarftan en çok 2δ·(h + 1) gevşektir; iki daralma adımı arasında daha gevşek olabilir. Arama maliyetine etkisi ölçülür.
- İkili girdilerde pay 0'da kesilir (log olasılık 0'ı aşamaz).
- S1'de yapısal değişiklik kapalı olduğu için üretim pekiştirmeyi çağırmaz; gölgenin daralma adımı aynı tetikle (50 karşılaşma) çalışır.
- **Yük türü yalnızca kodlamadır:** "tam" kaydın tamamını, "fark" yalnızca değişen girdileri taşır. Alıcının tablosu iki türde de aynıdır; iki bayt sayımı birlikte tutulur.
- **Üretim kolu olduğu gibi ölçülür:** kutu zarfı, her değişiklikte yayım. Kutuya tembel politika uygulanmaz (üretim yolu değişmez); bu bir sınırdır.

*Yük modeli* (iki kola aynı model; kimlik, sayaç ve gerçek sayı 8 bayt; D = 16).

| Mesaj | Bayt |
|---|---|
| Başlık (6.2'deki on alan) | 64 |
| `RECOGNIZE`, `EVALUATE` | 64 + anlık görüntü 266 (x, log p_0, maske, N) = 330 |
| `REPORT` | 89 + 8·(anlamsal ebeveyn) + 16·(çocuk kaydı) |
| `EXPAND` | 64 + 16·(açılacak çocuk) |
| `REPORT_EVAL` | 88 + 8·(anlamsal ebeveyn) |
| `PROTOTYPE_UPDATE`, tam | 72 + kayıt (kutu 512, fonksiyonel 8.448) |
| `PROTOTYPE_UPDATE`, fark | 73 + en küçük(kayıt, 2 + değişen girdi × (dizin + 8)); dizin kutuda 1, fonksiyonelde 2 bayt |

- Belirsiz kalemlerde aramayı ucuzlatan seçenek alındı (fonksiyonel kolun kazancı aramada olduğu için model onun lehine şişirilmez): `EXPAND` anlık görüntüyü yeniden taşımaz.
- İki bayt ölçüsü: **bağlantı baytı** (boyut × atlama; röle her atlamada mesajı yeniden iletir) ve **mesaj baytı** (her mesaj bir kez). `PROTOTYPE_UPDATE` bir atlamadır; ikisi onda aynıdır.
- `CONFIRM` iki kolda aynı öğrenme adımına aittir; toplamlara katılmaz.
- Yapısal değişikliklerde iki kol da aynı fark modeliyle sayılır: yeni (tutucu, çocuk) kaydı bir tam kayıt mesajı; zarfı değişen düğüm tutucu başına bir mesaj. S1'de bu sayım üretimin kendi `PROTOTYPE_UPDATE` sayacıyla aynı olmalıdır (denetlenir).

*Ölçüler* (kutu + düzey düzey üretim kolu ile fonksiyonel + b = 8 kolu, yan yana, karşılaşma başına).

- Arama: ziyaret, mesaj, atlama, bayt, tur. Üretim kolunun araması aynı sayım motoruyla ölçülür ve her karşılaşmada üretimin kendi sayaçlarıyla karşılaştırılır.
- Güncelleme: `PROTOTYPE_UPDATE` mesajı, atlama, bayt (tam ve fark), yerel hesap (yeniden hesaplanan bölme sayısı).
- Toplam: arama + güncelleme; atlama, bağlantı baytı ve mesaj baytı olarak. Asıl karşılaştırılan budur.
- Tembel politikaların arama ziyaretine etkisi (P1'e göre) ve zarf belleği (zaman içinde).

*Denetim noktaları.*

- S1: her 500 karşılaşmada. S2: bölme koşulu her sürümde (her hızlı öğrenme adımı, her yapısal işlem, her daralma adımı); diğerleri her 500 karşılaşmada.
- Her denetim noktasında: bölme koşulu (bütün düğümler, bütün tutucular); INV-5 için 10 gözlem (5 arka plandan rastgele, 5 sorgu kümesinden); kesinlik için 100 yeni sorgu (%10 kategori dışı), her biri tam aramayla karşılaştırılır.
- Kesinlik ayrıca her karşılaşmada, fonksiyonel kolun cevabı üretimin cevabıyla karşılaştırılarak denetlenir (aynı graf denetimi). İkisi de aşağıdaki (i) koşuluna dahildir.

*Seçim kuralı* (yalnızca geliştirme tohumları 1000–1003; beş politika aynı üretim akışında yan yana koşulur).

1. Herhangi bir geliştirme koşusunda güvenlik ya da kesinlik ihlali olan aday elenir.
2. S1'in iki ölçeğinden herhangi birinde arama ziyareti (karşılaşma başına V_toplam, geliştirme ortalaması) P1'inkinin %10'undan fazla üstünde olan aday elenir.
3. Kalanlar arasında, S1'de 10.000 kavramda karşılaşma başına toplam bağlantı baytı (arama + güncelleme, geliştirme ortalaması) en düşük olan politika ve yük türü seçilir; eşitlikte 1.000 kavramdaki değer.

*"Geçti" tanımı* (sınama tohumlarında, seçilen politikayla).

- (i) Bütün denetim noktalarında ve sürümlerde güvenlik ve kesinlik tam (S1'in iki ölçeği ve S2).
- (ii) S1'de 1.000 ve 10.000 kavramda (sınama tohumları ortalaması) fonksiyonel kolun karşılaşma başına toplam atlaması, toplam bağlantı baytı ve toplam mesaj baytı üretim kolununkinden düşük. Üretim kolu için iki yük türünden ucuz olanı alınır.
- (ii) tutmazsa sonuç "güncelleme maliyeti kazancı geri alıyor" diye raporlanır; ayar değiştirip yeniden deneme yoktur.

*Tohumlar.* Geliştirme 1000–1003. Sınama **yeni**: 4000–4004 (daha önce hiçbir işte kullanılmadı). 2000–2004 ve 3000–3004 bu işte kullanılmaz. Sınama koşularında seçilen politika ve karşılaştırma için P1 koşulur.

**Geliştirme sonuçları ve donmuş seçim** (tohum 1000–1003; beş politika aynı üretim akışında yan yana; `results/envelope_dyn/dev_summary.md`, `frozen_choice.json`, 15 Kasım 2026 16:05; sınama koşusundan önce).

Seçilen: **P2 (tembel daralma), fark yükü.**

S1, karşılaşma başına, geliştirme ortalaması (bayt değerleri kB):

| aday | arama ziyareti 1.000 / 10.000 | P1'e oran (10.000) | güncelleme, fark yükü 1.000 / 10.000 | toplam bağlantı baytı, fark yükü 1.000 / 10.000 | toplam bağlantı baytı, tam yük 10.000 | durum |
|---|---|---|---|---|---|---|
| P1 | 34,5 / 91,4 | 1,000 | 19,3 / 19,4 | 50,7 / 123,9 | 168,3 | kaldı |
| P2 | 34,5 / 91,4 | 1,000 | 14,8 / 16,4 | 46,3 / 120,8 | 203,1 | **seçildi** |
| P3-0.02 | 35,2 / 98,9 | 1,082 | 10,7 / 11,4 | 42,8 / 125,9 | 181,2 | kaldı |
| P3-0.05 | 35,9 / 108,8 | 1,191 | 9,3 / 10,0 | 42,2 / 137,7 | 178,8 | elendi (ziyaret > %110) |
| P3-0.10 | 37,0 / 126,8 | 1,388 | 8,3 / 9,0 | 42,3 / 161,0 | 193,4 | elendi (ziyaret > %110) |
| üretim (kutu + düzey düzey) | 75,9 / 629,0 | – | 1,6 / 1,8 | 76,5 / 855,0 | 857,6 | – |

- **Güvenlik ve kesinlik (kural 1):** hiçbir adayda ihlal yok. 160 denetim noktası ve S2'de 42.109 sürüm; bölme koşulu ve INV-5 sondalarında toplam 0 ihlal; denetim noktalarında her politika için 16.000/16.000 sorgu tam aramayla aynı; karşılaşma başına denetimde cevabı ya da öğrenme kararı üretimden farklı karşılaşma sayısı 0.
- **Ziyaret (kural 2):** P3'te pay yükseklikle biriktiği için arama pahalanıyor. 10.000 kavramda ziyaret P1'e göre δ = 0,02 / 0,05 / 0,1 için %8 / %19 / %39 artıyor (son denetim noktasında girdi başına en büyük gevşeklik 0,46 / 1,15 / 2,30 nat); 1.000 kavramda %2 / %4 / %7. δ = 0,05 ve 0,1 bu yüzden elendi. P2'de arama cezası yok (oran 1,0000).
- **Toplam bayt (kural 3):** 10.000 kavramda kalan adaylar arasında en düşük toplam bağlantı baytı P2 + fark yükünde (120,8 kB). 1.000 kavramda kalanların en düşüğü P3-0.02 (42,8 kB; P2 46,3 kB); kural gereği 10.000 kavram belirleyicidir.
- **Yük türü belirleyici.** Tam yükte her mesaj bütün kaydı taşır. 10.000 kavramda tam yükle tembel politikaların hepsi P1'den pahalı: P2 ve P3-0.02 daha çok mesaj yolladığı için, P3-0.05 ve P3-0.10 aramayı pahalandırdığı için (1.000 kavramda yalnızca P3-0.10 P1'in altında). Tembel politikaların kazancı fark kodlamasıyla ortaya çıkıyor.

**Sınama sonuçları — YENİ tohumlar 4000–4004** (donmuş seçim P2 + fark yükü; karşılaştırma için P1; `results/envelope_dyn/test_summary.md`, `test_verdict.json`). Değerler karşılaşma başına, tohum ortalaması ± ss.

**Önceden yazılan ölçüte göre sonuç: geçti.** (i) güvenlik ve kesinlik: tam; (ii) S1'de toplam atlama, bağlantı baytı ve mesaj baytı: iki ölçekte de üretimden düşük.

(ii) koşulu, S1, toplam = arama + güncelleme (üretimde iki yük türünden ucuzu):

| kavram | ölçü | fonksiyonel + b = 8, P2, fark yükü | üretim (kutu + düzey düzey) | oran | tutan tohum |
|---|---|---|---|---|---|
| 1.000 | atlama | 201,4 | 442,5 | 0,455 | 5/5 |
| 1.000 | bağlantı baytı (kB) | 46,1 | 72,4 | 0,636 | 5/5 |
| 1.000 | mesaj baytı (kB) | 32,8 | 39,8 | 0,823 | 5/5 |
| 10.000 | atlama | 707,1 | 5.700,7 | 0,124 | 5/5 |
| 10.000 | bağlantı baytı (kB) | 120,8 | 867,2 | 0,139 | 5/5 |
| 10.000 | mesaj baytı (kB) | 66,4 | 344,0 | 0,193 | 5/5 |

S1, 1.000 kavram — arama ve güncelleme ayrı ayrı (bayt değerleri kB):

| kol | arama: ziyaret | arama: mesaj | arama: atlama | arama: tur | arama: bağlantı / mesaj baytı | güncelleme: mesaj (hızlı + daralma) | güncelleme: bayt, tam / fark | değişen girdi |
|---|---|---|---|---|---|---|---|---|
| kutu + düzey düzey (üretim) | 71,9 ± 8,1 | 185,7 | 436,4 ± 65,1 | 5,8 | 70,8 / 38,2 | 6,03 (6,03 + 0,00) | 3,5 / 1,6 | 131 |
| fonksiyonel + b = 8, P1 | 34,2 ± 2,5 | 89,0 | 192,6 ± 20,1 | 5,7 | 31,5 / 18,2 | 6,29 (6,29 + 0,00) | 53,6 / 19,1 | 2.026 |
| fonksiyonel + b = 8, P2 | 34,2 ± 2,5 | 89,0 | 192,6 ± 20,0 | 5,7 | 31,5 / 18,2 | 8,78 (6,12 + 2,66) | 74,8 / 14,6 | 1.475 |

S1, 1.000 kavram — toplam (kB):

| kol | yük | toplam atlama | toplam bağlantı baytı | toplam mesaj baytı |
|---|---|---|---|---|
| kutu + düzey düzey (üretim) | tam | 442,5 ± 65,5 | 74,3 ± 10,1 | 41,8 ± 4,7 |
| kutu + düzey düzey (üretim) | fark | 442,5 ± 65,5 | 72,4 ± 9,9 | 39,8 ± 4,5 |
| fonksiyonel + b = 8, P1 | tam | 198,9 ± 20,4 | 85,0 ± 6,6 | 71,8 ± 5,1 |
| fonksiyonel + b = 8, P1 | fark | 198,9 ± 20,4 | 50,6 ± 3,4 | 37,3 ± 1,9 |
| fonksiyonel + b = 8, P2 | tam | 201,4 ± 20,5 | 106,3 ± 7,3 | 93,0 ± 5,8 |
| fonksiyonel + b = 8, P2 | fark | 201,4 ± 20,5 | 46,1 ± 3,3 | 32,8 ± 1,7 |

S1, 10.000 kavram — arama ve güncelleme ayrı ayrı (bayt değerleri kB):

| kol | arama: ziyaret | arama: mesaj | arama: atlama | arama: tur | arama: bağlantı / mesaj baytı | güncelleme: mesaj (hızlı + daralma) | güncelleme: bayt, tam / fark | değişen girdi |
|---|---|---|---|---|---|---|---|---|
| kutu + düzey düzey (üretim) | 637,3 ± 29,8 | 1.663,4 | 5.693,0 ± 242,9 | 8,1 | 865,4 / 342,2 | 7,68 (7,68 + 0,00) | 4,5 / 1,8 | 145 |
| fonksiyonel + b = 8, P1 | 91,6 ± 4,6 | 259,7 | 695,7 ± 37,7 | 12,7 | 104,9 / 50,5 | 7,39 (7,39 + 0,00) | 63,0 / 19,0 | 2.011 |
| fonksiyonel + b = 8, P2 | 91,6 ± 4,6 | 259,7 | 695,7 ± 37,7 | 12,7 | 104,9 / 50,5 | 11,43 (7,07 + 4,36) | 97,4 / 15,9 | 1.600 |

S1, 10.000 kavram — toplam (kB):

| kol | yük | toplam atlama | toplam bağlantı baytı | toplam mesaj baytı |
|---|---|---|---|---|
| kutu + düzey düzey (üretim) | tam | 5.700,7 ± 242,8 | 869,9 ± 39,4 | 346,7 ± 15,9 |
| kutu + düzey düzey (üretim) | fark | 5.700,7 ± 242,8 | 867,2 ± 39,5 | 344,0 ± 16,0 |
| fonksiyonel + b = 8, P1 | tam | 703,1 ± 37,8 | 167,9 ± 6,5 | 113,5 ± 4,1 |
| fonksiyonel + b = 8, P1 | fark | 703,1 ± 37,8 | 123,9 ± 5,3 | 69,5 ± 2,4 |
| fonksiyonel + b = 8, P2 | tam | 707,1 ± 37,8 | 202,2 ± 7,1 | 147,9 ± 5,0 |
| fonksiyonel + b = 8, P2 | fark | 707,1 ± 37,8 | 120,8 ± 5,3 | 66,4 ± 2,4 |

S2 (sıfırdan öğrenme, 100 kategori, 10.000 karşılaşma; ölçülen 9.950; kB):

| kol | yük | arama: ziyaret | güncelleme: mesaj (hızlı + yapısal + daralma) | güncelleme baytı | toplam atlama | toplam bağlantı baytı | toplam mesaj baytı |
|---|---|---|---|---|---|---|---|
| kutu + düzey düzey (üretim) | tam | 7,7 | 3,15 (3,07 + 0,07 + 0,00) | 1,8 | 29,3 ± 8,4 | 6,7 ± 1,6 | 5,8 ± 1,1 |
| kutu + düzey düzey (üretim) | fark | 7,7 | 3,15 (3,07 + 0,07 + 0,00) | 1,1 | 29,3 ± 8,4 | 5,9 ± 1,5 | 5,0 ± 1,1 |
| fonksiyonel + b = 8, P1 | tam | 6,3 | 3,25 (3,17 + 0,07 + 0,00) | 27,7 | 25,8 ± 6,5 | 31,7 ± 3,0 | 30,9 ± 2,7 |
| fonksiyonel + b = 8, P1 | fark | 6,3 | 3,25 (3,17 + 0,07 + 0,00) | 14,5 | 25,8 ± 6,5 | 18,5 ± 1,8 | 17,7 ± 1,8 |
| fonksiyonel + b = 8, P2 | tam | 6,3 | 4,00 (3,14 + 0,07 + 0,79) | 34,1 | 26,6 ± 6,5 | 38,2 ± 3,0 | 37,3 ± 2,7 |
| fonksiyonel + b = 8, P2 | fark | 6,3 | 4,00 (3,14 + 0,07 + 0,79) | 7,9 | 26,6 ± 6,5 | 11,9 ± 1,1 | 11,1 ± 0,7 |

Geliştirme tohumlarında S2'nin toplamları sınamadakiyle uyumlu: P2 ve fark yüküyle üretimin bağlantı baytında 2,1, mesaj baytında 2,3 katı.

**Denetimler (sınama tohumları, P1 ve P2).**

- **Bölme koşulu.** S1'de 100 denetim noktasında; S2'de 52.675 sürümün her birinde (50.750 hızlı öğrenme adımı, 925 yapısal işlem, 1.000 daralma adımı) ve 100 denetim noktasında: 0 ihlal. INV-5 sondalarında (200 denetim noktası × 10 gözlem) 0 ihlal.
- **Kesinlik.** Denetim noktalarındaki 20.000 sorgunun hepsi iki politikada da tam aramayla aynı. Ölçülen 99.750 karşılaşmanın hiçbirinde fonksiyonel kolun cevabı üretimin cevabından farklı değil.
- **Aynı graf.** Fonksiyonel kolun cevabından türetilen öğrenme kararı (bölge, kanonik sahip, güncelleme kümesi) 99.750 karşılaşmanın hepsinde üretimin kararıyla aynı. Kavramlar, anlamsal bağlantılar ve istatistikler, 14.12 benimsenseydi oluşacak grafla aynıdır.
  - Yola bağlı ikincil girdiler farklı olabiliyor. S2'de kısayol kullanımı 49.750 karşılaşmanın 1.413'ünde (%2,8), tanınmayan karşılaşmada ziyaret edilenlerin en yüksek kanıtı 602'sinde (%1,2) farklı. S1'de kısayol yok; ikincisi 50.000 karşılaşmada 8.
  - Bunlar `ENTRY`'nin kısayol sayaçlarını ve tanınmayan olayların önceliğini değiştirir. 14.12 benimsenirse `ENTRY`'nin kısayol tablosu bu yüzden farklılaşabilir; cevaplar etkilenmez.
- **Yapısal işlemler** (S2, beş tohum toplamı): 447 doğum, 7 birleştirme, 5 terfi, 33 `INDEX` kurulması, 19 `INDEX` bölünmesi, 36 aday emekliliği, 16 kısayol değişikliği, 968 sahiplik taşıma. Reddedilen yapısal değişiklik yok.
  - Birleştirme sayısı saklanan satırlarda yoktur: `structural_ops` alanı `state.decisions`'tan kurulur ve birleştirme oraya yazılmaz. Sayı sonradan ayrı sayıldı (16 Kasım 2026; üretim öğrenmesinin gölgesiz yeniden koşusunda `merges` sayacı ve `MERGED_INTO` kayıtları, `bagimsiz_denetim/verify_envdyn_merges.py`): tohum sırasıyla 1, 0, 2, 1, 3. Saklanan satırlarla da tutuyor: kavram = doğum + terfi − birleştirme (445 = 447 + 5 − 7).
  - Birleştirme de öteki yapısal işlemler gibi `transaction` içinden uygulanır ve bir sürüm üretir. Bu 7 sürüm, yukarıdaki 925 yapısal sürümün içindedir; her birinden sonra bölme koşulu denetlenmiştir (0 ihlal).
- **Sayım.** Üretim kolunun sayım motoru her karşılaşmada üretimin kendi sayaçlarıyla aynı (99.750 karşılaşmada 0 fark). Fark modeliyle sayılan `PROTOTYPE_UPDATE`, S1'de on koşunun hepsinde üretimin kendi sayacına tohum tohum eşit (toplam 150.782 ve 192.030). Önceden yazılan koşul yalnızca S1 içindi ve sağlandı; hüküm değişmez.
  - S2'de tohum tohum eşit değil. Üretim sayacı / fark modeli: 33.890 / 33.892, 28.666 / 28.665, 29.683 / 29.682, 32.880 / 32.883 ve 31.430 / 31.427. Beş tohumun toplamı rastlantıyla aynı (156.549).
  - Fark yapısal işlemlerden gelir; iki sayım orada farklı tanımlıdır. Üretim, işlem sürerken yolladığı her mesajı sayar: doğan kavramın kaydı önce tabloya eklenip aynı işlemde yeni kurulan `INDEX`'e taşınırsa iki kez sayılır; birleştirmede bir zarf işlem içinde iki kez değişirse (kayıt kaldırılırken ve işlemin sonunda) iki yayım da sayılır. Fark modeli işlemden önceki ve sonraki grafı karşılaştırır: her yeni kaydı ve zarfı değişen her düğümü tutucu başına bir kez sayar. Terfide (terfi eden `INDEX` yeni bir kavram kimliği alır) ve kısayol değişikliğinde oluşan yeni kayıtları da sayar; üretim bunlar için mesaj saymaz.
  - Bu, geliştirme tohumlarında (1000–1003) sürüm sürüm izlendi (16 Kasım 2026; koşuların saklanan geliştirme satırlarıyla aynı olduğu doğrulandı). 40.600 hızlı öğrenme sürümünün, 330 sahiplik taşıma sürümünün ve `INDEX` işlemi içermeyen 340 doğumun hepsinde iki sayım aynı. `INDEX` kuran ya da bölen 13 doğumun 11'inde üretim 1 fazla; 4 birleştirmede üretim 1–3 fazla; 3 terfide fark modeli 3–4 fazla; 6 kısayol değişikliğinde fark modeli 1–2 fazla. Dört tohumdaki farklar (fark modeli − üretim: −2, +3, −3, 0) tam olarak bunların toplamıdır. Sınama tohumları yeniden koşulmadığı için orada farkın işlem türlerine dağılımı ölçülmedi.
- **Izgara.** Sorgu koordinatlarının açık uç bölmesine düşme oranı S1'de 0, S2'de %0,06.

**Diğer ölçüler (sınama tohumları).**

- **Tembel politikanın aramaya etkisi.** P2'nin ziyareti P1'inkiyle aynı (oran 1,0000–1,0019). Yayımlanan zarf her daralma adımında gerçek zarfa iner; arada biriken gevşeklik aramayı ölçülebilir biçimde pahalandırmıyor. Paylı adaylar için geliştirme tablosuna bakınız.
- **Tur.** 10.000 kavramda 12,7 (üretimde 8,1); 1.000 kavramda 5,7 (üretimde 5,8).
- **Yerel hesap** (S1, karşılaşma başına). Fonksiyonel zarf her güncellemede kavram başına 1.040 bölme değerini yeniden hesaplar (Student-t yoğunluğu): 5.443 ve 6.849 değer (5,2 ve 6,6 kavram). Zarf birleştirmede karşılaştırılan girdi P2'de 37.470 ve 53.996, kutuda 1.717 ve 2.517 (yaklaşık 22 kat).
- **Zarf belleği** (tablo kopyaları ve her düğümün kendi yayımladığı zarf; 9.2.1'deki sayı yalnızca tablo kopyalarıydı). Oran her zaman 16,5.
  - S1'de yapı değişmediği için sabit: 1.000 kavramda 1,05 MB'a karşı 17,4 MB; 10.000 kavramda 10,5 MB'a karşı 173,6 MB.
  - S2'de grafla birlikte büyüyor: 1.000. karşılaşmada 0,04 / 0,61 MB, 10.000. karşılaşmada 0,10 / 1,62 MB.
- **Zaman içinde** (1.000 karşılaşmalık pencereler). S1'de güncelleme baytı ve ziyaret durağan (P2, 10.000 kavram: 16,4 → 15,7 kB). S2'de graf büyürken artıyor ve yaklaşık 5.000. karşılaşmadan sonra yavaşlıyor (P2: 3,4 → 9,3 kB; kutu: 0,5 → 1,2 kB).

**Okuma** (kazanan ilan edilmiyor; 14.12 hakkında karar verilmiyor):

- **Güvenlik korunuyor.** Tembel yayımlanan fonksiyonel zarf; doğum, birleştirme, terfi, `INDEX` kurulması ve bölünmesi dahil her sürümde gerçek zarfın üstünde kaldı. Bayat zarfla da her sorgu tam aramayla aynı.
- **Güncelleme pahalı, ama 1.000 ve 10.000 kavramda aramadaki kazançtan küçük.**
  - Fonksiyonel zarfın güncellemesi, kutununkinin bayt olarak yaklaşık 9 katı (fark yükü: 14,6 kB'a karşı 1,6 kB ve 15,9 kB'a karşı 1,8 kB). Tam yükte 21–22 katı.
  - Aramada kazanılan bağlantı baytı 39,4 kB (1.000 kavram) ve 760,5 kB (10.000 kavram).
- **Sonuç ölçeğe bağlı.** Güncelleme maliyeti 1.000'den 10.000 kavrama neredeyse büyümüyor (fark yükünde 14,6 → 15,9 kB); aramadaki kazanç büyüyor.
  - Toplam bağlantı baytının üretime oranı: 10.000 kavramda 0,14; 1.000 kavramda 0,64; yaklaşık 90 kavramlık öğrenilmiş graflarda (S2) 2,0.
  - Küçük grafta güncelleme maliyeti kazancı geri alıyor: S2'de aramada kazanılan 0,8 kB, güncellemede eklenen 6,8 kB.
  - Başabaş ölçeği 100 ile 1.000 kavram arasında bir yerde görünüyor. S2'nin grafları öğrenilmiş, S1'inkiler kurulmuş olduğundan bu iki noktadan kesin bir değer çıkarılamaz; daha ince ölçülmedi.
- **Sonuç fark kodlamasına bağlı.**
  - Tam yükle fonksiyonel kol 1.000 kavramda üretimden pahalı: P2'de bağlantı baytı 1,47 kat, mesaj baytı 2,33 kat; P1'de 1,17 ve 1,80 kat. 10.000 kavramda tam yükle de ucuz (P2: 0,23 ve 0,43).
  - Fark kodlaması kayıpsız ve sıralı teslimata dayanır. Bu, v0.1'in varsayımıdır (6.1); mesaj kaybı kapsam dışıdır (1.4).
- **En dar pay mesaj baytında.** 1.000 kavramda toplam mesaj baytı üretimin 0,82 katı (beş tohumun beşinde düşük). Bağlantı baytında oran 0,64; fark, `REPORT` ve `EXPAND`'ın röleyle taşınmasından geliyor.
- **Üretim kolunun güncellemesi sonucu belirlemiyor.** Kutu güncellemesi sıfır sayılsa bile (ii) tutuyor: 1.000 kavramda üretimin yalnızca araması 436 atlama, 70,8 kB bağlantı baytı ve 38,2 kB mesaj baytı; fonksiyonel kolun toplamı 201 atlama, 46,1 kB ve 32,8 kB.
- **P2'nin bedeli.** P1'den daha çok mesaj yolluyor (karşılaşma başına 8,8'e karşı 6,3 ve 11,4'e karşı 7,4) ve daralmayı toplu yapıyor (her 50 karşılaşmada yaklaşık 133 ve 218 mesaj). Karşılığında fark yükünde güncelleme baytı P1'in %24 ve %16 altında; aramaya etkisi yok.
- **Atlama.** Güncelleme karşılaşma başına 6–11 atlamadır; toplam atlamayı arama belirliyor (üretime oran 0,46; 0,12; S2'de 0,91).

**Sınırlar.**

- Üretim kolu olduğu gibi ölçüldü (kutu zarfı, her değişiklikte yayım). Kutuya tembel politika uygulanmadı.
- Fonksiyonel kolun araması b = 8 sırasıyla ölçüldü (14.12, onay bekliyor). Düzey düzey sırayla fonksiyonel zarfın toplam maliyeti ölçülmedi.
- S1 grafları gençtir: kavramlar 30'ar karşılaşmayla kurulmuştur. Karşılaşma sayısı çok arttığında güncellemelerin nasıl küçüleceği ölçülmedi (5.000 karşılaşmada pencereler durağan).
- S2 yalnızca 100 kategorilidir (koşu sonunda 77–99 kavram); öğrenilmiş grafta büyük ölçek yoktur (9.5'teki sınır). Birleştirme azdır: beş tohumda toplam 7 (tohum başına 0–3).
- Yük modeli basittir: değer başına 8 bayt; sıkıştırma ve nicemleme yok; röleler birleştirilmiyor. Bayt oranları bu modele göredir.
- Daralma adımı yalnızca pekiştirme tetiğiyle (50 karşılaşma) denendi. Payı yalnızca kavramın kendi yoğunluğuna uygulayan (yükseklikle birikmeyen) bir tür denenmedi.
- `INDEX` gruplaması üretimin kutu zarfı büyüklüğüne göre yapılır; gölge aynı yönlendirme yapısını kullanır. Üretim fonksiyonel zarfa geçerse gruplama ölçütünün ne olacağı ayrı bir uygulama seçimidir ve ölçülmedi.
- Pekiştirme içindeki denetim aramaları iki kolda da toplamlara katılmadı.

### 9.3 Bütçeli rejim: Recall@1 (tam aramaya göre) ve maliyet

| N | bütçe | Recall@1 | V_toplam | atlama | deneme |
|---|---|---|---|---|---|
| 1.000 | kesin | 1,000 | 72,4 | 441,7 | 1,00 |
| 1.000 | 64 (yinelemesiz) | 0,491 ± 0,193 | 61,0 | 334,1 | 1,00 |
| 1.000 | 128 (yinelemesiz) | 1,000 | 72,7 | 442,3 | 1,00 |
| 1.000 | 16→256 (yinelemeli) | 1,000 | 163,2 ± 22,0 | 852,5 | 3,66 |
| 10.000 | kesin | 1,000 | 642,1 | 5819,6 | 1,00 |
| 10.000 | 128 (yinelemesiz) | 0,012 ± 0,008 | 128,2 | 685,8 | 1,00 |
| 10.000 | 16→256 (yinelemeli) | 0,044 ± 0,009 | 496,5 | 2777,4 | 5,00 |
| 10.000 | 32→1024 (yinelemeli) | 1,000 | 1563,2 ± 43,3 | 12055,7 | 5,87 |

100 kavramda bütün bütçeler Recall@1 = 1 verir (kesin arama zaten ~9 ziyarettir).

**Hedef (≥ %95 Recall@1, daha düşük maliyet) tutmadı.** Düzey düzey aramada en iyi aday en derin düzeylerde bulunur. Bütçe üst düzeylerin genişliğine harcanır ve Recall@1, bütçe kesin aramanın ziyaret sayısına yaklaşana kadar düşük kalır. 7.6'daki yinelemenin baştan yapılması (B-8) ise maliyeti kesin rejimin 2,0–2,4 katına çıkarır. Dal sıralaması bir uygulama seçimidir; en-iyi-önce sıralama ve kaldığı yerden yineleme denenmedi (Bölüm 11).

### 9.4 Bileşen çıkarma (kesin rejim)

| N | tam model V | `s_min` = 0 | `INDEX` yok | `INDEX` yokken ENTRY tablosu |
|---|---|---|---|---|
| 100 | 8,8 | 8,5 | 8,8 | 5 |
| 1.000 | 72,4 | 70,0 | 68,2 | 16 |
| 10.000 | 642,1 | 619,9 | 620,0 | 50 |

- Ayrışma payı aramaya yalnızca ~%3–4 ziyaret ekliyor.
- `INDEX` olmadan ziyaret sayısı biraz daha düşük, çünkü `INDEX` düğümleri de ziyaret sayılıyor. Ancak ENTRY tablosu kapasiteyi aşıyor (10.000 kavramda 50 kayıt, sınır 6 + 2 kısayol), yani INV-4 bozuluyor. `INDEX` burada aramayı hızlandırmıyor; yalnızca tablo sınırını koruyor. Bu, şartnamenin 9.4'teki "`INDEX` kurulması tek başına ölçeklenebilirlik garantisi vermez" hükmüyle tutarlı.
- Kısayol çıkarma kurulmuş graflarda anlamsız (kısayollar öğrenmeyle seçiliyor); öğrenilmiş graflarda ölçülmedi.

### 9.5 Öğrenilmiş graflar (artımlı oluşturma)

| Gerçek kategori | Karşılaşma | Öğrenilen kavram | Kök | Derinlik | DCR | Kavramı olan kategori | Doğruluk (b, katı) | Doğruluk (raporlanan, esnek) | Yanlış mevcut oranı |
|---|---|---|---|---|---|---|---|---|---|
| 100 (5 tohum) | 10.000 | 86,4 ± 5,7 | 22,2 ± 5,6 | 3,4 ± 0,9 | 0,497 ± 0,024 | 47,4 ± 3,4 | 0,397 ± 0,045 | 0,462 ± 0,078 | 0,869 ± 0,133 |
| 1.000 (3 tohum) | 40.000 | 124,7 ± 31,0 | 19,7 ± 6,5 | 4,3 ± 0,6 | 0,305 ± 0,055 | 100,0 ± 27,7 | 0,070 ± 0,039 | 0,086 ± 0,050 | 0,979 ± 0,010 |

- **Gerçek kategori doğruluğu tam aramaya göre doğruluktan ayrı ölçüldü.** Kesin rejimde NRA ile tam aramanın doğruluğu aynı (0,397). Düşük doğruluk aramadan değil, öğrenilen prototiplerden geliyor. Aynı dünyalarda gerçek hiyerarşiden kurulan grafın doğruluğu 0,855 (100), 0,821 (1.000), 0,809 (10.000).
- **DCR ≈ 0,50 (100 kategori).** Doğan kavramların yarısı, zaten kavramı olan bir kategori için açılmış. İncelenen geliştirme dünyalarında iki mekanizma görüldü. (i) Erken dönemde, `p_0` henüz genişken, ENTRY'de karışık kümelerden doğan kök kavramlar sonradan hiç sahiplik almıyor. Unutma v0.1 kapsamı dışında olduğu için kalıcı oluyorlar; 100 kategorili dünyada gerçekte 5 kök varken ~22 kök kavram oluşuyor. (ii) Kirlenmiş (geniş) bir ebeveynin altında aynı kategori iç içe alt kavramlara bölünüyor; şartnamenin doğum ölçütü bunu gerçek bir öngörü kazancı olarak görüyor. Birleştirme, yalnızca tekrar tekrar rakip kalan çiftleri ele aldığı için bunları onarmıyor.
- **Yanlış mevcut kavram oranı yüksek (0,87).** Kavramı henüz olmayan bir kategorinin güçlü bölgedeki karşılaşmaları çoğunlukla kategori ya da atası olmayan bir kavrama yazılıyor (benzer kardeş). Bu, 8.1 ve 16.2'deki "kendinden emin ama yanlış tanıma" sınırı.
- **1.000 kategoride öğrenme ölçeğe ulaşmadı.** Karşılaşmaların %49'u açıklanamayan bölgede kaldı ve 40.000 karşılaşmada ~125 kavram öğrenildi (yaklaşık 3 kavram / 1.000 karşılaşma, doymadan doğrusal). 151 aday deneme penceresinde kazanç eşiğini geçemeyip emekli edildi. Bu, 16.2'deki "nadir alt kavram" sınırının ölçekte görünmesidir: kazanç ebeveynin bütün karşılaşmaları üzerinden ortalanıyor ve δ_ayır 100 kategorili geliştirme dünyasında seçildi.
- **Kesin rejim eşdeğerliği öğrenilmiş graflarda da tam** (1600 / 1600). Öğrenme sırasında sorgu başına ziyaret, öğrenilen kavram sayısına göre α ≈ 0,96 ile büyüdü (14–145 kavram; dar aralık).
- Bütçeli rejim (16→256) öğrenilmiş graflarda Recall@1 = 1 verdi, ama kesin rejimden ucuz değil (8,4'e karşı 7,9 ziyaret).
- Öğrenilmiş graflarda çok ebeveynli kavram oluşmadı (doğum tek ebeveynli). Bu yüzden 8.2'deki "sahibin atası olmayan ortak ata" sayacı 0 kaldı; çok ebeveynli durumlar kurulmuş DAG'larda ve sınamalarda kapsandı.
- `INDEX` terfi oranı (ikincil ölçüt): 100 kategoride kurulan ~5,8 `INDEX`'ten 0,8'i terfi etti (17,2 sınama); 1.000 kategoride 0,7.

### 9.6 Bellek, kayıp sayaçları ve öğrenme maliyeti

| Gerçek kategori | CONFIRM / karş. (mesaj / atlama) | PROTOTYPE_UPDATE / karş. | gölge değerlendirme / karş. | pekiştirme mesajı / karş. | sn / 1.000 karş. |
|---|---|---|---|---|---|
| 100 | 2,14 / 9,50 | 3,24 ± 0,56 | 1,58 ± 0,39 | 29,1 ± 15,8 | 17,5 ± 3,4 |
| 1.000 | 1,30 / 6,32 | 1,92 ± 1,03 | 2,15 ± 0,69 | 19,3 ± 12,2 | 10,4 ± 4,8 |

`CONFIRM` mesajı başına ~4,4–4,9 atlama: her biri toplayıcıdan b'ye yürütme yolunu, oradan anlamsal yolu izliyor. Pekiştirme mesajlarının çoğu, çözülmemiş kayıtların denetim araması ve ENTRY havuz tazelemesi için yapılan tanıma sorgularıdır.

100 kategoride, 10.000 karşılaşma sonunda tohum başına ortalama kayıplar şöyle: rezervuardan düşen/saklanmayan ~5.300, elenen olay 1.444, bayat havuz örneği 463, çözülmemiş kotası 153, çözülmemiş süre aşımı 119. Saklanan: havuz ~3.900, çözülmemiş ~86, olay ~890 kayıt. Toplam bellek kavram sayısıyla doğrusal (kavram başına kotalar ve sabit boyutlu sahne özeti), sabit değil (10.2).

### 9.7 Eski bilginin korunması

Kategoriler akışın ilk yarısına yayılarak tanıtıldı (3 tohum). Erken tanıtılan %30 kategoriden 250 sorguda:

| Karşılaşma | Kavram | Doğruluk (b, katı) | Doğruluk (raporlanan, esnek) |
|---|---|---|---|
| 3.000 | 40,3 | 0,564 ± 0,127 | 0,735 ± 0,072 |
| 6.000 | 58,3 | 0,531 ± 0,055 | 0,611 ± 0,055 |
| 9.000 | 72,3 | 0,469 ± 0,104 | 0,508 ± 0,108 |
| 12.000 | 87,3 | 0,472 ± 0,091 | 0,523 ± 0,093 |

Yeni kategoriler geldikçe erken kategorilerin doğruluğu düşüyor (esnek ölçüde 0,74 → 0,52). Bunun bir kısmı yeni ve daha özgül kavramların eski kavramların bölgesini paylaşmasından geliyor; kalıcı bozulma olup olmadığı daha uzun koşularla ayrıştırılmalı.

### 9.8 Hatırlama

Her öğrenilmiş koşu, en çok karşılaşmalı kavram için iki modda çağrışım ve olay hatırlaması örneği kaydeder (`recall_example`). Örneğin 1.000 kategorili tohum 2000'de `CONCEPT_14`:

- **Olaylar:** 4.796 karşılaşma (212'si doğrudan sahipli), 20 saklı olay, `complete_history: false`.
- **`DIRECT`:** ilk çağrışım lift 3,21, LCB 1,57, n_AB = 4. Yanıt, alt kavramların sahnelerinin dahil olmadığını belirtiyor.
- **`SUBTREE`:** ilk çağrışım lift 2,81, LCB 2,71, n_AB ≈ 43. Alt ağ özeti kesildiği için sonuç "yaklaşık" işaretli.

Hatırlamanın kalitesi için ayrı bir ölçüt şartnamede tanımlı değil. Mekanizmanın 11.2/11.3'e uyduğu (modlar, tekilleştirme, ata-torun dışlaması, formül, arşiv) sınamalarla doğrulandı.

### 9.9 Lift alt güven sınırının kapsaması (yalnızca geliştirme dünyaları)

11.2: "kapsama başarısı geliştirme dünyasında farklı sahne sıklıklarında ayrıca sınanır." Hüküm lift LCB'nin kendisiyle ilgili; iki mod için ölçüldü (`nra/coverage.py`, `results/coverage/`).

**Düzen.**
- Dört geliştirme tohumu (1000–1003; sınama dünyalarına dokunulmadı). Her biri 100 kategorili dünyanın gerçek hiyerarşisinden kurulmuş graf; `structural_enabled = False`, kavram kümesi sabit.
- Tek akışta 20.000 sahne; her karşılaşma tanınır ve öğrenilir.
- 200. ve 1.000. sahnede her çağrışım çifti için LCB hesaplanır (0.1.0 formülü, z = 1,645).
- Referans lift: aynı koşunun sonundaki sayaçlardan denetim noktasına kadarki sayımlar çıkarılarak (yalnızca sonraki sahnelerden) hesaplanan düzeltmesiz lift.
- Kapsama = LCB ≤ referans lift olan çiftlerin oranı.
- Sistemin kendi sayaçları (`scene_count`, `aggregate_scene_count`, çağrışım sayaçları) denetim noktalarında deney düzeneğinin sahne kaydıyla birebir aynı çıktı.

**Önerilen tanıma iki ek.**
- "SUBTREE (özet)": sistemin raporlayacağı LCB, yani n_AB'nin KMV özetinden kestirilmesi.
- "gerçek kategori": aynı sahneler, sahip olarak NRA'nın kanonik sahibi yerine karşılaşmanın gerçek kategorisinin kavramıyla sayılır. Deney düzeneği bilgisidir, NRA'ya verilmez. Bu süreç durağandır; formülün kendi kapsamasını, öğrenme sürerken sahiplerin kaymasından ayırır.

Hücreler havuzlanmış kapsama (çift sayısı) [tohumlar arası en düşük–en yüksek]. Referansı tanımsız çift çıkmadı.

**200. sahne**

| mod | n_AB = 1 | 2–4 | 5–19 | ≥ 20 | toplam |
|---|---|---|---|---|---|
| DIRECT | 0,628 (675) [0,54–0,71] | 0,765 (520) [0,73–0,81] | 0,850 (193) [0,77–0,90] | – | 0,710 (1388) |
| SUBTREE | 0,808 (1142) [0,72–0,88] | 0,858 (1678) [0,84–0,88] | 0,890 (1625) [0,85–0,93] | 0,884 (172) [0,76–0,96] | 0,858 (4617) |
| SUBTREE (özet) | aynı (özetlerin hepsi kesin) | | | | 0,858 (4617) |
| DIRECT (gerçek kategori) | 0,796 (475) [0,73–0,85] | 0,837 (504) [0,80–0,87] | 0,907 (214) [0,88–0,94] | – | 0,833 (1193) |
| SUBTREE (gerçek kategori) | 0,857 (1058) [0,80–0,92] | 0,869 (1637) [0,85–0,90] | 0,897 (1669) [0,87–0,92] | 0,892 (176) [0,76–0,98] | 0,877 (4540) |

**1.000. sahne**

| mod | n_AB = 1 | 2–4 | 5–19 | ≥ 20 | toplam |
|---|---|---|---|---|---|
| DIRECT | 0,611 (881) [0,58–0,66] | 0,720 (832) [0,68–0,77] | 0,788 (839) [0,74–0,82] | 0,850 (193) [0,77–0,90] | 0,715 (2745) |
| SUBTREE | 0,673 (667) [0,58–0,75] | 0,846 (1090) [0,80–0,91] | 0,879 (2369) [0,86–0,93] | 0,918 (1978) [0,89–0,94] | 0,863 (6104) |
| SUBTREE (özet) | 0,679 (667) | 0,849 (1090) | 0,875 (2369) | 0,887 (1978) | 0,853 (6104) |
| DIRECT (gerçek kategori) | 0,808 (271) [0,76–0,85] | 0,865 (524) [0,85–0,89] | 0,881 (796) [0,86–0,94] | 0,910 (222) [0,88–0,95] | 0,869 (1813) |
| SUBTREE (gerçek kategori) | 0,889 (380) [0,80–0,95] | 0,902 (933) [0,88–0,94] | 0,904 (2349) [0,88–0,95] | 0,931 (2015) [0,90–0,95] | 0,912 (5677) |

1.000. sahnede `SUBTREE` çiftlerinin 725/6104'ünde KMV özeti kesilmişti (n_AB kestirim).

**Okuma.**
- Hiçbir mod ve dilimde nominal %95'e ulaşılmadı; sınır tutucu değil. Kapsama n_AB büyüdükçe artıyor; en zayıf durum seyrek çiftler (n_AB = 1).
- **Durağan süreçte bile** (gerçek kategori) kapsama 0,80–0,93 arasında. Bu, formülün ve "gözlenmiş çiftleri seçme" etkisinin payıdır. Ön denetimdeki yapay 2×2 tablo sonucuyla (ortanca 0,933; seyrek durumda 0,50–0,94) uyumlu.
- **NRA'nın sahipleriyle** kapsama daha düşük, özellikle `DIRECT`'te (0,71'e karşı 0,83–0,87). Öğrenme sürdükçe karşılaşmaların sahibi ebeveyn ve çocuk arasında kayabiliyor; denetim noktasındaki birlikte görülme yapısı sonraki sahnelerdekiyle aynı kalmıyor. `SUBTREE` ebeveyn ve çocuğu birlikte saydığı için bu kaymadan daha az etkileniyor.
- **KMV özetinin etkisi** küçük ama görünür: 1.000. sahnede yoğun çiftlerde 0,918'den 0,887'ye. 200. sahnede özetler kesin olduğu için fark yok.
- Formül ve şartname değiştirilmedi; ölçüm yalnızca raporlandı.
- **Düzeltme.** Bu bölümün ilk halinde `DIRECT` satırları ata-torun çiftlerini de içeriyordu. 11.2'ye göre bu çiftler için çağrışım hesaplanmaz ve üretimdeki `recall._direct` onları zaten dışlıyor. Sonraki deney kolunun tutarlılık sınaması (`test_same_setup_as_coverage_experiment`) farkı yakaladı. `nra/coverage.py` düzeltildi ve ölçüm yeniden koşuldu. Yukarıdaki `DIRECT` satırları düzeltilmiş değerlerdir (toplamlar 0,708 → 0,710 ve 0,715 → 0,715; gerçek kategoride 0,833 → 0,833 ve 0,866 → 0,869). `SUBTREE` satırları değişmedi.

#### 9.9.1 Lift sınırı için üç yöntem: ayrı deney kolu (yalnızca geliştirme dünyaları)

Kullanıcının kararıyla açılan ayrı deney kolu (`nra/lift_bounds.py`, `results/lift_bounds/`). Üretimdeki formül (`nra.recall.lift_lcb`), `Config`, şartname ve sınama dünyaları değişmedi. Amaç aynı kod ve aynı veride farklı lift güven sınırlarının kapsamayı, çağrışım sıralamasını ve hatırlama doğruluğunu nasıl değiştirdiğini ölçmek; bir yöntemi "kazanan" ilan etmek değil.

**Yöntemler** (A hatırlamayı başlatan kavram; değerlendirme birimi sıralı çift):

- **CUR:** dondurulmuş 0.1.0 formülü.
- **CP:** Clopper–Pearson birleşik sınır, L⁻ = CP_alt(n_AB, n_A; 0,025) / CP_üst(n_B, N; 0,025).
- **BOOT:** 2×2 tablodan çok terimli (sahne düzeyine eşdeğer) bootstrap; B = 1.000, tohumlu, düzeltmesiz lift*; LCB = %5 yüzdelik.

**Çift seçimleri:**
- **önceden:** akıştan önce sabitlenen bütün ata-torun olmayan çiftler (n_AB = 0 dahil).
- **sistem:** denetim noktasında çağrışım bağlantısı olan çiftler (n_AB ≥ 1; hatırlamanın değerlendireceği adaylar).

Düzen 9.9 ile aynı: 4 geliştirme tohumu, 20.000 sahne, denetim noktaları 200 ve 1.000, referans lift yalnızca sonraki sahnelerden. CUR'un "sistem" seçimindeki kapsaması 9.9'daki ölçümle birebir aynı çıkıyor.

**Ölçüler.**
- Kapsama: LCB ≤ referans lift. "ref > 0" sütunu yalnızca referansı pozitif çiftleri sayar.
- FPR = P(LCB > 1 | ref ≤ 1); FDR = P(ref ≤ 1 | LCB > 1).
- Sıkılık: ref > 0 çiftlerde ortanca LCB / ref.
- Sıralama: n_A ≥ 5 olan her A için yöntemin LCB'ye göre ilk 5'i ile referans lifte göre ilk 5'inin örtüşmesi ve ilk 5'te ref > 1 payı.
- Hatırlama doğruluğu: ilk 5'te "gerçekten ilişkili" olanların payı. Gerçekten ilişkili: iki kavramın gerçek kategorileri (`SUBTREE`'de alt ağlarındaki kategoriler) üreteçte en az bir temayı paylaşıyor. Bu tanım yalnızca bu deney içindir; şartnamede hatırlama kalitesi ölçütü yoktur ve bilgi NRA'ya verilmez.

**1.000. sahne, tohum ortalamaları** (200. sahne ve dilim tabloları `results/lift_bounds/summary.md`'de):

| sahip · mod | yöntem | seçim | kapsama | kapsama (ref>0) | FPR | FDR | sıkılık | ilk-5 örtüşme | ilk-5 ref>1 | ilk-5 ilişkili |
|---|---|---|---|---|---|---|---|---|---|---|
| NRA · DIRECT | CUR | önceden | 0,269 | 0,746 | 0,296 | 0,673 | 0,581 | 0,422 | 0,660 | 0,526 |
| | CP | önceden | 0,991 | 0,988 | 0,001 | 0,016 | 0,000 | 0,494 | 0,944 | 0,818 |
| | BOOT | önceden | 0,990 | 0,973 | 0,002 | 0,024 | 0,000 | 0,475 | 0,876 | 0,777 |
| | CUR | sistem | 0,718 | 0,739 | 0,194 | 0,099 | 0,717 | 0,684 | 0,922 | 0,734 |
| | CP | sistem | 0,946 | 0,973 | 0,014 | 0,016 | 0,222 | 0,650 | 0,944 | 0,818 |
| | BOOT | sistem | 0,938 | 0,937 | 0,025 | 0,024 | 0,146 | 0,633 | 0,916 | 0,806 |
| NRA · SUBTREE | CUR | önceden | 0,412 | 0,855 | 0,174 | 0,471 | 0,708 | 0,563 | 0,855 | 0,810 |
| | CP | önceden | 0,994 | 0,994 | 0,000 | 0,001 | 0,278 | 0,517 | 0,983 | 0,976 |
| | BOOT | önceden | 0,982 | 0,964 | 0,001 | 0,005 | 0,348 | 0,579 | 0,986 | 0,968 |
| | CUR | sistem | 0,862 | 0,870 | 0,021 | 0,025 | 0,760 | 0,745 | 0,990 | 0,937 |
| | CP | sistem | 0,982 | 0,991 | 0,001 | 0,001 | 0,446 | 0,623 | 0,983 | 0,976 |
| | BOOT | sistem | 0,949 | 0,949 | 0,003 | 0,005 | 0,634 | 0,691 | 0,988 | 0,968 |
| gerçek kategori · DIRECT | CUR | önceden | 0,203 | 0,883 | 0,102 | 0,391 | 0,605 | 0,649 | 0,843 | 0,848 |
| | CP | önceden | 0,999 | 0,998 | 0,000 | 0,000 | 0,190 | 0,629 | 0,988 | 0,997 |
| | BOOT | önceden | 0,992 | 0,967 | 0,000 | 0,002 | 0,185 | 0,619 | 0,944 | 0,953 |
| | CUR | sistem | 0,869 | 0,870 | 0,073 | 0,019 | 0,684 | 0,796 | 0,990 | 1,000 |
| | CP | sistem | 0,997 | 0,998 | 0,000 | 0,000 | 0,293 | 0,709 | 0,991 | 1,000 |
| | BOOT | sistem | 0,958 | 0,958 | 0,007 | 0,002 | 0,459 | 0,724 | 0,986 | 1,000 |
| gerçek kategori · SUBTREE | CUR | önceden | 0,445 | 0,914 | 0,032 | 0,117 | 0,720 | 0,718 | 0,947 | 0,948 |
| | CP | önceden | 0,999 | 0,998 | 0,000 | 0,000 | 0,414 | 0,623 | 0,988 | 1,000 |
| | BOOT | önceden | 0,982 | 0,964 | 0,001 | 0,003 | 0,595 | 0,700 | 0,999 | 1,000 |
| | CUR | sistem | 0,911 | 0,911 | 0,007 | 0,008 | 0,749 | 0,774 | 0,999 | 1,000 |
| | CP | sistem | 0,998 | 0,998 | 0,000 | 0,000 | 0,462 | 0,653 | 0,988 | 1,000 |
| | BOOT | sistem | 0,959 | 0,959 | 0,002 | 0,003 | 0,657 | 0,736 | 0,999 | 1,000 |

Referans sıralamanın kendi "ilişkili" payı (bağlam için):

| sahip · mod | önceden | sistem |
|---|---|---|
| NRA · DIRECT | 0,608 | 0,720 |
| NRA · SUBTREE | 0,790 | 0,928 |
| gerçek kategori | 1,000 | 1,000 |

Gerçek kategoride n_AB ≥ 1 olan her çift zaten bir temayı paylaştığı için "sistem" satırlarında ilişkili payı her yöntemde 1'dir; ayırt edici değildir.

**Kapsama, n_AB dilimlerine göre** (NRA · DIRECT · 1.000. sahne; havuzlanmış, parantezde sıralı çift sayısı). "sistem" seçimi, "önceden" seçimin n_AB ≥ 1 dilimleriyle aynı çiftlerdir; seçimin etkisi yalnızca n_AB = 0 diliminin dışarıda kalmasıdır.

| yöntem | n_AB = 0 | 1 | 2 | 3 | 4–5 | 6–10 | ≥ 11 |
|---|---|---|---|---|---|---|---|
| CUR | 0,187 (29368) | 0,611 (1762) | 0,699 (772) | 0,749 (486) | 0,708 (664) | 0,773 (830) | 0,852 (976) |
| CP | 1,000 | 0,913 | 0,957 | 0,938 | 0,949 | 0,951 | 0,982 |
| BOOT | 1,000 | 1,000 | 1,000 | 0,934 | 0,889 | 0,858 | 0,879 |

**Okuma** (kazanan ilan edilmiyor; yalnızca gözlemler):

- **Ön denetimle uyum.** Gerçek kategori satırları yapay tablolarla kabaca uyuşuyor:
  - CP her yerde ≥ 0,99.
  - BOOT seyrekte (n_AB ≤ 2) LCB = 0, dolayısıyla kapsama 1; yoğunda (≥ 11) 0,93–0,95.
  - CUR seçili çiftlerde 0,87–0,91.
  - Bir fark var: CUR'un "önceden" seçimdeki toplam kapsaması 0,20–0,45, ön denetimdeki 0,82–0,97'nin çok altında. Nedeni, önceden seçilen çiftlerin çoğunun hiç ortak teması olmayan ve referans lift'i 0 olan çiftler olması (n_AB = 0 dilimi: 15–29 bin sıralı çift). CUR'un 0,5 düzeltmesi bunlara her zaman pozitif bir sınır veriyor. Yapay tablolarda bu tür çift yoktu. Ref > 0 çiftlerle sınırlanınca CUR 0,88–0,91 (gerçek kategori), ön denetimin alt yarısıyla uyumlu.
- **Yanlış olumlu.** CUR, "önceden" seçimde hiç birlikte görülmemiş seyrek çiftlere bile LCB > 1 verebiliyor (FDR 0,12–0,67 arasında). "Sistem" seçiminde bu çiftler aday olmadığı için FDR 0,01–0,10. CP ve BOOT'ta FPR ve FDR ≤ 0,025.
- **Sıkılık.** Sıkılık–kapsama çatışması belirgin: CUR en sıkı (0,58–0,76) ama nominal kapsamanın altında. CP en gevşek (seyrekte LCB ≈ 0; ortanca 0,00–0,46). BOOT arada (0,00–0,66).
- **Sıralama ve hatırlama.** NRA sahipleriyle "sistem" seçiminde CUR'un ilk 5'i referans sıralamayla en çok örtüşüyor (0,68 / 0,75). CP ve BOOT'un ilk 5'inde gerçekten ilişkili kavram payı daha yüksek (DIRECT: 0,82 ve 0,81'e karşı 0,73). Referans sıralamanın kendi ilişkili payı 0,72; seyrek ama yüksek lift'li çiftleri öne alıyor.
- **NRA sahipleri.** Kanonik sahipler öğrenme sürdükçe kaydığından (9.9) CP ve BOOT'un "sistem" kapsaması da gerçek kategoridekinden düşük (DIRECT'te 0,95 ve 0,94).


### 9.10 Birincil hipotez (Bölüm 15.1) açısından değerlendirme

| Hedef | Sonuç |
|---|---|
| Kesin arama: tam aramayla aynı sonuç | **Sağlandı**: 6100 / 6100 sorgu, kurulmuş ve öğrenilmiş graflarda |
| Kesin arama: daha az ziyaret | **Sağlandı**: tam aramanın %6,4–8,8'i |
| Ziyaret ve mesajda doğrusal altı büyüme | **Zayıf**: α = 0,94 ± 0,07 (ziyaret), 0,95 ± 0,07 (mesaj); yerel eğim 1'e yaklaşıyor. Aynı protokol kahin sınırla α ≈ 0,32 verir; darboğaz zarf temsili |
| Kontrol mesajı maliyeti (15.2: birincil ölçümün parçası) | **Olumsuz**: atlama ziyaretten hızlı büyüyor. Birleştirmesiz α = 1,13 ± 0,08 (doğrusalın üstünde; 10.000 kavramda ~5.800 atlama/sorgu); tam birleştirmeyle α = 1,00 ± 0,08 (yaklaşık doğrusal; ~2.900) |
| Bütçeli arama: ≥ %95 Recall@1, daha düşük maliyet | **Üretim kolunda sağlanmadı**: %95'e ulaşan her ayar kesin rejim kadar ya da daha pahalı. Ayrı deney kolunda (9.2.1) fonksiyonel zarf + en iyi dal önce ile 10.000 kavramda bütçe 128, ~82 ziyaret; ama `best_first` 7.3'e aykırı |
| "Artımlı olarak oluşturulmuş kavram grafında" | **Kısmen sınandı**: öğrenilmiş graflar en çok ~145 kavrama ulaştı; 1.000 ve 10.000 ölçeği yalnızca kurulmuş graflarda ölçüldü |

Bu deneylerde birincil hipotez güçlü biçimiyle desteklenmedi. Kesinlik sağlanıyor ve tam aramadan çok daha az düğüm ziyaret ediliyor. Ancak ziyaret büyümesi doğrusala yakın, röleyle taşınan kontrol mesajlarının atlama maliyeti ziyaretten hızlı büyüyor (birleştirmesiz doğrusalın üstünde, tam birleştirmeyle yaklaşık doğrusal), bütçeli rejim tasarruf sağlamıyor ve artımlı öğrenme sınanan ölçeklere ulaşmıyor. Şartnamenin de belirttiği gibi (1.2/5), bu geçerli bir deney sonucudur.

---

## 10. Disiplin (Bölüm 15.5)

1. **Geliştirme ve sınama ayrı.** Parametreler yalnızca geliştirme dünyalarında seçildi: tohum 1000–1003, 100 kategorili, 10.000 karşılaşma. Bütün sınama dünyaları farklı tohumlar (≥ 2000) ve dolayısıyla farklı kavram envanterleri kullanır. Birim sınamalarının küçük dünyaları da ayrı tohumlardadır (3001–7003).
2. **Önceden yazılan seçim ölçütü:** DCR'si taban yapılandırmayı aşmayanlar arasında en yüksek gerçek kategori doğruluğu (b, katı).
3. **Izgara günlüğü** (`results/dev_tuning/summary.txt`; dört tohum ortalaması). İlk iki ızgara eski kod sürümleriyle koşuldu (BIC ve havuz tazeleme sonradan eklendi):

| Izgara | Kod | Denenen | Sonuç |
|---|---|---|---|
| grid | ilk sürüm | `max_candidates_per_host=1`, δ_birleş 0,05, T 4, s_min 1,0 | DCR 0,58–0,60; anlamlı fark yok |
| grid2 | + BIC ile K seçimi | δ_iniş 0,2, s_min 0,75, birleştirme kotası 16 | DCR 0,60–0,63 |
| grid3 | + havuz tazeleme | aynı değişkenler | DCR 0,54–0,56 |
| grid4 | + havuz tazeleme | n_aday 20, K üst sınırı 6/3, δ_ayır 0,2, T 8 | **K 6/3 seçildi**: DCR 0,513, doğruluk 0,428 (taban: 0,550 / 0,406) |
| grid5 | sorgu kimliği düzeltmesinden sonra grid4'ün tekrarı | aynı | Birebir aynı sonuçlar; seçim değişmedi |

4. **Donduruldu.** `Params` değerleri baştan akıl yürütmeyle konmuştu (κ = 4, T_tanı = 6, s_min = 1,5, δ_iniş = 1,0, δ_ayır = 0,05, δ_birleş = 0,02/0,02, n_aday = 10, n_min = 30, pencere 400, bekleme 1.000, tetik 50, `index_capacity` = 8, kısayol 2, rezervuar 64). Izgaradaki alternatiflerin hiçbiri seçim ölçütünü iyileştirmediği için korundular. Geliştirmede değişen yalnızca `Impl` tarafıdır: BIC'li K seçimi (üst sınır 6/3) ve havuz tazeleme. 0.1.0 geçişi öğrenme davranışını değiştirmedi (kanonik sahip kuralı rc1 uygulamasındaki kararla aynı); bu yüzden ayarlar yeniden seçilmedi. Sınama sonuçları kötü çıktığında hiçbir parametre sınama dünyasında yeniden ayarlanmadı.
5. **Birden çok tohum, belirsizlik ve başarısızlıklar** tablolarda ortalama ± tohumlar arası standart sapma olarak verildi. Başarısız iş yok.
6. **Sonradan eklenen ölçümler ve yeniden koşulanlar.** Başlatan oturumun ilettiği dört eksik için:
   - Lift kapsaması yalnızca geliştirme dünyalarında (tohum 1000–1003) koşuldu (`results/coverage/`).
   - Tam birleştirmeli atlama sayımı, 15 kurulmuş sınama yapılandırmasında yalnızca kesin rejim sorgularıyla ölçüldü (`results/hops_merged/`). Bu bir sayımdır, ayar değildir: birleştirmesiz atlama ve ziyaret değerleri `results/run_full/` ile birebir aynı çıktı.
   - Tanıma ve öğrenme davranışının değişmediğini doğrulamak için `constructed_1000_2000` ve `learned_100_2000_10000` işleri şimdiki kodla yeniden koşuldu ve saklanan JSON'la karşılaştırıldı. Süre alanları ve yeni `hops_merged` alanları dışında **0 fark** çıktı.
   - `results/run_full/` yeniden koşulmadı; oradaki sayılar değişmedi.
   - Arama çekirdeği kolunda G ve toplu boyut yalnızca geliştirme tohumlarında (1000–1003) seçildi ve 13:20'de dondurulup rapora yazıldı. Sınama yalnızca YENİ tohumlarda (3000–3004) yapıldı. 2000–2004 tohumları "görülmüş" olarak yalnızca eski tablolarla karşılaştırmada kullanıldı. `Params` değerlerine dokunulmadı.
   - Üç sınır yöntemi deney kolu yalnızca geliştirme dünyalarında koşuldu (`results/lift_bounds/`). Ardından `nra/coverage.py`'deki ata-torun düzeltmesiyle kapsama ölçümü yeniden koşuldu (9.9). Bu kolun sonunda da `constructed_1000_2000` ve `learned_100_2000_10000` yeniden koşuldu; saklanan JSON'la yine **0 fark** çıktı.
   - Zarf güncelleme deney kolunda (9.2.2) tanımlar ve ölçüt 15:40'ta rapora yazıldı. Politika ve yük türü yalnızca geliştirme tohumlarında (1000–1003) seçildi ve 16:05'te donduruldu. Sınama YENİ tohumlarda (4000–4004) bir kez koşuldu; 2000–2004 ve 3000–3004 bu işte kullanılmadı. `Params` değerlerine ve arama kolunun donmuş seçimlerine (G = 128, b = 8) dokunulmadı. Kolun sonunda `constructed_1000_2000` ve `learned_100_2000_10000` yeniden koşuldu; saklanan JSON'la yine **0 fark** çıktı.
7. **Ayıklanan bir hata.** İlk tam koşuda, aynı grafı paylaşan ikinci bir `System` nesnesinin (bütçeli karşılaştırma) ve ENTRY havuz tazelemenin sorgu numaralarını 1'den yeniden başlattığı bulundu. Düğümün "bu sorguyu gördüm" denetimi bu yüzden bazen yanlış `ALREADY_VISITED` üretiyordu. Kesin rejim eşdeğerliği etkilenmemişti; bütçeli tablolar ve s_min=0 bileşen çıkarması etkilenmişti. Sayaç graf durumuna taşındı, bir regresyon sınaması eklendi (`test_shared_state_query_ids_never_collide`) ve bütün deneyler yeniden koşuldu. Bu raporda yalnızca düzeltilmiş ve 0.1.0'a taşınmış kodun sayıları vardır.

---

## 11. Sınırlar, yapılmayanlar ve sonraki adımlar

**Kapsam dışı bırakılanlar (görev tanımı gereği):** COBWEB/CLASSIT ve HNSW tabanları, embedding deneyi, Bölüm 1.4'ün kapsam dışı maddeleri (çok robot, çok duyu, mesaj kaybı, unutma, yumuşak güncelleme…).

**Bu çalışmada yapılmayanlar:**

- 10.000 kavramlık graf yalnızca kurulmuş graf olarak ölçüldü. Öğrenilmiş graflar 40.000 karşılaşmada ~90–145 kavrama ulaştı; öğrenilmiş grafta 1.000 ya da 10.000 kavram ölçeğine erişilemedi.
- Birleştirme aday çiftinin ikinci kaynağı (denetim aramasının farklı dallarda aynı karşılaşmalara aday bulması) yalnızca rakip sayacını besler; ayrı bir öneri yolu yok.
- Kontrol mesajlarının tam birleştirmesi protokolde uygulanmadı; yalnızca ikinci bir sayım olarak ölçüldü (Bölüm 9.1).
- Fonksiyonel zarfın öğrenme sırasında güncellenmesi ayrı deney kolunda ölçüldü (9.2.2). Kalan sınırlar: üretim kolu yalnızca olduğu gibi ölçüldü (kutuya tembel politika yok), öğrenilmiş grafta yalnızca yaklaşık 90 kavram var, yük modeli basit ve mesaj kaybı yok.
- Şema sürümleri arası dönüştürme uygulanmadı (tek şema sürümü).
- Yeniden ebeveynleme operatörü şartnamede tanımlı değil; düşük güvenli özelleşme bağlantıları yalnızca sayılır (`weak_specialization_links`).
- Lift LCB kapsaması yalnızca 100 kategorili geliştirme dünyalarında, iki denetim noktasında (200 ve 1.000 sahne) ölçüldü (Bölüm 9.9).
- Mesaj ve atlama sayıları mantıksaldır; gerçek ağ gecikmesi ya da paralellik modellenmedi.

**Önerilen sonraki adımlar** (her biri ayrı bir karar gerektirir):

1. **Daha sıkı ama güvenli zarf.** Boyut boyut kutu yerine (μ, s, ν) birlikte, örneğin alt kutuların birleşimi ya da çocuk başına ayrı kutular. Kahin sınır tanısı protokolün kendisinin güçlü biçimde doğrusal altı ölçeklenebildiğini gösteriyor; birincil hipotezin bundan sonraki sınaması bu temsile bağlı.
   - *Ölçüm notu.* "Çocuk başına ayrı kutular" yolunu başlatan oturum bağımsız olarak ölçtü (10.000 kavram, görülmüş tohumlar). Bir düzey 463 ziyaret (α 0,96), iki düzey 317 (α 0,91); yerel hesap 2,7 ve 5,2 kat. Üssü düzeltmiyor; izlenmedi.
   - Bunun yerine bölmeli fonksiyonel zarf ve en iyi dal önce sırası ayrı deney kolunda uygulanıp ölçüldü (Bölüm 9.2.1).
2. **Bütçeli modda en-iyi-önce sıralama ve kaldığı yerden yineleme.** Şimdiki düzey düzey kesme ve baştan yineleme, %95 Recall@1 için kesin rejimden ucuz bir ayar bırakmıyor.
3. **Kontrol mesajlarının röle birleştirmesi protokolde.** Tam birleştirme atlama büyümesini doğrusalın üstünden yaklaşık doğrusala indiriyor (Bölüm 9.1); yine de ziyaretten hızlı.
4. **Öğrenme için ölçeğe uygun geliştirme dünyası.** 1.000 kategorili bir geliştirme dünyasında δ_ayır, aday kotası ve ENTRY havuz kotasının ayrı kalibrasyonu (16.2 "nadir alt kavram"). Erken dönemde geniş `p_0`'a karşı doğan kirli kök kavramlar için şartnamede bir mekanizma yok (unutma kapsam dışı).

---

## 12. rc1'den 0.1.0'a geçiş kaydı ve kalan çelişkiler

Kodun ilk hali rc1'e göre yazılmıştı. Şartname 0.1.0'da dondurulunca (değişiklik geçmişine göre hükümlerin içeriği rc2 ile aynı) kod aşağıdaki gibi taşındı. Bütün sınamalar ve deneyler 0.1.0 koduyla yeniden koşuldu.

| 0.1.0 hükmü | rc1 kodunda | 0.1.0 kodunda | Sonuçlara etkisi |
|---|---|---|---|
| Adlar: `exclusive_stats`, `aggregate_stats`, `canonical_owner`, `episode_capacity`, `first_encounters_reserved` (3.3, 7.5, 13) | `own`, `subtree`, `assignment`, `episode_quota`, `k_first` | 0.1.0 adları | Yok (yalnızca ad) |
| Kanonik sahip ve tek sayım (8.1, 8.2) | Belirsiz bölgede MSCA + atalar ve deterministik sıralama, belirsizlik kararı olarak (eski B-11, B-20) | Aynı kural, artık hüküm; sahibin atası olmayan ortak atalar sayaçla raporlanıyor | Öğrenme sonuçları değişmedi |
| Kontrol mesajlarının taşınması ve atlamalar (6.1, 6.3, 7.3; 15.2) | Mantıksal mesajlar doğrudan teslim; atlama sayılmıyordu | Röle yolları ve atlama sayısı; mesaj ve atlama ayrı raporlanıyor | Yeni ölçü: atlama (Bölüm 9.1). Ziyaret, mesaj ve kesinlik değişmedi |
| Lift LCB (11.2): 2×2 tablo, SE son terimi (2L−1)/N', z = 1,645 tek taraflı; güven düzeyi parametre değil | rc1 formülü, `Params.z = 1,96` | 0.1.0 formülü, `LIFT_Z = 1.645`; `Params.z` kaldırıldı | Yalnızca hatırlama sıralaması |
| İki sorgu modu `DIRECT` / `SUBTREE`, `aggregate_scene_count` (3.3, 8.3, 11.2) | Yalnızca owner düzeyi sayaçlar | İki mod; düğümde `aggregate_scene_count`; `SUBTREE` tekilleştirmesi KMV özetiyle; ata-torun çifti dışlanıyor; yanıt modu belirtiyor | Hatırlama |
| Olay belleği (11.3): şaşırtıcılık model sürümüyle; birleşen kavramın ilk olayları eski kimlikle arşivde | Sürüm yok; olaylar kalan kavrama taşınıp kota ile eleniyordu | Sürüm saklanıyor; arşiv `ids.archive`; eski kimlikten erişim | Olay hatırlaması |
| Deney koşullarına çok ebeveynli graf (15.4) | Kurulmuş graflarda %5 ek ebeveyn zaten vardı | Aynı; ayrıca %25 ek ebeveynli grafta çevrimiçi öğrenme sınaması | Yok |
| Tek lift formülü; güven düzeyi parametre değil (11.2, 13) | — | Taşımanın ilk halinde karşılaştırma için bırakılan "rc1" seçeneği üretim kodundan çıkarıldı; `Config` onu `NotImplementedError` ile reddediyor. `Section14` takma adı kaldırıldı | Yok |

**Kalan çelişkiler ve yorumlar** (şartname değiştirilmedi):

1. **`ALREADY_VISITED`'in hedefi.** 6.3 "gönderene, geldiği bağlantıdan" diyor; ama toplayıcının düzeyi kapatması için yanıtı öğrenmesi gerekiyor. Mantıksal hedef toplayıcı olarak bırakıldı ve atlama "gönderene 1 + gönderenden toplayıcıya röle" olarak sayıldı (B-3). Varsayılan ayarda bu mesaj hiç oluşmuyor.
2. **`EVALUATE`/`CONFIRM`'un anlamsal yola nereden girdiği** tanımlı değil; toplayıcıdan b'ye yürütme yolu, oradan anlamsal bağlantılar seçildi (B-11).
3. **Yapısal değişiklikten sonra `aggregate_scene_count`.** 8.2, `aggregate_stats`'ın yeni graf üzerinde yeniden türetilmesini istiyor. Sahne sayısı için bu, kavram başına sabit bellekle (10.2) ancak özetle ve gerektiğinde yaklaşık yapılabiliyor (B-24).
4. **Sahiplik taşınınca sahne sayaçları** tanımlı değil; sahne kapanışındaki sahipliğe göre bırakıldı (B-23).

**Sonradan giderilen eksikler** (başlatan oturumun ilettiği ve kullanıcının onayladığı dört madde; davranış değişmedi):

| Eksik | Yapılan | Yer |
|---|---|---|
| 1. `M` birden çok elemanlıyken kanonik sahip sınanmıyordu; çevrimiçi `learn` yolu çok ebeveynli grafta sınanmıyordu | Elle verilmiş kanıtlarla beş kalıcı sınama (a–e) ve %25 ek ebeveynli grafta `observe` + tam INV-7 sınaması; kodda değişiklik gerekmedi | `tests/test_v010.py` (Bölüm 7) |
| 2. Eski rc1 lift formülü seçilebiliyordu | "rc1" seçeneği üretim kodundan çıkarıldı; `Config(rules=ApprovedRules(lift_interval="rc1"))` ve `lift_lcb(rule="rc1")` `NotImplementedError` veriyor; `Section14` takma adı kaldırıldı. Eski formülle karşılaştırma yalnızca sınama dosyasında yerel olarak duruyor | `nra/config.py`, `nra/recall.py`, `nra/__init__.py`, `tests/test_components.py` |
| 3. 11.2'nin istediği kapsama ölçümü yapılmamıştı | Geliştirme dünyalarında iki mod ve dört n_AB diliminde ölçüldü; sistemin özet kestirimi ve durağan "gerçek kategori" tanısı eklendi | `nra/coverage.py`, `results/coverage/`, Bölüm 9.9 |
| 4. Atlama bulgusu tek sayımla veriliyordu | Tam birleştirmeli ikinci sayım eklendi (yalnızca sayım; dondurulmuş varsayılan aynı); iki sayım yan yana raporlandı ve ifade düzeltildi | `nra/recognition.py`, `nra/messages.py`, `results/hops_merged/`, Bölüm 9.1 |

**16 Kasım 2026 düzeltmeleri** (başlatan oturumun bağımsız denetiminde bulunan iki madde; kod, saklanan sonuçlar ve hüküm değişmedi):

| Yanlış | Yapılan | Yer |
|---|---|---|
| 5. 9.2.2 "birleşme hiç oluşmadı; birleşmeden sonraki güvenlik yalnızca birim sınamasında sınandı" diyordu. S2'nin beş sınama tohumunda 7 birleştirme olmuştu; sayı saklanan satırların `structural_ops` alanına yazılmadığı için görülmemişti | İki cümle düzeltildi, yapısal işlem listesine birleştirme eklendi (7; sonradan ayrı sayıldı, saklanan satırlardaki kavram = doğum + terfi − birleştirme eşitliğiyle de tutuyor). Birleştirmeler denetlenen 925 yapısal sürümün içindedir: 0 ihlal. Özetteki ve "Okuma"daki güvenlik cümlelerine birleştirme eklendi | Bölüm 1 (madde 9), Bölüm 9.2.2 ("Denetimler", "Okuma", "Sınırlar"); `bagimsiz_denetim/verify_envdyn_merges.py` |
| 6. 9.2.2 fark modeliyle sayılan `PROTOTYPE_UPDATE`'in üretimin sayacına S2'de de eşit olduğunu söylüyordu. S2'de tohum tohum eşit değil; yalnızca beş tohumun toplamı aynı | Cümle yeniden yazıldı (S1'de tohum tohum eşit; önceden yazılan koşul yalnızca S1 içindi). S2'deki tohum başına 1–3 mesajlık farkın kaynağı geliştirme tohumlarında sürüm sürüm izlendi ve yazıldı; sınama tohumları yeniden koşulmadı | Bölüm 9.2.2 ("Denetimler") |
