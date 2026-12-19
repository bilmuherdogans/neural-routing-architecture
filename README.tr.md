# NRA — Sinirsel Yönlendirme Mimarisi

**Bilgisayar ağlarının yönlendirme mantığıyla öğrenme.**

🌐 **Diller / Languages:** [English](README.md) · **Türkçe** · Wiki: [Deutsch](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/DE-Home) · [Français](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/FR-Home) · [Español](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/ES-Home) · [中文](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/ZH-Home) · [العربية](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/AR-Home) · [日本語](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/JA-Home)

📖 **Dokümantasyon:** çok dilli belgelerin tamamı [proje wikisinde](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/TR-Ana-Sayfa) (aynı içerik bu depoda [`wiki/`](wiki/) klasöründe de bulunur).

---

## NRA nedir?

İnternette hiçbir cihaz ağın tamamını bilmez. Her yönlendirici yerel bir tablo tutar ve komşularıyla kısa özetler paylaşır; buna rağmen bir paket milyarlarca hedef arasından doğru olanı bulur. NRA şu soruyu sorar: bu **merkezsiz yönlendirme mantığı**, **adrese göre değil içeriğe göre yönlendiren bir öğrenme modeline** dönüştürülebilir mi?

NRA'da:

- **Her kavram kimliği olan bir düğümdür**; bilgi ortak ağırlıklara dağılmaz.
- Düğümler **yalnızca komşularıyla konuşur** ve altlarındaki kavramların alabileceği en yüksek puan için **güvenli bir üst sınır (zarf)** yayımlar. Üst sınırı tanıma eşiğinin altında kalan dal hiç açılmaz; bu eleme doğru kavramı kaçırma riski olmadan yapılır.
- Gözlem, ait olduğu kavrama **durak durak yönlendirilir**; yoksa sistem **"tanımıyorum"** der (ağdaki *hedefe ulaşılamıyor* karşılığı).
- Öğrenme **kullanım sırasında** ve iki hızda olur: karşılaşmalar düğüm istatistiklerini hemen günceller; yeni kavramlar benzer ama tanınmayan gözlemlerden **aday olarak doğar** ve yeni kanıtla sınandıktan sonra kalıcı olur. Sistemin tamamı hiçbir zaman baştan eğitilmez.
- Her karar, geçtiği düğümlerin **izini** bırakır (`traceroute` gibi).

| Bilgisayar ağı | NRA |
|---|---|
| Yönlendirici | Kavram düğümü |
| Rota özeti | Zarf (güvenli üst sınır) |
| OSPF LSA | Ebeveyne özet duyurusu |
| TTL | Derinlik sınırı |
| ICMP "hedefe ulaşılamıyor" | "Tanımıyorum" |
| `traceroute` | Karar izi |

## Kameralı düzenek

Masa başı bir düzenekle nesneleri kamerayla NRA'ya öğretebilirsiniz. Dondurulmuş, önceden eğitilmiş **ResNet-50** *göz* görevini görür (görüntü → 2048 sayı → 64 sayı); **öğrenen ve tanıyan NRA'dır**. Sıradan bir işlemcide çalışır, görüntüler bilgisayardan çıkmaz, bellek yeniden başlatmada korunur. Bkz. [Kamera Düzeneği Kullanım Kılavuzu](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/TR-Kamera-Duzenegi-Kullanim-Kilavuzu). Öğrettiğiniz nesneleri kendi programınızda kullanmak için: [Entegrasyon Kılavuzu](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/TR-Entegrasyon-Kilavuzu).

## Bugünkü durum — dürüst özet

NRA bir **araştırma prototipidir (TRL 3)**: çalışan bir Python simülasyonu, otomatik sınamalar ve kameralı bir deneme düzeneği.

| Soru | Ölçülen |
|---|---|
| Yönlendirme doğru mu? | **Evet.** Sınanan 6.100 sorgunun tamamında NRA, bütün kavramlara tek tek bakan tam aramayla aynı tanıma sonucunu verdi. 10.000 kavramlık hazır ağda sorgu başına ortalama 642 düğüm ziyaret edildi (daha sıkı özet kullanan deney kolunda 131). |
| Ad vererek öğretme işe yarıyor mu? | Yapay sınamada doğruluk 0.2 uzantılarıyla %33'ten %88'e çıktı. Gerçek kamerayla ilk denemede sistem bir şişeyi ve bir kupayı öğrendi. |
| Ad vermeden öğrenme? | **Henüz zayıf:** yapay dünyalarda 100 kategoride yaklaşık %40, 1.000 kategoride yaklaşık %7. |
| Yerleşik yöntemlerden iyi mi? | **Gösterilmedi.** Önceden kayda alınmış karşılaştırmada 100 kategoride COBWEB/CLASSIT daha yüksek puan aldı (aynı kavram sayısında 0,543'e karşı 0,424). |
| Standart veri kümelerinde durum? | **Klasik yöntemlerin gerisinde.** Dondurulmuş ResNet-50 özellikleriyle ve ad verilerek CORe50 NC, CORe50 NI ve OpenLORIS'te NRA 0,25 / 0,40 / 0,63 alıyor; Streaming LDA 0,82 / 0,82 / 0,98. Deneysel **Gelişmiş NRA** uzantısı (varsayılan kapalı) 0,73 / 0,73 / 0,61'e ulaşıyor: CORe50'de sınıf ortalamasıyla başa baş, OpenLORIS'te daha kötü. Ad verilmediğinde DP-means'in 12–16 puan gerisinde. |
| Maliyet doğrusal altı mı büyüyor? | **Açık soru.** Ziyaret sayısı tam aramadan çok düşük, ama kavram sayısıyla neredeyse aynı oranda artıyor. |

Ayrıntılar: [Kıyaslama Testleri](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/TR-Kiyaslama-Testleri) · [Sonuçlar ve Değerlendirme](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/TR-Sonuclar-ve-Degerlendirme) · [Durum ve Sınırlılıklar](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/TR-Durum-ve-Sinirliliklar).

## Hızlı başlangıç

```powershell
git clone https://github.com/bilmuherdogans/neural-routing-architecture.git
cd neural-routing-architecture
python -m pip install -r requirements.txt
python -m pip install -e .
python -m pytest
```

Kameralı düzenek (`torch`, `torchvision`, `pillow` ve ResNet-50 ağırlıkları gerekir):

> **NRA'yı denemek için Göz düzeneğini (ResNet-50) kullanın: `apps/webcam-demo` klasöründe `python eye_server.py` (ya da `start.cmd` dosyasını çift tıklayın), sonra http://localhost:8766 adresini açın.** 8765 kapısındaki sekiz sayılık düzenek kayıt için tutulan eski bir deneydir; deneme için onu kullanmayın.

```powershell
python -m pip install -r requirements-demo.txt
curl.exe -L https://download.pytorch.org/models/resnet50-0676ba61.pth -o apps/webcam-demo/eye_model/resnet50-0676ba61.pth
cd apps/webcam-demo
python eye_server.py              # sonra http://localhost:8766 adresini açın
```

Ayrıntı: [Kurulum ve Testler](https://github.com/bilmuherdogans/neural-routing-architecture/wiki/TR-Kurulum-ve-Testler).

## Depo yapısı

| Yol | İçerik |
|---|---|
| [`src/nra/`](src/nra/) | NRA çekirdeği: graf, zarflar, tanıma, öğrenme, adaylar, değişmezler, simülasyon düzeneği |
| [`tests/`](tests/) | Çekirdek testleri |
| [`apps/webcam-demo/`](apps/webcam-demo/) | Kameralı düzenekler: sekiz özellikli (8765) ve ResNet-50 gözlü (8766) |
| [`src/nra/experience/`](src/nra/experience/) | Deneysel "Gelişmiş NRA" uzantısı (izler, kimlik hipotezleri, geri alınabilir bağlar, sorular); varsayılan kapalı |
| [`benchmarks/`](benchmarks/) | CORe50 ve OpenLORIS'te Streaming LDA, NCM, 1-NN ve ince ayarla kıyaslama |
| [`src/comparison/`](src/comparison/) | COBWEB/CLASSIT ve HNSW ile önceden kayda alınmış karşılaştırma |
| [`experiments/independent-checks/`](experiments/independent-checks/) | Raporlanan sayıları yeniden türeten bağımsız denetim betikleri |
| [`experiments/v02-measurements/`](experiments/v02-measurements/) | 0.2 uzantılarının ölçümleri |
| [`experiments/experience-layer/`](experiments/experience-layer/) | Gelişmiş NRA ölçümleri ve klasik kümelemeyle kıyas |
| [`results/`](results/) | Raporların dayandığı sayısal sonuçlar |
| [`docs/management-review/`](docs/management-review/) | Kanıta dayalı değerlendirme, kanıt defteri, grafikler |
| [`docs/`](docs/) | Şartname (v0.1 dondurulmuş, v0.2 taslak), raporlar ve yayımlanan makale |
| [`wiki/`](wiki/) | Çok dilli wikinin kaynağı |

Bilerek dahil edilmeyenler: kişisel kamera görüntüleri ve kayıtları, canlı bellek dosyaları, deney kayıtları, büyük ara simülasyon durumları (`*.pkl`), paketlenmiş ikili kütüphaneler ve ResNet-50 ağırlıkları (indirme bağlantısı yukarıda).

## Makale

NRA'nın arkasındaki fikirler, genel okuyucu için [Celsus Hub'da yayımlanan](https://celsushub.com/tr/blog/tr-1d5790c1-93f1-408f-a990-7ce17c220a7c) *"Bilgisayar Ağlarının Yönlendirme Mantığıyla Öğrenme: Sinirsel Yönlendirme Mimarisi (NRA)"* makalesinde anlatılır. Bir kopyası [`docs/article/celsushub/`](docs/article/celsushub/) klasöründedir.

## Katkı

En değerli katkılar eleştiri, sonuçların bağımsız olarak yeniden üretilmesi ve kendi verinizle deneme yapmaktır. Bkz. [CONTRIBUTING.md](CONTRIBUTING.md).

## Lisans

- **Kod:** [PolyForm Noncommercial 1.0.0](LICENSE): araştırma, eğitim, kişisel ve diğer ticari olmayan kullanımlar serbesttir; **ticari kullanım izinli değildir**.
- **Belgeler, makaleler, raporlar, şekiller:** [CC BY-NC-SA 4.0](LICENSE-docs).
- Üçüncü taraf bileşenler: [NOTICE.md](NOTICE.md).

Araştırmada kullanırsanız lütfen atıf yapın: [CITATION.cff](CITATION.cff).
