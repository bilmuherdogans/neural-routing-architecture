# NRA: Gördüklerinden Öğrenen, Öğrendikleri Arasında Yolunu Bulan Bir Sistem

*Teknik bilgi gerektirmeyen bir proje anlatımı · 15 Kasım 2026*

Bir masanın üzerine kırmızı bir kupa koyduğunuzu düşünün. Karşınızdaki bilgisayar kupanın adını bilmiyor. İçine çay konduğundan, bir sapı olduğundan veya mutfakta kullanıldığından da habersiz. Elinde yalnızca gördüğü nesnenin bazı ölçümleri var. Siz kupayı farklı zamanlarda tekrar gösterdikçe sistemin bu karşılaşmalar arasında bir benzerlik bulmasını istiyorsunuz. Bir süre sonra aynı nesneyle yeniden karşılaştığında onu tanımasını, yeterince farklı bir şey gördüğünde ise henüz tanımadığını belirtebilmesini bekliyorsunuz.

NRA projesi, bu tür bir öğrenmenin nasıl kurulabileceğini araştırıyor. Adının açılımı **Neural Routing Architecture**, Türkçesiyle **Sinirsel Yönlendirme Mimarisi**. Gözlemlerden kavramlar oluşturmayı, bu kavramlar arasında bağlantılar kurmayı ve ihtiyaç olduğunda ilgili bilgiye ulaşmayı bir arada ele alan deneysel bir hesaplama mimarisi.

Projenin merkezindeki soru şu: **Bir sistem, öğrendikleri çoğaldıkça aradığı bilgiyi nasıl bulacak?** Yüz kavramı tek tek kontrol etmek mümkün olabilir. Kavram sayısı binlere çıktığında aynı işi her gözlem için yapmak giderek pahalılaşır. NRA, bilgiyi bağlantılı küçük birimler halinde düzenleyerek yalnızca ilgili olabilecek bölümleri incelemeyi amaçlıyor. Üstelik bunu, bütün kavramların nerede olduğunu bilen merkezi bir kavram rehberine dayanmadan yapmak istiyor.

Bugün projede bu fikri sınayan çalışan bir Python simülasyonu, deney sonuçları, otomatik sınamalar ve kamerayla kullanılabilen bir deneme arayüzü bulunuyor. Sistem hâlâ araştırma aşamasında; özellikle sıfırdan öğrenme konusunda çözülmesi gereken önemli sorunları var.

**Sistemin öğrendiği “kavram” ne demek?**

Gündelik hayatta kupa dediğimizde görünüşünün yanında işlevini, adını ve kullanımını da düşünürüz. NRA'nın mevcut sürümünde kavram daha dar bir anlama geliyor: birbirine benzeyen karşılaşmalardan öğrenilmiş bir kategori.

Örneğin sistem, belirli renk ve biçim özelliklerinin tekrarlandığını fark ederek bunları bir kavram altında toplayabilir. Bu kavram, tek bir görüntünün kopyası olmaktan çok, o grubun özelliklerinin nasıl değiştiğini anlatan sayısal bir özettir. Yeni bir gözlem geldiğinde sistem, gözlemin bu özete ne kadar uyduğunu değerlendirir.

Kavramın başta bir kelimesi yoktur; yalnızca bir kimliği vardır. Kamera arayüzünde ona “kupa” adını verdiğinizde, oluşmuş kavrama sizin okuyabileceğiniz bir etiket eklemiş olursunuz. Bu işlem, modele kupanın ne işe yaradığını veya “kupa” kelimesinin dildeki anlamını öğretmez.

Bu nedenle sistemin öğrendiği kategorilerin insanların kullandığı kategorilerle örtüşmesi ayrıca sınanmalıdır. Aynı nesnenin çok farklı iki görünümünü iki ayrı kavram sayabilir; birbirine benzeyen iki farklı nesneyi de aynı kavramda toplayabilir.

**Bir şey nasıl öğreniliyor?**

Kupa örneğine dönelim. İlk karşılaşmada sistem, gözlemi mevcut kavramlarıyla karşılaştırır. Henüz uygun bir kavram yoksa gözlem, daha sonra incelenmek üzere bir havuza alınır. Benzer karşılaşmalar farklı sahnelerden geldikçe yeni bir kategori olabileceğine dair veri birikir.

Yeterli veri olduğunda sistem bir **aday kavram** oluşturur. Bu, “Bunları birlikte değerlendirmek işe yarayabilir” önerisidir. Aday hemen kullanılmaya başlanmaz. Sonradan gelen yeni gözlemlerle sınanır: Bu ayrı kategori, gözlemleri mevcut yapıdan daha iyi açıklıyor mu?

Cevap yeterince güçlü biçimde olumluysa aday etkin bir kavrama dönüşür. Değilse adaydan vazgeçilir. Böylece bir fikri ortaya çıkaran örneklerle o fikrin işe yaradığını sınayan örnekler ayrılır.

Öğrenmenin iki temposu vardır. Yeni karşılaşmalar, ilgili kavramların sayısal özetlerini hızla günceller. Yeni kavram oluşturmak veya iki kavramı birleştirmek gibi daha büyük değişiklikler ise ayrı bir değerlendirme aşamasında yapılır. Kodda bu ikinci aşamaya **pekiştirme** denir; burada kastedilen, öğrenilen yapının yeniden değerlendirilmesidir.

Sistem açık bir eşleşme bulduğunda ilgili kavramı günceller. Birden fazla güçlü ihtimal varsa gözlemi belirsiz olarak ele alır; uygun olduğunda daha genel bir ortak kavram üzerinden öğrenir. Hiçbir kavram yeterli gelmezse, tamamlanmış aramanın ardından gözlemi yeni kavram oluşumuna kaynak olacak havuza bırakır. Aramayı bitirememiş olması ile gerçekten uygun kavram bulamaması farklı durumlardır.

**Öğrendikleri arasında yolunu nasıl buluyor?**

Büyük bir müzede belirli bir eseri aradığınızı düşünün. Her odaya tek tek girmek yerine bölümlerin girişindeki açıklamalara bakabilirsiniz. Bir bölümün içeriği aradığınız eserle uyuşmuyorsa o bölüme girmeden ilerlersiniz.

NRA'da da kavramlar, bağlantılardan oluşan bir ağ içinde bulunur. Bazı birimler kavramları temsil eder; bazıları yalnızca aramayı yönlendirir. Her birim, altında ulaşılabilecek kavramlara ilişkin küçük bir özet taşır. Yeni gözlem bu özetler üzerinden değerlendirilir ve umut vadeden dallara gönderilir.

Burada kritik nokta, bir dalı elemenin gerekçesidir. Sistem, o dalın verebileceği en yüksek eşleşme puanı için güvenli bir sınır hesaplamaya çalışır. Bu sınır bile yeterli değilse dalın içini incelemek gerekmez. Böylece uygun kavramı atlamadan gereksiz aramayı azaltmak hedeflenir.

Bu düzen bilgisayar ağlarındaki yönlendirmeden esinlenir: her birim bütün ağı bilmek yerine kendi bağlantılarını ve yerel bilgilerini kullanır. Bununla birlikte mevcut simülasyon tek süreçte çalışır ve sorguyu başlatıp sonuçları toplayan bir giriş noktası vardır. Dolayısıyla “dağıtık yönlendirme”, burada kavramlara erişimin tasarımını anlatır; çok sayıda fiziksel bilgisayarda çalışmanın sınandığı anlamına gelmez.

**NRA hangi sorulara cevap verebilir?**

Mevcut sistemin cevapları tanıma ve hatırlama çevresinde toplanır. Aşağıdaki sorular, yaptığı işlemlerin gündelik dildeki karşılıklarıdır; çekirdeğe serbest metin yazarak soru sorulduğu anlamına gelmez.

| Gündelik dilde soru | Modelin üretebildiği karşılık |
| --- | --- |
| “Bunu daha önce gördüklerime benzetebiliyor muyum?” | Gözleme en uygun öğrenilmiş kavramı belirleme. |
| “Hangi gruba ait olabilir?” | Uygun genel kavramı ve varsa daha özel adayı bildirme. |
| “Tek bir güçlü ihtimal mi var?” | Yakın rakip kavramları ve belirsizliği belirtme. |
| “Bunu henüz tanımıyor muyum?” | Arama koşulları sağlandığında, yeterli eşleşme bulunmadığını bildirme. |
| “Bununla birlikte genellikle ne görüyordum?” | Aynı sahnelerde ilişkili biçimde görülen kavramları hatırlama. |
| “Bununla ilgili hangi karşılaşmaları saklamıştım?” | Bellekte tutulan seçilmiş olayları, zaman ve sahne bilgileriyle getirme. |

Örneğin kupa ile kaşığı tekrar tekrar aynı sahnelerde gözlemleyen sistem, bu iki kavram arasında bir çağrışım oluşturabilir. Kupadan başlayan bir hatırlama işlemi kaşığı getirebilir. Bu, “Kupa ile kaşık deneyimlerimde birlikte görülüyor” bilgisidir. Kaşığın içeceği karıştırmak için kullanıldığını öğrenmiş olduğu anlamına gelmez; birlikte görülme, neden veya işlev bilgisi sağlamaz.

Bellek de her karşılaşmanın eksiksiz kaydı değildir. Sistem kavramların genel istatistiklerini, yeni kavram üretmek için bazı örnekleri ve hatırlamak için seçilmiş olayları ayrı tutar. Böylece her şeyi saklamadan öğrenmeye çalışır. Ancak kavram sayısı arttıkça toplam bellek ihtiyacı da büyür.

**Kameralı örnek bize ne gösteriyor?**

Projede bulunan kamera düzeneği bu süreci görünür kılar. Tarayıcı görüntüden sekiz özellik çıkarır: kırmızı ve yeşil renk payı, parlaklık, görüntüdeki büyüklük, uzunluk oranı, şeklin doluluğu, kenar ve doku yoğunluğu, renk çeşitliliği. NRA çekirdeğine görüntünün kendisi yerine bu sayılar verilir.

Bu yüzden denemenin başarısı, ölçümlerin nesneleri ne kadar iyi ayırdığına bağlıdır. Benzer renk ve biçimdeki iki nesne sistem için birbirine çok yakın görünebilir. Işık, uzaklık veya kamera açısı değişince aynı nesnenin ölçümleri de değişebilir. Kullanışlı özellikleri insanların seçmiş olması, başlangıçta sisteme verilen bir ön bilgidir.

Arayüzdeki “Göster ve öğret” işlemi hem tanıma hem öğrenme yapar. “Bu ne?” işlemi ise öğrenme durumunu değiştirmeden tanımayı sınamak içindir. Ekrandaki “Bunu tanıyorum” ve “Emin değilim” gibi cümleleri arayüz, modelin sayısal sonuçlarından hazırlar. Modelin kendiliğinden Türkçe öğrendiği veya sohbet ettiği bir düzen değildir.

Kamera demosunun ayarları, kısa bir oturumda kavram oluşumunu gözlemleyebilmek için ana deneylerden farklı seçilmiştir. Dolayısıyla demodaki bir başarı oranı doğrudan araştırma raporundaki sonuçların yerine konulamaz. Bu yazı hazırlanırken kamera denemesi çalıştırılmadı; anlatım rehber ve kaynak kod incelemesine dayanıyor.

**Deneyler neyi gösteriyor?**

Projeyi değerlendirirken iki ayrı başarıyı ayırmak gerekir: **öğrenilmiş kavramlar arasında doğru arama yapmak** ve **doğru kavramları öğrenmek**.

Simülasyon raporuna göre, kesin arama koşullarında incelenen 6.100 sorgunun tamamında NRA ile bütün kavramları tarayan yöntem aynı sonucu verdi. Hazır kurulmuş 10.000 kavramlık ağda NRA, sorgu başına ortalama yaklaşık 642 düğüm ziyaret etti. Bu, ilgili bilgiyi her kavrama tek tek bakmadan bulma fikri için somut bir sonuçtur. Buradaki eşitlik, tanıma sonucu için raporlanan eşdeğerliktir; eşleşme bulunmayan sorgularda eşik altında kalan iç adayın kimliği farklılaşabilir.

Bu sonuç, nesnelerin yüzde yüz doğru tanındığı anlamına gelmez. İki arama yöntemi aynı hatalı kavramı da seçebilir. Nitekim rapordaki sıfırdan öğrenme deneylerinde gerçek kategori doğruluğu, 100 kategorili yapay dünyada yaklaşık yüzde 40, 1.000 kategorili dünyada yaklaşık yüzde 7 düzeyindedir. Bu oranlar gerçek kamera performansı değil, belirtilen kontrollü deneylerin ölçümleridir.

Aramanın büyüme davranışında da açık bir sorun vardır. Ana sürüm çok daha az düğüm ziyaret etse bile kavram sayısı arttığında arama yükü neredeyse aynı oranda artmaktadır. Üstelik birimler arası mesajların taşınması da ek maliyet getirir. Daha az düğüm ziyaret etmek, tek başına aynı oranda süre veya enerji tasarrufu kanıtlamaz.

Ayrı deneylerde daha ayrıntılı özetler ve daha umut vadeden dallara önce bakılmasıyla daha iyi sonuçlar alınmıştır. Hazır 10.000 kavramlık ağlarda ortalama ziyaret yaklaşık 640'tan 131'e düşmüştür. Bunun daha fazla bellek ve farklı iletişim maliyetleri gibi bedelleri vardır. Bu seçenekler ayrı deney kollarıdır; yürürlükteki 0.1.0 sürümünün varsayılan davranışıyla karıştırılmamalıdır. Projedeki 0.2 belgesi de henüz taslaktır.

**Bu yaklaşım ne işe yarayabilir?**

NRA'nın bugün en somut kullanım değeri, öğrenme ve belleğin birlikte nasıl çalışabileceğini incelemeye yarayan bir araştırma ortamı olmasıdır. Yeni kategorilerin hangi koşullarda doğduğunu, belirsizliğin öğrenmeyi nasıl etkilediğini ve bilgiye erişmenin neye mal olduğunu aynı sistem içinde gözlemlemeyi sağlar. Kamera arayüzü de bu mekanizmaları deneyerek anlamak için kullanılabilir.

Daha uzun vadede bu yaklaşım, çevresiyle karşılaştıkça kendi kavramlarını geliştiren bir robotun tanıma ve bellek bileşenine katkı sağlayabilir. Bir nesneyi önceki deneyimlere bağlamak ve o nesneyle ilişkili karşılaşmaları getirmek, böyle bir sistemin ihtiyaç duyabileceği işlevlerdir. Bunun güvenilir bir uygulamaya dönüşmesi için algılama, kategori öğrenme ve yanlış bilgiyi düzeltme sorunlarının geliştirilmesi gerekir.

Mevcut sürümde özellikle sonuncusu önemlidir: sistem kendinden emin biçimde yanlış bir eşleşme yaptığında, dışarıdan “Bu yanlış” geri bildirimi alarak düzeltme yapan bir mekanizma bulunmaz. Kendi kararını öğrenmeye taşıması, hatanın pekişmesine neden olabilir.

Projenin uzun vadeli hedefleri arasında davranış öğrenme, farklı duyuları birleştirme, dil ile kavramları ilişkilendirme ve sistemler arasında bilgi paylaşma da vardır. Bunlar bugünkü sürümde tamamlanmış yetenekler değildir. “Sinirsel” adı da beynin bu şekilde çalıştığının gösterildiği anlamına gelmez; mimari beyin ve ağ iletişimi fikirlerinden esinlenir.

NRA'nın araştırdığı şey, bir gözlemin zaman içinde nasıl bilgiye dönüşeceği ve bu bilgi büyüdükçe ona nasıl erişileceğidir. Projedeki çalışan mekanizmalar bu soruyu deneylerle ele almayı mümkün kılıyor. Bundan sonraki belirleyici adım, erişimde elde edilen kazanımı daha güvenilir öğrenmeyle birleştirebilmek olacak.

---

**Bu yazının dayandığı proje kaynakları**

Bu metin, proje belgeleri ve ilgili kaynak kodları karşılaştırılarak hazırlanmıştır. Deney sayıları mevcut rapor ve sonuç dosyalarından alınmıştır; bu doküman çalışmasında deneyler yeniden çalıştırılmamıştır.

- [NRA v0.1 Tasarım Sözleşmesi](../spec/nra-v0.1-specification.tr.md): amaç, kavram tanımı, öğrenme, tanıma, bellek ve kapsam sınırları.
- [NRA Makalesi](../article/nra-article-draft.tr.md): mimarinin bütünlüklü teknik anlatımı ve bulguların yorumu.
- [Simülasyon Raporu](../reports/v0.1-simulation-report.tr.md) ve [ana deney özeti](../../results/run_full/summary.md): arama eşdeğerliği, ziyaret maliyeti ve öğrenme başarısı.
- [Arama deney kolu sonuçları](../../results/search_arm/test_summary.md) ve [öğrenme sırasında güncelleme sonuçları](../../results/envelope_dyn/test_summary.md): alternatiflerin kazanımları ve maliyetleri.
- [v0.2 Taslağı](../spec/nra-v0.2-specification-draft.tr.md): henüz yürürlüğe girmemiş değişiklikler.
- [Kamera Deneme Rehberi](webcam-trial-guide.tr.md), [demo çekirdeği](../../apps/webcam-demo/core.py) ve [kamera arayüzü](../../apps/webcam-demo/index.html): görüntü özellikleri, kullanıcı etiketleri ve demo davranışı.
- [Sistem](../../src/nra/system.py), [öğrenme](../../src/nra/learning.py), [hatırlama](../../src/nra/recall.py), [yapılandırma](../../src/nra/config.py) ve [arama eşdeğerliği sınamaları](../../tests/test_exact_equivalence.py): anlatılan işleyişin kod karşılıkları.
