# src/comparison/ — Comparison baselines (COBWEB/CLASSIT, HNSW and their combination)

*Türkçe: Karşılaştırma tabanları (COBWEB/CLASSIT, HNSW ve birleşimleri)*

**English.** This package implements the pre-registered comparison of NRA against established methods required by section 15.3 of the v0.1 specification: COBWEB/CLASSIT (concept-hierarchy learning), HNSW (approximate nearest-neighbour search) and the combination of the two. The protocol, `PROTOKOL.md`, was approved on 16 November 2026 before any run; it fixes the questions, seeds, thresholds and reading rules. The `nra` package is only imported, never modified. Every method is scored with the same scorer that NRA uses (spec 7.5). Results are written to `results/comparison/` and the final report is `docs/reports/comparison-report.tr.md`.

Entry points (run from the repository root; the worker count is set with the `KARS_ISCI` environment variable, default 14):

```bash
python -m comparison.kos dogrula                        # verify the setup against results/run_full
python -m comparison.kos arama-nra <asama>              # search jobs, NRA (asama = gelistirme | sinama)
python -m comparison.kos ogrenme-nra <asama> <K> <n_enc>
python -m comparison.kos on-sec | dondur | sinama-hnsw  # steps handled by kos2.py
python -m comparison.analiz                             # analysis -> results/comparison/sinama/ozet.json, ozet.md
python -m comparison.denetim                            # independent re-computation of the main numbers
python -m comparison.rapor_yaz                          # regenerate comparison-report.tr.md
python -m comparison.ozet <output.json>                 # SHA-256 of src/nra/ and src/comparison/ sources
python -m pytest src/comparison/tests -q                # unit tests
```

**Why the file names are not translated.** `results/comparison/donmus_secimler.json` (the frozen selections) stores the SHA-256 hash of every source file in `src/nra/` and `src/comparison/`, keyed by its path (`src/comparison/ozet.py`). Renaming a file would break this provenance record, so the Turkish names stay and are explained below.

**Türkçe.** Bu paket, v0.1 şartnamesinin 15.3. bölümünün istediği, NRA'nın var olan yöntemlerle önceden kayda geçirilmiş karşılaştırmasını uygular: COBWEB/CLASSIT (kavram hiyerarşisi öğrenme), HNSW (yaklaşık en yakın komşu araması) ve ikisinin birleşimi. Protokol (`PROTOKOL.md`) 16 Kasım 2026'da, hiçbir koşudan önce onaylandı; soruları, tohumları, eşikleri ve okuma kurallarını sabitler. `nra` paketi yalnızca içe aktarılır, değiştirilmez. Her yöntem NRA'nın kullandığı puanlayıcıyla puanlanır (şartname 7.5). Sonuçlar `results/comparison/` altına yazılır; nihai rapor `docs/reports/comparison-report.tr.md` dosyasıdır. Komutlar yukarıdaki gibidir; işçi sayısı `KARS_ISCI` ortam değişkeniyle verilir (varsayılan 14).

**Dosya adları neden çevrilmedi.** `results/comparison/donmus_secimler.json` (dondurulmuş seçimler), `src/nra/` ve `src/comparison/` altındaki her kaynak dosyanın SHA-256 özetini dosya yoluna göre saklar (`src/comparison/ozet.py`). Dosya adını değiştirmek bu köken kaydını bozar; bu yüzden Türkçe adlar korunur ve aşağıda açıklanır.

| File | What it does (EN) | Ne yapar (TR) |
|---|---|---|
| `PROTOKOL.md` | The comparison protocol (*protokol* = protocol), approved 16 Nov 2026: questions, methods, seeds, thresholds, reading rules; later implementation details go to its Appendix C. | Karşılaştırma protokolü, 16 Kasım 2026'da onaylandı: sorular, yöntemler, tohumlar, eşikler, okuma kuralları; uygulamada çıkan ayrıntılar Ek C'ye yazılır. |
| `__init__.py` | Package marker; defines the results folder and the location of the cross-check packages (`_paketler/`, not distributed). | Paket tanımı; sonuç klasörünü ve çapraz denetim paketlerinin yerini (`_paketler/`, dağıtılmaz) belirler. |
| `analiz.py` | *analiz* = analysis. Analyses and labels the test-phase results (PROTOKOL 9) with the thresholds written in the protocol; writes `sinama/ozet.json` and `ozet.md`. | Sınama sonuçlarını protokoldeki eşiklerle çözümler ve etiketler (PROTOKOL 9); `sinama/ozet.json` ve `ozet.md` yazar. |
| `cobweb.py` | COBWEB/CLASSIT implementation (PROTOKOL 5.2): Fisher (1987) control structure, CLASSIT numeric features, missing features not counted. | COBWEB/CLASSIT uygulaması (PROTOKOL 5.2): Fisher (1987) denetim yapısı, CLASSIT sayısal özellikleri, eksik özellik sayılmaz. |
| `denetim.py` | *denetim* = audit. Independently recomputes the report's main numbers from raw per-seed files without `analiz.py`/`olcu.py`, and checks seeds, failed jobs, freeze time and file hashes. | Rapordaki başlıca sayıları ham tohum dosyalarından `analiz.py`/`olcu.py` kullanmadan yeniden hesaplar; tohumları, başarısız işleri, dondurma zamanını ve dosya özetlerini denetler. |
| `donusum.py` | *dönüşüm* = conversion. Converts hierarchies into an NRA-format graph and cuts the COBWEB tree down (PROTOKOL 4.2, 5.3, 5.4) so all methods use NRA's own scorer. | Hiyerarşileri NRA biçimli grafa çevirir, COBWEB ağacını indirir (PROTOKOL 4.2, 5.3, 5.4); böylece her yöntem NRA'nın puanlayıcısından geçer. |
| `hnsw.py` | HNSW implementation (PROTOKOL 6.2) after Malkov and Yashunin (2020), Algorithms 1, 2, 4, 5; distances precomputed, only requested ones are counted. | HNSW uygulaması (PROTOKOL 6.2), Malkov ve Yashunin (2020) Algoritma 1, 2, 4, 5; uzaklıklar önceden hesaplanır, yalnızca istenenler sayılır. |
| `isler.py` | *işler* = jobs. Experiment jobs (PROTOKOL 5–7): NRA search/learning, HNSW search, COBWEB learning, combination; each job runs for one (world, seed) and returns a dict. | Deney işleri (PROTOKOL 5–7): NRA arama/öğrenme, HNSW arama, COBWEB öğrenme, birleşim; her iş bir (dünya, tohum) için çalışır ve sözlük döndürür. |
| `kos.py` | *koş* = run. Run driver (PROTOKOL 8): `dogrula`, `arama-nra`, `arama-hnsw1/2`, `ogrenme-nra`, `cobweb1/2`, `cobweb-ek-izgara`; other subcommands go to `kos2.py`. Existing outputs are not re-run. | Koşu yürütücüsü (PROTOKOL 8): `dogrula`, `arama-nra`, `arama-hnsw1/2`, `ogrenme-nra`, `cobweb1/2`, `cobweb-ek-izgara`; öteki alt komutlar `kos2.py`'ye gider. Var olan çıktı yeniden koşulmaz. |
| `kos2.py` | Continuation of the run driver: pre-selection (`on-sec`), combination (`birlesim`), freeze (`dondur`, refuses to overwrite `donmus_secimler.json`), test steps (`sinama-hnsw`, `cobweb-ek`) (PROTOKOL 7, 8.3–8.5). Invoked through `python -m comparison.kos`. | Yürütücünün devamı: ön seçim (`on-sec`), birleşim (`birlesim`), dondurma (`dondur`; `donmus_secimler.json` varsa reddeder), sınama adımları (`sinama-hnsw`, `cobweb-ek`) (PROTOKOL 7, 8.3–8.5). `python -m comparison.kos` ile çağrılır. |
| `olcu.py` | *ölçü* = measure. Shared scorer, memory count and statistics (PROTOKOL 4.3, 4.4, 5.5, 9.1); batched exhaustive search checked against `nra`'s own functions. | Ortak puanlayıcı, bellek sayımı ve istatistik (PROTOKOL 4.3, 4.4, 5.5, 9.1); toplu tam arama `nra`'nın kendi işlevleriyle denetlenir. |
| `on_birlesim.py` | Pre-run of the combination (merge) step: runs the combination job for candidate selections while HNSW round 2 is still running; `kabul` copies the pre-run matching the final selection, otherwise it is re-run. Usage: `python -m comparison.on_birlesim kos <K> <n_enc> <etiket> [hnsw JSON]` / `kabul`. | Birleşim işinin geliştirme ön koşusu: HNSW 2. turu sürerken olası seçimlerle koşar; `kabul` kesinleşen seçimle aynı olan ön koşuyu kopyalar, yoksa iş yeniden koşulur. |
| `ozet.py` | *özet* = summary / digest. SHA-256 hashes of the `src/nra/` and `src/comparison/` sources (PROTOKOL 8.4, 8.5). Usage: `python -m comparison.ozet <out.json>`. | `src/nra/` ve `src/comparison/` kaynaklarının SHA-256 özetleri (PROTOKOL 8.4, 8.5). |
| `rapor_metni.py` | *rapor metni* = report text. The prose of the comparison report; all numbers are filled from `ozet.json`, `donmus_secimler.json` and verification files (no hand-typed results). | Karşılaştırma raporunun metni; bütün sayılar `ozet.json`, `donmus_secimler.json` ve doğrulama dosyalarından gelir (elle yazılmış sonuç yok). |
| `rapor_yaz.py` | *rapor yaz* = write report. Generates `comparison-report.tr.md` from the result files. | Sonuç dosyalarından `comparison-report.tr.md` dosyasını üretir. |
| `secim.py` | *seçim* = selection. Selection rules on development seeds (PROTOKOL 6.3, 8.3) and freezing (8.4); reads only `results/comparison/gelistirme/`. | Geliştirme tohumlarında seçim kuralları (PROTOKOL 6.3, 8.3) ve dondurma (8.4); yalnızca `results/comparison/gelistirme/` okunur. |
| `sinama_hnsw_kalan.py` | *sınama HNSW kalan* = remaining HNSW test jobs. Runs the still-queued HNSW test jobs on idle cores with the same frozen settings and seeds as `kos2.sinama_hnsw`. Usage: `python -m comparison.sinama_hnsw_kalan <workers>`. | Sınamadaki HNSW işlerinden kuyrukta bekleyenleri boştaki çekirdeklerde, `kos2.sinama_hnsw` ile aynı donmuş ayar ve tohumlarla koşar. |
| `tablolar.py` | *tablolar* = tables. Markdown tables built directly from `ozet.json`. | `ozet.json` dosyasından doğrudan Markdown tabloları. |
| `tohum.py` | *tohum* = seed. Seed sets and phase check (PROTOKOL 8.1): refuses a test seed in the development phase and vice versa. | Tohum kümeleri ve aşama denetimi (PROTOKOL 8.1): geliştirmede sınama tohumunu, sınamada geliştirme tohumunu reddeder. |
| `capraz/` | *çapraz* = cross-check against reference packages; see [`capraz/README.md`](crosscheck/README.md). | Başvuru paketleriyle çapraz denetim; bkz. [`capraz/README.md`](crosscheck/README.md). |
| `duman/` | *duman* = smoke tests written while drafting the protocol; see [`duman/README.md`](smoke/README.md). | Protokol yazılırken kullanılan duman denemeleri; bkz. [`duman/README.md`](smoke/README.md). |
| `sinamalar/` | *sınamalar* = tests (unit tests); see [`sinamalar/README.md`](tests/README.md). | Birim sınamaları; bkz. [`sinamalar/README.md`](tests/README.md). |

**More / Daha fazlası:** [EN-Code-Guide](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/EN-Code-Guide) · [EN-Reproducing-Experiments](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/EN-Reproducing-Experiments) · [TR-Kod-Rehberi](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/TR-Kod-Rehberi) · [TR-Deneyleri-Yeniden-Uretme](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/TR-Deneyleri-Yeniden-Uretme)
