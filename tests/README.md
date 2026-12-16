# tests/ — Core test suite

*Türkçe: Çekirdek sınama takımı*

**English.** Pytest tests for the `src/nra/` package: components, every invariant of section 12, exact equivalence with exhaustive search, reproducibility, provisions specific to spec 0.1.0, the separate experimental arms and the 0.2 extensions. Test worlds use seeds separate from the development seeds (1000–1009). The full run takes several minutes (the review run in `docs/management-review/test-output-pytest.txt` reported 107 passed). Run from the repository root:

```bash
python -m pytest tests
```

**Türkçe.** `src/nra/` paketi için pytest sınamaları: bileşenler, Bölüm 12'deki her değişmez, tam aramayla kesin eşdeğerlik, yeniden üretilebilirlik, şartname 0.1.0'a özgü hükümler, ayrı deney kolları ve 0.2 uzantıları. Sınama dünyaları geliştirme tohumlarından (1000–1009) ayrı tohumlar kullanır. Tam koşu birkaç dakika sürer (`docs/management-review/test-output-pytest.txt` içindeki inceleme koşusu: 107 geçti). Proje kökünden yukarıdaki komutla çalıştırılır.

| File | What it tests (EN) | Neyi sınar (TR) |
|---|---|---|
| `conftest.py` | Shared pytest fixtures; test worlds use seeds separate from the development seeds. | Ortak sınama düzenekleri; sınama dünyaları geliştirme tohumlarından ayrı tohumlar kullanır. |
| `test_components.py` | Components: probability model, envelope bound, lift LCB, episode memory, three-zone rule and the configuration point of the approved rules. | Bileşenler: olasılık modeli, zarf sınırı, lift LCB, olay belleği, üç bölgeli kural ve onaylanan kuralların yapılandırma noktası. |
| `test_invariants.py` | One automatic test for each invariant INV-1 … INV-15 (§12). | Her değişmez (INV-1 … INV-15) için otomatik sınama (§12). |
| `test_exact_equivalence.py` | Exact regime (§7.7): the best-evidence concept equals exhaustive search on every query, on constructed (100, 1000 concepts, multi-parent) and learned graphs, including NO_MATCH cases. | Kesin rejim (§7.7): en yüksek kanıtlı kavram her sorguda tam aramayla aynı; kurulmuş (100, 1000 kavram, çok ebeveynli) ve öğrenilmiş graflarda, NO_MATCH dahil. |
| `test_reproducibility.py` | Results are reproducible given the seed (§6.1). | Sonuçlar tohum verilerek yeniden üretilebilir (§6.1). |
| `test_v010.py` | Provisions specific to 0.1.0: canonical owner and single count (§8.2), message and hop counts (§6.3), scene counters and the two recall modes (§8.3, §11.2), episode memory (§11.3). | 0.1.0'a özgü hükümler: kanonik sahip ve tek sayım (§8.2), mesaj ve atlama sayıları (§6.3), sahne sayaçları ve iki hatırlama modu (§8.3, §11.2), olay belleği (§11.3). |
| `test_search_arm.py` | Search-core arm: functional envelope safety, exactness in four arms, box + level equal to production, request–reply matching and termination in best_first. | Arama çekirdeği kolu: fonksiyonel zarfın güvenliği, dört kolda kesinlik, box + level'ın üretimle aynılığı, best_first'te istek–yanıt eşleşmesi ve sonlanma. |
| `test_envelope_dyn.py` | Envelope update during learning (shadow arm): published envelope always above the true one, safety after structural changes, exactness at checkpoints, shadow does not change production answers or counters. | Öğrenme sırasında zarf güncellemesi (gölge kol): yayımlanan zarf her sürümde gerçek zarfın üstünde, yapısal değişikliklerden sonra güvenlik, denetim noktalarında kesinlik, gölge üretim cevaplarını ve sayaçlarını değiştirmez. |
| `test_lift_bounds.py` | Helpers of the lift lower-bound methods (CUR, CP, BOOT) of the separate arm. | Ayrı kolun lift alt sınırı yöntemlerinin (CUR, CP, BOOT) yardımcıları. |
| `test_ext_v02.py` | New behaviour of the 0.2 extensions P1–P6; that behaviour stays 0.1.0 with flags off is covered by the reproducibility and exact-equivalence tests. | 0.2 uzantılarının (P1–P6) yeni davranışı; bayraklar kapalıyken 0.1.0 davranışının korunmasını yeniden üretilebilirlik ve kesin eşdeğerlik sınamaları sınar. |

**More / Daha fazlası:** [EN-Code-Guide](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/EN-Code-Guide) · [EN-Reproducing-Experiments](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/EN-Reproducing-Experiments) · [TR-Kod-Rehberi](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/TR-Kod-Rehberi) · [TR-Deneyleri-Yeniden-Uretme](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/TR-Deneyleri-Yeniden-Uretme)
