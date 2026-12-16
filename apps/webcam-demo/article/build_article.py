"""Generate reproducible figures and the Turkish architecture article.

Run: python article/build_article.py. User memory is never loaded or modified.
"""
from pathlib import Path
import hashlib
import html
import json
import re
import sys
import tempfile
from unittest.mock import patch

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
from eye_core import GozBrain
from test_learning import Calibration

FIG = HERE / 'figures'
FIG.mkdir(exist_ok=True)
INK, BLUE, TEAL, AMBER, MUTE = '#182b43', '#2665b7', '#087f79', '#ad6c15', '#63758a'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 12, 'svg.fonttype': 'none'})


def canvas(height=4.8):
    fig, ax = plt.subplots(figsize=(10, height))
    fig.patch.set_facecolor('white')
    ax.set(xlim=(0, 10), ylim=(0, height))
    ax.axis('off')
    fig.subplots_adjust(left=.01, right=.99, top=.98, bottom=.02)
    return fig, ax


def box(ax, x, y, w, h, title, body='', color=BLUE):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.02,rounding_size=0.09',
                              facecolor=color+'0d', edgecolor=color, linewidth=1.3))
    ax.text(x+w/2, y+h*.65 if body else y+h/2, title, ha='center', va='center',
            fontsize=12, fontweight='bold', color=color)
    if body:
        ax.text(x+w/2, y+h*.29, body, ha='center', va='center', fontsize=10.5, color=INK, linespacing=1.45)


def arrow(ax, a, b, label='', color=MUTE, rad=0):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle='-|>', mutation_scale=14,
                              connectionstyle=f'arc3,rad={rad}', color=color, lw=1.4))
    if label:
        ax.text((a[0]+b[0])/2, (a[1]+b[1])/2+.13, label, ha='center', fontsize=10, color=color,
                bbox=dict(facecolor='white', edgecolor='none', pad=1))


def save(fig, name):
    for ext in ('png', 'svg'):
        fig.savefig(FIG / f'{name}.{ext}', dpi=200, facecolor='white')
    plt.close(fig)


def replay():
    eye = Calibration()
    with np.load(ROOT / 'test_data/phone_regression.npz') as data:
        rows, scenes = data['embeddings'], data['scenes']
    b = GozBrain(64, eye.calib_id)
    b.thumb_store = None
    records = []
    for i, raw in enumerate(rows[:-1]):
        if b.scene_id != int(scenes[i]):
            b.close_scene()
        b.observe(eye.reduce(raw))
        records.append(dict(row=i, obs=i+1, scene=int(scenes[i]), kind='ogret'))
    b.close_scene()
    b.set_name('CONCEPT_1', 'cep telefonu')
    before = [b.recognize(eye.reduce(raw))['tone'] for raw in rows]
    del b.visual_memory
    records.append(dict(row=len(rows)-1, obs=None, scene=10, kind='sor'))
    with tempfile.TemporaryDirectory() as tmp:
        binary, index = str(Path(tmp)/'samples.f32'), str(Path(tmp)/'samples.jsonl')
        rows.astype('<f4').tofile(binary)
        Path(index).write_text('\n'.join(json.dumps(r) for r in records), encoding='utf-8')
        with patch('eye_core.SAMPLES_BIN', binary), patch('eye_core.SAMPLES_IDX', index):
            imported = b.import_visual_samples(eye)
    after = [b.recognize_image(eye.reduce(raw), raw) for raw in rows]
    scores = sorted((b.visual_memory.ranked(rows[-1]))[0][:2], reverse=True)
    out = dict(training_records=len(rows)-1, imported=imported,
               before_known=before[:-1].count('known'),
               after_known=sum(r['tone']=='known' for r in after[:-1]),
               query_before=before[-1], query_after=after[-1]['tone'],
               query_similarity=after[-1]['similarity'], query_support=scores[1],
               training_before=before[:-1], training_after=[r['tone'] for r in after[:-1]],
               source='test_data/phone_regression.npz', independent_evaluation=False)
    (HERE/'measurements.json').write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
    return out


def figures(metrics):
    fig, ax = canvas()
    box(ax,.15,3.55,2.15,.9,'Kamera + tarayıcı','Arka plan farkı / kırpma')
    box(ax,3.15,3.55,2.4,.9,'ResNet-50','Sabit ağırlıklar • 224 × 224')
    box(ax,6.5,3.55,3.25,.9,'2048 boyutlu temsil','h = f(I)  →  birim vektör u')
    arrow(ax,(2.3,4),(3.15,4)); arrow(ax,(5.55,4),(6.5,4))
    box(ax,.3,1.65,3.7,1.05,'NRA kavram grafı','Sabit izdüşüm → 64 boyut\nDağılımlar, yönlendirme, sahneler',BLUE)
    box(ax,5.95,1.65,3.7,1.05,'Görüntü örnek belleği','2048 boyutta kosinüs benzerliği\nAdlandırılmış / otomatik gruplar',AMBER)
    arrow(ax,(7.2,3.55),(2.2,2.72),'64 boyutlu yol',BLUE)
    arrow(ax,(8.5,3.55),(8.5,2.72),'2048 boyutlu yol',AMBER)
    box(ax,2.55,.15,4.9,.85,'Sonuç önceliği','Örnek belleği known / unsure ise öncelikli',TEAL)
    arrow(ax,(2.15,1.65),(3.3,1)); arrow(ax,(7.8,1.65),(6.6,1))
    save(fig,'01-overall-architecture')

    fig, ax = canvas(4.2)
    titles=['Girdi','Başlangıç','Evre 1','Evre 2','Evre 3','Evre 4','Havuzlama']
    bodies=['224 × 224 × 3','7×7 evrişim\n+ max-pool','3 blok\n56 × 56 × 256','4 blok\n28 × 28 × 512','6 blok\n14 × 14 × 1024','3 blok\n7 × 7 × 2048','Ort. + düzleştir\n2048 sayı']
    for i,(title,body) in enumerate(zip(titles,bodies)):
        x=.1+i*1.42
        box(ax,x,2.65,1.27,1.15,title,body)
        if i<6: arrow(ax,(x+1.27,3.22),(x+1.42,3.22))
    ax.text(.3,2.05,'Bir artık blok: giriş + öğrenilen dönüşüm',color=INK,fontweight='bold')
    box(ax,1.15,.55,1.0,.7,'x')
    box(ax,3.05,.55,3.0,.7,'F(x)','1×1 → 3×3 → 1×1',BLUE)
    box(ax,7.0,.55,1.7,.7,'F(x) + x',color=TEAL)
    arrow(ax,(2.15,.9),(3.05,.9)); arrow(ax,(6.05,.9),(7,.9))
    ax.plot([1.65,1.65,7.85,7.85],[1.25,1.65,1.65,1.25],color=TEAL,lw=1.4)
    ax.text(4.7,1.72,'Boyut değişirse kısa yolda izdüşüm kullanılır',ha='center',fontsize=10,color=TEAL)
    ax.text(5,.1,'Sınıflandırıcı başlık çıkarılmıştır; bu uygulama ağı yeniden eğitmez.',ha='center',fontsize=10,color=MUTE)
    save(fig,'02-resnet-backbone')

    fig, ax = canvas(4.8)
    box(ax,3.8,3.7,2.3,.75,'ENTRY','Sorguyu toplar')
    box(ax,.4,2.0,2.4,.9,'Kavram A','E = 8',BLUE)
    box(ax,3.8,2.0,2.3,.9,'INDEX','Yalnızca yönlendirir',BLUE)
    box(ax,7.2,2.0,2.4,.9,'Budanan dal','U = 2 < T = 6',MUTE)
    arrow(ax,(4.1,3.7),(1.6,2.9),'U = 12')
    arrow(ax,(4.95,3.7),(4.95,2.9),'U = 24')
    arrow(ax,(5.8,3.7),(8.4,2.9),'Açılmaz',MUTE)
    box(ax,2.8,.35,2.3,.85,'Kavram B','E = 22',TEAL)
    box(ax,5.6,.35,2.3,.85,'Kavram C','E = 10',BLUE)
    arrow(ax,(4.45,2),(3.95,1.2)); arrow(ax,(5.5,2),(6.7,1.2))
    ax.text(.4,.45,'Şematik sayılar:\nölçüm sonucu değildir.',fontsize=10,color=MUTE)
    ax.text(8.5,1.2,'Alt düğümler\nziyaret edilmez',ha='center',fontsize=10,color=MUTE)
    save(fig,'03-nra-routing')

    fig, ax = canvas(3.4)
    items=[('Örnek havuzu','Sahip olunan\ngözlemler'),('Küme önerisi','En az 6 üye\nEn az 2 sahne'),('Gölge sınama','Yeni gözlemlerde\nöngörü kazancı'),('Karar','N ≥ 8\nG > 0,05'),('Etkin kavram','Doğrulama\n+ atomik yayın')]
    for i,(title,body) in enumerate(items):
        x=.1+i*2
        box(ax,x,1.5,1.8,1.25,title,body,TEAL if i==4 else BLUE)
        if i<4: arrow(ax,(x+1.8,2.1),(x+2,2.1))
    arrow(ax,(7,1.5),(7,.85),color=AMBER)
    ax.text(7,.5,'80 sınama sonunda geçemezse emeklilik',ha='center',color=AMBER,fontsize=11)
    ax.text(4.9,3.08,'Canlı demo ayarları • İlk adayın oluşması ve sınama ayrı aşamalardır',ha='center',fontsize=11,color=MUTE)
    save(fig,'04-concept-birth')

    fig, ax = canvas(4.8)
    box(ax,.3,3.6,3.3,.9,'Önce NRA sonucu','64 boyutlu sorgu',BLUE)
    box(ax,5.0,3.6,4.6,.9,'Örnek belleği değerlendirmesi','En yakın örnek + destek + rakip farkı',AMBER)
    arrow(ax,(3.6,4.05),(5,4.05))
    box(ax,.15,1.65,2.8,1.1,'known','≥ 3 örnek, benzerlik ≥ 0,80\ndestek ≥ 0,76, fark ≥ 0,04',TEAL)
    box(ax,3.6,1.65,2.8,1.1,'unsure','Yakın rakip ya da\nyetersiz örnek desteği',AMBER)
    box(ax,7.05,1.65,2.8,1.1,'unknown','Yeterince yakın örnek yok\nveya örnek sayısı az',MUTE)
    arrow(ax,(5.6,3.6),(1.55,2.75)); arrow(ax,(7,3.6),(5,2.75)); arrow(ax,(8.7,3.6),(8.45,2.75))
    ax.text(1.55,.8,'Örnek belleğinin\nnesne adı gösterilir',ha='center',color=TEAL,fontsize=12)
    ax.text(5,.8,'NRA tanımış olsa da\nkararsız sonuç gösterilir',ha='center',color=AMBER,fontsize=12)
    ax.text(8.45,.8,'NRA sonucu korunur\n(otomatik ret değildir)',ha='center',color=BLUE,fontsize=12)
    for x in (1.55,5,8.45): arrow(ax,(x,1.65),(x,1.2))
    save(fig,'05-result-priority')

    fig, axes = plt.subplots(1,2,figsize=(10,3.8),gridspec_kw={'width_ratios':[1.4,1]})
    ax=axes[0]
    counts=[metrics['before_known'],metrics['after_known']]
    bars=ax.bar(['Yalnız NRA','Karma yanıt'],counts,color=[BLUE,TEAL],width=.52)
    ax.set_ylim(0,27);ax.set_yticks([0,6,12,18,24]);ax.set_ylabel('known yanıtı verilen eski öğretim sayısı',fontsize=10)
    ax.set_title('24 eski öğretimin yeniden sorgulanması',fontsize=12,pad=16)
    for b,n in zip(bars,counts):ax.text(b.get_x()+b.get_width()/2,n+.5,f'{n}/24',ha='center',fontweight='bold')
    ax.spines[['top','right']].set_visible(False)
    axes[1].axis('off')
    axes[1].text(.05,.88,'Ayrı sorgu kaydı',fontweight='bold',fontsize=14,color=INK)
    axes[1].text(.05,.64,'Önce: tanınmıyor\nSonra: cep telefonu',fontsize=13,color=TEAL,linespacing=1.9)
    axes[1].text(.05,.32,f"En yakın örnek: {metrics['query_similarity']:.4f}\nİlk 3 örnek desteği: {metrics['query_support']:.4f}",fontsize=11,color=INK)
    axes[1].text(.05,.05,'Hata tekrarı kontrolüdür.\nBağımsız doğruluk testi değildir.',fontsize=11,color=AMBER)
    fig.tight_layout(pad=2);save(fig,'06-phone-regression')


def rich(s):
    s=html.escape(s)
    s=re.sub(r'\*\*(.*?)\*\*',r'<b>\1</b>',s)
    s=re.sub(r'`(.*?)`',r'<font name="Mono">\1</font>',s)
    s=re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)',r'<link href="\2" color="#2665b7">\1</link>',s)
    return s


def documents(metrics):
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak, KeepTogether
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.lib.pagesizes import A4
    from docx import Document
    from docx.shared import Inches, Pt, RGBColor

    pages=json.loads((HERE/'content.json').read_text(encoding='utf-8'))
    replacements={'AFTER_KNOWN':str(metrics['after_known']), 'SIM':f"{metrics['query_similarity']:.4f}", 'SUPPORT':f"{metrics['query_support']:.4f}"}
    def expand(s):
        for k,v in replacements.items():s=s.replace('{{'+k+'}}',v)
        return s
    pdfmetrics.registerFont(TTFont('Body','C:/Windows/Fonts/arial.ttf'))
    pdfmetrics.registerFont(TTFont('BodyBold','C:/Windows/Fonts/arialbd.ttf'))
    pdfmetrics.registerFont(TTFont('Mono','C:/Windows/Fonts/consola.ttf'))
    pdfmetrics.registerFontFamily('Body',normal='Body',bold='BodyBold',italic='Body',boldItalic='BodyBold')
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name='Article',fontName='Body',fontSize=10,leading=14.7,spaceAfter=9,textColor=INK))
    styles.add(ParagraphStyle(name='ArticleTitle',fontName='BodyBold',fontSize=25,leading=29,spaceAfter=16,textColor=INK))
    styles.add(ParagraphStyle(name='SectionTitle',fontName='BodyBold',fontSize=18,leading=22,spaceAfter=14,textColor=INK))
    styles.add(ParagraphStyle(name='SubTitle',fontName='BodyBold',fontSize=11.5,leading=15,spaceBefore=9,spaceAfter=6,textColor=BLUE))
    styles.add(ParagraphStyle(name='CaptionTR',fontName='Body',fontSize=8.5,leading=11.5,spaceAfter=11,textColor=MUTE))
    styles.add(ParagraphStyle(name='CellTR',fontName='Body',fontSize=8.6,leading=11.4,textColor=INK))
    styles.add(ParagraphStyle(name='CodeTR',fontName='Mono',fontSize=9,leading=13,backColor='#f0f5fa',borderPadding=9,spaceBefore=5,spaceAfter=13,textColor=INK))
    pdf=SimpleDocTemplate(str(HERE/'Eye_NRA_Architecture.pdf'),pagesize=A4,rightMargin=49,leftMargin=49,topMargin=49,bottomMargin=47,
                          title='Göz ve NRA: Görsel Temsil, Kavram Öğrenme ve Örnek Belleği',author='Proje mimarisi teknik incelemesi')
    width=A4[0]-98
    doc=Document();sec=doc.sections[0]
    sec.top_margin=Inches(.65);sec.bottom_margin=Inches(.65)
    doc.styles['Normal'].font.name='Arial';doc.styles['Normal'].font.size=Pt(10)
    doc.core_properties.title='Göz ve NRA: Görsel Temsil, Kavram Öğrenme ve Örnek Belleği'
    flow=[];md=[]
    for pi,page in enumerate(pages):
        if pi:flow.append(PageBreak());doc.add_page_break()
        title=page['title'];md.append(('# ' if pi==0 else '## ')+title+'\n')
        flow.append(Paragraph(rich(title),styles['ArticleTitle' if pi==0 else 'SectionTitle']))
        doc.add_heading(title,0 if pi==0 else 1)
        for block in page['blocks']:
            kind=block['type']
            text=expand(block.get('text',''))
            if kind in ('p','h','note','code'):
                sty={'p':'Article','h':'SubTitle','note':'CaptionTR','code':'CodeTR'}[kind]
                flow.append(Paragraph(rich(text).replace('\n','<br/>'),styles[sty]))
                if kind=='h':doc.add_heading(text,2)
                else:
                    para=doc.add_paragraph(re.sub(r'\*\*|`','',text))
                    if kind=='code':
                        for run in para.runs:run.font.name='Consolas';run.font.size=Pt(9)
                md.append(('### ' if kind=='h' else '> ' if kind=='note' else '')+('```text\n'+text+'\n```' if kind=='code' else text)+'\n')
            elif kind=='figure':
                name=block['name'];caption=expand(block['caption'])
                from PIL import Image as PILImage
                with PILImage.open(FIG/(name+'.png')) as im:w,h=im.size
                image=Image(str(FIG/(name+'.png')),width=width,height=width*h/w)
                flow.append(KeepTogether([image,Spacer(1,5),Paragraph(rich(caption),styles['CaptionTR'])]))
                doc.add_picture(str(FIG/(name+'.png')),width=Inches(6.1));doc.add_paragraph(caption,style='Caption')
                md.append(f'![{caption}](figures/{name}.png)\n\n*{caption}*\n')
            elif kind=='table':
                rows=[[expand(c) for c in row] for row in block['rows']]
                cells=[[Paragraph(rich(c),styles['CellTR']) for c in row] for row in rows]
                proportions=block.get('widths',[1/len(rows[0])]*len(rows[0]))
                table=Table(cells,colWidths=[width*x for x in proportions],hAlign='LEFT',repeatRows=1)
                table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e9f0f8')),('VALIGN',(0,0),(-1,-1),'TOP'),
                    ('LINEBELOW',(0,0),(-1,0),.7,colors.HexColor('#9bb4ce')),('LINEBELOW',(0,1),(-1,-1),.3,colors.HexColor('#d8e1eb')),
                    ('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
                flow.extend([table,Spacer(1,12)])
                t=doc.add_table(rows=0,cols=len(rows[0]));t.style='Light Shading Accent 1'
                for row in rows:
                    for cell,value in zip(t.add_row().cells,row):cell.text=re.sub(r'\*\*|`','',value)
                md.append('| '+' | '.join(rows[0])+' |\n| '+' | '.join(['---']*len(rows[0]))+' |\n'+'\n'.join('| '+' | '.join(row)+' |' for row in rows[1:])+'\n')
    def page_decor(c,d):
        c.saveState();c.setStrokeColor(colors.HexColor('#d8e1eb'));c.line(49,35,A4[0]-49,35)
        c.setFont('Body',8);c.setFillColor(colors.HexColor(MUTE));c.drawString(49,23,'GÖZ / NRA     •     Mimari inceleme     •     16 Kasım 2026')
        c.drawRightString(A4[0]-49,23,str(d.page));c.restoreState()
    pdf.build(flow,onFirstPage=page_decor,onLaterPages=page_decor)
    doc.save(HERE/'Eye_NRA_Architecture.docx')
    (HERE/'Eye_NRA_Architecture.md').write_text('\n'.join(md),encoding='utf-8')


if __name__=='__main__':
    m=replay();figures(m);documents(m)
    sources=['eye.py','eye_core.py','eye_server.py','visual_memory.py','eye.html','core.py','test_data/phone_regression.npz',
             '../nra/system.py','../nra/candidates.py','../nra/recognition.py','../nra/selection.py','../nra/learning.py','../nra/model.py']
    manifest={s:hashlib.sha256((ROOT/s).read_bytes()).hexdigest() for s in sources}
    (HERE/'source-versions.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    print(json.dumps(m,ensure_ascii=True))
    print('PDF, DOCX, Markdown and six SVG/PNG figures generated.')
