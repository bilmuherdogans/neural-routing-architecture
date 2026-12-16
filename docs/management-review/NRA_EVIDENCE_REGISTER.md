# NRA — Kanıt Kayıt Defteri

Bu dosya, `NRA_EXECUTIVE_REPORT.md`, `NRA_TECHNICAL_ASSESSMENT.md` ve `NRA_MANAGEMENT_PRESENTATION.md` içindeki önemli iddiaların izlenebilir kanıtlarını tutar.

| Alan | Değer |
|---|---|
| Tarih | 22 Kasım 2026 |
| Yol kökü | Proje kökü (`RAI/`); satır numaraları 22 Kasım 2026 durumuna göredir |
| Sürüm sütunu | "0.1.0": dondurulmuş şartname davranışı (bayraklar kapalı). "0.2": `Config.ext` bayraklarıyla açılan uzantılar (taslak, dondurulmadı) |

**Doğrulama durumu:** KOD (kaynak kodda mevcut) · TEST (otomatik testle doğrulandı; bu incelemede çalıştırıldı) · DENEY (ham deney çıktısıyla destekleniyor) · HEDEF (belgelenmiş, uygulanmamış) · YOK (doğrulanmadı) · ÇELİŞKİ.

**Güven düzeyi:** Yüksek (bağımsız sınama verisi ya da çok tohum + test) · Orta (tek koşu, az tohum ya da yalnızca geliştirme verisi) · Düşük (tek canlı oturum, kayıt eksikliği ya da dolaylı kanıt).

---

## K — Kod kanıtları

| ID | İddia | Kanıt türü | Dosya / fonksiyon | Sürüm | Durum | Güven |
|---|---|---|---|---|---|---|
| K-00 | Çekirdek 33 modül, 8.706 satır Python | Sayım | `nra/*.py` (`wc -l`) | 0.1.0 + 0.2 | KOD | Yüksek |
| K-01 | Dört düğüm türü ayrı sınıflardır | Kaynak | `nra/graph.py:51` `ConceptNode`, `:89` `IndexNode`, `:104` `EntryNode`, `:123` `Background` | 0.1.0 | KOD + TEST | Yüksek |
| K-02 | Anlamsal, yönlendirme ve sahiplik ilişkileri ayrı alanlarda tutulur | Kaynak | `nra/graph.py:59–66` (`exclusive_stats`, `aggregate_stats`, `semantic_parents/children`, `routing_table`, `routing_parents`) | 0.1.0 | KOD + TEST | Yüksek |
| K-03 | Çok ebeveynli yönlü döngüsüz çizge; döngü ve erişilebilirlik denetimi | Kaynak | `nra/graph.py:247` `ancestors`; `nra/invariants.py:141` `check_inv2`, `:151` `check_inv3` | 0.1.0 | KOD + TEST | Yüksek |
| K-04 | Kalıcı kimlik ve yönlendirme zinciri | Kaynak | `nra/ids.py:93` `resolve`; `nra/invariants.py:77` `check_inv1` | 0.1.0 | KOD + TEST | Yüksek |
| K-05 | Student-t ve Beta-Bernoulli öngörü; boyut bağımsızlığı; maske | Kaynak | `nra/model.py:81` `posterior_predictive`, `:134` `logpdf_parts`, `:149` `evidence` | 0.1.0 | KOD + TEST | Yüksek |
| K-06 | Doğum önseli ev sahibinin öngörüsünün κ ağırlıklı kopyasıdır | Kaynak | `nra/model.py:70` `prior_from_predictive` | 0.1.0 | KOD + TEST | Yüksek |
| K-07 | Kutu zarf ve boyut boyut üst sınır | Kaynak | `nra/envelope.py:26` `Envelope`, `:146` `EnvTable.bounds`; `nra/invariants.py:209` | 0.1.0 | KOD + TEST | Yüksek |
| K-08 | Mesajlaşan, düzey düzey sorgu; mesaj tipleri; TTL; bütçe yinelemesi | Kaynak | `nra/messages.py:31`; `nra/recognition.py:64`, `:86`, `:98`, `:141`, `:367`, `:406` | 0.1.0 | KOD + TEST | Yüksek |
| K-09 | Budama kuralı, özgüllük seçimi, rakipler, dört durum | Kaynak | `nra/recognition.py:180` `_threshold`, `:195` `_select`; `nra/selection.py:100`, `:156` | 0.1.0 | KOD + TEST | Yüksek |
| K-10 | Üç bölgeli öğrenme, kanonik sahip, tek sayım, ortak ata | Kaynak | `nra/learning.py:31` `zone_of`, `:41` `common_ancestor`, `:108` `apply_stats`, `:117` `learn` | 0.1.0 | KOD + TEST | Yüksek |
| K-11 | Havuz kümeleme, aday, ileriye dönük sınama, doğum | Kaynak | `nra/candidates.py:131` `hard_em`, `:199` `propose_candidates`, `:49` `Candidate.observe`, `:358` `decide_candidates`, `:319` `activate` | 0.1.0 | KOD + TEST | Yüksek |
| K-12 | Birleştirme, dizin kurma, terfi | Kaynak | `nra/merge.py:93`, `:171`, `:186`; `nra/indexing.py:121` `_fix_overflow`; `nra/promotion.py:107` | 0.1.0 | KOD + TEST | Yüksek |
| K-13 | Yapısal değişiklik kopyada uygulanır, değişmezler geçerse yayımlanır | Kaynak | `nra/system.py:116–133` `transaction`; `nra/invariants.py:321` `check_structural` | 0.1.0 | KOD + TEST | Yüksek |
| K-13b | Düğümler birbirine kimlikle başvurur; yerel tablolar sınırlıdır | Kaynak | `nra/graph.py:1–6`; `nra/invariants.py:265` `check_inv13` | 0.1.0 | KOD + TEST | Orta (tek süreç) |
| K-14 | Dört bellek deposu, kotalar, kayıp sayaçları | Kaynak | `nra/memory.py:34`, `:84`, `:124`, `:20`; `nra/config.py:97–106` | 0.1.0 | KOD + TEST | Yüksek |
| K-15 | Çağrışım (DIRECT / SUBTREE), olay hatırlaması, lift alt güven sınırı | Kaynak | `nra/recall.py:30`, `:70`, `:116`, `:149`, `:169` | 0.1.0 | KOD + TEST (mekanizma) | Yüksek (mekanizma) |
| K-16 | 0.2 uzantıları bayrakla açılır | Kaynak | `nra/config.py:169` `Ext`, `:209` `ext_of`; `nra/extensions.py:264` `post`; `nra/learning.py:139–160`; `nra/system.py:246`, `:269` | 0.2 | KOD + TEST | Yüksek |
| K-17 | Algılayıcı çekirdekten ayrıdır | Kaynak | `nra/schema.py:68` `EncounterRecord`; `demo_webcam/goz.py:37` `Eye`; `demo_webcam/eye_core.py:268` `_record` | 0.1.0 | KOD | Yüksek |
| K-18 | Rastgelelik tohumludur; istatistikler tam sayıdır | Kaynak | `nra/system.py:34–37`; `nra/schema.py:42` `quantize` | 0.1.0 | KOD + TEST | Yüksek |
| K-19 | Yalnızca `VISION` duyu türü kabul edilir | Kaynak | `nra/schema.py:99–100` | 0.1.0 | KOD | Yüksek |
| K-20 | Rapor sayılarını ayrı kodla doğrulayan betikler | Sayım | `bagimsiz_denetim/*.py` (21 dosya, 3.548 satır) | 0.1.0 | KOD | Orta (bu incelemede çalıştırılmadı) |
| K-21 | Yapısal değişiklik başına tam durum kopyası | Kaynak | `nra/system.py:123` `copy.deepcopy(self.state)` | 0.1.0 | KOD | Yüksek |
| K-22 | Kamera uygulamasında örnek belleği cevabı belirler | Kaynak | `demo_webcam/eye_core.py:175–193` `_visual_result`; `demo_webcam/visual_memory.py:48` `match` | 0.2 | KOD | Yüksek |

## T — Test kanıtları

Bu incelemede çalıştırıldı: `reports/management-review/test-ciktisi-pytest.txt` (107 geçti, 0 kaldı, 367 sn) ve `test-ciktisi-unittest.txt` (9 geçti, 0 kaldı).

| ID | İddia | Kanıt türü | Test | Sürüm | Durum | Güven |
|---|---|---|---|---|---|---|
| T-01 | Çekirdekte 107 test geçiyor | Çalıştırma | `tests/` (9 dosya) | 0.1.0 + 0.2 | TEST | Yüksek |
| T-02 | Öngörü dağılımları, eksik veri, doğum önseli, zarf sınırı, lift formülü | Birim | `tests/test_components.py` (9) | 0.1.0 | TEST | Yüksek |
| T-03 | Kesin rejim tam aramaya eşdeğer; ziyaret daha az | Uçtan uca | `tests/test_exact_equivalence.py` (7) | 0.1.0 | TEST | Yüksek |
| T-04 | Mesaj ve atlama ayrı sayılır; sıralama kuralları; sahip | Tümleşik | `tests/test_v010.py` (15) | 0.1.0 | TEST | Yüksek |
| T-05 | Sahne sayaçları, modlar, olay politikası, birleşme arşivi | Tümleşik | `tests/test_v010.py`, `tests/test_components.py::test_episode_policy_section_14_5` | 0.1.0 | TEST | Yüksek |
| T-06 | Deney kolları (dinamik zarf, arama sıraları, lift sınırları) | Deney kolu | `tests/test_envelope_dyn.py` (19), `test_search_arm.py` (10), `test_lift_bounds.py` (14) | 0.1.0 deney | TEST | Orta |
| T-07 | Aynı tohum aynı gidişat ve maliyet | Determinizm | `tests/test_reproducibility.py` (3) | 0.1.0 | TEST | Yüksek |
| T-08 | 0.2 uzantılarının davranışı | Birim / tümleşik | `tests/test_ext_v02.py` (12) | 0.2 | TEST | Orta (aynı gün yazıldı) |
| T-09 | Bayraklar kapalıyken 0.1.0 testleri değişmeden geçer | Regresyon | 0.1.0'ın 95 testi + `test_bayraksiz_ve_bos_ext_ayni_gecmisi_verir` | 0.1.0 ↔ 0.2 | TEST | Yüksek |
| T-10 | 15 değişmezin her biri için otomatik test | Değişmez | `tests/test_invariants.py` (18): `test_inv1_…` … `test_inv15_…` | 0.1.0 | TEST | Yüksek |
| T-11 | Kamera düzeneği testleri | Birim / uçtan uca | `demo_webcam/test_learning.py` (8), `test_api.py` (1) | 0.2 | TEST | Orta |

## D — Deney kanıtları

| ID | İddia | Kanıt türü | Dosya / deney | Sürüm | Durum | Güven |
|---|---|---|---|---|---|---|
| D-01 | Kesin rejim 6.100 sorgunun hepsinde tam aramayla aynı sonucu verdi | Ham sonuç + rapor | `results/run_full/constructed_*.json` (15 dosya; `exact.equivalent_rate = 1.0`, bu incelemede yeniden okundu), `learned_*.json` (8 dosya); `NRA_v0.1_Simulasyon_Raporu.md` Bölüm 8 | 0.1.0 | DENEY | Yüksek |
| D-02 | Sorgu başına ziyaret 8,8 → 72,4 → 642,1 (100 / 1.000 / 10.000 kavram); atlama 33,9 → 441,7 → 5.819,6; büyüme üssü 0,94 (ziyaret), 1,13 (atlama); bütçeli hedef üretim kolunda tutmadı | Ham sonuç (ortalamalar bu incelemede yeniden hesaplandı) + rapor (üsler) | `results/run_full/constructed_*.json`; simülasyon raporu 9.1, 9.3, 9.10 | 0.1.0 | DENEY | Yüksek (5 sınama tohumu) |
| D-03 | Artımlı öğrenme, 100 kategori: 79–92 kavram, doğruluk 0,34–0,45 (ort. 0,397); reddedilen yapısal değişiklik 0; çok ebeveynli kavram oluşmadı | Ham sonuç + rapor | `results/run_full/learned_100_*.json`; simülasyon raporu 9.5 | 0.1.0 | DENEY | Yüksek |
| D-04 | 1.000 kategori: doğruluk 0,069 ± 0,016 (10 tohum); 0,070 (3 tohum); karşılaşmaların yaklaşık yarısı açıklanamayan bölgede | Ham sonuç | `results/karsilastirma/test/summary.json` (`soru1.1000.nra`); `results/run_full/learned_1000_*.json` | 0.1.0 | DENEY | Yüksek |
| D-05 | 100 kategoride NRA 0,424 ± 0,045; COBWEB 0,543 ± 0,037 (aynı kavram sayısı), 0,639 ± 0,031 (aynı bellek); etiketli referans 0,515. 1.000 kategoride COBWEB 0,115 ± 0,023 ve 0,063 ± 0,076 | Ham sonuç | `results/karsilastirma/test/summary.json` (`soru1`); `NRA_Karsilastirma_Raporu.md` Bölüm 1 | 0.1.0 | DENEY | Yüksek (10 sınama tohumu, tek kullanım, önceden yazılmış protokol) |
| D-06 | 10.000 kavramda %95 isabette NRA 2.765, HNSW 334 skor hesabı (oran 8,28); deney kolu 403 (oran 1,21); büyüme üsleri 0,93 / 0,57 / 0,33; kavram başına dizin belleği 68 / 1.112 / 50 sayı | Rapor (ham dosyadan türetilmiş) | `NRA_Karsilastirma_Raporu.md` Bölüm 1 madde 5–7; `summary.json` (`soru2`) | 0.1.0 + deney kolu | DENEY | Yüksek |
| D-07 | Erken kategorilerin doğruluğu yeni kategoriler geldikçe düştü (esnek 0,735 → 0,523) | Rapor | Simülasyon raporu 9.7 | 0.1.0 | DENEY | Orta (3 tohum; ham dosya bu incelemede açılmadı) |
| D-08 | Lift alt güven sınırının kapsaması nominal %95'in altında (DIRECT 0,71; SUBTREE 0,86) | Rapor | Simülasyon raporu 9.9; `results/coverage/` | 0.1.0 | DENEY | Orta (yalnızca geliştirme dünyaları) |
| D-09 | 48 nesne, ad verilerek öğretim: doğruluk 0,333 → 0,875; tek kavram oranı 0,333 → 1,00; yeni nesnede yanlış tanıma 0,889 → 0,861; gözlem süresi 2,8 ms → 18,1 ms. Örnek kanıtı ve boyut ağırlığı kolları ölçütü geçmedi | Ham sonuç | `iyilestirme_onerisi/olc_sinama.json`; `STAGE0_freeze.json` (önceden yazılmış ölçütler) | 0.1.0 ↔ 0.2 | DENEY | Orta (tek koşu; sentetik biçimler) |
| D-10 | Ad verilmeden öğretim: 0,333 → 0,281 (sınama); 0,276 → 0,234 (geliştirme) | Ham sonuç | `iyilestirme_onerisi/olc_sinama.json`, `measure_development.json` | 0.1.0 ↔ 0.2 | DENEY | Orta |
| D-11 | Gerçek kamera: öğretilen 35 soruda NRA 32, örnek belleği 30 doğru; öğretilmemiş 12 soruda yanlış tanıma NRA 6, örnek belleği 4 | Ham kayıt | `demo_webcam/deney_kayitlari/deney-20261122-203259.json` | 0.2 | DENEY | Düşük (tek oturum; yerleştirme hatası şüphesi; kullanıcı gruplandırmanın hatalı olduğunu bildirdi) |
| D-12 | Aday kuyruğu: 100 kategoride 0,454 → 0,518 ve 0,406 → 0,480; 1.000 kategoride (tohum 1000) açıklanamayan oran 0,613 → 0,057, kavram 94 → 259, doğruluk 0,055 → 0,178, süre 141 sn → 806 sn | Ham sonuç | `iyilestirme_onerisi/p4_sentetik_100.json`, `p4_synthetic_1000.json` | 0.2 kolu | DENEY | Orta-düşük (yalnızca geliştirme tohumları; 1.000'de tek tohum) |
| D-13 | Telefon dizisi: 0.1.0'da 24 öğretimin 7'si tanındı, ayrı sorgu tanınmadı; 0.2'de (adlı) 24/24 ve sorgu tanındı; 2048 boyutlu ham girdiyle 24 gözlemde kavram doğmadı | Test + ham sonuç | `demo_webcam/test_learning.py::test_existing_phone_regression_…`, `::test_v02_named_phone_…`; `iyilestirme_onerisi/nra2048_olcum.json` | 0.1.0 ↔ 0.2 | TEST + DENEY | Orta (tek kayıtlı dizi; geliştirme verisi) |
| D-14 | Uzlaşma kuralı açıkken birleşik cevapta doğru tanıma 0,531 → 0,870, yeni nesnede yanlış tanıma 0,028 → 0,472 | Ham sonuç | `iyilestirme_onerisi/olc_duzenek_cok_nesne_sinama.json`; `demo_webcam/eye_core.py:48` (varsayılan kapalı) | 0.2 | DENEY | Orta |
| D-15 | Öğretilmemiş benzer nesnede (plastik şişe) örnek belleği yanılırken NRA reddetti | Gözlem | Kayıt dosyası yok; yalnızca oturum notu | 0.2 | YOK | Düşük (D-11 ile çelişen tek gözlem) |

## B — Belge, tutarlılık ve açık noktalar

| ID | İddia | Kanıt türü | Kaynak | Sürüm | Durum | Güven |
|---|---|---|---|---|---|---|
| B-01 | İstekte "13 mimari değişmez" denir; şartname ve kodda 15 vardır | Karşılaştırma | `NRA_v0.1_Sozlesme.md` Bölüm 12 (INV-1 … INV-15); `tests/test_invariants.py` | 0.1.0 | ÇELİŞKİ | Yüksek |
| B-02 | Simülasyon raporu "yaklaşık 8.100 satır, 95 sınama" der; bugün 8.706 satır, 107 test | Karşılaştırma | `NRA_v0.1_Simulasyon_Raporu.md` Bölüm 1; K-00, T-01 | 0.1.0 ↔ 0.2 | ÇELİŞKİ (güncellenmemiş belge) | Yüksek |
| B-03 | Yürürlükteki şartname 0.1.0; kod 0.1.0'da tanımlı olmayan uzantılar içerir; 0.2 taslağı (rc4) dondurulmadı | Belge | `NRA_v0.2_Sozlesme_taslak.md` başlık ve Bölüm 14.13–14.18, 20 | 0.2 | KOD + belge | Yüksek |
| B-04 | Kamera uygulamasında ekrandaki cevabı NRA değil örnek belleği verir | Kaynak | K-22; `demo_webcam/README.md` | 0.2 | KOD | Yüksek |
| B-05 | Sürüm denetimi yok | Gözlem | Proje kökünde `.git` yok; `yedek_0.1.0_20261122/` elle yedek | — | KOD (yokluk) | Yüksek |
| B-08 | Mimaride sinir ağı yoktur | Kaynak | `nra/` içinde ağ kütüphanesi kullanılmıyor; bağımlılıklar `numpy`, `scipy` | 0.1.0 | KOD | Yüksek |
| B-10 | Çağrışım ve olay belleğinin yararı, dağıtık çalışma, mesaj kaybına dayanıklılık ölçülmedi | Belge | Simülasyon raporu 9.8 ("ayrı bir ölçüt tanımlı değil"); karşılaştırma raporu Bölüm 1 sonuç paragrafı | 0.1.0 | YOK | Yüksek (yokluk belgeli) |
| B-11 | `NEIGHBOR_HELLO` mesaj tipi ayrılmış, kullanılmıyor | Belge + kaynak | Şartname 6.3; `nra/messages.py` | 0.1.0 | HEDEF | Yüksek |
| B-12 | "Merkezi tablo yok" mantıksal düzeyde doğrudur; simülasyon tek süreçtedir | Kaynak | `nra/graph.py:200` `State.nodes`; şartname 6.1 | 0.1.0 | KOD; dağıtım YOK | Orta |
| B-13 | INV-10 metni 0.2'deki geçici kavram bildirimiyle güncellenmedi | Karşılaştırma | Şartname Bölüm 12; `nra/extensions.py:325–338`; taslak 14.14 | 0.2 | ÇELİŞKİ (belge güncellemesi gerekli) | Orta |
| B-14 | 22 Kasım'daki iki ön canlı testin kaydı dosyaya yazılmadı | Gözlem | `demo_webcam/deney_kayitlari/` içinde tek kayıt | 0.2 | YOK | Yüksek (yokluk) |
| B-15 | Öğrenilmiş graflarda çok ebeveynli kavram oluşmadı | Rapor | Simülasyon raporu 9.5 | 0.1.0 | DENEY (olumsuz) | Yüksek |
| B-16 | 0.2 uzantıları ve ölçümleri bu raporu hazırlayan aynı asistanla aynı gün yazıldı | Beyan | `NRA_Iyilestirme_Onerisi.md` Bölüm 8 | 0.2 | — | Bağımsızlık sınırı |

## M — Mühendislik durumu

| ID | İddia | Kanıt türü | Kaynak | Durum | Güven |
|---|---|---|---|---|---|
| M-01 | Paketleme, kurulum betiği, API belgesi, sürekli tümleştirme yok | Gözlem | Kökte `pyproject.toml`, `setup.py`, `requirements.txt`, CI yapılandırması bulunmuyor | KOD (yokluk) | Yüksek |
| M-02 | Durum dosyaları `pickle` biçimindedir | Kaynak | `demo_webcam/eye_core.py:300–311` | KOD | Yüksek |
| M-03 | Kapsam ölçümü ve performans regresyon testi yok | Gözlem | `tests/` | KOD (yokluk) | Yüksek |

## Grafik kaynakları

| Grafik | Dosya | Ham kaynak | Üreten betik |
|---|---|---|---|
| G1 | `grafikler/g1_kategori_dogruluk.png` | `results/karsilastirma/test/summary.json` | `grafikler/grafik_uret.py` |
| G2/G7 | `grafikler/g2_g7_kavram_sorgu_maliyeti.png` | `results/run_full/constructed_*.json` | aynı |
| G3 | `grafikler/g3_yontem_karsilastirma.png` | `results/karsilastirma/test/summary.json` | aynı |
| G4 | `grafikler/g4_surum_karsilastirma.png` | `iyilestirme_onerisi/olc_sinama.json` | aynı |
| G5 | `grafikler/g5_gercek_kamera.png` | `demo_webcam/deney_kayitlari/deney-20261122-203259.json` | aynı |
| G6 | `grafikler/g6_bellek_kavram.png` | `results/run_full/learned_*.json` | aynı |
| G8 | `grafikler/g8_ogrenme_sureci.png` | `results/run_full/learned_*.json` | aynı |
| G9 | `grafikler/g9_aday_kuyrugu.png` | `iyilestirme_onerisi/p4_sentetik_*.json` | aynı |

## Bu incelemede doğrulanmayan kaynaklar

- `bagimsiz_denetim/` betikleri çalıştırılmadı; varlıkları ve kapsamları kaydedildi.
- Deney kolu modülleri (`envelope_dyn*`, `search_arm*`, `lift_bounds`, `coverage`) satır satır okunmadı; sonuçları projenin raporundan alındı.
- `results/karsilastirma/*/durum/` altındaki durum dosyaları açılmadı.
- Kamera görüntüleri ve bellek yedekleri mahremiyet nedeniyle açılmadı.
- Güncel akademik literatür taraması yapılmadı.
