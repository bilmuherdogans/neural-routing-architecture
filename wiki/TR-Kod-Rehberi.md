# Kod Rehberi

Bu sayfa deponun haritasını ve kodun modül modül başvuru kılavuzunu verir: `src/nra/` paketindeki her modülün amacı, başlıca sınıf ve işlevleri ve şartnamenin hangi bölümünü uyguladığı; ardından kamera düzenekleri (`apps/webcam-demo/`), karşılaştırma tabanları (`src/comparison/`), bağımsız denetim betikleri (`experiments/independent-checks/`) ve 0.2 ölçümleri (`experiments/v02-measurements/`). Kod bir araştırma prototipidir (TRL 3): şartname 0.1.0'ın tek süreçli, deterministik ve kayıpsız bir Python simülasyonudur. "Mesaj" ve "atlama" mantıksal sayımlardır; gerçek bir ağ ya da gerçek dağıtık çalışma yoktur. `nra` ve `comparison` paketleri `src/` altındadır ve `python -m pip install -e .` ile kurulur (`pyproject.toml`); sabitlenmiş bağımlılıklar `requirements.txt` dosyasındadır. Modül açıklamaları kaynak dosyaların kendi belge dizelerinden ve [simülasyon raporunun](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/reports/v0.1-simulation-report.tr.md) 3. bölümündeki modül tablosundan alınmıştır.

## Depo haritası

| Klasör | İçerik |
|---|---|
| [`src/nra/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/src/nra) | NRA çekirdeği: şartname 0.1.0'ın simülasyonu, 0.2 uzantıları (bayraklı, varsayılan kapalı) ve ayrı deney kolları |
| [`tests/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/tests) | Çekirdek sınamaları (pytest; 107 sınama) |
| [`apps/webcam-demo/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/apps/webcam-demo) | Kamera düzenekleri: sekiz özellikli düzenek (port 8765) ve ResNet-50 gözlü düzenek (port 8766), sınamaları ve makale üreticileri |
| [`src/comparison/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/src/comparison) | Şartname 15.3'teki karşılaştırma tabanları: COBWEB/CLASSIT, HNSW ve birleşimleri; protokol, seçim, puanlama, rapor üretimi |
| [`experiments/independent-checks/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/experiments/independent-checks) | Rapordaki sayıları ayrı yazılmış kodla yeniden hesaplayan denetim betikleri ve çıktıları (`out_*.json`) |
| [`experiments/v02-measurements/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/experiments/v02-measurements) | 0.2 iyileştirme paketinin (P1–P6) ölçüm betikleri, ham sonuçları ve dondurma kaydı |
| [`results/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/results) | Deney çıktıları (JSON, günlükler, özet tablolar) |
| [`docs/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/docs) | Belgeler: `spec/` (şartname 0.1.0 ve 0.2 taslağı), `reports/` (simülasyon, karşılaştırma, iyileştirme raporları), `guides/`, `article/` (makale taslağı, kavram notu, `celsushub/` web makalesi), `management-review/` (yönetim değerlendirme paketi). Eski ve yeni yolların eşlemesi `docs/README.md` içindedir |
| `wiki/` | Bu wiki'nin kaynak sayfaları |

`docs/` içindeki başlıca belgeler: `nra-v0.1-specification.tr.md` (yürürlükteki şartname), `nra-v0.2-specification-draft.tr.md` (taslak), `v0.2-improvement-proposal.tr.md`, `v0.1-simulation-report.tr.md`, `comparison-report.tr.md`, `webcam-trial-guide.tr.md`, `nra-for-everyone.tr.md`, `nra-article-draft.tr.md` (ve PDF'i).

## Bileşenlerin ilişkisi

```mermaid
flowchart TD
    subgraph Girdi["Girdi (algılayıcı NRA'nın dışında)"]
        W["world.py<br/>sentetik dünya ve akış"]
        CAM["apps/webcam-demo<br/>core.py (8 özellik) / eye.py (ResNet-50 → 64)"]
    end
    W --> REC["schema.py<br/>FeatureSchema, EncounterRecord"]
    CAM --> REC
    REC --> SYS["system.py · System<br/>observe / recognize / consolidate / recall"]

    SYS --> RCG["recognition.py<br/>toplayıcı, düzey düzey sorgu, budama"]
    RCG --> ENV["envelope.py<br/>zarf ve üst sınır"]
    RCG --> MSG["messages.py<br/>mesaj, atlama, ziyaret sayaçları"]
    RCG --> SEL["selection.py<br/>sonuç seçimi, durumlar"]
    ENV --> MOD["model.py<br/>Student-t, Beta-Bernoulli, kanıt"]
    SEL --> EXT["extensions.py<br/>0.2 ikinci aşama (bayraklı)"]

    SYS --> LRN["learning.py<br/>üç bölgeli kural, tek sayım"]
    LRN --> STA["stats.py · structure.py<br/>yeterli istatistik, sahiplik taşıma"]
    LRN --> MEM["memory.py<br/>rezervuar, çözülmemiş depo, olay belleği, KMV"]

    SYS --> CON["pekiştirme"]
    CON --> CAN["candidates.py<br/>doğum ve bölme"]
    CON --> MRG["merge.py<br/>birleştirme"]
    CON --> PRO["promotion.py<br/>INDEX terfisi"]
    CON --> IDX["indexing.py<br/>INDEX kurulması, zarf yayını"]
    CON --> INV["invariants.py<br/>INV-1…INV-7 denetimi (INV-12)"]

    SYS --> RCL["recall.py<br/>DIRECT / SUBTREE, olaylar"]

    G["graph.py · ids.py<br/>düğümler, State, kimlik günlüğü"] -. durum .- SYS
    CFG["config.py<br/>Params, ApprovedRules, Impl, Ext"] -. yapılandırma .- SYS

    subgraph Deney["Deney düzeneği"]
        H["harness.py<br/>kurulmuş graf, sorgu kümeleri"]
        X["experiments.py · metrics.py · report.py"]
        ARM["search_arm*.py · envelope_dyn*.py<br/>coverage.py · lift_bounds.py"]
    end
    H --> SYS
    X --> H
    ARM --> SYS

    KAR["src/comparison/<br/>COBWEB/CLASSIT, HNSW"] --> SYS
    BD["experiments/independent-checks/"] -. yeniden hesap .- X
    IYI["experiments/v02-measurements/"] --> SYS
```

## Kısa kullanım örneği

Aşağıdaki betik depo kökünde (örneğin `ornek.py` adıyla) kaydedilip `python ornek.py` ile çalıştırıldığında küçük bir sentetik dünyada öğrenir, bir sorguyu tanır ve sonucu tam aramayla karşılaştırır. Bu wiki yazılırken depo kökünden çalıştırılarak denendi; birkaç saniye sürdü.

```python
from collections import Counter

from nra import Config, System
from nra.world import WorldConfig, make_world, Stream, run_stream
from nra.harness import query_set

seed = 1000                                    # geliştirme tohumu
w = make_world(WorldConfig(n_categories=20), seed=seed)
s = System(w.schema, Config(seed=seed))

zones = Counter()
run_stream(s, Stream(w, seed, 2000), lambda rec, res, out: zones.update([out.zone]))
print("kavram sayısı:", s.n_concepts())
print("bölgeler:", dict(zones))

rec = query_set(w, seed + 7, 1, novel_frac=0.0)[0]
obs = s.observation(rec)
res = s.recognize(obs)                         # mesajlaşan sorgu (kesin rejim)
full = s.exhaustive(obs)                       # tam arama tabanı
print(res.status, res.best, res.reported, round(res.evidence_score or 0, 2), res.cost.V_total)
print("tam aramayla aynı:", res.comparable() == full.comparable())
if res.reported:
    print(s.recall_associations(res.reported, mode="DIRECT")["mode"])
```

Denemede alınan çıktı:

```text
kavram sayısı: 37
bölgeler: {'unexplained': 290, 'strong': 1403, 'uncertain': 307}
COMPLETED CONCEPT_28 CONCEPT_28 13.68 6
tam aramayla aynı: True
DIRECT
```

Notlar: `System.observe(rec)` bir karşılaşmayı tanır ve hızlı öğrenmeyi uygular, `(QueryResult, LearnOutcome)` döndürür; `run_stream` her sahneden sonra `System.close_scene` çağırır. `res.best` şartnamedeki `best_evidence_concept`, `res.reported` ise `reported_concept` alanıdır. `res.comparable()` tam aramayla karşılaştırılan alanları (en iyi aday, raporlanan, alternatifler, rakipler, durum, kanonik sahip) verir.

## `src/nra/` modülleri

Paketin dışa açtığı adlar ([`src/nra/__init__.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/__init__.py)): `Config`, `Params`, `Impl`, `ApprovedRules`, `DEFAULT`, `SPEC_VERSION`, `FeatureSchema`, `EncounterRecord`, `Observation`, `System`.

### Özet tablo

| Modül | Şartname | Amaç |
|---|---|---|
| `config.py` | 13, 17, onaylanan kurallar; 0.2 uzantıları | `Params`, `ApprovedRules`, `Impl`, `Ext`, `Config`; `LIFT_Z = 1.645` |
| `ids.py` | 3.2, 11.3, INV-1 | Kimlik ataması ve kimlik günlüğü |
| `schema.py` | 2 | Özellik şeması, karşılaşma kaydı, maske, nicemleme |
| `stats.py` | 3.3, 8.2 | Tam sayı yeterli istatistikler |
| `model.py` | 5 | Öngörü dağılımları, doğum önseli, kanıt |
| `envelope.py` | 7.2 | Zarf (parametre kutusu) ve güvenli üst sınır |
| `graph.py` | 3, 4 | Düğümler, bağlantı sayaçları, `State`, deney kaydı |
| `messages.py` | 6 | Mesaj başlığı, mesaj ve atlama sayaçları |
| `recognition.py` | 6, 7 | Olay kuyruğu, toplayıcı, düzey düzey sorgu, tam arama |
| `selection.py` | 7.5, 7.6, 8.2 | Sonuç seçimi, durumlar |
| `learning.py` | 8 | Üç bölgeli kural, tek sayım, sahne ve çağrışım sayaçları |
| `indexing.py` | 7.1, 8.4, 9.4 | Yönlendirme tabloları, `INDEX` kurulması, zarf yayını |
| `candidates.py` | 9.2 | Havuz kümeleme, aday, gölge deneme, etkinleşme |
| `merge.py` | 9.3 | Birleştirme önerisi, iki kanallı gölge sınama |
| `promotion.py` | 9.5 | `INDEX`'in kavrama terfisi |
| `structure.py` | 8.2, 9 | Tek sayımlı birleşik istatistik, sahiplik taşıma |
| `memory.py` | 10, 11.3 | Rezervuar, korunan depo, olay belleği, KMV sahne özeti |
| `recall.py` | 11 | Çağrışım ve olay hatırlaması |
| `invariants.py` | 12 | Değişmez denetimleri |
| `system.py` | — | Hepsini bağlayan `System`; atomik yapısal yayın (INV-12) |
| `extensions.py` | 0.2 taslağı 14.13–14.18 | P1, P3, P5(a) ikinci aşama ve P2/P4 yardımcıları |
| `world.py` | 17 | Sentetik dünya üreteci ve akış |
| `harness.py` | 15.3 | Kurulmuş graf, sorgu kümeleri, eşdeğerlik, α uydurma |
| `metrics.py` | 15.2 | Recall@1, DCR, gerçek kategori doğruluğu |
| `experiments.py` | 15 | Deney takımı (sınama tohumları) |
| `report.py` | 15.2 | Deney JSON'larından özet tablolar |
| `coverage.py` | 11.2 | Lift LCB kapsaması (yalnızca geliştirme dünyaları) |
| `lift_bounds.py` | 11.2 (ayrı kol) | CUR / CP / BOOT sınırlarının karşılaştırılması |
| `search_arm.py`, `search_arm_exp.py` | 7.2, 7.3, 17 (ayrı kol) | Fonksiyonel zarf ve arama sırası deney kolu |
| `envelope_dyn.py`, `envelope_dyn_exp.py` | 7.2, 8.4, 17 (ayrı kol) | Fonksiyonel zarfın öğrenme sırasında güncellenmesi |

### Yapılandırma ve veri modeli

**[`config.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/config.py)** — Dört blok ve bunları birleştiren `Config`:

- `ApprovedRules`: 0.1.0'da onaylanan altı ayrıntının tek yapılandırma noktası (kontrol mesajlarının yürütme yolundan röleyle taşınması, deterministik sıralama, kanonik sahip kuralı, lift aralığı, olay belleği politikası, çağrışım kapsamı). `validate()` uygulanmamış bir seçeneği `NotImplementedError` ile reddeder ("sessiz tahmin yok").
- `Params`: Bölüm 13 parametreleri; değerleri geliştirme dünyalarında seçilip dondurulmuştur (bkz. [[Şartname ve Değişmezler|TR-Sartname-ve-Degismezler]]).
- `Impl`: Bölüm 17 uygulama seçimleri ve şartnamenin belirsiz bıraktığı noktalardaki kararlar (zarf hesabının parça sayısı, havuz kümelemesi, `INDEX` gruplama, bütçeli modda dal sırası, KMV özet boyu, kısayol seçimi, `verify_structural`, arka plan taban önseli `bg_*`).
- `Ext`: 0.2 önerilerinin bayrakları (P1–P6); hepsi varsayılan olarak kapalı. `ext_of(cfg)` eski kayıtlardan yüklenen yapılandırmalar için varsayılanı döndürür.
- `Config(params, rules, impl, seed, ext)`: `with_params`, `with_impl`, `with_ext`, `with_seed`, `exact()` (bütçe sınırsız) ve `budgeted(budget, budget_max)`. Oluşturulurken birkaç tutarlılık koşulu denetlenir (`κ > 0`, `index_capacity` kısayol kotasından en az 2 büyük, `δ_birleş_görünüm ≤ δ_ayır`).

**[`ids.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/ids.py)** — Kimlikler düz, anlamsız ve kalıcıdır; üç ad alanı vardır: `CONCEPT_n` (adaylar da buradan ayrılır), `INDEX_n`, `ENTRY-n`. `IdRegistry` (`new_concept_id`, `new_index_id`, `activate`, `retire`, `merge`, `promote`, `remove_index`, `resolve`) birleşme (`MERGED_INTO`), aday emekliliği (`RETIRED`) ve terfiyi (`PROMOTED_TO`) günlüğe yazar ve çözümler. `id_key` deterministik sıralama anahtarıdır.

**[`schema.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/schema.py)** — `FeatureSchema` (sürüm, boyut türleri, çözünürlük; `make(n_cont, n_bin)`, `quantize`), `EncounterRecord` (Bölüm 2.2 alanları; ayrıca NRA'ya verilmeyen `true_category` ve 0.2'nin isteğe bağlı `same_as` işareti), `Observation` (NRA içindeki nicemlenmiş gözlem). Sürekli değerler şemadaki çözünürlükte tam sayı birimlerine çevrilir; böylece yeterli istatistikler tam sayıdır ve INV-7 / INV-11 kayan nokta hatası olmadan kesin sınanabilir. Bilinmeyen boyut maske ile dışlanır (bilinmeyen ≠ sıfır).

**[`stats.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/stats.py)** — `SuffStats`: boyut başına üç tam sayı sayaç (`n`, `s1`, `s2`) ve karşılaşma sayısı; ekleme ve çıkarma sırası sonucu değiştirmez.

**[`model.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/model.py)** — Sürekli boyutta Normal-Inverse-Gamma önseli → Student-t öngörü; ikili boyutta Beta → Beta-Bernoulli. `prior_from_predictive` doğum önselini (`κ` ağırlıklı kopya) kurar; `posterior_predictive`, `logpdf_parts`, `evidence` (`E(c, x)`), `background_logp`, toplu `evidence_matrix` (tam arama için) ve gölge değerlendirmede kullanılan sıralı `SeqModel` buradadır.

**[`envelope.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/envelope.py)** — `Envelope`: sürekli boyutta (μ, s, ν) kutusu, ikili boyutta q aralığı. `EnvTable` bir yönlendirme tablosundaki zarf kopyalarını yığılmış tutar ve `bounds` ile üst sınırları hesaplar. `sup` teriminin hesabı (uygulama seçimi): μ için en yakın nokta, s için tek tepeli yoğunluğun kırpılmış tepesi, ν için geometrik parçalara bölünmüş aralıkta iki güvenli alt sınırın büyüğü; sınır her zaman güvenlidir ve parça sayısı (`Impl.nu_pieces`) arttıkça sıkılaşır.

**[`graph.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/graph.py)** — Düğümler birbirine yalnızca kimlikle başvurur; bir düğüm işleyicisi başka bir düğümün durumuna erişemez (INV-13). Sınıflar: `LinkCounter` (deneme/başarı), `ConceptNode`, `IndexNode`, `EntryNode`, `Background` (`p_0` ve `N`), `AuditLog` (deney düzeneğinin eksiksiz karşılaşma kaydı; modelin dışındadır), `State` (bir graf sürümünün bütün değişebilir durumu; `ancestors`, `descendants`, `roots`, `compute_envelope` gibi yardımcılar).

**[`messages.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/messages.py)** — Bölüm 6.2 başlık alanları ve uygulama ekleri (`sender_id`, `in_reply_to`, `hops`). `Cost` mesaj, atlama ve ziyaret sayaçlarını tutar (`V_total`, `messages`, `hops`, tam birleştirmeli ikinci sayım `hops_merged`). Mesaj ve atlama sayısı ayrı raporlanır.

### Tanıma

**[`recognition.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/recognition.py)** — Sorgu bir olay kuyruğunda işlenir. Toplayıcı `ENTRY`'de yaşar ve yalnızca kendi sorgusunun durumunu tutar (`QueryState`; sorgu bitince atılır). Başlıca öğeler: `Snapshot` (graf sürümü, gözlem ve `BACKGROUND` değerleri), `node_evidence` (yoldan bağımsız kanıt), `handle_recognize`, `handle_expand`, `handle_evaluate`, `run_query`, `recognize` (kısmi kalan sorgu bütçe artırılarak üst sınıra kadar yinelenir, Bölüm 7.6) ve `exhaustive` (tam arama: aynı prototipler, aynı kanıt formülü, aynı sonuç seçimi; tek fark bütün grafın aranması). `REPORT` ve `EXPAND` yürütme yolundan röleyle, `EVALUATE` anlamsal bağlantılardan taşınır; her röle bir atlamadır.

**[`selection.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/selection.py)** — `select_result` hem NRA sorgusuna hem tam aramaya uygulanır (Bölüm 7.5: en iyi aday, nitelikli atalar `Q`, en genel nitelikliler `M`, raporlanan kavram, rakipler, kanonik sahip). `order_key` deterministik sıralamadır; `status_from` Bölüm 7.6'daki durumları belirler. `QueryResult` sonuç kaydıdır; `comparable()` tam aramayla karşılaştırılan alanları verir. 0.2 alanları: `via`, `provisional`, `provisional_evidence`.

### Hızlı öğrenme ve bellek

**[`learning.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/learning.py)** — `zone_of` (güçlü / belirsiz / açıklanamayan), `common_ancestor` (belirsiz bölgede rakiplerin en özgül ortak atası), `learn` (sorgunun anlık görüntüsüyle tek sayımlı güncelleme; istatistik ve gerektirdiği zarf yayını aynı sürümde görünür), `close_scene` (sahne kapanınca çağrışım ve sahne sayaçları; yalnızca kanonik sahipler arasında). `LearnOutcome` bölgeyi, kanonik sahibi ve güncelleme kümesini taşır.

**[`structure.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/structure.py)** — `union_stats` (alt ağların istatistiği, her torun bir kez), `update_set` (sahip ve bütün anlamsal ataları), `move_assignment` (sahipliği taşır; ikinci kez eklemez), `new_concept`, `place_in_routing`, `recompute_aggregate_scene_count`.

**[`memory.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/memory.py)** — `Reservoir` (etkin örnek; rezervuar örneklemesi, Vitter algoritma R), `UnresolvedStore` (çözülmemiş kayıtlar; kota ve süre aşımı), `EpisodeMemory` (ilk karşılaşmalara ayrılmış kalıcı yuvalar + şaşırtıcılık yuvaları; eşitlikte küçük `observation_id` silinir), `LossCounters` (sınır yüzünden silinen kayıtlar), `SceneSketch` (KMV özeti; `SUBTREE` modunda sahne tekilleştirmesi), `intersection_size` (kesişim kestirimi ve kesin olup olmadığı).

### Yapısal pekiştirme

**[`candidates.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/candidates.py)** — Doğum ve bölme: havuz → aday → deneme süresi → etkinleşme ya da emeklilik. Uygulama seçimleri: havuz kümelemesi sert EM (diyagonal Gauss + Bernoulli; bileşen sayısı BIC ile), örnek içi ön süzgeç (`cluster_min_gain`), gölge karışımda sorumluluğu yüksek bileşene sert atama. İşlevler: `refresh_pool`, `propose_candidates`, `observe_candidates`, `decide_candidates`, `activate`, `retire`; 0.2'de `_ready` (P3: küçük kümeden doğan aday kalıcı olmadan önce 0.1.0 doğum koşulunu sağlamalı).

**[`merge.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/merge.py)** — Aday çifti `ENTRY`'nin sınırlı rakip çifti sayacından gelir. `ContextModel` (bağlam kanalı: sahne arkadaşları üzerinde bağımsız Beta-Bernoulli), `MergeTrial` (görünüm ve bağlam kazançları `Gv`, `Gc`), `propose_merges`, `observe_merges`, `decide_merges`, `apply_merge` (daha çok karşılaşması olan kimlik kalır; diğeri `MERGED_INTO` olur).

**[`promotion.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/promotion.py)** — `INDEX` terfisi: yalnızca bütün kayıtları kavram olan `INDEX`'ler sınanır; her üye için öneri anındaki öteki üyelerden kurulan ortak model ile referans model sıralı karşılaştırılır. `propose_promotions`, `observe_promotions`, `decide_promotions`, `apply_promotion`.

**[`indexing.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/indexing.py)** — Yönlendirme tabloları, `INDEX` kurulması ve zarf yayını. Gruplama R-ağacı benzeridir: tablo taşınca kayıtlar toplam zarf büyümesini en aza indirmeye çalışan ikinci dereceden bölmeyle (Guttman) ikiye ayrılır. `INDEX` anlamsal olarak saydamdır. İşlevler: `insert_record`, `remove_record`, `holder_under`, `quadratic_split`, `propagate_envelopes`.

### Hatırlama ve değişmezler

**[`recall.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/recall.py)** — `lift_lcb` (0.1.0 formülü), `recall_associations` (`DIRECT` ya da `SUBTREE`; yanıt hangi modla hesaplandığını belirtir; ata-torun çiftleri hesaplanmaz; KMV özeti kesildiyse sonuç "yaklaşık" işaretlenir), `recall_episodes` (eksiksizlik iddia edilmez).

**[`invariants.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/invariants.py)** — Durum düzeyindeki denetimler (`check_inv1`, `check_inv2`, `check_inv3`, `check_inv4`, `check_envelopes`, `check_inv5_probes`, `check_inv7`, `check_inv13`, `check_inv14_state`, `check_inv15`), sorgu düzeyindeki yardımcılar (`check_inv8_result`, `check_inv14_result`) ve yayından önce INV-1 … INV-7 denetimi yapan `check_structural`. Ayrıntı: [[Şartname ve Değişmezler|TR-Sartname-ve-Degismezler]].

### Sistem

**[`system.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/system.py)** — `System(schema, cfg)` bütün parçaları bağlar:

| Yöntem | Görev |
|---|---|
| `observation(rec)` | `EncounterRecord` → `Observation` |
| `recognize(obs, budget=None, count_cost=True)` | Mesajlaşan sorgu; 0.2 ikinci aşaması açıksa `extensions.post` uygulanır |
| `exhaustive(obs)` | Tam arama tabanı |
| `observe(rec)` | Tanıma + hızlı öğrenme; pekiştirme tetiği dolunca `consolidate()` |
| `close_scene(scene_id)` | Sahne kapanışı: çağrışım ve sahne sayaçları |
| `consolidate()` | Aday, birleştirme ve terfi kararları; çözülmemiş kayıtların denetim araması; yeni öneriler; kısayol bakımı; süre aşımı |
| `transaction(label, fn)` | Yapısal değişikliği aşamalı kopyada uygular; değişmezler geçerse yayımlar (INV-12) |
| `recall_associations(cid, rings=1, mode="DIRECT")`, `recall_episodes(cid)` | Hatırlama |
| `bind_link(token, cid)`, `sweep_linked_pool()` | 0.2 (P2) işaret bağlama |
| `n_concepts()` | Etkin kavram sayısı |

Ayrıca `cost_recognition`, `cost_learning`, `cost_consolidation`, `cost_recall` sayaçları, `rejected_changes` (değişmez denetimini geçemeyen değişiklikler) ve deney düzeneği için `history` tutulur.

### 0.2 uzantıları

**[`extensions.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/extensions.py)** — Bütün işlevler `Config.ext` bayraklarıyla açılır; bayraklar kapalıyken hiçbiri sonucu değiştirmez. Tanımanın ikinci aşaması (`post`) mesajlaşan sorgu bittikten sonra çalışır ve zarf/üst sınır güvencesinin dışındadır: P5(a) boyut ağırlığı (`dim_weights`, `weighted_evidence`), P1 örnek kanıtı (`exemplar_distance`, `exemplar_spread`; "kurtarma" ve isteğe bağlı "veto") ve P3 geçici kavram bildirimi. P2/P4 yardımcıları: `links_of`, `resolve_link`, `candidate_quota`, `host_cap`, `min_members`, `min_scenes`, `cluster_k`, `agglo_clusters` (toplaşmalı kümeleme). Kavram sayısı `rescore_limit`'i aşmıyorsa bütün kavramlara, aşıyorsa yalnızca sorgunun açtığı kavramlara bakar; maliyeti ayrı bir sayaca yazılır. Hangi maddenin hüküm olduğu için bkz. [[Şartname ve Değişmezler|TR-Sartname-ve-Degismezler]].

### Deney düzeneği

**[`world.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/world.py)** — Sentetik dünya üreteci (Bölüm 17 uygulama seçimi). `WorldConfig` (varsayılan 100 kategori, 8 sürekli + 8 ikili boyut, %5 bilinmeyen boyut, tema tabanlı sahneler), `make_world(wc, seed)`, `Stream(world, seed, n_encounters)` (sahne sahne deterministik akış), `run_stream(system, stream, on_encounter=None)`. Gerçek kategori kimlikleri yalnızca deney düzeneğinde bilinir.

**[`harness.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/harness.py)** — `build_constructed` NRA grafını dünyanın gerçek hiyerarşisinden NRA'nın kendi yapısal işlemleriyle kurar. Bu, öğrenmeyi atlayan bir sınama düzeneğidir; raporda "kurulmuş graf" diye ayrılır ve öğrenilmiş graflarla karıştırılmaz. Ayrıca `add_extra_parents` (çok ebeveynli DAG), `query_set` (bilinen kategoriler + `novel_frac` oranında gürültü), `equivalent`, `run_queries`, `fit_alpha` (`V(N) ≈ a·N^α`, log–log en küçük kareler) ve `oracle_bound_visits` (kahin sınır tanısı).

**[`metrics.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/metrics.py)** — `concept_majority`, `dcr`, `true_accuracy`, `wrong_existing`, `recall_at_1`, `memory_report`, `structure_report`.

**[`experiments.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/experiments.py)** ve **[`report.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/report.py)** — Bölüm 15 deney takımı (kurulmuş graflar, öğrenilmiş graflar, eski bilginin korunması, iki atlama sayımı) ve özet tabloları. Komutlar: [[Deneyleri Yeniden Üretme|TR-Deneyleri-Yeniden-Uretme]].

### Ayrı deney kolları

Bu modüller üretim yolunu (`recognize`, `learn`, `Config` varsayılanları, `envelope.py`, `indexing.py`) değiştirmez; kendi seçeneklerini yalnızca kendi içinde taşır.

- **[`coverage.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/coverage.py)** — Lift alt güven sınırının kapsaması; yalnızca geliştirme dünyalarında. Gerçek hiyerarşiden kurulmuş graf, sabit kavram kümesi, iki denetim noktası (200. ve 1.000. sahne), `DIRECT` ve `SUBTREE` (ayrıca KMV özetli `SUBTREE`).
- **[`lift_bounds.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/lift_bounds.py)** — Üç sınır yönteminin karşılaştırması: `CUR` (dondurulmuş 0.1.0 formülü), `CP` (Clopper–Pearson birleşik sınır), `BOOT` (sahne düzeyinde bootstrap). "Hiçbir yöntem kazanan ilan edilmez."
- **[`search_arm.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/search_arm.py)** — Zarf (`box` ya da bölmeli `functional`) × arama sırası (`level`, `best_first`, `dive_then_level`) kurulmuş, durağan graflarda. `arm_recognize` tek deneme yapar. `best_first` sırası şartnamede (7.3) yoktur; kalıcı olması 0.2 onayı gerektirir (taslak 14.12).
- **[`search_arm_exp.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/search_arm_exp.py)** — Bu kolun yürütücüsü: `dev` (geliştirme tohumlarında bölme sayısı G ve toplu tür boyutu b seçimi), `test` (yeni sınama tohumları 3000–3004), `seen` (görülmüş 2000–2004 tohumlarında yalnızca karşılaştırma).
- **[`envelope_dyn.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/envelope_dyn.py)** — Fonksiyonel zarfın öğrenme sırasında güncellenmesi; gölge olarak tutulur ve üretim durumunu yalnızca okur. Üç yayım politikası (`eager`, `lazy` δ = 0, `lazy` δ > 0), iki yük kodlaması (`full`, `delta`), basit bayt modeli (`ByteModel`), güvenlik denetimi (`DynShadow.check_safety`), `ShadowSystem`.
- **[`envelope_dyn_exp.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/nra/envelope_dyn_exp.py)** — Bu kolun yürütücüsü: `dev` (1000–1003) ve `test` (4000–4004); S1 (kurulmuş graf) ve S2 (sıfırdan öğrenilen graf) düzenleri.

## `tests/`

| Dosya | Sınama sayısı (işlev) | Konu |
|---|---|---|
| [`conftest.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/tests/conftest.py) | — | Ortak düzenekler; sınama dünyaları geliştirme tohumlarından ayrı tohumlar kullanır |
| [`test_components.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/tests/test_components.py) | 9 | Olasılık modeli, zarf sınırı, lift LCB, olay belleği, üç bölgeli kural, onaylı kuralların tek yapılandırma noktası |
| [`test_invariants.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/tests/test_invariants.py) | 17 | INV-1 … INV-15 ve `INDEX` terfisinin tam denetimi |
| [`test_v010.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/tests/test_v010.py) | 15 | 0.1.0'a özgü hükümler: kanonik sahip ve tek sayım, çok ebeveynli çevrimiçi öğrenme, iki atlama sayımı |
| [`test_exact_equivalence.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/tests/test_exact_equivalence.py) | 5 | Kesin rejimde her sorguda tam aramayla aynı en iyi aday |
| [`test_reproducibility.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/tests/test_reproducibility.py) | 3 | Aynı tohum → aynı öğrenme yolu, sayaçlar ve maliyetler |
| [`test_search_arm.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/tests/test_search_arm.py) | 6 | Fonksiyonel zarfın güvenliği ve kollarda kesinlik |
| [`test_envelope_dyn.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/tests/test_envelope_dyn.py) | 13 | Yayımlanan zarfın her sürümde gerçek zarfın üstünde kalması |
| [`test_lift_bounds.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/tests/test_lift_bounds.py) | 6 | CUR, CP, BOOT yardımcıları |
| [`test_ext_v02.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/tests/test_ext_v02.py) | 12 | 0.2 önerileri (P1–P6) |

Parametreli sınamalarla toplam 107 sınama toplanır (0.1.0'ın 95'i + 0.2'nin 12'si). Çalıştırma: [[Kurulum ve Testler|TR-Kurulum-ve-Testler]].

## `apps/webcam-demo/`

İki ayrı kamera düzeneği vardır; bellekleri ayrıdır. İkisinde de görüntü bilgisayardan çıkmaz; sunucular yalnızca `127.0.0.1` ve `::1` üzerinde dinler. Kamera düzeneğindeki parametreler şartnamenin dondurulmuş deney değerleri değildir. Kullanım için bkz. [[Kamera Düzeneği Kullanım Kılavuzu|TR-Kamera-Duzenegi-Kullanim-Kilavuzu]]; göz ve bellek ayrıntısı için [[Göz, ResNet ve Bellek|TR-Goz-ResNet-ve-Bellek]].

### Sekiz özellikli düzenek (port 8765)

- **[`core.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/core.py)** — Kamera burada yoktur: tarayıcı her gösterimi sekiz sayıya indirir (`FEATURES`: kırmızı payı, yeşil payı, parlaklık, görüntüdeki büyüklük, uzunluk oranı, şeklin doluluğu, kenar ve doku yoğunluğu, renk çeşitliliği). `DemoBrain` bu sayıları `nra.System`'e karşılaşma kaydı olarak verir ve yanıtı düz Türkçe cümlelere çevirir (`observe`, `recognize`, `close_scene`, `set_name`, `recall`, `status`, `memory`, `save`, `load`). Kavram adları NRA'nın dışında, yalnızca düzenekte tutulur (şartname 3.2: isim kimliğin parçası değildir). `ThumbStore` küçük resimleri `resimler/` altında tutar. `DEMO_PARAMS` canlı deneme için küçültülmüş değerlerdir (`kappa=0.05`, `n_candidate=6`, `n_min=8`, `consolidation_trigger=4`, `trial_window=80`, `cooldown=20`, `unresolved_timeout=200`); kod yorumuna göre sahte verili denemede κ = 4 ile dört nesneden 15 kavram doğmuş ve hiçbiri sonradan tanınmamıştır. Durum `durum.pkl` dosyasına yazılır.
- **[`server.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/server.py)** — Yerel HTTP sunucusu (varsayılan 8765; `PORT` ortam değişkeniyle değişir). Sayfa: [`index.html`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/index.html). Uç noktalar: `GET /api/status`, `/api/thumb`, `/api/recall`; `POST /api/observe`, `/api/recognize`, `/api/close_scene`, `/api/name`, `/api/reset`. Dış bağımlılık yoktur: standart kütüphane, numpy, scipy ve `nra`.
- **[`fake_data_trial.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/fake_data_trial.py)** — Kamera olmadan uçtan uca deneme: dört sahte nesne, öğrenme, tanıma, kaydet/yükle.
- **[`kappa_trial.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/kappa_trial.py)** — Aynı dört sahte nesneyle κ'nın (ve isteğe bağlı `n_aday`'ın) etkisi.

### ResNet-50 gözlü düzenek (port 8766)

- **[`eye.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/eye.py)** — `Eye`: kırpılmış 224×224 görüntü → ImageNet'te eğitilmiş ResNet-50 (sınıflandırıcı katmanı çıkarılmış) → 2048 sayı → birim uzunluğa ölçekleme → sabit izdüşüm → 64 sayı → sabit merkez ve ölçekle standartlaştırma. Ağırlıklar `eye_model/resnet50-0676ba61.pth` dosyasından `torch.load(weights_only=True)` ile okunur; kalibrasyon [`eye_calibration_v1.npz`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/eye_calibration_v1.npz) dosyasındadır. Kalibrasyon gerçek kamera verisiyle değil, yerel örnek görüntülerden üretilen vekil gösterimlerle hesaplanmıştır. Görmeyi NRA öğrenmez; NRA hazır modelin verdiği sayıların üstünde kavram kurar. ResNet ağırlıkları yeniden eğitilmez.
- **[`visual_memory.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/visual_memory.py)** — `VisualMemory`: 2048 boyutlu ResNet özellikleri üzerinde NRA'dan bağımsız yerel örnek belleği. Kosinüs benzerliği (olasılık değil); bilinen nesne bildirmek için en az 3 destekleyen örnek ve rakip nesnelere göre bir pay gerekir. Sabitler: `MIN_SAMPLES = 3`, `MAX_SAMPLES = 48`, `MAX_OBJECTS = 64`, `MIN_SIMILARITY = 0.80`, `MIN_SUPPORT = 0.76`, `MARGIN = 0.04`.
- **[`eye_core.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/eye_core.py)** — `GozBrain(DemoBrain)`: 64 sayılık gözle çalışan çekirdek; örnek belleği ile NRA'yı birlikte tutar. Ekrandaki asıl cevap örnek belleğinden gelir; sonuç satırındaki `[NRA: …]` notu NRA'nın kendi cevabıdır. Ayarlar: `GOZ_PARAMS` (aday kotası 8 yerine 64), `GOZ_EXT` (P2, P3, P4 açık: `links`, `provisional`, `cand_global_timeout=200`, `cand_quota_dynamic`, `entry_pool_quota=512`, `cluster_k_dynamic`, `cluster_method="agglo"`), `GOZ_BG` (P6'nın "güçlü önsel" biçimi: `bg_lam0 = bg_a0 = bg_b0 = 50`). Yazılan ad NRA'ya "aynı şey" işareti olarak gider (`link_token`). `NRA_AGREEMENT_UPGRADE = False`: iki yolun aynı adı vermesi durumunda "emin değilim"i "tanıyorum"a çeviren uzlaşma kuralı kapalı teslim edilmiştir; açılması belge sahibinin kararıdır. Durum `goz_durum.pkl`; yalnızca `NRA_LOG_SAMPLES=1` ile (varsayılan kapalı) canlı olmayan isteklerin 2048 özelliği `goz_ornekler.f32` ve `goz_ornekler.jsonl` dosyalarına yazılır; küçük resimler `goz_resimler/` altındadır. İlk açılışta eski durum yedeklenip yerinde yükseltilir (`upgrade`).
- **[`nra_objects.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/nra_objects.py)** — Öğretilen nesneleri `nra-objects.json` olarak yazar ve başka bir programda, sunucu olmadan tanır; bkz. [[Entegrasyon Kılavuzu|TR-Entegrasyon-Kilavuzu]]. Testi: `test_export.py`.
- **[`eye_server.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/eye_server.py)** — Yerel HTTP sunucusu (varsayılan 8766). Sayfa: [`eye.html`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/eye.html). Uç noktalar: `GET /api/status`, `/api/thumb`, `/api/recall`, `/api/export`; `POST /api/observe`, `/api/recognize`, `/api/close_scene`, `/api/name`, `/api/object_name`, `/api/exam_log` (deney modunun sonuç kaydı; `deney_kayitlari/` altına yalnızca sayılar ve adlar), `/api/reset`. Başlatıcı: [`start.cmd`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/start.cmd).
- **Sınamalar** — [`test_learning.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/test_learning.py) (8 sınama: tek nesne, adlı görünümler, kaydet/yükle, telefon regresyonu ve 0.2 sınamaları) ve [`test_api.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/apps/webcam-demo/test_api.py) (1 sınama: gerçek görüntü → ResNet → HTTP öğrenme, geçici klasörde). Özel kamera kayıtlarına dayanan 5 sınama, kayıtlar yoksa atlanır.

### Makale üreticileri

[`apps/webcam-demo/article/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/apps/webcam-demo/article) altında göz mimarisi makalesinin üreticisi (`build_article.py`; matplotlib ile şekiller) ve `nra150/` altında 150 soruluk soru–cevap raporunun izleme ve derleme betikleri (`trace_scenarios.py`, `build_report.py`) bulunur. Belge dizelerine göre kullanıcı belleği yüklenmez ve değiştirilmez; çıktılar kendi klasörlerinde kalır.

## `src/comparison/`

Şartname 15.3'teki tabanlar: COBWEB/CLASSIT, HNSW ve COBWEB/CLASSIT + HNSW. Protokol ([`PROTOCOL.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/PROTOCOL.md)) 16 Kasım 2026'da onaylandı ve koşulardan önce yazıldı. `nra` paketi yalnızca içe aktarılır; hiçbir dosyası değiştirilmez. İki taban da proje içinde yazılmış koddur; protokol bunun nedenini açıklar (hazır `concept_formation` paketinde `cutoff` yok; hazır HNSW kütüphaneleri NRA'nın maskeli olabilirlik oranı kanıtıyla doğrudan çalışmaz) ve hazır paketleri yalnızca çapraz denetimde kullanır.

| Dosya | Görev |
|---|---|
| [`__init__.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/__init__.py) | Depo kökünü `sys.path`'e ekler; `SONUC = results/comparison`, `PAKETLER = src/comparison/_vendor` (yalnızca çapraz denetim) |
| [`cobweb.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/cobweb.py) | COBWEB/CLASSIT: Fisher (1987) denetim yapısı (yerleştir, yeni çocuk, birleştir, böl); CLASSIT'in 1/σ terimi, `acuity`, `cutoff`; düğümler NRA'nın `SuffStats` sayaçlarını tutar. `cutoff = 0` ve `acuity = 1/(2√π)` iken `concept_formation` ile aynı ağacı kurar |
| [`hnsw.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/hnsw.py) | HNSW: Malkov ve Yashunin (2020), Algoritma 1, 2, 4, 5; `mL = 1/ln M`; taban katmanda en çok `2M` bağlantı. Uzaklıklar önceden toplu hesaplanır; sayaçlar algoritmanın istediği değerleri sayar. Uzaklık uzayları `isler.Uzaylar` içinde seçilir: merkez uzaklığı (L2), KL-ileri, KL-geri, Jeffreys |
| [`transform.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/transform.py) | Hiyerarşileri NRA biçimli grafa çevirme (aynı puanlayıcı, şartname 7.5); COBWEB ağacını indirme (`en_kalabalik`, `kesit`, `bellege_sigdir`); etiketli referans |
| [`metrics.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/metrics.py) | Ortak puanlayıcı (`KavramKumesi`, `dogruluk`), bellek sayımı (`nra_ogrenme_bellegi`, `nra_dizin_bellegi`), istatistik ve etiketler (`etiket_fark`, `etiket_oran`) |
| [`jobs.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/jobs.py) | Deney işleri: `is_arama_nra`, `is_arama_hnsw`, `is_ogrenme_nra`, `is_ogrenme_cobweb`, `is_birlesim`; puanlama `yapi_ve_puan` |
| [`seeds.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/seeds.py) | Tohum kümeleri ve aşama denetimi; aşamaya uymayan tohum reddedilir |
| [`selection.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/selection.py) | Geliştirme tohumlarında seçim kuralları (çalışma noktası, HNSW ve COBWEB seçimi) |
| [`run.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/run.py), [`run2.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/run2.py) | Koşu yürütücüsü: doğrulama, geliştirme, ön seçim, birleşim, dondurma ve sınama adımları |
| [`pre_merge.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/pre_merge.py), [`hnsw_test_remaining.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/hnsw_test_remaining.py) | Boştaki çekirdekleri kullanmak için yardımcı yürütücüler (seçimi değiştirmez) |
| [`summary.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/summary.py) | `src/nra/` ve `src/comparison/` kaynaklarının SHA-256 özetleri |
| [`analysis.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/analysis.py) | Sınama sonuçlarının çözümlenmesi ve etiketlenmesi |
| [`audit.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/audit.py) | Başlıca sayıları ham dosyalardan, çözümleme kodunu kullanmadan yeniden hesaplar; disiplin koşullarını denetler |
| [`tables.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/tables.py), [`report_text.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/report_text.py), [`write_report.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/src/comparison/write_report.py) | Karşılaştırma raporunun üretimi; sayılar sonuç dosyalarından okunur, elle yazılmaz |
| [`sinamalar/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/src/comparison/tests) | 22 birim sınaması (COBWEB, HNSW, çevirici); tohumlar 810–829 |
| [`capraz/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/src/comparison/crosscheck) | Çapraz denetim: `check_cobweb.py` (`concept_formation` 0.3.9) ve `check_hnsw.py` (`faiss` 1.16.0) |
| [`smoke/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/src/comparison/smoke) | Protokol yazılırken kullanılan duman betikleri (yalnızca duman tohumları 801–803); sonuç değildir |

## `experiments/independent-checks/`

Rapordaki sayıları ve iddiaları ayrı yazılmış kodla yeniden denetleyen betikler. Çıktılarını (`out_*.json`) kendi klasörlerine yazarlar. Neyi denetledikleri ve nasıl çalıştırıldıkları: [[Deneyleri Yeniden Üretme|TR-Deneyleri-Yeniden-Uretme]].

| Grup | Betikler |
|---|---|
| Simülasyonun genel denetimi | `verify_nra.py` (yeniden üretim, bağımsız kanıt ve tam arama, çok ebeveynli tek sayım, büyüme üsleri), `verify_owner.py` (çok elemanlı `M`'de kanonik sahip) |
| Zarf ve arama sırası | `verify_envelope.py`, `verify_envelope2.py`, `verify_envelope3.py`, `verify_hybrid.py`, `verify_hybrid_order.py`, `verify_bestfirst_budget.py` |
| Arama çekirdeği kolu | `verify_search_arm.py`, `compare_search_arm.py`, `verify_dive.py` |
| Zarf güncelleme kolu | `verify_envelope_dyn.py`, `verify_envdyn_merges.py` |
| Lift sınırı | `lift_coverage.py`, `lift_bounds_preview.py`, `verify_lift_bounds.py`, `verify_selection.py` |
| Sahne sayaçları (taslak 14.9 için ölçüm) | `verify_scene_counts.py` |
| Karşılaştırma protokolü | `verify_comparison_selection.py`, `verify_comparison_matching.py`, `verify_comparison_root_lock.py` |

## `experiments/v02-measurements/`

0.2 iyileştirme paketinin (P1–P6) ölçüm düzeneği. Bu klasördeki betikler canlı kamera belleğine dokunmaz. Çoğu, depoda bulunmayan veri dosyalarını okur (`apps/webcam-demo/test_data/phone_regression.npz`, `cok_nesne.npz`, `cok_nesne_sinama.npz`); ayrıntı için [[Kurulum ve Testler|TR-Kurulum-ve-Testler]] ve [[Deneyleri Yeniden Üretme|TR-Deneyleri-Yeniden-Uretme]].

| Dosya | Görev |
|---|---|
| [`STAGE0_freeze.json`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/experiments/v02-measurements/STAGE0_freeze.json) | Geliştirme ve sınama kümelerinin SHA-256 özetleri, önceden yazılan kabul ölçütleri, final öncesi dondurulan yapılandırma |
| [`measure.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/experiments/v02-measurements/measure.py) | Yalnız NRA ölçüm düzeneği (örnek belleği yok): telefon dizisi ve çok nesneli sınav, adsız ve adlı |
| [`measure_demo.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/experiments/v02-measurements/measure_demo.py) | Uygulamanın birleşik cevabı (örnek belleği + NRA), 0.1.0 ve 0.2 kolları |
| [`p4_synthetic.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/experiments/v02-measurements/p4_synthetic.py) | P4'ün sentetik dünyadaki etkisi (yalnızca geliştirme tohumları) |
| [`multi_object_generate.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/experiments/v02-measurements/multi_object_generate.py) | 48 + 12 sentetik nesnenin görünümlerini çizer ve gerçek ResNet-50'den geçirir; yalnızca 2048 ham sayı kaydedilir |
| [`multi_object_exam.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/experiments/v02-measurements/multi_object_exam.py) | Öneri öncesi çok nesneli sınav (örnek belleği adsız/adlı, yalnız NRA, çağrışım) |
| [`p1_pre_measurement.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/experiments/v02-measurements/p1_pre_measurement.py) | P1'in dış katman olarak ön ölçümü |
| [`nra2048_measurement.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/experiments/v02-measurements/nra2048_measurement.py), [`nra2048_second_round.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/experiments/v02-measurements/nra2048_second_round.py) | Yalnız NRA, 64 ve 2048 boyut, telefon dizisi |
| [`sample_memory_measurement.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/experiments/v02-measurements/sample_memory_measurement.py) | Örnek belleği açıkken aynı telefon dizisi |
| [`calibration_wide.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/experiments/v02-measurements/calibration_wide.py) | P5(b) için 128 ve 256 boyutlu kalibrasyon dosyaları |
| [`summary.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/experiments/v02-measurements/summary.py) | `measure.py` çıktısını kısa satırlara indirir (stdin) |
| `*.json`, `*.log` | Ham sonuçlar ve koşu günlükleri |

## `results/`

| Klasör | İçerik | Üreten |
|---|---|---|
| `run_full/` | Kurulmuş ve öğrenilmiş graflar, eski bilginin korunması; `summary.md` | `nra.experiments`, `nra.report` |
| `hops_merged/` | İki atlama sayımı | `nra.experiments --suite hops` |
| `oracle/` | Kahin sınır tanısı | Klasördeki `oracle_script.py` |
| `dev_tuning/` | Geliştirme ızgaraları (`grid`…`grid5`) ve `summary.txt` | Klasördeki `dev2.py` ve `agg.py` |
| `coverage/` | Lift LCB kapsaması | `nra.coverage` |
| `lift_bounds/` | Üç sınır yöntemi | `nra.lift_bounds` |
| `search_arm/` | Arama çekirdeği kolu | `nra.search_arm_exp` |
| `envelope_dyn/` | Zarf güncelleme kolu | `nra.envelope_dyn_exp` |
| `src/comparison/` | Karşılaştırma: doğrulama, geliştirme, `frozen_choices.json`, sınama | `comparison.run`, `analiz`, `denetim` |

## Ayrıca bakınız

- [[Mimari|TR-Mimari]] — kodun uyguladığı mimarinin kavramsal anlatımı
- [[Şartname ve Değişmezler|TR-Sartname-ve-Degismezler]] — modüllerin uyguladığı hükümler
- [[Kurulum ve Testler|TR-Kurulum-ve-Testler]] — bağımlılıklar ve sınamalar
- [[Deneyleri Yeniden Üretme|TR-Deneyleri-Yeniden-Uretme]] — komutlar, tohumlar ve çıktılar
- [[Göz, ResNet ve Bellek|TR-Goz-ResNet-ve-Bellek]] — ResNet gözü ve örnek belleği
- [[Kamera Düzeneği Kullanım Kılavuzu|TR-Kamera-Duzenegi-Kullanim-Kilavuzu]]
- [[Durum ve Sınırlılıklar|TR-Durum-ve-Sinirliliklar]]
- [[Yol Haritası ve Katkı|TR-Yol-Haritasi-ve-Katki]]
- [[Ana Sayfa|TR-Ana-Sayfa]]
