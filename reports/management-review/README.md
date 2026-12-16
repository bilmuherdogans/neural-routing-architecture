# reports/management-review/ — Management review package

*Türkçe: Yönetim değerlendirme paketi*

**English.** An independent technical and strategic assessment of NRA prepared on 22 November 2026 for decision makers. It reviews the frozen specification 0.1.0, the 0.2.0-rc4 draft, the `nra/` code, the tests (re-run during the review) and the raw experiment outputs. The four documents (in Turkish, with English file names) cite evidence with bracketed identifiers such as `[D-05]`, which point to rows of `NRA_EVIDENCE_REGISTER.md`. The charts are generated only from raw result files in the repository:

```bash
python reports/management-review/grafikler/grafik_uret.py
```

**Türkçe.** NRA'nın karar vericiler için 22 Kasım 2026'da hazırlanmış bağımsız teknik ve stratejik değerlendirmesi. Dondurulmuş 0.1.0 şartnamesini, 0.2.0-rc4 taslağını, `nra/` kodunu, testleri (inceleme sırasında yeniden çalıştırıldı) ve ham deney çıktılarını inceler. Dört belge (Türkçe, dosya adları İngilizce) kanıtları `[D-05]` gibi köşeli ayraçlı kimliklerle gösterir; bunlar `NRA_EVIDENCE_REGISTER.md` satırlarına karşılık gelir. Grafikler yalnızca depodaki ham sonuç dosyalarından üretilir (komut yukarıda).

| File | What it is (EN) | Ne olduğu (TR) |
|---|---|---|
| `NRA_EXECUTIVE_REPORT.md` | Executive assessment report: summary findings for management. | Yönetici değerlendirme raporu: yönetim için özet bulgular. |
| `NRA_TECHNICAL_ASSESSMENT.md` | Technical and scientific assessment in detail, with evidence classes (verified by code, by test, supported by experiment, design goal, not yet verified, contradictory). | Ayrıntılı teknik ve bilimsel değerlendirme; kanıt sınıflarıyla (kodla doğrulandı, testle doğrulandı, deneyle desteklendi, tasarım hedefi, henüz doğrulanmadı, çelişkili). |
| `NRA_MANAGEMENT_PRESENTATION.md` | Draft management presentation: 20 slides with speaker notes. | Yönetim sunumu taslağı: konuşmacı notlu 20 slayt. |
| `NRA_EVIDENCE_REGISTER.md` | Evidence register: traceable evidence for the claims in the three documents above, grouped into code (K), test (T), experiment (D), document/consistency (B) and engineering (M) rows, plus chart sources. | Kanıt kayıt defteri: üç belgedeki iddiaların izlenebilir kanıtları; kod (K), test (T), deney (D), belge/tutarlılık (B) ve mühendislik (M) satırları, grafik kaynakları. |
| `test-ciktisi-pytest.txt` | *test çıktısı* = test output. Output of the core pytest suite (`tests/`) re-run during the review (107 passed). | İnceleme sırasında yeniden çalıştırılan çekirdek pytest takımının (`tests/`) çıktısı (107 geçti). |
| `test-ciktisi-unittest.txt` | Output of the webcam demo's unittest suite (`demo_webcam/test_learning.py`, 9 tests, OK). | Webcam düzeneğinin unittest takımının çıktısı (`demo_webcam/test_learning.py`, 9 test, OK). |
| `grafikler/grafik_uret.py` | *grafik üret* = generate charts. Builds the charts from raw result files only; writes nothing to source or result files. | Grafikleri yalnızca ham sonuç dosyalarından üretir; kaynak koda ve sonuç dosyalarına yazmaz. |
| `grafikler/g1_kategori_dogruluk.png` | Chart G1: number of categories and accuracy, NRA 0.1.0 and COBWEB (*kategori doğruluk*). | Grafik G1: kategori sayısı ve doğruluk, NRA 0.1.0 ve COBWEB. |
| `grafikler/g2_g7_kavram_sorgu_maliyeti.png` | Chart G2/G7: number of concepts and query cost (exact regime, 0.1.0) (*kavram, sorgu maliyeti*). | Grafik G2/G7: kavram sayısı ve sorgu maliyeti (kesin rejim, 0.1.0). |
| `grafikler/g3_yontem_karsilastirma.png` | Chart G3: comparison of methods on the same data under the pre-registered protocol (*yöntem karşılaştırma*). | Grafik G3: yöntem karşılaştırması (aynı veri, önceden yazılmış protokol). |
| `grafikler/g4_surum_karsilastirma.png` | Chart G4: version comparison on 48 synthetic objects, unseen test set (*sürüm karşılaştırma*). | Grafik G4: sürüm karşılaştırması, 48 sentetik nesne, hiç bakılmamış sınama kümesi. |
| `grafikler/g5_gercek_kamera.png` | Chart G5: real-camera experiment, 12 objects, named teaching, one session (*gerçek kamera*). | Grafik G5: gerçek kamera deneyi (12 nesne, adlı öğretim, tek oturum). |
| `grafikler/g6_bellek_kavram.png` | Chart G6: memory records vs number of concepts, learned graphs, 0.1.0 (*bellek, kavram*). | Grafik G6: bellek kalemleri ve kavram sayısı (öğrenilmiş graflar, 0.1.0). |
| `grafikler/g8_ogrenme_sureci.png` | Chart G8: number of concepts and query cost during learning, 0.1.0 (*öğrenme süreci* = learning process). | Grafik G8: öğrenme süresince kavram sayısı ve sorgu maliyeti (0.1.0). |
| `grafikler/g9_aday_kuyrugu.png` | Chart G9: the candidate queue (spec item 14.15), development seeds only (*aday kuyruğu*). | Grafik G9: aday kuyruğu (14.15), yalnızca geliştirme tohumları. |

**More / Daha fazlası:** [EN-Code-Guide](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/EN-Code-Guide) · [EN-Reproducing-Experiments](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/EN-Reproducing-Experiments) · [TR-Kod-Rehberi](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/TR-Kod-Rehberi) · [TR-Deneyleri-Yeniden-Uretme](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/TR-Deneyleri-Yeniden-Uretme)
