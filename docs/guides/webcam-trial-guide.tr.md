# NRA'ya kamerayla bir şey öğretmek ve öğrendiğini sınamak

> **NRA'yı denemek için Göz düzeneğini (ResNet-50) kullanın: `apps/webcam-demo` klasöründe `python eye_server.py` (ya da `start.cmd` dosyasını çift tıklayın), sonra http://localhost:8766 adresini açın.** 8765 kapısındaki sekiz sayılık düzenek kayıt için tutulan eski bir deneydir; deneme için onu kullanmayın.

Bu rehber, `demo_webcam/` klasöründeki canlı deneme düzeneğini adım adım anlatır: önce nasıl öğretirsiniz, sonra öğrendiğini nasıl sınarsınız.

> Rehber, düzeneğin kodu ve sayfası okunarak yazıldı; rehberi yazan oturum düzeneği gerçek kamerayla denemedi. **Kamerayı değiştir** düğmesi 15 Kasım 2026'da eklendi ve tarayıcıda yalnızca taklit kameralarla sınandı. **Ders sırası 16 Kasım 2026'da değiştirildi:** gerçek kamerayla yapılan ilk derste yalnızca tek bir şey (bir el) gösterilmiş, öğrenci onu çok dar bir aralıkta tanımıştı. Aşağıdaki sıra sahte veriyle sınandı; gerçek kamerada sayılar farklı çıkabilir. **Sürekli bak** kutusu ile "mavi bölge büyük" uyarısı da 16 Kasım 2026'da eklendi; ikisi de yalnızca taklit kamerayla sınandı. Aynı gün sayfaya **Bellek** bölümü eklendi (öğrenilenlerin diskteki yeri, boyutu ve iki üst sınır); ayrı bir kapıda açılan kopya sunucuda sınandı. Yine aynı gün ayrı bir **gerçek göz** denemesi eklendi (hazır eğitilmiş görme modeli; sondan bir önceki bölüm); gerçek kamerayla denenmedi. Son olarak aynı gün **kendiliğinden öğrenme** kutusu ve **kavram resimleri** eklendi (dördüncü perde); ikisi de kopya sunucuda ve taklit kamerayla sınandı, gerçek kamerayla denenmedi. Bu iki ekleme aynı gün gerçek göz denemesinin sayfasına da taşındı. Kendiliğinden öğrenme gerçek kamerada çalıştı (32 gösterim, hepsi resimli); bu gösterimlerin resimleri izninizle incelendi, bulgular "Takılırsanız" ve "Deneme: gerçek göz" bölümlerinde. Bir düğmenin adı burada yazandan farklıysa sayfanın altındaki "Nasıl kullanılır ve neyi bekleme" kutusu esas alınır.

## Tek komut

Proje klasöründe (`<repo>`) şunu çalıştırın:

```bash
python demo_webcam/server.py
```

Sonra tarayıcıda `http://localhost:8765` adresini açın. Durdurmak için komut penceresinde Ctrl+C. Görüntü bilgisayarınızdan çıkmaz. Tarayıcı her gösterimi sekiz sayıya indirir ve NRA yalnızca o sayıları görür. Ayrıca, kavramları tanıyabilmeniz için her gösterimde nesnenin küçük bir resmi bu bilgisayarda saklanır (16 Kasım 2026'dan beri; ayrıntısı dördüncü perdede).

---

## Önce hikâye: karşınızdaki öğrenci kim?

Karşınızda hiçbir şey bilmeyen bir öğrenci var. Konuşamıyor, kelime bilmiyor, "kupa" ya da "limon" diye bir şeyden haberi yok. Dünyayı sekiz sayı olarak görüyor: nesnenin ne kadar kırmızı ve yeşil olduğu, parlaklığı, kadrajdaki büyüklüğü, uzunluk oranı, şeklinin doluluğu, kenar ve doku yoğunluğu, renk çeşitliliği.

Ona bir şey gösterdiğinizde kafasında şu olur:

1. **"Bunu daha önce gördüm mü?"** diye bakar. Gördüklerine benzetemezse "tanımıyorum" der ve gözlemi bir kenara, *bekleyenler* yığınına koyar.
2. Bekleyenler arasında **birbirine benzeyen altı gözlem** birikince bir tahmin yürütür: "Bunlar aynı türden bir şey olabilir." Bu tahmine *aday* denir. Aday henüz bilgi değildir. Bir koşulu daha vardır: bu altı gözlem **en az iki ayrı sahneden** gelmelidir; tek bir sahnede altı kez görmek ona yetmez.
3. Adayı **sınava sokar**: sonraki sekiz gösterimde adayın gördüklerini eskisinden daha iyi açıklayıp açıklamadığına bakar.
4. Aday sınavı geçerse **bir kavram doğar**. Artık o nesneyi gösterdiğinizde "bunu tanıyorum" der. Geçemezse aday emekli edilir ve hiçbir şey öğrenilmemiş olur.

Yani öğrenci tek gösterimde öğrenmez; **tekrar ister**. Aceleci de değildir: kararlarını her dört gösterimde bir gözden geçirir. Üç nesneyi sırayla gösterdiğinizde ilk kavram kabaca **20. gösterimde**, üçü birden **30–36. gösterimde** doğar (sahte veriyle ölçüldü). Bu, hata değil, tasarımdır: iki üç rastlantıdan kavram üretmesin diye.

**Tanımak, ayırt etmektir.** Öğrenci bir şeyi, o güne kadar gördüğü *her şeyden* ne kadar ayrıldığına bakarak tanır. Ona yalnızca tek bir şey gösterdiyseniz gördüğü her şey zaten odur; ayırt edecek bir şey kalmaz ve o şeyi ancak ortalamasına çok yakın gösterimlerde tanır. Bu yüzden ilk dersten başlayarak en az üç farklı nesne gösterilir.

Bir de sahneler var. Aynı sahnede gösterdiğiniz nesneleri "birlikte gördüm" diye not eder. Masanızdaki kupa ile kaşığı hep aynı sahnede gösterirseniz, sonra kupayı sorduğunuzda kaşığı da hatırlar.

---

## Birinci perde: sahneyi kurmak

Öğrenci yalnızca renk, büyüklük ve kaba şekil gördüğü için sahne önemlidir.

1. **Düz, tek renk bir zemin** seçin (boş bir masa, bir kâğıt, düz bir duvar). **Işık sabit** olsun; pencereden gelen değişken ışık ölçümleri oynatır.
2. Deneme için **birbirinden rengi ve biçimi belirgin farklı üç nesne** hazırlayın. Örneğin kırmızı bir kupa, sarı bir limon, mavi bir kalem. Aynı renk ve biçimdeki iki farklı nesneyi ayıramaz; ilk denemede ona bu tuzağı kurmayın. Üçünü de ilk dersten başlayarak sırayla göstereceksiniz; tek nesneyle başlamayın.
3. Sayfada **Kamerayı aç**'a basın ve tarayıcının kamera iznini verin. Açık kameranın adı görüntünün sol üst köşesinde yazar.
4. Görüntü istediğiniz kameradan gelmiyorsa **Kamerayı değiştir**'e basın. Telefon ve tablette ön ile arka kamera arasında, bilgisayarda takılı kameralar arasında (örneğin dahili kamera ile USB kamera) geçer. Yüz tanıma için konan kızılötesi kamera atlanır. Sayfa son seçtiğiniz kamerayı hatırlar ve bir dahaki açılışta onunla başlar.
5. Kadrajda hiçbir nesne yokken **Boş arka planı kaydet**'e basın. Öğrenci "boş sahne böyle görünür" bilgisini buradan alır; nesneyi, bu boş görüntüden farka bakarak bulur. Kamerayı her değiştirdiğinizde bu adımı yeniden yapın; sayfa da bunu ister.
6. Kupayı kadraja koyun. Görüntüde **maviye boyanan bölge**, öğrencinin "nesne" saydığı yerdir. Altında "Nesne görünüyor" yazmalı.
   - Mavi bölge nesneyi kaplamıyorsa ya da zemine taşıyorsa **Ayırma hassasiyeti** sürgüsünü oynatın (8766 sayfasında: **Ayarlar** → **Mavi alan**).
   - "Çok büyük bir alan değişti" yazıyorsa kamera ya da ışık kaymıştır: nesneyi çekip arka planı yeniden kaydedin.
   - Mavi bölge **yalnızca nesneyi** kaplamalı. Sayfa, boş arka plandan ayrışan en büyük tek bölgeyi "nesne" sayar; kolunuz, gölgeniz ya da kaymış bir zemin de boyanıyorsa öğrenci nesneyi değil onları ölçer. Karenin dörtte birinden fazlası maviyse sayfa uyarır: görüntünün altındaki yazı kehribar rengine döner ve *"Mavi bölge büyük (%45): yalnızca nesneyi kaplıyor mu?"* der; o hâlde gösterir ya da sorarsanız cevabın altında bir "Dikkat" notu çıkar. Uyarı engellemez; nesnenin kendisi gerçekten o kadar büyükse devam edebilirsiniz. Değilse boyanan yer nesneden fazlasıdır. **Ölçülen sayılar** kutusundaki *görüntüdeki büyüklük* 0,5 ise karenin dörtte biri boyanmıştır.
   - Nesneyi kadrajdan çekince "Nesne görünmüyor" yazmalı. Yazmıyorsa sahnede boş arka plandan ayrışan bir yer kalmıştır: arka planı yeniden kaydedin.

**Her 3 gösterimde sahneyi kendiliğinden kapat** kutusunu ilk derslerde işaretli bırakın; sahneleri sizin yerinize kapatır. Aday oluşması için gözlemlerin en az iki sahneden gelmesi gerektiğinden, sahneleri hiç kapatmazsanız kavram doğmaz.

**Bir derste tek kamera kullanın.** Renk, parlaklık ve büyüklük kameradan kameraya farklı ölçülür. Kupayı dahili kamerayla öğretip USB kamerayla sorarsanız öğrenci onu tanımayabilir ya da ikinci bir "kupa" kavramı doğurabilir. Bu bir hata değildir: öğrenci nesneyi değil, sekiz sayıyı tanır.

---

## İkinci perde: ilk ders (üç nesne, sırayla)

Üç nesneyi baştan itibaren **sırayla** öğreteceksiniz. Her **Göster ve öğret** (ya da boşluk tuşu) bir gösterimdir.

1. Kupa kadrajdayken boşluk tuşuna basın. Öğrenci büyük olasılıkla şunu der: *"Bunu tanımıyorum. Tanımadığım 1 gözlem bekliyor; benzerleri birikirse yeni bir kavram oluşturabilirim."* Bu beklenen cevaptır: henüz hiçbir şey bilmiyor.
2. Kupayı **hafifçe çevirin ya da birkaç santim kaydırın** ve yine basın; sonra bir kez daha. Her gösterimde küçük bir fark olsun; birebir aynı kareyi göstermek ona kupanın tek bir açısını öğretir. Üçüncü gösterimden sonra sahne kendiliğinden kapanır.
3. Kupayı kaldırın, **limonu** koyun ve aynı biçimde üç kez gösterin. Sonra **kalemi** üç kez gösterin.
4. Bu turu (kupa, limon, kalem; her biri üçer kez) tekrarlayın ve ekranın sağındaki üç kutuyu izleyin. Aşağıdaki sayılar sahte veriyle yapılan denemedendir; gerçek kamerada daha geç olabilir:

| Toplam gösterim | Ekranda ne görürsünüz | Anlamı |
|---|---|---|
| İlk 12 | "Tanınmayıp bekleyen" sayısı artar | Gözlemler yığında birikiyor |
| Yaklaşık 12 | **Sınanan adaylar** kutusunda "Girişte 6 benzer gözlemden bir aday sınanıyor: 0 / 8 gösterim" | Tahmin yürüttü, sınav başladı |
| Sonraki 8 | Sayaç 1 / 8, 2 / 8 … diye ilerler; yanında bir "kazanç" değeri durur | Aday her yeni gösterimde sınanıyor; o sırada hangi nesneyi gösterdiğiniz fark etmez |
| Yaklaşık 20 | **Olanlar** kutusunda "Yeni kavram doğdu: kavram 1 (… gözlemden)" | İlk nesne artık bir kavram |
| 24–36 arası | Öteki iki kavram da doğar | Üç nesne, üç kavram |
| 45'ten sonra | Üç nesnede de çoğunlukla "Bunu tanıyorum" | Tanıma oturdu |

5. Bir kavram doğduğunda hangi nesnenin kavramı olduğunu şöyle anlarsınız: nesneleri sırayla kadraja koyup **Bu ne?**'ye basın. *"Bunu tanıyorum: kavram 1."* dediği nesne o kavramdır. **Kavramlar** kutusunda o satırdaki kutuya adını yazın (örneğin **"kupa"**). Bu ad yalnızca sayfadaki bir etikettir; öğrencinin kafasında kavramların adı yoktur.
6. Adını verdiğiniz nesneyi bir kez daha gösterin. Bu kez *"Bunu tanıyorum: "kupa"."* demeli; yanında kanıt puanı ve kaç düğüme baktığı yazar.

Aday sınavı geçemeyebilir ("Bir aday sınamayı geçemedi ve emekli edildi"). Bu olursa gösterimleriniz birbirine yeterince benzememiştir: ışığı ve zemini sabitleyip aynı nesnelerle devam edin; yeni bir aday oluşur.

**Tek nesneyle başlamayın.** Sahte veriyle yapılan denemede yalnızca tek bir nesne gösterildiğinde kavram 16–20. gösterimde doğdu, ama doğduktan sonra yeni gösterimlerin en çok dörtte biri tanındı; 30. gösterimden sonra tanıma sıfıra yaklaştı ve aynı nesneden dört ayrı kavram doğdu. Üç nesne yukarıdaki sırayla gösterildiğinde üç kavram doğdu ve 54. gösterimden sonra her nesne en az %92 oranında tanındı. Rengi farklı, öğretilmemiş üç nesneye "tanımıyorum" dendi; öğretilen kupanın daha koyusu ve daha küçüğü ise çoğunlukla "kupa" sayıldı.

Gerçek kamerada da aynısı görüldü (16 Kasım 2026). Yalnızca el gösterilen 24 gösterimlik dersin sonunda o 24 gösterimin 7'si tanınıyordu. Araya bir kalem öğretildikten sonra, ele hiç dokunulmadan, aynı 24 gösterimin 19'u tanınır oldu.

---

## Üçüncü perde: birlikteliği öğretmek

Buraya kadar her sahnede tek bir nesne vardı; öğrenci hiçbir nesneyi bir başkasıyla birlikte görmedi. Şimdi **birlikteliği** öğretin. Otomatik sahne kapatma kutusunun işaretini kaldırın ve şu sırayı birkaç kez tekrarlayın:

- kupayı gösterin, kaldırın;
- limonu gösterin, kaldırın;
- **Sahneyi kapat**'a basın (8766 sayfasında: **Ayarlar** → **Sahneyi şimdi kapat**).

Kalemi bu sahnelere hiç sokmayın. Böylece öğrenci "kupa ile limon birlikte görülür, kalem ayrı" bilgisini edinir. Beş altı sahne yeterlidir. Bitince kutuyu yeniden işaretleyin.

---

## Dördüncü perde: sınav

Sınavda **Bu ne? (öğretmeden sor)** düğmesini kullanın. Bu düğme yalnızca sorar: hiçbir şey öğrenilmez, hiçbir sayaç değişmez. Böylece sınav, öğrenciyi değiştirmeden yapılır. (**Göster ve öğret** ile sınarsanız her soru aynı zamanda bir derstir ve sonucu kirletir.)

Beş soru sorun ve cevapları not edin:

| Soru | Ne yaparsınız | İyi cevap | Kötü cevap ne anlatır |
|---|---|---|---|
| 1. Tanıdığını tanıyor mu? | Kupayı, derste kullanmadığınız bir açıdan gösterip **Bu ne?** | "Bunu tanıyorum: "kupa"" | "Tanımıyorum": derste yeterince farklı açı göstermediniz |
| 2. Ayırt edebiliyor mu? | Limonu, sonra kalemi sorun | Her biri kendi adıyla | Yanlış ad: iki nesne sekiz sayıda birbirine fazla benziyor |
| 3. Bilmediğini kabul ediyor mu? | Hiç göstermediğiniz, rengi farklı bir nesne (örneğin yeşil bir elma) | "Bunu tanımıyorum" | Emin bir yanlış ad: en önemli hata türü budur; not edin |
| 4. Kararsız kalabiliyor mu? | Öğrettiklerinize benzeyen ama aynı olmayan bir nesne (örneğin turuncu bir kupa) | "Emin değilim: … olabilir, ama … de yakın" ya da "tanımıyorum" | Emin bir "kupa": renk farkını yeterince ayıramıyor |
| 5. Birlikteliği hatırlıyor mu? | **Kavramlar** kutusunda kupanın yanındaki **Ne hatırlıyorsun?** | "Birlikte gördüklerim: "limon" (… sahnede birlikte)"; kalem yok | Limon yoksa sahneleri kapatmamış olabilirsiniz |

**Düğmesiz sınav: Sürekli bak.** Kamera düğmelerinin altındaki **Sürekli bak** kutusunu işaretlerseniz öğrenci bir göz gibi kendiliğinden bakar: kadraja bir nesne girdiğinde yaklaşık bir saniye içinde, hiçbir düğmeye basmadan, ne gördüğünü görüntünün üstüne yazar. Yeşil etiket tanıdığı kavramdır (*"kupa"*), kehribar etiket *"Emin değilim: … olabilir"*, koyu etiket *"Tanımıyorum"* demektir; nesneyi çekince etiket kalkar. Bu kip **yalnızca sorar**: **Bu ne?** ile aynı işi yapar, hiçbir şey öğretmez ve hiçbir sayacı değiştirmez. Öğretmek için yine **Göster ve öğret**'e basarsınız. Sayfa bu seçimi hatırlar.

**Kendiliğinden öğrenme.** **Sürekli bak** açıkken altındaki **Tanımadığını kendiliğinden öğren** kutusunu da işaretleyebilirsiniz. O zaman öğrenci kadraja giren şeye önce sorar. Cevap "tanımıyorum" ise ve nesne duruyorsa üç gösterimini kendiliğinden kaydeder, sonra nesne kadrajdan çıkana kadar bekler. Nesne çıkınca sahne kapanır: her kadraja giriş ayrı bir sahnedir.

- **Kapalı başlar.** Kutu, sayfayı her açışınızda kapalıdır; siz açarsınız. **Sürekli bak** kapanınca o da kapanır.
- **Tanıdığını yeniden öğrenmez.** Tanıdığı ya da emin olamadığı şeye dokunmaz. Tanınan bir şeyin başka görünüşlerini öğretmek için yine **Göster ve öğret**'e basarsınız.
- **Ölçüm oturmadan öğrenmez.** Nesne kadraja girerken ya da hareket ederken bekler ("nesne durunca öğreneceğim"). Mavi bölge karenin dörtte birinden büyükken ve bekleme alanı ya da aday yuvaları doluyken de öğrenmez; nedenini görüntünün üstündeki etikete yazar.
- **Öğrendiğini gösterir.** Her gösterim görüntünün üstünde (*"Tanımıyorum: öğreniyorum (2 / 3)"*) ve **Olanlar** listesinde (*"Kendiliğinden öğrenildi (sahne 14): 47–49. gösterimler (3 gösterim)."*) yazar; resmi **Son gösterimler** şeridinde kehribar çerçeveyle durur.
- **Geri alınamaz.** Yanlış bir şeyi öğrendiyse tek yol silip baştan başlamaktır.
- **Bir kavram yine tek bakışta doğmaz.** Kendi gösterimlerinizdeki oynamayla yapılan benzetimde bir nesne, araya başka nesneler de girerek kadraja 4–7 kez girdikten sonra tanınır oldu (en az 3, en çok 13 giriş). Taklit kamerayla sayfada üç nesne 4., 4. ve 7. girişlerinde tanındı; tanındıktan sonraki dokuz girişte hiçbir şey yeniden öğrenilmedi.
- **Tek bir şeyle çalışmaz.** Benzetimde yalnızca tek bir şey tekrar tekrar gösterilince 30 girişte de tanınmadı; 90 gösterim boşuna yazıldı ve hiçbir şeyi tanımayan birkaç kavram doğdu. En az üç farklı şey gösterin.
- **Birliktelik öğrenilmez.** Her giriş ayrı bir sahne olduğu için üçüncü perdedeki birliktelik bu kipte oluşmaz; onu elle öğretin.

**Kavram resimleri.** Sayfa her gösterimde nesnenin (mavi bölgeyi saran kare parçanın) küçük bir resmini saklar. **Kavramlar** kutusunda her kavramın yanında, önce o kavramın doğduğu gösterimler olmak üzere en çok dört resim görünür; "kavram 3"ün ne olduğunu oradan anlarsınız. **Son gösterimler** şeridi son sekiz gösterimi, altlarında yazıldıkları kavramla (ya da "kavramsız") gösterir.

- Resimler de adlar gibi yalnızca sayfanın yardımıdır; NRA yine yalnızca sekiz sayıyı görür.
- Resimler bu bilgisayarda `demo_webcam/resimler/` klasöründe durur (96×96 piksel, her biri birkaç kB). En çok 400 resim tutulur; dolunca en eski ve sayfada gösterilmeyenler silinir. **Bellek** bölümü kaç resim olduğunu ve tuttuğu yeri yazar.
- Resimler yalnızca bu eklemeden sonraki gösterimler için oluşur. Daha önce doğmuş kavramlar, kendilerine yeni gösterim yazıldıkça resim kazanır.
- Sunucuyu bir kez kapatıp açana kadar resim saklanmaz ve görünmez; sayfanın gerisi (kendiliğinden öğrenme dahil) çalışır.

Bir de kalıcılık sınavı: komut penceresinde Ctrl+C ile sunucuyu durdurun, yeniden başlatın ve sayfayı yenileyin. Kavramlar ve adları yerinde durmalı; kupayı sorduğunuzda yine tanımalı.

**Kapatıp açınca ne kalır?**

- **Kalır:** kavramlar, adları, birlikte gördükleri, bekleyen gözlemler ve kavram resimleri. Öğrenci her gösterimden sonra bunları `demo_webcam/durum.pkl` dosyasına (resimleri `demo_webcam/resimler/` klasörüne) yazar; sunucu açılırken oradan okur. Sayfayı, tarayıcıyı ya da bilgisayarı kapatmak bunu silmez.
- **Kalmaz:** boş arka plan kaydı. Sayfayı her açışınızda ya da yenileyişinizde kamerayı açıp **Boş arka planı kaydet**'e yeniden basarsınız.
- **Silinir:** **Her şeyi sil ve baştan başla** dosyayı ve kavram resimlerini siler; geri alınamaz.
- **Hatırlamak, tanımayı garanti etmez.** Öğrenci nesneyi değil sekiz sayıyı hatırlar ve o sayılar ışığa, kameraya, uzaklığa bağlıdır. Akşam lamba ışığında öğrettiğiniz bir şeyi gündüz ışığında sorarsanız sayılar kayabilir ve "tanımıyorum" diyebilir. O zaman aynı nesneyi yeni ışıkta da birkaç tur gösterin.
- Düzeneğin kodu değişir de eski kayıt okunamazsa sunucu dosyayı `durum.pkl.okunamadi` adıyla kenara koyar ve boş başlar; komut penceresinde bir uyarı yazar.

Bu, 16 Kasım 2026'da kopya bir sunucuda denendi: 48 gösterimlik gerçek kayıtla (el ve kalem) açılan sunucuya üç gösterim yapıldı, bir ad değiştirildi, sunucu zorla kapatılıp yeniden açıldı. Gösterim sayısı, kavramlar, adlar ve "el" ile "kalem" sorularının cevapları aynı kaldı; açılış yaklaşık bir saniye sürdü.

**Bellek: nerede durur, ne kadar yer tutar, sınırı ne?** Sayfanın sağındaki **Bellek** bölümü bunu canlı gösterir: kaç gösterim ve kaç kavram öğrenildiği, dosyanın yeri, boyutu ve son kayıt zamanı. (Boyut ve zaman, sunucu 16 Kasım 2026'daki değişiklikten sonra bir kez kapatılıp açıldıysa görünür; öncesinde bölüm yalnızca sayıları gösterir.)

- **Nerede:** bu bilgisayarda, tek bir dosyada: `demo_webcam/durum.pkl`. İnternete hiçbir şey gitmez. Dosyada görüntü yoktur; gösterimlerin küçük resimleri ayrı durur (`demo_webcam/resimler/`, en çok 400 resim). İçinde her gösterimin sekiz sayısı, kavramların özetleri (sayıların ortalaması ve oynama payı), kavram başına en çok 64 örnek ve 20 olay, verdiğiniz adlar ve bekleyen gözlemler vardır.
- **Ne kadar yer tutar:** boş düzenek ilk gösterimde yaklaşık 90 KB'lık bir dosya açar; 48 gösterim ve iki kavram 114 KB tuttu. Sahte veriyle 20.000 gösterim 4–5 MB tuttu; o büyüklükte bir gösterimin işlenmesi tipik olarak 1–4 milisaniye, durumun kayda hazırlanması 30–80 milisaniye sürdü (en yavaş tek gösterim 0,4 saniye; diske yazma süresi ayrıca ölçülmedi). Elle gösterim yaparak diski ya da hızı zorlamanız beklenmez.
- **Sınırı:** gösterim ve kavram sayısı için sabit bir sınır yoktur; iki küçük sayaç vardır ve **Bellek** bölümü ikisini de çubukla gösterir. *Tanınmayıp bekleyen gözlem* en çok 64 olabilir. *Aynı anda sınanan aday* en çok 8 olabilir ve asıl sınır budur. Bir aday, bağlı olduğu kavram gösterildikçe sınanır; o kavramı bir daha göstermezseniz aday yuvasını bırakmaz. Sekiz yuva böyle dolunca yeni şeyler kavram olamaz.
- **Ölçüm (sahte veri, 16 Kasım 2026):** her derste üç yeni nesne öğretilip eskiler bir daha gösterilmediğinde sekiz yuva, beş denemede 30 ile 96 nesne arasında doldu (720–2.304 gösterim). O ana kadar öğrenilenlerin tanınması %99–100 kaldı: eskiler unutulmadı, yalnızca yenisi öğrenilemedi. Sahte nesnelerin sayıları gerçek kameradakinden çok daha az oynar; aynı ölçümde oynama üç katına çıkarılınca üç nesneden sekiz kavram doğdu ve tanıma %5–40'a düştü. Yani pratikte sınırı bellek değil, sekiz sayılık göz belirler.

Sınavı tekrarlanabilir kılmak isterseniz her soruyu **üçer kez** sorun ve "3'te kaç doğru" diye yazın; tek cevap rastlantı olabilir.

---

## Cevapların sözlüğü

| Öğrenci ne der | Ne demek |
|---|---|
| "Bunu tanımıyorum. Tanımadığım N gözlem bekliyor…" | Hiçbir kavrama yeterince benzemiyor. Dersin başında normaldir. |
| "Emin değilim: A olabilir, ama B de yakın." | İki kavram arasında kaldı. Bu karşılaşmayı ikisinden birine yazmaz; yanlış öğrenmemek için bekler. |
| "Bunu tanıyorum: A." | Tek ve açık bir eşleşme var. |
| "Bunu tanıyorum: kavram 3." | Adını vermediğiniz bir kavramı tanıdı; ona da ad verebilirsiniz. |
| "…Bu, "el" kavramının bir alt türü." | Tanıdığı adsız kavram, adını verdiğiniz bir kavramın altında duruyor. Bir kavram çok gösterilince alt türlere bölünebilir; **Kavramlar** kutusunda o satırda "üstü: …" yazar. |
| "…Daha özel olarak B olabilir." | A'nın alt türü olan bir B kavramı da var; genel olanı söylüyor, özeli öneriyor. |
| "Yeni kavram doğdu" | Bir aday sınavı geçti. |
| "Bir aday sınamayı geçemedi ve emekli edildi" | Tahmin tutmadı; hiçbir şey öğrenilmedi. |
| "İki kavram birleştirildi" | Aynı şeyin iki ayrı kavram olduğuna karar verip birleştirdi. |
| Görüntünün altında "Mavi bölge büyük (%45): yalnızca nesneyi kaplıyor mu?" | Boyanan bölge karenin dörtte birinden büyük. Nesne o kadar büyük değilse öğrenci nesneden fazlasını ölçüyor; nesneyi çekip boş arka planı yeniden kaydedin. |
| Cevabın altında "Dikkat: bu bakışta mavi bölge karenin %45 kadarını kaplıyordu…" | Aynı uyarının, yaptığınız son gösterim ya da soru için olanı. Gösterim yine de kaydedilmiştir. |
| Görüntünün üstünde bir etiket (yalnızca **Sürekli bak** açıkken) | Öğrencinin o an, düğmesiz verdiği cevap: yeşil tanıdı, kehribar emin değil, koyu tanımıyor. |
| Etikette "Tanımıyorum: öğreniyorum (2 / 3)" (mavi) | Kendiliğinden öğrenme açık ve bu bakış az önce belleğe yazıldı; bu girişte üç gösterimin ikincisi. |
| Etikette "Tanımıyorum (3 gösterim öğrenildi; nesneyi çekip yeniden göster)" | Bu girişin payı doldu. Nesneyi kadrajdan çıkarın; sahne kapanır. Yeniden girince ya tanır ya üç gösterim daha öğrenir. |
| Etikette "Tanımıyorum (nesne durunca öğreneceğim)" | Nesne hareket ediyor ya da ölçüm oynuyor; durunca öğrenir. |
| Etikette "Tanımıyorum (mavi bölge büyük: öğrenmiyorum)" | Boyanan bölge karenin dörtte birinden büyük; kendiliğinden öğrenme bu hâlde yazmaz. |
| Etikette "Tanımıyorum (aday yuvaları dolu: öğrenmiyorum)" ya da "(bekleme alanı dolu: …)" | Bellekteki iki sayaçtan biri dolu; kendiliğinden öğrenme durdu. "Takılırsanız" bölümüne bakın. |
| **Olanlar** listesinde "Kendiliğinden öğrenildi (sahne 14): 47–49. gösterimler (3 gösterim)." | O sahnede düğmeye basılmadan öğrenilen gösterimler. Resimleri **Son gösterimler** şeridindedir. |
| **Sınanan adaylar** kutusunda "…kazancı artıya geçmezse "el" 67 kez daha gösterilince düşer." | Aday sekiz gösterimlik sınavı bitirdi ama geçemedi. Bağlı olduğu kavram o kadar kez daha gösterilene kadar yuvasını tutar; "Girişte" yazan adaylar için her gösterim sayılır. |
| **Bellek** bölümünde "8 / 8" ve "Aday yuvaları dolu…" | Aynı anda sınanabilecek sekiz adayın hepsi dolu; yer açılana kadar yeni şeyler kavram olamaz. "Takılırsanız" bölümüne bakın. |

---

## Takılırsanız

- **"Nesneyi göremedim."** Nesne kadrajda mı? Arka planı kaydettikten sonra kamera ya da ışık değiştiyse arka planı yeniden kaydedin.
- **Otuz gösterimden sonra hâlâ kavram yok.** Gösterimler birbirine benzemiyor olabilir (ışık oynuyor, mavi bölge her seferinde başka bir şeyi kaplıyor). **Ölçülen sayılar** kutusuna bakın: aynı nesnede sayılar gösterimden gösterime çok oynuyorsa sorun ölçümdedir, öğrencide değil.
- **Kavram doğmuyor ve farklı nesnelerin sayıları birbirine çok yakın.** Mavi bölge nesneden fazlasını kaplıyorsa ya da gösterilen şeyler kadrajın büyük bölümünü dolduruyorsa öğrenci her seferinde aşağı yukarı aynı şeyi ölçer ve nesneleri ayıramaz. Gerçek kamerayla yapılan 26 gösterimlik bir derste (16 Kasım 2026) mavi bölge her gösterimde karenin %29–60'ını kapladı, renk sayıları bütün gösterimlerde neredeyse aynı çıktı ve kavram doğmadı. Bir gece önceki derste el karenin yaklaşık beşte birini, kalem on beşte birini kaplıyordu ve ikisi de kavram oldu. Üç şeye bakın: nesne yokken "Nesne görünmüyor" yazmalı; nesne varken mavi yalnızca nesneyi kaplamalı; iki farklı nesnenin **Ölçülen sayılar**ı en az bir iki satırda belirgin ayrışmalı (o gece el ile kalemde kırmızı payı 0,65'e karşı 0,79, uzunluk oranı 0,9'a karşı 2,1 idi). Ölçümü düzelttikten sonra aynı derse devam edebilirsiniz; eski gösterimlerden birkaç adsız kavram doğabilir, onlara ad vermeyin. Temiz bir liste isterseniz baştan başlayın.
- **Tek nesneden iki üç kavram doğdu.** Nesneyi çok farklı uzaklık ve açılardan gösterdiniz ya da uzun süre yalnızca onu gösterdiniz; öğrenci bunları ayrı şeyler sandı. Yanlış değildir, ama ilk denemede uzaklığı sabit tutun ve nesneleri sırayla gösterin.
- **Yalnızca tek bir şey gösterdim (örneğin elimi); çok dar tanıyor ya da hiç tanımıyor.** Öğrenci bir şeyi, gördüğü öteki şeylerden ayırt ederek tanır; başka hiçbir şey görmediyse ayırt edecek bir şey yoktur. Öğrendiklerini silmeniz gerekmez: **Sahneyi kapat**'a basın, otomatik sahne kapatma kutusunu işaretleyin ve rengi ile biçimi belirgin farklı üç nesneyi üçer kez, birkaç tur gösterin. Sonra ilk şeyi yeniden sorun. Yalnızca o tek şeyi göstermeyi sürdürmeyin; aynı şeyden birkaç ayrı kavram doğar ve tanıma daha da düşer.
- **Bir şeyi öğrettim; benzeri tanınmıyor (örneğin eşimin eli tanınıyor, benimki tanınmıyor).** Öğrenci "el"i değil, sekiz sayıyı tanır; parmakları ya da biçimi ayrıca görmez. İki el ten rengi, büyüklük ya da duruşta ayrışıyorsa ikincisi onun için başka bir şeydir. **Ölçülen sayılar** kutusunda iki gösterimin sayılarını karşılaştırın; en çok ayrışan satır nedeni gösterir. İkincisini de **Göster ve öğret** ile gösterirseniz ya ilk kavram genişler ya da ikinci bir kavram doğar; ikinciye de aynı adı verebilirsiniz. **Bu ne?** ile sormak öğretmez.
- **Bellek bölümünde "Aday yuvaları dolu" yazıyor; yeni şeyler kavram olmuyor.** Aynı anda en çok sekiz aday sınanabilir. **Sınanan adaylar** kutusu her adayın hangi kavramın altında durduğunu ve o kavram kaç kez daha gösterilince düşeceğini yazar. O kavramları yeniden gösterin; aday ya kavram olur ya düşer ve yuva açılır. Bir adayın düşmesi için, aday oluştuktan sonra bağlı olduğu kavramın 80 kez gösterilmesi gerekebilir; sekiz aday için bu uzun sürer, kısa yol baştan başlamaktır. Bu, düzeneğin değil NRA v0.1 kurallarının bir özelliğidir: adayın sınama süresi, bağlı olduğu kavramın gösterimleriyle sayılır. Öğrendikleriniz bu durumda silinmez ve tanınmaya devam eder.
- **Kendiliğinden öğrenme açık, ama hiçbir şey öğrenmiyor.** Etiketin parantez içindeki yazısına bakın. "Nesne durunca öğreneceğim" yazısı hiç kalkmıyorsa ölçüm oturmuyor demektir: nesneyi sabit tutun, ışığı sabitleyin ve mavi bölgenin kıpırdamadığına bakın. Etiket yeşilse nesneyi zaten tanıyordur; kehribarsa ("Emin değilim") öğrenmez, **Göster ve öğret**'e basın. Bu kip gerçek kamerada çalıştı (16 Kasım 2026: bir kalem 12 girişte 32 kez kendiliğinden öğrenildi); oturma eşikleri ise taklit kamerayla ayarlandı ve gerçek kamerada ayrıca ölçülmedi.
- **Kendiliğinden öğrenme sürekli öğreniyor, ama hiç tanımıyor.** Büyük olasılıkla yalnızca tek bir şey gösteriyorsunuz. Araya en az iki farklı şey daha sokun. Bekleme alanı dolunca kip kendiliğinden durur.
- **Bir nesnenin iki kavramı oldu.** Kavramların resimlerine bakın; aynı nesneyse ikisine aynı adı verin. Kendiliğinden kipte bu daha sık olur, çünkü bir girişteki üç gösterim birbirine çok benzer. Gerçek bir örnek (16 Kasım 2026, 32 gösterim, resimlere izninizle bakıldı): hepsi aynı lacivert kalemdi, ama "Kalem" ve "kalem 2" diye iki kavram doğdu. İkisini ayıran sayı *kenar ve doku yoğunluğu* idi ("Kalem" üyelerinde 0,07–0,12, "kalem 2" üyelerinde yaklaşık 0,15–0,31): "kalem 2" resimlerinin hepsinde kalemin üstündeki parlak çizgi ya da yazı görünüyor (birinde hareket bulanıklığı var), "Kalem" resimlerinin çoğunda kalem düz koyu. Parmaklarınızın da göründüğü beş gösterimde (büyük olasılıkla mavi bölgeye onlar da girdi: *şeklin doluluğu* 0,34–0,47'ye düştü, kalem tek başınayken 0,84–0,97) sayılar iki kavramdan da çok uzağa düştü (üyeler kavramın ortasından 0,4–1,6 uzakta, bu gösterimler 3,3–4,7 uzakta). Sonuçta 32 gösterimin 12'si tanınıyor. İnce, parlak ve elde tutulan bir nesne bu göz için zordur: elinizi mavi bölgenin dışında tutun, araya başka nesneler koyun.
- **Kavramların yanında resim yok.** Resimler, sunucu bu eklemeden sonra bir kez kapatılıp açıldıysa saklanır. Daha önce doğmuş kavramlar resmi, kendilerine yeni gösterim yazıldıkça kazanır.
- **"Kamerayı değiştir" basılamıyor.** Tarayıcı tek bir kamera görüyor. İkinci kamerayı takın; düğme kendiliğinden açılır.
- **"Öteki kamera açılamadı; önceki kamerayla devam ediliyor."** Öteki kamerayı başka bir program (örneğin bir görüntülü görüşme uygulaması) kullanıyor olabilir. O programı kapatıp yeniden deneyin.
- **"Kameranın bağlantısı kesildi."** Açık olan kamera çıkarılmış ya da izni geri alınmıştır. **Kamerayı aç**'a yeniden basın ve arka planı yeniden kaydedin.
- **"Sunucuya ulaşılamadı."** Komut penceresinde `python demo_webcam/server.py` hâlâ çalışıyor mu?
- **Baştan başlamak.** Sayfanın altındaki **Her şeyi sil ve baştan başla** düğmesi bütün öğrenilenleri siler.

---

## Telefonun kamerasıyla denemek

Sunucu yalnızca çalıştığı bilgisayardan açılır; telefonun tarayıcısına bilgisayarın ağ adresini yazmak işe yaramaz. Android telefonda USB kablosuyla şu yol kullanılabilir. **Bu yol denenmedi;** çalışmazsa bilgisayardaki iki kamerayla devam edin.

1. Telefonda USB hata ayıklamayı açın ve telefonu kabloyla bilgisayara bağlayın.
2. Bilgisayarda sunucu çalışırken şunu çalıştırın:

   ```bash
   adb reverse tcp:8765 tcp:8765
   ```

3. Telefondaki Chrome'da `http://localhost:8765` adresini açın. **Kamerayı değiştir** ön ve arka kamera arasında geçer.

Bu yolda da görüntü telefondan çıkmaz; kablodan yalnızca sekiz sayı geçer. iPhone için benzer bir yol yoktur: sunucunun ağa güvenli bağlantıyla (HTTPS) açılması gerekir ve düzenek bunu yapmaz.

---

## Baştan bilmeniz gereken sınırlar

- **Düzeltemezsiniz.** "Yanlış" diyebileceğiniz bir düğme yok; v0.1 dışarıdan geri bildirim almaz. Yanlış öğrendiyse tek yol silip baştan öğretmektir.
- **Gerçek nesne tanıma değildir.** Sekiz sayı renk, büyüklük ve kaba şekli anlatır. Aynı renk ve biçimdeki iki farklı nesne onun için aynıdır.
- **Tek bir şeyle çalışmaz.** Tanımak, gördüğü her şeyden ayırt etmektir. Yalnızca tek bir şey gösterilen öğrenci onu ancak çok dar bir aralıkta tanır; en az üç farklı nesne gerekir.
- **Aynı adı taşıyan iki şeyi kendiliğinden birleştirmez.** "Bu da el" diyemezsiniz. Sekiz sayıda ayrışan iki el iki ayrı kavram olur; ikisine aynı adı vermek size kalır.
- **Kendiliğinden öğrenme geri alınamaz ve seçici değildir.** Açıkken kadraja giren, tanınmayan ve duran her şeyi yazar: elinizi, kolunuzu, masadaki başka bir nesneyi. Neyin yazıldığını **Son gösterimler** şeridinden denetleyin.
- **Kavram resimleri diske yazılır.** Nesnenin kırpılmış küçük resmidir; kadrajda yüzünüz ya da başka bir şey mavi bölgeye girdiyse o da resimde olur. Resimler bu bilgisayardan çıkmaz; silmek için **Her şeyi sil ve baştan başla** ya da `demo_webcam/resimler/` klasörü.
- **Aynı anda en çok sekiz aday sınanır.** Öğretip bir daha göstermediğiniz kavramların altındaki adaylar yuvalarını bırakmaz; sekiz yuva dolunca yeni şeyler kavram olamaz. Sayfadaki **Bellek** bölümü yuvaları gösterir; ölçümler dördüncü perdenin sonundadır.
- **Ayarlar deneme içindir.** Canlı denemede bir kavram onlarca gösterim yerine birkaç gösterimle doğabilsin diye parametreler küçültülmüştür (örneğin aday için 6, sınav için 8 gösterim; şartnamenin dondurulmuş değerleri 10 ve 30). Burada gördüğünüz davranış, rapordaki deney sonuçlarıyla birebir karşılaştırılamaz.
- **Beklenti.** Düzeneği kuran oturum, sahte veriyle yaptığı denemede bu ayarlarla dört nesneden dört kavram doğduğunu ve tanımanın %99 olduğunu not etmiş. Gerçek kamerada ışık ve açı oynadığı için sonuç daha düşük çıkabilir. Bu rehberdeki ders sırası 16 Kasım 2026'da ayrıca sahte veriyle sınandı; sayılar ikinci perdenin sonundadır.

---

## Deneme: gerçek göz (ayrı düzenek)

> 16 Kasım 2026'da eklendi. Paketlerle gelen örnek görüntülerle ve taklit kamerayla sınandı; rehberi yazan oturum **gerçek kamerayla denemedi**. Gerçek kameradan ilk gösterimler sizden geldi (bölümün sonundaki iki bulgu). Tablodaki sayılar örnek görüntülerden gelir; elleriniz için ölçüm sizin denemenizle yapılacak.

Sekiz sayılık göz yalnızca rengi, büyüklüğü ve kaba biçimi görür. Bu denemede gözün yerine hazır eğitilmiş bir görme modeli (ResNet-50) konur: model nesnenin kırpılmış görüntüsünü 2048 sayıya çevirir, düzenek onu 64 sayıya indirir ve NRA o sayılarla öğrenir. NRA'nın kendisi aynıdır. Görmeyi NRA öğrenmez: model görür, NRA onun verdiği sayıların üstünde kavram kurar.

**Çalıştırmak.** Sekiz sayılık düzenek açık kalabilir; ikisi ayrı çalışır.

```bash
python demo_webcam/eye_server.py
```

Açılması beş saniye kadar sürer (model yüklenir). Sonra tarayıcıda `http://localhost:8766` adresini açın. Kullanım aynıdır: kamera, boş arka plan, **Göster ve öğret**, **Bu ne?**, **Sürekli bak**. Farklar:

- **Belleği ayrıdır:** `demo_webcam/goz_durum.pkl`. Sekiz sayılık düzenekte öğrettikleriniz burada yoktur; buradakiler de orada yoktur.
- **Göz kırpılmış bir parçaya bakar.** Sayfa mavi bölgeyi saran kare bir parça kırpar. **Gözün baktığı parça ve 64 sayısı** kutusu o parçayı gösterir; nesne parçanın içinde ve ortasında olmalıdır.
- **Görüntü bilgisayardan çıkmaz.** Sayfa parçayı bu bilgisayardaki programa yollar; modele giden parça diske yazılmaz. Ölçüm için her gösterimin ve sorunun 2048 ham sayısı `demo_webcam/goz_ornekler.f32` dosyasına yazılır; bu bir görüntü değildir. Kavram resimleri (aşağıda) ayrı bir klasöre yazılır. **Her şeyi sil ve baştan başla** hepsini siler. **Sürekli bak** kipinde yalnızca bakıp geçilen kareler yazılmaz.
- **Aynı anda 64 aday sınanabilir** (sekiz sayılık düzenekte 8).
- **Kendiliğinden öğrenme ve kavram resimleri bu denemede de var** (16 Kasım 2026'da taşındı; dördüncü perdede anlatıldığı gibi çalışır). Resimler `demo_webcam/goz_resimler/` klasöründe durur. Resimlerin saklanması için deneme sunucusunu bir kez kapatıp açmanız gerekir; kendiliğinden öğrenme öncesinde de çalışır.
- **Kendiliğinden öğrenme burada yavaştır.** Aşağıdaki "Gerçek gösterimlerden ilk bulgu"ya bakın: benzetimde bir nesne 10–15 girişte tanınır oldu (sekiz sayılık düzenekte 4–7).

**Nasıl öğretmeli.** Kural aynıdır: farklı üç şeyi, her birini bir sahnede üçer kez, dönüşümlü gösterin. Ek olarak bir şeyi her gösterişinizde biraz **farklı** gösterin (başka duruş, açı, uzaklık). Öğrenci, gördüğü çeşitlilik kadar geniş tanır.

**"Başka bir el" denemesi** (asıl ölçmek istediğimiz):

1. Eşinizin elini, bir kalemi ve bir kupayı bu düzenle öğretin; eli her gösterimde başka bir duruşta gösterin. Doğan kavramlara ad verin.
2. Kendi elinizi **Bu ne?** ile beş kez sorun, her seferinde başka bir duruşta. Cevapları not edin.
3. Sonra kendi elinizi de üçer kez, iki üç tur öğretin ve yeniden sorun.

Bu adımlardan sonra haber verirseniz, kayıttaki sayılardan iki elin birbirine ne kadar yakın düştüğünü ölçerim.

**Örnek görüntülerle ölçüm.** 47 yerel örnek nesneden (fotoğraflar, dokular ve 24 ayrı madeni para) 2.632 gösterim üretildi; iki göz aynı gösterimlerle, aynı derste (18 nesne, 432 gösterim, üç tekrar) ölçüldü. İkisi de 64 aday yuvasıyla çalıştırıldı.

| | Sekiz sayılık göz | Gerçek göz |
|---|---|---|
| Öğretilenlerin yeni gösterimleri: doğru | %84–89 | %98–99 |
| Öğretilenlerin yeni gösterimleri: başka nesneyle karıştırma | %3–6 | %0 |
| Çeşitli öğretince, çok oynatılmış gösterimler: doğru / karıştırma | %56–63 / %16–21 | %79–87 / %2–8 |
| 18 nesne için doğan kavram sayısı | 32–34 | 22–26 |
| Hiç öğretilmeyen nesneye "tanımıyorum" | %59–81 | %78 |

- **Aynı türün başka örneği (madeni paralar).** Tür tek örnekle öğretilince görülmemiş örnekler gerçek gözle %8–53, dört örnekle %75–94, sekiz örnekle %92–98 oranında tanındı. Sekiz sayılık gözle tek örnekte %19–86, dört örnekte %84–95. Yani bu sınamada iki göz yakın; farkı örnek sayısı yaptı. Tek bir elden "el" kavramı çıkmaz; birkaç farklı el ya da duruş gerekir.
- **Tek örnekten çok farklı bir örneğe geçmedi.** Bir kişinin portresiyle öğretilince başka bir kişinin portresi iki gözle de hiç tanınmadı.
- **Benzerini benzetti.** Çim dokusu öğretilince gerçek göz, öğretilmemiş çakıl dokusunu 8 sorunun 7'sinde çim diye tanıdı. Tabloda "tanımıyorum" oranının %78'de kalması bundandır.
- **Sıkı öğretince dar tanıdı.** Yalnızca az oynatılmış gösterimlerle öğretilince çok oynatılmış gösterimlerin gerçek gözle %27'si tanındı (sekiz sayılık gözle %42–49, ama %9–16 karıştırarak).
- **Aday yuvaları.** Sekiz yuvayla iki göz de altıncı dersin nesnelerini üç koşunun ikisinde hiç öğrenemedi; gerçek gözle yuvalar yaklaşık 200 gösterimde doldu. Deneme bu yüzden 64 yuvayla çalışır.
- **Hız.** Bir bakışın hesabı bu bilgisayarda yaklaşık 30 milisaniye.

**Gerçek gösterimlerden ilk bulgu** (16 Kasım 2026; bu denemedeki ilk 24 gösteriminiz, sekiz sahne; kayıttaki sayıların kopyasından, görüntüler görülmeden):

- **Aynı şeyin art arda iki gösterimi beklenenden çok oynuyor.** Aynı sahnedeki art arda iki gösterimin benzerliği (kosinüs, 2048 sayıda) ortanca 0,91; örnek görüntülerde aynı nesnenin az oynatılmış gösterimleri 0,95 idi.
- **Sahneler iki öbeğe ayrılıyor** (ilk dört sahne ve son dört sahne). Öbek içinde sahneler arası benzerlik 0,90–0,97, öbekler arasında 0,81–0,89. Örnek görüntülerde farklı nesneler arası benzerlik 0,64 idi.
- **Düzeltme (aynı gün, resimlere bakıldıktan sonra).** Bu maddenin ilk yazımında iki öbeğin iki ayrı şey olduğunu varsaymış ve "göz iki şeyinizi ayırmıyor" demiştim. Bu hükmü geri alıyorum. Aşağıdaki incelemede aynı kalemin farklı girişleri arasındaki benzerlik de 0,82 çıktı ve bu denemenin bakışları kalem resimlerine (0,71; en benzeyeni 0,79), boş duvara (0,52) ya da başka şeylere (0,56) olduğundan belirgin daha çok benziyor. Yani iki öbek büyük olasılıkla **aynı kalemin** iki ayrı duruş ya da uzaklık öbeğidir. Bu denemenin resimleri saklanmadığı için kesin söyleyemem.
- **Sonuç:** 24 gösterimden bir kavram doğdu ("kalem", yedi gösterim); üyelerinden biri öteki öbekten. 14 gösterim hâlâ bekliyor.
- **Zemin yorumu ölçüldü; ilk hâliyle yanlıştı.** "Göz nesneden çok zemine bakıyor" demiştim. Ölçüm aşağıda: kalem parçanın yalnızca %5,5'ini kaplıyor, ama göz kalemi görüyor. Zemini maskelemek yine de yararlı çıktı; ayrıntı aşağıda.
- **Kendiliğinden öğrenmeye etkisi (benzetim; girişler arası oynama bu 24 gösterimden, aynı girişteki oynama varsayım):** bir nesne, araya başka nesneler de girerek kadraja 10–15 kez girdikten sonra tanınır oldu (en az 5, en çok 25 giriş; nesnelerin bir bölümü 20 girişte de tanınmadı). Tanınır olduktan sonra da girişlerin yaklaşık yarısında yeniden "tanımıyorum" denip üç gösterim daha öğrenildi.

**Resimlerden inceleme** (16 Kasım 2026; sekiz sayılık düzenekte saklanan ilk 32 gösteriminizin resimleri, izninizle bakıldı; resimlerin kopyaları iş bitince silindi):

- **Ne vardı.** 32 resmin hepsi aynı lacivert kalem, açık renkli düz bir duvarın önünde, türlü açılarda. On kadar resimde parmaklarınız da görünüyor. "Kalem" ve "kalem 2" aynı kalemdir.
- **Kalem parçanın %5,5'i.** Gözün baktığı kare parçada kalem ortanca %5,5 yer kaplıyor (en az %4,3, en çok %9,2); geri kalanın neredeyse hepsi duvar. Kalem gibi ince uzun nesnede bu kaçınılmaz: kare, kalemin boyuna göre kesilir.
- **Göz yine de kalemi görüyor.** Aynı resimler gerçek gözden geçirildi (aşağıdaki kısıtla). Kalem resimden silinip yerine duvar konunca gözün sayıları belirgin değişti (benzerlik 0,65). Yani "göz zemine bakıyor" doğru değil.
- **Ama duruş, kalemin kim olduğundan çok oynatıyor.** Aynı kalemin farklı girişleri arasındaki benzerlik 0,82 (aynı girişte art arda 0,90). Aynı resimde kalem başka renge boyanınca (kırmızı, yeşil, siyah; "başka bir kalem, aynı duruş") benzerlik 0,91–0,94 kaldı. Yani göz için başka duruştaki aynı kalem, aynı duruştaki başka kalemden daha "farklı". Kalemin açısı tek başına bunun bir bölümünü açıklıyor (açı farkı 15 dereceden azken 0,86, 45 dereceden çokken 0,80).
- **Zemini maskelemek yardım etti (bu sınamada).** Zemin düz bir renkle kapatılınca başka renkli kalemin benzerliği 0,85–0,90'a indi, aynı kalemin girişler arası benzerliği 0,84 oldu. Dört kalemi (mavi ve boyanmış üç kalem) en yakın komşuyla ayırma: maskesiz %89, maskeli %98 (NRA'ya giden 64 sayıda; şans %25). NRA ile uçtan uca (dört kalem, sekiz giriş iki tur öğretildi, görülmemiş duruşlar soruldu; sekiz tohum): doğru %26 → %43 (gri dolgu) ya da %39 (bej dolgu), başka kalemle karıştırma %21 → %10 ya da %12. Mavi kalemin görülmemiş duruşları maskesiz gözle %10 doğru, %40 başka kalem sanıldı; gri maskeyle %51 doğru, %15 yanlış.
- **Tek şey göstermenin bedeli.** Aynı düzen yalnızca mavi kalemle yapılınca, ikinci turda aynı resimlerin %38–41'i tanındı; dört kalemle %68–81'i. Yalnızca 32 bakış tek kalemle verildiğinde gerçek göz 20 üyeli tek bir kavram kurdu, ama aynı resimler yeniden sorulunca 32'den 1'ini tanıdı (sekiz sayılık göz iki kavram kurdu ve 12'sini tanıdı).
- **Kısıtlar.** (1) Göz burada 224'lük asıl parçaya değil, saklanan 96'lık küçük resmin büyütülmüşüne baktı; örnek görüntülerde bu fark tek başına benzerliği 0,84'e indiriyor. Yine de bu ölçümün sayıları (art arda 0,90; girişler arası 0,82; 64 sayıda sapma 0,74) deneme kaydındaki gerçek bakışlarla (0,89–0,91; 0,82; 0,74) örtüşüyor. (2) Gerçek tek nesne var: kalem. Öteki üç kalemi ben boyadım; duruş, ışık ve zemin birebir aynı olduğu için karıştırma gerçekte daha az, maskelemenin kazancı da daha küçük çıkabilir. (3) Maske, resimde renkten çıkarıldı; sayfanın mavi bölgesi değil. **Gerçek ikinci bir nesneyle doğrulanmadı ve maskeleme düzeneğe eklenmedi.**

**İki ders arası ölçüm: aynı kalem, 75 dakika arayla** (16 Kasım 2026 akşamı; "ölç" sözünüzle o dersin 28 resmine bakıldı, kopyalar iş bitince silindi):

- **Ne geldi.** Ders gerçek göz sayfasında değil, sekiz sayılık sayfada (kapı 8765) yapılmış; o sayfa sıfırlanmış, deneme sunucusu yeniden başlatılmamış. Saklanan 28 resimde (10 giriş, 3,5 dakika) görebildiğim kadarıyla yalnızca aynı lacivert kalem var; ikinci bir kalem, kupa ya da kutu yok. Yedi resimde eliniz belirgin, ikisinde kalem yumruğunuzun içinde. Bu yüzden **gerçek ikinci nesneyle ölçüm yine yapılamadı**; maskesiz tarafı gerçek bakışlarla doğrulamak da mümkün olmadı (bu derste gerçek gözün kaydı yok).
- **Ölçülebilen: bir derste öğrenilen kalem ötekinde tanınıyor mu?** İlk dersin 32 bakışı ile bu dersin 28 bakışı karşılaştırıldı.
  - *Sekiz sayılık göz (iki tarafı da gerçek):* ilk dersin belleği yeni 28 bakışın 4'ünü tanıdı; yeni dersin belleği eski 32 bakışın 2'sini.
  - *Gerçek göz (küçük resimlerden; bellekte kalemin yanında boyadığım üç kalem de var):* ilk ders öğretilip yeni dersin bakışları sorulunca mavi kalem maskesiz gözle %18–20, maskeli gözle %42–48 oranında doğru tanındı. Ters yönde (yeni ders öğretilip eski sorulunca) %8–13'e karşı %33–41. Başka kalem sanma oranı iki gözde yakın (%5–15'e karşı %8–12). Sekiz tohum; bir ve iki tur öğretim.
  - *En yakın örneğe bakarak:* ilk dersin örnekleriyle yeni bakışlarda doğru kalemi bulma maskesiz %94–95, maskeli %95–99; ters yönde %87–88'e karşı %98.
  - *El.* Kalem yumruğun içindeyken ya da el belirginken (7 resim) iki göz de kalemi neredeyse hiç tanımadı (56 sorudan 1–2 doğru). El belirgin değilken maskesiz %24, maskeli %63.
- **Tekrar.** İlk incelemedeki sayılar bu derste de çıktı: aynı girişte benzerlik 0,92, farklı girişte 0,84; iki ders arasında 0,83 (yani bu duvar ve ışıkta dersten derse ek bir kayıp yok); kalem başka renge boyanınca maskesiz 0,90–0,93, maskeli 0,85–0,89.
- **Kısıtlar aynı.** Göz küçük resme baktı; öteki kalemler boyama; maske resimden çıkarıldı. Mavi kalemin "doğru tanındı" sayıları ise iki tarafı da gerçek resim olan sayılardır.

**Sıradaki ölçüm: gerçek nesnelerle** (16 Kasım 2026'da "Önce ölçelim" dediniz; ilk denemede yalnızca kalem geldi, yukarıdaki maddeye bakın). En kolay yol: açık olan sayfada, yani sekiz sayılık sayfada da yapabilirsiniz; resimler orada da saklanır, sunucuyu yeniden başlatmanız ve silmeniz gerekmez. Kalemden başka iki şeyi dörder beşer kez kadraja sokup çıkarın ve **nesneyi kameradan uzak tutun**: mavi bölge karenin dörtte birini geçerse kendiliğinden öğrenme o bakışı almaz ve resim saklanmaz. Gerçek göz sayfasında yapmak isterseniz adımlar şunlar:

1. Deneme sunucusunu bir kez kapatıp açın (komut penceresinde `Ctrl+C`, sonra `python demo_webcam/eye_server.py`) ve `http://localhost:8766` sayfasını yenileyin. Resimler ancak bundan sonra saklanır.
2. Sayfanın altındaki **Her şeyi sil ve baştan başla** düğmesine basın. Bu yalnızca denemenin eski 24 gösterimini ve "kalem" kavramını siler; sekiz sayılık düzeneğin belleği (8765) etkilenmez. Neden: bekleme alanı 64 gösterim alır ve 14'ü dolu; dolunca kendiliğinden öğrenme durur ve ders yarıda kalır. Eski 24 gösterimin sayıları incelendi ve bir kopyası saklandı. Silmek istemezseniz beş yerine üç tur yapın.
3. Kamerayı açın, boş duvarla arka planı kaydedin, **Sürekli bak** ve **Tanımadığını kendiliğinden öğren** kutularını işaretleyin.
4. Dört şey hazırlayın: aynı lacivert kalem, **ikinci bir kalem** (başka renkte ya da biçimde) ve birbirinden farklı iki şey (örneğin bir kupa ve bir kutu).
5. Sırayla gösterin: birini kadraja sokun, üç dört saniye tutun, çıkarın; sonra sıradakini. Dördü bitince başa dönün. **Beş tur** yapın ve her turda nesneyi başka bir duruşta tutun. Parmaklarınız elden geldiğince mavi bölgenin dışında kalsın. Ders boyunca çoğunlukla "Tanımıyorum" yazması beklenir; bu ölçüm için sorun değildir.
6. Bitince bu oturuma **ölç** yazın.

"Ölç" demeniz, bu derste saklanan yeni resimlere bakılmasına da izin sayılır: hangi resmin hangi nesne olduğu ancak böyle anlaşılır. Ölçülecek olan: aynı nesnenin farklı duruşları birbirine, başka nesnelere olduğundan ne kadar yakın; zemin maskelenince bu fark açılıyor mu; NRA görülmemiş duruşları maskeli ve maskesiz gözle ne oranda doğru tanıyor. Maskesiz taraf, kayıttaki gerçek bakışlarla (224'lük parçalar) doğrulanacak; maskeli taraf saklanan küçük resimlerden hesaplanacak.

**Hız.** Bu bilgisayar başka ağır bir hesapla meşgulken gözün bir bakışı 0,03 saniye yerine 6–11 saniye sürdü (16 Kasım 2026, 15:50 sularında ölçüldü). O sırada **Sürekli bak** ve kendiliğinden öğrenme çok ağır kalır.

**Bilinmeyenler.** Gerçek kamerada ışığın, gölgenin ve arka planın modele etkisi; iki farklı elin birbirine ne kadar yakın düştüğü; 64 sayının ölçeğinin gerçek veride uygun olup olmadığı. Ölçek örnek görüntülerle ayarlandı (`eye_calibration_v1.npz`).

**Dosyalar.** `eye_server.py` (sunucu), `eye.html` (sayfa), `eye.py` (göz), `eye_core.py` (bellek), `eye_calibration_v1.npz` (gözün ayarı), `eye_model/resnet50-0676ba61.pth` (model; 97,8 MB, 16 Kasım 2026'da onayınızla `download.pytorch.org` adresinden indirildi). Denemeyi tümüyle kaldırmak için bu dosyaları, `goz_durum.pkl` ile `goz_ornekler.*` dosyalarını ve `goz_resimler/` klasörünü silmeniz yeter; sekiz sayılık düzenek etkilenmez.

---

## Klasörde ne var? Hangisini çalıştırmalıyım?

Kamera denemesi için **yalnızca** `demo_webcam/server.py` dosyasını çalıştırmanız yeter. Gerçek göz denemesi ayrıdır ve isteğe bağlıdır (`demo_webcam/eye_server.py`; bir önceki bölüm). Gerisini bilmeniz gerekmez.

| Ad | Ne | Sizin için |
|---|---|---|
| `demo_webcam/` | Kamera deneme düzeneği (sayfa ve küçük yerel sunucu) | **Çalıştıracağınız tek şey** |
| `NRA_Webcam_Deneme_Rehberi.md` | Bu rehber | Okuyun |
| `nra/` | Simülasyonun kaynak kodu; düzenek bunu kullanır | Dokunmanız gerekmez |
| `tests/` | Otomatik sınamalar (`python -m pytest tests -q`) | İsterseniz çalıştırın; şart değil |
| `results/` | Deneylerin çıktıları (sayılar ve özetler) | Rapor bunlardan yazıldı |
| `bagimsiz_denetim/` | Raporun iddialarını ayrıca yoklayan denetim betikleri | Dokunmanız gerekmez |
| `NRA_Sinirsel_Yonlendirme_Mimarisi.pdf` | Başlangıçtaki mimari dökümanı | Fikrin kaynağı |
| `NRA_v0.1_Sozlesme.md` | Dondurulmuş şartname (0.1.0): kodun uyduğu kurallar | Kuralları merak ederseniz |
| `NRA_v0.2_Sozlesme_taslak.md` | Sonraki sürümün taslağı; onayınızı bekleyen maddeler var | Karar vereceğiniz zaman |
| `NRA_v0.1_Simulasyon_Raporu.md` | Ne ölçüldü, ne çıktı; özeti Bölüm 1'de | Sonuçları merak ederseniz |
| `.claude/`, `.pytest_cache/` | Araçların kendi ayar ve önbellek klasörleri | Yok sayın |
