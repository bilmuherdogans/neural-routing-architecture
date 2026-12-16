# Kaynaklar

Bu sayfa iki tür kaynağı toplar: (1) proje sahibinin Celsus Hub'da 14 Aralık 2026'da yayımladığı makalenin kaynakçası (makaledeki numaralarla, olduğu gibi) ve dondurulmuş şartnamenin "Önceki çalışmalar" listesi; (2) depodaki proje belgeleri, her biri için tek satırlık açıklama ve bağlantıyla. Wiki sayfalarındaki köşeli parantezli numaralar (ör. [6]) birinci tablodaki makale kaynaklarına işaret eder.

## İçindekiler

1. [Makalenin kaynakçası](#1-makalenin-kaynakçası)
2. [Şartnamenin önceki çalışmalar listesi](#2-şartnamenin-önceki-çalışmalar-listesi)
3. [Makalenin kendisi ve şekilleri](#3-makalenin-kendisi-ve-şekilleri)
4. [Proje belgeleri (`docs/`)](#4-proje-belgeleri-docstr)
5. [Kod ve ölçüm klasörleri](#5-kod-ve-ölçüm-klasörleri)

---

## 1. Makalenin kaynakçası

Makaledeki kaynakça, numara sırasıyla aşağıdaki gibidir. Künyeler makalede yazıldığı biçimde aktarılmıştır.

| No | Künye | Makalede nerede kullanıldı | Wiki sayfası |
|---|---|---|---|
| [1] | Azevedo, F. A. C. ve ark. (2009). Equal numbers of neuronal and nonneuronal cells make the human brain an isometrically scaled-up primate brain. *Journal of Comparative Neurology*, 513(5), 532–541. | Beyinde yaklaşık seksen altı milyar nöron | [Beyin ve Yönlendirme Benzetmesi](TR-Beyin-ve-Yonlendirme-Benzetmesi) |
| [2] | Hebb, D. O. (1949). *The Organization of Behavior*. Wiley. | Kavramın birlikte etkinleşen nöron topluluğu olarak görülmesi; bilginin bağlantı gücünde saklanması | [Beyin ve Yönlendirme Benzetmesi](TR-Beyin-ve-Yonlendirme-Benzetmesi) |
| [3] | Teyler, T. J. ve DiScenna, P. (1986). The hippocampal memory indexing theory. *Behavioral Neuroscience*, 100(2), 147–154. | Hipokampusun anılar için bir tür dizin görevi gördüğü kuramı | [Beyin ve Yönlendirme Benzetmesi](TR-Beyin-ve-Yonlendirme-Benzetmesi) |
| [4] | Fisher, D. H. (1987). Knowledge acquisition via incremental conceptual clustering. *Machine Learning*, 2, 139–172. | Artımlı kavram oluşturmanın bilinen yöntemi COBWEB; karşılaştırma çalışması | [Sonuçlar ve Değerlendirme](TR-Sonuclar-ve-Degerlendirme) |
| [5] | Malkov, Y. A. ve Yashunin, D. A. (2020). Efficient and robust approximate nearest neighbor search using Hierarchical Navigable Small World graphs. *IEEE Transactions on Pattern Analysis and Machine Intelligence*, 42(4), 824–836. | Yakın komşu aramasının yaygın yöntemi HNSW; karşılaştırma çalışması | [Sonuçlar ve Değerlendirme](TR-Sonuclar-ve-Degerlendirme) |
| [6] | He, K., Zhang, X., Ren, S. ve Sun, J. (2016). Deep residual learning for image recognition. *IEEE Conference on Computer Vision and Pattern Recognition (CVPR)*. | Düzenekteki göz: ResNet-50 | [Göz, ResNet ve Bellek](TR-Goz-ResNet-ve-Bellek) |
| [7] | McCloskey, M. ve Cohen, N. J. (1989). Catastrophic interference in connectionist networks: The sequential learning problem. *Psychology of Learning and Motivation*, 24, 109–165. | Yeni şey eklenince sinir ağının önceden öğrendiklerinin bir bölümünü unutabilmesi | [NRA ve Yapay Sinir Ağları](TR-NRA-ve-Yapay-Sinir-Aglari) |

## 2. Şartnamenin önceki çalışmalar listesi

Dondurulmuş şartname (`docs/spec/nra-v0.1-specification.tr.md`, Bölüm 18), karşılaştırma tabanlarının ve yöntemlerin kaynaklarını ayrıca listeler. Şartnameye göre "Doğrulandı" işaretli künyeler çalışma sırasında çevrimiçi kontrol edilmiştir; diğerleri başka bir belgeye alınmadan önce kontrol edilmelidir. Aşağıdaki tablo bu listeyi ve durum işaretlerini olduğu gibi aktarır.

| Konu | Kaynak | Şartnamedeki durum |
|---|---|---|
| OSPF | J. Moy, *OSPF Version 2*, RFC 2328 (1998) | Doğrulandı |
| Sinaptik plastisite | Magee & Grienberger, *Annu. Rev. Neurosci.* 43:95–117 (2020) | Doğrulandı |
| Hipokampal indeksleme | Teyler & DiScenna, *Behav. Neurosci.* 100(2):147–154 (1986) | Doğrulandı |
| Beyinde paket anahtarlama | Graham & Rockmore, *J. Cogn. Neurosci.* 23:267–276 (2011) | Doğrulandı |
| Beyin ağlarında iletişim | Avena-Koenigsberger, Mišić & Sporns, *Nat. Rev. Neurosci.* 19:17–33 (2018) | Doğrulandı |
| Artımlı kavram hiyerarşisi (COBWEB) | Fisher, *Machine Learning* 2(2):139–172 (1987) | Doğrulandı |
| Sayısal özelliklerde kavram oluşumu (CLASSIT) | Gennari, Langley & Fisher, *Artificial Intelligence* 40:11–61 (1989) | Kontrol edilmeli |
| Graf tabanlı yaklaşık arama (HNSW) | Malkov & Yashunin, *IEEE TPAMI* 42(4):824–836 (2020) | Kontrol edilmeli |
| Öğrenilmiş yönlendirme (Q-routing) | Boyan & Littman, *NIPS 6* (1994) | Kontrol edilmeli |
| Sınırla budama | Guttman, R-trees, *SIGMOD* (1984); Ciaccia, Patella & Zezula, M-tree, *VLDB* (1997) | Kontrol edilmeli |
| Sıralı öngörü değerlendirmesi | Dawid, *J. R. Stat. Soc. A* 147(2):278–292 (1984) | Kontrol edilmeli |
| Rezervuar örneklemesi | Vitter, *ACM TOMS* 11(1):37–57 (1985) | Kontrol edilmeli |

> **Not:** NRA'nın ilişkili çalışmalar arasındaki yerini belirleyecek **sistematik bir literatür taraması henüz yapılmamıştır**; makale bunu açıkça belirtir ve sonraki adımlar arasında sayar. Bkz. [[Durum ve Sınırlılıklar|TR-Durum-ve-Sinirliliklar]].

## 3. Makalenin kendisi ve şekilleri

| Dosya | Açıklama |
|---|---|
| [`docs/article/celsushub/article.tr.html`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/article/celsushub/article.tr.html) | Celsus Hub'da 14 Aralık 2026'da yayımlanan makalenin HTML gövdesi; bu wiki'nin kavramsal sayfalarının birincil kaynağı |
| [`docs/article/celsushub/make_figures.py`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/article/celsushub/make_figures.py) | Makale şekillerini (SVG/PNG) üreten betik |

Dosya adlarındaki numaralar makaledeki şekil numaralarıyla aynıdır:

| Makalede | Dosya | Başlık | Wiki sayfası |
|---|---|---|---|
| Şekil 1 | `figure-01-domain-name.png` | Bir sayfa açılmadan önce yerel ağda, ad çözümlemede ve bağlantıda gerçekleşen mesaj alışverişi | [Ağ Temelleri](TR-Ag-Temelleri) |
| Şekil 2 | `figure-02-routing-table.png` | Yönlendirme tablosunda en uzun önek eşleşmesi | [Ağ Temelleri](TR-Ag-Temelleri) |
| Şekil 3 | `figure-03-packet-journey.png` | IP adresi uçtan uca sabit kalır; çerçeve her atlamada yeniden yazılır | [Ağ Temelleri](TR-Ag-Temelleri) |
| Şekil 4 | `figure-04-ospf-adjacency.png` | İki OSPF yönlendiricisi önce birbirini tanır, sonra özet listelerini karşılaştırır ve yalnızca eksik kayıtları ister | [Ağ Temelleri](TR-Ag-Temelleri) |
| Şekil 5 | `figure-05-network-and-mind.png` | Ağda adres, zihinde içerik hedefi belirler | [Beyin ve Yönlendirme Benzetmesi](TR-Beyin-ve-Yonlendirme-Benzetmesi) |
| Şekil 6 | `figure-06-recognition.png` | NRA'da tanıma: üst sınırı tanıma eşiğinin altında kalan dal açılmaz. Sayılar temsilîdir | [Mimari](TR-Mimari) |
| Şekil 7 | `figure-07-ann-vs-nra.png` | Yapay sinir ağında bilgi ağırlıklara dağılır; NRA'da her kavram ayrı bir düğümdür | [NRA ve Yapay Sinir Ağları](TR-NRA-ve-Yapay-Sinir-Aglari) |
| Şekil 8 | `figure-08-resnet.png` | ResNet algılar, NRA öğrenir ve tanır | [Göz, ResNet ve Bellek](TR-Goz-ResNet-ve-Bellek) |
| Şekil 9 | `figure-09-where-is-the-mug.png` | Öğrenilen şey bir resim değil, kupa düğümünün kendi içinde tuttuğu küçük bir özettir | [Göz, ResNet ve Bellek](TR-Goz-ResNet-ve-Bellek) |
| Şekil 10 | `figure-10-visits.png` | Hazır kurulmuş 10.000 kavramlık ağda sorgu başına ziyaret edilen ortalama düğüm sayısı | [Sonuçlar ve Değerlendirme](TR-Sonuclar-ve-Degerlendirme) |

Her şeklin SVG sürümü de aynı klasördedir.

## 4. Proje belgeleri (`docs/`)

| Belge | Tek satırlık açıklama |
|---|---|
| [`nra-v0.1-specification.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/spec/nra-v0.1-specification.tr.md) | Temel tasarım sözleşmesi (teknik şartname), sürüm 0.1.0, dondurulmuş (15 Kasım 2026); düğümler, mesajlar, tanıma, öğrenme, bellek, 15 değişmez ve deney protokolü |
| [`nra-v0.2-specification-draft.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/spec/nra-v0.2-specification-draft.tr.md) | Şartnamenin 0.2 taslağı (0.2.0-rc4, 22 Kasım 2026); dondurulmamıştır |
| [`v0.1-simulation-report.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/reports/v0.1-simulation-report.tr.md) | Şartnamenin çalışır simülasyona çevrilmesi ve Bölüm 15.2 ölçümlerinin sonuçları (15 Kasım 2026) |
| [`nra-article-draft.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/article/nra-article-draft.tr.md) | Mimariyi, simülasyonu ve bulguları bütünüyle anlatan teknik makale (15 Kasım 2026); PDF sürümü [`nra-article-draft.tr.pdf`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/article/nra-article-draft.tr.pdf), şekilleri `draft-figures/` |
| [`nra-for-everyone.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/guides/nra-for-everyone.tr.md) | Teknik bilgi gerektirmeyen proje anlatımı (15 Kasım 2026) |
| [`neural-routing-architecture.tr.pdf`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/article/neural-routing-architecture.tr.pdf) | Dört sayfalık teorik kavram notu (15 Kasım 2026); şartnamenin çıkış belgelerinden biri |
| [`comparison-report.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/reports/comparison-report.tr.md) | Var olan yöntemlerle karşılaştırma raporu: COBWEB/CLASSIT, HNSW ve ikisinin birleşimi (şartname §15.3) |
| [`v0.2-improvement-proposal.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/reports/v0.2-improvement-proposal.tr.md) | 0.2 iyileştirme önerisi paketi (P1–P6); onaylanıp uygulandı (22 Kasım 2026), bayraklarla açılır |
| [`webcam-trial-guide.tr.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/docs/guides/webcam-trial-guide.tr.md) | `apps/webcam-demo/` kamera düzeneğiyle öğretme ve sınama rehberi |

## 5. Kod ve ölçüm klasörleri

| Klasör | İçerik |
|---|---|
| [`src/nra/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/src/nra) | NRA simülasyonunun Python paketi (şartname 0.1.0 ve bayraklı 0.2 uzantıları). Modül haritası: [Mimari](TR-Mimari), [Kod Rehberi](TR-Kod-Rehberi) |
| [`tests/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/tests) | Otomatik sınamalar (değişmezler, tam aramayla eşdeğerlik, yeniden üretilebilirlik vb.) |
| [`apps/webcam-demo/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/apps/webcam-demo) | Kameralı deneme düzeneği (8 sayılık ilk göz ve ResNet-50 gözü) |
| [`results/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/results) | Deney çıktıları (JSON ve özet tablolar) |
| [`src/comparison/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/src/comparison) | COBWEB/HNSW karşılaştırma çalışmasının protokolü ve betikleri |
| [`experiments/v02-measurements/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/experiments/v02-measurements) | 0.2 önerilerinin ölçüm betikleri ve ham sonuçları |
| [`experiments/independent-checks/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/experiments/independent-checks) | Raporlardaki sonuçları bağımsız olarak yeniden hesaplayan denetim betikleri ve çıktıları |
| [`docs/management-review/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/docs/management-review) | Yönetim değerlendirme paketi |

## Ayrıca bakınız

- [[Ana Sayfa|TR-Ana-Sayfa]]
- [[Şartname ve Değişmezler|TR-Sartname-ve-Degismezler]]
- [[Sonuçlar ve Değerlendirme|TR-Sonuclar-ve-Degerlendirme]]
- [[Deneyleri Yeniden Üretme|TR-Deneyleri-Yeniden-Uretme]]
- [[Kod Rehberi|TR-Kod-Rehberi]]
- [[Sözlük|TR-Sozluk]]
