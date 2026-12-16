"""Assemble recorded scenarios and render the 150-answer report as PDF/DOCX.

Only files in this report directory are written. Does not import the server.
"""
from pathlib import Path
import ast
import hashlib
import html
import json
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent.parent
MD = HERE / 'NRA_v01_150_Questions_Answers.md'
MARKER = '**135–150. Çalıştırılmış uçtan uca senaryolar**'

TITLES = {
135:'Tamamen boş grafa ilk gözlem verildiğinde ne olur?',
136:'Aynı nesne ikinci kez gösterildiğinde ne değişir?',
137:'Yeterli benzer gözlemle ilk kavram nasıl doğar?',
138:'Benzer fakat farklı özellikteki nesne geldiğinde ne olur?',
139:'Tamamen ilişkisiz yeni nesne hangi düğümleri etkiler?',
140:'İki kavram aynı sahnede hangi bağlantıları oluşturur?',
141:'Öğrenilmiş nesnenin farklı görünümünde hangi yol izlenir?',
142:'Yanlış isimle öğretimde NRA ve görsel bellek nasıl davranır?',
143:'Benzer kavramlarda birleşme nasıl gerçekleşir?',
144:'Yeni alt kavram eklenince routing nasıl değişir?',
145:'Belirsiz gözlem yeni kavramdan sonra nasıl değerlendirilir?',
146:'Çok ebeveynli kavrama atamada hangi istatistikler güncellenir?',
147:'Yetersiz bütçede kısmi sonuç nasıl oluşur?',
148:'Kısayol normal yola göre hangi işlemleri atlar?',
149:'Kapatıp açınca öğrenilmiş graf nasıl geri yüklenir?',
150:'Kamerasız, yalnız sayısal NRA nasıl öğrenir ve tanır?',
}

NOTES = {
135:'''Doğal çekirdek çağrısı. Yeni System'de yalnız ENTRY-1 ve BACKGROUND vardır; CONCEPT/INDEX yoktur. Sekiz sürekli boyutun hepsi −3, maske bütünüyle true; observation_id=1, scene_id=1. `System.observe → run_query` boş giriş tablosundan NO_MATCH verir. `learn` kaydı ENTRY-1'e atar, havuza ve unexplained olay belleğine ekler. Her boyutta n=1, s1=−768, s2=589824 olur; BACKGROUND count=1. Kavram düğümü/kenarı açılmaz. Fonksiyon profili tüm observe çağrısını kapsar.''',
136:'''Aynı System'e aynı vektör ikinci kez, aynı scene_id=1 ile verilir. Yeni observation_id=2'dir; ilk kaydın üstüne yazılmaz. Yine NO_MATCH ve ENTRY-1 sahipliği oluşur. Havuz [1,2], BACKGROUND count=2, her boyutta n=2, s1=−1536, s2=1179648 olur. Kavram hâlâ yoktur; altı üyelik ve iki sahnelik aday koşulları sağlanmamıştır. Bu kayıttan sonra deney scene 1'i kapatır.''',
137:'''Doğal öğrenme; elle kavram eklenmedi. İlk iki gözlemden sonra merkezleri (−3,…,−3) ve (+3,…,+3) olan iki sayısal kaynak dönüşümlü verildi; sekiz boyutta normal gürültü standart sapması 0.1, veri tohumu 7. Her yeni gözlem ayrı sahnede kapatıldı. Demo ayarları kullanıldı. 12. gözlem sonunda CONCEPT_1 aday kimliği ayrıldı. 20. gözlemde sekiz ileri deneme ve G=15.9126698524 ile kabul edildi. Üyeler [1,2,3,5,7,9,11]; yedi kayıt ENTRY-1 sahipliğinden CONCEPT_1'e geçti. exclusive=aggregate=7; anlamsal ebeveyn yok, ENTRY-1→CONCEPT_1 routing kaydı oluştu. BACKGROUND count=20; üye taşıma bunu 27 yapmadı. 13–20 arasındaki deneme kayıtları topluca yeni kavrama aktarılmadı. Bu observe çağrısının döndürdüğü pre-learning sonuç hâlâ NO_MATCH'tir; doğum aynı çağrının sonunda oldu.''',
138:'''Doğal öğrenilmiş 162 gözlemli grafın kopyası kullanıldı; bu tek adımda yapısal pekiştirme kapatıldı ki hızlı öğrenme etkisi ayrı görülsün. Girdi (−2.55,…,−2.55), observation_id=163. Merkez −3'e yakın görünmesine rağmen sonuç NO_MATCH oldu: yakınlık tek başına tanıma garantisi değildir. ENTRY-1 havuz/olay kaydı ve BACKGROUND güncellendi; hiçbir kavram exclusive/aggregate sayımı artmadı. Routing sırasında değerlendirilen veya budanan dallar JSON result alanındadır. İşlem yeni düğüm/kenar oluşturmadı.''',
139:'''138'den bağımsız, aynı 162 gözlemli grafın başka kopyası kullanıldı. Girdi bütün boyutlarda +14, observation_id=163. NO_MATCH sonucu ENTRY-1 sahipliği verdi; BACKGROUND ve giriş depoları değişti, kavram özellik istatistikleri değişmedi. Bu adımda yapı bakımı kapalıdır; yeterli benzer kayıt daha sonra birikirse normal aday koşulları uygulanabilir, burada yeni kavram doğduğu iddia edilmez.''',
140:'''Öğrenilmiş grafın kopyasında −3 ve +3 merkez vektörleri scene_id=201 altında art arda öğretildi; sahipler sırasıyla CONCEPT_3 ve CONCEPT_2 oldu. İlk gözlemde CONCEPT_3 exclusive/aggregate ve atası CONCEPT_1 aggregate bir artar. İkincide CONCEPT_2 exclusive/aggregate bir artar. İki öğretimden SONRA, kapanıştan ÖNCE alınan tablo aşağıdadır; bu nedenle tabloda özellik sayaçları kapanışla değişmez. `close_scene(201)` iki yönlü yeni çağrışımı açar: CONCEPT_3→CONCEPT_2=(trials 25,successes 1), ters yön=(52,1). Önceki tekil sahneler trials başlangıcına dahildir. Koşullu ortalamalar 2/27 ve 2/54 olur. CONCEPT_1 yalnız ata olduğu için DIRECT arkadaş olarak eklenmez. Profil burada sahne kapanışını kapsar.''',
141:'''Gerçek kamera açısı değil, farklı görünümü temsil etmek üzere kontrollü sayısal değişim kullanıldı: x=(−2.92,…,−2.92). Aynı öğrenilmiş graf yalnız recognize ile sorgulandı. COMPLETED, best=reported=owner=CONCEPT_1 ve E=26.8507470977 elde edildi. Kimlik/sayaç başlangıcı bu deneye özgüdür; bir fiziksel telefonun açı değişiminde bu sonucu alacağı iddia edilmez. Yol ve kanıtlar aşağıda/JSON'dadır; öğrenilmiş istatistikler değişmedi. Bu örnekte farklı görünüm daha genel kavrama döndü.''',
142:'''Sentetik GozBrain deneyi; Eye/ResNet/kamera kullanılmadı. NRA vektörü (−3,…,−3), görsel embedding e₁∈R²⁰⁴⁸. Aynı tohumlu iki boş GozBrain'e üçer örnek verildi; birine “kitap”, diğerine “telefon” adı yazıldı. OBJECT_1 iki durumda da üç örneğe ulaştı; ilkinde görsel cevap “kitap”, ikincide “telefon” oldu. İki NRA'nın öğrenilmiş durum özetleri eşittir; names sözlükleri boştur ve henüz CONCEPT yoktur. Yanlış adın yanlış olduğu dışarıdan kabulümüzdür; sistem bunu semantik olarak bilmiyor. Fonksiyon profili yanlış adla üçüncü observe_image çağrısıdır.''',
143:'''Kontrollü başlangıç grafı: birbirine çok yakın sayısal örneklerden oluşturulmuş iki kök, CONCEPT_1 ve CONCEPT_2; her birinin exclusive/aggregate sayısı 24. Bu örnekte doğal bir akışın kendiliğinden birleşme önerdiği iddia edilmez: rakip sayacı açıkça 5 yapıldı; gölge değerlendirmeye uygun güncelleme kümeleri dönüşümlü olarak sağlandı. `propose_merges → observe_merges → merge_scene_closed → decide_merges` gerçek hesaplarıyla Nv=Nc=12, Gv=−2.0037505915, Gc=0 elde edildi; kabul koşulu geçti. Bağlam sözlüğü bu fixture'da boştur, bu yüzden bağlam kazancı sıfırdır. Ardından gerçek transaction/apply_merge çalıştı; eşit sayımda CONCEPT_1 yaşadı, count=48 oldu, CONCEPT_2 yönlendirmesi CONCEPT_1'e bağlandı. BACKGROUND 48 kaldı: gölge sınama kayıtları üretim istatistiğine tekrar eklenmedi. Profil uygulama transaction'ıdır.''',
144:'''Kontrollü parent havuzu: CONCEPT_1'in başlangıç exclusive=aggregate sayısı 36'dır; son 12 kayıt iki sıkı kümeye ayrılır. `propose_candidates` gerçek kümeleme/kazanç ön filtresiyle CONCEPT_2 ve CONCEPT_3 adaylarını üretir. CONCEPT_2'nin üyeleri [25,26,27,28,29,30]; uygun ileri gölge girdileri açıkça sağlanarak N=8 ve G=22.5791706904 elde edildi. Kabul koşulu gerçek decide_candidates ile kontrol edildi. Transaction içinde activate sonrası CONCEPT_1 exclusive 36→30, aggregate 36→36; CONCEPT_2 exclusive=aggregate=6. Anlamsal CONCEPT_1→CONCEPT_2 ve aynı routing kaydı eklendi. ENTRY-1 hâlâ CONCEPT_1'e gider; kapasite aşılmadığından INDEX doğmaz. Üst kavram değişimi ve bütün s1/s2 farkları JSON'dadır; profil doğum transaction'ıdır.''',
145:'''İlk doğal doğumdan hemen önceki gerçek durum kopyalandı; henüz etkin kavram yoktu, aday vardı. Başlangıç koşulunu açık kurmak için −3 vektörlü observation_id=20, ENTRY-1 altında unresolved kaydı olarak eklendi; bu kaydın önceki kısmi sorgusu deneyde tekrar çalıştırılmadı. Sonra observation_id=21 için gerçek System.observe çalıştı. Pekiştirme CONCEPT_1'i yedi ilk üyeyle doğurdu; G=17.0001328906, N=8. Aynı pekiştirmede audit_unresolved, saklanan 20 numaralı gözlemi yeni grafla güçlü tanıdı ve move_assignment ile CONCEPT_1'e taşıdı. Yeni kavram count=8, BACKGROUND count=21 oldu; eski gözlem ikinci kez BACKGROUND'a eklenmedi. Unresolved 20 kaydı kaldırıldı. Yeni 21 numaralı gözlemin dönen sonucu doğum öncesi NO_MATCH olabilir; eski 20'nin yeniden atanması ayrı aşamadır.''',
146:'''Kontrollü çok ebeveynli graf: CONCEPT_1=R; R→CONCEPT_2=A ve R→CONCEPT_3=B; A,B→CONCEPT_4=C. Her düğümde 24 doğrudan başlangıç gözlemi vardır. Gerçek System.observe, x=(3,…,3) için COMPLETED ve E=28.6330655777 ile CONCEPT_4'ü sahip seçti. Güncelleme kümesi dört kimliğin kümesidir. C exclusive/aggregate 24→25; A ve B aggregate 48→49; R aggregate 96→97. R,A,B exclusive 24 kalır. R iki farklı yoldan ata olmasına rağmen bir artar. Her boyutta Δn=1, Δs1=768, Δs2=589824 ilgili aggregate'lere eklenir; aynı katkı yalnız C exclusive'ine gider. Yeni kenar yoktur; zarflar güncellenir.''',
147:'''146 sonrasındaki grafın kopyası `query_budget=budget_max=1` ile sorgulandı. ENTRY-1→CONCEPT_1 açıldı; E=−0.0583452711. CONCEPT_3 (U≈28.8908883929) ve CONCEPT_2 (U≈28.8050804389) bütçe nedeniyle açılmamış olarak izlendi. İkisi de 6 eşiğinin üzerinde olabileceği için NO_MATCH değil PARTIAL_BUDGET çıktı. best=CONCEPT_1 fakat reported ve owner yok. budget_max=1 olduğundan tekrar yapılmadı. Salt sorgu istatistikleri değiştirmez; aynı sonuç learn'e verilse unresolved_below_T ve ENTRY unresolved yolu kullanılırdı.''',
148:'''Aynı çok ebeveynli graf ve aynı x için önce normal recognize çalıştı. Sonra kısayol için CONCEPT_4 hit_tracker değeri açıkça 5 yapıldı ve gerçek maintain_shortcuts çalıştırıldı. Normal yürütme ENTRY-1→CONCEPT_1→CONCEPT_2→CONCEPT_4 yoluyla hedefe ulaştı; diğer ebeveyn CONCEPT_3 de ziyaret edildi. Kısayolda ENTRY-1→CONCEPT_4 doğrudan açıldı; CONCEPT_1,2,3 yine açıldı. Bu gerçek ölçümde kavram ziyaret sayısı 4→4 kaldı; EXPAND mesajı 2→1, REPORT hops 8→6, EXPAND hops 3→1 oldu. Aynı kavram tekrar açılmadı; best ve kanıt değişmedi. Dolayısıyla kısayol “bütün normal dalları atlar” demek değildir; bu örnekte hedefin yolu ve kontrol taşıması kısaldı.''',
149:'''Kullanıcı belleğinden bağımsız iki kalıcılık deneyi yapıldı. 142'deki sentetik GozBrain, bu rapor klasöründeki isolated_state.pkl dosyasına GozBrain.save ile yazılıp GozBrain.load ile okundu; NRA durum özeti eşit ve OBJECT_1 görsel tanıması korundu. Bu küçük GozBrain henüz kavram doğurmamıştı. Ayrıca 162 gözlemle gerçekten öğrenilmiş, beş etkin CONCEPT içeren saf System isolated_core.pkl dosyasına pickle ile yazılıp okundu; graf/istatistik özeti birebir eşit bulundu. GozBrain yükleme profili kaydedildi; gerçek sunucu başlatılmadı, dolayısıyla model/kalibrasyon açılış kontrolü burada çalıştırılmış sayılmaz. Üretim açılış sırası Eye → _load → GozBrain.load → dim/calib_id kontrolüdür.''',
150:'''135–141'in doğal akışı yalnız System, FeatureSchema ve EncounterRecord ile çalıştı; görüntü, ResNet, nesne adı veya VisualMemory yoktu. 162 gözlemden sonra etkin kavramlar CONCEPT_1, CONCEPT_2, CONCEPT_3, CONCEPT_4, CONCEPT_6 oldu. CONCEPT_3'ün ebeveyni CONCEPT_1; CONCEPT_4 ve CONCEPT_6'nın ebeveyni CONCEPT_2. CONCEPT_5, bu doğal akışta CONCEPT_3'e birleşmiştir; learned.redirect içinde CONCEPT_5→CONCEPT_3 vardır ve izole pickle'daki kimlik statüsü MERGED_INTO:CONCEPT_3'tür. Kimlikler yeniden numaralandırılmaz. İki sentetik kaynak kümesi sonuçta beş etkin kavram üretti; bire bir nesne kimliği garantisi yoktur. Son sayısal sorgu aşağıdadır. Öğrenilmiş graf full yapısal denetimden geçti. API kullanımı örneği belgenin sonunda verilmiştir.''',
}


def table_state(before, after):
    out=[]
    if before:
        out += [f"Graf sürümü: {before['version']} → {after['version']}; karşılaşma sırası: {before['seq']} → {after['seq']}; BACKGROUND count: {before['background']['count']} → {after['background']['count']}.", '']
    out += ['| Düğüm | exclusive önce→sonra | aggregate önce→sonra | Son anlamsal ebeveynler |', '|---|---:|---:|---|']
    old = before.get('nodes',{}) if before else {}
    for cid in sorted(set(old)|set(after['nodes']), key=lambda x:int(x.split('_')[1])):
        a,b=old.get(cid),after['nodes'].get(cid)
        def count(x,k): return str(x[k]['count']) if x else 'yok'
        out.append(f"| {cid} | {count(a,'exclusive')} → {count(b,'exclusive')} | {count(a,'aggregate')} → {count(b,'aggregate')} | {', '.join(b['parents']) if b else 'düğüm kaldırıldı'} |")
    if not old and not after['nodes']:
        out.append('| Etkin CONCEPT yok | — | — | — |')
    if before:
        def edges(st):
            ans={f"ENTRY: {st['entry']} → {c}" for c in st['entry_routes']}
            for cid,n in st['nodes'].items():
                ans|={f'anlamsal: {p} → {cid}' for p in n['parents']}
                ans|={f'routing: {cid} → {c}' for c in n['routing']}
                ans|={f'çağrışım: {cid} → {c}' for c in n['assoc']}
            return ans
        added,removed=edges(after)-edges(before),edges(before)-edges(after)
        out += ['', 'Eklenen bağlantılar: '+('; '.join(sorted(added)) or 'yok')+'.',
                'Kaldırılan bağlantılar: '+('; '.join(sorted(removed)) or 'yok')+'.']
    return '\n'.join(out)


def query_lines(q):
    fields=['status','best','reported','canonical_owner','evidence_score']
    out=['', 'Sorgu çıktısı: '+', '.join(f'`{k}={q.get(k)}`' for k in fields)+'.']
    if q.get('execution_path'):
        out += ['', 'Yürütme kenarları (kaydedilen sıra): '+ '; '.join(f'düzey {n}: {p} → {c}' for n,p,c in q['execution_path'])+'.']
    return '\n'.join(out)


def assemble(data):
    base=MD.read_text(encoding='utf-8').split(MARKER)[0].rstrip()
    sections=[base, MARKER,
      'Bu bölümde her deneyin kimlikleri kendi System örneğine aittir; farklı deneylerin CONCEPT_1 kimlikleri aynı kalıcı nesne değildir. Doğal akış ve kurulmuş başlangıç koşulları her yanıtta belirtilmiştir. Tablolar özellik count değerlerini gösterir; boyut başına n/s1/s2 dizileri, tüm sahiplikler, dallar ve tam fonksiyon sırası scenario_traces.json içindedir. Sayaç farkları ayrıca statistic_differences.txt dosyasına çıkarılmıştır. Profil, notta belirtilen işlem aralığını kapsar; fixture hazırlığı her zaman profilin parçası değildir.']
    for k in range(135,151):
        v=data['scenarios'][str(k)]
        parts=[f'**{k}. {TITLES[k]}**',NOTES[k]]
        if 'after' in v:
            parts.append(table_state(v.get('before'),v['after']))
        if k==150:
            parts.append(table_state(None,v['learned']))
        if 'result' in v and k!=149:
            parts.append(query_lines(v['result']))
        if k==150:
            parts.append(query_lines(v['query']))
        if 'calls' in v:
            parts.append(f"Kaydedilen fonksiyon girişi: {len(v['calls'])}. Tam sıra: function_traces.txt, Senaryo {k}. Tekrarlar bu dosyada korunmuştur.")
        sections.append('\n\n'.join(parts))
    sections += ['**Çekirdeği kameradan bağımsız çağırma örneği**',
'''Bu örnek başlangıç çağrısını gösterir; tek gözlemle kavram doğacağını iddia etmez. Çalıştırılmış tam akış trace_scenarios.py içindedir.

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
- `function_traces.txt`: gerçek Python fonksiyon girişlerinin senaryo bazında eksiksiz sırası; tekrarlar korunur.
- `statistic_differences.txt`: BACKGROUND ve kavram exclusive/aggregate n/s1/s2 farkları; sorgularda sıfır fark da görünür.
- `isolated_state.pkl`, `isolated_core.pkl`: yalnız bu incelemenin sentetik kalıcılık çıktıları.
- `build_report.py`: bu metni, PDF'yi ve Word belgesini üretir; kaynak uygulamayı değiştirmez.

Çalıştırma (apps/webcam-demo dizininden):

```text
python article/nra-150-questions/trace_scenarios.py
python article/nra-150-questions/build_report.py
```

İncelemenin deneyleri mimari veri akışını gösterir. Gerçek kamera görüntülerinde doğruluk ölçümü yapılmamıştır. Sentetik fixture'da sağlanan rakip sayaçları, uygun atamalar veya retained kayıtlar, normal öğrenme akışının bunları kendiliğinden ürettiği şeklinde yorumlanmamalıdır.
''']
    md='\n\n'.join(sections).strip()+'\n'
    numbers=[int(x) for x in re.findall(r'^\*\*(\d+)\. ',md,re.M)]
    assert numbers==list(range(1,151)), numbers
    MD.write_text(md,encoding='utf-8')
    traces=[]; deltas=[]
    for k in range(135,151):
        v=data['scenarios'][str(k)]
        traces += [f'=== Senaryo {k}: {TITLES[k]} ===', f"Koşul: {v['mode']}"]
        traces += [f'{i+1:04d} {name}' for i,name in enumerate(v.get('calls',[]))]
        if 'normal_calls' in v:
            traces += ['Normal yol ayrı profili:']+[f'{i+1:04d} {name}' for i,name in enumerate(v['normal_calls'])]
        traces.append('')
        if 'before' not in v or 'after' not in v:
            continue
        deltas.append(f'=== Senaryo {k} ===')
        before,after=v['before'],v['after']
        pairs=[('BACKGROUND',before['background'],after['background'])]
        ids=set(before['nodes'])|set(after['nodes'])
        for cid in sorted(ids):
            for kind in ['exclusive','aggregate']:
                a=before['nodes'].get(cid,{}).get(kind)
                b=after['nodes'].get(cid,{}).get(kind)
                pairs.append((f'{cid}.{kind}',a,b))
        for name,a,b in pairs:
            deltas.append(name)
            if a is None or b is None:
                deltas += [f'önce: {json.dumps(a)}',f'sonra: {json.dumps(b)}']
            else:
                deltas.append(f"count: {a['count']} -> {b['count']} (delta {b['count']-a['count']})")
                for key in ['n','s1','s2']:
                    delta=[y-x for x,y in zip(a[key],b[key])]
                    deltas += [f'  {key} önce: {a[key]}',f'  {key} sonra: {b[key]}',f'  {key} delta: {delta}']
        deltas.append('')
    (HERE/'function_traces.txt').write_text('\n'.join(traces),encoding='utf-8')
    (HERE/'statistic_differences.txt').write_text('\n'.join(deltas),encoding='utf-8')
    return md


def source_index(md):
    refs=sorted(set(re.findall(r'`((?:nra/)?[\w]+\.(?:py|html))(?::([^`]+))?`',md)))
    lines=['**Kaynak dosya ve fonksiyon dizini**','Satır numaraları bu inceleme anındaki kaynak dosyalarına aittir.']
    groups={}
    for file,func in refs:
        p=ROOT/'src'/file if file.startswith('nra/') else ROOT/'apps'/'webcam-demo'/file
        if not p.is_file():
            continue
        symbols={}
        if p.suffix=='.py':
            tree=ast.parse(p.read_text(encoding='utf-8'))
            def collect(body,prefix=''):
                for node in body:
                    if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
                        symbols[prefix+node.name]=node.lineno
                        symbols.setdefault(node.name,node.lineno)
                        collect(node.body,prefix+node.name+'.')
                    elif not prefix and isinstance(node,(ast.Assign,ast.AnnAssign)):
                        targets=node.targets if isinstance(node,ast.Assign) else [node.target]
                        for target in targets:
                            if isinstance(target,ast.Name):symbols[target.id]=node.lineno
            collect(tree.body)
        lineno=symbols.get(func,symbols.get(func.split('.')[-1],1)) if func else 1
        if func:
            assert func in symbols or func.split('.')[-1] in symbols,(file,func)
        items=groups.setdefault(file,[])
        if func:
            items.append(f'[{func} ({lineno})]({p.as_posix()}:{lineno})')
    for file,items in groups.items():
        p=ROOT/'src'/file if file.startswith('nra/') else ROOT/'apps'/'webcam-demo'/file
        lines.append(f'- [{file}]({p.as_posix()}:1)'+(': '+', '.join(items) if items else ''))
    return '\n\n'.join(lines[:2])+'\n\n'+'\n'.join(lines[2:])+'\n'


def render(md):
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from matplotlib import font_manager
    from docx import Document
    from docx.shared import Pt, Inches, RGBColor
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    for name,family,weight in [('Body','DejaVu Sans','normal'),('BodyBold','DejaVu Sans','bold'),('Mono','DejaVu Sans Mono','normal')]:
        font=font_manager.findfont(font_manager.FontProperties(family=family,weight=weight))
        pdfmetrics.registerFont(TTFont(name,font))
    pdfmetrics.registerFontFamily('Body',normal='Body',bold='BodyBold',italic='Body',boldItalic='BodyBold')
    ink=colors.HexColor('#203047'); blue=colors.HexColor('#1d5488')
    styles={
        'body':ParagraphStyle('body',fontName='Body',fontSize=9.0,leading=13.6,textColor=ink,spaceAfter=7),
        'title':ParagraphStyle('title',fontName='BodyBold',fontSize=20,leading=25,textColor=blue,spaceAfter=16),
        'section':ParagraphStyle('section',fontName='BodyBold',fontSize=13,leading=18,textColor=blue,spaceBefore=16,spaceAfter=10,keepWithNext=True),
        'question':ParagraphStyle('question',fontName='BodyBold',fontSize=10.4,leading=15,textColor=blue,spaceBefore=10,spaceAfter=7,keepWithNext=True),
        'code':ParagraphStyle('code',fontName='Mono',fontSize=7.5,leading=10.6,textColor=ink,spaceAfter=7,backColor=colors.HexColor('#f3f5f7'),borderPadding=5,splitLongWords=True),
        'cell':ParagraphStyle('cell',fontName='Body',fontSize=7.8,leading=11,textColor=ink),
    }
    def rich(s):
        s=re.sub(r'\[([^]]+)\]\([^)]+\)',r'\1',s)
        s=html.escape(s)
        s=re.sub(r'`([^`]+)`',r'<font name="Mono">\1</font>',s)
        return re.sub(r'\*\*([^*]+)\*\*',r'<b>\1</b>',s)
    doc=Document()
    sec=doc.sections[0]
    sec.page_width=Inches(8.27);sec.page_height=Inches(11.69)
    sec.top_margin=sec.bottom_margin=Inches(.65)
    sec.left_margin=sec.right_margin=Inches(.65)
    normal=doc.styles['Normal'];normal.font.name='Calibri';normal.font.size=Pt(10)
    normal.paragraph_format.space_after=Pt(6)
    normal.paragraph_format.line_spacing=1.1
    for style in ['Title','Heading 1','Heading 2']:
        doc.styles[style].font.color.rgb=RGBColor.from_string('1D5488')
    footer=sec.footer.paragraphs[0]
    footer.alignment=2
    footer.add_run('NRA v0.1 · ')
    field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');footer._p.append(field)
    story=[]
    lines=md.splitlines();i=0
    while i<len(lines):
        line=lines[i].strip()
        if not line:
            i+=1;continue
        if line.startswith('```'):
            block=[];i+=1
            while i<len(lines) and not lines[i].startswith('```'):
                block.append(lines[i]);i+=1
            text='\n'.join(block)
            p=doc.add_paragraph();run=p.add_run(text);run.font.name='Consolas';run.font.size=Pt(8)
            p.paragraph_format.space_after=Pt(8)
            encoded='<br/>'.join(html.escape(x).replace('  ','&#160;&#160;') for x in block)
            story.append(Paragraph(encoded,styles['code']));i+=1;continue
        if line.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].strip().startswith('|'):
                row=[c.strip() for c in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch('[-: ]+',c) for c in row): rows.append(row)
                i+=1
            n=len(rows[0]);table=doc.add_table(rows=1,cols=n);table.style='Light Shading Accent 1'
            for j,c in enumerate(rows[0]):table.rows[0].cells[j].text=c.replace('`','')
            for row in rows[1:]:
                cells=table.add_row().cells
                for j,c in enumerate(row):cells[j].text=c.replace('`','')
            for row in table.rows:
                for cell in row.cells:
                    for p in cell.paragraphs:
                        for run in p.runs:run.font.size=Pt(8)
            width=A4[0]-88
            widths=([width*.2,width*.21,width*.21,width*.38] if n==4 else [width/n]*n)
            t=Table([[Paragraph(rich(c),styles['cell']) for c in row] for row in rows],colWidths=widths,repeatRows=1,hAlign='LEFT')
            t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e5edf5')),('VALIGN',(0,0),(-1,-1),'TOP'),('GRID',(0,0),(-1,-1),.3,colors.HexColor('#ccd6e0')),('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
            story += [t,Spacer(1,8)];continue
        if line.startswith('# '):
            t=line[2:];doc.add_heading(t,0);story.append(Paragraph(rich(t),styles['title']))
        elif line.startswith('**') and line.endswith('**'):
            t=line[2:-2];isq=bool(re.match(r'\d+\. ',t))
            doc.add_heading(t,2 if isq else 1)
            story.append(Paragraph(rich(t),styles['question' if isq else 'section']))
        else:
            buf=[line];i+=1
            while i<len(lines) and lines[i].strip() and not lines[i].startswith(('|','```','**','# ','- ')):
                buf.append(lines[i].strip());i+=1
            t=' '.join(buf)
            doc.add_paragraph(re.sub(r'`([^`]+)`',r'\1',re.sub(r'\[([^]]+)\]\([^)]+\)',r'\1',t)))
            story.append(Paragraph(rich(t),styles['body']));continue
        i+=1
    stem=HERE/'NRA_v01_150_Questions_Answers'
    doc.save(stem.with_suffix('.docx'))
    def decor(c,d):
        c.setFont('Body',7.5);c.setFillColor(colors.HexColor('#657185'))
        c.drawString(44,24,'NRA v0.1 · Kod temelli mimari inceleme · 17 Kasım 2026')
        c.drawRightString(A4[0]-44,24,str(d.page))
    pdf=SimpleDocTemplate(str(stem.with_suffix('.pdf')),pagesize=A4,leftMargin=44,rightMargin=44,topMargin=40,bottomMargin=39,
                         title='NRA v0.1 — 150 mimari soru ve yanıt',author='NRA kaynak incelemesi')
    pdf.build(story,onFirstPage=decor,onLaterPages=decor)


def main():
    data=json.loads((HERE/'scenario_traces.json').read_text(encoding='utf-8'))
    md=assemble(data)
    md += '\n'+source_index(md)
    MD.write_text(md,encoding='utf-8')
    render(md)
    import fitz
    pdf=fitz.open(HERE/'NRA_v01_150_Questions_Answers.pdf')
    pdftext='\n'.join(p.get_text() for p in pdf)
    missing=[n for n in range(1,151) if not re.search(rf'(?:^|\n){n}\. ',pdftext)]
    assert not missing, missing
    from docx import Document
    word=Document(HERE/'NRA_v01_150_Questions_Answers.docx')
    word_numbers=[int(m.group(1)) for p in word.paragraphs if (m:=re.match(r'^(\d+)\. ',p.text))]
    assert word_numbers==list(range(1,151)),word_numbers
    assert '\ufffd' not in md
    changed=[p for p,digest in data['sources_sha256'].items() if hashlib.sha256((ROOT/p).read_bytes()).hexdigest()!=digest]
    assert not changed, changed
    # Layout overflow is checked against all text block bounds.
    overflow=[]
    for i,p in enumerate(pdf):
        for block in p.get_text('blocks'):
            x0,y0,x1,y1,*_=block
            if x0<25 or x1>p.rect.width-25 or y0<15 or y1>p.rect.height-15:
                overflow.append((i+1,tuple(round(x,1) for x in (x0,y0,x1,y1))))
    assert not overflow, overflow
    for n in [0,len(pdf)//2,len(pdf)-1]:
        pdf[n].get_pixmap(matrix=fitz.Matrix(1.2,1.2)).save(HERE/f'preview_{n+1}.png')
    info={'questions':150,'scenario_count':16,'pdf_pages':len(pdf),'words':len(md.split()),
          'source_files_unchanged':len(data['sources_sha256']),'missing_pdf_questions':missing,'overflow_blocks':overflow}
    (HERE/'validation.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(info,ensure_ascii=False))


if __name__=='__main__':
    main()
