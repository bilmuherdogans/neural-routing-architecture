# Şartname ve Değişmezler

NRA'nın davranışı, kodla birlikte yürüyen yazılı bir teknik şartnameyle (sözleşme) tanımlanır. Yürürlükteki sürüm **0.1.0**'dır ve 15 Kasım 2026'da dondurulmuştur ([`docs/spec/nra-v0.1-specification.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/spec/nra-v0.1-specification.tr.md)). Bu sayfa şartnamenin yapısını, temel tanımlarını ve parametrelerini, simülasyonda her biri otomatik sınanan **15 değişmezi** (INV-1 … INV-15), **dondurulmamış 0.2 taslağının** durumunu ve şartnamede bir hükmün nasıl kesinleştiğini özetler. Şartname kendisi için de açık bir sınır koyar: mimarinin kendi içinde tanımlı ve simülasyona aktarılabilir olduğunu iddia eder; ölçeklenebilirliğin, öğrenme başarısının, bilimsel özgünlüğün ya da beynin böyle çalıştığının kanıtlandığını iddia etmez. Bu wiki sayfası şartnamenin yerine geçmez; çelişki olursa şartname metni geçerlidir.

## Belgeler ve sürümler

| Belge | Sürüm ve durum | Ne içerir |
|---|---|---|
| [`nra-v0.1-specification.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/spec/nra-v0.1-specification.tr.md) | **0.1.0, dondurulmuş** (15 Kasım 2026) | Yürürlükteki şartname. Simülasyon (`src/nra/`) ve sınamalar (`tests/`) bu sürüme göre yazılmıştır (`nra.config.SPEC_VERSION = "0.1.0"`) |
| [`nra-v0.2-specification-draft.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/spec/nra-v0.2-specification-draft.tr.md) | **0.2.0-rc4, taslak; dondurulmadı** (22 Kasım 2026) | 0.1.0 gövdesi aynen + Bölüm 14'te onaylanmış ve onay bekleyen maddeler |
| [`v0.2-improvement-proposal.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/reports/v0.2-improvement-proposal.tr.md) | Onaylandı ve uygulandı (22 Kasım 2026) | P1–P6 önerileri, kabul ölçütleri, final sınama sonuçları |
| [`v0.1-simulation-report.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/reports/v0.1-simulation-report.tr.md) | 0.1.0'a göre | Şartnamenin koda çevrilmesi, belirsiz noktalarda verilen kararlar, ölçümler |
| [`src/comparison/PROTOKOL.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/PROTOKOL.md) | Onaylandı (16 Kasım 2026) | Şartname 15.3'teki karşılaştırma tabanlarının nasıl koşulacağı |

## Şartnamenin yapısı (0.1.0)

Şartname 20 bölümdür. Bölüm 17'de "uygulama seçimi" olarak işaretlenen yerler dışında her cümle sözleşme hükmüdür.

| Bölüm | Konu | Özü |
|---|---|---|
| 1 | Amaç ve kapsam | Altı temel ilke; karar seviyeleri (ilke, koşul, hipotez); v0.1 kapsamı (tek robot, tek `ENTRY`, tek duyu: görme, durağan nesneler, kayıpsız ve deterministik tek süreçli simülasyon, kavram başına tek bileşen); terimler |
| 2 | Algılama arayüzü | NRA ham görüntü işlemez; algılayıcı her karşılaşma için sabit uzunluklu bir özellik vektörü ve `known_mask` üretir. **Bilinmeyen sıfır değildir** |
| 3 | Düğümler, kimlik ve statü | `ENTRY`, `BACKGROUND`, `CONCEPT`, `INDEX`, `CANDIDATE`; düz, anlamsız ve kalıcı kimlik; `MERGED_INTO` |
| 4 | Bağlantılar ve sayaçlar | Özelleşme, çağrışım, dizin ve kısayol bağlantıları; her bağlantı iki sayaç (deneme, başarı) |
| 5 | Olasılık modeli ve kanıt | Kavram başına tek kanonik öngörü dağılımı; kanıt bir log-olabilirlik oranıdır |
| 6 | Mesajlaşma sözleşmesi | Mesaj başlığı, on mesaj tipi, sorgu durumları; mesaj ve atlama sayıları ayrı raporlanır |
| 7 | Tanıma | Zarf ve güvenli üst sınır, düzey düzey sorgu akışı, budama, sonuç seçimi, iki arama rejimi (kesin, bütçeli) |
| 8 | Hızlı öğrenme | Üç bölgeli kural; kanonik sahip ve tek sayım; sayaç güncellemeleri |
| 9 | Yapısal pekiştirme | Tek ölçü (log-öngörü kazancı); doğum ve bölme, birleştirme, `INDEX` kurulması ve terfisi |
| 10 | Bellek | Dört parça: kavram istatistikleri, etkin örnek, korunan kanıt deposu, olay belleği |
| 11 | Hatırlama | Çağrışım hatırlaması (`DIRECT` ve `SUBTREE` modları, lift'in yaklaşık alt güven sınırı) ve olay hatırlaması |
| 12 | Değişmezler | INV-1 … INV-15 (aşağıda) |
| 13 | Parametreler | Ayarlanabilir değerlerin listesi (aşağıda) |
| 14 | Onay kaydı | rc1'de öneri olan altı ayrıntının onay kaydı |
| 15 | Deney protokolü | Birincil hipotez, ölçümler, karşılaştırma tabanları, disiplin |
| 16 | Varsayımlar ve sınırlar | Kanıtlanmamış iddialar, bilinen sınırlar, yenilik hakkında |
| 17 | Uygulama seçimleri | Hüküm olmayan, geliştirme dünyasında seçilip sınamadan önce dondurulan seçimler |
| 18 | Önceki çalışmalar | Kaynakların doğrulanma durumu |
| 19 | İzlenebilirlik | Q1–Q38 karar turlarının bölümlere eşlenmesi |
| 20 | Sürüm ve değişiklik kuralı | Sürümleme ve onay kuralı |

### Altı temel ilke (Bölüm 1.2)

1. Kimlik, anlam ve erişim ayrıdır.
2. Erişim dağıtıktır: yapılı mesajlar, güvenli üst sınırlar ve sınırlı yerel tablolar; merkezi bir kavram tablosu yoktur.
3. Öğrenme iki hızlıdır: karşılaşmalar yerel istatistikleri günceller; yapısal değişiklikler bağımsız kanıtla sınanır.
4. Bellek seçicidir.
5. Başarı deneyle belirlenir; NRA'nın mevcut yöntemlerden iyi çıkmaması da geçerli bir deney sonucudur.
6. Anlamsal ilişki, yönlendirme ilişkisi ve istatistiksel sahiplik aynı bağlantıya ya da aynı sayaca yüklenmez.

## Temel tanımlar

### Düğüm türleri (Bölüm 3.1)

| Tür | Görev | Kavram mı | Kimlik alanı |
|---|---|---|---|
| `ENTRY` | Sorguyu başlatır ve toplar; sınırlı bir giriş tablosu tutar | Hayır | `ENTRY-n` |
| `BACKGROUND` | Bütün karşılaşmaların dağılımını (`p_0`) ve toplam sahne sayısını (`N`) tutar | Hayır | Yok |
| `CONCEPT` | Öğrenilmiş kavram; etkin işlem düğümü | Evet | `CONCEPT_n` |
| `INDEX` | Yalnızca yönlendirme; özet zarf taşır, cevap olarak dönmez | Hayır | `INDEX_n` |
| `CANDIDATE` | Deneme süresindeki aday; gölgede değerlendirilir | Henüz değil | `CONCEPT_n` (ayrılmış) |

"Her kavram bir düğümdür; her düğüm kavram değildir." `CONCEPT` düğümünün durumu `exclusive_stats` (doğrudan sahip olduğu karşılaşmalar) ile `aggregate_stats`'ı (kendisi ve bütün benzersiz torunları) ayrı tutar; bu ayrım tek sayım kuralının temelidir.

### Karşılaşma kaydı (Bölüm 2.2)

`observation_id`, `encounter_id`, `scene_id`, `timestamp`, `sensor_type` (v0.1'de `VISION`), `schema_version`, `features`, `known_mask`. Kodda karşılığı `nra.schema.EncounterRecord`'dur; deney düzeneğinin puanlama alanı `true_category` NRA'ya verilmez.

### Kanıt ve üst sınır (Bölüm 5.2 ve 7.2)

```text
E(c, x) = Σ_{k ∈ K_x} [ log p_c(x_k) − log p_0(x_k) ]

U_u(x) = Σ_{k ∈ K_x} [ sup_{θ ∈ Θ_{u,k}} log p(x_k | θ) − log p_0(x_k) ]
Zorunlu özellik:  U_u(x) ≥ max_{c ∈ T_u} E(c, x)
```

- Kanıt, kavrama hangi yoldan gelinirse gelinsin aynıdır. Sürekli boyutlarda Normal-Inverse-Gamma temelli Student-t, ikili boyutlarda Beta-Bernoulli öngörü kullanılır; boyutlar koşullu bağımsız varsayılır (açık varsayım).
- Zarf için "gevşek ama güvenli bir sınır kabul edilir; sıkı ama güvensiz bir sınır kabul edilmez."

### Budama ve sonuç seçimi (Bölüm 7.4 ve 7.5)

```text
u dalı budanır  ⇔  U_u(x) < max( T_tanı , S_best − s_min )
```

Sonuç kaydının alanları: `best_evidence_concept`, `reported_concept`, `reported_alternatives`, `canonical_owner`, `evidence_score`, `rivals`, `execution_path`, `valid_semantic_paths`, `status`. Deterministik sıralama: önce kanıtı yüksek olan, sonra onaylanmış karşılaşması çok olan, sonra kimliği küçük olan. Aynı sonuç seçimi tam aramaya ve bütün karşılaştırma tabanlarına da uygulanır.

### Sorgu durumları (Bölüm 6.4)

| Durum | Anlamı |
|---|---|
| `COMPLETED` | Budanmayan bütün dallar açıldı |
| `PARTIAL_TTL` | Budanmayan bir dal TTL bittiği için açılamadı |
| `PARTIAL_BUDGET` | Budanmayan bir dal bütçe bittiği için açılamadı |
| `NO_MATCH` | Hiçbir kavramın tanıma eşiğini geçemeyeceği sınırlarla gösterildi |

### Üç bölgeli öğrenme (Bölüm 8.1)

| Bölge | Koşul | Güncelleme |
|---|---|---|
| Güçlü | `COMPLETED`, kanıt `T_tanı`'nın üstünde, rakip yok | Kanonik sahip ve bütün anlamsal ataları |
| Belirsiz | Kanıt eşiğin üstünde ama rakip var ya da arama kısmi | Rakiplerin en özgül ortak atası ve ataları; "çözülmemiş" işaretiyle |
| Açıklanamayan | `NO_MATCH` | Hiçbir kavram; karşılaşma `ENTRY` havuzuna gider |

`CONFIRM` sistemin kendi aday seçiminin sonucudur, dış dünyadan gelen doğrulama değildir. Şartname bunun bir sonucunu açıkça yazar: kendinden emin ama yanlış bir tanımayı dış geri bildirim olmadan hiçbir kural yakalayamaz.

### Yapısal pekiştirmenin tek ölçüsü (Bölüm 9.1)

```text
G = (1/N) Σ_t [ log p_ayrı(x_t) − log p_tek(x_t) ]
G > δ_ayır  → ayrı yapı;   G < δ_birleş → birleşik yapı;   arada → mevcut yapı korunur
```

Adayı oluşturan veri ile sınayan veri ayrıdır; kazanç yalnızca aday oluşturulduktan sonra gelen karşılaşmalarda ölçülür. Aday etkinleşene kadar üretim grafına girmez (gölge değerlendirme).

### Lift'in yaklaşık alt güven sınırı (Bölüm 11.2)

```text
Lift(A, B) = ( n_AB · N ) / ( n_A · n_B )
a = n_AB + 0.5;  b = n_A − n_AB + 0.5;  c = n_B − n_AB + 0.5;  d = N − n_A − n_B + n_AB + 0.5;  N' = a+b+c+d
L   = a · N' / ( (a + b) · (a + c) )
SE  = sqrt( 1/a − 1/(a + b) − 1/(a + c) + (2·L − 1)/N' )
LCB = exp( ln L − 1.645 · SE )        tek taraflı %95
```

Şartname bunun "yaklaşık" bir sınır olduğunu ve tutuculuğun garanti edilmediğini yazar. Simülasyon raporu (Bölüm 9.9) geliştirme dünyalarında kapsamanın nominal %95'in altında kaldığını ölçmüştür.

## Parametreler (Bölüm 13)

Şartname parametrelerin listesini ve görevini verir; sayısal değerleri vermez. Bütün parametreler Bölüm 15.5'teki disiplinle ayarlanır ve sınamadan önce dondurulur. Simülasyondaki dondurulmuş değerler [`src/nra/config.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/config.py) içindeki `Params` sınıfındadır; kod yorumuna göre bu değerler yalnızca geliştirme dünyalarında (tohum 1000–1003, 100 kategori, 10.000 karşılaşma) seçilmiş ve 15 Kasım 2026'da dondurulmuştur.

| Şartname | Görevi | Kodda (`Params`) | Dondurulmuş değer |
|---|---|---|---|
| `κ` | Doğum önselinin sözde-sayaç ağırlığı | `kappa` | 4.0 |
| Beta önseli (`α`, `β`) | Bağlantı sayaçlarının yorumu | `link_alpha`, `link_beta` | 1.0, 1.0 |
| `T_tanı` | Tanıma eşiği | `T_recog` | 6.0 (nat) |
| `s_min` | Ayrışma payı | `s_min` | 1.5 |
| `δ_iniş` | Raporlanan özgüllük düzeyi | `delta_descend` | 1.0 |
| `δ_ayır` | Yeni kavramsal ayrımın kabul eşiği | `delta_split` | 0.05 |
| `δ_birleş_görünüm`, `δ_birleş_bağlam` | Birleştirme eşikleri | `delta_merge_view`, `delta_merge_context` | 0.02, 0.02 |
| `n_aday` | Aday önermek için asgari karşılaşma | `n_candidate` | 10 |
| `n_min` | Yapısal karar için asgari sınama karşılaşması | `n_min` | 30 |
| Deneme penceresi | Adayın sınanacağı en çok karşılaşma | `trial_window` | 400 |
| Bekleme süresi | Ters yapısal işlemin yasak olduğu süre | `cooldown` | 1000 |
| Pekiştirme tetiği | Pekiştirmeyi başlatan yeni karşılaşma sayısı | `consolidation_trigger` | 50 |
| `TTL` | Sorgu derinliği | `ttl` | 64 |
| `query_budget` | Sorgu başına en çok düğüm ziyareti | `query_budget`, `budget_growth`, `budget_max` | ∞ (kesin rejim), 2.0, ∞ |
| `index_capacity` | Yönlendirme tablosu üst sınırı | `index_capacity` | 8 |
| Kısayol kotası | `ENTRY` tablosundaki kısayol sayısı | `shortcut_quota` | 2 |
| `reservoir_quota` | Düğüm başına etkin örnek | `reservoir_quota` | 64 |
| Çözülmemiş kotası ve süre aşımı | Düğüm başına çözülmemiş kayıt sınırı | `unresolved_quota`, `unresolved_timeout` | 32, 2000 |
| Aday kotası | Aynı anda sınanan aday sayısı | `candidate_quota` | 8 |
| `episode_capacity`, `first_encounters_reserved` | Olay yuvaları | `episode_capacity`, `first_encounters_reserved` | 20, 3 |

Ek notlar:

- Lift'in güven düzeyi parametre değildir: tek taraflı %95 (`z = 1.645`; kodda `LIFT_Z`).
- `merge_quota = 4` kodda `Params` içindedir ama kod yorumunda bir uygulama seçimi (`Impl`) olarak işaretlenmiştir; şartnamenin Bölüm 13 listesinde yoktur.
- Kamera düzenekleri bu değerleri kullanmaz; canlı denemede kavramın birkaç gösterimle doğabilmesi için küçültülmüş ayrı değerler kullanır (`apps/webcam-demo/core.py`, `DEMO_PARAMS`). Bunlar şartnamenin dondurulmuş deney değerleri değildir.
- Bölüm 17'deki uygulama seçimleri kodda `Impl` sınıfındadır (örneğin zarf hesabı, havuz kümelemesi, `INDEX` gruplama sezgiseli, `SUBTREE` modundaki KMV özeti).

## Değişmezler: INV-1 … INV-15

Şartnamenin 12. bölümünde **tam olarak 15 değişmez** vardır; 0.2 taslağının 12. bölümü de aynı 15 satırı taşır. Şartnameye göre "her değişmez, simülasyonda otomatik bir sınamaya karşılık gelir." Aşağıdaki "Değişmez" sütunu şartnamedeki metnin aynısıdır.

| No | Değişmez | Nasıl sınanır (şartname) |
|---|---|---|
| INV-1 | Kimlik bir kez verilir, anlam taşımaz ve yeniden kullanılmaz; `MERGED_INTO` ve emekli kayıtları çözümlenebilir | Bütün kimlik atamalarının günlüğü taranır |
| INV-2 | Tanıma grafı (özelleşme ve dizin bağlantıları) yönlü döngüsüzdür | Her graf sürümünde döngü araması |
| INV-3 | Her etkin kavrama `ENTRY`'den tanıma grafı üzerinden en az bir yol vardır | Her graf sürümünde erişilebilirlik taraması |
| INV-4 | Hiçbir düğümün yönlendirme tablosu `index_capacity`'yi aşmaz | Her graf sürümünde tablo boyları |
| INV-5 | Her anlık görüntüde `U_u(x) ≥ max E(c, x)` (u'nun alt ağındaki bütün c için) | Rastgele gözlemlerle özellik sınaması |
| INV-6 | Kanıt yoldan bağımsızdır; bir sorgu tek anlık görüntüde çalışır | Aynı kavrama farklı yollardan gelen sorguların karşılaştırılması |
| INV-7 | Her karşılaşmanın tek bir kanonik sahibi vardır; `aggregate(A)`, A ile benzersiz torunlarının `exclusive` toplamına eşittir | İstatistiklerin sahiplik kayıtlarından yeniden hesaplanması; çok ebeveynli örneklerle |
| INV-8 | Alınan her isteğe tam bir yanıt verilir ve her sorgu sonlanır | İstek ve yanıt sayılarının eşleşmesi |
| INV-9 | Kesin rejimde budanan dal, en iyi adaya `s_min`'den yakın bir kavram içermez; `NO_MATCH` yalnızca sınırla gösterilince verilir | Tam aramayla karşılaştırma |
| INV-10 | `CANDIDATE` üretim grafını ve tanıma cevabını etkilemez; kazancı yalnızca kendisinden sonra gelen karşılaşmalarda ölçülür | Adaylı ve adaysız koşuların cevap eşitliği |
| INV-11 | Yeniden oynatma hiçbir sayacı ya da istatistiği artırmaz | Oynatma öncesi ve sonrası karşılaştırma |
| INV-12 | Yapısal değişiklik atomiktir; INV-1 ile INV-7 doğrulanmadan yeni graf sürümü yayımlanmaz | Her yayından önce denetim |
| INV-13 | Hiçbir düğüm sınırlı yerel tablosu dışında bir kavram dizini tutmaz; toplayıcı yalnızca kendi sorgusunun durumunu tutar | Düğüm durumlarının boyut denetimi |
| INV-14 | `INDEX` düğümü cevap olarak dönmez; dizin bağlantısı özelleşme sayılmaz | Sonuç ve bağlantı tiplerinin denetimi |
| INV-15 | Saklanan her sayının tanımlı bir sayılan olayı ve okuyan kuralı vardır | Veri modeli gözden geçirmesi |

### Değişmezlerin kodda sınanması

Durum düzeyindeki denetimler [`src/nra/invariants.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/invariants.py) içindedir; her değişmezin sınaması [`tests/test_invariants.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/tests/test_invariants.py) dosyasındadır. Simülasyon raporuna göre sınamaların çoğu ayrıca bilerek bozulmuş bir durumla negatif kontrol yapar.

| No | `src/nra/invariants.py` | `tests/test_invariants.py` |
|---|---|---|
| INV-1 | `check_inv1` | `test_inv1_ids_once_meaningless_never_reused` |
| INV-2 | `check_inv2` | `test_inv2_recognition_graph_acyclic` |
| INV-3 | `check_inv3` | `test_inv3_every_active_concept_reachable` |
| INV-4 | `check_inv4` | `test_inv4_table_capacity_respected` |
| INV-5 | `check_envelopes`, `check_inv5_probes` | `test_inv5_upper_bound_safe_property` |
| INV-6 | (sorgu düzeyinde) | `test_inv6_evidence_path_independent_single_snapshot` |
| INV-7 | `check_inv7` | `test_inv7_single_assignment_single_count`, `test_inv7_multi_parent_single_count` |
| INV-8 | `check_inv8_result` | `test_inv8_every_request_answered_and_terminates` |
| INV-9 | (tam aramayla karşılaştırma) | `test_inv9_exact_regime_pruning_safe` |
| INV-10 | (adaylı / adaysız koşu) | `test_inv10_candidates_do_not_affect_answers` |
| INV-11 | (yeniden oynatma) | `test_inv11_replay_does_not_increment` |
| INV-12 | `check_structural` | `test_inv12_structural_change_atomic_and_verified` |
| INV-13 | `check_inv13` | `test_inv13_no_central_index_bounded_local_state` |
| INV-14 | `check_inv14_state`, `check_inv14_result` | `test_inv14_index_never_answer_not_specialization` |
| INV-15 | `check_inv15` | `test_inv15_every_stored_number_has_event_and_reader` |

INV-12'nin uygulaması `System.transaction`'dadır: yapısal değişiklik (doğum, birleştirme, terfi, kısayol) aşamalı bir kopyada yapılır, `check_structural` ile INV-1 … INV-7 denetlenir ve ancak denetim geçerse yeni graf sürümü yayımlanır. Denetimin kapsamı `Impl.verify_structural` ile seçilir (`full`, `cheap`, `off`; varsayılan `cheap`). Büyük deney koşularında bu denetim kapatılabilir (`verify_structural="off"`); değişmezlerin sınaması `tests/` altında ayrıca yapılır.

INV-1 … INV-15'in sınamaları ve öteki 0.1.0 hükümleri için yazılan sınamalarla çekirdek takımı 0.1.0'da 95 sınamaydı; 0.2 uzantılarının 12 sınaması eklenince 107 oldu (bkz. [[Kurulum ve Testler|TR-Kurulum-ve-Testler]]).

### Önerilen ama yürürlükte olmayan değişmez

0.2 taslağının **onay bekleyen** 14.9 maddesi (sahne-sahiplik günlüğü, Seçenek A) yeni bir değişmez önerir: **INV-16** — her graf sürümünde `scene_count`, `aggregate_scene_count` ve çağrışım sayaçları günlükten yeniden hesaplanan değerlerle aynıdır. Bu madde onaylanmamıştır; INV-16 kodda yoktur ve değişmez sayısı yürürlükte 15'tir.

## 0.2 taslağının durumu

0.2 taslağı (`0.2.0-rc4`) **dondurulmamıştır**; yürürlükteki sürüm 0.1.0'dır. Taslağın gövdesi (Bölüm 1–13, 15, 18) 0.1.0 ile aynıdır. Değişen yer Bölüm 14 ve ona bağlı kayıtlardır (16.1, 16.2, 17, 19, 20). Onaylanan ve onay bekleyen maddeler dondurma sırasında ilgili bölümlere taşınacaktır.

### Onay bekleyen maddeler (14.7–14.12)

0.1.0 simülasyonu şartnamenin beş noktada sustuğunu gösterdi; bu noktalar için öneriler yazıldı. Altıncı madde bir protokol değişikliği önerisidir. Belge sahibi onaylayana kadar hiçbiri hüküm değildir.

| Madde | Konu | Tür |
|---|---|---|
| 14.7 | `ALREADY_VISITED` kime döner | Açıklık |
| 14.8 | `EVALUATE` ve `CONFIRM`'un yolu | Açıklık |
| 14.9 | Sahne-sahiplik günlüğü (öneri: Seçenek A; yeni değişmez INV-16) | Kapsam değişikliği |
| 14.10 | Sahiplik taşınınca sahne ve çağrışım sayaçları (14.9'a bağlı) | Kapsam değişikliği |
| 14.11 | `NO_MATCH` durumunda en iyi aday yalnızca tanısal bilgidir; `best_evidence_scope` alanı | Açıklık |
| 14.12 | Arama sırası: tur başına sınırı en yüksek `b` dal (ölçümde `b = 8`); zarf gösterimi uygulama seçimi olarak kalır | Hüküm değişikliği (7.3) |

14.12'nin kodu ayrı deney kollarında hazırdır (`src/nra/search_arm.py`, `src/nra/envelope_dyn.py`), ama **üretim yolu değişmemiştir**: üretimdeki arama 0.1.0'daki düzey düzey aramadır.

### Onaylanan maddeler (14.13–14.18) ve P1–P6

İyileştirme paketi (P1–P6) belge sahibince 22 Kasım 2026'da onaylandı ve koda işlendi. Taslağa göre hüküm olanlar yalnızca 14.13, 14.14 ve 14.15'tir; 14.16 uygulama seçimlerini, 14.17 kabul edilmeyen deney kollarını, 14.18 bir güvence kaydını yazar. Bu maddelerin taslaktaki hüküm metinleri belge sahibinin son okumasını bekler.

| Öneri | Konu | Taslaktaki yeri | Kodda bayrak (`Config.ext`) | Kabul ölçütü | Kamera düzeneğinde (`goz_core.py`) |
|---|---|---|---|---|---|
| **P1** | Kavram içi örnek kanıtı | 14.17 (kabul edilmeyen kol) | `exemplar`, `ex_veto` | Geçmedi | Kapalı |
| **P2** | "Aynı şey" işareti (`same_as`) | 14.13 (hüküm) | `links` | Geçti | Açık |
| **P3** | Geçici kavram | 14.14 (hüküm) | `provisional` | Geçti | Açık |
| **P4** | Aday süre aşımı ve orantılı kota | 14.15 (hüküm); havuz kotası ve kümeleme 14.16 (uygulama seçimi) | `cand_global_timeout`, `cand_quota_dynamic`; `entry_pool_quota`, `cluster_method`, `cluster_k_dynamic` | Kısmen | Açık |
| **P5(a)** | Kavram başına boyut ağırlığı | 14.17 (kabul edilmeyen kol) | `dim_weights` | Geçmedi | Kapalı |
| **P5(b)** | Daha geniş girdi (128 ya da 256 boyut) | 14.17 (algılayıcı tarafı) | — | Geçmedi | Kapalı (64 boyutta kalındı) |
| **P6** | Arka plan önseli | Tam sabit biçim 14.17'de kabul edilmeyen kol; "güçlü önsel" biçimi 14.16'da uygulama seçimi | `bg_fixed` (tam sabit); güçlü önsel `Impl.bg_*` ile | Kısmen | "Güçlü önsel" biçimiyle açık |

Önemli noktalar:

- **Bütün bayraklar varsayılan olarak kapalıdır** (`nra.config.Ext`). Bayraklar kapalıyken davranış 0.1.0 ile birebir aynıdır; taslağa göre 0.1.0'ın 95 sınaması değişmeden geçer.
- 14.13, karşılaşma kaydına alan eklediği ve kanonik sahip kuralını değiştirdiği için Bölüm 20'ye göre bir 0.2 değişikliğidir.
- İşaret (P2) dil değildir; sistem işaretin içeriğini yorumlamaz, yalnızca eşit olup olmadığına bakar ve işaret tanımada kullanılmaz. Taslak, işaretli sonuçların "etiketsiz öğrenme" başarısı olarak sunulmamasını şart koşar.
- Geçici kavram (P3) tanıma grafına girmez; ikinci aşamadaki bildirim zarf ve kesin rejim güvencesinin dışındadır (14.18).
- Taslağın 16.2'ye eklediği sınırlar: işaret verilmeden çok nesne öğretildiğinde 14.13–14.15 kazanç sağlamadı (48 nesnede doğruluk 0,333 → 0,281); öğretilmemiş nesnelerin büyük bölümü var olan bir kavrama tanındı sayıldı (0,86–0,94); yanlış verilen işaret kavramın dağılımını bozar ve sistem bunu kendiliğinden yakalayamaz.

Ölçümlerin ayrıntısı için bkz. [[Sonuçlar ve Değerlendirme|TR-Sonuclar-ve-Degerlendirme]] ve [[Deneyleri Yeniden Üretme|TR-Deneyleri-Yeniden-Uretme]].

## Şartname değişikliklerinin onayı

Şartnamenin 20. bölümü değişiklik kuralını yazar:

- Açıklık getiren düzeltmeler **0.1.x**, kapsamı ya da bir değişmezi değiştiren kararlar **0.2** olarak sürümlenir.
- **Hiçbir hüküm belge sahibinin onayı olmadan değişmez.**
- Simülasyon ve bağımsız sınamalar aynı sürümden üretilir ve hangi sürüme göre yazıldıklarını belirtir.
- Uygulama sırasında ortaya çıkan hatalar ayrı bir mühendislik süreci olarak ele alınır; sözleşmeyi değiştirmeleri gerekiyorsa yeni sürüm açılır.

Uygulamada bunun anlamı:

1. **Öneri ile hüküm ayrıdır.** Bir öneri, inceleme ya da ölçüm sonucu yazılmış olması onu hüküm yapmaz. İyileştirme paketinin onay kaydı bunu açıkça yazar: "Bir madde, belge sahibi açıkça onaylayana kadar hüküm değildir." Taslaktaki 14.7–14.12 bu yüzden hâlâ "onay bekliyor" olarak durur; 14.12 için ölçüm önceden yazılan ölçütü karşılamış olsa bile karar belge sahibinindir.
2. **Onay kaydı tutulur.** 0.1.0'da rc1'de öneri olan altı ayrıntı incelemeyle rc2'de revize edildi ve 15 Kasım 2026'da onaylandı (Bölüm 14.1–14.6). P1–P6 paketi 22 Kasım 2026'da onaylandı ve taslağa 14.13–14.18 olarak yazıldı.
3. **Onaylanan madde de ölçütle sınanır.** P1, P5 ve tam sabit arka plan referansı onaylandı ve uygulandı, ama önceden yazılan kabul ölçütünü geçmedikleri için hüküm olmadılar (14.17); kodda bayrakla dururlar ve hiçbir düzenekte açık değildirler.
4. **Uygulama seçimleri hüküm değildir.** Bölüm 17'deki seçimler geliştirme dünyasında seçilir ve sınamadan önce dondurulur; değişmeleri şartname sürümünü değiştirmez.
5. **Ayrı deney kolları üretimi değiştirmez.** `search_arm`, `envelope_dyn`, `lift_bounds` gibi kollar üretim yolunu, `Config` varsayılanlarını ve şartnameyi değiştirmeden ölçüm yapar; kalıcı olmaları ayrıca onay gerektirir.

## Ayrıca bakınız

- [[Mimari|TR-Mimari]] — şartnamedeki mekanizmaların bütünlüklü anlatımı
- [[Kod Rehberi|TR-Kod-Rehberi]] — her şartname bölümünün hangi modülde uygulandığı
- [[Kurulum ve Testler|TR-Kurulum-ve-Testler]] — değişmez sınamalarının çalıştırılması
- [[Deneyleri Yeniden Üretme|TR-Deneyleri-Yeniden-Uretme]] — Bölüm 15'teki deney disiplininin uygulanışı
- [[Sonuçlar ve Değerlendirme|TR-Sonuclar-ve-Degerlendirme]] — birincil hipotez açısından bulgular
- [[Durum ve Sınırlılıklar|TR-Durum-ve-Sinirliliklar]] — bilinen sınırlar ve açık kararlar
- [[Sözlük|TR-Sozluk]] — terimler
- [[Ana Sayfa|TR-Ana-Sayfa]]
