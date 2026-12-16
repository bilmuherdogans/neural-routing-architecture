# Öğrenme sırasında fonksiyonel zarf güncellemesi — dev (geliştirme tohumları)

Tohumlar: [1000, 1001, 1002, 1003]. Arama kolunun donmuş seçimleri: G = 128, b = 8. Değerler karşılaşma başına; ortalama ± tohumlar arası ss.

Donmuş seçim: **P2**, yük türü **delta**.

## S1, 1000 kavram (5000 karşılaşma; ölçülen 5000)

### Arama (karşılaşma başına)

| kol | V_toplam | mesaj | atlama | bağlantı baytı | mesaj baytı | tur |
|---|---|---|---|---|---|---|
| kutu + düzey düzey (üretim) | 75.9 ± 5.4 | 196.4 ± 13.2 | 457.3 ± 36.5 | 74,898 ± 5,908 | 40,582 ± 2,978 | 5.7 ± 0.3 |
| fonksiyonel + b=8, P1 | 34.5 ± 1.4 | 90.3 ± 4.8 | 190.8 ± 9.1 | 31,434 ± 1,343 | 18,449 ± 887 | 5.7 ± 0.2 |
| fonksiyonel + b=8, P2 | 34.5 ± 1.4 | 90.3 ± 4.8 | 190.8 ± 9.1 | 31,437 ± 1,344 | 18,451 ± 887 | 5.7 ± 0.2 |
| fonksiyonel + b=8, P3-0.02 | 35.2 ± 1.5 | 92.2 ± 4.9 | 195.2 ± 9.7 | 32,101 ± 1,391 | 18,801 ± 902 | 5.7 ± 0.2 |
| fonksiyonel + b=8, P3-0.05 | 35.9 ± 1.5 | 94.3 ± 5.1 | 200.3 ± 10.3 | 32,866 ± 1,460 | 19,193 ± 929 | 5.8 ± 0.2 |
| fonksiyonel + b=8, P3-0.10 | 37.0 ± 1.6 | 97.4 ± 5.5 | 207.9 ± 11.8 | 33,982 ± 1,626 | 19,777 ± 995 | 5.8 ± 0.2 |

### Güncelleme (karşılaşma başına; PROTOTYPE_UPDATE bir atlamadır)

| kol | mesaj = atlama | hızlı / yapısal / daralma | bayt (tam) | bayt (fark) | değişen girdi |
|---|---|---|---|---|---|
| kutu (üretim) | 5.97 ± 0.37 | 5.97 / 0.00 / 0.00 | 3,485 ± 218 | 1,595 ± 82 | 131.9 ± 6.1 |
| P1 | 6.27 ± 0.40 | 6.27 / 0.00 / 0.00 | 53,434 ± 3,414 | 19,305 ± 1,197 | 2,045.1 ± 121.5 |
| P2 | 8.78 ± 0.52 | 6.10 / 0.00 / 2.69 | 74,838 ± 4,408 | 14,835 ± 981 | 1,497.0 ± 95.7 |
| P3-0.02 | 7.41 ± 0.48 | 4.80 / 0.00 / 2.61 | 63,120 ± 4,097 | 10,680 ± 414 | 1,084.3 ± 38.2 |
| P3-0.05 | 6.25 ± 0.38 | 3.76 / 0.00 / 2.49 | 53,256 ± 3,207 | 9,300 ± 314 | 946.4 ± 28.2 |
| P3-0.10 | 5.18 ± 0.30 | 2.85 / 0.00 / 2.33 | 44,157 ± 2,524 | 8,348 ± 253 | 851.2 ± 22.6 |

### Toplam = arama + güncelleme (karşılaşma başına)

| kol | atlama | bağlantı baytı (tam) | bağlantı baytı (fark) | mesaj baytı (tam) | mesaj baytı (fark) |
|---|---|---|---|---|---|
| kutu + düzey düzey (üretim) | 463.3 ± 36.7 | 78,383 ± 6,082 | 76,493 ± 5,970 | 44,067 ± 3,160 | 42,177 ± 3,044 |
| fonksiyonel + b=8, P1 | 197.0 ± 9.5 | 84,868 ± 4,687 | 50,739 ± 2,491 | 71,884 ± 4,218 | 37,754 ± 2,023 |
| fonksiyonel + b=8, P2 | 199.6 ± 9.6 | 106,275 ± 5,629 | 46,272 ± 2,290 | 93,289 ± 5,163 | 33,286 ± 1,823 |
| fonksiyonel + b=8, P3-0.02 | 202.6 ± 10.1 | 95,221 ± 5,276 | 42,781 ± 1,751 | 81,920 ± 4,816 | 29,481 ± 1,270 |
| fonksiyonel + b=8, P3-0.05 | 206.6 ± 10.6 | 86,122 ± 4,387 | 42,166 ± 1,721 | 72,449 ± 3,911 | 28,493 ± 1,201 |
| fonksiyonel + b=8, P3-0.10 | 213.0 ± 12.0 | 78,139 ± 3,814 | 42,331 ± 1,828 | 63,934 ± 3,269 | 28,125 ± 1,208 |

### Denetimler

- Denetim noktası: 40; bölme koşulu ihlali: 0; INV-5 sonda ihlali: 0.
- Kesinlik (tam aramayla aynı sorgu / sorgu): kutu 4000/4000; P1 4000/4000; P2 4000/4000; P3-0.02 4000/4000; P3-0.05 4000/4000; P3-0.10 4000/4000.
- Karşılaşma başına denetim (fonksiyonel kol, üretimin cevabına göre; farklı karşılaşma sayısı): P1: cevap 0, öğrenme kararı 0, S_best 0, kısayol kullanımı 0; P2: cevap 0, öğrenme kararı 0, S_best 0, kısayol kullanımı 0; P3-0.02: cevap 0, öğrenme kararı 0, S_best 0, kısayol kullanımı 0; P3-0.05: cevap 0, öğrenme kararı 0, S_best 0, kısayol kullanımı 0; P3-0.10: cevap 0, öğrenme kararı 0, S_best 1, kısayol kullanımı 0.
- Üretim kolunun sayım motoru ile üretimin kendi sayaçları arasında fark: 0 karşılaşma.
- `PROTOTYPE_UPDATE`: üretimin kendi sayacı 119350, fark modeliyle 119350.
- Sorgu koordinatlarının açık uç bölmesine düşme oranı: 0.0001.
- Zarf belleği (son): kutu 1.05 ± 0.00 MB, fonksiyonel 17.40 ± 0.04 MB (1056 kayıt, 1004 düğüm).
- Yerel hesap: karşılaşma başına yeniden hesaplanan bölme 5,390 (5.18 kavram).

## S1, 10000 kavram (5000 karşılaşma; ölçülen 5000)

### Arama (karşılaşma başına)

| kol | V_toplam | mesaj | atlama | bağlantı baytı | mesaj baytı | tur |
|---|---|---|---|---|---|---|
| kutu + düzey düzey (üretim) | 629.0 ± 24.1 | 1,638.4 ± 65.1 | 5,585.9 ± 261.2 | 853,166 ± 35,096 | 337,924 ± 12,767 | 8.0 ± 0.0 |
| fonksiyonel + b=8, P1 | 91.4 ± 3.9 | 259.4 ± 11.7 | 690.8 ± 42.8 | 104,442 ± 6,015 | 50,411 ± 2,243 | 12.6 ± 0.5 |
| fonksiyonel + b=8, P2 | 91.4 ± 3.9 | 259.4 ± 11.7 | 690.8 ± 42.8 | 104,446 ± 6,016 | 50,412 ± 2,243 | 12.6 ± 0.5 |
| fonksiyonel + b=8, P3-0.02 | 98.9 ± 4.7 | 281.9 ± 14.0 | 761.4 ± 51.2 | 114,533 ± 7,126 | 54,638 ± 2,666 | 13.5 ± 0.6 |
| fonksiyonel + b=8, P3-0.05 | 108.8 ± 5.7 | 311.6 ± 17.0 | 854.2 ± 63.0 | 127,789 ± 8,673 | 60,205 ± 3,222 | 14.7 ± 0.8 |
| fonksiyonel + b=8, P3-0.10 | 126.8 ± 7.0 | 365.5 ± 21.1 | 1,023.7 ± 80.1 | 151,964 ± 10,820 | 70,309 ± 3,941 | 16.9 ± 0.9 |

### Güncelleme (karşılaşma başına; PROTOTYPE_UPDATE bir atlamadır)

| kol | mesaj = atlama | hızlı / yapısal / daralma | bayt (tam) | bayt (fark) | değişen girdi |
|---|---|---|---|---|---|
| kutu (üretim) | 7.66 ± 0.38 | 7.66 / 0.00 / 0.00 | 4,474 ± 221 | 1,842 ± 77 | 145.2 ± 5.6 |
| P1 | 7.49 ± 0.47 | 7.49 / 0.00 / 0.00 | 63,826 ± 3,969 | 19,428 ± 1,100 | 2,052.4 ± 111.7 |
| P2 | 11.58 ± 0.65 | 7.15 / 0.00 / 4.43 | 98,676 ± 5,576 | 16,364 ± 819 | 1,640.7 ± 78.9 |
| P3-0.02 | 7.83 ± 0.39 | 4.36 / 0.00 / 3.47 | 66,687 ± 3,281 | 11,394 ± 349 | 1,167.1 ± 33.6 |
| P3-0.05 | 5.98 ± 0.25 | 3.02 / 0.00 / 2.96 | 50,991 ± 2,127 | 9,960 ± 251 | 1,030.0 ± 24.8 |
| P3-0.10 | 4.86 ± 0.17 | 2.29 / 0.00 / 2.58 | 41,415 ± 1,407 | 9,036 ± 199 | 939.3 ± 20.1 |

### Toplam = arama + güncelleme (karşılaşma başına)

| kol | atlama | bağlantı baytı (tam) | bağlantı baytı (fark) | mesaj baytı (tam) | mesaj baytı (fark) |
|---|---|---|---|---|---|
| kutu + düzey düzey (üretim) | 5,593.6 ± 261.5 | 857,640 ± 35,276 | 855,008 ± 35,154 | 342,398 ± 12,931 | 339,766 ± 12,820 |
| fonksiyonel + b=8, P1 | 698.2 ± 42.9 | 168,268 ± 7,766 | 123,871 ± 6,634 | 114,237 ± 4,818 | 69,839 ± 2,911 |
| fonksiyonel + b=8, P2 | 702.4 ± 42.9 | 203,121 ± 8,886 | 120,810 ± 6,451 | 149,088 ± 6,318 | 66,777 ± 2,702 |
| fonksiyonel + b=8, P3-0.02 | 769.2 ± 51.4 | 181,219 ± 9,210 | 125,927 ± 7,343 | 121,324 ± 5,095 | 66,032 ± 2,893 |
| fonksiyonel + b=8, P3-0.05 | 860.2 ± 63.1 | 178,780 ± 10,015 | 137,749 ± 8,841 | 111,196 ± 4,776 | 70,165 ± 3,403 |
| fonksiyonel + b=8, P3-0.10 | 1,028.5 ± 80.2 | 193,379 ± 11,892 | 160,999 ± 10,977 | 111,725 ± 5,108 | 79,345 ± 4,109 |

### Denetimler

- Denetim noktası: 40; bölme koşulu ihlali: 0; INV-5 sonda ihlali: 0.
- Kesinlik (tam aramayla aynı sorgu / sorgu): kutu 4000/4000; P1 4000/4000; P2 4000/4000; P3-0.02 4000/4000; P3-0.05 4000/4000; P3-0.10 4000/4000.
- Karşılaşma başına denetim (fonksiyonel kol, üretimin cevabına göre; farklı karşılaşma sayısı): P1: cevap 0, öğrenme kararı 0, S_best 0, kısayol kullanımı 0; P2: cevap 0, öğrenme kararı 0, S_best 0, kısayol kullanımı 0; P3-0.02: cevap 0, öğrenme kararı 0, S_best 0, kısayol kullanımı 0; P3-0.05: cevap 0, öğrenme kararı 0, S_best 0, kısayol kullanımı 0; P3-0.10: cevap 0, öğrenme kararı 0, S_best 0, kısayol kullanımı 0.
- Üretim kolunun sayım motoru ile üretimin kendi sayaçları arasında fark: 0 karşılaşma.
- `PROTOTYPE_UPDATE`: üretimin kendi sayacı 153229, fark modeliyle 153229.
- Sorgu koordinatlarının açık uç bölmesine düşme oranı: 0.0000.
- Zarf belleği (son): kutu 10.53 ± 0.01 MB, fonksiyonel 173.70 ± 0.24 MB (10535 kayıt, 10025 düğüm).
- Yerel hesap: karşılaşma başına yeniden hesaplanan bölme 6,845 (6.58 kavram).

## S2, 100 kategori (10000 karşılaşma; ölçülen 9950)

### Arama (karşılaşma başına)

| kol | V_toplam | mesaj | atlama | bağlantı baytı | mesaj baytı | tur |
|---|---|---|---|---|---|---|
| kutu + düzey düzey (üretim) | 7.3 ± 1.1 | 17.4 ± 2.8 | 25.4 ± 5.7 | 4,562 ± 892 | 3,665 ± 569 | 3.2 ± 0.4 |
| fonksiyonel + b=8, P1 | 6.3 ± 0.7 | 15.3 ± 1.8 | 23.2 ± 4.2 | 4,048 ± 622 | 3,187 ± 379 | 3.2 ± 0.3 |
| fonksiyonel + b=8, P2 | 6.3 ± 0.7 | 15.3 ± 1.9 | 23.2 ± 4.2 | 4,056 ± 622 | 3,194 ± 379 | 3.2 ± 0.3 |
| fonksiyonel + b=8, P3-0.02 | 6.5 ± 0.8 | 15.7 ± 2.0 | 23.8 ± 4.3 | 4,158 ± 652 | 3,277 ± 407 | 3.2 ± 0.3 |
| fonksiyonel + b=8, P3-0.05 | 6.7 ± 0.9 | 16.2 ± 2.1 | 24.6 ± 4.5 | 4,295 ± 684 | 3,387 ± 435 | 3.2 ± 0.3 |
| fonksiyonel + b=8, P3-0.10 | 7.1 ± 0.9 | 17.2 ± 2.2 | 25.9 ± 4.6 | 4,531 ± 712 | 3,575 ± 462 | 3.3 ± 0.3 |

### Güncelleme (karşılaşma başına; PROTOTYPE_UPDATE bir atlamadır)

| kol | mesaj = atlama | hızlı / yapısal / daralma | bayt (tam) | bayt (fark) | değişen girdi |
|---|---|---|---|---|---|
| kutu (üretim) | 3.46 ± 0.27 | 3.39 / 0.07 / 0.00 | 2,020 ± 160 | 1,152 ± 59 | 103.5 ± 4.6 |
| P1 | 3.53 ± 0.33 | 3.45 / 0.07 / 0.00 | 30,052 ± 2,786 | 14,584 ± 1,093 | 1,593.2 ± 115.7 |
| P2 | 4.32 ± 0.37 | 3.42 / 0.07 / 0.83 | 36,803 ± 3,152 | 8,052 ± 590 | 819.3 ± 57.3 |
| P3-0.02 | 3.69 ± 0.34 | 2.80 / 0.07 / 0.82 | 31,438 ± 2,917 | 6,131 ± 305 | 613.5 ± 27.8 |
| P3-0.05 | 3.17 ± 0.25 | 2.28 / 0.06 / 0.82 | 26,971 ± 2,155 | 5,453 ± 235 | 540.5 ± 21.2 |
| P3-0.10 | 2.65 ± 0.18 | 1.78 / 0.06 / 0.81 | 22,582 ± 1,546 | 4,919 ± 189 | 484.4 ± 17.0 |

### Toplam = arama + güncelleme (karşılaşma başına)

| kol | atlama | bağlantı baytı (tam) | bağlantı baytı (fark) | mesaj baytı (tam) | mesaj baytı (fark) |
|---|---|---|---|---|---|
| kutu + düzey düzey (üretim) | 28.9 ± 6.0 | 6,582 ± 1,049 | 5,714 ± 942 | 5,685 ± 713 | 4,817 ± 615 |
| fonksiyonel + b=8, P1 | 26.7 ± 4.5 | 34,100 ± 3,372 | 18,633 ± 1,484 | 33,239 ± 3,067 | 17,772 ± 1,224 |
| fonksiyonel + b=8, P2 | 27.6 ± 4.5 | 40,859 ± 3,741 | 12,108 ± 1,140 | 39,996 ± 3,441 | 11,245 ± 871 |
| fonksiyonel + b=8, P3-0.02 | 27.5 ± 4.6 | 35,596 ± 3,528 | 10,289 ± 901 | 34,715 ± 3,241 | 9,408 ± 652 |
| fonksiyonel + b=8, P3-0.05 | 27.7 ± 4.7 | 31,266 ± 2,786 | 9,748 ± 866 | 30,358 ± 2,512 | 8,840 ± 619 |
| fonksiyonel + b=8, P3-0.10 | 28.6 ± 4.7 | 27,113 ± 2,177 | 9,449 ± 855 | 26,157 ± 1,932 | 8,494 ± 610 |

### Denetimler

- Denetim noktası: 80; bölme koşulu ihlali: 0; INV-5 sonda ihlali: 0.
- Sürüm sürüm bölme koşulu denetimi: 42109 sürüm, 0 ihlal.
- Yapısal işlemler (tohum toplamı): assignment_moves 676, birth 353, index_created 18, index_removed 0, index_split 8, promotion 3, retire 13, shortcut_changes 8.
- Kesinlik (tam aramayla aynı sorgu / sorgu): kutu 8000/8000; P1 8000/8000; P2 8000/8000; P3-0.02 8000/8000; P3-0.05 8000/8000; P3-0.10 8000/8000.
- Karşılaşma başına denetim (fonksiyonel kol, üretimin cevabına göre; farklı karşılaşma sayısı): P1: cevap 0, öğrenme kararı 0, S_best 214, kısayol kullanımı 1885; P2: cevap 0, öğrenme kararı 0, S_best 257, kısayol kullanımı 1886; P3-0.02: cevap 0, öğrenme kararı 0, S_best 346, kısayol kullanımı 1710; P3-0.05: cevap 0, öğrenme kararı 0, S_best 480, kısayol kullanımı 1476; P3-0.10: cevap 0, öğrenme kararı 0, S_best 734, kısayol kullanımı 1323.
- Üretim kolunun sayım motoru ile üretimin kendi sayaçları arasında fark: 0 karşılaşma.
- `PROTOTYPE_UPDATE`: üretimin kendi sayacı 137647, fark modeliyle 137645.
- Sorgu koordinatlarının açık uç bölmesine düşme oranı: 0.0018.
- Zarf belleği (son): kutu 0.09 ± 0.01 MB, fonksiyonel 1.57 ± 0.14 MB (93 kayıt, 91 düğüm).
- Yerel hesap: karşılaşma başına yeniden hesaplanan bölme 2,429 (2.34 kavram).
