# NRA v0.1 — 150 mimari sorunun kod üzerinden yanıtı

İnceleme tarihi: 17 Kasım 2026. Kapsam: bu klasörün üstündeki `nra` paketinin mevcut uygulaması ve `demo_webcam` kamera katmanı. Amaç, uygulanmış davranışı açıklamaktır. Tasarım önerisi, başka sistemlerle karşılaştırma ve gerçek nesne tanıma doğruluğu değerlendirmesi içermez.

Bu belge kaynak incelemesi ile çalıştırılmış deneyleri ayırır. 135–150 numaralı yanıtların kayıtları `scenario_traces.json`, yeniden üretim programı `trace_scenarios.py` içindedir. Doğal öğrenme akışları, elle başlangıç grafı kurulan deneyler ve sentetik görüntü özellikleri açıkça belirtilmiştir. Gerçek kamera görüntüsü bu deneylerde kullanılmadı. Kullanıcının `goz_durum.pkl` dosyası yüklenmedi veya değiştirilmedi. Kaynakların SHA-256 değerleri deney kaydındadır.

**Terimler ve parametre kapsamı**

`x`: gözlem; `K`: gözlenen boyutlar; `p_c`: kavramın öngörü dağılımı; `p_0`: BACKGROUND öngörüsü; `E(c,x)`: doğal logaritma biriminde kanıt. `own(c)`: exclusive istatistikler; `agg(c)`: kavramın benzersiz alt ağındaki exclusive istatistiklerin toplamı. ENTRY bir kavram değildir. Bir gözlemin kanonik sahibi, öğrenmede doğrudan sayıldığı tek düğümdür.

| Parametre | Çekirdek `Config()` | Yeni kamera/demo örneği |
|---|---:|---:|
| Doğum önseli ağırlığı κ | 4 | 0,05 |
| Aday kümesinin asgari büyüklüğü | 10 | 6 |
| İleri deneme asgari sayısı | 30 | 8 |
| Deneme penceresi | 400 | 80 |
| Pekiştirme aralığı | 50 | 4 |
| Yapısal bekleme süresi | 1000 | 20 |
| Yeni havuz kaydı / kümeleme | 10 | 2 |
| Eşzamanlı aday kotası | 8 | Göz: 64; eski demo: 8 |
| Çözülememiş kayıt zaman aşımı | 2000 | 200 |
| Yapısal kontrol | cheap | full; 4 rastgele prob |

Ortak değerler: `T_recog=6`, `s_min=1.5`, `delta_descend=1`, `delta_split=0.05`, iki birleşme kazanç eşiği `0.02`, TTL `64`, başlangıç/azami sorgu bütçesi sonsuz, yönlendirme kapasitesi `8`, giriş kısayol kotası `2`, örnek kotası `64`, çözülememiş kayıt kotası `32`, olay kotası `20`, ilk olay yuvası `3`. Diskten yüklenen bir nesne kendi kaydedilmiş yapılandırmasını taşıyabilir; tablo yeni oluşturulan nesneler içindir. Kaynak: `nra/config.py:Params`, `Impl`, `core.py:DEMO_PARAMS`, `goz_core.py:GOZ_PARAMS`.

**1–10. Düğüm mimarisi ve yaşam döngüsü**

**1. CONCEPT yalnızca veri mi tutar, kendi algoritmaları var mı?**

`ConceptNode` esas olarak durum nesnesidir: kurucusu ve `prototypes` özelliği vardır; çalışan iş parçacığı veya kendi olay döngüsü yoktur. Kavrama ait hesaplar modül fonksiyonlarında yapılır: `handle_recognize` kanıt/alt dal raporu üretir; `State.predictive` dağılımı türetir; `learn` istatistikleri günceller. Dolayısıyla kavrama özgü işlem vardır, fakat onu çağıran merkezi simülasyon yürütücüsüdür. `prototypes`, ayrı örnek vektörleri listesi değil, aggregate+prior modelini işaretleyen tek bileşenlik tanımdır. Kaynak: `nra/graph.py:ConceptNode`, `nra/recognition.py:handle_recognize`.

**2. Oluşturma kararını hangi bileşen verir?**

Üretim akışında `System.consolidate` kararları koordine eder. `decide_candidates`, adayın etkinleşme koşulunu değerlendirir; `activate` kavramı kurar. Yeni üst kavram için `decide_promotions` ve `apply_promotion` ayrı yoldur. `INDEX` oluşturulmasına yönlendirme tablosunun kapasite taşması karar verir. `ENTRY`, `State.__init__` sırasında tek seferde oluşturulur. Adaya kimlik verilmesi ile etkin kavramın `state.nodes` içine alınması farklı olaylardır. Kaynak: `nra/system.py:consolidate`, `nra/indexing.py:_fix_overflow`.

**3. Yeni kavram oluşturulurken fonksiyonların sırası nedir?**

Aday önerisi: `consolidate → propose_candidates → refresh_pool → hard_em → host_models → prior_from_predictive → _items_stats → new_concept_id → Candidate`. Sonraki uygun gözlemler: `_shadow_hook → observe_candidates → Candidate.observe`. Kabul: `consolidate → decide_candidates → transaction → activate → new_concept → ConceptNode → ids.activate → üye istatistiklerini taşı → place_in_routing → compute_envelope → insert_record → propagate_envelopes → check_structural → yeni state yayımla`. Üye aktarımı her aday için ayrı yapılır; terfi farklı akıştır (118–119). Kaynak: `nra/candidates.py`, `nra/system.py:transaction`.

**4. Başlangıç istatistikleri nasıl hesaplanır?**

Kurucuda iki istatistik nesnesi de sıfırdır. Etkinleştirmede adayın ilk küme üyelerinin nicemlenmiş `xq` ve `mask` değerleri `exclusive_stats.add` ile eklenir. Çocuğu henüz olmadığından `aggregate_stats=exclusive_stats.copy()` olur. Önemli ayrıntı: adayın deneme sürecinde gördüğü bütün sonraki gözlemler veya `cand.cand.stats` topluca devralınmaz; yalnızca `cand.members` taşınır. Terfide ise yeni kavramın exclusive sayısı sıfır kalır, aggregate mevcut üye alt ağlarının tek sayımlı birleşimidir. Kaynak: `nra/candidates.py:activate`, `nra/promotion.py:apply_promotion`.

**5. birth_prior, exclusive_stats ve aggregate_stats arasındaki matematiksel ilişki nedir?**

`agg(c)=Σ own(v)`; toplam `v ∈ {c} ∪ descendants(c)` benzersiz düğümleri üzerinden alınır. Prior bu toplama eklenen gerçek gözlem değildir. Model `posterior_predictive(birth_prior, aggregate_stats)` ile türetilir. Bir sürekli boyut için, nicemleme adımı r olmak üzere `n=stats.n`, `S1=r·s1`, `S2=r²·s2`, `x̄=S1/n`:

```text
λn = λ0+n
μn = (λ0 μ0+S1)/(λ0+n)
an = a0+n/2
bn = b0 + (S2−S1·x̄)/2 + λ0 n (x̄−μ0)²/[2(λ0+n)]
ν = 2an
s² = bn(λn+1)/(an λn)
```

`n=0` durumunda kod sıfır katkıyı güvenli biçimde işler; yuvarlama nedeniyle negatif olabilecek merkezî kare toplamı sıfırla kırpılır. İkili boyutta `q=(α0+birlerin sayısı)/(α0+β0+n)` olur. Aday önerildiği andaki ev sahibi öngörüsünün konumu μ, ölçeği s, ikili olasılığı q ise `μ0=μ, λ0=κ, a0=κ/2, b0=κs²/2, α0=κq, β0=κ(1−q)` alınır; bu prior aday kabul edilince korunur. Terfi yolunda ise yeni kavramın prior'ı kabul anındaki sahipten alınır. Bu dönüşüm ebeveyn dağılımının birebir kopyası değildir: önselin kendi Student-t ölçek karesi `s²(κ+1)/κ` olur. Kaynak: `nra/model.py:prior_from_predictive`, `posterior_predictive`, `nra/structure.py:union_stats`.

**6. Çok ebeveynli yapıda çift sayım nasıl önlenir?**

Güncelleme kümesi `U={sahip} ∪ ancestors(sahip)` bir kümedir. Her düğüme bir kere aggregate katkısı, yalnızca sahibine exclusive katkı verilir. Yapısal yeniden hesaplamada çocukların aggregate değerleri körlemesine toplanmaz; benzersiz torunların exclusive değerleri toplanır. Örneğin R→A,B ve A,B→C yapısında C'ye bir gözlem verilirse R,A,B,C aggregate sayaçları birer artar; R iki artmaz. Kaynak: `nra/learning.py:apply_stats`, `nra/structure.py:union_stats`; çalıştırılmış örnek: 146.

**7. ENTRY altında mı mevcut kavram altında mı doğacağı nasıl seçilir?**

Adayın üretildiği havuz `host` alanını belirler. `ENTRY.pool` kümesi kök adayını; bir kavramın `active_sample` kümesi o kavramın alt kavram adayını üretir. Kabul anında ev sahibi ENTRY ise anlamsal ebeveyn listesi boştur ve girişten yönlendirme eklenir. Diğer durumda tek başlangıç ebeveyni host'tur. Yeni aday bütün grafı tarayıp en benzeyen ebeveyni ayrıca seçmez. Kaynak: `nra/candidates.py:propose_candidates`, `activate`.

**8. Sonradan başka ebeveyne taşınabilir mi?**

Her gözlemde çalışan bağımsız bir yeniden ebeveyn seçme algoritması yoktur. Fakat terfi, `P→j` bağlantısını `P→C→j` yapar; birleşme de ebeveyn ve çocukları yaşayan kavrama bağlar. Böylece aynı kavram kimliğinin ebeveyn kümesi değişebilir. Dizin düğümlerinin araya girmesi ise yalnızca yönlendirme yolunu değiştirir, anlamsal ebeveyni değiştirmez. Kaynak: `nra/promotion.py:apply_promotion`, `nra/merge.py:apply_merge`.

**9. Özellik dağılımı zamanla ne kadar değişebilir?**

Ortalama, ölçek ve ikili olasılıklar yeni atanmış gözlemlerle tekrar hesaplanır. Başlangıç konumuna olan uzaklığı sınırlayan bir kural yoktur. Eski istatistikler normal öğrenmede silinmediği için yeni verinin etkisi mevcut sayım büyüdükçe azalır; sabit prior'ın göreli etkisi de azalır. Atama taşıma ve birleşme toplu değişimler yaratabilir. Kamera girişinde değerler ayrıca ±15'e kırpılır; bu çekirdeğin genel dağılım sürüklenme sınırı değildir. Kaynak: `nra/model.py:posterior_predictive`, `goz_core.py:_scale`.

**10. Düğüm bütün geçmiş gözlemlerinden bağımsız yaşayabilir mi?**

Ham örnekleri havuzdan çıkmış olsa da yeterli istatistikler durduğu için kavram yaşamaya devam eder. Veri nesnelerinin tek tek tutulması zorunlu değildir. Ancak dağılım bu özetlere ve prior'a bağlıdır. Exclusive sayısı sıfır olan bir üst kavram, alt kavramlarının aggregate katkısıyla var olabilir; terfi böyle başlar. Etkin kavram için “örnek kalmadı” veya “uzun süredir kullanılmadı” gerekçesiyle otomatik silme kuralı yoktur. Kaynak: `nra/graph.py:ConceptNode`, `nra/memory.py:Reservoir`.

**11–24. Sinaps benzeri bağlantı mekanizması**

**11. Yeni bağlantıyı tam olarak hangi olay tetikler?**

Tek bir evrensel tetikleyici yoktur. Özelleşme: kavram doğumu, terfi veya birleşme. Yönlendirme: kavram yerleştirme, dizin bölme/daraltma ve zarf yayını. Çağrışım: `close_scene` içinde iki farklı etkin kanonik sahibin aynı kapanan sahnede bulunması. Kısayol: pekiştirmede kullanım istatistiklerinin `maintain_shortcuts` koşullarını sağlaması. Sadece iki düğümün sorgu sırasında ziyaret edilmiş olması bu işlemleri tetiklemez. Kaynak: `nra/structure.py:new_concept`, `nra/learning.py:close_scene`, `nra/system.py:maintain_shortcuts`.

**12. Yeni düğüm hangi mevcut düğümlere bağlanır?**

Adaydan doğan kavram host'a, kökse ENTRY yönlendirmesine bağlanır. Başlangıçta bütün benzer kavramlara bağlantı açılmaz. Terfiyle doğan kavram dizindeki üyelere ebeveyn olur ve dizinin kavram sahibine çocuk olur. Çağrışımlar daha sonraki kapanan sahnelerin sahip kümelerinden oluşur; aday kümesinin eski sahneleri doğumda geriye dönük çağrışım olarak yeniden oynatılmaz. Kaynak: `nra/candidates.py:activate`, `nra/promotion.py:apply_promotion`.

**13. Bağlantı öncesinde hangi benzerlik/uygunluk hesaplanır?**

Bağlantı türüne göre değişir. Özelleşmede adayın ev sahibi modeline karşı ileriye dönük karışım kazancı; terfide diğer üyelerden öğrenilen modelin her üyeyi açıklama kazancı sınanır. Dizin yerleştirmede zarf büyümesini en az artıran grup seçilir. Çağrışım açmak için vektör benzerliği veya lift eşiği aranmaz, aynı sahnede sahip olarak bulunmak yeterlidir. Kısayolda benzerlik yerine kullanım ve başarı sayaçları vardır. Formüller: 29–31, 51, 113 ve 118.

**14. Bağlantı sayısı sınırlı mı?**

Doğrudan yönlendirme tablosu kapasitesi 8'dir. ENTRY için zorunlu kayıtlara 6, kısayollara 2 yer ayrılır. Daha fazla anlamsal çocuk INDEX'lerle taşınabilir. `semantic_parents`, `semantic_children` ve `association_out` sözlüklerine aynı 8 bağlantı sınırı uygulanmaz; bunlar için kodda genel sabit derece kotası yoktur. Dolayısıyla yönlendirme tablosunun sınırlı olması bütün düğüm belleğinin sabit olduğu anlamına gelmez. Kaynak: `nra/config.py:Params`, `nra/graph.py:ConceptNode`, `nra/invariants.py:check_inv4`.

**15. Bağlantı gücü nasıl temsil edilir?**

Özelleşme, çağrışım ve kısayol için `LinkCounter(trials, successes)` kullanılır. Beta önseliyle ortalama `p̂=(successes+α)/(trials+α+β)`; varsayılan α=β=1'dir. Her bağlantı türünde deneme ve başarının anlamı farklıdır. Yönlendirme kaydı ise böyle bir ağırlık değil, hedef kimliği ve zarf taşır. Arama dal sırası bağlantı ortalamasına değil sorguya özgü üst sınıra göre belirlenir. Kaynak: `nra/graph.py:LinkCounter`, `nra/envelope.py:EnvTable`.

**16. Güçlenmenin matematiksel koşulları nelerdir?**

Bir deneme başarıyla biterse t→t+1, s→s+1 ve posterior ortalama artar. Çağrışım A→B için deneme A'nın bulunduğu kapanan sahne, başarı B'nin de o sahnede bulunmasıdır. Özelleşme A→B için B alt ağına atanan gözlemde `p_(A\B)` modelinin arka plana karşı kanıtı `>0` ise başarıdır; model `A.aggregate−B.aggregate` ve A'nın prior'ıyla kurulur. Kısayolda kullanım denemedir; en iyi sonuç hedefin kendisi/torunuysa başarıdır. Kaynak: `nra/learning.py:_spec_success`, `learn`, `close_scene`.

**17. Aynı anda etkinleşen iki düğüm doğrudan bağlanır mı?**

“Etkinleşme” burada önemli: aynı sorguda ziyaret edilmek veya yüksek kanıt üretmek doğrudan çağrışım açmaz. İki farklı kavram ayrı karşılaşmaların kanonik sahipleri olarak aynı sahnenin kümesine girerse sahne kapandığında iki yönlü çağrışım sayaçları açılır. Tek gözlemin birçok atasını güncellemesi, bu ataları otomatik sahne arkadaşı yapmaz. Kaynak: `nra/learning.py:learn`, `entry_scene`, `close_scene`.

**18. Farklı zamanlarda etkinleşenler arasında ilişki kurulabilir mi?**

Aynı `scene_id` altında kaydedilmişlerse evet; zaman damgalarının eşitliği veya zaman farkı eşiği aranmaz. Farklı sahnelerde görülmeleri tek başına A→B çağrışımına neden olmaz. Kodda “A'dan birkaç saniye sonra B gelir” sıralı geçiş öğrenmesi yoktur. Hiyerarşik ilişki ise zaman yakınlığından ayrı, aday/terfi/birleşme süreçleriyle kurulabilir. Kaynak: `nra/learning.py:entry_scene`, `close_scene`.

**19. Aynı sahnede bulunmak yeterli mi?**

İki farklı yaşayan kavramın sahnenin kanonik sahip kümesinde bulunması ve sahnenin kapatılması çağrışım açmaya yeterlidir. Kamera görüntüsünde fiziksel olarak bulunmaları tek başına yeterli değildir: NRA'nın o nesneleri ilgili sahipler olarak kaydetmesi gerekir. ENTRY'ye atanmış bilinmeyenler kavram arkadaşı listesine girmez. Aynı sahnede tekrar eden sahipler tekilleştirilir. Kaynak: `nra/learning.py:close_scene`.

**20. Bağlantılar nasıl zayıflar?**

Çağrışım A→B'de A bulunan fakat B bulunmayan yeni sahne, yalnızca deneme sayısını artırır ve koşullu olasılığı düşürür. Başarısız özelleşme/kısayol denemelerinde de aynı durum olur. Bağlantı kullanılmadığında sırf duvar saati geçti diye sayaç azaltılmaz. Yeni genel sahne sayımları lift'i değiştirebilir; bu değişim koşullu olasılığın düşmesiyle aynı şey değildir. Kaynak: `nra/learning.py:learn`, `close_scene`, `nra/recall.py:lift_lcb`.

**21. Bağlantı silinmesi düğüm istatistiklerini etkiler mi?**

Kısayol veya yalnızca dizin bağlantısının kaldırılması kavramın öğrenilmiş özellik istatistiklerini azaltmaz. Anlamsal yapının birleşme/terfiyle değiştirilmesi alt ağ üyeliğini etkileyebilir; ilgili aggregate değerleri tek sayımlı olarak korunur veya yeniden hesaplanır. Çağrışım sayacı, özellik `n/s1/s2` sayaçlarından ayrıdır. “Her kenar silinince öğrenme silinir” şeklinde genel bir kural yoktur. Kaynak: `nra/indexing.py:remove_record`, `nra/merge.py:apply_merge`.

**22. Anlamsal ve çağrışım bağlantıları birbirine dönüşebilir mi?**

Doğrudan dönüşüm uygulanmamıştır. Yüksek lift bir çağrışımı otomatik ebeveyn-çocuk ilişkisi yapmaz. Terfi yönlendirme dizininden ortak üst kavram üretir; birleşmede çağrışım bağlamı kararın ikinci kanalını etkileyebilir. Bunlar çağrışım kenarının tür değiştirmesi değildir. Kaynak: `nra/promotion.py`, `nra/merge.py`.

**23. Doğrudan bağlı olmadığı başka düğümle ilişki keşfedebilir mi?**

Evet, daha önce bağlantısı olmayan iki sahip aynı sahnede buluşunca çağrışım açılır. Aynı sorguda birbirine rakip olan kavram çifti birleşme önerisine aday olabilir. `DIRECT` hatırlama birkaç halka boyunca mevcut çağrışım yollarını izleyebilir; bu keşif yeni doğrudan kenar yazmaz. Hiçbir ortak gözlem/bağlam veya yapısal süreç olmadan bütün düğüm çiftlerini düzenli karşılaştıran genel bir ilişki keşfi yoktur. Kaynak: `nra/learning.py`, `nra/recall.py:_direct`.

**24. Yanlış bağlantı nasıl anlaşılır?**

Sistemde bağlantının dış dünyadaki doğruluğunu bilen bir etiket bulunmaz. Kısayol başarısı ölçülür ve düşükse kaldırılır. Çağrışımın beklenen sıklığın üzerinde olup olmadığı lift/LCB ile raporlanır; otomatik yanlış-kenar silme eşiği yoktur. Özelleşme sayacı bağın istatistiksel desteğini izler fakat zayıf sayaç tek başına ebeveyn-çocuk kenarını budamaz. Yapısal kontroller döngü, erişilemezlik ve sayım tutarsızlığı gibi biçimsel sorunları yakalar; anlamsal doğruluğu ölçmez. Kaynak: `nra/system.py:maintain_shortcuts`, `nra/invariants.py`.

**25–38. Yeni kavramın öğrenilmesi**

**25. Tamamen bilinmeyen ilk gözlemde hangi fonksiyonlar çalışır?**

`System.observe → observation → Observation.from_record → schema.quantize → Snapshot → recognize → run_query → QueryState.start/result → select_result → learn → zone_of → _shadow_hook → entry.pool.add → entry.episodes.add → background.update → audit.append`. Boş grafın dalı yoktur; sonuç `NO_MATCH`, öğrenme durumu `unexplained`, sahibi ENTRY'dir. `since_consolidation` artırılır; ilk gözlem demo aralığı olan 4'e ulaşmadığı için otomatik pekiştirme olmaz. Ayrıntılı çağrı kaydı 135'tedir.

**26. İlk gözlem neden hemen kavram olmaz?**

Aday üretimi asgari küme büyüklüğü, en az iki farklı sahne, yeterli yeni havuz kaydı ve örnek içi kazanç koşullarına bağlıdır. Daha sonra ileriye dönük deneme gerekir. İlk kayıtta bu şartlar sağlanmaz. Gözlem bunun yerine giriş havuzunda ve genel istatistiklerde temsil edilir. Bu bir zaman gecikmesinden ziyade veri ve karar koşullarıdır. Kaynak: `nra/candidates.py:propose_candidates`, `decide_candidates`.

**27. Aday oluşumu için asgari kanıt nedir?**

Havuzda en az `n_candidate` kayıt, son kümelemeden beri `cluster_min_new` yeni kayıt, boş küresel/host aday kotası gerekir. Tazeleme ve mevcut adaylara ayrılmış üyelerin çıkarılmasından sonra seçilen kümede yine en az `n_candidate` ve en az iki sahne bulunmalıdır. Küme modeli ile host modeli arasındaki üyeler üzerinde ortalama log yoğunluk farkı `>cluster_min_gain=1` olmalıdır. Demo için 6 üye yeterlilik alt sınırıdır; otomatik oluşma garantisi değildir. Kaynak: `nra/candidates.py:propose_candidates`.

**28. Benzer gözlemler hangi ölçütle aynı kümeye alınır?**

Hard-EM her gözlemi, karışım ağırlığı dahil log yoğunluğu en yüksek bileşene sert atar. Sürekli özelliklerde diyagonal Gauss, ikili özelliklerde Bernoulli kullanılır; bilinmeyen boyutlar dışlanır. Başlatma, arka plan ölçeğine bölünmüş sürekli özelliklerde ortak bilinen boyutların karesel uzaklığına dayanır. Bu kümeleme ailesi, tanımada kullanılan Student-t öngörü ailesiyle aynı değildir. Kaynak: `nra/candidates.py:_fit_hard_em`.

**29. Hard-EM'nin girdileri, hesapları ve çıktıları nelerdir?**

Girdiler: havuzun `PoolItem` kayıtları, özellik şeması, arka plan ölçekleri, bileşen üst sınırı, yineleme sayısı ve tohumlu RNG. ENTRY'de K≤6, kavramda K≤3 denenir. Sürekli boyutlarda ortalama/varyans, ikililerde `(1+birler)/(2+bilinenler)`, bileşen ağırlığında küme oranı kullanılır. Varyans tabanı `(0.05·bg_scale)²`'dir. Etiketler değişmeyince durur; döngü `range(iters+1)` olduğundan varsayılan 12 için en çok 13 turdur.

Her K için amaç `L=Σ_i max_j(log π_j+log p_j(x_i))`; seçim puanı `L−0.5·(2Dc+Db+1)·K_eff·log n`'dir. En yüksek puanlı etiketleme seçilir. Çıktı, gözlem üyelerinin kümelere ayrılmış listeleridir. Başlangıç merkezleri yalnız sürekli boyutlardan seçildiği için tamamen ikili şemada merkez seçimi erken tek merkezde kalabilir; kodun uygulanmış başlatması budur. Kaynak: `nra/candidates.py:hard_em`, `_fit_hard_em`.

**30. Adayın mevcut kavramdan farklılığı nasıl hesaplanır?**

Salt merkez uzaklığı kullanılmaz. Aday, “host tek model olarak kalsın” seçeneğine karşı “aday+geri kalan” karışımının tahmin kazancıyla sınanır. Her uygun yeni gözlemde güncellemeden önce:

```text
π = c_cand / (c_cand+c_rest)
g_t = log[π p_cand(x_t)+(1−π)p_rest(x_t)] − log p_host(x_t)
G = (Σ g_t)/N
```

Ağırlıklı log olasılığı yüksek bileşen gözlemi öğrenir; eşitlikte rest seçilir. Başlangıçta `c_cand=üye sayısı`, `c_rest=max(host.count−üye sayısı,1)` alınır. Host karşılaştırma modeli de aynı gözlemi öğrenir. Gözlem aday üyesi olmak zorunda değildir; host ENTRY ise bütün sonraki gözlemler, kavramsa host güncelleme kümesinde olanlar sınamaya girer. Kaynak: `nra/candidates.py:Candidate.observe`, `observe_candidates`.

**31. Başarı için hangi eşikler aşılmalıdır?**

`decide_candidates`: host geçerliyse `N≥n_min` ve `G>delta_split=0.05` kabul koşuludur. Çekirdekte N≥30, demoda N≥8. Karar pekiştirme anında uygulanır. Kabul kontrolü pencere kontrolünden önce gelir; aynı kontrolde başarı koşulunu sağlayan aday, N pencereye ulaşmış olsa da kabul edilir. Başarı yoksa `N≥trial_window` emeklilik doğurur. Adayın N'si uygun gözlem sayısıdır, duvar saati veya bütün sistem gözlem sayısı değildir. Kaynak: `nra/candidates.py:decide_candidates`.

**32. Reddedilen adayın gözlemlerine ne olur?**

Aday nesnesi `state.candidates` içinden çıkarılır, kimliği `RETIRED` olur; karar günlüğü kazanç, deneme ve kullanılan gözlem kimliklerini saklar. Küme üyeleri aday önerildiğinde host havuzundan çıkarılmadığı için ret işlemi bunları topluca silmez veya istatistiklerini geri almaz. Ancak havuzdaki kopyalar bu arada reservoir/tazeleme politikasıyla çıkmış olabilir. Adayın gölge modelleri üretim kavram istatistiği değildi. Kaynak: `nra/candidates.py:retire`, `propose_candidates`.

**33. Reddedilmiş aday yeniden oluşabilir mi?**

Benzer üyeler gelecekte yine bir küme oluşturabilir; reddedilen özellik örüntüleri için kalıcı kara liste yoktur. Yeniden kümeleme tetikleri ve kotalar tekrar sağlanmalıdır. Yeni aday eski `RETIRED` kimliğini kullanmaz, yeni `CONCEPT_n` kimliği alır. Aday üretim fonksiyonunda genel bir host cooldown kontrolü yoktur; cooldown'ın bulunduğu diğer yapısal süreçlerle karıştırılmamalıdır. Kaynak: `nra/candidates.py:propose_candidates`, `nra/ids.py:IdRegistry`.

**34. Yeni kavram doğunca eski kavram istatistikleri nasıl etkilenir?**

Host kavramsa üyeler onun exclusive istatistiklerinden çıkarılıp çocuğun exclusive istatistiklerine eklenir. Host'un aggregate değeri değişmez: aynı gözlemler artık kendi yerine alt kavramında temsil edilir. Host'un atalarının aggregate toplamı da değişmez. Kök doğumunda üyeler ENTRY atamasından yeni kavrama taşınır; BACKGROUND tekrar artırılmaz. Audit sahipleri güncellenir. Geçmiş sahne/çağrışım sayaçları doğumda yeniden oynatılmaz. Kaynak: `nra/candidates.py:activate`.

**35. Sonradan başka kavramın alt kavramına dönüşebilir mi?**

Evet, bir INDEX'in terfisi mevcut kök/çocukların üstüne yeni ortak kavram yerleştirebilir. Birleşme, yaşayan kavrama diğer kavramın ebeveynlerini kazandırabilir. Fakat sırf yeni bir benzer kavram ortaya çıktı diye çalışan genel bir otomatik ebeveyn arama/taşıma adımı yoktur. Kimliğin korunması ile anlamsal ebeveynin korunması ayrı şeylerdir. Kaynak: `nra/promotion.py:apply_promotion`, `nra/merge.py:apply_merge`.

**36. Farklı açılarda tek kavram mı çok kavram mı oluşur?**

NRA nesnenin fiziksel kimliğini veya kamera açısını bilmez. Vektörler aynı dağılımla yeterince açıklanırsa tek kavramda birikebilir; açıklanmaz veya ayrıştırma kazançlıysa kök/alt kavram adayları doğabilir. “Bir fiziksel nesne = bir NRA düğümü” kuralı yoktur. Görsel belleğin aynı kullanıcı adına örnek toplaması ayrı bir mekanizmadır. Doğal sayısal deneyde iki kaynak kümeden beş etkin kavram oluşması da bu ayrımı somutlaştırır (150).

**37. Farklı özellikler ayrı alt kavram olabilir mi?**

Özelliklerin oluşturduğu farklı gözlem grupları alt kavram olabilir. Ancak aday keşfi tam gözlem vektörlerini kümeler; “bu düğüm yalnız renk, şu düğüm yalnız şekil” diye boyut seçen veya faktörleştiren bir algoritma yoktur. Alt kavram yine aynı şemada bir dağılımdır. Renk/şekil için ayrı girişler veya maskeler verilmesi olası bir kullanım olur, mevcut kamerada kendiliğinden yapılan bir ayrıştırma değildir. Kaynak: `nra/candidates.py:hard_em`.

**38. Yanlış atama sonradan düzeltilebilir mi?**

Sınırlı ölçüde. `unresolved` içinde kalan kayıtlar pekiştirmede yeniden aranır. Güçlü sonucun sahibi eski sahibinden farklıysa `move_assignment` istatistik katkısını taşır. Aday doğumu da belirli küme üyelerini host'tan çocuğa taşır. Buna karşılık güçlü kabul edilmiş bütün eski gözlemleri düzenli olarak yeniden etiketleyen genel tarama yoktur; audit günlüğünün tamamı bunun için kullanılmaz. Gözlem unresolved kotası/zaman aşımıyla atıldıysa bu yeniden denetim yolu da kalmaz. Kaynak: `nra/system.py:audit_unresolved`, `nra/structure.py:move_assignment`.

**39–48. Bilginin temsil edilmesi**

**39. 64 boyutun her biri NRA için ne ifade eder?**

Her biri şemadaki bir sürekli ölçümdür; NRA bunların görüntüde hangi nesne parçasına karşılık geldiğini bilmez. Kamera katmanı bunları sabit izdüşüm ve standartlaştırmayla üretir; arayüz `g01…g64` diye adlandırır. Boyutlara insan tarafından okunabilir renk/şekil anlamları atanmamıştır. Şema genel olarak sürekli/ikili tür, çözünürlük ve sürüm taşır. Kaynak: `goz.py:Eye.reduce`, `goz_core.py:status`, `nra/schema.py:FeatureSchema`.

**40. Özellikler arası ilişkiler öğreniliyor mu?**

Kavram içindeki sürekli boyutlar için kovaryans matrisi, ikili boyutlar için ortak olasılık tablosu öğrenilmez. Her boyut ayrı istatistik taşır. Kavramların kendileri ve birlikte görülmeleri arasındaki ilişkiler graf düzeyindedir; bunlar vektör boyutlarının korelasyonu değildir. ResNet temsilinde zaten bulunabilecek ilişkiler, NRA'nın yeni korelasyon parametreleri öğrendiği anlamına gelmez. Kaynak: `nra/stats.py:SuffStats`, `nra/model.py:logpdf_parts`.

**41. Koşullu bağımsızlık hangi hesapları etkiler?**

Kavram yoğunluğu boyut yoğunluklarının çarpımı, log yoğunluğu toplamıdır. Kanıt hesabı, aday/gölge modeller, birleşmenin görünüm kanalı ve terfi bu model ailesini kullanır. Zarf üst sınırı da boyut başına güvenli sınırların toplamıyla kurulur. Hard-EM ayrı bir model ailesi kullansa da diyagonal Gauss+bağımsız Bernoulli varsayımındadır. Model parametrelerinde boyutlar arası çarpım/korelasyon terimi tutulmaz. Kaynak: `nra/model.py`, `nra/envelope.py`, `nra/candidates.py:_fit_hard_em`.

**42. En ayırt edici özellikler nasıl tespit edilir?**

Üretim kodunda özellik seçimi veya önem sıralaması yapan ayrı adım yoktur. `logpdf_parts` boyut başına katkıyı hesapladığı için `e_k=log p_c(x_k)−log p_0(x_k)` ayrıştırması teknik olarak elde edilebilir; iki kavramı ayırmak için `log p_A(x_k)−log p_B(x_k)` karşılaştırılabilir. Ancak mevcut çıktı bunları “en belirleyici özellikler” listesine dönüştürmez; boyutlar için öğrenilmiş dikkat ağırlığı da yoktur. Kaynak: `nra/model.py:logpdf_parts`, `evidence`.

**43. Renk ve şekil bağımsız kavramlar olarak temsil edilebilir mi?**

Çekirdek ayrı kavram düğümlerini temsil edebilir; fakat kameranın 64 boyutunu otomatik renk ve şekil bileşenlerine ayırmıyor. Mevcut öğrenme, bütün vektörün gözlem kümelerinden kavram kurar. Bu yüzden “kırmızılık” ve “yuvarlaklık” düğümlerinin nesneden ayrı doğacağını söyleyemeyiz. Aynı şemada böyle gözlem grupları oluşursa düğümler doğabilir, fakat semantik anlamlandırma ayrıca garanti edilmez. Kaynak: `nra/candidates.py:propose_candidates`.

**44. Ortak özellik paylaşan iki kavram arasında ne olur?**

Ortak bir özellik tek başına doğrudan kenar açmaz. Yüksek ortaklık yakın kanıtlar/rakiplik üretebilir; yapısal koşullarla birleşme veya ortak üst kavram terfisi mümkün olabilir. Aynı sahnede sahip olarak bulunurlarsa çağrışım oluşur. Yalnızca “ikisi de kırmızı” bilgisiyle özel bir ortak-özellik kenarı üreten mekanizma uygulanmamıştır. Kaynak: `nra/learning.py:learn`, `nra/merge.py:propose_merges`, `nra/promotion.py`.

**45. Farklı vektörler aynı kavrama atanınca dağılım nasıl güncellenir?**

Gözlenen her boyutta `n+=1`, `s1+=xq`, `s2+=xq²`; toplam karşılaşma `count+=1` olur. Aynı işlemler sahibin aggregate'ine ve benzersiz atalarına uygulanır. `_pred` geçersizleştirilir; sonraki talepte 5. yanıttaki posterior yeniden türetilir. Gözlenmeyen boyutun n/s1/s2 değerleri değişmez; `count` yine bir artar. Her vektör için yeni bir prototip bileşeni açılmaz. Kaynak: `nra/stats.py:SuffStats.add`, `nra/learning.py:apply_stats`.

**46. Genel ve alt kavrama özgü özellikler nasıl ayrılır?**

Ayrı boyut listeleriyle değil, farklı gözlem kapsamlarından türetilen dağılımlarla. Üst kavramın aggregate'i kendisi ve alt ağını kapsar; çocuğun modeli daha dar alt ağı kapsar. Üstün exclusive'i doğrudan üstte kalan gözlemleri taşır. Özelleşme sayacı hesaplanırken `agg(A)−agg(B)` dağılımı ayrıca türetilir. “Genel özellikleri ebeveynden çıkar, yalnız farkları çocukta sakla” şeklinde özellik bazlı kodlama yapılmaz. Kaynak: `nra/learning.py:_spec_success`, `nra/structure.py:union_stats`.

**47. Kimlik değişmeden temsil tamamen değişebilir mi?**

Kimlik bir anlam etiketi veya dağılım özeti değildir; istatistik değişse de aynı kalır. Büyük miktarda yeni atama, atama taşımaları veya birleşmeyle dağılım ilk halinden çok uzaklaşabilir; bunu sınırlayan kimlik-koruma mesafesi yoktur. Birleşmede yaşayan kimlik özellikle korunur. Yine de normal birikimli öğrenmede geçmiş katkılar aniden sıfırlanmaz; değişimin miktarı veri miktarına ve yapısal işleme bağlıdır. Kaynak: `nra/ids.py:IdRegistry`, `nra/model.py:posterior_predictive`.

**48. Sayısal temsilden kullanıcı adına geçiş nasıl olur?**

İki ayrı isim alanı vardır. NRA kavram adları `DemoBrain.names[CONCEPT_n]` sözlüğündedir; `set_name` yazar, `label` okur. Yeni kamera öğretimindeki nesne adı ise `VisualMemory.objects[OBJECT_n]['name']` alanına gider. `observe_image` bu adı NRA'nın `System.observe` çağrısına iletmez. Dolayısıyla OBJECT ile CONCEPT arasında her öğretimde otomatik bire bir ad eşleştirmesi yoktur. Eski kayıt aktarımında kanıtlanmış kavram ataması varsa `concept` alanı kurulabilir; 106 bunu ayrıntılandırır. Kaynak: `core.py:set_name`, `goz_core.py:observe_image`, `visual_memory.py:learn`.

**49–63. Routing ve mesajlaşma**

**49. ENTRY ilk yönlendirmeyi hangi bilgiyle yapar?**

`QueryState.start`, ENTRY'nin zorunlu ve kısayol kayıtlarının zarf üst sınırlarını, mevcut gözlem ve sorgu başındaki BACKGROUND log yoğunluklarıyla hesaplar. `_select`, üst sınırı büyük olan dalı önce sıralar. İlk aşamada eşik `T_recog=6`'dır; daha iyi gerçek kanıt bulunduğunda eşik yükselir. Vektörün kullanıcı adı veya nesne etiketi bu hesapta kullanılmaz. Kaynak: `nra/recognition.py:QueryState.start`, `_select`, `node_bounds`.

**50. Yönlendirme tablosunda hangi alanlar var?**

`EnvTable`: `ids` hedef kimlik listesi, `row` kimlik→satır eşlemesi, `envs` kimlik→zarf sözlüğü, `dc/db` boyut sayıları, `G` ν parçalama sayısı, `_dirty` ve `_arr` hesap önbelleği. Her zarf sürekli boyutlarda `mu_lo/hi`, `s_lo/hi`, `nu_lo/hi`; ikililerde `q_lo/hi` dizilerini taşır. Bunlar hedefin ve yönlendirme alt ağının model parametre aralıklarıdır. Ebeveynin tablosu zarf kopyası tutar, hedef nesnesine Python referansı tutmaz. Kaynak: `nra/envelope.py:Envelope`, `EnvTable`.

**51. Bir dalın kanıt üst sınırı hangi formülle hesaplanır?**

Dal u için amaç `U_u(x) ≥ max_{c∈routing_subtree(u)} E(c,x)` sağlamaktır. Her gözlenen sürekli boyutta:

```text
d = max(μ_lo−x, x−μ_hi, 0)
s* = clip(d, s_lo, s_hi)
r² = (d/s*)²
C(ν) = logΓ((ν+1)/2)−logΓ(ν/2)−0.5 log(νπ)
```

`[ν_lo,ν_hi]` varsayılan 12 geometrik parçaya ayrılır. Bir parça `[a,b]` için:

```text
L1 = (a+1)/2 · log(1+r²/b)
g(v) = (v+1)r²/[2(v+r²)]
L2 = min(g(a),g(b))
B_ab = C(b)−max(L1,L2)−log(s*)
B_cont = max_parçalar B_ab
```

İkili boyutta `B_bin=log(q_hi)` (x=1) veya `log(1−q_lo)` (x=0). Sonuç bütün gözlenen boyutlarda `Σ[B_k−log p_0(x_k)+ε]`; ε=`1e-9` boyut başına güvenlik payıdır. Bilinmeyen boyut sıfır katkı yapar. Bu, bütün parametre kutusunun tam optimumunu çözmek yerine güvenli bir üst sınır üretir. Kaynak: `nra/envelope.py:EnvTable.bounds`.

**52. Üst sınırların geçerliliği hangi varsayımlara bağlı?**

Zarf alt ağdaki bütün kavramların μ/s/ν/q parametrelerini kapsamalı; ebeveyndeki kopyalar güncel veya kapsayıcı olmalı; s ve ν pozitif, Bernoulli logları geçerli olmalıdır. Kanıt ve sınır aynı özellik maskesi ile aynı BACKGROUND anlık değerlerini kullanmalıdır. Boyut başına toplam, uygulanmış koşullu bağımsız model içindir. Güncellemeden sonra `propagate_envelopes` bu kapsama düzenini yeniler. `check_envelopes` parametre kapsamını, rastgele problar `U≥E` eşitsizliğini sınar; sınırlı prob sayısı kendi başına bütün gerçek sayılar üzerinde ispat değildir. Kaynak: `nra/invariants.py:check_envelopes`, `check_inv5_probes`.

**53. Aynı gözlem birden fazla dala gider mi?**

Evet. Eşik, TTL ve bütçe koşullarını sağlayan bütün seçilmiş dallara aynı sorgunun anlık görüntüsü taşınır. Arama tek bir en iyi dalı seçip diğerlerini koşulsuz bırakmaz. Aynı düzeydeki seçilmiş düğümlerin raporları toplandıktan sonra sonraki düzeye geçilir. Bütçesiz modda bile düşük üst sınırla budama yapılabilir. Kaynak: `nra/recognition.py:QueryState._open`, `_end_level`.

**54. Farklı yollar aynı kavrama ulaşırsa tekrar hesap nasıl engellenir?**

Varsayılan `collector_dedup=True` ile `_select`, bilinen veya aynı turda planlanmış kimliği yeniden açmaz. Düğümde ayrıca `_seen_query=(query_id,evidence)` önbelleği vardır; aynı sorgu tekrar gelirse `ALREADY_VISITED` döner. `EVALUATE` da aynı sorgunun önceden hesaplanmış kanıtını kullanır. Kimlikler graf durumundaki ortak `MessageIds` sayacından verilir. Düğüm yalnız son sorguyu önbelleklediğinden bu mekanizma sınırsız paralel sorgular için ayrı bir çok-sorgulu önbellek değildir. Kaynak: `nra/recognition.py:handle_recognize`, `handle_evaluate`, `QueryState._select`.

**55. Mesaj veri yapıları nelerdir?**

Hepsi `Message` dataclass'ıdır. Ortak alanlar: `query_id, message_id, branch_id, message_type, source_id, destination_id, ttl, priority, schema_version, graph_version, payload, sender_id, in_reply_to, hops`.

| Tür | Esas payload |
|---|---|
| RECOGNIZE | `snapshot`, başlangıç TTL'si `ttl0` |
| REPORT | `id, kind, evidence, parents, count, ttl, children` |
| EXPAND | `(child_id, branch_id, ttl)` üçlüleri, `snapshot`, `ttl0` |
| EVALUATE | `snapshot`, `ttl0`; hedef mevcut adayın anlamsal atası |
| REPORT_EVAL | `id, evidence, parents, count` |
| ALREADY_VISITED | `id, evidence` |

REPORT içindeki children, `(hedef kimliği, üst sınır)` çiftleridir. Snapshot graf/şema sürümü, gözlem, sıkıştırılmış görünüm, BACKGROUND log değerleri ve toplam sahne sayısını taşır. Kaynak: `nra/messages.py:Message`, `nra/recognition.py:Snapshot` ve işleyiciler.

**56. Kuyrukta önce hangi mesaj işlenir?**

`run_query`, `deque.popleft()` kullanır: FIFO. `priority` alanı mesajda vardır fakat bu yürütücü onu öncelikli kuyruk anahtarı olarak kullanmaz. Öncelik fiilen dal üretim sırasındadır: düzey içindeki üst sınır azalan, hedef kimliği ve ebeveyn kimliği artan sıralanır. Aynı düzey raporları bitince yeni düzey seçilir. Mesajların `hops` sayısı ayrı sayılır; her röle atlaması için ayrı ağ paketi kuyruklanmaz. Kaynak: `nra/recognition.py:run_query`, `QueryState._select`, `_open`.

**57. TTL bitince ne olur?**

ENTRY'den ilk dal `ttl0−1` ile açılır; her yönlendirme geçişinde bir azalır. `ttl=0` olan düğüm hâlâ ziyaret edilir, onun çocukları −1 olacağından açılmaz. Önemli aday dallar `Unopened(reason='ttl')` olarak kaydedilir. Son eşik üstünde TTL nedeniyle açılmamış dal varsa, bütçe engeli daha öncelikli değilse durum `PARTIAL_TTL` olur. Mevcut otomatik yeniden deneme yalnız bütçeyi büyütür; TTL'yi artırmaz. Kaynak: `nra/recognition.py:QueryState._select`, `nra/selection.py:status_from`.

**58. Bütçe dolunca açılmamış düğümler nasıl izlenir?**

Dal seçimi `remaining=budget−visits` hesaplar; sığmayan adaylar `Unopened` listesine alınır. Alanlar `node_id, bound, reason, parent, anchor`'dır; anchor bilinen en yakın kavram atasıdır. Son karar, bu kayıtların güncel son eşiği hâlâ aşıp aşmadığını kontrol eder. Bütçe, arama ziyaretleri içindir: sonradan anlamsal ataları değerlendiren EVALUATE işlemleri maliyete sayılır fakat `_select` arama bütçesiyle aynı biçimde kesilmez. Kaynak: `nra/selection.py:Unopened`, `nra/recognition.py:QueryState._select`, `_evaluate_step`.

**59. Kısmi ve tamamlanmış sonuç nasıl ayrılır?**

Son eşik `θ=max(T_recog,S_best−s_min)`; henüz en iyi skor yoksa `θ=T_recog`. Açılmamış dallardan `bound≥θ` olanlar önemlidir. Bunların herhangi biri bütçe nedeniyle kapalıysa `PARTIAL_BUDGET`; yoksa TTL nedeniyle önemli dal varsa `PARTIAL_TTL`. Önemli açılmamış dal yokken en iyi arama kanıtı yok veya `<6` ise `NO_MATCH`; aksi durumda `COMPLETED`. Rakip bulunması COMPLETED olmasını engellemez; tamamlanmış ama belirsiz bir tanıma mümkündür. Kaynak: `nra/selection.py:status_from`.

**60. Kısayolu hangi istatistikler oluşturur?**

Öğretim sırasında en iyi kavramın kanıtı ≥6 ise ENTRY'nin sınırlı `hit_tracker` sayacı artırılır; kapasite 16, algoritma space-saving'dir. `maintain_shortcuts` boş kota varsa sayacı ≥5 olan, yaşayan, anlamsal ebeveyni bulunan, hâlihazırda kısayol olmayan ve yasak bekleme süresini doldurmuş hedefleri sıralayarak seçer. Kök kavrama kısayol açılmaz. İşlemde hit sayaçları tamsayı yarılanır; bu pekiştirme bazlı azalmadır. Salt `recognize` çağrıları bu öğrenme sayacını artırmaz. Kaynak: `nra/learning.py:learn`, `_space_saving`, `nra/system.py:maintain_shortcuts`.

**61. Kısayol hangi koşullarda kaldırılır?**

Hedef silinmişse veya artık anlamsal ebeveyni yoksa kaldırılır. Kullanım denemesi ≥20 ve `successes/trials<0.3` ise başarısız sayılıp kaldırılır; burada Beta ortalaması değil ham oran kullanılır. Başarısızlıkla kaldırılan hedefin `shortcut_banned` sırasına göre yeniden eklenmeden önce cooldown beklenir. Hiç kullanılmamış bir kısayol yalnız zaman geçti diye bu başarı kuralıyla kaldırılmaz. Kaynak: `nra/system.py:maintain_shortcuts`.

**62. INDEX hangi eşikte bölünür?**

Bir INDEX veya kavramın yapısal tablosu 8'i aştığında; ENTRY zorunlu kayıtları 6'yı aştığında `_fix_overflow` çalışır. İkinci dereceden bölmede önce birlikte en çok zarf israfı üreten iki tohum seçilir; diğer kayıtlar zarf büyümesi ve asgari doluluk koşullarıyla iki gruba ayrılır. Sahibin tablosu taşarsa iki INDEX oluşturulur. INDEX taşarsa bir grup mevcut INDEX'te, diğeri yeni kardeşte kalır; üst tablo taşarsa işlem yukarı sürer. Kaynak: `nra/indexing.py:quadratic_split`, `_fix_overflow`.

**63. INDEX silinince yollar nasıl kurulur?**

`remove_record`, kaydı çıkarır. INDEX boşsa ebeveyninden ayrılıp kaldırılır; tek kayıtlı kaldıysa o tek çocuk doğrudan INDEX'in tutucusuna bağlanır, aradaki INDEX kaldırılır. Bu daralma yukarı doğru devam edebilir. `routing_parents`, tablolar ve ENTRY'nin mandatory kayıtları güncellenir; kalan zarflar yayılır. Anlamsal ebeveynler değişmez. Terfide INDEX silinmesiyse başka işlemdir: yerini yeni CONCEPT alır (118). Kaynak: `nra/indexing.py:remove_record`.

**64–76. Hafıza ve hatırlama**

**64. Öğrenmede hangi veriler kalıcı, hangileri geçicidir?**

Öğrenilmiş durumda istatistikler, graf bağlantıları, sahne sayaçları/özetleri, aday/gölge modeller, sınırlı havuzlar, unresolved ve olay kayıtları bulunur. Sorguya ait `QueryState`, kuyruk, geçici dallar sorgu sonunda bırakılır. Düğümlerde son-sorgu ve predictive önbellekleri kalabilir. “Kalıcı” iki anlamlıdır: modelde tutulmak diske yazılmak değildir. Saf `System.observe` otomatik dosya yazmaz; kamera sunucusu `brain.save()` çağırınca bütün GozBrain nesne grafı pickle'a yazılır. Audit ve history de bu nesne grafında olduğundan diske dahildir. Kaynak: `nra/system.py`, `goz_core.py:save`.

**65. Tek tek geçmiş gözlemler olmadan güncelleme nasıl yapılır?**

Her boyutta yalnız n, toplam s1 ve kare toplam s2 yeterlidir; gözlem sayısı ayrıca count'tur. Bu değerler eklenebilir/çıkarılabilir; ortalama ve dağılım 5'teki formülle yeniden elde edilir. Sürekli ölçümler önce nicemlenerek tamsayı birimlere çevrilir. Böylece bu özetlerin ekleme/çıkarma sırası, int64 taşması olmadığı sürece tamsayı düzeyinde sonucu değiştirmez. Buna rağmen bu simülasyon deney/denetim için ayrıca tam audit günlüğünü tutar; özetle çalışabilmek, uygulamada bütün eski gözlemlerin silindiği anlamına gelmez. Kaynak: `nra/stats.py:SuffStats`, `nra/graph.py:AuditLog`.

**66. Olay belleğine hangi karşılaşmalar girer?**

Güçlü tanımada kavramın ilk üç uygun karşılaşması `first/permanent` olarak ayrılır; daha sonra şaşırtıcı düşük kanıtlılar `surprise` olur. Belirsizler ilgili sahipte/ENTRY'de `uncertain`, açıklanamayanlar ENTRY'de `unexplained` kaydı olur. Kısmi arama+eşik altı durum ise bu dalda yalnız unresolved'a girer. Doğumda taşınan aday üyeleri otomatik first olayı olarak yeniden oluşturulmaz. Episode alanları kimlikler, zaman, kanıt, öncelik, tür, permanent bayrağı ve model sürümüdür; tam xq vektörü içermez. Kaynak: `nra/learning.py:learn`, `nra/memory.py:Episode`.

**67. Şaşırtıcılık/önem hangi algoritmayla belirlenir?**

Güçlü durumda `surprise=typical_evidence.mean−E_owner`; önceki tipik ortalamaya göre fark `>3` ise kayıt eklenir, önceliği bu farktır. Ardından tipik ortalama güncellenir. Belirsizde uygun tipik ortalama varsa aynı fark, yoksa `−S_best` kullanılır. Açıklanamayanda da düşük en iyi kanıt daha yüksek öncelik verir. İlk kalıcı olayların önceliği sonsuzdur. Kota aşılınca kalıcı olmayanlar arasında `(priority,observation_id)` en küçük olan silinir. Birleşmede taşınan permanent kayıtlar doğrudan eklenir; bu dal kota elemesini çalıştırmaz. Sonraki normal eklemede sınır `max(quota,permanent sayısı)` olur; dolayısıyla birleşmeler sonrası toplam olay sayısının her zaman 20 altında kalacağı söylenemez. Kaynak: `nra/learning.py:learn`, `nra/memory.py:EpisodeMemory.add`.

**68. Olay belleği istatistiklerden bağımsız mı?**

Saklama/silme bakımından ayrı depodur: bir Episode çıkarılması n/s1/s2'yi azaltmaz, Episode okunması öğrenme yapmaz. Seçilmesi ise kavramın kanıtına ve tipik ortalamasına bağlıdır; bu anlamda tamamen bağımsız değildir. Olaydaki evidence ve model_version tarihsel kayıttır, bugünkü dağılım değişince her olayın şaşırtıcılığı yeniden hesaplanmaz. Kaynak: `nra/memory.py:EpisodeMemory`, `nra/recall.py:recall_episodes`.

**69. Örnek havuzundan silinen gözlem kavramı etkiler mi?**

Mevcut özellik istatistiklerinden çıkarılmaz. Reservoir örneklemesi veya havuz tazelemesi yalnız keşifte kullanılabilecek somut kayıtları azaltır; gelecekte hangi adayın üretilebileceğini etkileyebilir. Sahipliğin başka kavrama taşınması ise farklıdır ve istatistikleri değiştirir. `refresh_pool`, artık başka düğümde durması gereken örneği havuzdan düşürürken onun tarihsel sahipliğini otomatik taşımaz. Kaynak: `nra/memory.py:Reservoir`, `nra/candidates.py:refresh_pool`.

**70. Çözülememiş gözlemler ne zaman yeniden değerlendirilir?**

Her `consolidate` içinde aday/birleşme/terfi kararlarından sonra `audit_unresolved` çalışır. ENTRY ve bütün kavramların saklanan unresolved kayıtları güncel grafla `recognize` edilir. Güçlü sonuç ve farklı sahip varsa aktarım planlanır; belirsiz rakipler rakip sayacını besleyebilir. ENTRY'de olup artık NO_MATCH olan kayıt keşif havuzuna alınır. Süre aşımı aynı pekiştirmenin sonunda uygulanır. Kaynak: `nra/system.py:consolidate`, `audit_unresolved`.

**71. Eski bilinmeyen, yeni kavram doğunca otomatik tanınabilir mi?**

Yeniden sorgulanırsa evet. Saklanan unresolved kayıtlar da otomatik denetlenir. Fakat ENTRY havuzundaki bütün açıklanamayan geçmiş örnekler yeni kavram doğar doğmaz sahip değiştirip tekrar öğrenilmez: aday üyeleri doğumda taşınır, diğer havuz kayıtları tazelemede artık tanınıyorsa havuzdan düşebilir ama istatistik sahipliği taşınmaz. Tam audit geçmişi üzerinde otomatik toplu yeniden tanıma yoktur. Kaynak: `nra/system.py:audit_unresolved`, `nra/candidates.py:activate`, `refresh_pool`.

**72. Bir kavram hatırlanınca alt kavramlar da etkinleşir mi?**

Kalıcılık anlamında “etkinleşme” yoktur. DIRECT çağrışım hatırlaması yalnız doğrudan sahip sahnelerini kullanır. SUBTREE, kavram ve benzersiz torunlarının sahne özetlerini toplar; alt kavramlar bu hesabın girdisidir ama ayrı tanıma sorgusuyla yeniden sınıflandırılmaz veya öğrenilmez. `recall_episodes` ilgili kavramın kendi saklı olaylarını getirir; bütün torun olaylarını otomatik birleştirmez. Kaynak: `nra/recall.py:_subtree_sketch`, `recall_episodes`.

**73. Çağrışım hatırlama birden çok bağlantıda ilerler mi?**

DIRECT için `rings` parametresi bunu sağlar; varsayılan 1'dir. Her halkada henüz yanıtlanmamış çağrışım komşuları ziyaret edilir. İkinci halkadaki skor başlangıç kavramı ile hedefin doğrudan ilişkisi değil, o adımda genişletilen komşu ile hedefin ilişkisidir. Bir hedef birden çok yoldan gelirse ilk ziyaret korunur. SUBTREE uygulaması `rings` üzerinden çok halkalı ilerlemez. Kamera sarmalayıcısı varsayılan tek halkayı kullanır. Kaynak: `nra/recall.py:_direct`, `_subtree`, `core.py:recall`.

**74. Hatırlama yeni ilişkiler kurar mı?**

Hayır. `recall_associations` ve `recall_episodes`, maliyet sayaçlarını artırabilir ve sonuç üretebilir fakat graf kenarı, birlikte görülme sayısı veya kavram özelliklerini öğrenmez. Hatırlanan A ve B'nin aynı yanıtta bulunması onları yeni sahne arkadaşları yapmaz. Yeni ilişkiler için öğretim/sahne kapatma veya yapısal işlem gerekir. Kaynak: `nra/recall.py`.

**75. Kullanılmayan kavramların istatistikleri değişir mi?**

Salt zaman geçmesi özellik istatistiklerini azaltmaz. Fakat kavramın altına gözlem atanırsa aggregate değişir; birleşme/taşıma da değiştirebilir. Kendi p_c'si değişmese bile başka gözlemler BACKGROUND'u değiştirdiği için aynı sorgudaki kanıtı değişebilir. Çağrışım lift'i de toplam sahne ve komşu sayılarıyla değişebilir. Bu, kullanılmama nedeniyle unutma değildir. Kaynak: `nra/model.py:evidence`, `nra/learning.py:apply_stats`, `nra/recall.py:lift_lcb`.

**76. Durum dosyası olmadan yeniden başlatılırsa ne kaybolur?**

Yeni System/GozBrain oluşturulur: öğrenilmiş düğümler, istatistikler, ilişkiler, adaylar, sayaçlar, ad sözlüğü, görsel örnek grupları ve sahne ilerlemesi kaybolur. ResNet ağırlıkları/kalibrasyon ayrı dosyalardır, kalırlar. Eski `.f32/.jsonl` ve küçük resimlerin diskte durması grafı otomatik yeniden kurmaz; yeni GozBrain zaten `visual_memory` taşıdığı için eski-format aktarımı normalde tetiklenmez. Çekirdeğin kendi diskten otomatik açılma fonksiyonu yoktur; bu kamera sarmalayıcısındadır. Kaynak: `goz_server.py:_load`, `goz_core.py:import_visual_samples`.

**77–88. Çağrışım ve bağlam**

**77. Aynı sahnedeki kavram ilişkisi nasıl belirlenir?**

Öğretimde ENTRY'nin `open_scenes[scene_id]` sözlüğüne kanonik sahip kimliği eklenir. Kapanışta birleşmiş kimlikler çözülür, yaşayan benzersiz sahipler seçilir. Her A'nın scene_count'u bir artar; mevcut A çıkışlarının trials'ı artar. O sahnedeki her farklı B için A→B açılır veya successes bir artırılır. Aynı işlem B için de yapıldığı için iki yön vardır. Ata düğümler aggregate_scene_count alabilir; sahip değillerse DIRECT arkadaş listesine sırf ata oldukları için girmezler. Kaynak: `nra/learning.py:close_scene`.

**78. Sahnenin başlangıcı ve bitişi nasıl belirlenir?**

Çekirdek sahne keşfetmez; `EncounterRecord.scene_id` ve dışarıdan `System.close_scene(id)` alır. Demo `scene_id=1` ile başlar, sahnede öğretim varsa kapatıp sayacı artırır. Kamera arayüzünde elle kapatma, seçilen sayıda öğretimden sonra kapatma ve otomatik gösterimin bitmesiyle kapatma yolları vardır. Çekirdek kapanmış kimlikleri global bir kümede kilitlemez; aynı scene_id'yi tekrar kapatmayı önlemek çağıran katmanın sorumluluğudur. `close_scene` her çağrıda BACKGROUND.N_scenes'i artırır. Kaynak: `core.py:close_scene`, `goz.html`, `nra/learning.py:close_scene`.

**79. Aynı sahnede farklı zamanlarda görülenler ilişkilendirilir mi?**

Evet. Sahne üyeliği bir sahip kümesidir; gözlem sırası veya zaman aralığı ilişki hesabında kullanılmaz. A gösterilip kaldırıldıktan sonra B aynı scene_id altında öğretilirse kapanışta A↔B oluşabilir. Otomatik arayüz her kadraja girişini ayrı sahneye bölerse aynı fiziksel ortamda olmak buna yeterli olmaz. Kaynak: `nra/learning.py:entry_scene`, `close_scene`.

**80. Birlikte görülme ile gerçek anlamsal ilişki nasıl ayrılır?**

Çağrışım kanalı bunu dış dünya anlamında ayırt etmez. Kaydettiği şey aynı sahne üyeliğidir. Lift, bu ortaklığın taban görülme oranlarına göre ne kadar yüksek olduğunu gösterir; nedensellik veya “aittir/kullanır/parçasıdır” türü ilişkiler çıkarmıyor. Özelleşme ayrı graf yapısıdır; tanıma dağılımları ve yapısal sınamalarla oluşur. Kaynak: `nra/recall.py:lift_lcb`, `nra/graph.py:ConceptNode`.

**81. Koşullu olasılık nasıl hesaplanır?**

DIRECT A→B için `t=n_A`, `s=n_AB`; `P̂(B|A)=(n_AB+1)/(n_A+2)` olur. İlk birlikte görülmede yeni kenarın trials'ı A'nın o ana kadarki bütün scene_count'una eşit başlatılır; eski B'siz A sahneleri unutulmaz. B→A paydası n_B olduğu için yönler farklı olabilir. SUBTREE sonuçlarında bu yönlü sayaçtan gelen `p_b_given_a` alanı `None`'dır; o mod sahne özetlerinin birleşim/kesişim hesabını kullanır. Kaynak: `nra/graph.py:LinkCounter.mean`, `nra/recall.py:_direct`, `_subtree`.

**82. Lift güven alt sınırının formülü nedir?**

N kapanan toplam sahne sayısı; n_A/n_B/n_AB aynı DIRECT veya SUBTREE üyelik tanımıyla hesaplanır:

```text
a = n_AB+0.5
b = max(n_A−n_AB,0)+0.5
c = max(n_B−n_AB,0)+0.5
d = max(N−n_A−n_B+n_AB,0)+0.5
N' = a+b+c+d
L = a·N'/[(a+b)(a+c)]
v = 1/a−1/(a+b)−1/(a+c)+(2L−1)/N'
SE = sqrt(max(v,0))
LCB = exp(log L−1.645·SE)
```

Bu kodda kullanılan yaklaşık, tek taraflı %95 sınırdır. `v<0` kırpılması `se_clipped` ile raporlanır. SUBTREE KMV kestirimi kullanmışsa `approximate` da belirtilir. Kaynak: `nra/recall.py:lift_lcb`.

**83. Güçlü çağrışım için hangi eşikler var?**

Mevcut `recall_associations` güçlü/zayıf kabul eşiği uygulamıyor; hits listesini LCB azalan, kimlik artan sıralıyor. DIRECT mevcut komşuları, SUBTREE pozitif tahmin edilen ortak sahnesi olan adayları döndürüyor; başlangıç kavramıyla ata-torun ilişkili olanlar dışlanıyor. Kamera ilk altı sonucu gösteriyor. `LCB>1` istatistiksel bir yorum ölçütü olabilir, fakat kodda uygulanan bir filtre diye sunulmamalıdır. Kaynak: `nra/recall.py:recall_associations`, `core.py:recall`.

**84. Birden fazla bağlam nasıl temsil edilir?**

Temel çağrışım belleği kavram→komşu çift sayaçlarını ve sahip olunan sahnelerin KMV özetini tutar; her bağlama ayrı etiketli durum vektörü açmaz. Birleşme denemesinde bağlam sözlüğü, iki kavramın mevcut komşularından en fazla 32 kimliktir; bunların sahnede bulunup bulunmadığı bağımsız Beta-Bernoulli modeliyle değerlendirilir. Bu, bütün geçmiş sahnelerin tam çoklu-kavram kombinasyonlarını saklamak değildir. Kaynak: `nra/merge.py:ContextModel`, `propose_merges`, `nra/memory.py:SceneSketch`.

**85. Yeni bağlam eski çağrışımları nasıl etkiler?**

A yeni sahnede yer alırken eski komşusu B yoksa A→B'nin trials'ı artar, successes aynı kalır. Yeni komşu C varsa A→C açılır/artar. Böylece aynı kavramın ilişkileri toplam deneyim içinde yeniden ağırlıklanır. Eski bağlama özel ayrı sürüm oluşturulmaz; eski başarı sayısı normal sahne güncellemesinde azalmaz. N ve n_B gibi diğer sayımlar değiştiğinde lift de yeniden hesaplanmış olur. Kaynak: `nra/learning.py:close_scene`.

**86. Aynı kavram farklı sahnelerde farklı ilişkiler kurabilir mi?**

Evet; A bir sahnede B, başka sahnede C ile sahip olarak görülürse A'nın sözlüğünde her iki komşu bulunabilir. A-B-C'nin mutlaka aynı anda birlikte görüldüğü sonucu çıkarılmaz. Çift sayaçları üçlü ortaklığı tam temsil etmez; birleşmede üçlü örtüşme bilinmediği için komşu sayımlarının birleştirilmesi yaklaşık yapılır (116). Kaynak: `nra/learning.py:close_scene`, `nra/merge.py:apply_merge`.

**87. Tek kavramlı sahnede ne olur?**

Toplam sahne, kavramın scene_count'u ve kendisi/atalarının aggregate_scene_count'u artar; sahne özeti güncellenir. Yeni başka komşu yoksa yeni çağrışım açılmaz. Kavramın eski çıkışlarının trials'ı bir artar, successes artmaz; dolayısıyla eski koşullu çağrışımlar zayıflayabilir. ENTRY dışında sahip yoksa yalnız toplam sahne sayacı artar. Kaynak: `nra/learning.py:close_scene`.

**88. Tesadüfi veya yanlış çağrışım nasıl tespit edilir?**

Az ortaklık veya yüksek taban sıklığı lift/LCB sonucuna yansır; fakat sistem bu kenarı “yanlış” diye etiketleyip silmez. Zayıf LCB sıralamada geriye düşer. Sahne üyelikleri yanlış kurulmuşsa bu işlev bunun dışsal doğruluğunu kontrol etmez. Bağlam değerlendirmesi birleşme kararını etkileyebilir ama ayrı bir çağrışım temizleme mekanizması değildir. Kaynak: `nra/recall.py:recall_associations`, `nra/merge.py:decide_merges`.

**89–100. Tanıma ve karar verme**

**89. Tanınmış kabul edilmenin sayısal koşulları nelerdir?**

Çekirdekte yeterli kanıt eşiği 6 nat'tır. `zone_of` için güçlü öğrenme: en iyi kanıt ≥6, durum COMPLETED ve rakip listesi boş. Arama tamamlanmış ama rakipliyse uncertain; önemli dal kapanmışsa yeterli kanıt olsa da uncertain. `NO_MATCH` unexplained olur. Uygulamanın `_sentence` işlevi bu durumları known/unsure/unknown'a çevirir. Görsel belleğin eşikleri ayrı: en yakın kosinüs ≥0.80, en az 3 örnek, ilk 3 ortalaması ≥0.76 ve rakiple fark ≥0.04. Kaynak: `nra/learning.py:zone_of`, `core.py:_sentence`, `visual_memory.py:match`.

**90. Kanıt ile güven arasındaki ilişki nedir?**

Kanıt `E=Σ(log p_c−log p_0)` bir log yoğunluk oranıdır. Pozitiflik, kavramın gözlemi arka plandan daha iyi açıklaması; 6 eşiği kodun tanıma kuralıdır. E doğrudan “% güven” değildir; sınıflar üstünde normalize posterior veya kalibre doğruluk olasılığı hesaplanmıyor. Rakip farkı, eşik ve aramanın eksikliği ayrıca değerlendirilir. Bu nedenle yüksek E tek başına kesin tek sonuç anlamına gelmez. Kaynak: `nra/model.py:evidence`, `nra/selection.py:select_result`.

**91. İki yakın kanıtta hangisi seçilir?**

`best` en yüksek E'li kavramdır; tam eşitlikte küçük kimlik seçilir. Bu ilk best seçiminde karşılaşma sayısı kullanılmaz. Rakip, best'in atası/torunu olmayan ve `E_c>max(6,E_best−1.5)` koşulunu sağlayan kavramdır; eşit sınır rakip sayılmaz. Rakip varsa öğrenme belirsiz olur. Raporlanacak üst kavramlar, alternatifler ve rakip listesi sıralanırken kanıt, aggregate karşılaşma sayısı ve kimlik sırası kullanılır. Kaynak: `nra/selection.py:select_result`, `order_key`.

**92. Best ile reported neden farklı olabilir?**

`Q`, best ve atalarından `E≥max(6,E_best−delta_descend)` sağlayanlardır. `M`, Q içinde yine Q'dan bir atası bulunmayan, yani yeterli kanıtlı en genel kavramlardır. M sıralanır; ilki reported, kalanı alternatives olur. Böylece çocuk en yüksek kanıtı alsa bile yeterince yakın kanıtlı daha genel ebeveyn raporlanabilir. M boşsa reported yoktur. Bu seçimde bilinmeyen atalar gerektiğinde EVALUATE ile incelenir. Kaynak: `nra/selection.py:select_result`.

**93. Öğrenme sahibi nasıl seçilir?**

Güçlü bölgede `select_result` sahibi kullanılır: |M|=1 ise tek M üyesi. |M|>1 ise Q içinde M dışındaki, bütün M üyelerini ata olarak içeren adaylar bulunur; bunların en genel olanları arasından kanıt/sayım/kimlik sırası seçer. Belirsiz bölgede farklı kural vardır: best, rakipler ve eşik üstü açılmamış dalların anchor'larının ortak ataları kesiştirilir; bilinen kanıtlı en özgül ortak ata seçilir. Yoksa ENTRY. Açıklanamayan veya kısmi-eşik-altı da ENTRY'ye gider. Kaynak: `nra/selection.py:select_result`, `nra/learning.py:common_ancestor`, `learn`.

**94. Aynı gözlem birden fazla kavrama öğretilebilir mi?**

Bir karşılaşmanın yalnız bir doğrudan kanonik sahibi vardır; exclusive istatistik tek kavrama eklenir. Sahip ve bütün benzersiz ataları aggregate güncellemesi alabilir. Bu, gözlemi bağımsız iki nesne sınıfına ayrı ayrı atamak değildir. Birden fazla gölge aday/terfi/birleşme modeli aynı gözlemle sınanabilir; bu modellerin eğitilmesi üretim grafında çoklu sahiplik oluşturmaz. Kaynak: `nra/learning.py:learn`, `apply_stats`.

**95. Bilinmeyen ile bilinen nesnenin farklı görünümü nasıl ayrılır?**

İkisinin fiziksel farkını doğrudan belirleyen bir mekanizma yoktur. Yeni vektörün kavram dağılımları karşısındaki kanıtı, rakipleri ve arama tamlığı değerlendirilir. Aynı nesnenin farklı görünümü eşik altında kalırsa bilinmeyen davranışı alabilir. Genel BACKGROUND dağılımı da sonucu etkiler. NRA'nın çekirdeğine nesne adı, açı etiketi veya gerçek nesne kimliği verilmez. Kaynak: `nra/model.py:evidence`, `nra/learning.py:zone_of`.

**96. Eksik özellikler sonucu nasıl etkiler?**

`known_mask=False` boyutlar yoğunluk, kanıt ve sınır toplamlarından çıkarılır; sıfır ölçüm sayılmaz. Öğrenmede o boyutun n/s1/s2'si değişmez. Daha az boyut daha az veya farklı toplam kanıt üretir; tanıma eşiği gözlenen boyut sayısına göre yeniden ölçeklenmez. Kamera sürümü normalde 64 boyutun hepsini bilinen işaretler. Tamamen maskeli girişte E toplamı sıfır olacağından 6 eşiği sağlanmaz. Kaynak: `nra/schema.py:quantize`, `nra/model.py:logpdf_parts`, `goz_core.py:_record`.

**97. Kısmi sonuç öğrenmeyi nasıl etkiler?**

Kısmi aramada kanıt ≥6 ise uncertain yoluna girilir; güvenli ortak sahip seçilir ve unresolved kaydı saklanır. Kanıt <6 veya best yoksa `unresolved_below_T` olur, ENTRY unresolved'a yazılır; doğrudan yeni kavram havuzuna gönderilmez. Her iki durumda BACKGROUND gözlemi öğrenir. Amaç, aranmamış dal olabilecekken örneği kesin açıklanamayan diye işlememektir; bu davranış kodun bölge ayrımıdır. Kaynak: `nra/learning.py:zone_of`, `learn`.

**98. Yanlış tanıma hangi mekanizmayla düzeltilir?**

Dışsal doğru etiketle çekirdeğe düzeltme yapan bir API yoktur. Belirsiz/eksik kayıtların yeniden aranması, yeni adayların doğumu, alt kavram ayrılması ve birleşme ileride kararları değiştirebilir. Güçlü ama yanlış kabul edilmiş bütün geçmiş atamalar otomatik yeniden sınanmaz. Kullanıcının OBJECT adını değiştirmesi NRA'nın geçmiş exclusive sahiplerini yeniden etiketlemez. Bu nedenle “her yanlış tanıma sonraki geri bildirimle düzeltilir” denemez. Kaynak: `nra/system.py:audit_unresolved`, `goz_core.py:set_object_name`.

**99. Tanıma sırasında kavram istatistikleri değişir mi?**

Öğrenilmiş n/s1/s2, sahne ve bağlantı başarı sayaçları değişmez. Ancak `recognize` hesap önbelleklerini, `_seen_query` değerini, mesaj/sorgu kimlik sayaçlarını ve `count_cost=True` ise maliyet toplamlarını değiştirebilir. `count_cost=False` yalnız toplam maliyet biriktirmeyi kapatır; bütün nesneyi bit düzeyinde salt okunur yapmaz. Önceki açıklamadaki “hiçbir sayaç değişmez” ifadesi bu ayrımla okunmalıdır. Kaynak: `nra/system.py:recognize`, `nra/recognition.py:handle_recognize`.

**100. Tanınmayan nesneye çağrışımlardan yardım alınır mı?**

Mevcut tanıma aramasında çağrışım bağlantıları dolaşılıp E skoru yükseltilmez; routing ve anlamsal değerlendirme kullanılır. Çağrışım hatırlama bir kavram kimliğinden ayrı başlatılır. Bilinen bir bağlam kavramından ilgili adaylar listelenebilir fakat bu liste otomatik olarak bilinmeyen görüntünün tanıma sonucuna geri beslenmez. Görsel bellek de NRA çağrışımlarını kendi kosinüs kararına katmaz. Kaynak: `nra/recognition.py`, `nra/recall.py`, `visual_memory.py:match`.

**101–112. Kamera, ResNet ve NRA ilişkisi**

**101. ResNet'in 2048 boyutu 64'e nasıl indirgenir?**

`Eye.embed`, son sınıflandırıcı katmanı Identity yapılmış ResNet-50'den h∈R²⁰⁴⁸ üretir. `Eye.reduce`: `u=h/max(||h||₂,10⁻¹²)`, `z=(R·u−center)/scale`. R, kalibrasyon dosyasından okunan 64×2048 sabit matristir. Kaynak açıklamasına göre R, sınıflandırıcı ağırlıklarının ilk ana bileşenlerinden; center/scale yerel vekil görüntülerden hazırlanmıştır. Runtime PCA'yı yeniden eğitmez; dosyayı kullanır. GozBrain ardından z'yi ±15'e kırpar ve 1/256 adımına yuvarlar. Kalibrasyonun üretim kökeni burada kaynak açıklamasıdır; bu incelemede yeniden hesaplanmadı. Kaynak: `goz.py:Eye.reduce`, `goz_core.py:_scale`.

**102. Boyut indirgemede ne kaybolabilir?**

u'nun R'nin çekirdeğine düşen bileşenleri z'de temsil edilmez: `R·u₁=R·u₂` ise NRA bu izdüşümlerden onları ayıramaz. Birim normalleştirme h'nin norm bilgisini de çıkarır. Sonraki kırpma uç değer farklarını, nicemleme 1/256 altındaki farkları yok edebilir. Hangi somut nesne ayrımlarının kaybolduğu ayrı ölçüm olmadan söylenemez. Center/pozitif scale ile standartlaştırma kendi başına boyut düşürmez; kayıp esas olarak normalleştirme, izdüşüm, kırpma ve nicemlemededir. Kaynak: `goz.py:Eye.reduce`, `goz_core.py:_scale`.

**103. NRA ve görsel bellek neden farklı temsilleri kullanır?**

Uygulanmış veri akışında NRA 64 sürekli özellik üzerinde istatistiksel model ve yönlendirme zarfları tutar. Görsel bellek 2048 boyutlu birim vektörleri saklayıp nokta çarpımıyla kosinüs benzerliği hesaplar. Görsel katman kodda NRA kanıtından bağımsız örnek belleği olarak eklenmiştir; aynı girdinin daha yüksek boyutlu temsilini korur. Birini diğerine dönüştüren veya iki skorun olasılıklarını birleştiren ortak model bulunmaz. Kaynak: `goz_core.py:recognize_image`, `visual_memory.py:normalize`, `ranked`.

**104. ResNet sabitken öğrenme nasıl gelişir?**

Sabit kodlayıcı aynı türden görüntüyü aynı özellik uzayına taşır; yeni bilginin tutulduğu yer bu uzayın üzerindeki NRA istatistikleri, graf, adaylar, sahne ilişkileri ve görsel örnek listesidir. Daha fazla uygun gözlem dağılım tahminlerini ve yapıyı değiştirebilir. Kodlayıcının ağırlıkları, R matrisi ve kalibrasyon öğretimle değişmez. “Öğrenme kapasitesinin gelişmesi” burada temsil uzayının değişmesi değil, o uzayda saklanan modellerin ve örneklerin artmasıdır. Kaynak: `goz.py:Eye.embed`, `nra/system.py:observe`, `visual_memory.py:learn`.

**105. İki öğrenme süreci tamamen bağımsız mı?**

Karar modelleri ayrıdır: NRA görsel etiket/kosinüs skorunu öğrenme kanıtı olarak almaz; görsel bellek NRA'nın p_c'sini kullanmaz. İşlemsel olarak aynı öğretim isteğine bağlıdırlar: `observe_image` önce görsel belleğin kopyasında learn yapar, sonra NRA observe çalıştırır; NRA yanıtı başarısızsa kopyayı devreye almaz. Görsel learn ön doğrulamada hata verirse NRA çağrısı başlamaz. Ortak obs kimliği, kalıcılık ve eski kayıt göçünde concept bağı vardır. Ayrıca tarayıcının `autoWhy` işlevi birleşik yanıtın tone alanına bakarak otomatik öğretim kararı verir; görsel sonuç gelecekte NRA'ya ulaşacak gözlemleri dolaylı etkileyebilir. Bu nedenle tamamen kopuk sistemler değildir. Kaynak: `goz_core.py:observe_image`, `import_visual_samples`, `goz.html`.

**106. Kullanıcı adı NRA kimliğine nasıl eşleştirilir?**

Normal yeni kamera öğretiminde isim `VisualMemory.learn` içinde aynı ada sahip OBJECT grubunu bulur/oluşturur; NRA çağrısı isimsiz 64 boyutlu gözlemdir. Kavram adı vermek için ayrı `set_name(CONCEPT_id,name)` vardır. Eski-format aktarımında yalnız audit'te adlandırılmış yaşayan NRA kavramına atanmış öğretim satırları alınır, özellik eşleşmesi kontrol edilir ve `learn(...,concept=cid)` kullanılır; sorgular alınmaz. Bu özel OBJECT kaydında concept alanı bulunabilir. Sonraki `set_name`, böyle bağlantılı nesnenin adını eşleyebilir. Her OBJECT için otomatik CONCEPT eşlemesi yoktur. Kaynak: `core.py:set_name`, `goz_core.py:import_visual_samples`, `set_name`.

**107. Görsel bellek tanır, NRA tanımazsa ne olur?**

`recognize_image` önce NRA yanıtını üretir, sonra `_visual_result` çağırır. Görsel sonuç known ise tone/best/reported/status/message gibi alanlar OBJECT sonucuyla değiştirilir; `recognition_source='visual'`, `object_label`, `similarity` eklenir, evidence None yapılır. Salt tanıma isteğinde bu başarı NRA'ya yeni kavram doğurtmaz veya gözlemi öğretmez. Öğretim isteğiyse NRA daha önce kendi sonucuna göre öğrenmiştir; ekrandaki başarılı görsel yanıt o atamayı geriye dönük değiştirmez. Kaynak: `goz_core.py:_visual_result`, `observe_image`.

**108. NRA tanır, görsel bellek tanımazsa ne gösterilir?**

Görsel tone `unknown` ise `_visual_result` NRA yanıtını aynen korur. Ancak görsel tone `unsure` ise NRA known olsa bile yanıt görsel belirsizlikle değiştirilir. Bu sıra bir ağırlıklı skor oylaması değildir: görsel unknown dışındaki sonuçlar üstüne yazılır. Tam bilmek için üç durumu ayrı düşünmek gerekir: visual known, unsure, unknown. Kaynak: `goz_core.py:_visual_result`.

**109. Görsel yanlış etiket NRA öğrenmesini etkiler mi?**

Aynı vektör akışında yalnız adı değiştirirsen NRA'ya verilen veri değişmez; sayısal kavram öğrenmesi aynı olur. Yanlış ad görsel örnekleri yanlış OBJECT grubunda toplar ve yanlış kullanıcı yanıtına neden olabilir. Dolaylı olarak kullanıcının sonraki öğretim seçimleri veya hatalı/kapasite nedeniyle reddedilen görsel öğretim, hangi gözlemlerin NRA'ya ulaşacağını etkileyebilir. Çalıştırılmış 142 deneyinde yalnız isim farklı iki akışın NRA durumları eşittir. Kaynak: `goz_core.py:observe_image`, `visual_memory.py:learn`.

**110. Görsel bellek olmadan NRA ne yapabilir?**

Verilen sayısal vektörlerde routing ile kavram arayabilir, kanıt/rakip/üst kavram/sahip belirleyebilir, yeni gözlemlerle kavram öğrenebilir ve sahne çağrışımlarını hatırlayabilir. ResNet korunup yalnız görsel örnek katmanı atlanırsa 64 boyutlu görüntü vektörleriyle bu işlevler sürer. Kamera ve kodlayıcı da yoksa özellikleri çağıran program sağlamalıdır. Mevcut UI'de genel “görsel belleği kapat” anahtarı yoktur; bu, çekirdek API'sinin açıklamasıdır. Kaynak: `nra/system.py`, `core.py:DemoBrain`.

**111. Görsel bellekte öğrenmek NRA kavramını tetikler mi?**

Doğrudan tetik yoktur. Aynı `observe_image` isteği hem görsel örnek ekler hem NRA observe çağırır; bu ortak çağrı NRA'nın kendi sayaçlarını ilerletebilir. Fakat OBJECT sayısı, üç örnek eşiği veya nesne adı `decide_candidates` kabul koşuluna girmez. Sadece `VisualMemory.learn` çağrılırsa NRA hiç çalışmaz. Üç örnekle OBJECT ready olması, NRA kavram doğumu kanıtı değildir. Kaynak: `goz_core.py:observe_image`, `nra/candidates.py:decide_candidates`.

**112. Tanıma/öğrenme kaynağı nasıl izlenir?**

Görsel yanıt `recognition_source='visual'`, OBJECT kimliği, similarity ve object_label taşır; UI bu alanı kontrol eder. NRA yanıtında açık `recognition_source='nra'` etiketi eklenmez; görsel override olmaması ve CONCEPT kimlikleriyle anlaşılır. Öğretimde `zone/owner` NRA'nın öğretim öncesi kararından kalırken `best/reported/tone` öğretim sonrası birleşik yanıttan gelebilir; `learned_object` görsel öğrenilen kimliktir. JSONL günlüğü kaynak alanını ayrı yazmaz, final best/reported/tone saklar. Ayrıntılı NRA izi `QueryResult` ve `system.history` içindedir; her alan kamera HTTP yanıtına taşınmaz. Kaynak: `goz_core.py:observe_image`, `goz_server.py:_log_sample`, `goz.html`.

**113–122. Grafın yeniden yapılanması**

**113. Birleşmeye hangi matematiksel ölçüt karar verir?**

Öneri için rakip sayaç ≥5, boş birleşme kotası (4), iki etkin farklı ve ata-torun olmayan kavram, cooldown ve başka denemede meşgul olmama gerekir. Görünüm denemesinde yalnız güncelleme kümesi A/B'den tam birini içeriyorsa gözlem kullanılır. Güncellemeden önce:

```text
g_view = log[π_A p_A(x)+π_B p_B(x)]−log p_merged(x)
Gv = ortalama(g_view)
g_context = log p_ctx,which(z)−log p_ctx,merged(z)
Gc = ortalama(g_context)
```

π'ler gölge bileşen sayımlarından; z, kapanan sahnede bağlam sözlüğü komşularının varlık vektörüdür. Görünümde ağır basan bileşen sert güncellenir, birleşik model her uygun gözlemi alır. Bağlamda sahne kapanınca bekleyen her uygun gözlem için güncelleme yapılır: Nc mutlaka benzersiz sahne sayısı değildir. Kabul: `Nv≥n_min`, `Nc≥10`, `Gv<0.02` ve `Gc<0.02`. Ayrı tutmanın iki kanaldaki kazancı düşükse birleşilir. Kaynak: `nra/merge.py:propose_merges`, `observe_merges`, `merge_scene_closed`, `decide_merges`.

**114. Birleşmede bütün istatistikler nasıl aktarılır?**

Daha çok aggregate karşılaşması olan kimlik kalır; eşitlikte küçük kimlik. Yaşayanın exclusive'ine diğerinin exclusive'i eklenir. Aggregate'ler doğrudan toplanmaz; yeni benzersiz alt ağın exclusive toplamından hesaplanır. Yaşayanın birth_prior'ı korunur. Tipik kanıt ortalaması kendi n değerleriyle ağırlıklı birleştirilir; scene_sketch birleşimi alınır. Olaylar EpisodeMemory politikasıyla eklenir; active_sample yalnız boş kotaya kadar taşınır, taşmayan kayıtlar korunur; unresolved eklenirken kotası uygulanır. Bu yüzden sınırlı ham depolarda “bütün örnekler kayıpsız devralınır” doğru değildir. Audit atamaları yaşayan kimliğe çevrilir. Kaynak: `nra/merge.py:apply_merge`.

**115. Ebeveyn ve alt kavram kenarları nasıl düzenlenir?**

Silinen O'nun çocukları yaşayan S'ye bağlanır; ortak çocukta iki özelleşme sayacı toplanır. O'nun ebeveynleri S'yi çocuk olarak alır; zaten S ebeveyniyse ikinci kenar açılmaz. S kökken bu yolla ebeveyn kazanırsa eski zorunlu kök yönlendirmesi kaldırılır. İlgili dizin kayıtları `remove_record/insert_record` ile düzenlenir, zarflar yenilenir. Ebeveyn→S kenarı zaten varsa O'dan gelen ebeveyn kenarı sayacı ayrıca eklenmez; kodun çocuk ve ebeveyn tarafındaki işlemleri aynı değildir. Kaynak: `nra/merge.py:apply_merge`.

**116. Çağrışım sayaçları nasıl birleştirilir?**

Birleşik sahne sayısı `n_S'=n_S+n_O−n_SO` olur. Her komşu j için S'nin ortak başarı sayısı `min(s_Sj+s_Oj,n_S')`, trials ise n_S' yapılır. Komşunun ters bağlantısında j→O kaldırılıp j→S başarısı toplanır ve j.scene_count ile kırpılır. S↔O iç bağlantısı kaldırılır. Üçlü S-O-j örtüşmesi ayrı saklanmadığı için bu işlem komşu ortak sahnelerini tam içerme-dışlamayla birleştiremez; toplam+kırpma yaklaşımıdır. KMV özetleri ayrıca birleşir. Kaynak: `nra/merge.py:apply_merge`.

**117. Eski kimlikle sorgu nereye gider?**

`IdRegistry.redirect[old]=survivor`; status `MERGED_INTO:...` olur. `resolve` zinciri son yaşayan kimliğe kadar izler. Çekirdeğin `recall_associations/recall_episodes` işlevleri bunu kullanır; episodes ayrıca eski kimliğin arşivlenmiş ilk olaylarını verebilir. Fakat kamera `DemoBrain.recall` önce kimliğin `state.nodes` içinde olup olmadığını kontrol ettiği için eski kimlik HTTP sarmalayıcısında reddedilebilir. Kimlik çözümleme desteği bütün katmanların bunu otomatik çağırdığı anlamına gelmez. Kaynak: `nra/ids.py:resolve`, `nra/recall.py:recall_episodes`, `core.py:recall`.

**118. Yeni üst kavram terfisi nasıl çalışır?**

En az iki üyesi bulunan ve bütün doğrudan kayıtları CONCEPT olan INDEX seçilir; mevcut denemesi olmamalı ve cooldown geçmelidir. Her üye j için diğer üyelerin benzersiz alt ağ verisinden `p_−j`, sahibin/arka planın öneri anındaki modelinden `p_ref,j` kurulur. j güncelleme kümesindeyken `g_j=log p_−j(x)−log p_ref,j(x)` ölçülür, sonra iki model de aynı gözlemle güncellenir. Her üye için `N_j≥n_min` ve `G_j>0.05` gerekir. Üyelik değişirse deneme düşer; herhangi üyede N pencereye erişip ortak başarı sağlanmamışsa da düşer.

Kabulde yeni CONCEPT kimliği INDEX'in routing yerini alır. Üyelerin sahip P'ye kenarı `P→C→j` olur; diğer ebeveynleri korunur. C'nin exclusive'i sıfır, aggregate'i üye alt ağlarının tek sayımlı birleşimidir. C'nin doğum prior'ı kabul anındaki sahip öngörüsünden alınır. Kenar sayaçları denemedeki N/success değerleriyle başlar. Kaynak: `nra/promotion.py`.

**119. Terfi ile aday doğumu arasındaki algoritmik fark nedir?**

Aday doğumu somut örnek havuzunu kümeler, aday+rest ile tek host'u karşılaştırır ve kabulde ilk küme üyelerinin exclusive sahipliğini taşır. Terfi mevcut kavramların INDEX grubunu sınar, her üyenin diğer üyelerden öngörülebilirliğini karşılaştırır ve araya ortak üst kavram ekler. Terfide üye karşılaşmalarının exclusive sahipliği değişmez; yeni üst aggregate üzerinden onları kapsar. İkisi de yeni kavram kimliği üretebilir ama girdileri, sınamaları ve sayım aktarımı farklıdır. Kaynak: `nra/candidates.py`, `nra/promotion.py`.

**120. Yapısal tutarlılık denetimleri neleri kontrol eder?**

`check_structural`: kimliklerin biçimi/tekilliği/statüsü ve yönlendirmeleri (INV-1), routing/anlamsal döngüsüzlük (INV-2), kısayolsuz ENTRY erişimi (INV-3), routing kotaları (INV-4), zarf kopyalarının kapsamı ve varsa rastgele U≥E probları (INV-5), tek sayımlı aggregate doğruluğu (INV-7), INDEX'in anlamsal kavram kenarı olmaması (INV-14). Full mod ayrıca exclusive ve BACKGROUND'u audit kayıtlarından yeniden hesaplar. INV-6 sürüm tutarlılığı sorgu sırasında kontrol edilir. `check_inv13`/`check_inv15` tanımlı olsa da bu transaction denetim çağrısının içinde değildir. Kaynak: `nra/invariants.py:check_structural`.

**121. Yapısal işlem başarısızsa eski grafa nasıl dönülür?**

Kontrol açıkken `transaction`, `copy.deepcopy(self.state)` üzerinde fn çalıştırır. Kontroller başarısızsa reddetme kaydı eklenip `InvariantViolation` yükseltilir; `self.state=staged` yapılmaz. Eski grafı geri yazmak yerine eski state baştan korunmuştur. Ancak işlem öncesi hızlı öğrenme, önceki başarılı transaction'lar, System maliyet sayaçları ve prob RNG ilerlemesi otomatik geri alınmaz. Bu bütün öğretim isteğini kapsayan transaction değildir. `verify_structural='off'` ise doğrudan asıl state değiştirilir ve bu kopya koruması yoktur. Kaynak: `nra/system.py:transaction`, `observe`.

**122. Birçok yapısal öneri hangi sırada uygulanır?**

`consolidate`: (1) aday retleri, sonra aday doğumları; (2) biten birleşme denemelerinin kapatılması ve onaylanan birleşmeler; (3) terfi retleri ve onaylanan terfiler; (4) unresolved yeniden arama; (5) yeni aday, birleşme ve terfi önerileri; (6) kısayol bakımı; (7) unresolved zaman aşımı. Kimlik/çift sıralaması deterministiktir. Yeni öneriler aynı turun karar aşamasını geriye dönük çalıştırmaz. Her yapısal yayın ayrı transaction'dır; turun bütünü tek atomik paket değildir. Kaynak: `nra/system.py:consolidate`.

**123–134. Çalışma zamanı ve teknik altyapı**

**123. Temel sınıflar hangileridir?**

`System`: orkestrasyon; `State`: graf/sayaç durumu; `ConceptNode/IndexNode/EntryNode/Background`: temel birimler; `FeatureSchema/EncounterRecord/Observation`: giriş; `SuffStats/Prior/Predictive/SeqModel`: modeller; `Envelope/EnvTable`: routing özetleri; `Message/MessageIds/QueryState/QueryResult`: sorgu; `Candidate/MergeTrial/PromotionTrial`: gölge sınamalar; `Reservoir/UnresolvedStore/EpisodeMemory/SceneSketch`: bellek; `IdRegistry`: kimlik yaşam döngüsü; `Config`: kurallar/parametreler. Kamerada bunlara `Eye`, `GozBrain`, `VisualMemory` ve HTTP `Handler` eklenir. Kaynak: `nra/graph.py`, `nra/system.py`, `goz.py`, `goz_core.py`.

**124. Öğrenme ve tanımanın ana girişleri nelerdir?**

Çekirdek: `System.observe(EncounterRecord)` tanıma+öğrenme; `System.observation(record)` dönüştürme; `System.recognize(Observation)` salt tanıma; `System.close_scene(id)` sahne kapanışı; `recall_associations/recall_episodes` hatırlama. `System.exhaustive` aynı kanıt/seçim kurallarıyla bütün kavramları tarayan kontrol yoludur. Kamera: `/api/observe → GozBrain.observe_image`, `/api/recognize → recognize_image`; görsel temsil `Eye.see` ile hazırlanır. Kaynak: `nra/system.py`, `goz_server.py:Handler.do_POST`.

**125. Bir gözlemde çağrıların tam sırası nedir?**

Dal koşulları, cache durumu, graf ve pekiştirme tetiği farklı çağrı listeleri ürettiği için tek sabit liste yoktur. Çekirdeğin üst düzey sırası:

```text
System.observe
  observation → Observation.from_record → FeatureSchema.quantize
  observation_id benzersizlik kontrolü
  Snapshot
  System.recognize → recognize → run_query
    Snapshot → QueryState.start → node_bounds → _select → _open
    deque: RECOGNIZE/EXPAND/REPORT/ALREADY_VISITED/EVALUATE/REPORT_EVAL
    QueryState.result → status_from → select_result
    gerekiyorsa artan bütçeyle run_query tekrarı
  learn
    zone_of → sahip/U seçimi
    _shadow_hook: observe_candidates → observe_merges → observe_promotions
    özelleşme/kısayol/hit sayaçları
    episode / sample / unresolved / pool dalları
    apply_stats → background.update → audit.append
    propagate_envelopes → sahne sahibi kaydı → seq/version artışı
  maliyet/history/since_consolidation güncelle
  tetik sağlanmışsa consolidate (122'deki sıra)
  öğretimden önce hesaplanmış tanıma sonucu + öğrenme sonucu döndür
```

Kamera bunu `Eye.see → görsel belleğin kopyasında learn → DemoBrain.observe → System.observe → görsel kopyayı kabul → recognize_image ile öğretim sonrası yeniden yanıt → save → örnek günlüğü` ile sarar. 135–150 kayıtlarındaki `calls` alanları gerçek Python fonksiyon girişlerini tam sırayla içerir; evrensel olmayan alt dalları görmek için esas somut kanıt budur.

**126. Tek süreçte hangi iletişim modeli uygulanır?**

Merkezi olay kuyruğu mesajı destination_id'ye göre `state.node` üzerinden teslim eder. RECOGNIZE/EVALUATE işleyicileri yanıt nesneleri üretir; toplayıcı sonraki dalları açar. REPORT/EXPAND'ın röle yolu `hops` ile maliyet olarak modellenir; gerçek soket veya her ara atlamaya ayrı aktör yoktur. Ayrıca CONFIRM, PROTOTYPE_UPDATE ve recall işlemlerinin bazıları fonksiyonlarla doğrudan durum güncelleyip mantıksal mesaj maliyetini sayar; hepsi aynı deque üzerinden taşınan Message nesneleri değildir. Kaynak: `nra/recognition.py:run_query`, `nra/indexing.py:propagate_envelopes`, `nra/learning.py:learn`.

**127. Düğümler birbirinin durumunu doğrudan okuyabilir mi?**

Düğüm alanları başka düğüm nesnesi tutmaz; kimlik tutar. Tanıma işleyicileri yerel düğüm ve snapshot bilgisiyle çalışacak biçimde yazılmıştır. Fakat Python düzeyinde katı erişim izolasyonu yoktur: State bütün düğümleri tutar, öğrenme/yapısal değişiklik/hatırlama fonksiyonları başka düğümlerin verisini doğrudan okuyup yazabilir. INV-13 denetimi referans/kota yapısını kontrol eder, dil seviyesinde sandbox değildir. Dolayısıyla bütün mimari için “yalnız mesajla erişebilir” ifadesi uygulamanın tamamını karşılamaz. Kaynak: `nra/graph.py:State`, `nra/invariants.py:check_inv13`, `nra/structure.py`.

**128. threading.Lock hangi işlemleri korur?**

HTTP sunucusundaki `_lock`, paylaşılan brain'in status/recall, observe/recognize, ad değiştirme, sahne kapatma, reset ve bu bloklardaki save/günlük işlemlerini sıraya alır. `Eye.see` bundan önce çağrılır; `Eye.embed` kendi ayrı `_lock` kilidi altında model çıkarımı yapar. Küçük resim GET okuması sunucu brain kilidiyle aynı blokta değildir. Çekirdek System tek başına kendi genel threading.Lock'unu kurmaz; güvenli eşzamanlı kullanım dış katman düzenine bağlıdır. Kaynak: `goz_server.py:Handler`, `goz.py:Eye.embed`.

**129. Tanıma sırasında graf değişirse hangi sürüm kullanılır?**

Sorgu başında Snapshot graf sürümü ve BACKGROUND değerlerini kaydeder; mesajlar aynı sürümü taşır. Her kuyruk adımında mesaj, state ve snapshot sürümleri eşleşmezse RuntimeError yükselir. Snapshot bütün grafın derin kopyası değildir; kavramlar mevcut State'ten okunur. Kamera kilidi bu sorgu sırasında mutasyonu engeller. Başka bir eşzamanlı kullanımda kod eski sürümü otomatik bulup devam eden çok sürümlü veritabanı mekanizması sağlamaz. Kaynak: `nra/recognition.py:Snapshot`, `run_query`.

**130. Durum dosyasına hangi nesneler yazılır?**

`pickle.dump(self)` bütün GozBrain örnek nesne grafını yazar: System/State, şema ve cfg, düğümler, prior/istatistik/cache'ler, kimlikler, adaylar ve denemeler, RNG'ler, maliyet/history/audit, names, sahne/obs sayacı, uygulama logu ve VisualMemory. Sınıf özelliği `thumb_store` instance alanı olmadığı için JPEG deposu pickle içinde değildir. Eye/ResNet de GozBrain alanı değildir, ayrı yüklenir. `.f32/.jsonl` ve resimler ayrıca saklanır. Kaynak: `goz_core.py:GozBrain.save`, `core.py:DemoBrain`, `nra/system.py:System`.

**131. Durum sürüm uyumluluğu nasıl kontrol edilir?**

`GozBrain.load`, pickle yükledikten sonra nesnenin GozBrain türünü kontrol eder. Sunucu `_load`, dim ve calib_id'nin mevcut Eye ile aynı olmasını ister. Giriş kayıtlarında ayrıca schema_version eşleşmesi vardır. Fakat pickle için genel şema yükseltme zinciri, SPEC_VERSION migrasyon tablosu veya kaynak hash doğrulaması uygulanmıyor. Özel eski-format yolu yalnız visual_memory alanı olmayan nesnelere yöneliktir; yedek alıp uygun eski öğretim kayıtlarını aktarır. Kaynak: `goz_core.py:load`, `goz_server.py:_load`, `nra/schema.py:Observation.from_record`.

**132. Kayıt yarıda kesilirse toparlanma nasıl olur?**

Önce `path+'.tmp'` açılır, pickle yazılır ve dosya kapanır; sonra `os.replace(tmp,path)` yapılır. Replace öncesi kesinti varsa önceki ana dosya genellikle durur; yeniden açılış tmp'yi otomatik kurtarma kaynağı olarak kullanmaz. Ana dosya okunamaz/uyumsuzsa sunucu onu `.okunamadi` adına taşır ve yeni beyin kurar; eski yedeği otomatik geri yüklemez. `fsync`, checksum ve pickle+f32+jsonl+JPEG için ortak transaction yoktur; bu nedenle bütün yan dosyaların aynı son öğretimi içerdiği garanti edilmez. Kaynak: `goz_core.py:save`, `goz_server.py:_load`, `_log_sample`.

**133. Düğüm başına bellek nasıl büyür?**

D boyutu sabitse özellik istatistikleri/prior O(D), doğrudan routing O(C·D) ve ν parçalı cache O(C·Dc·G), havuz O(R·D), unresolved O(U·D), olay ve KMV özetleri kotalıdır. Burada C=8, R=64, U=32, G=12, KMV k=512 varsayılanlarıdır. Anlamsal ebeveyn/çocuk ve çağrışım komşuları için genel sabit kota olmadığından bu sözlükler büyüyebilir. Sistem düzeyinde audit, history, karar/kimlik günlükleri de büyür. Transaction deep-copy'si geçici olarak state'in ek kopyasını gerektirir. Kesin bayt sayısı Python nesne yükü ve doluluklara bağlıdır. Kaynak: `nra/graph.py`, `nra/memory.py`, `nra/envelope.py`, `nra/system.py:transaction`.

**134. Sorgu maliyetini en fazla ne belirler?**

Ziyaret edilen kavramların D boyutlu kanıt hesabı, her açılan düğümün tablosundaki C kayıt için boyut/parça bazlı zarf sınırları, dalların sıralanması ve mesaj işleme belirleyicidir. Kabaca kanıt O(Vc·D), sınırlar O(Σ tablolar C·(Dc·G+Db)) düzeyindedir; ilk predictive/cache oluşturma ek maliyettir. EVALUATE ve bütçe yeniden denemeleri toplamı artırır. Sıkı olmayan zarflar daha çok dal açabilir. Kamera uçtan uca süresinde ResNet çıkarımı da vardır; bu NRA routing maliyetiyle aynı sayaç değildir. Kod ziyaret, mesaj ve hops maliyetlerini ayrı sayar. Kaynak: `nra/recognition.py`, `nra/envelope.py:EnvTable.bounds`, `nra/messages.py:Cost`.

**135–150. Çalıştırılmış uçtan uca senaryolar**

Bu bölümde her deneyin kimlikleri kendi System örneğine aittir; farklı deneylerin CONCEPT_1 kimlikleri aynı kalıcı nesne değildir. Doğal akış ve kurulmuş başlangıç koşulları her yanıtta belirtilmiştir. Tablolar özellik count değerlerini gösterir; boyut başına n/s1/s2 dizileri, tüm sahiplikler, dallar ve tam fonksiyon sırası scenario_traces.json içindedir. Sayaç farkları ayrıca istatistik_farklari.txt dosyasına çıkarılmıştır. Profil, notta belirtilen işlem aralığını kapsar; fixture hazırlığı her zaman profilin parçası değildir.

**135. Tamamen boş grafa ilk gözlem verildiğinde ne olur?**

Doğal çekirdek çağrısı. Yeni System'de yalnız ENTRY-1 ve BACKGROUND vardır; CONCEPT/INDEX yoktur. Sekiz sürekli boyutun hepsi −3, maske bütünüyle true; observation_id=1, scene_id=1. `System.observe → run_query` boş giriş tablosundan NO_MATCH verir. `learn` kaydı ENTRY-1'e atar, havuza ve unexplained olay belleğine ekler. Her boyutta n=1, s1=−768, s2=589824 olur; BACKGROUND count=1. Kavram düğümü/kenarı açılmaz. Fonksiyon profili tüm observe çağrısını kapsar.

Graf sürümü: 0 → 1; karşılaşma sırası: 0 → 1; BACKGROUND count: 0 → 1.

| Düğüm | exclusive önce→sonra | aggregate önce→sonra | Son anlamsal ebeveynler |
|---|---:|---:|---|
| Etkin CONCEPT yok | — | — | — |

Eklenen bağlantılar: yok.
Kaldırılan bağlantılar: yok.


Sorgu çıktısı: `status=NO_MATCH`, `best=None`, `reported=None`, `canonical_owner=None`, `evidence_score=None`.

Kaydedilen fonksiyon girişi: 63. Tam sıra: fonksiyon_izleri.txt, Senaryo 135. Tekrarlar bu dosyada korunmuştur.

**136. Aynı nesne ikinci kez gösterildiğinde ne değişir?**

Aynı System'e aynı vektör ikinci kez, aynı scene_id=1 ile verilir. Yeni observation_id=2'dir; ilk kaydın üstüne yazılmaz. Yine NO_MATCH ve ENTRY-1 sahipliği oluşur. Havuz [1,2], BACKGROUND count=2, her boyutta n=2, s1=−1536, s2=1179648 olur. Kavram hâlâ yoktur; altı üyelik ve iki sahnelik aday koşulları sağlanmamıştır. Bu kayıttan sonra deney scene 1'i kapatır.

Graf sürümü: 1 → 2; karşılaşma sırası: 1 → 2; BACKGROUND count: 1 → 2.

| Düğüm | exclusive önce→sonra | aggregate önce→sonra | Son anlamsal ebeveynler |
|---|---:|---:|---|
| Etkin CONCEPT yok | — | — | — |

Eklenen bağlantılar: yok.
Kaldırılan bağlantılar: yok.


Sorgu çıktısı: `status=NO_MATCH`, `best=None`, `reported=None`, `canonical_owner=None`, `evidence_score=None`.

Kaydedilen fonksiyon girişi: 62. Tam sıra: fonksiyon_izleri.txt, Senaryo 136. Tekrarlar bu dosyada korunmuştur.

**137. Yeterli benzer gözlemle ilk kavram nasıl doğar?**

Doğal öğrenme; elle kavram eklenmedi. İlk iki gözlemden sonra merkezleri (−3,…,−3) ve (+3,…,+3) olan iki sayısal kaynak dönüşümlü verildi; sekiz boyutta normal gürültü standart sapması 0.1, veri tohumu 7. Her yeni gözlem ayrı sahnede kapatıldı. Demo ayarları kullanıldı. 12. gözlem sonunda CONCEPT_1 aday kimliği ayrıldı. 20. gözlemde sekiz ileri deneme ve G=15.9126698524 ile kabul edildi. Üyeler [1,2,3,5,7,9,11]; yedi kayıt ENTRY-1 sahipliğinden CONCEPT_1'e geçti. exclusive=aggregate=7; anlamsal ebeveyn yok, ENTRY-1→CONCEPT_1 routing kaydı oluştu. BACKGROUND count=20; üye taşıma bunu 27 yapmadı. 13–20 arasındaki deneme kayıtları topluca yeni kavrama aktarılmadı. Bu observe çağrısının döndürdüğü pre-learning sonuç hâlâ NO_MATCH'tir; doğum aynı çağrının sonunda oldu.

Graf sürümü: 37 → 39; karşılaşma sırası: 19 → 20; BACKGROUND count: 19 → 20.

| Düğüm | exclusive önce→sonra | aggregate önce→sonra | Son anlamsal ebeveynler |
|---|---:|---:|---|
| CONCEPT_1 | yok → 7 | yok → 7 |  |

Eklenen bağlantılar: ENTRY: ENTRY-1 → CONCEPT_1.
Kaldırılan bağlantılar: yok.


Sorgu çıktısı: `status=NO_MATCH`, `best=None`, `reported=None`, `canonical_owner=None`, `evidence_score=None`.

Kaydedilen fonksiyon girişi: 770. Tam sıra: fonksiyon_izleri.txt, Senaryo 137. Tekrarlar bu dosyada korunmuştur.

**138. Benzer fakat farklı özellikteki nesne geldiğinde ne olur?**

Doğal öğrenilmiş 162 gözlemli grafın kopyası kullanıldı; bu tek adımda yapısal pekiştirme kapatıldı ki hızlı öğrenme etkisi ayrı görülsün. Girdi (−2.55,…,−2.55), observation_id=163. Merkez −3'e yakın görünmesine rağmen sonuç NO_MATCH oldu: yakınlık tek başına tanıma garantisi değildir. ENTRY-1 havuz/olay kaydı ve BACKGROUND güncellendi; hiçbir kavram exclusive/aggregate sayımı artmadı. Routing sırasında değerlendirilen veya budanan dallar JSON result alanındadır. İşlem yeni düğüm/kenar oluşturmadı.

Graf sürümü: 343 → 344; karşılaşma sırası: 162 → 163; BACKGROUND count: 162 → 163.

| Düğüm | exclusive önce→sonra | aggregate önce→sonra | Son anlamsal ebeveynler |
|---|---:|---:|---|
| CONCEPT_1 | 25 → 25 | 78 → 78 |  |
| CONCEPT_2 | 28 → 28 | 76 → 76 |  |
| CONCEPT_3 | 53 → 53 | 53 → 53 | CONCEPT_1 |
| CONCEPT_4 | 31 → 31 | 31 → 31 | CONCEPT_2 |
| CONCEPT_6 | 17 → 17 | 17 → 17 | CONCEPT_2 |

Eklenen bağlantılar: yok.
Kaldırılan bağlantılar: yok.


Sorgu çıktısı: `status=NO_MATCH`, `best=None`, `reported=None`, `canonical_owner=None`, `evidence_score=None`.

Kaydedilen fonksiyon girişi: 91. Tam sıra: fonksiyon_izleri.txt, Senaryo 138. Tekrarlar bu dosyada korunmuştur.

**139. Tamamen ilişkisiz yeni nesne hangi düğümleri etkiler?**

138'den bağımsız, aynı 162 gözlemli grafın başka kopyası kullanıldı. Girdi bütün boyutlarda +14, observation_id=163. NO_MATCH sonucu ENTRY-1 sahipliği verdi; BACKGROUND ve giriş depoları değişti, kavram özellik istatistikleri değişmedi. Bu adımda yapı bakımı kapalıdır; yeterli benzer kayıt daha sonra birikirse normal aday koşulları uygulanabilir, burada yeni kavram doğduğu iddia edilmez.

Graf sürümü: 343 → 344; karşılaşma sırası: 162 → 163; BACKGROUND count: 162 → 163.

| Düğüm | exclusive önce→sonra | aggregate önce→sonra | Son anlamsal ebeveynler |
|---|---:|---:|---|
| CONCEPT_1 | 25 → 25 | 78 → 78 |  |
| CONCEPT_2 | 28 → 28 | 76 → 76 |  |
| CONCEPT_3 | 53 → 53 | 53 → 53 | CONCEPT_1 |
| CONCEPT_4 | 31 → 31 | 31 → 31 | CONCEPT_2 |
| CONCEPT_6 | 17 → 17 | 17 → 17 | CONCEPT_2 |

Eklenen bağlantılar: yok.
Kaldırılan bağlantılar: yok.


Sorgu çıktısı: `status=NO_MATCH`, `best=None`, `reported=None`, `canonical_owner=None`, `evidence_score=None`.

Kaydedilen fonksiyon girişi: 91. Tam sıra: fonksiyon_izleri.txt, Senaryo 139. Tekrarlar bu dosyada korunmuştur.

**140. İki kavram aynı sahnede hangi bağlantıları oluşturur?**

Öğrenilmiş grafın kopyasında −3 ve +3 merkez vektörleri scene_id=201 altında art arda öğretildi; sahipler sırasıyla CONCEPT_3 ve CONCEPT_2 oldu. İlk gözlemde CONCEPT_3 exclusive/aggregate ve atası CONCEPT_1 aggregate bir artar. İkincide CONCEPT_2 exclusive/aggregate bir artar. İki öğretimden SONRA, kapanıştan ÖNCE alınan tablo aşağıdadır; bu nedenle tabloda özellik sayaçları kapanışla değişmez. `close_scene(201)` iki yönlü yeni çağrışımı açar: CONCEPT_3→CONCEPT_2=(trials 25,successes 1), ters yön=(52,1). Önceki tekil sahneler trials başlangıcına dahildir. Koşullu ortalamalar 2/27 ve 2/54 olur. CONCEPT_1 yalnız ata olduğu için DIRECT arkadaş olarak eklenmez. Profil burada sahne kapanışını kapsar.

Graf sürümü: 345 → 346; karşılaşma sırası: 164 → 164; BACKGROUND count: 164 → 164.

| Düğüm | exclusive önce→sonra | aggregate önce→sonra | Son anlamsal ebeveynler |
|---|---:|---:|---|
| CONCEPT_1 | 25 → 25 | 79 → 79 |  |
| CONCEPT_2 | 29 → 29 | 77 → 77 |  |
| CONCEPT_3 | 54 → 54 | 54 → 54 | CONCEPT_1 |
| CONCEPT_4 | 31 → 31 | 31 → 31 | CONCEPT_2 |
| CONCEPT_6 | 17 → 17 | 17 → 17 | CONCEPT_2 |

Eklenen bağlantılar: çağrışım: CONCEPT_2 → CONCEPT_3; çağrışım: CONCEPT_3 → CONCEPT_2.
Kaldırılan bağlantılar: yok.

Kaydedilen fonksiyon girişi: 33. Tam sıra: fonksiyon_izleri.txt, Senaryo 140. Tekrarlar bu dosyada korunmuştur.

**141. Öğrenilmiş nesnenin farklı görünümünde hangi yol izlenir?**

Gerçek kamera açısı değil, farklı görünümü temsil etmek üzere kontrollü sayısal değişim kullanıldı: x=(−2.92,…,−2.92). Aynı öğrenilmiş graf yalnız recognize ile sorgulandı. COMPLETED, best=reported=owner=CONCEPT_1 ve E=26.8507470977 elde edildi. Kimlik/sayaç başlangıcı bu deneye özgüdür; bir fiziksel telefonun açı değişiminde bu sonucu alacağı iddia edilmez. Yol ve kanıtlar aşağıda/JSON'dadır; öğrenilmiş istatistikler değişmedi. Bu örnekte farklı görünüm daha genel kavrama döndü.

Graf sürümü: 343 → 343; karşılaşma sırası: 162 → 162; BACKGROUND count: 162 → 162.

| Düğüm | exclusive önce→sonra | aggregate önce→sonra | Son anlamsal ebeveynler |
|---|---:|---:|---|
| CONCEPT_1 | 25 → 25 | 78 → 78 |  |
| CONCEPT_2 | 28 → 28 | 76 → 76 |  |
| CONCEPT_3 | 53 → 53 | 53 → 53 | CONCEPT_1 |
| CONCEPT_4 | 31 → 31 | 31 → 31 | CONCEPT_2 |
| CONCEPT_6 | 17 → 17 | 17 → 17 | CONCEPT_2 |

Eklenen bağlantılar: yok.
Kaldırılan bağlantılar: yok.


Sorgu çıktısı: `status=COMPLETED`, `best=CONCEPT_1`, `reported=CONCEPT_1`, `canonical_owner=CONCEPT_1`, `evidence_score=26.850747097715825`.

Yürütme kenarları (kaydedilen sıra): düzey 0: ENTRY-1 → CONCEPT_1; düzey 1: CONCEPT_1 → CONCEPT_3.

Kaydedilen fonksiyon girişi: 125. Tam sıra: fonksiyon_izleri.txt, Senaryo 141. Tekrarlar bu dosyada korunmuştur.

**142. Yanlış isimle öğretimde NRA ve görsel bellek nasıl davranır?**

Sentetik GozBrain deneyi; Eye/ResNet/kamera kullanılmadı. NRA vektörü (−3,…,−3), görsel embedding e₁∈R²⁰⁴⁸. Aynı tohumlu iki boş GozBrain'e üçer örnek verildi; birine “kitap”, diğerine “telefon” adı yazıldı. OBJECT_1 iki durumda da üç örneğe ulaştı; ilkinde görsel cevap “kitap”, ikincide “telefon” oldu. İki NRA'nın öğrenilmiş durum özetleri eşittir; names sözlükleri boştur ve henüz CONCEPT yoktur. Yanlış adın yanlış olduğu dışarıdan kabulümüzdür; sistem bunu semantik olarak bilmiyor. Fonksiyon profili yanlış adla üçüncü observe_image çağrısıdır.

| Düğüm | exclusive önce→sonra | aggregate önce→sonra | Son anlamsal ebeveynler |
|---|---:|---:|---|
| Etkin CONCEPT yok | — | — | — |

Kaydedilen fonksiyon girişi: 148. Tam sıra: fonksiyon_izleri.txt, Senaryo 142. Tekrarlar bu dosyada korunmuştur.

**143. Benzer kavramlarda birleşme nasıl gerçekleşir?**

Kontrollü başlangıç grafı: birbirine çok yakın sayısal örneklerden oluşturulmuş iki kök, CONCEPT_1 ve CONCEPT_2; her birinin exclusive/aggregate sayısı 24. Bu örnekte doğal bir akışın kendiliğinden birleşme önerdiği iddia edilmez: rakip sayacı açıkça 5 yapıldı; gölge değerlendirmeye uygun güncelleme kümeleri dönüşümlü olarak sağlandı. `propose_merges → observe_merges → merge_scene_closed → decide_merges` gerçek hesaplarıyla Nv=Nc=12, Gv=−2.0037505915, Gc=0 elde edildi; kabul koşulu geçti. Bağlam sözlüğü bu fixture'da boştur, bu yüzden bağlam kazancı sıfırdır. Ardından gerçek transaction/apply_merge çalıştı; eşit sayımda CONCEPT_1 yaşadı, count=48 oldu, CONCEPT_2 yönlendirmesi CONCEPT_1'e bağlandı. BACKGROUND 48 kaldı: gölge sınama kayıtları üretim istatistiğine tekrar eklenmedi. Profil uygulama transaction'ıdır.

Graf sürümü: 0 → 1; karşılaşma sırası: 48 → 48; BACKGROUND count: 48 → 48.

| Düğüm | exclusive önce→sonra | aggregate önce→sonra | Son anlamsal ebeveynler |
|---|---:|---:|---|
| CONCEPT_1 | 24 → 48 | 24 → 48 |  |
| CONCEPT_2 | 24 → yok | 24 → yok | düğüm kaldırıldı |

Eklenen bağlantılar: yok.
Kaldırılan bağlantılar: ENTRY: ENTRY-1 → CONCEPT_2.

Kaydedilen fonksiyon girişi: 346. Tam sıra: fonksiyon_izleri.txt, Senaryo 143. Tekrarlar bu dosyada korunmuştur.

**144. Yeni alt kavram eklenince routing nasıl değişir?**

Kontrollü parent havuzu: CONCEPT_1'in başlangıç exclusive=aggregate sayısı 36'dır; son 12 kayıt iki sıkı kümeye ayrılır. `propose_candidates` gerçek kümeleme/kazanç ön filtresiyle CONCEPT_2 ve CONCEPT_3 adaylarını üretir. CONCEPT_2'nin üyeleri [25,26,27,28,29,30]; uygun ileri gölge girdileri açıkça sağlanarak N=8 ve G=22.5791706904 elde edildi. Kabul koşulu gerçek decide_candidates ile kontrol edildi. Transaction içinde activate sonrası CONCEPT_1 exclusive 36→30, aggregate 36→36; CONCEPT_2 exclusive=aggregate=6. Anlamsal CONCEPT_1→CONCEPT_2 ve aynı routing kaydı eklendi. ENTRY-1 hâlâ CONCEPT_1'e gider; kapasite aşılmadığından INDEX doğmaz. Üst kavram değişimi ve bütün s1/s2 farkları JSON'dadır; profil doğum transaction'ıdır.

Graf sürümü: 0 → 1; karşılaşma sırası: 36 → 36; BACKGROUND count: 36 → 36.

| Düğüm | exclusive önce→sonra | aggregate önce→sonra | Son anlamsal ebeveynler |
|---|---:|---:|---|
| CONCEPT_1 | 36 → 30 | 36 → 36 |  |
| CONCEPT_2 | yok → 6 | yok → 6 | CONCEPT_1 |

Eklenen bağlantılar: anlamsal: CONCEPT_1 → CONCEPT_2; routing: CONCEPT_1 → CONCEPT_2.
Kaldırılan bağlantılar: yok.

Kaydedilen fonksiyon girişi: 435. Tam sıra: fonksiyon_izleri.txt, Senaryo 144. Tekrarlar bu dosyada korunmuştur.

**145. Belirsiz gözlem yeni kavramdan sonra nasıl değerlendirilir?**

İlk doğal doğumdan hemen önceki gerçek durum kopyalandı; henüz etkin kavram yoktu, aday vardı. Başlangıç koşulunu açık kurmak için −3 vektörlü observation_id=20, ENTRY-1 altında unresolved kaydı olarak eklendi; bu kaydın önceki kısmi sorgusu deneyde tekrar çalıştırılmadı. Sonra observation_id=21 için gerçek System.observe çalıştı. Pekiştirme CONCEPT_1'i yedi ilk üyeyle doğurdu; G=17.0001328906, N=8. Aynı pekiştirmede audit_unresolved, saklanan 20 numaralı gözlemi yeni grafla güçlü tanıdı ve move_assignment ile CONCEPT_1'e taşıdı. Yeni kavram count=8, BACKGROUND count=21 oldu; eski gözlem ikinci kez BACKGROUND'a eklenmedi. Unresolved 20 kaydı kaldırıldı. Yeni 21 numaralı gözlemin dönen sonucu doğum öncesi NO_MATCH olabilir; eski 20'nin yeniden atanması ayrı aşamadır.

Graf sürümü: 37 → 40; karşılaşma sırası: 20 → 21; BACKGROUND count: 20 → 21.

| Düğüm | exclusive önce→sonra | aggregate önce→sonra | Son anlamsal ebeveynler |
|---|---:|---:|---|
| CONCEPT_1 | yok → 8 | yok → 8 |  |

Eklenen bağlantılar: ENTRY: ENTRY-1 → CONCEPT_1.
Kaldırılan bağlantılar: yok.


Sorgu çıktısı: `status=NO_MATCH`, `best=None`, `reported=None`, `canonical_owner=None`, `evidence_score=None`.

Kaydedilen fonksiyon girişi: 1118. Tam sıra: fonksiyon_izleri.txt, Senaryo 145. Tekrarlar bu dosyada korunmuştur.

**146. Çok ebeveynli kavrama atamada hangi istatistikler güncellenir?**

Kontrollü çok ebeveynli graf: CONCEPT_1=R; R→CONCEPT_2=A ve R→CONCEPT_3=B; A,B→CONCEPT_4=C. Her düğümde 24 doğrudan başlangıç gözlemi vardır. Gerçek System.observe, x=(3,…,3) için COMPLETED ve E=28.6330655777 ile CONCEPT_4'ü sahip seçti. Güncelleme kümesi dört kimliğin kümesidir. C exclusive/aggregate 24→25; A ve B aggregate 48→49; R aggregate 96→97. R,A,B exclusive 24 kalır. R iki farklı yoldan ata olmasına rağmen bir artar. Her boyutta Δn=1, Δs1=768, Δs2=589824 ilgili aggregate'lere eklenir; aynı katkı yalnız C exclusive'ine gider. Yeni kenar yoktur; zarflar güncellenir.

Graf sürümü: 0 → 1; karşılaşma sırası: 96 → 97; BACKGROUND count: 96 → 97.

| Düğüm | exclusive önce→sonra | aggregate önce→sonra | Son anlamsal ebeveynler |
|---|---:|---:|---|
| CONCEPT_1 | 24 → 24 | 96 → 97 |  |
| CONCEPT_2 | 24 → 24 | 48 → 49 | CONCEPT_1 |
| CONCEPT_3 | 24 → 24 | 48 → 49 | CONCEPT_1 |
| CONCEPT_4 | 24 → 25 | 24 → 25 | CONCEPT_2, CONCEPT_3 |

Eklenen bağlantılar: yok.
Kaldırılan bağlantılar: yok.


Sorgu çıktısı: `status=COMPLETED`, `best=CONCEPT_4`, `reported=CONCEPT_4`, `canonical_owner=CONCEPT_4`, `evidence_score=28.63306557768378`.

Yürütme kenarları (kaydedilen sıra): düzey 0: ENTRY-1 → CONCEPT_1; düzey 1: CONCEPT_1 → CONCEPT_3; düzey 1: CONCEPT_1 → CONCEPT_2; düzey 2: CONCEPT_2 → CONCEPT_4.

Kaydedilen fonksiyon girişi: 440. Tam sıra: fonksiyon_izleri.txt, Senaryo 146. Tekrarlar bu dosyada korunmuştur.

**147. Yetersiz bütçede kısmi sonuç nasıl oluşur?**

146 sonrasındaki grafın kopyası `query_budget=budget_max=1` ile sorgulandı. ENTRY-1→CONCEPT_1 açıldı; E=−0.0583452711. CONCEPT_3 (U≈28.8908883929) ve CONCEPT_2 (U≈28.8050804389) bütçe nedeniyle açılmamış olarak izlendi. İkisi de 6 eşiğinin üzerinde olabileceği için NO_MATCH değil PARTIAL_BUDGET çıktı. best=CONCEPT_1 fakat reported ve owner yok. budget_max=1 olduğundan tekrar yapılmadı. Salt sorgu istatistikleri değiştirmez; aynı sonuç learn'e verilse unresolved_below_T ve ENTRY unresolved yolu kullanılırdı.

Graf sürümü: 1 → 1; karşılaşma sırası: 97 → 97; BACKGROUND count: 97 → 97.

| Düğüm | exclusive önce→sonra | aggregate önce→sonra | Son anlamsal ebeveynler |
|---|---:|---:|---|
| CONCEPT_1 | 24 → 24 | 97 → 97 |  |
| CONCEPT_2 | 24 → 24 | 49 → 49 | CONCEPT_1 |
| CONCEPT_3 | 24 → 24 | 49 → 49 | CONCEPT_1 |
| CONCEPT_4 | 25 → 25 | 25 → 25 | CONCEPT_2, CONCEPT_3 |

Eklenen bağlantılar: yok.
Kaldırılan bağlantılar: yok.


Sorgu çıktısı: `status=PARTIAL_BUDGET`, `best=CONCEPT_1`, `reported=None`, `canonical_owner=None`, `evidence_score=-0.0583452711232999`.

Yürütme kenarları (kaydedilen sıra): düzey 0: ENTRY-1 → CONCEPT_1.

Kaydedilen fonksiyon girişi: 83. Tam sıra: fonksiyon_izleri.txt, Senaryo 147. Tekrarlar bu dosyada korunmuştur.

**148. Kısayol normal yola göre hangi işlemleri atlar?**

Aynı çok ebeveynli graf ve aynı x için önce normal recognize çalıştı. Sonra kısayol için CONCEPT_4 hit_tracker değeri açıkça 5 yapıldı ve gerçek maintain_shortcuts çalıştırıldı. Normal yürütme ENTRY-1→CONCEPT_1→CONCEPT_2→CONCEPT_4 yoluyla hedefe ulaştı; diğer ebeveyn CONCEPT_3 de ziyaret edildi. Kısayolda ENTRY-1→CONCEPT_4 doğrudan açıldı; CONCEPT_1,2,3 yine açıldı. Bu gerçek ölçümde kavram ziyaret sayısı 4→4 kaldı; EXPAND mesajı 2→1, REPORT hops 8→6, EXPAND hops 3→1 oldu. Aynı kavram tekrar açılmadı; best ve kanıt değişmedi. Dolayısıyla kısayol “bütün normal dalları atlar” demek değildir; bu örnekte hedefin yolu ve kontrol taşıması kısaldı.

| Düğüm | exclusive önce→sonra | aggregate önce→sonra | Son anlamsal ebeveynler |
|---|---:|---:|---|
| CONCEPT_1 | yok → 24 | yok → 97 |  |
| CONCEPT_2 | yok → 24 | yok → 49 | CONCEPT_1 |
| CONCEPT_3 | yok → 24 | yok → 49 | CONCEPT_1 |
| CONCEPT_4 | yok → 25 | yok → 25 | CONCEPT_2, CONCEPT_3 |

Kaydedilen fonksiyon girişi: 195. Tam sıra: fonksiyon_izleri.txt, Senaryo 148. Tekrarlar bu dosyada korunmuştur.

**149. Kapatıp açınca öğrenilmiş graf nasıl geri yüklenir?**

Kullanıcı belleğinden bağımsız iki kalıcılık deneyi yapıldı. 142'deki sentetik GozBrain, bu rapor klasöründeki isolated_state.pkl dosyasına GozBrain.save ile yazılıp GozBrain.load ile okundu; NRA durum özeti eşit ve OBJECT_1 görsel tanıması korundu. Bu küçük GozBrain henüz kavram doğurmamıştı. Ayrıca 162 gözlemle gerçekten öğrenilmiş, beş etkin CONCEPT içeren saf System isolated_core.pkl dosyasına pickle ile yazılıp okundu; graf/istatistik özeti birebir eşit bulundu. GozBrain yükleme profili kaydedildi; gerçek sunucu başlatılmadı, dolayısıyla model/kalibrasyon açılış kontrolü burada çalıştırılmış sayılmaz. Üretim açılış sırası Eye → _load → GozBrain.load → dim/calib_id kontrolüdür.

Kaydedilen fonksiyon girişi: 1. Tam sıra: fonksiyon_izleri.txt, Senaryo 149. Tekrarlar bu dosyada korunmuştur.

**150. Kamerasız, yalnız sayısal NRA nasıl öğrenir ve tanır?**

135–141'in doğal akışı yalnız System, FeatureSchema ve EncounterRecord ile çalıştı; görüntü, ResNet, nesne adı veya VisualMemory yoktu. 162 gözlemden sonra etkin kavramlar CONCEPT_1, CONCEPT_2, CONCEPT_3, CONCEPT_4, CONCEPT_6 oldu. CONCEPT_3'ün ebeveyni CONCEPT_1; CONCEPT_4 ve CONCEPT_6'nın ebeveyni CONCEPT_2. CONCEPT_5, bu doğal akışta CONCEPT_3'e birleşmiştir; learned.redirect içinde CONCEPT_5→CONCEPT_3 vardır ve izole pickle'daki kimlik statüsü MERGED_INTO:CONCEPT_3'tür. Kimlikler yeniden numaralandırılmaz. İki sentetik kaynak kümesi sonuçta beş etkin kavram üretti; bire bir nesne kimliği garantisi yoktur. Son sayısal sorgu aşağıdadır. Öğrenilmiş graf full yapısal denetimden geçti. API kullanımı örneği belgenin sonunda verilmiştir.

| Düğüm | exclusive önce→sonra | aggregate önce→sonra | Son anlamsal ebeveynler |
|---|---:|---:|---|
| CONCEPT_1 | yok → 25 | yok → 78 |  |
| CONCEPT_2 | yok → 28 | yok → 76 |  |
| CONCEPT_3 | yok → 53 | yok → 53 | CONCEPT_1 |
| CONCEPT_4 | yok → 31 | yok → 31 | CONCEPT_2 |
| CONCEPT_6 | yok → 17 | yok → 17 | CONCEPT_2 |


Sorgu çıktısı: `status=COMPLETED`, `best=CONCEPT_3`, `reported=CONCEPT_3`, `canonical_owner=CONCEPT_3`, `evidence_score=32.61101937089733`.

Yürütme kenarları (kaydedilen sıra): düzey 0: ENTRY-1 → CONCEPT_1; düzey 1: CONCEPT_1 → CONCEPT_3.

Kaydedilen fonksiyon girişi: 131. Tam sıra: fonksiyon_izleri.txt, Senaryo 150. Tekrarlar bu dosyada korunmuştur.

**Çekirdeği kameradan bağımsız çağırma örneği**

Bu örnek başlangıç çağrısını gösterir; tek gözlemle kavram doğacağını iddia etmez. Çalıştırılmış tam akış trace_scenarios.py içindedir.

```python
import numpy as np
from nra import Config
from nra.schema import FeatureSchema, EncounterRecord
from nra.system import System

schema = FeatureSchema.make(8, 0)
system = System(schema, Config(seed=1))  # çekirdek varsayılanları
x = np.full(8, -3.0)                  # 1/256 adımına uygun
rec = EncounterRecord(1, 1, 1, 0.0, x, np.ones(8, bool))
recognition_before_learning, learning = system.observe(rec)
system.close_scene(1)
query = EncounterRecord(-1, -1, 2, 1.0, x, np.ones(8, bool))
answer = system.recognize(system.observation(query))
```

**Kanıt dosyaları ve yeniden üretim**

- `trace_scenarios.py`: 16 senaryonun çalıştırılabilir üreticisi. Kimlik, başarı koşulları, istatistik eşitlikleri ve full yapısal kontroller assert ile doğrulanır.
- `scenario_traces.json`: kullanılan cfg, kaynak hash'leri, senaryo girdileri, önce/sonra bütün istatistik dizileri, atamalar, bağlantılar ve çağrı sıraları.
- `fonksiyon_izleri.txt`: gerçek Python fonksiyon girişlerinin senaryo bazında eksiksiz sırası; tekrarlar korunur.
- `istatistik_farklari.txt`: BACKGROUND ve kavram exclusive/aggregate n/s1/s2 farkları; sorgularda sıfır fark da görünür.
- `isolated_state.pkl`, `isolated_core.pkl`: yalnız bu incelemenin sentetik kalıcılık çıktıları.
- `build_report.py`: bu metni, PDF'yi ve Word belgesini üretir; kaynak uygulamayı değiştirmez.

Çalıştırma (demo_webcam dizininden):

```text
python makale/nra150/trace_scenarios.py
python makale/nra150/build_report.py
```

İncelemenin deneyleri mimari veri akışını gösterir. Gerçek kamera görüntülerinde doğruluk ölçümü yapılmamıştır. Sentetik fixture'da sağlanan rakip sayaçları, uygun atamalar veya retained kayıtlar, normal öğrenme akışının bunları kendiliğinden ürettiği şeklinde yorumlanmamalıdır.

**Kaynak dosya ve fonksiyon dizini**

Satır numaraları bu inceleme anındaki kaynak dosyalarına aittir.

- [core.py](/apps/webcam-demo/core.py:1): [DEMO_PARAMS (160)](/apps/webcam-demo/core.py:160), [DemoBrain (166)](/apps/webcam-demo/core.py:166), [_sentence (225)](/apps/webcam-demo/core.py:225), [close_scene (352)](/apps/webcam-demo/core.py:352), [recall (372)](/apps/webcam-demo/core.py:372), [set_name (361)](/apps/webcam-demo/core.py:361)
- [goz.html](/apps/webcam-demo/goz.html:1)
- [goz.py](/apps/webcam-demo/goz.py:1): [Eye.embed (85)](/apps/webcam-demo/goz.py:85), [Eye.reduce (92)](/apps/webcam-demo/goz.py:92)
- [goz_core.py](/apps/webcam-demo/goz_core.py:1): [GOZ_PARAMS (32)](/apps/webcam-demo/goz_core.py:32), [GozBrain.save (176)](/apps/webcam-demo/goz_core.py:176), [_record (145)](/apps/webcam-demo/goz_core.py:145), [_scale (138)](/apps/webcam-demo/goz_core.py:138), [_visual_result (87)](/apps/webcam-demo/goz_core.py:87), [import_visual_samples (52)](/apps/webcam-demo/goz_core.py:52), [load (183)](/apps/webcam-demo/goz_core.py:183), [observe_image (104)](/apps/webcam-demo/goz_core.py:104), [recognize_image (100)](/apps/webcam-demo/goz_core.py:100), [save (176)](/apps/webcam-demo/goz_core.py:176), [set_object_name (125)](/apps/webcam-demo/goz_core.py:125), [status (148)](/apps/webcam-demo/goz_core.py:148)
- [goz_server.py](/apps/webcam-demo/goz_server.py:1): [Handler (97)](/apps/webcam-demo/goz_server.py:97), [Handler.do_POST (173)](/apps/webcam-demo/goz_server.py:173), [_load (48)](/apps/webcam-demo/goz_server.py:48), [_log_sample (88)](/apps/webcam-demo/goz_server.py:88)
- [nra/candidates.py](/src/nra/candidates.py:1): [Candidate.observe (47)](/src/nra/candidates.py:47), [_fit_hard_em (85)](/src/nra/candidates.py:85), [activate (253)](/src/nra/candidates.py:253), [decide_candidates (289)](/src/nra/candidates.py:289), [hard_em (120)](/src/nra/candidates.py:120), [propose_candidates (185)](/src/nra/candidates.py:185), [refresh_pool (147)](/src/nra/candidates.py:147), [retire (281)](/src/nra/candidates.py:281)
- [nra/config.py](/src/nra/config.py:1): [Params (78)](/src/nra/config.py:78)
- [nra/envelope.py](/src/nra/envelope.py:1): [EnvTable (80)](/src/nra/envelope.py:80), [EnvTable.bounds (146)](/src/nra/envelope.py:146), [Envelope (26)](/src/nra/envelope.py:26)
- [nra/graph.py](/src/nra/graph.py:1): [AuditLog (142)](/src/nra/graph.py:142), [ConceptNode (51)](/src/nra/graph.py:51), [LinkCounter (20)](/src/nra/graph.py:20), [LinkCounter.mean (28)](/src/nra/graph.py:28), [State (176)](/src/nra/graph.py:176)
- [nra/ids.py](/src/nra/ids.py:1): [IdRegistry (40)](/src/nra/ids.py:40), [resolve (93)](/src/nra/ids.py:93)
- [nra/indexing.py](/src/nra/indexing.py:1): [_fix_overflow (121)](/src/nra/indexing.py:121), [propagate_envelopes (228)](/src/nra/indexing.py:228), [quadratic_split (48)](/src/nra/indexing.py:48), [remove_record (182)](/src/nra/indexing.py:182)
- [nra/invariants.py](/src/nra/invariants.py:1): [check_envelopes (190)](/src/nra/invariants.py:190), [check_inv13 (265)](/src/nra/invariants.py:265), [check_inv4 (163)](/src/nra/invariants.py:163), [check_structural (321)](/src/nra/invariants.py:321)
- [nra/learning.py](/src/nra/learning.py:1): [_spec_success (89)](/src/nra/learning.py:89), [apply_stats (108)](/src/nra/learning.py:108), [close_scene (238)](/src/nra/learning.py:238), [common_ancestor (41)](/src/nra/learning.py:41), [entry_scene (234)](/src/nra/learning.py:234), [learn (117)](/src/nra/learning.py:117), [zone_of (31)](/src/nra/learning.py:31)
- [nra/memory.py](/src/nra/memory.py:1): [Episode (111)](/src/nra/memory.py:111), [EpisodeMemory (123)](/src/nra/memory.py:123), [EpisodeMemory.add (136)](/src/nra/memory.py:136), [Reservoir (33)](/src/nra/memory.py:33), [SceneSketch (168)](/src/nra/memory.py:168)
- [nra/merge.py](/src/nra/merge.py:1): [ContextModel (25)](/src/nra/merge.py:25), [apply_merge (186)](/src/nra/merge.py:186), [decide_merges (171)](/src/nra/merge.py:171), [propose_merges (93)](/src/nra/merge.py:93)
- [nra/messages.py](/src/nra/messages.py:1): [Cost (70)](/src/nra/messages.py:70), [Message (31)](/src/nra/messages.py:31)
- [nra/model.py](/src/nra/model.py:1): [evidence (149)](/src/nra/model.py:149), [logpdf_parts (134)](/src/nra/model.py:134), [posterior_predictive (81)](/src/nra/model.py:81), [prior_from_predictive (70)](/src/nra/model.py:70)
- [nra/promotion.py](/src/nra/promotion.py:1): [apply_promotion (107)](/src/nra/promotion.py:107)
- [nra/recall.py](/src/nra/recall.py:1): [_direct (70)](/src/nra/recall.py:70), [_subtree_sketch (96)](/src/nra/recall.py:96), [lift_lcb (30)](/src/nra/recall.py:30), [recall_associations (149)](/src/nra/recall.py:149), [recall_episodes (169)](/src/nra/recall.py:169)
- [nra/recognition.py](/src/nra/recognition.py:1): [QueryState._open (230)](/src/nra/recognition.py:230), [QueryState._select (195)](/src/nra/recognition.py:195), [QueryState.start (256)](/src/nra/recognition.py:256), [Snapshot (24)](/src/nra/recognition.py:24), [handle_recognize (64)](/src/nra/recognition.py:64), [run_query (367)](/src/nra/recognition.py:367)
- [nra/schema.py](/src/nra/schema.py:1): [FeatureSchema (20)](/src/nra/schema.py:20), [Observation.from_record (94)](/src/nra/schema.py:94), [quantize (42)](/src/nra/schema.py:42)
- [nra/selection.py](/src/nra/selection.py:1): [Unopened (31)](/src/nra/selection.py:31), [select_result (97)](/src/nra/selection.py:97), [status_from (153)](/src/nra/selection.py:153)
- [nra/stats.py](/src/nra/stats.py:1): [SuffStats (13)](/src/nra/stats.py:13), [SuffStats.add (23)](/src/nra/stats.py:23)
- [nra/structure.py](/src/nra/structure.py:1): [move_assignment (37)](/src/nra/structure.py:37), [new_concept (56)](/src/nra/structure.py:56), [union_stats (12)](/src/nra/structure.py:12)
- [nra/system.py](/src/nra/system.py:1): [System (28)](/src/nra/system.py:28), [audit_unresolved (190)](/src/nra/system.py:190), [consolidate (129)](/src/nra/system.py:129), [maintain_shortcuts (237)](/src/nra/system.py:237), [observe (65)](/src/nra/system.py:65), [recognize (55)](/src/nra/system.py:55), [transaction (110)](/src/nra/system.py:110)
- [visual_memory.py](/apps/webcam-demo/visual_memory.py:1): [learn (62)](/apps/webcam-demo/visual_memory.py:62), [match (48)](/apps/webcam-demo/visual_memory.py:48), [normalize (25)](/apps/webcam-demo/visual_memory.py:25)
