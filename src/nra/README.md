# src/nra/ — The NRA core package (v0.1 simulation)

*Türkçe: NRA çekirdek paketi (v0.1 simülasyonu)*

**English.** The Python implementation of the frozen specification 0.1.0 (`docs/spec/nra-v0.1-specification.tr.md`; `nra.config.SPEC_VERSION = "0.1.0"`). Concepts are nodes that refer to each other only by identifier and exchange messages; recognition is a message-passing search guided by envelopes (upper bounds), followed by fast learning, consolidation (birth, merge, promotion) and recall. Section numbers in the table ("§") refer to the specification. The 0.2 extensions (P1–P6) are behind `Config.ext` flags; with the flags off the behaviour is 0.1.0. Modules marked "separate arm" are experiments that do not change the production path. Entry points (from the repository root):

```bash
python -m nra.experiments --out results            # full test-seed suite (--quick for a smoke run)
python -m nra.report results/run_full > results/run_full/summary.md
python -m nra.coverage --out results/coverage --seeds 1000 1001 1002 1003
python -m nra.lift_bounds --out results/lift_bounds --seeds 1000 1001 1002 1003
python -m nra.search_arm_exp dev|test|seen --out results/search_arm
python -m nra.envelope_dyn_exp dev|test --out results/envelope_dyn
```

**Türkçe.** Dondurulmuş 0.1.0 şartnamesinin (`docs/spec/nra-v0.1-specification.tr.md`; `nra.config.SPEC_VERSION = "0.1.0"`) Python uygulaması. Kavramlar birbirine yalnızca kimlikle başvuran ve mesajlaşan düğümlerdir; tanıma, zarfların (üst sınırların) yönlendirdiği mesajlaşan bir aramadır; ardından hızlı öğrenme, pekiştirme (doğum, birleştirme, terfi) ve hatırlama gelir. Tablodaki bölüm numaraları ("§") şartnameye göredir. 0.2 uzantıları (P1–P6) `Config.ext` bayraklarıyla açılır; bayraklar kapalıyken davranış 0.1.0'dır. "Ayrı kol" diye işaretlenen modüller üretim yolunu değiştirmeyen deneylerdir. Komutlar yukarıdadır.

| File | What it does (EN) | Ne yapar (TR) |
|---|---|---|
| `__init__.py` | Package entry: NRA v0.1 simulation (spec 0.1.0). | Paket girişi: NRA v0.1 simülasyonu (şartname 0.1.0). |
| `config.py` | Configuration: `ApprovedRules` (details approved for 0.1.0), `Params` (§13 parameters, frozen on development seeds, §15.5), `Impl` (§17 implementation choices). | Yapılandırma: `ApprovedRules` (0.1.0'da onaylanan ayrıntılar), `Params` (§13 parametreleri, geliştirme tohumlarında donduruldu, §15.5), `Impl` (§17 uygulama seçimleri). |
| `schema.py` | Perception interface: feature schema and encounter record; quantised integer units (§2). | Algılama arayüzü: özellik şeması ve karşılaşma kaydı; nicemlenmiş tam sayı birimleri (§2). |
| `ids.py` | Flat, permanent identifiers and identity log (`CONCEPT_n`, `INDEX_n`, `ENTRY-n`; merged/retired/promoted) (§3.2, INV-1). | Düz, kalıcı kimlikler ve kimlik günlüğü (§3.2, INV-1). |
| `stats.py` | Sufficient statistics as integer counters per dimension (§3.3, §8.2). | Boyut başına tam sayı sayaçlarla yeterli istatistikler (§3.3, §8.2). |
| `graph.py` | Nodes, links and counters; nodes refer to each other only by ID; `State` delivers messages (§3–4, INV-13). | Düğümler, bağlantılar ve sayaçlar; düğümler birbirine yalnızca kimlikle başvurur; `State` mesajları teslim eder (§3–4, INV-13). |
| `model.py` | Probability model and evidence: Normal-Inverse-Gamma → Student-t, Beta → Beta-Bernoulli, birth prior (§5). | Olasılık modeli ve kanıt: NIG → Student-t, Beta → Beta-Bernoulli, doğum önseli (§5). |
| `messages.py` | Messaging contract and cost counters; messages and hops reported separately (§6, §6.3, §15.2). | Mesajlaşma sözleşmesi ve maliyet sayaçları; mesaj ve atlama sayıları ayrı raporlanır (§6, §6.3, §15.2). |
| `envelope.py` | Envelope and safe upper bound over a subtree (box over μ, s, ν; q interval for binary dims) (§7.2, §17). | Alt ağ için zarf ve güvenli üst sınır (μ, s, ν kutusu; ikili boyutta q aralığı) (§7.2, §17). |
| `recognition.py` | Messaging and recognition: event-queue query, collector at ENTRY (§6–7). | Mesajlaşma ve tanıma: olay kuyruklu sorgu, toplayıcı ENTRY'de (§6–7). |
| `selection.py` | Result selection and the exhaustive-search baseline, same `select_result` for both (§7.5, §8.2, §15.3). | Sonuç seçimi ve tam arama tabanı; ikisine aynı `select_result` (§7.5, §8.2, §15.3). |
| `learning.py` | Fast learning: three-zone rule, single count, counter updates (§8). | Hızlı öğrenme: üç bölgeli kural, tek sayım, sayaç güncellemeleri (§8). |
| `candidates.py` | Birth and split: pool → candidate → trial period → activation/retirement (§9.2). | Doğum ve bölme: havuz → aday → deneme süresi → etkinleşme/emeklilik (§9.2). |
| `merge.py` | Merging of concepts (§9.3). | Kavramların birleştirilmesi (§9.3). |
| `indexing.py` | Routing tables, INDEX creation (R-tree-like, Guttman quadratic split) and envelope publication (§9.4, §7.2, §8.4). | Yönlendirme tabloları, INDEX kurulması (R-ağacı benzeri, Guttman bölmesi) ve zarf yayını (§9.4, §7.2, §8.4). |
| `promotion.py` | Promotion of an INDEX to a concept (§9.5). | INDEX'in kavrama terfisi (§9.5). |
| `structure.py` | Shared helpers for structural changes (single count, moving assignments, adding concepts). | Yapısal değişikliklerin ortak yardımcıları (tek sayım, atama taşıma, kavram ekleme). |
| `memory.py` | Memory parts: active sample reservoir, unresolved-evidence store, episode memory and its eviction policy, loss counters (§10, §11.3). | Bellek parçaları: etkin örnek, korunan kanıt deposu, olay belleği ve eleme politikası, kayıp sayaçları (§10, §11.3). |
| `recall.py` | Recall from a concept node; association recall in DIRECT and SUBTREE modes, lift lower bound `lift_lcb` (§11). | Kavram düğümünden hatırlama; DIRECT ve SUBTREE çağrışım modları, lift alt sınırı `lift_lcb` (§11). |
| `invariants.py` | State-level checks of the invariants and helpers for query-level ones (§12). | Değişmezlerin durum düzeyindeki denetimleri ve sorgu düzeyi yardımcıları (§12). |
| `system.py` | The NRA v0.1 system: recognition + fast learning + consolidation + recall; structural changes staged and published only after INV-1..INV-7 pass (INV-12). | NRA v0.1 sistemi: tanıma + hızlı öğrenme + pekiştirme + hatırlama; yapısal değişiklikler INV-1..INV-7 doğrulanmadan yayımlanmaz (INV-12). |
| `extensions.py` | 0.2 extensions P1, P3, P5a and shared helpers (`docs/reports/v0.2-improvement-proposal.tr.md`); a second recognition stage after the query, off unless `Config.ext` flags are set. | 0.2 uzantıları P1, P3, P5a ve ortak yardımcılar; sorgudan sonra çalışan ikinci tanıma aşaması, `Config.ext` bayrakları açılmadıkça etkisiz. |
| `world.py` | Synthetic world generator: hierarchical category tree, theme-based scenes; true categories known only to the harness (§17). | Sentetik dünya üreteci: hiyerarşik kategori ağacı, temalı sahneler; gerçek kategoriler yalnızca deney düzeneğinde bilinir (§17). |
| `harness.py` | Experiment harness: graphs constructed from the true hierarchy (to separate search exactness from learning), query sets, comparisons. | Deney düzeneği: gerçek hiyerarşiden kurulmuş graflar (arama kesinliğini öğrenmeden ayırmak için), sorgu kümeleri, karşılaştırma. |
| `metrics.py` | §15.2 measurements; the `truth` mapping is used only by the harness, never given to NRA. | §15.2 ölçümleri; `truth` eşlemesi yalnızca düzenekte kullanılır, NRA'ya verilmez. |
| `experiments.py` | Section 15 experiments on test seeds (≥ 2000) with frozen parameters: constructed, learned, retention, hops; one JSON per job. | Bölüm 15 deneyleri, sınama tohumlarında (≥ 2000) donmuş parametrelerle: kurulmuş, öğrenilmiş, akılda tutma, atlama; iş başına bir JSON. |
| `report.py` | Builds summary tables from the experiment JSON files. | Deney JSON'larından özet tablolar üretir. |
| `coverage.py` | Coverage of the lift lower confidence bound at different scene frequencies, development worlds only (§11.2). | Lift alt güven sınırının farklı sahne sıklıklarında kapsaması, yalnızca geliştirme dünyaları (§11.2). |
| `lift_bounds.py` | Separate arm: compares three lift lower bounds (CUR = 0.1.0 formula, CP = Clopper–Pearson, BOOT = scene bootstrap); development worlds only, no winner declared. | Ayrı kol: üç lift alt sınırını karşılaştırır (CUR, CP, BOOT); yalnızca geliştirme dünyaları, kazanan ilan edilmez. |
| `search_arm.py` | Separate arm for the search core: envelope (`box`, `functional`) × search order (`level`, `best_first`, dive) on constructed graphs; production path unchanged. | Arama çekirdeği için ayrı kol: zarf (`box`, `functional`) × arama sırası (`level`, `best_first`, dalış), kurulmuş graflarda; üretim yolu değişmez. |
| `search_arm_exp.py` | Runner of the search-core arm: `dev` (choose and freeze grid size and batch size), `test` (seeds 3000–3004), `seen` (seeds 2000–2004). | Arama çekirdeği kolunun yürütücüsü: `dev` (ızgara ve toplu tür boyutunu seç, dondur), `test` (tohum 3000–3004), `seen` (tohum 2000–2004). |
| `envelope_dyn.py` | Separate shadow arm: updating the functional envelope during learning, with publication policies; the shadow only reads production state (§7.2). | Ayrı gölge kol: öğrenme sırasında fonksiyonel zarfın güncellenmesi ve yayım politikaları; gölge üretim durumunu yalnızca okur (§7.2). |
| `envelope_dyn_exp.py` | Runner of the envelope-update experiment: `dev` (seeds 1000–1003, choose and freeze a policy), `test` (seeds 4000–4004). | Zarf güncelleme deneyinin yürütücüsü: `dev` (tohum 1000–1003, politika seç ve dondur), `test` (tohum 4000–4004). |

**More / Daha fazlası:** [EN-Code-Guide](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/EN-Code-Guide) · [EN-Reproducing-Experiments](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/EN-Reproducing-Experiments) · [TR-Kod-Rehberi](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/TR-Kod-Rehberi) · [TR-Deneyleri-Yeniden-Uretme](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/TR-Deneyleri-Yeniden-Uretme)
