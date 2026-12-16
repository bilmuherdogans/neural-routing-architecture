# Sözlük

Bu sayfa, NRA wiki'sinde geçen bilgisayar ağı, makine öğrenmesi ve NRA terimlerini alfabetik sırayla (Türk alfabesi) listeler. Her terim için Türkçe karşılık, İngilizce karşılık ya da kısaltmanın açılımı ve kısa bir tanım verilmiştir. Tanımlar makaleye (Celsus Hub, 14 Aralık 2026), dondurulmuş şartnameye (`docs/spec/nra-v0.1-specification.tr.md`) ve koda dayanır. "Kaynak sayfa" sütunu, terimin ayrıntılı anlatıldığı wiki sayfasını gösterir.

**Kısaltmalar:** Ağ = bilgisayar ağı terimi · NRA = NRA'ya özgü terim · ÖĞR = makine öğrenmesi terimi

[A](#a) · [B](#b) · [C](#c) · [Ç](#ç) · [D](#d) · [E](#e) · [F](#f) · [G](#g) · [H](#h) · [I](#i) · [İ](#i-1) · [K](#k) · [L](#l) · [M](#m) · [N](#n) · [O](#o) · [Ö](#ö) · [P](#p) · [R](#r) · [S](#s) · [T](#t) · [U](#u) · [Ü](#ü) · [V](#v) · [W](#w) · [Y](#y) · [Z](#z)

---

## A

| Türkçe terim | İngilizce | Alan | Tanım | Kaynak sayfa |
|---|---|---|---|---|
| Açık küme tanıma | Open-set recognition | ÖĞR | Daha önce görülmemiş bir girdiyi bilinen sınıflardan birine zorlamadan "bilinmiyor" olarak ayırabilen tanıma | [NRA ve YSA](TR-NRA-ve-Yapay-Sinir-Aglari) |
| Aday kavram | Candidate (`CANDIDATE`) | NRA | Havuzdaki benzer ama tanınmayan gözlemlerden oluşan, deneme süresinde gölgede sınanan, henüz kalıcı olmayan kavram. Sınamayı geçerse düğüme dönüşür, geçemezse emekli edilir | [Mimari](TR-Mimari) |
| Alan adı | Domain name | Ağ | İnsanların kullandığı ad (`abc.com`); uygulama katmanında kullanılır, DNS ile IP adresine çevrilir | [Ağ Temelleri](TR-Ag-Temelleri) |
| Alt ağ maskesi | Subnet mask | Ağ | IP adresinin ağ bölümü ile cihaz bölümünün sınırını belirler. `192.168.1.10/24`'te ilk 24 bit ağı gösterir | [Ağ Temelleri](TR-Ag-Temelleri) |
| Anahtar | Switch | Ağ | 2. katman cihazı; kaynak MAC adreslerini kapılarıyla birlikte öğrenip çerçeveyi yalnızca ilgili kapıya, bilinmiyorsa bütün kapılara iletir | [Ağ Temelleri](TR-Ag-Temelleri) |
| Anlık görüntü | Snapshot | NRA | Bir sorgunun baştan sona kullandığı sabit graf ve model sürümü; güncellemeler sorgu bittikten sonra uygulanır | [Mimari](TR-Mimari) |
| Arka plan düğümü | `BACKGROUND` | NRA | Bütün karşılaşmaların dağılımını (`p_0`) ve toplam sahne sayısını tutan düğüm; kanıt bu dağılıma göre hesaplanır. Kavram değildir, cevap olarak dönmez | [Mimari](TR-Mimari) |
| ARP | Address Resolution Protocol | Ağ | Adres çözümleme protokolü; bir IP adresinin hangi MAC adresine karşılık geldiğini yerel yayınla sorar | [Ağ Temelleri](TR-Ag-Temelleri) |
| Atomik yazma | Atomic write | NRA | Durumun önce geçici dosyaya yazılıp sonra asıl dosyanın yerine konması; yazma sırasında elektrik kesilse bile önceki kayıt bozulmaz | [Göz, ResNet ve Bellek](TR-Goz-ResNet-ve-Bellek) |
| Ayrışma payı (`s_min`) | Separation margin | NRA | Kazanana bu paydan yakın rakiplerin budanmadan değerlendirilmesini sağlayan parametre | [Mimari](TR-Mimari) |
| Az örnekle öğrenme | Few-shot learning | ÖĞR | Bir sınıfı çok az örnekle öğrenmeyi amaçlayan yöntemler | [NRA ve YSA](TR-NRA-ve-Yapay-Sinir-Aglari) |

## B

| Türkçe terim | İngilizce | Alan | Tanım | Kaynak sayfa |
|---|---|---|---|---|
| Bağlantı durumu | Link state | Ağ | Her yönlendiricinin bağlantılarını duyurduğu, herkesin ortak harita çıkardığı protokol türü (OSPF) | [Ağ Temelleri](TR-Ag-Temelleri) |
| Bağlantı sayaçları | Link counters | NRA | Her bağlantı için iki sayı: kaç kez denendi, kaç kez işe yaradı | [Göz, ResNet ve Bellek](TR-Goz-ResNet-ve-Bellek) |
| BGP | Border Gateway Protocol | Ağ | Özerk sistemler arasında yol vektörü protokolü; karar ilkelere ve AS yoluna göre verilir; TCP 179 üzerinden komşuluk kurar | [Ağ Temelleri](TR-Ag-Temelleri) |
| Budama | Pruning | NRA | Üst sınırı `max(T_tanı, S_best − s_min)` değerinin altında kalan dalın açılmaması; güvenli zarfla doğru kavramı kaçırmaz | [Mimari](TR-Mimari) |
| Bütçeli arama | Budgeted search | NRA | Sorgu başına düğüm ziyaretinin sınırlandığı arama rejimi; daha ucuzdur ama bir kavramı kaçırabilir | [Mimari](TR-Mimari) |

## C

| Türkçe terim | İngilizce | Alan | Tanım | Kaynak sayfa |
|---|---|---|---|---|
| CEF | Cisco Express Forwarding | Ağ | Yönlendirme tablosundan önceden hesaplanmış iletim tablosu (FIB) ve komşuluk tablosuyla paketleri her seferinde baştan arama yapmadan ileten Cisco mekanizması | [Ağ Temelleri](TR-Ag-Temelleri) |

## Ç

| Türkçe terim | İngilizce | Alan | Tanım | Kaynak sayfa |
|---|---|---|---|---|
| Çağrışım bağlantısı | Association link | NRA | "A görüldüğünde B de aynı sahnede görülür" ilişkisi; tanımada değil hatırlamada kullanılır | [Mimari](TR-Mimari) |
| Çerçeve | Frame | Ağ | 2. katmandaki veri birimi; her atlamada yeniden yazılır | [Ağ Temelleri](TR-Ag-Temelleri) |

## D

| Türkçe terim | İngilizce | Alan | Tanım | Kaynak sayfa |
|---|---|---|---|---|
| DBD | Database Description | Ağ | OSPF komşularının ellerindeki bağlantı kayıtlarının yalnızca özet listesini değiştirdiği mesaj | [Ağ Temelleri](TR-Ag-Temelleri) |
| Değişmez | Invariant | NRA | Şartnamedeki, her zaman doğru kalması gereken ve otomatik sınamayla denetlenen kural (INV-1 … INV-15) | [Şartname ve Değişmezler](TR-Sartname-ve-Degismezler) |
| DHCP | Dynamic Host Configuration Protocol | Ağ | Adres dağıtma protokolü; Discover, Offer, Request, Ack adımlarıyla IP adresi, maske, ağ geçidi ve DNS sunucusu verir (UDP 67/68) | [Ağ Temelleri](TR-Ag-Temelleri) |
| Dijkstra algoritması | Dijkstra's algorithm | Ağ | OSPF'in ortak haritada en kısa yolları hesaplamak için kullandığı algoritma | [Ağ Temelleri](TR-Ag-Temelleri) |
| Dizin düğümü | `INDEX` | NRA | Yalnızca yönlendiren, anlam taşımayan ve cevap olarak dönmeyen düğüm; tablo `index_capacity`'yi aşınca kurulur | [Mimari](TR-Mimari) |
| DNS | Domain Name System | Ağ | Alan adı sistemi; adı IP adresine hiyerarşik sorguyla (kök, üst alan, yetkili sunucu) çevirir (UDP/TCP 53) | [Ağ Temelleri](TR-Ag-Temelleri) |
| Doğum önseli | Birth prior | NRA | Kavram ilk oluştuğunda onun hakkında varsayılan başlangıç bilgisi; doğduğu ebeveynin o andaki dağılımıdır ve sonra değişmez | [Mimari](TR-Mimari) |
| Dondurulmuş ağ | Frozen network | ÖĞR | Ağırlıkları artık değişmeyen, yalnızca kullanılan eğitilmiş ağ. Düzenekteki ResNet-50 böyledir | [Göz, ResNet ve Bellek](TR-Goz-ResNet-ve-Bellek) |
| DUAL | DUAL | Ağ | EIGRP'nin yedek yolu önceden hesaplamak için kullandığı algoritma | [Ağ Temelleri](TR-Ag-Temelleri) |
| Düğüm | Node | NRA | NRA'nın temel birimi; kavram düğümü ya da yalnızca yönlendiren dizin düğümü olabilir. Ağdaki yönlendiricinin karşılığı | [Mimari](TR-Mimari) |

## E

| Türkçe terim | İngilizce | Alan | Tanım | Kaynak sayfa |
|---|---|---|---|---|
| eBGP / iBGP | External / internal BGP | Ağ | Dış komşudan / iç komşudan öğrenilen BGP yolu; eBGP yolu tercih edilir. eBGP'nin yönetimsel uzaklığı 20'dir | [Ağ Temelleri](TR-Ag-Temelleri) |
| EIGRP | Enhanced Interior Gateway Routing Protocol | Ağ | Cisco'nun gelişmiş uzaklık vektörü protokolü; ölçütü bant genişliği ve gecikme, yönetimsel uzaklığı 90 | [Ağ Temelleri](TR-Ag-Temelleri) |
| El sıkışma (üçlü) | Three-way handshake | Ağ | TCP bağlantısının `SYN`, `SYN-ACK`, `ACK` ile kurulması | [Ağ Temelleri](TR-Ag-Temelleri) |
| En uzun önek eşleşmesi | Longest prefix match | Ağ | Hedefe birden çok satır uyuyorsa maskesi en uzun (en özgül) satırın seçilmesi | [Ağ Temelleri](TR-Ag-Temelleri) |

## F

| Türkçe terim | İngilizce | Alan | Tanım | Kaynak sayfa |
|---|---|---|---|---|
| FIB | Forwarding Information Base | Ağ | İletim tablosu; CEF'in yönlendirme tablosundan önceden hesapladığı yapı | [Ağ Temelleri](TR-Ag-Temelleri) |

## G

| Türkçe terim | İngilizce | Alan | Tanım | Kaynak sayfa |
|---|---|---|---|---|
| Geri yayılım | Backpropagation | ÖĞR | Hatanın çıkıştan girişe doğru geri taşınarak bütün ağırlıkların azar azar düzeltilmesi. NRA'da kullanılmaz | [NRA ve YSA](TR-NRA-ve-Yapay-Sinir-Aglari) |
| Giriş düğümü / toplayıcı | `ENTRY` | NRA | Sorguyu başlatan ve sonuçları toplayan düğüm; sınırlı bir giriş tablosu tutar, yalnızca kendi sorgusunun durumunu bilir | [Mimari](TR-Mimari) |
| Gölge değerlendirme | Shadow evaluation | NRA | Adayın, üretim grafını ve cevapları etkilemeden yan tarafta sınanması | [Mimari](TR-Mimari) |
| Göz | Eye / perceiver | NRA | Görüntüyü (ya da başka bir sinyali) sayı dizisine çeviren, NRA'nın dışındaki algılayıcı. Bugünkü düzenekte dondurulmuş ResNet-50 | [Göz, ResNet ve Bellek](TR-Goz-ResNet-ve-Bellek) |

## H

| Türkçe terim | İngilizce | Alan | Tanım | Kaynak sayfa |
|---|---|---|---|---|
| Havuz | Pool | NRA | Bir düğümün sahip olduğu ya da hiçbir kavramın açıklayamadığı (`ENTRY` havuzu) karşılaşmaların saklanan örneği; yeni kavram adaylarının kaynağı | [Mimari](TR-Mimari) |
| Hello | Hello | Ağ | OSPF yönlendiricilerinin birbirini fark etmesini ve komşuluğu yaşatmasını sağlayan mesaj. NRA şartnamesindeki karşılığı `NEIGHBOR_HELLO` (v0.1'de kullanılmaz) | [Ağ Temelleri](TR-Ag-Temelleri) |
| HTTP / HTTPS | Hypertext Transfer Protocol (Secure) | Ağ | Web sayfalarının istenmesi ve gönderilmesi (`GET /`, `200 OK`); HTTPS, TLS ile şifrelenmiş HTTP'dir | [Ağ Temelleri](TR-Ag-Temelleri) |

## I

| Türkçe terim | İngilizce | Alan | Tanım | Kaynak sayfa |
|---|---|---|---|---|
| ICMP | Internet Control Message Protocol | Ağ | Hata ve durum bildirim protokolü: ulaşılamıyor, süre doldu, yankı (`ping`). "Hedefe ulaşılamıyor" mesajı NRA'daki "tanımıyorum"un karşılığıdır | [Ağ Temelleri](TR-Ag-Temelleri) |
| IP adresi | IP address | Ağ | Uçtan uca geçerli adres; "son hedef kim?" sorusunu yanıtlar, yol boyunca değişmez | [Ağ Temelleri](TR-Ag-Temelleri) |

## İ

| Türkçe terim | İngilizce | Alan | Tanım | Kaynak sayfa |
|---|---|---|---|---|
| İçerikle yönlendirme | Content-based routing | NRA | Tanıma mesajının hedef adresi olmadan, taşıdığı özelliklere göre yönlendirilmesi | [Mimari](TR-Mimari) |
| İnce ayar | Fine-tuning | ÖĞR | Eğitilmiş bir ağın yeni veriyle kısa bir süre daha eğitilmesi | [NRA ve YSA](TR-NRA-ve-Yapay-Sinir-Aglari) |

## K

| Türkçe terim | İngilizce | Alan | Tanım | Kaynak sayfa |
|---|---|---|---|---|
| Kanıt | Evidence | NRA | Kavramın gözlemi arka plana göre ne kadar iyi açıkladığı (log-olabilirlik oranı): `E(c, x) = Σ [log p_c(x_k) − log p_0(x_k)]` | [Mimari](TR-Mimari) |
| Kanonik sahip | Canonical owner | NRA | Bir karşılaşmanın sayıldığı tek düğüm; çift sayımı önler | [Mimari](TR-Mimari) |
| Karşılaşma | Encounter | NRA | Aynı varlığın kesintisiz izlendiği gözlemler; tek bir öğrenme örneği | [Mimari](TR-Mimari) |
| Kavram | Concept (`CONCEPT`) | NRA | Öğrenilmiş, kalıcı kimlikli bir kategori; bir düğümle temsil edilir | [Mimari](TR-Mimari) |
| Kesin arama | Exact regime | NRA | Bütçenin sınırsız, zarfların güvenli olduğu rejim; tam aramayla aynı en iyi adayı verir | [Mimari](TR-Mimari) |
| Kira süresi | Lease time | Ağ | DHCP'nin verdiği adresin geçerlilik süresi | [Ağ Temelleri](TR-Ag-Temelleri) |

## L

| Türkçe terim | İngilizce | Alan | Tanım | Kaynak sayfa |
|---|---|---|---|---|
| LLM | Large Language Model | ÖĞR | Büyük dil modeli; milyarlarca ağırlıkla, internet ölçeğinde metinle "sıradaki sözcük parçasını tahmin etme" görevinde eğitilir | [NRA ve YSA](TR-NRA-ve-Yapay-Sinir-Aglari) |
| Local preference | Local preference | Ağ | BGP'de kurumun dış ağlara hangi çıkıştan çıkılacağına ilişkin tercihi; yüksek olan kazanır | [Ağ Temelleri](TR-Ag-Temelleri) |
| LSA | Link State Advertisement | Ağ | Bağlantı durumu duyurusu; OSPF yönlendiricisinin bağlantılarını duyurduğu kayıt. NRA'daki karşılığı, kavram değişince özetini ebeveynlerine duyurmasıdır | [Ağ Temelleri](TR-Ag-Temelleri) |
| LSR | Link State Request | Ağ | OSPF'te eksik kayıtların istenmesi | [Ağ Temelleri](TR-Ag-Temelleri) |
| LSU | Link State Update | Ağ | OSPF'te istenen kayıtların gönderilmesi | [Ağ Temelleri](TR-Ag-Temelleri) |

## M

| Türkçe terim | İngilizce | Alan | Tanım | Kaynak sayfa |
|---|---|---|---|---|
| MAC adresi | MAC address | Ağ | Her ağ kartına üretimde verilen donanım adresi; yalnızca yerel ağda geçerlidir ve "bir sonraki durak kim?" sorusunu yanıtlar | [Ağ Temelleri](TR-Ag-Temelleri) |
| MED | Multi-Exit Discriminator | Ağ | BGP'de komşu kurumun hangi giriş noktasından girilmesini istediğine ilişkin önerisi; düşük olan kazanır | [Ağ Temelleri](TR-Ag-Temelleri) |
| Merkezsiz | Decentralised | NRA | Hiçbir düğümün ağın tamamını görmediği karar verme biçimi. Bugün donanımı değil mimariyi tanımlar | [Göz, ResNet ve Bellek](TR-Goz-ResNet-ve-Bellek) |
| Metrik | Metric | Ağ | Aynı protokolün sunduğu yollar arasında seçim ölçütü; düşük olan seçilir (yönlendirme tablosunda köşeli parantezdeki ikinci sayı) | [Ağ Temelleri](TR-Ag-Temelleri) |

## N

| Türkçe terim | İngilizce | Alan | Tanım | Kaynak sayfa |
|---|---|---|---|---|
| NAT | Network Address Translation | Ağ | Ağ adresi çevirisi; özel kaynak adresini ve portu dış adresle değiştirir, çeviri tablosu tutar | [Ağ Temelleri](TR-Ag-Temelleri) |
| NRA | Neural Routing Architecture | NRA | Sinirsel Yönlendirme Mimarisi; ağlardaki yönlendirme mantığını öğrenmeye taşıyan deneysel öğrenme mimarisi | [Mimari](TR-Mimari) |

## O

| Türkçe terim | İngilizce | Alan | Tanım | Kaynak sayfa |
|---|---|---|---|---|
| Olay kaydı / olay belleği | Episode / episode memory | NRA | Kavramın en son ne zaman ve hangi sahnede görüldüğünün kaydı; kavram başına en çok 20 kayıt | [Göz, ResNet ve Bellek](TR-Goz-ResNet-ve-Bellek) |
| Origin | Origin | Ağ | BGP'de rotanın BGP'ye nasıl girdiğini gösteren ölçüt | [Ağ Temelleri](TR-Ag-Temelleri) |
| OSPF | Open Shortest Path First | Ağ | Bağlantı durumu protokolü; LSA'larla ortak harita çıkarılır, Dijkstra ile en kısa yol hesaplanır; yönetimsel uzaklığı 110 | [Ağ Temelleri](TR-Ag-Temelleri) |

## Ö

| Türkçe terim | İngilizce | Alan | Tanım | Kaynak sayfa |
|---|---|---|---|---|
| Önizleme resmi | Thumbnail | NRA | Kamera düzeneğinin kavramları ekranda göstermek için ayrı klasörde tuttuğu küçük resim; NRA'nın parçası değildir, tanımada kullanılmaz | [Göz, ResNet ve Bellek](TR-Goz-ResNet-ve-Bellek) |
| Örnek gözlem (etkin örnek) | Active sample | NRA | Düğümün sahip olduğu karşılaşmalardan sayı olarak saklanan, en çok 64 örnek; bölme ya da birleştirme için kullanılır | [Göz, ResNet ve Bellek](TR-Goz-ResNet-ve-Bellek) |
| Özelleşme bağlantısı | Specialisation link | NRA | "B, A'nın daha özel hâlidir" ilişkisi; tanıma grafının parçasıdır, döngü kuramaz | [Mimari](TR-Mimari) |
| Özerk sistem (AS) | Autonomous System | Ağ | BGP'de hangi ağlara kendisi üzerinden ulaşılabileceğini komşularına duyuran ağ birimi (ör. bir kurum ya da servis sağlayıcı); AS yolu, yolun geçtiği özerk sistemlerdir | [Ağ Temelleri](TR-Ag-Temelleri) |

## P

| Türkçe terim | İngilizce | Alan | Tanım | Kaynak sayfa |
|---|---|---|---|---|
| Pekiştirme | Consolidation | NRA | Yapısal değişikliklerin (doğum, birleştirme, `INDEX` kurma ve terfi) sınandığı ve uygulandığı ayrı işlem adımı | [Mimari](TR-Mimari) |
| Port numarası | Port number | Ağ | Taşıma katmanında verinin hedef cihazdaki hangi programa teslim edileceğini belirler (ör. 443) | [Ağ Temelleri](TR-Ag-Temelleri) |

## R

| Türkçe terim | İngilizce | Alan | Tanım | Kaynak sayfa |
|---|---|---|---|---|
| ResNet-50 | Residual Network, 50 layers | ÖĞR | Görüntü tanıma için önceden eğitilmiş 50 katmanlı ağ; düzenekte son katmanı çıkarılmış ve dondurulmuş olarak "göz" görevi görür | [Göz, ResNet ve Bellek](TR-Goz-ResNet-ve-Bellek) |
| RIP | Routing Information Protocol | Ağ | Uzaklık vektörü protokolü; bütün tablosunu komşulara gönderir, ölçütü atlama sayısıdır (en çok 15); yönetimsel uzaklığı 120 | [Ağ Temelleri](TR-Ag-Temelleri) |
| Rota özetleme | Route summarization | Ağ | Arkadaki çok sayıda ağın tek bir özet olarak duyurulması ("`10.20.0.0/16` benim arkamda"). NRA'daki karşılığı zarftır | [Ağ Temelleri](TR-Ag-Temelleri) |

## S

| Türkçe terim | İngilizce | Alan | Tanım | Kaynak sayfa |
|---|---|---|---|---|
| Sahne | Scene | NRA | Birlikte gözlemlenen karşılaşmaların bağlamı | [Mimari](TR-Mimari) |
| Sarmalama | Encapsulation | Ağ | Veri alt katmana inerken her katmanın kendi başlığını eklemesi (HTTP → TCP segmenti → IP paketi → Ethernet çerçevesi) | [Ağ Temelleri](TR-Ag-Temelleri) |
| Sinaps | Synapse | — | Nöronları birbirine bağlayan bağlantı noktası | [Beyin ve Yönlendirme Benzetmesi](TR-Beyin-ve-Yonlendirme-Benzetmesi) |
| Sürekli öğrenme | Continual learning | ÖĞR | Eski bilgiyi unutmadan yeni şeyler öğrenmeyi amaçlayan yöntemler | [NRA ve YSA](TR-NRA-ve-Yapay-Sinir-Aglari) |

## T

| Türkçe terim | İngilizce | Alan | Tanım | Kaynak sayfa |
|---|---|---|---|---|
| Tam arama | Exhaustive search | NRA | Bütün kavramlara tek tek bakan karşılaştırma tabanı; NRA'nın doğruluğu buna göre ölçülür | [Mimari](TR-Mimari) |
| Tanıma eşiği (`T_tanı`) | Recognition threshold | NRA | Bir kavramın "tanındı" sayılması için kanıtın geçmesi gereken, deneyle kalibre edilen değer | [Mimari](TR-Mimari) |
| "Tanımıyorum" | "I don't recognise this" (`NO_MATCH`) | NRA | Hiçbir kavramın tanıma eşiğini geçemeyeceği sınırlarla gösterildiğinde verilen yanıt; ICMP "hedefe ulaşılamıyor" mesajının karşılığı | [Mimari](TR-Mimari) |
| TCP | Transmission Control Protocol | Ağ | Verinin eksiksiz ve sıralı taşınması: el sıkışma, bayt numaraları, onay, yeniden gönderim, pencere | [Ağ Temelleri](TR-Ag-Temelleri) |
| Tek adresli iletim | Unicast | Ağ | Çerçevenin ya da paketin tek bir alıcıya gönderilmesi | [Ağ Temelleri](TR-Ag-Temelleri) |
| Tek sayım | Single counting | NRA | Her karşılaşmanın tek bir kanonik sahipte sayılması ve çok ebeveynli grafta bir torunun bir kez hesaba katılması kuralı | [Mimari](TR-Mimari) |
| TLS | Transport Layer Security | Ağ | Taşıma katmanı güvenliği; sertifika doğrulama, anahtar anlaşması ve şifreleme | [Ağ Temelleri](TR-Ag-Temelleri) |
| traceroute / tracert | traceroute | Ağ | TTL'yi bilerek küçük tutup paketin geçtiği durakları tek tek gösteren komut. NRA'da sorgunun yolunun kaydı bu fikre benzetilir | [Ağ Temelleri](TR-Ag-Temelleri) |
| TTL | Time To Live | Ağ / NRA | Ağda: her yönlendiricide bir azalan, sıfırda paketi attıran yaşam süresi sayacı. NRA'da: sorgunun derinlik sınırı | [Ağ Temelleri](TR-Ag-Temelleri), [Mimari](TR-Mimari) |

## U

| Türkçe terim | İngilizce | Alan | Tanım | Kaynak sayfa |
|---|---|---|---|---|
| UDP | User Datagram Protocol | Ağ | Verinin onay beklenmeden hızlı taşınması; bağlantısız ve onaysız (DNS, ses, görüntü) | [Ağ Temelleri](TR-Ag-Temelleri) |
| Uzaklık vektörü | Distance vector | Ağ | Yönlendiricinin tablosunu komşularına gönderdiği protokol türü (RIP; EIGRP gelişmiş türüdür) | [Ağ Temelleri](TR-Ag-Temelleri) |

## Ü

| Türkçe terim | İngilizce | Alan | Tanım | Kaynak sayfa |
|---|---|---|---|---|
| Üst sınır | Upper bound | NRA | Zarftan hesaplanan, alt ağdaki hiçbir kavramın aşamayacağı kanıt değeri; budama kararı buna göre verilir | [Mimari](TR-Mimari) |

## V

| Türkçe terim | İngilizce | Alan | Tanım | Kaynak sayfa |
|---|---|---|---|---|
| Varsayılan ağ geçidi | Default gateway | Ağ | Hedef kendi ağında değilse paketin teslim edildiği yönlendirici (örnekte `192.168.1.1`) | [Ağ Temelleri](TR-Ag-Temelleri) |
| Varsayılan rota | Default route / gateway of last resort | Ağ | Hiçbir özgül satır uymadığında kullanılan `0.0.0.0/0` rotası | [Ağ Temelleri](TR-Ag-Temelleri) |

## W

| Türkçe terim | İngilizce | Alan | Tanım | Kaynak sayfa |
|---|---|---|---|---|
| Weight | Weight | Ağ | BGP'de yöneticinin ilgili yönlendiricide elle verdiği öncelik (Cisco'ya özgü); yüksek olan kazanır | [Ağ Temelleri](TR-Ag-Temelleri) |

## Y

| Türkçe terim | İngilizce | Alan | Tanım | Kaynak sayfa |
|---|---|---|---|---|
| Yapay sinir ağı (YSA) | Artificial neural network | ÖĞR | Bilginin ağırlıklara dağıldığı, büyük veriyle ve geri yayılımla eğitilen model | [NRA ve YSA](TR-NRA-ve-Yapay-Sinir-Aglari) |
| Yayın | Broadcast | Ağ | Çerçevenin yerel ağdaki bütün cihazlara gönderilmesi; yönlendiricinin ötesine geçmez | [Ağ Temelleri](TR-Ag-Temelleri) |
| Yayın alanı | Broadcast domain | Ağ | Bir yayının ulaşabildiği yerel ağ; her yerel ağ ayrı bir yayın alanıdır | [Ağ Temelleri](TR-Ag-Temelleri) |
| Yerel yönlendirme tablosu | Local routing table | NRA | Düğümün yalnızca kendi çocuklarının özetlerini (zarf kopyalarını) içeren sınırlı tablosu | [Mimari](TR-Mimari) |
| Yol vektörü | Path vector | Ağ | Yolun geçtiği AS'lerin listesini duyuran protokol türü (BGP) | [Ağ Temelleri](TR-Ag-Temelleri) |
| Yönetimsel uzaklık | Administrative distance | Ağ | Aynı ağ birden çok kaynaktan öğrenildiğinde hangisinin tabloya gireceğini belirleyen değer: doğrudan bağlı 0, statik 1, eBGP 20, EIGRP 90, OSPF 110, RIP 120 | [Ağ Temelleri](TR-Ag-Temelleri) |
| Yönlendirici | Router | Ağ | 3. katman cihazı; IP paketinin hedefine göre çıkış kapısını seçer. NRA'daki karşılığı düğümdür | [Ağ Temelleri](TR-Ag-Temelleri) |
| Yönlendirme protokolü | Routing protocol | Ağ | Yönlendiricilerin bildikleri ağları komşularına duyurup tablolarını oluşturduğu protokol (RIP, EIGRP, OSPF, BGP) | [Ağ Temelleri](TR-Ag-Temelleri) |
| Yönlendirme tablosu | Routing table | Ağ | "Belirtilen ağa gidecek paketi belirtilen komşuya gönder" satırlarından oluşan tablo (`show ip route`) | [Ağ Temelleri](TR-Ag-Temelleri) |

## Z

| Türkçe terim | İngilizce | Alan | Tanım | Kaynak sayfa |
|---|---|---|---|---|
| Zarf | Envelope | NRA | Bir düğümün altındaki bütün kavramların parametrelerini kapsayan ve ebeveynine duyurulan özet; güvenli üst sınır bundan hesaplanır. Ağdaki rota özetinin karşılığı | [Mimari](TR-Mimari) |

## Ayrıca bakınız

- [[Ağ Temelleri|TR-Ag-Temelleri]]
- [[Mimari|TR-Mimari]]
- [[NRA ve Yapay Sinir Ağları|TR-NRA-ve-Yapay-Sinir-Aglari]]
- [[Göz, ResNet ve Bellek|TR-Goz-ResNet-ve-Bellek]]
- [[Şartname ve Değişmezler|TR-Sartname-ve-Degismezler]]
- [[SSS|TR-SSS]]
- [[Kaynaklar|TR-Kaynaklar]]
