# Ağ Temelleri: Bir Paket Hedefini Nasıl Bulur?

Bu sayfa, NRA'nın esinlendiği bilgisayar ağı kavramlarını başvuru belgesi biçiminde özetler: katmanlar, IP ve MAC adresleri, sarmalama, alt ağ maskesi, DHCP, DNS, ARP ve anahtarlama, yönlendirme tablosu ve en uzun önek eşleşmesi, yönetimsel uzaklık, varsayılan rota, TTL, NAT, CEF, yönlendirme protokolleri (RIP, EIGRP, OSPF, BGP), hedefe varış ve dönüş (TCP, TLS, HTTP). İçerik, proje sahibinin Celsus Hub'da 14 Aralık 2026'da yayımladığı makalenin 1. ve 2. bölümlerine dayanır. Sayfanın amacı ağ eğitimi vermek değil, NRA'nın hangi fikri ağdan aldığını görünür kılmaktır; her bölümün sonunda bu bağlantı ayrıca belirtilmiştir.

> **Neden bu sayfa?** İnternette hiçbir cihaz internetin tamamını bilmez, yine de paket doğru hedefe ulaşır ve yanlış kapıyı çalmaz. NRA bu merkezsiz yönlendirme mantığını öğrenmeye taşımayı dener. Ağın nasıl çalıştığını bilmek, [[Mimari|TR-Mimari]] sayfasındaki zarf, budama ve "tanımıyorum" kavramlarını anlamayı kolaylaştırır.

## İçindekiler

1. [Katmanlar](#1-katmanlar)
2. [Sarmalama (encapsulation)](#2-sarmalama-encapsulation)
3. [IP adresi, MAC adresi ve alt ağ maskesi](#3-ip-adresi-mac-adresi-ve-alt-ağ-maskesi)
4. [Bir alan adı yazıldığında neler olur? (genel akış)](#4-bir-alan-adı-yazıldığında-neler-olur-genel-akış)
5. [Adım 0: DHCP](#5-adım-0-dhcp--bilgisayar-kendi-adresini-nereden-alır)
6. [Adım 1: DNS](#6-adım-1-dns--adı-adrese-çevirmek)
7. [Adım 2: ARP, yayın ve anahtarlama](#7-adım-2-arp-yayın-ve-anahtarlama)
8. [Adım 3: Yönlendirici çıkış kapısını bulur](#8-adım-3-yönlendirici-çıkış-kapısını-bulur)
9. [Adım 4: Yönlendirme protokolleri](#9-adım-4-yönlendirme-tabloları-nasıl-oluşur-yönlendirme-protokolleri)
10. [Adım 5: Hedefe varış ve dönüş](#10-adım-5-hedefe-varış-ve-dönüş)
11. [Protokollerin iş bölümü](#11-protokollerin-iş-bölümü)
12. [Akılda tutulması gerekenler](#12-akılda-tutulması-gerekenler)
13. [Ağ fikri → NRA fikri eşlemesi](#13-ağ-fikri--nra-fikri-eşlemesi)

---

## 1. Katmanlar

Ağ iletişimi katmanlara ayrılır ve her katman belirli bir görevi yerine getirir. Pratikte dört katmanı bilmek yeterlidir:

| Katman | Yanıtladığı soru | Kullandığı adres | Örnek protokol ve cihaz |
|---|---|---|---|
| Uygulama | Kullanıcı hangi hizmeti ve hangi içeriği istiyor? | Alan adı (`abc.com`) | HTTP, HTTPS, DNS |
| Taşıma | Veri, hedef cihazdaki hangi programa teslim edilecek ve eksiksiz ulaşması gerekiyor mu? | Port numarası (`443`) | TCP, UDP |
| Ağ (3. katman) | Paket hangi ağdaki hangi cihaza gidecek? | IP adresi | IP, ICMP · yönlendirici (router) |
| Veri bağı (2. katman) | Çerçeve, aynı yerel ağdaki hangi cihaza teslim edilecek? | MAC adresi | Ethernet, Wi-Fi, ARP · anahtar (switch) |

Tablodaki protokollerin kısa görevleri:

| Protokol | Görevi |
|---|---|
| HTTP | Web sayfalarının istenmesi ve gönderilmesi |
| DNS | Alan adlarının IP adresine çevrilmesi |
| TCP | Verinin eksiksiz ve sıralı taşınması |
| UDP | Verinin onay beklenmeden hızlı taşınması |

**MAC adresi**, her ağ kartına üretim sırasında verilen donanım adresidir.

## 2. Sarmalama (encapsulation)

Veri üst katmandan alt katmana inerken her katman kendi başlığını ekler. Bu işleme **sarmalama** (encapsulation) denir:

1. HTTP isteği bir **TCP segmentine** yerleştirilir.
2. TCP segmenti bir **IP paketine** yerleştirilir.
3. IP paketi bir **Ethernet çerçevesine** yerleştirilir.

Bu yapı iç içe konmuş zarflara benzetilebilir. Alıcı tarafta işlem ters sırayla yapılır: her katman kendi başlığını okuyup içeriği bir üst katmana verir.

## 3. IP adresi, MAC adresi ve alt ağ maskesi

### IP ile MAC arasındaki fark

| | IP adresi | MAC adresi |
|---|---|---|
| Geçerlilik alanı | Uçtan uca | Yalnızca aynı yerel ağ içinde |
| Yanıtladığı soru | "Son hedef kim?" | "Bir sonraki durak kim?" |
| Yol boyunca | Değişmez (hedef IP) | Her atlamada yeniden yazılır |

Bu ayrım, sayfanın geri kalanı için temeldir.

### Alt ağ maskesi

IP adresi iki bölümden oluşur: **ağ bölümü** ve **cihaz bölümü**. Bu iki bölümün sınırını **alt ağ maskesi** belirler.

Örnek: `192.168.1.10/24`

| Bölüm | Bit sayısı | Değer |
|---|---|---|
| Ağ | İlk 24 bit | `192.168.1.0` |
| Cihaz | Kalan 8 bit | `.10` |

Bir bilgisayar paket göndermeden önce hedef adresi kendi maskesiyle karşılaştırır ve tek bir karar verir: **hedef kendi ağında mı, değil mi?** Kendi ağındaysa çerçeveyi doğrudan hedefe yollar; değilse varsayılan ağ geçidine teslim eder.

## 4. Bir alan adı yazıldığında neler olur? (genel akış)

![Şekil 1. Bir sayfa açılmadan önce yerel ağda, ad çözümlemede ve bağlantıda gerçekleşen mesaj alışverişi.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-01-domain-name.png)

*Şekil 1. Bir sayfa açılmadan önce yerel ağda, ad çözümlemede ve bağlantıda gerçekleşen mesaj alışverişi.*

Tarayıcıya `abc.com` yazıldığında olayların sırası:

| Adım | Ne olur | Protokol |
|---|---|---|
| 0 | Bilgisayar kendi adresini, maskesini, ağ geçidini ve DNS sunucusunu öğrenir | DHCP |
| 1 | Alan adı IP adresine çevrilir (`abc.com` → `203.0.113.80`) | DNS |
| 2 | Ağ geçidinin MAC adresi bulunur, çerçeve ona teslim edilir | ARP, Ethernet |
| 3 | Yönlendirici, tablosuna bakarak çıkış kapısını seçer | IP, ICMP, NAT |
| 4 | (Arka planda) Yönlendirme tabloları komşulardan gelen duyurularla oluşur | RIP, EIGRP, OSPF, BGP |
| 5 | Paket hedefe varır; bağlantı kurulur, sayfa istenir ve döner | TCP, TLS, HTTP |

## 5. Adım 0: DHCP — Bilgisayar kendi adresini nereden alır?

Ağa yeni bağlanan bir bilgisayarın adresi yoktur; adresi kimden isteyeceğini de bilmez. Bu sorunu **DHCP** (Dynamic Host Configuration Protocol, adres dağıtma protokolü) çözer. İlk mesaj yerel ağdaki bütün cihazlara yayın olarak gönderilir ve alışveriş dört adımda tamamlanır:

| # | Mesaj | Yön | Anlamı |
|---|---|---|---|
| 1 | **Discover** | Bilgisayar → herkes (yayın) | "Bu ağda adres dağıtan bir sunucu var mı?" UDP 68'den 67'ye, hedef `255.255.255.255` |
| 2 | **Offer** | Sunucu → bilgisayar | DHCP sunucusu (evlerde çoğunlukla yönlendiricinin kendisi) bir adres önerir |
| 3 | **Request** | Bilgisayar → sunucu | Bilgisayar öneriyi kabul ettiğini bildirir |
| 4 | **Ack** | Sunucu → bilgisayar | Sunucu isteği onaylar ve adresin **kira süresini** bildirir |

Alışverişin sonunda bilgisayar dört bilgi edinir:

1. Kendi IP adresi
2. Alt ağ maskesi
3. Varsayılan ağ geçidi
4. DNS sunucusunun adresi

Sonraki her adım bu dört bilgiye dayanır.

## 6. Adım 1: DNS — Adı adrese çevirmek

Ağ, adlarla değil sayısal adreslerle çalışır. Alan adını IP adresine çeviren sistem **DNS**'tir (Domain Name System, alan adı sistemi).

Çözümleme sırası:

1. Bilgisayar önce **kendi önbelleğine** bakar.
2. Yanıt yoksa **DNS çözümleyicisine** sorar (çoğunlukla UDP, port 53).
3. Çözümleyici yanıtı bilmiyorsa sorguyu sırayla ilerletir:
   1. **Kök sunucular**, `.com` uzantısından sorumlu sunucuları bildirir.
   2. Bu sunucular, `abc.com` adının **yetkili sunucusunu** bildirir.
   3. Yetkili sunucu adresi verir: `203.0.113.80`.

> **Önemli nokta:** DNS'te de her şeyi bilen tek bir sunucu yoktur; her sunucu yalnızca bir sonraki adımı bilir.

## 7. Adım 2: ARP, yayın ve anahtarlama

### Hedef kendi ağında mı?

Bilgisayar (`192.168.1.10/24`) hedef adresi (`203.0.113.80`) kendi maskesiyle karşılaştırır ve hedefin kendi ağında olmadığını görür. Bu durumda paketi doğrudan hedefe gönderemez; **varsayılan ağ geçidine**, yani evdeki ya da iş yerindeki yönlendiriciye teslim etmesi gerekir.

### ARP ile ağ geçidinin MAC adresini bulmak

Bilgisayar ağ geçidinin IP adresini (`192.168.1.1`) bilir, ancak çerçeveyi gönderebilmek için ağ geçidinin **MAC adresine** de ihtiyaç duyar. Bu adresi **ARP** (Address Resolution Protocol, adres çözümleme protokolü) ile öğrenir:

1. Bilgisayar yerel ağdaki bütün cihazlara bir **yayın** (broadcast) çerçevesi gönderir: "192.168.1.1 adresi hangi cihaza ait?"
2. Anahtar bu çerçeveyi bütün kapılarından iletir.
3. Çerçeveyi bütün cihazlar alır, ancak **yalnızca adresin sahibi** yanıt verir: "Bu adres bana ait; MAC adresim şudur."

### Yayın yönlendiricide durur

Sık karıştırılan bir nokta: **yayın, yönlendiricinin ötesine geçmez.** Yönlendiriciler yayın çerçevelerini bilerek durdurur; her yerel ağ ayrı bir **yayın alanıdır**. Paket başka ağlara yayınla ulaşmaz; ağ geçidine **tek adresli** (unicast) olarak teslim edilir ve oradan durak durak yönlendirilir.

> **Önemli nokta:** İnternetin bu ölçüde büyüyebilmesi, yayının durduğu noktada yönlendirmenin başlaması sayesinde mümkün olmuştur.

### Anahtar (switch) nasıl öğrenir?

Anahtar da yalnızca yerel bilgiyle çalışır:

1. Gelen her çerçevenin **kaynak MAC adresini** ve çerçevenin geldiği **kapıyı** MAC adres tablosuna yazar.
2. Hedef adres tabloda **varsa**, çerçeveyi yalnızca ilgili kapıya gönderir.
3. Hedef adres tabloda **yoksa**, çerçeveyi bütün kapılara iletir.

### Tabloları görüntülemek (Cisco)

Hem ARP tablosu hem MAC adres tablosu öğrenilerek dolar ve kayıtlar belirli bir süre sonra kendiliğinden silinir. Cisco cihazlarda ikisi de görüntülenebilir:

```text
R1# show arp
Protocol  Address        Age (min)  Hardware Addr   Type   Interface
Internet  192.168.1.1           -   0011.2233.4401  ARPA   GigabitEthernet0/0
Internet  192.168.1.10          3   a4b1.c2d3.e4f5  ARPA   GigabitEthernet0/0
```

```text
SW1# show mac address-table
Vlan    Mac Address       Type        Ports
   1    0011.2233.4401    DYNAMIC     Gi0/1
   1    a4b1.c2d3.e4f5    DYNAMIC     Gi0/7
```

| Tablo | Varsayılan silinme süresi (kullanılmadığında) |
|---|---|
| ARP kaydı | 4 saat |
| MAC adres tablosu kaydı | 5 dakika |

Bu tabloları kimse elle yazmaz; cihazlar gördükleri trafikten öğrenir ve bir süre kullanılmayan kayıtları siler.

> **NRA bağlantısı:** NRA'da da benzer bir kural vardır: sınandığında işe yaramadığı görülen **aday kavramlar** sistemden çıkarılır (emekli edilir). Ayrıntı: [[Mimari|TR-Mimari]].

## 8. Adım 3: Yönlendirici çıkış kapısını bulur

Paket ağ geçidine ulaşmıştır. Yönlendirici çerçeveyi açar, içindeki IP paketinin hedef adresine bakar ve tek bir soru sorar: **bu hedef için paket hangi komşuya, hangi arayüzden gönderilmelidir?** Yanıt **yönlendirme tablosundadır**.

![Şekil 2. Yönlendirme tablosunda en uzun önek eşleşmesi.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-02-routing-table.png)

*Şekil 2. Yönlendirme tablosunda en uzun önek eşleşmesi.*

### Örnek yönlendirme tablosu (Cisco `show ip route`)

```text
R1# show ip route
Codes: C - connected, S - static, O - OSPF, D - EIGRP, B - BGP
       * - candidate default

Gateway of last resort is 198.51.100.1 to network 0.0.0.0

S*    0.0.0.0/0 [1/0] via 198.51.100.1
C     192.168.1.0/24 is directly connected, GigabitEthernet0/0
O     10.20.0.0/16 [110/20] via 10.0.0.2, 00:12:41, GigabitEthernet0/1
D     172.16.8.0/22 [90/30720] via 10.0.0.6, 01:03:10, GigabitEthernet0/2
B     203.0.113.0/24 [20/0] via 198.51.100.13, 2d04h
```

Her satırın anlamı: **"Belirtilen ağa gidecek paketi belirtilen komşuya gönder."** Köşeli parantezdeki iki sayı `[yönetimsel uzaklık/metrik]` biçimindedir.

| Kod | Kaynak | Örnek satır |
|---|---|---|
| `C` | Doğrudan bağlı | `192.168.1.0/24` |
| `S` | Statik (`*` = varsayılan aday) | `0.0.0.0/0 [1/0]` |
| `O` | OSPF | `10.20.0.0/16 [110/20]` |
| `D` | EIGRP | `172.16.8.0/22 [90/30720]` |
| `B` | BGP | `203.0.113.0/24 [20/0]` |

### Karar kuralları

Yönlendirici karar verirken üç kural uygular:

1. **En uzun önek kazanır.** Hedefe birden çok satır uyuyorsa en özgül olan (maskesi en uzun olan) seçilir.
2. **Yönetimsel uzaklık (administrative distance).** Aynı ağ birden çok kaynaktan öğrenildiyse yönetimsel uzaklığı düşük olan tabloya girer. Köşeli parantezdeki **ilk sayı** budur.
3. **Metrik.** Aynı protokol birden çok yol sunuyorsa metriği düşük olan seçilir. Köşeli parantezdeki **ikinci sayı** budur.

### Yönetimsel uzaklık değerleri

| Rota kaynağı | Yönetimsel uzaklık |
|---|---|
| Doğrudan bağlı | 0 |
| Statik | 1 |
| eBGP | 20 |
| EIGRP | 90 |
| OSPF | 110 |
| RIP | 120 |

### Varsayılan rota ve "hedefe ulaşılamıyor"

- Hedefe hiçbir özgül satır uymuyorsa paket **varsayılan rotaya** (`0.0.0.0/0`, Cisco terminolojisinde *gateway of last resort*) gönderilir.
- Varsayılan rota da yoksa paket **düşürülür** ve gönderene **ICMP** (Internet Control Message Protocol, hata ve durum bildirim protokolü) ile **"hedefe ulaşılamıyor"** mesajı iletilir.

> **NRA bağlantısı:** Ağdaki "hedefe ulaşılamıyor" mesajının NRA'daki karşılığı **"Bunu tanımıyorum"** yanıtıdır. Eşleşme yoksa sistem gözlemi bir sınıfa zorla atamaz.

### Karardan sonra yapılan üç işlem

1. **TTL azaltılır.** Paketin TTL (Time To Live, yaşam süresi) sayacı bir azaltılır; sayacı sıfıra düşen paket atılır. Böylece döngüye giren paketlerin sonsuza kadar dolaşması önlenir.
2. **Eski çerçeve atılır.**
3. **Yeni çerçeve kurulur.** Paket, bir sonraki durağın MAC adresini taşıyan yeni bir çerçeveye yerleştirilir.

### NAT

Evdeki yönlendirici bunlara ek olarak **NAT** (Network Address Translation, ağ adresi çevirisi) uygular: özel kaynak adresini (`192.168.1.10`) internette geçerli olan dış adresle değiştirir. **Hedef IP adresi ise yol boyunca değişmez.**

![Şekil 3. IP adresi uçtan uca sabit kalır; çerçeve her atlamada yeniden yazılır.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-03-packet-journey.png)

*Şekil 3. IP adresi uçtan uca sabit kalır; çerçeve her atlamada yeniden yazılır.*

### CEF: aramayı her paket için baştan yapmamak

Cisco cihazları bu aramayı her paket için baştan yapmaz. **CEF** (Cisco Express Forwarding) iki hazır yapı oluşturur:

| Yapı | İçerik |
|---|---|
| **FIB** (Forwarding Information Base, iletim tablosu) | Yönlendirme tablosundan önceden hesaplanmış iletim kararları |
| **Komşuluk tablosu** | Komşuların 2. katman bilgileri |

Paketler bu hazır yapılar kullanılarak iletilir.

## 9. Adım 4: Yönlendirme tabloları nasıl oluşur? Yönlendirme protokolleri

Küçük ağlardaki statik rotalar dışında yönlendirme tablosu elle yazılmaz. Yönlendiriciler bildikleri ağları komşularına duyurur ve tablolarını kendileri oluşturur.

| Protokol | Türü | Nasıl çalışır | Nerede kullanılır |
|---|---|---|---|
| **RIP** (Routing Information Protocol) | Uzaklık vektörü | Bütün tablosunu komşularına gönderir; ölçütü atlama sayısıdır (en çok 15) | Çok küçük ağlar, eğitim |
| **EIGRP** (Enhanced Interior Gateway Routing Protocol) | Gelişmiş uzaklık vektörü (Cisco) | DUAL algoritmasıyla yedek yolu önceden hesaplar; ölçütü bant genişliği ve gecikmedir | Cisco ağırlıklı kurum ağları |
| **OSPF** (Open Shortest Path First) | Bağlantı durumu | Her yönlendirici bağlantılarını LSA (Link State Advertisement, bağlantı durumu duyurusu) mesajlarıyla duyurur; bütün yönlendiriciler alanın haritasını çıkarır ve Dijkstra algoritmasıyla en kısa yolu hesaplar; ölçütü bant genişliğinden türetilen maliyettir | Kurum ve servis sağlayıcı iç ağları |
| **BGP** (Border Gateway Protocol) | Yol vektörü | Özerk sistemler (AS), hangi ağlara kendileri üzerinden ve hangi AS'lerden geçilerek ulaşılabileceğini birbirine bildirir; karar ilkelere ve AS yoluna göre verilir | İnternetin omurgası; servis sağlayıcılar arası |

### 9.1 OSPF komşuluğu

OSPF'in çalışma biçimi, "merkezi bir yönetici olmadan ortak bilgi nasıl oluşturulur?" sorusunun en açık yanıtlarından biridir.

![Şekil 4. İki OSPF yönlendiricisi önce birbirini tanır, sonra özet listelerini karşılaştırır ve yalnızca eksik kayıtları ister.](https://raw.githubusercontent.com/bilmuherdogans/neural-routing-architecture/main/docs/article/celsushub/figure-04-ospf-adjacency.png)

*Şekil 4. İki OSPF yönlendiricisi önce birbirini tanır, sonra özet listelerini karşılaştırır ve yalnızca eksik kayıtları ister.*

Aynı bağlantıya bağlanan iki yönlendirici arasında komşuluk şu adımlarla kurulur:

| # | Mesaj | Açılımı | Görevi |
|---|---|---|---|
| 1 | **Hello** | — | İki yönlendirici birbirini fark eder |
| 2 | **DBD** | Database Description | Ellerindeki bağlantı kayıtlarının yalnızca **özet listesini** birbirine gönderirler |
| 3 | **LSR** | Link State Request | Her yönlendirici kendisinde bulunmayan kayıtları ister |
| 4 | **LSU** | Link State Update | İstenen kayıtlar gönderilir |

Sonuç ve sonrası:

1. Sürecin sonunda iki yönlendiricide de alanın **aynı haritası** bulunur.
2. Her yönlendirici bu haritada **kendisini başlangıç noktası** kabul eder, Dijkstra algoritmasıyla en kısa yolları hesaplar ve sonucu yönlendirme tablosuna yazar.

Komşuluğun durumu şu komutla görüntülenir:

```text
R1# show ip ospf neighbor
Neighbor ID     Pri   State        Dead Time   Address      Interface
10.0.0.2          1   FULL/DR      00:00:36    10.0.0.2     GigabitEthernet0/1
```

**Değişiklik yayılımı:** Bir bağlantı koptuğunda alana yalnızca bu değişikliği bildiren kayıt yayılır; bütün yönlendiriciler haritalarını günceller ve yolları yeniden hesaplar. Ağ baştan kurulmaz, **yalnızca değişen bölüm duyurulur**.

### 9.2 OSPF'in NRA için önemli iki özelliği

1. **Yalnızca komşularla haberleşme.** Komşular birbirini düzenli Hello mesajlarıyla tanır ve yalnızca komşularıyla haberleşir.
2. **Rota özetleme.** Alan sınırlarında bir yönlendirici arkasındaki yüzlerce ağı tek tek duyurmak yerine yalnızca **"`10.20.0.0/16` ağı benim arkamdadır"** bilgisini duyurur. Karşı taraf ayrıntıyı bilmez; bilmesi de gerekmez. Paketi doğru yöne göndermek için özet yeterlidir.

> **NRA bağlantısı:** Rota özetinin NRA'daki karşılığı **zarftır**: bir düğümün altındaki bütün kavramları kapsayan özet. OSPF LSA'nın karşılığı ise bir kavram değişince özetini ebeveynlerine duyurmasıdır. Bkz. [[Mimari|TR-Mimari]].

### 9.3 BGP: haritayla değil, ilkeyle yönlendirme

İnternet tek bir kurumun ağı olmadığı için hiçbir kurum iç haritasını başkalarıyla paylaşmaz; her özerk sistem yalnızca hangi ağlara kendisi üzerinden ulaşılabileceğini ve yolun hangi AS'lerden geçtiğini duyurur.

Aynı ağa birden çok yol varsa Cisco yönlendirici aşağıdaki ölçütleri **sırayla** değerlendirir ve yollar arasında fark bulunan **ilk ölçüte** göre karar verir:

| Sıra | Ölçüt | Açıklama | Kazanan |
|---|---|---|---|
| 1 | **Weight** | Yöneticinin ilgili yönlendiricide elle verdiği öncelik (Cisco'ya özgü) | Yüksek olan |
| 2 | **Local preference** | Kurumun, dış ağlara hangi çıkış noktasından çıkılacağına ilişkin tercihi | Yüksek olan |
| 3 | **Yerel kaynaklı rota** | Yönlendiricinin kendi duyurduğu rota | Tercih edilir |
| 4 | **AS yolu** | Geçilen özerk sistem sayısı | Kısa olan |
| 5 | **Origin** | Rotanın BGP'ye nasıl girdiği | — |
| 6 | **MED** (Multi-Exit Discriminator) | Komşu kurumun, kendi ağına hangi giriş noktasından girilmesini istediğine ilişkin önerisi | Düşük olan |
| 7 | **eBGP > iBGP** | Dış komşudan öğrenilen yol, iç komşudan öğrenilene tercih edilir | eBGP |
| 8 | **En yakın çıkış noktası** | — | En yakın |

Dikkat edilecek noktalar:

- İlk iki ölçüt hızla değil, **tercihle** ilgilidir. İnternetin omurgasında yolu çoğu zaman en kısa mesafe değil, kurumlar arasındaki anlaşmalar belirler.
- İnternetin IPv4 yönlendirme tablosu bugün **bir milyon dolayında önek** içerir. Bu tablo tek bir merkezde tutulmaz; on binlerce özerk sistemin birbirine duyurduğu bilgilerden oluşur.

## 10. Adım 5: Hedefe varış ve dönüş

### Yol boyunca

Paket bu biçimde yaklaşık **on ile on beş yönlendiriciden** geçer; her yönlendirici yalnızca kendi tablosuna bakar. Son yönlendirici hedef ağa doğrudan bağlıdır: ARP ile sunucunun MAC adresini bulur ve çerçeveyi teslim eder.

### Sunucuya ulaşan ilk şey sayfa isteği değildir

| Sıra | Aşama | Ayrıntı |
|---|---|---|
| 1 | TCP üçlü el sıkışması | `SYN` → `SYN-ACK` → `ACK` |
| 2 | TLS el sıkışması | HTTPS için TLS (Transport Layer Security, taşıma katmanı güvenliği) ile şifreleme anahtarları belirlenir |
| 3 | HTTP isteği | `GET /` |
| 4 | HTTP yanıtı | `200 OK` ile sayfa geri döner |

### TCP'nin sürekli görevleri

TCP'nin görevi el sıkışmayla bitmez:

- Gönderilen her **bayt numaralanır**; alıcı hangi bayta kadar aldığını **onaylar** (ACK).
- Onayı gelmeyen parça **yeniden gönderilir**; sırası bozulan parçalar alıcıda **yeniden sıralanır**.
- Alıcı ne kadar veri kabul edebileceğini **pencere boyutuyla** bildirir.
- Ağ tıkandığında gönderen **hızını kendiliğinden düşürür**.

IP yalnızca elinden gelen en iyi çabayı gösterir ve teslimatı garanti etmez; güvenilirliği **iki uçtaki TCP** sağlar. Aradaki yönlendiriciler bu bağlantının varlığından haberdar değildir.

### Dönüş

- Dönüş paketleri de aynı mantıkla, bu kez hedef adresi kullanıcının adresi olacak biçimde, her durakta yeniden yönlendirilir.
- Gidiş ve dönüş yolunun **aynı olması gerekmez**.
- Paketin izlediği yol **`traceroute`** (Windows'ta `tracert`) komutuyla görülebilir. Bu komut TTL sayacını bilerek küçük tutar ve her durağı tek tek ortaya çıkarır.

> **NRA bağlantısı:** NRA'da bir sorgunun hangi düğümlerden geçtiği, hangi dalın neden açılmadığı ve kazanan kavramın en yakın rakibi kayıt altına alınır. Bu, bir düşüncenin izlediği yolu `traceroute` ile izlemeye benzer. Bkz. [[NRA ve Yapay Sinir Ağları|TR-NRA-ve-Yapay-Sinir-Aglari]].

## 11. Protokollerin iş bölümü

| Protokol | Yanıtladığı soru | Nasıl çalışır |
|---|---|---|
| DHCP | Bilgisayarın adresi ve ağ geçidi nedir? | Bilgisayar yayınla sorar; sunucu adres kiralar (UDP 67/68) |
| ARP | Bu IP adresi hangi MAC adresine karşılık gelir? | Yerel yayınla sorulur; adresin sahibi tek adresli yanıt verir |
| DNS | Bu alan adı hangi IP adresine karşılık gelir? | Hiyerarşik sorgu: kök, üst alan, yetkili sunucu (UDP/TCP 53) |
| IP | Paket hangi ağdaki hangi cihaza gidecek? | Bağlantısız; her durakta yeniden yönlendirilir, TTL azalır |
| ICMP | Paket iletilirken hangi sorun oluştu? | Hata ve durum bildirir: ulaşılamıyor, süre doldu, yankı (`ping`) |
| TCP | Veri eksiksiz ve sıralı ulaştı mı? | El sıkışma, bayt numaraları, onay, yeniden gönderim, pencere |
| UDP | Veri onay beklenmeden hızlıca gönderilebilir mi? | Bağlantısız, onaysız; DNS, ses ve görüntü için |
| NAT | Özel adresli bir cihaz internete nasıl çıkar? | Kaynak adresi ve portu çevirir, çeviri tablosu tutar |
| OSPF | Kurum içinde en kısa yol hangisidir? | Komşuluk, bağlantı durumu kayıtları, ortak harita, Dijkstra |
| BGP | Başka kurumların ağlarına hangi yoldan ulaşılır? | TCP 179 üzerinden komşuluk; AS yolu ve ilkeye göre seçim |
| TLS | Karşıdaki sunucu gerçekten iddia ettiği sunucu mu, iletişimi dinleyen biri var mı? | Sertifika doğrulama, anahtar anlaşması, şifreleme |
| HTTP | Hangi sayfa isteniyor? | İstek ve yanıt: `GET /`, `200 OK` |

Bu on iki protokolün her biri tek bir soruyu yanıtlar ve diğerlerinin iç işleyişini bilmez. Sistemin bütünü, bu yerel yanıtların bir araya gelmesiyle oluşur.

## 12. Akılda tutulması gerekenler

> **Önemli noktalar**
>
> - Hiçbir cihaz internetin tamamını bilmez; bütün adresleri içeren merkezi bir tablo yoktur.
> - Her durak yalnızca yerel bir karar verir: paket bir sonraki adımda hangi komşuya gönderilecek?
> - Komşular birbirine ayrıntıyı değil, özeti duyurur.
> - Eşleşme yoksa sistem bunu bildirir: "hedefe ulaşılamıyor."
> - Ağ büyürken hiçbir cihaz yeniden başlatılmaz; yeni ağ duyurulur ve tablolar güncellenir.
> - Tablolar elle yazılmaz; cihazlar gördükleri trafikten öğrenir ve kullanılmayan kayıtları siler.

## 13. Ağ fikri → NRA fikri eşlemesi

Aşağıdaki tablo, bu sayfadaki ağ kavramlarının NRA'da neye karşılık geldiğini toplar. İlk sekiz satır makaledeki eşleme tablosundandır; son satırlar makalenin metin içinde kurduğu benzetmelerdir.

| Bilgisayar ağında | NRA'da | Ayrıntı |
|---|---|---|
| Yönlendirici | Düğüm (kavram ya da yalnızca yönlendiren dizin düğümü) | [Mimari](TR-Mimari) |
| Yönlendirme tablosu | Düğümün yalnızca kendi çocuklarını içeren sınırlı yerel tablosu | [Mimari](TR-Mimari) |
| Rota özeti ("`10.20.0.0/16` benim arkamda") | Zarf: düğümün altındaki bütün kavramları kapsayan özet | [Mimari](TR-Mimari) |
| En uzun önek eşleşmesiyle çıkış kapısını seçmek | Zarftan hesaplanan güvenli üst sınıra göre açılacak dalları seçmek | [Mimari](TR-Mimari) |
| Yönlendirme güncellemesi (OSPF LSA) | Bir kavram değişince özetini ebeveynlerine duyurması | [Mimari](TR-Mimari) |
| TTL | Sorgunun derinlik sınırı | [Mimari](TR-Mimari) |
| "Hedefe ulaşılamıyor" (ICMP) | "Bunu tanımıyorum" yanıtı | [Mimari](TR-Mimari) |
| Yeni bir ağın duyurulması | Yeni bir kavramın doğması | [Mimari](TR-Mimari) |
| Kullanılmayan ARP/MAC kayıtlarının silinmesi | Sınamada işe yaramayan aday kavramların sistemden çıkarılması | [Mimari](TR-Mimari) |
| Hedef adresle yönlendirme ("nerede?") | İçerikle yönlendirme (tanıma mesajının hedef adresi yoktur) | [Beyin ve Yönlendirme Benzetmesi](TR-Beyin-ve-Yonlendirme-Benzetmesi) |
| `traceroute` ile yolun izlenmesi | Sorgunun geçtiği düğümlerin ve açılmayan dalların kaydı | [NRA ve Yapay Sinir Ağları](TR-NRA-ve-Yapay-Sinir-Aglari) |
| İnternete yeni ağ eklenince internetin yeniden başlatılmaması | Yeni kavram eklenince sistemin baştan eğitilmemesi | [NRA ve Yapay Sinir Ağları](TR-NRA-ve-Yapay-Sinir-Aglari) |
| Ağ kartı (sinyali bitlere çevirir, yön kararı vermez) | Göz / ResNet-50 (görüntüyü sayılara çevirir, kavram kararı vermez) | [Göz, ResNet ve Bellek](TR-Goz-ResNet-ve-Bellek) |
| Yönlendiricinin belleği var, ama bütün internetin listesi yok | Düğümlerin belleği var, ama "şu resim = kupa" diyen merkezi kayıt yok | [Göz, ResNet ve Bellek](TR-Goz-ResNet-ve-Bellek) |

> **Sınır:** Bu eşleme bir benzetmedir. Ağda hedefi bir **adres** belirler; NRA'da hedefi **içerik** belirler. Benzetmenin nerede geçerli olmadığı [[Beyin ve Yönlendirme Benzetmesi|TR-Beyin-ve-Yonlendirme-Benzetmesi]] sayfasında ayrıca ele alınır.

## Ayrıca bakınız

- [[Ana Sayfa|TR-Ana-Sayfa]]
- [[Beyin ve Yönlendirme Benzetmesi|TR-Beyin-ve-Yonlendirme-Benzetmesi]]
- [[Mimari|TR-Mimari]]
- [[NRA ve Yapay Sinir Ağları|TR-NRA-ve-Yapay-Sinir-Aglari]]
- [[Sözlük|TR-Sozluk]]
- [[Kaynaklar|TR-Kaynaklar]]
