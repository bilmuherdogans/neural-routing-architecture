# Sıkça Sorulan Sorular

Bu sayfa NRA'yı yeni tanıyan birinin sorabileceği soruları kısa cevaplarla toplar. Her cevap projedeki bir belgeye dayanır; ayrıntı için ilgili wiki sayfasına bağlantı verilmiştir. Kısaca: NRA, kavramları ayrı düğümlerde tutan ve gözlemi içeriğine göre doğru kavrama yönlendiren deneysel bir öğrenme mimarisidir; bir araştırma prototipidir (TRL 3) ve yerleşik yöntemlerden daha iyi olduğu gösterilmemiştir.

---

## Temel kavramlar

### 1. NRA nedir?

Gözlemlerden kavram kuran, her kavramı kalıcı kimlikli ayrı bir düğümde saklayan ve bu kavramlara içerik temelli mesaj yönlendirmesiyle ulaşan, çalışırken öğrenen bir bellek mimarisidir [K-01, K-17]. Fikir, bilgisayar ağlarındaki yönlendirme mantığından gelir: hiçbir yönlendirici ağın tamamını bilmez, ama paket doğru hedefe ulaşır. Bkz. [[Ağ Temelleri|TR-Ag-Temelleri]], [[Mimari|TR-Mimari]].

### 2. NRA bir yapay sinir ağı mı?

Hayır. Adındaki "Neural" esin kaynağını anlatır; mimarinin içinde sinir ağı yoktur. Çekirdek yalnızca `numpy` ve `scipy` kullanır [B-08]. Bilgi ağırlıklara dağılmaz; her kavramın kendi istatistiği ve kimliği vardır. Bkz. [[NRA ve Yapay Sinir Ağları|TR-NRA-ve-Yapay-Sinir-Aglari]].

### 3. Kamera düzeneğinde ResNet-50 var; o zaman sinir ağı kullanılmıyor mu?

Kullanılıyor, ama "göz" olarak. Hazır eğitilmiş ResNet-50 görüntüyü sayılara çevirir; ağırlıkları yeniden eğitilmez. NRA görmeyi öğrenmez; modelin verdiği 64 sayının üstünde kavram kurar (`apps/webcam-demo/eye.py`). Algılayıcı çekirdekten ayrıdır [K-17]. Bkz. [[Göz, ResNet ve Bellek|TR-Goz-ResNet-ve-Bellek]].

### 4. NRA büyük dil modellerinin (LLM) yerini alır mı?

Hayır. Yönetim değerlendirmesine göre NRA büyük modellerle yarışmaz; onların yanında çalışabilecek bir bellek bileşeni adayıdır (`NRA_EXECUTIVE_REPORT.md`, Bölüm 10). Bugünkü kod yalnızca `VISION` duyu türünü kabul eder [K-19]; metinle çalışmaz. "Yapay zekâ asistanları için uzun süreli bellek" yalnızca aday bir kullanım alanıdır ve sınanmamıştır. Bkz. [[Kullanım Alanları|TR-Kullanim-Alanlari]].

### 5. Beyin gerçekten böyle mi çalışıyor?

Bu iddia edilmiyor. Şartname açıkça yazar: belge, beynin böyle çalıştığını iddia etmez (`nra-v0.2-specification-draft.tr.md`, giriş). Beyin bir benzetme ve esin kaynağıdır. Bkz. [[Beyin ve Yönlendirme Benzetmesi|TR-Beyin-ve-Yonlendirme-Benzetmesi]].

### 6. "Merkezsiz" ne demek? Birden çok bilgisayarda mı çalışıyor?

Hayır. "Merkezsiz" donanımı değil, karar biçimini tanımlar: hiçbir düğüm ağın tamamını görmez. Bugün bütün düğümler tek bilgisayarda, tek bir programda çalışır ve tek dosyaya yazılır. Dağıtık çalışma ölçülmedi (makale; [B-12], [B-10]).

## Öğrenme ve tanıma

### 7. NRA "bilmiyorum" diyebilir mi?

Evet, tasarım gereği. Hiçbir kavram eşiği geçmezse sonuç "eşleşme yok" olur; iki kavram arasında kalırsa "emin değilim" der [K-09]. **Ama pratikte bu zayıftır:** sentetik sınamada öğretilmemiş nesnelerin %86–94'üne yanlışlıkla "tanıyorum" dedi; gerçek kamera oturumunda 12 sorunun 6'sında [D-09, D-11]. Bkz. [[Sonuçlar ve Değerlendirme|TR-Sonuclar-ve-Degerlendirme]].

### 8. Öğrenilen bir nesne nerede saklanır?

Mimaride her kavram kendi düğümünde saklanır: istatistiği, sınırlı sayıda örnek, olay kayıtları ve bağlantıları [K-01, K-14]. Kamera düzeneğinde her şey yerel diskte durur: sekiz sayılık düzenekte `apps/webcam-demo/durum.pkl`, gerçek gözde `apps/webcam-demo/goz_durum.pkl`. Kavram resimleri ayrı klasördedir. Bkz. [[Kamera Düzeneği Kullanım Kılavuzu|TR-Kamera-Duzenegi-Kullanim-Kilavuzu]].

### 9. Bilgisayarı kapatınca öğrendikleri silinir mi?

Hayır. Bellek her gösterimden sonra diske yazılır ve sunucu açılırken geri okunur. Kalıcı olmayan tek şey boş arka plan kaydıdır; onu her açılışta yeniden kaydedersiniz (`webcam-trial-guide.tr.md`, "Kapatıp açınca ne kalır?").

### 10. Bir nesneyi öğrenmesi için kaç gösterim gerekir?

Gerçek göz sayfasında ad vererek en az 3 gösterim; 6–10 farklı açı önerilir (`apps/webcam-demo/README.md`). Üç örnek alt sınırdır, garanti değildir. Ad vermeden öğrenmede kavram daha geç doğar: sekiz sayılık düzenekte üç nesne sırayla gösterildiğinde ilk kavram yaklaşık 20. gösterimde doğdu (sahte veriyle ölçüldü).

### 11. Neden tek bir nesneyle başlamamalıyım?

Çünkü tanımak, ayırt etmektir. Yalnızca tek bir şey gösterilirse ayırt edecek başka bir şey yoktur ve sistem onu çok dar tanır. Gerçek kamerada yalnızca el gösterilen derste 24 gösterimin 7'si tanınıyordu; araya bir kalem öğretilince 19'u tanındı (`webcam-trial-guide.tr.md`). En az 2–3 farklı nesneyi dönüşümlü gösterin.

### 12. Ad vermek neden bu kadar önemli?

0.2 uzantısı P2 ile ad, NRA'ya "bunlar aynı şey" işareti olarak gider. Sentetik 48 nesnelik sınavda doğruluk adlı öğretimde 0,333'ten 0,875'e çıktı; adsız öğretimde ise 0,281 oldu (0.1.0'da 0,333) [D-09, D-10]. Bu farkın büyük bölümü adın ek bilgi olmasından gelir; "aynı koşulda daha iyi öğrenme" değildir.

### 13. Yanlış öğrendiği bir şeyi düzeltebilir miyim?

Mimaride tek bir kavramı silmek, o düğümü kaldırmak demektir (makale, §8). Bugünkü kamera düzeneğinde ise "yanlış" düğmesi ya da tek kavram silme yoktur; yanlış öğrenilen şey ancak tüm belleği silip yeniden öğreterek düzelir. Aynı nesneden iki kavram doğduysa ikisine aynı adı verebilirsiniz.

### 14. Yeni bir şey öğrenince eskileri unutur mu?

Mekanizma olarak eski düğümlerin sayaçlarına dokunulmaz; ağırlık üzerine yazma türünde unutma yoktur. Ama sentetik deneyde yeni kategoriler geldikçe erken kategorilerin doğruluğu 0,74'ten 0,52'ye düştü; kalıcı bozulma olup olmadığı ayrıştırılmadı [D-07]. "Eskiyi bozmadan öğrenir" iddiası bu veriyle desteklenmiyor.

## Karşılaştırma ve durum

### 15. NRA, COBWEB'den / HNSW'den / vektör veritabanlarından daha mı iyi?

Gösterilmedi. Önceden yazılmış protokolle yapılan karşılaştırmada 100 kategoride COBWEB daha doğru çıktı (0,543 ve 0,639'a karşı NRA 0,424); 10.000 kavramda aynı isabet için NRA'nın şimdiki tasarımı HNSW'den 8,28 kat fazla skor hesabı yaptı [D-05, D-06]. NRA'nın öne geçtiği tek güvenceli nokta, kesin rejimin tam aramayla aynı sonucu vermesidir. Bkz. [[Sonuçlar ve Değerlendirme|TR-Sonuclar-ve-Degerlendirme]].

### 16. O zaman NRA'nın değeri ne?

Mimarinin ayırt edici olduğu düşünülen özellikler (kavram kimliği, kanıt miktarı, karar izi, çağrışım ve olay belleği) yerleşik yöntemlerde aynı biçimde yoktur. Ama bunların **yararı ölçülmedi** [B-10]. Bilimsel katkı bugün için "bilinen yöntemlerin yeni bir birleşimi" düzeyindedir (`NRA_EXECUTIVE_REPORT.md`, Bölüm 10). Bkz. [[Durum ve Sınırlılıklar|TR-Durum-ve-Sinirliliklar]].

### 17. Proje ne kadar olgun? Üretimde kullanabilir miyim?

Hayır. Teknoloji hazırlık seviyesi TRL 3'tür; sahada hiç denenmedi. Paketleme ve API belgesi yoktur; durum dosyaları `pickle` biçimindedir [M-01, M-02]. Bkz. [[Durum ve Sınırlılıklar|TR-Durum-ve-Sinirliliklar]].

### 18. Literatürde benzeri var mı?

Bileşenlerin çoğu tek başına yeni değildir: ağ yönlendirmesi, artımlı kavram öğrenme ve çağrışımsal bellek uzun süredir çalışılır. Sistematik bir literatür taraması **henüz yapılmadı**; özgünlük bu yüzden kanıtlanmış değildir (makale §10). İlgili çalışma önerileri katkı olarak memnuniyetle karşılanır. Bkz. [[Kaynaklar|TR-Kaynaklar]].

### 19. Sonuçlara ne kadar güvenebilirim?

Kanıt düzeyleri farklıdır. En güvenilirler, 10 tek kullanımlık sınama tohumuyla yapılan karşılaştırma ve kesinlik sonuçlarıdır. 0.2 görüntü sonuçları tek koşudur; gerçek kamera sonucu tek oturumdur. 0.2 uzantıları ve ölçümleri aynı asistanla aynı gün yazıldı; bu bir bağımsızlık sınırıdır [B-16]. Her sayı kanıt kayıt defterinde dosyasıyla izlenebilir.

## Kurulum ve donanım

### 20. GPU gerekir mi?

Hayır. Çekirdek sıradan bir işlemcide çalışır. Kamera düzeneğinin ResNet-50 gözü için de işlemci yeterlidir (`requirements-demo.txt`); bir bakışın hesabı geliştirme bilgisayarında yaklaşık 30 milisaniye sürdü (`webcam-trial-guide.tr.md`). Makale de buluta veri göndermenin ya da ekran kartının gerekmediğini yazar.

### 21. Hangi Python sürümü gerekir?

Kod Python 3.13 ile sınandı (`requirements.txt`, simülasyon raporu). Bağımlılıklar: `numpy`, `scipy`, `matplotlib`, `pytest`; kamera için ayrıca `torch`, `torchvision`, `pillow`. Bkz. [[Kurulum ve Testler|TR-Kurulum-ve-Testler]].

### 22. ResNet-50 ağırlıkları neden depoda yok?

Dosya büyüktür (97,8 MB) ve torchvision'ın kendi lisansıyla dağıtılır (`NOTICE.md`). Kullanıcı kendisi indirir; bağlantı kök `README.md` dosyasındadır.

### 23. Bazı kamera testleri neden "atlandı" diyor?

`apps/webcam-demo/test_learning.py` ve `test_api.py` içindeki bazı testler özel kamera kaydına (`test_data/phone_regression.npz`, `phone.jpg`) dayanır. Bu kayıtlar kişisel veri olduğu için dağıtılmaz; dosya yoksa test atlanır. Kendi kaydınızı koyarak çalıştırabilirsiniz.

## Veri, gizlilik ve lisans

### 24. Kamera görüntülerim bir yere gönderiliyor mu?

Hayır. Sunucular yalnızca bu bilgisayardan (`localhost`) erişilebilir; görüntü bilgisayardan çıkmaz. Diske yalnızca sayılar, küçük kavram resimleri ve deney kayıtları yazılır; hepsi yereldir. Bkz. [[Kamera Düzeneği Kullanım Kılavuzu|TR-Kamera-Duzenegi-Kullanim-Kilavuzu]].

### 25. Kamera görüntüleri ve deney kayıtları neden depoda yok?

Çünkü kişisel veridir. Kamera resimleri, bellek durumları ve deney kayıtları bilerek dağıtılmaz (kök `README.md`). Yönetim değerlendirmesinde bile kamera görüntüleri mahremiyet nedeniyle açılmadı (`NRA_EVIDENCE_REGISTER.md`, son bölüm). Bu yüzden gerçek kamera sonuçları (örneğin [D-11]) depodaki dosyalardan yeniden üretilemez.

### 26. NRA'yı ticari olarak kullanabilir miyim?

Hayır. Kod **PolyForm Noncommercial 1.0.0** lisansıyla dağıtılır: araştırma, eğitim, kişisel ve öteki ticari olmayan kullanımlar serbesttir; **ticari kullanım izinli değildir** (`LICENSE`). Belgeler, makaleler, raporlar ve şekiller **CC BY-NC-SA 4.0** lisanslıdır (`LICENSE-docs`): atıf verilerek, ticari olmayan amaçla ve aynı lisansla paylaşılabilir. Üçüncü taraf bileşenler için `NOTICE.md`.

### 27. Üniversitede araştırma için kodu kullanabilir miyim?

Evet; ticari olmayan araştırma lisans kapsamındadır. Makalenin yazarı kodu Ar-Ge çalışmalarında kullanılmak üzere araştırmacılarla ücretsiz paylaşacağını açıkça yazmıştır (makale §10). Bağımsız yeniden üretim ve eleştiri en değerli katkıdır. Bkz. [[Yol Haritası ve Katkı|TR-Yol-Haritasi-ve-Katki]].

### 28. NRA'ya nasıl atıf yaparım?

Kök `README.md`, atıf bilgisi için depodaki `CITATION.cff` dosyasını gösterir. Yazı içinde atıf gerekiyorsa şunları belirtin: makalenin başlığı *"Bilgisayar Ağlarının Yönlendirme Mantığıyla Öğrenme: Sinirsel Yönlendirme Mimarisi (NRA)"* ([Celsus Hub](https://celsushub.com/tr/blog/tr-1d5790c1-93f1-408f-a990-7ce17c220a7c)), depo adresi `https://github.com/bilmuherdogans/neural-routing-architecture`, kullandığınız şartname sürümü (0.1.0 ya da 0.2.0-rc4) ve erişim tarihi. Belge lisansı (CC BY-NC-SA 4.0) atıf ister.

### 29. Bir hata buldum ya da sonucu yeniden üretemedim. Ne yapmalıyım?

GitHub'da bir issue açın: ne çalıştırdığınızı, hangi sayıyı beklediğinizi ve ne bulduğunuzu yazın. Uyuşmayan sonuçlar da değerlidir. Bkz. [[Deneyleri Yeniden Üretme|TR-Deneyleri-Yeniden-Uretme]] ve [[Yol Haritası ve Katkı|TR-Yol-Haritasi-ve-Katki]].

---

## Ayrıca bakınız

- [[Ana Sayfa|TR-Ana-Sayfa]]
- [[Sözlük|TR-Sozluk]]
- [[Mimari|TR-Mimari]]
- [[Sonuçlar ve Değerlendirme|TR-Sonuclar-ve-Degerlendirme]]
- [[Durum ve Sınırlılıklar|TR-Durum-ve-Sinirliliklar]]
- [[Kamera Düzeneği Kullanım Kılavuzu|TR-Kamera-Duzenegi-Kullanim-Kilavuzu]]
- [[Yol Haritası ve Katkı|TR-Yol-Haritasi-ve-Katki]]
