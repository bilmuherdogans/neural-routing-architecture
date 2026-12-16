# Öğrenme sırasında fonksiyonel zarf güncellemesi — test (YENİ sınama tohumları)

Tohumlar: [4000, 4001, 4002, 4003, 4004]. Arama kolunun donmuş seçimleri: G = 128, b = 8. Değerler karşılaşma başına; ortalama ± tohumlar arası ss.

Donmuş seçim: **P2**, yük türü **delta**.

## S1, 1000 kavram (5000 karşılaşma; ölçülen 5000)

### Arama (karşılaşma başına)

| kol | V_toplam | mesaj | atlama | bağlantı baytı | mesaj baytı | tur |
|---|---|---|---|---|---|---|
| kutu + düzey düzey (üretim) | 71.9 ± 8.1 | 185.7 ± 22.3 | 436.4 ± 65.1 | 70,824 ± 9,786 | 38,249 ± 4,388 | 5.8 ± 0.2 |
| fonksiyonel + b=8, P1 | 34.2 ± 2.5 | 89.0 ± 7.3 | 192.6 ± 20.1 | 31,458 ± 2,987 | 18,179 ± 1,360 | 5.7 ± 0.2 |
| fonksiyonel + b=8, P2 | 34.2 ± 2.5 | 89.0 ± 7.3 | 192.6 ± 20.0 | 31,461 ± 2,986 | 18,181 ± 1,360 | 5.7 ± 0.2 |

### Güncelleme (karşılaşma başına; PROTOTYPE_UPDATE bir atlamadır)

| kol | mesaj = atlama | hızlı / yapısal / daralma | bayt (tam) | bayt (fark) | değişen girdi |
|---|---|---|---|---|---|
| kutu (üretim) | 6.03 ± 0.52 | 6.03 / 0.00 / 0.00 | 3,522 ± 306 | 1,590 ± 88 | 130.7 ± 5.6 |
| P1 | 6.29 ± 0.46 | 6.29 / 0.00 / 0.00 | 53,588 ± 3,959 | 19,146 ± 939 | 2,026.3 ± 91.6 |
| P2 | 8.78 ± 0.55 | 6.12 / 0.00 / 2.66 | 74,795 ± 4,712 | 14,610 ± 616 | 1,475.3 ± 59.2 |

### Toplam = arama + güncelleme (karşılaşma başına)

| kol | atlama | bağlantı baytı (tam) | bağlantı baytı (fark) | mesaj baytı (tam) | mesaj baytı (fark) |
|---|---|---|---|---|---|
| kutu + düzey düzey (üretim) | 442.5 ± 65.5 | 74,346 ± 10,056 | 72,414 ± 9,856 | 41,771 ± 4,652 | 39,839 ± 4,455 |
| fonksiyonel + b=8, P1 | 198.9 ± 20.4 | 85,046 ± 6,617 | 50,604 ± 3,408 | 71,767 ± 5,120 | 37,325 ± 1,858 |
| fonksiyonel + b=8, P2 | 201.4 ± 20.5 | 106,256 ± 7,273 | 46,071 ± 3,313 | 92,976 ± 5,820 | 32,791 ± 1,716 |

### Denetimler

- Denetim noktası: 50; bölme koşulu ihlali: 0; INV-5 sonda ihlali: 0.
- Kesinlik (tam aramayla aynı sorgu / sorgu): kutu 5000/5000; P1 5000/5000; P2 5000/5000.
- Karşılaşma başına denetim (fonksiyonel kol, üretimin cevabına göre; farklı karşılaşma sayısı): P1: cevap 0, öğrenme kararı 0, S_best 5, kısayol kullanımı 0; P2: cevap 0, öğrenme kararı 0, S_best 5, kısayol kullanımı 0.
- Üretim kolunun sayım motoru ile üretimin kendi sayaçları arasında fark: 0 karşılaşma.
- `PROTOTYPE_UPDATE`: üretimin kendi sayacı 150782, fark modeliyle 150782.
- Sorgu koordinatlarının açık uç bölmesine düşme oranı: 0.0000.
- Zarf belleği (son): kutu 1.05 ± 0.00 MB, fonksiyonel 17.37 ± 0.04 MB (1051 kayıt, 1004 düğüm).
- Yerel hesap: karşılaşma başına yeniden hesaplanan bölme 5,443 (5.23 kavram).

## S1, 10000 kavram (5000 karşılaşma; ölçülen 5000)

### Arama (karşılaşma başına)

| kol | V_toplam | mesaj | atlama | bağlantı baytı | mesaj baytı | tur |
|---|---|---|---|---|---|---|
| kutu + düzey düzey (üretim) | 637.3 ± 29.8 | 1,663.4 ± 74.5 | 5,693.0 ± 242.9 | 865,407 ± 39,489 | 342,184 ± 15,986 | 8.1 ± 0.2 |
| fonksiyonel + b=8, P1 | 91.6 ± 4.6 | 259.7 ± 14.0 | 695.7 ± 37.7 | 104,857 ± 5,492 | 50,493 ± 2,599 | 12.7 ± 0.6 |
| fonksiyonel + b=8, P2 | 91.6 ± 4.6 | 259.7 ± 14.0 | 695.7 ± 37.7 | 104,859 ± 5,493 | 50,493 ± 2,599 | 12.7 ± 0.6 |

### Güncelleme (karşılaşma başına; PROTOTYPE_UPDATE bir atlamadır)

| kol | mesaj = atlama | hızlı / yapısal / daralma | bayt (tam) | bayt (fark) | değişen girdi |
|---|---|---|---|---|---|
| kutu (üretim) | 7.68 ± 0.33 | 7.68 / 0.00 / 0.00 | 4,486 ± 194 | 1,838 ± 52 | 144.6 ± 3.0 |
| P1 | 7.39 ± 0.35 | 7.39 / 0.00 / 0.00 | 63,001 ± 3,004 | 19,011 ± 398 | 2,010.6 ± 36.1 |
| P2 | 11.43 ± 0.49 | 7.07 / 0.00 / 4.36 | 97,370 ± 4,185 | 15,944 ± 294 | 1,600.0 ± 28.1 |

### Toplam = arama + güncelleme (karşılaşma başına)

| kol | atlama | bağlantı baytı (tam) | bağlantı baytı (fark) | mesaj baytı (tam) | mesaj baytı (fark) |
|---|---|---|---|---|---|
| kutu + düzey düzey (üretim) | 5,700.7 ± 242.8 | 869,893 ± 39,432 | 867,245 ± 39,473 | 346,669 ± 15,924 | 344,021 ± 15,969 |
| fonksiyonel + b=8, P1 | 703.1 ± 37.8 | 167,857 ± 6,537 | 123,868 ± 5,303 | 113,493 ± 4,133 | 69,504 ± 2,416 |
| fonksiyonel + b=8, P2 | 707.1 ± 37.8 | 202,229 ± 7,103 | 120,803 ± 5,337 | 147,863 ± 4,998 | 66,438 ± 2,432 |

### Denetimler

- Denetim noktası: 50; bölme koşulu ihlali: 0; INV-5 sonda ihlali: 0.
- Kesinlik (tam aramayla aynı sorgu / sorgu): kutu 5000/5000; P1 5000/5000; P2 5000/5000.
- Karşılaşma başına denetim (fonksiyonel kol, üretimin cevabına göre; farklı karşılaşma sayısı): P1: cevap 0, öğrenme kararı 0, S_best 3, kısayol kullanımı 0; P2: cevap 0, öğrenme kararı 0, S_best 3, kısayol kullanımı 0.
- Üretim kolunun sayım motoru ile üretimin kendi sayaçları arasında fark: 0 karşılaşma.
- `PROTOTYPE_UPDATE`: üretimin kendi sayacı 192030, fark modeliyle 192030.
- Sorgu koordinatlarının açık uç bölmesine düşme oranı: 0.0000.
- Zarf belleği (son): kutu 10.52 ± 0.01 MB, fonksiyonel 173.60 ± 0.21 MB (10523 kayıt, 10026 düğüm).
- Yerel hesap: karşılaşma başına yeniden hesaplanan bölme 6,849 (6.59 kavram).

## S2, 100 kategori (10000 karşılaşma; ölçülen 9950)

### Arama (karşılaşma başına)

| kol | V_toplam | mesaj | atlama | bağlantı baytı | mesaj baytı | tur |
|---|---|---|---|---|---|---|
| kutu + düzey düzey (üretim) | 7.7 ± 2.2 | 18.3 ± 5.0 | 26.2 ± 8.4 | 4,835 ± 1,566 | 3,917 ± 1,106 | 3.0 ± 0.3 |
| fonksiyonel + b=8, P1 | 6.3 ± 1.6 | 15.1 ± 3.6 | 22.5 ± 6.4 | 4,034 ± 1,164 | 3,204 ± 811 | 3.1 ± 0.3 |
| fonksiyonel + b=8, P2 | 6.3 ± 1.6 | 15.2 ± 3.7 | 22.6 ± 6.4 | 4,042 ± 1,166 | 3,209 ± 813 | 3.1 ± 0.3 |

### Güncelleme (karşılaşma başına; PROTOTYPE_UPDATE bir atlamadır)

| kol | mesaj = atlama | hızlı / yapısal / daralma | bayt (tam) | bayt (fark) | değişen girdi |
|---|---|---|---|---|---|
| kutu (üretim) | 3.15 ± 0.22 | 3.07 / 0.07 / 0.00 | 1,838 ± 127 | 1,075 ± 83 | 97.4 ± 7.8 |
| P1 | 3.25 ± 0.28 | 3.17 / 0.07 / 0.00 | 27,666 ± 2,363 | 14,450 ± 2,093 | 1,581.2 ± 216.7 |
| P2 | 4.00 ± 0.28 | 3.14 / 0.07 / 0.79 | 34,112 ± 2,394 | 7,873 ± 559 | 802.4 ± 59.0 |

### Toplam = arama + güncelleme (karşılaşma başına)

| kol | atlama | bağlantı baytı (tam) | bağlantı baytı (fark) | mesaj baytı (tam) | mesaj baytı (fark) |
|---|---|---|---|---|---|
| kutu + düzey düzey (üretim) | 29.3 ± 8.4 | 6,672 ± 1,580 | 5,909 ± 1,534 | 5,754 ± 1,111 | 4,991 ± 1,072 |
| fonksiyonel + b=8, P1 | 25.8 ± 6.5 | 31,700 ± 3,023 | 18,484 ± 1,784 | 30,869 ± 2,698 | 17,654 ± 1,785 |
| fonksiyonel + b=8, P2 | 26.6 ± 6.5 | 38,153 ± 2,990 | 11,915 ± 1,062 | 37,321 ± 2,688 | 11,082 ± 748 |

### Denetimler

- Denetim noktası: 100; bölme koşulu ihlali: 0; INV-5 sonda ihlali: 0.
- Sürüm sürüm bölme koşulu denetimi: 52675 sürüm, 0 ihlal.
- Yapısal işlemler (tohum toplamı): assignment_moves 968, birth 447, index_created 33, index_removed 0, index_split 19, promotion 5, retire 36, shortcut_changes 16.
- Kesinlik (tam aramayla aynı sorgu / sorgu): kutu 10000/10000; P1 10000/10000; P2 10000/10000.
- Karşılaşma başına denetim (fonksiyonel kol, üretimin cevabına göre; farklı karşılaşma sayısı): P1: cevap 0, öğrenme kararı 0, S_best 542, kısayol kullanımı 1408; P2: cevap 0, öğrenme kararı 0, S_best 602, kısayol kullanımı 1413.
- Üretim kolunun sayım motoru ile üretimin kendi sayaçları arasında fark: 0 karşılaşma.
- `PROTOTYPE_UPDATE`: üretimin kendi sayacı 156549, fark modeliyle 156549.
- Sorgu koordinatlarının açık uç bölmesine düşme oranı: 0.0006.
- Zarf belleği (son): kutu 0.10 ± 0.01 MB, fonksiyonel 1.62 ± 0.19 MB (96 kayıt, 94 düğüm).
- Yerel hesap: karşılaşma başına yeniden hesaplanan bölme 2,144 (2.06 kavram).
