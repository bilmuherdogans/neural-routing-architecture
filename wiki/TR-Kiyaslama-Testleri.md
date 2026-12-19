🌐 **Türkçe** · [English](EN-Benchmarks)

# Standart Veri Kümelerinde Kıyaslama

Bu sayfa NRA'nın, sürekli öğrenme alanında kullanılan iki açık veri kümesinde bilinen yöntemlerin yanında ne yaptığını ve deneysel **Gelişmiş NRA** uzantısının neyi değiştirdiğini anlatır. Ölçümler 17–19 Aralık 2026'da yapıldı. Kısaca:

- Öğretim sırasında ad verildiğinde **Gelişmiş NRA, CORe50'de sınıf ortalaması yönteminin düzeyine çıkıyor** (0,73; Gelişmemiş NRA'da 0,25–0,40). Ama **Streaming LDA'yı hiçbir yerde geçmiyor**, **OpenLORIS'te ise Gelişmemiş NRA'nın ve bütün klasik yöntemlerin gerisinde kalıyor**.
- Ad verilmediğinde, yani uzantının asıl hedefinde, **basit klasik kümeleme daha iyi**.

Düzenek ve ham sayılar: [`benchmarks/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/benchmarks), [`results/benchmarks/RESULTS.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/results/benchmarks/RESULTS.md), [`experiments/experience-layer/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/experiments/experience-layer).

---

## 1. İki terim

| Terim | Anlamı |
|---|---|
| **Gelişmemiş NRA** | 0.2 uzantılarıyla NRA çekirdeği; Göz sayfasının (kapı 8766) kullandığı hâl. |
| **Gelişmiş NRA** | Gelişmemiş NRA ile birlikte [`src/nra/experience/`](https://github.com/bilmuherdogans/neural-routing-architecture/tree/main/src/nra/experience) uzantısı: kısa ömürlü izler, kimlik hipotezleri, bağ güvenilirliği, geri alınabilir bağlar ve kullanıcıya sorulan sorular. **Varsayılan olarak kapalıdır**; bir araştırma uzantısıdır, şartnamenin parçası değildir ve bağımsız olarak doğrulanmamıştır. Göz sayfasında `NRA_EXPERIENCE=1` ile açılır. |

Gelişmiş NRA, çekirdekteki tanıma kanıtına, eşiklere, zarflara ve budamaya dokunmaz. Kavram ağının yanında kendi kimlik belleğini tutar ve çekirdekle 0.2 taslağındaki "aynı şey" işareti üzerinden konuşur.

## 2. Düzen

Bütün yöntemler **aynı dondurulmuş özellikleri** alır: Göz sayfasının kullandığı ImageNet ResNet-50'nin 2048 sayısı. Hiçbir şeye ince ayar yapılmaz; kıyas, yöntemlerin akıştan nasıl öğrendiği üzerinedir.

| Veri kümesi | Protokol | Kullanılan eğitim görüntüsü | Sınama görüntüsü | Sınıf |
|---|---|---:|---:|---:|
| CORe50 | NC (yeni sınıflar partilerle gelir), koşu 0 | 4.000 | 44.972 | 50 |
| CORe50 | NI (aynı sınıfların yeni oturumları), koşu 0 | 4.000 | 44.972 | 50 |
| OpenLORIS-Object | IROS 2019 protokolü | 25.110 | 20.295 | 69 |

Öğretim Göz sayfasındaki gibidir: gösterim başına 10 görüntü, her gösterimde nesnenin adı verilir. Doğruluk, bütün sınama görüntüleri içinde doğru yanıtlananların payıdır; "bilmiyorum" yanlış sayılır. Protokol başına tek koşu.

## 3. Adlı öğretim

| Yöntem | CORe50 NC | CORe50 NI | OpenLORIS |
|---|---:|---:|---:|
| Streaming LDA (Hayes ve Kanan 2020) | 0,821 | 0,821 | 0,983 |
| Doğrusal katman, toplu eğitim (üst sınır, akış yöntemi değil) | 0,806 | 0,801 | 0,974 |
| En yakın komşu (1-NN), her görüntüyü saklar | 0,686 | 0,686 | 0,993 |
| Sınıf ortalaması (NCM) | 0,740 | 0,740 | 0,795 |
| Akışta ince ayarlanan doğrusal katman, tekrar yok | 0,087 | 0,707 | 0,830 |
| **Gelişmiş NRA** | **0,732** | **0,730** | **0,610** |
| Gelişmiş NRA, zorunlu seçim | 0,751 | 0,749 | 0,634 |
| Gelişmemiş NRA (yalnızca "biliyorum" yanıtları) | 0,253 | 0,403 | 0,628 |
| Gelişmemiş NRA, eldeki aday | 0,331 | 0,466 | 0,676 |
| Göz örnek belleği, zorunlu seçim | 0,668 | 0,667 | 0,690 |
| Göz sayfası, ekranda gösterilen yanıt | 0,219 | 0,225 | 0,383 |

Gelişmiş NRA, CORe50 sorularının %94'üne, OpenLORIS sorularının %90'ına yanıt verdi; Gelişmemiş NRA %42, %48 ve %70'ine.

**Nasıl okunmalı**

- **CORe50.** Gelişmiş NRA sınıf ortalamasıyla başa baş, 1-NN'in önünde, Streaming LDA'nın 9 puan gerisinde. Zor olan NC protokolünde yeni sınıflar geldikçe doğruluğu düşmedi.
- **OpenLORIS.** Gelişmiş NRA, Gelişmemiş NRA'nın biraz altında ve klasik yöntemlerin çok gerisinde. Doğruluk eğitim boyunca 0,62 ile 0,72 arasında gezindi, son partiden sonra 0,59'a düştü. Olası neden: bir kimlik en çok 64 iz tutuyor, OpenLORIS ise her nesneyi yaklaşık 120 kez gösteriyor; eski ortamlar bellekten düşüyor. **Bu ölçülmedi**; sınır da sınama kümesine bakılarak ayarlanmadı.
- **Kazanç nereden geliyor.** Üç protokolde de Gelişmiş NRA'nın içindeki çekirdek tanıma yolu, kayıtlı Gelişmemiş NRA sonucunu aynen verdi. Ad verildiğinde uzantı, kavram ağının öğrendiğini değiştirmiyor; kazanç uzantının kendi kimlik belleğinden geliyor ve bu bellek sınıf ortalamasına benzer davranıyor.
- Göz sayfasının gösterdiği yanıt düşük, çünkü sayfa emin olmadığında susuyor; yanıt verdiğinde %94–97 doğru.

## 4. Ad vermeden öğrenme

Daha küçük bir sınama: 50 nesne, 3'er karelik 400 gösterim, 1.200 soru karesi; CORe50 ve OpenLORIS'in kayıtlı 64 sayılık göz özellikleri üzerinde. Ad verilmez. "Bloklu" sırada bir nesnenin görünümleri art arda gelir, "karışık" sırada nesneler iç içe geçer. Puan, doğru yanıtı yalnızca en az 6 öğretim karesi tutan ve çoğunluğu tek nesneye ait olan bir kümeden geldiğinde sayar. Düz doğruluk, her gösterimi ayrı küme olarak saklayan bir yöntemi ödüllendirirdi.

| Yöntem | CORe50 bloklu | CORe50 karışık | OpenLORIS bloklu | OpenLORIS karışık |
|---|---:|---:|---:|---:|
| DP-means | 30,8 | 27,3 | 50,9 | 49,7 |
| Hiyerarşik kümeleme (ortalama bağlantı, toplu) | 31,2 | 31,7 | 51,1 | 50,2 |
| Sıralı k-means (nesne sayısı verilmiş) | 33,2 | 24,4 | 54,4 | 43,2 |
| Lider-izleyici | 11,8 | 19,3 | 37,1 | 38,2 |
| COBWEB/CLASSIT (dondurulmuş K1 ayarı; tek küme kurdu) | 2,0 | 2,0 | 2,0 | 2,0 |
| **Gelişmiş NRA** | **15,9** | **17,7** | **34,5** | **38,3** |
| Gelişmiş NRA + yanıtlanan 40 soru | 17,9 | 4,9 | 41,8 | 22,0 |
| Gelişmemiş NRA | 18,2 | 22,8 | 33,4 | 36,9 |
| *Adlı, ölçek için:* sınıf ortalaması | 74,4 | 74,4 | 83,4 | 83,4 |
| *Adlı, ölçek için:* Streaming LDA | 84,1 | 84,1 | 97,9 | 97,9 |

Değerler yüzdedir. Klasik yöntemlerin eşikleri puanlanan kümede değil, öteki veri kümesinde seçildi.

**Nasıl okunmalı**

- Gelişmiş NRA, DP-means ve hiyerarşik kümelemenin 12–16 puan gerisinde. Gösterimleri birleştirmekte fazla çekingen: 400 gösterimden 255–356 ayrı kimlik çıkarıyor.
- Gelişmiş NRA burada Gelişmemiş NRA'dan iyi değil. Uzantının hedefi olan adsız öğrenmede iyileşme **sağlanamadı**.
- Sorduğu 40 soruya yanıt vermek bloklu sırada yarıyor, karışık sırada zarar veriyor.

## 5. Sınırlar

- Protokol başına tek koşu; gösterim başına 10 görüntü. Bütün eğitim görüntülerini kullanan koşu NRA için tamamlanmadı.
- Bölüm 3'teki Gelişmiş NRA sayıları `experiments/experience-layer/results/big_*.log` günlüklerinden gelir; koşu başına JSON dosyaları yazılmadı.
- Bu koşular, çalışma kopyasındaki çekirdek bu depoyla eşitlenmeden hemen önce yapıldı. Sonucu etkileyen tek fark (`learning.py` içinde gölgelenen bir değişken) önceden düzeltilmişti ve Gelişmemiş NRA yolu kayıtlı sayıları aynen verdi. Koşular eşitlemeden sonra yinelenmedi.
- Adsız sınama, örnekleme dosyaları depoda bulunmayan 50 nesnelik bir örnek kullanır; Bölüm 4 yalnızca depodan yeniden üretilemez.
- Tek omurga (ResNet-50, ImageNet). Stream-51, Aralık 2026'da indirilemedi.
- Gelişmiş NRA gerçek kamerayla denenmedi.

## 6. Yeniden üretme

```bash
pip install -r requirements-demo.txt
export NRA_DATA=~/nra-datasets
python benchmarks/features.py core50:NI:0 core50:NC:0 openloris:iros   # işlemcide saatler sürer; kaldığı yerden devam eder
python benchmarks/run.py core50:NC:0 --methods ncm,slda,knn,naive,offline --per-showing 10
python benchmarks/run.py core50:NC:0 --methods eye --per-showing 10
python experiments/experience-layer/big_test.py core50:NC:0 --per-showing 10
python benchmarks/report.py
```

Veri kümelerinin kaynakları ve lisansları [`benchmarks/README.md`](https://github.com/bilmuherdogans/neural-routing-architecture/blob/main/benchmarks/README.md) dosyasındadır. Depoda hiçbir veri kümesi dosyası tutulmaz.

## Ayrıca bakınız

- [[Sonuçlar ve Değerlendirme|TR-Sonuclar-ve-Degerlendirme]]
- [[Durum ve Sınırlılıklar|TR-Durum-ve-Sinirliliklar]]
- [[Deneyleri Yeniden Üretme|TR-Deneyleri-Yeniden-Uretme]]
- [[Ana Sayfa|TR-Ana-Sayfa]]
