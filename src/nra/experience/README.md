# Deneyim katmanı (`nra.experience`)

19 Aralık 2026. Araştırma uzantısı. **Varsayılan kapalı, şartname hükmü değil, bağımsız ölçümle doğrulanmadı.**

Çekirdeğin (`nra.system.System`) üstünde durur. Kameradan gelen kareleri izlere toplar, bir izin daha önce görülen bir nesneyle aynı olup olmadığına karar verir, kararsız kaldığında alternatifleri bekletir ya da sorar, verdiği kararların sonradan doğrulanıp doğrulanmadığını kaydeder.

## Çekirdekle ilişkisi

- Tanıma kanıtına, `T_tanı`'ya, zarflara ve budamaya dokunmaz (INV-5, INV-6, INV-9).
- Her kare çekirdeğe olağan yoldan ve bir kez girer. Katman kareleri yeniden saydırmaz (INV-7, INV-11).
- Çekirdeğe tek kanaldan konuşur: taslak 14.13'teki "aynı şey" işareti (`Ext.links`). `core_adapter.apply_ops` yalnızca ENTRY havuzunda bekleyen kayıtların işaretini değiştirir; bir kavramın sahiplendiği kayıt taşınmaz. `Ext.links` kapalıysa hiçbir şey yapmaz.
- Olağan aday yolunun yerine geçmez. Tek izlik, doğrulanmamış kimlik işaretlenmez (`tag_single_traces=False`).

## Mekanizmalar

| # | Mekanizma | Dosya | Ne yapar |
|---|---|---|---|
| 1 | Dikkat ve belirginlik | `salience.py` | Hareket eden bölgenin kutusu, ortadan kesme. Yalnızca araç; kameraya bağlı değil. |
| 2 | Geçici iz belleği | `trace.py` | Kesintisiz görülen kareler tek iz. Kısa ömürlü, sınırlı. |
| 3 | Fiziksel süreklilik | `trace.py`, `layer.confirm` | Ardışık karelerden süreklilik güveni. İz sınırını çağıran da verebilir. |
| 4 | Alternatif hipotezler | `hypotheses.py` | Aynı / yeni / yeni görünüm. Önce tahmin, sonra güncelleme. |
| 5 | Bilgi değeri | `infovalue.py` | Yenilik, kalite, kimlik güveni. Saklanacak görünümü ve soruyu seçer. |
| 6 | Kavram ağı | çekirdek | Değişmedi. |
| 7 | Ayırt edici özellikler | `features.py` | Kimlik başına boyut ağırlığı. Yalnızca güvenilir izlerden, yalnızca bağlamada. |
| 8 | Beklenti hatası | `surprise.py` | Bağlam değişimi ve tekrar sayısından "yeni mi, genişlet mi" önseli. |
| 9 | Bağ güvenilirliği | `reliability.py` | Gerekçe başına doğrulanan / yanlışlanan sayımı (Beta). |
| 10 | Geri alınabilir öğrenme | `layer.undo` | Bir bağın taşıdığı izleri seçici olarak ayırır. |
| 11 | Öğrenme stratejisi | `strategy.py` | Altı eylem, geçerlilik koşulları, değer = başarı − maliyetler. |
| 12 | Etkin bilgi isteme | `layer._ask`, `layer._probe` | Soru bilgi kazancına göre seçilir; kararsız kalan küme için bir kez doğrulama sorusu. |

Ölçüler: `metrics.py`.

## Kurallar

- Ağın kendi tahmini doğruluk kanıtı değildir. Sessizlik ve süre dolması hiçbir sayacı değiştirmez. Sayaç değiştiren kaynaklar: kullanıcı onayı, kullanıcı düzeltmesi, ad, geri alma.
- Kurucu iz kendi hipotezinin kanıtı olamaz. Aynı görüntünün tekrarı bağımsız kanıt sayılmaz.
- Aynı oturumda otomatik bağ kurulmaz.
- Hipotez kümesi sayısı, ömrü, kimlik başına iz ve görünüm sayısı, günlük uzunluğu sınırlıdır.
- Strateji keşif yapmaz. `strategy_frozen=True` deneylerde kontrol koludur.

## Geri almanın sınırı

Katmanda geri alma, hedef kimliğin istatistiklerini, benzerlik geçmişini ve saklı görünümlerini bağdan önceki hâline döndürür. İki sınır: bağ sırasında iz sınırı yüzünden düşen iz geri gelmez; birleşmede taşınan ad ve işaret geri alınmaz. Ad vermek katmandan geri alınamaz. Geri alınan iki kimlik, kullanıcı onaylamadıkça yeniden birleştirilmez. Çekirdekte kavram bölme yoktur. Geri alınan bağın kareleri havuzda bekliyorsa işaret geri çekilir; bir kavrama yazılmışsa orada kalır. Karar verilmeden önce (hipotez kümesi açıkken) çekirdeğe hiçbir şey yazılmaz.

## Ön eleme (19 Aralık 2026)

Kayıtlı ResNet-50 gömmeleri (%60 kesme, 2048 sayı), altı ortam × 40 nesne × üç kare. **Eski kareler; eşikler bu karelere bakılarak seçildi; bağımsız doğrulama değildir.** Ölçülen şey katmanın kendi kimlikleridir (en az iki izli ve çoğunluğu tek nesne olan kimlik), NRA kavramı değildir. Önceki hibrit ölçümlerinin sayılarıyla karşılaştırılamaz.

| Düzen | Yanıt | CORe50: doğru / yanlış bağ, nesne, saflık | OpenLORIS: doğru / yanlış bağ, nesne, saflık |
|---|---|---|---|
| Bloklu | yok | 17 / 3, 11, %91 | 58 / 0, 29, %100 |
| Bloklu | 40 doğru yanıt | 26 / 4, 18, %93 | 69 / 0, 32, %100 |
| Karışık | yok | 18 / 18,5, 11,5, %72,5 | 49 / 30,5, 24,5, %76,5 |
| Karışık | 40 doğru yanıt | 0,5 / 0,5, 8, %98 | 37,5 / 19, 25,5, %82,5 |

Bloklu tek tohum, karışık iki tohum ortalaması. Betikler: `experiments/experience-layer/prescreen.py` (gömmeler ve örnekleme dosyası bu depoda değil) ve `end_to_end.py` (yapay veri).

İki bulgu:

1. **Çapasız karşılaştırmalı karar çalışmadı.** Yalnızca yoğunluk karşılaştırmasıyla verilen "aynı nesne" kararlarının CORe50 bloklu sırada 16'da 15'i yanlıştı. Kurucu bileşenlere benzerlik farkı da ayırmadı. Bu yüzden `hyp_unanchored=False`: hipotez kümesi yalnızca güvenilir çapayla (yanıt, ad, onay) karara varır, yoksa süresi dolar ve yapı olduğu gibi kalır.
2. **Güvenilirlik belleği davranışı değiştiriyor.** CORe50 karışık sırada "hayır" yanıtlarından sonra katman görsel bağ kurmayı bıraktı: yanlış bağ 18,5 → 0,5, saflık %72,5 → %98, öğrenilen nesne 11,5 → 8. Hata azaldı, kapsam da azaldı.

Yapay veride çekirdeğe kadar uçtan uca (10 nesne, altı ortam, büyük ortam kayması): kendi kavramını kuran nesne 4 → 7, değişmez ihlali 0. Küçük ortam kaymasında fark yok (kareler zaten kavramlara yazılıyor, havuzda işaretlenecek kayıt kalmıyor).

## Düzenekten geçen gerçek kareler (19 Aralık 2026)

Aynı kayıtlı kareler Göz'ün kendi kodundan (`GozBrain`) adsız öğretimle geçirildi: 50 nesne, 1.200 öğretim karesi, 1.200 soru karesi; her kol tek koşu. Betik `experiments/experience-layer/rig_real_data.py`, çıktılar `results/`. Eski kareler; doğrulama değildir.

| Küme, sıra | Katman | Kendi kavramı olan nesne (/50) | Soru: doğru / yanlış / sustu (%) |
|---|---|---|---|
| CORe50, bloklu | kapalı / açık / açık + 40 yanıt | 3 / 5 / 3 | 13,7 / 48,8 / 37,6 → 14,7 / 47,1 / 38,2 → 12,8 / 45,8 / 41,5 |
| CORe50, karışık | kapalı / açık / açık + 40 yanıt | 5 / 6 / 9 | 17,7 / 34,0 / 48,3 → 17,9 / 32,4 / 49,7 → 18,0 / 30,1 / 51,9 |
| OpenLORIS, bloklu | kapalı / açık / açık + 40 yanıt | 13 / 14 / 14 | 31,2 / 39,7 / 29,2 → 31,0 / 36,1 / 32,9 → 34,1 / 37,5 / 28,4 |
| OpenLORIS, karışık | kapalı / açık / açık + 40 yanıt | 17 / 14 / 16 | 31,3 / 37,9 / 30,8 → 30,9 / 35,9 / 33,2 → 30,2 / 37,3 / 32,5 |

Sonuç: katman NRA düzeyinde ölçülebilir bir fark yaratmadı. Farklar birkaç nesne ve birkaç puan; tek koşuda iki yöne de gidiyor. Katmanın kendi kimliklerindeki kazanç (ön eleme) çekirdeğe taşınmıyor.

Yan bulgu: düzeneğin örnek belleği, iki nesneye yakın duran adsız kareyi reddediyor. CORe50'de karelerin %47–56'sı, OpenLORIS'te %32–42'si hiç öğretilmedi. Adsız öğretimde düzeneğin asıl darboğazı bu olabilir; ayrıca incelenmedi.

## Klasik yöntemlerle kıyas (19 Aralık 2026)

Bu belgede "Gelişmiş NRA" = katman açık sistem, "Gelişmemiş NRA" = katman kapalı sistem.

**Büyük test (adlar öğretimde verilir).** Yayın deposundaki kıyas düzeneği (`benchmarks/run.py`), gösterim başına 10 kare; CORe50 44.972, OpenLORIS 20.295 soru karesi. Betik `experiments/experience-layer/big_test.py`, günlükler `results/big_*.log`. Klasik yöntemlerin sayıları o düzeneğin kayıtlı sonuçlarıdır. Tek koşu.

| Yöntem | CORe50 NC | CORe50 NI | OpenLORIS |
|---|---|---|---|
| SLDA | 0,821 | 0,821 | 0,983 |
| kNN | 0,686 | 0,686 | 0,993 |
| NCM | 0,740 | 0,740 | 0,795 |
| Naive (ince ayar) | 0,087 | 0,707 | 0,830 |
| Gelişmiş NRA, kendi yanıtı (yanıtlama oranı) | 0,732 (0,94) | 0,730 (0,94) | 0,610 (0,90) |
| Gelişmiş NRA, en yakın nesne | 0,751 | 0,749 | 0,634 |
| Gelişmemiş NRA (yanıtlama oranı) | 0,253 (0,42) | 0,403 (0,48) | 0,628 (0,70) |

Adlı öğretimde katman çekirdeğin öğrendiğini değiştirmiyor: aynı eğitimden sonra eski tanıma yolu üç protokolde de kayıtlı Gelişmemiş NRA sonucunu son basamağa kadar verdi. Gelişmiş NRA'nın yanıtı katmanın kimlik belleğinden (`layer.recognize`) geliyor; bu bellek ad verildiğinde sınıf ortalamasına yakın çalışıyor. OpenLORIS'te doğruluk eğitim ilerledikçe düştü (0,67 → 0,59); olası neden kimlik başına iz sınırı (64) yüzünden eski ortamların bellekten düşmesi, ölçülmedi.

**Adsız kıyas (küçük küme).** 50 nesne, 1.200 öğretim ve 1.200 soru karesi; betik `compare_classical.py`, çıktı `results/compare_classical.json`. Ölçü: soru karelerinin yüzde kaçı en az altı kareli bir kümeden doğru yanıt aldı. Eşikli yöntemlerin eşiği öteki kümeden seçildi.

| Yöntem | CORe50 bloklu | CORe50 karışık | OpenLORIS bloklu | OpenLORIS karışık |
|---|---|---|---|---|
| Gelişmiş NRA | 15,9 | 17,7 | 34,5 | 38,3 |
| Gelişmiş NRA + 40 doğru yanıt | 17,9 | 4,9 | 41,8 | 22,0 |
| DP-means | 30,8 | 27,3 | 50,9 | 49,7 |
| Hiyerarşik kümeleme (toplu) | 31,2 | 31,7 | 51,1 | 50,2 |
| Ardışık k-ortalamalar (K verilir) | 33,2 | 24,4 | 54,4 | 43,2 |
| Lider-izleyici | 11,8 | 19,3 | 37,1 | 38,2 |
| Gelişmemiş NRA | 18,2 | 22,8 | 33,4 | 36,9 |

Adsız öğrenmede Gelişmiş NRA, DP-means ve hiyerarşik kümelemenin 12–16 puan gerisinde: 400 gösterim için 255–356 kimlik tutuyor, birleştirmekte fazla çekingen. Küme büyüklüğü koşulu olmadan %71–94 "doğru" görünür, ama bu her gösterimi ayrı saklamaktan gelir (adlı 1-NN ile aynı sayı). Karışık sırada doğru yanıtlar sonucu kötüleştiriyor ("hayır" yanıtlarından sonra bağ kurmayı bırakıyor).

Çekirdek notu: bu depodaki `learning.py` yayın deposundakinden eskiydi; `link` adının iki döngüde gölgelenmesi büyük testi çökertiyordu. Yayın deposundaki düzeltme buraya da uygulandı. Kalan beş çekirdek dosyası hâlâ yayın deposundan farklı.

## Açık konular

- Bağımsız karelerde ve NRA kavramı düzeyinde ölçüm yapılmadı.
- Belirginlik araçları kameraya bağlı değil; Göz sayfası nesneyi zaten kendi bölgesiyle kesiyor.
- Bağlam vektörü Göz'de yok; bağlam değişimi oturum ve süre üzerinden tahmin ediliyor.
- Göz sayfasında sorular ve sormadan kurulan bağlar "Kendi kendine bağ kurma (deneysel)" kartında görünür (sekiz dilde). Gerçek ResNet gözü ve yapay resimlerle sınandı; gerçek kamerayla sınanmadı.
- Göz'de yeni oturum, `NRA_EXPERIENCE_GAP` saniye (varsayılan 600) sessizlikten sonra başlar. Aynı oturumda otomatik bağ kurulmadığı için kesintisiz kullanımda yalnızca sorular çıkar.
- Çapasız karar için ayırt edici bir istatistik bulunamadı.
- Göz'de iz sınırı sahne kapanışına dayanır. Sahne kapanmadan iki nesne gösterilirse aynı ize girebilir (ham kosinüs eşiği bunu her zaman yakalamaz); ölçülmedi.
- İşaretlenemeyen kareler (bir kavrama yazılmış ya da işaretsiz bir adayın üyesi) için çekirdeğin olağan kararı geçerli kalır; katman bunu izlemez.
- Kavramın tek işaret yuvası vardır. Katmanın işaretini taşıyan kavrama ad verilince yuva ada geçer (`layer.adopt`); bu yalnızca Göz'de bağlandı.

## Bağımsız denetim

Ayrı bir model kodu yedi kurala karşı sınadı (19 Aralık 2026). Dördünü kıramadı: katman kapalıyken çekirdek ve düzenek aynı; her kare çekirdekte bir kez; kurucu iz kendi kanıtı değil; katman dosyaya kaydedilip geri yüklenebiliyor. On dört bulgu bildirdi; kavram yuvası çakışması, eksik geri alma, sınırsız kimlik sayısı, atomik olmayan işaret bağlama ve yoklama yanıtının yanlış yorumlanması düzeltildi ve testlere eklendi.

## Kullanım

```python
from nra.experience import ExperienceLayer, ExpConfig, apply_ops

layer = ExperienceLayer(ExpConfig())
system.observe(record)                                   # kare çekirdeğe olağan yoldan girer
apply_ops(system, layer.frame(vector, record.observation_id, t))
apply_ops(system, layer.close_trace())                   # nesne kadrajdan çıktı
```

Göz'de: sunucuyu `NRA_EXPERIENCE=1` ile başlatmak ya da `brain.enable_experience()`.
