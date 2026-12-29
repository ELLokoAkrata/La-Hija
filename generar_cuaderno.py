from pathlib import Path
import re,html,os
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak,Flowable
P=Path(__file__).resolve().parent
fonts=Path(os.environ.get('HIJA_FONT_DIR',str(Path(os.environ.get('WINDIR',r'C:\Windows'))/'Fonts')))
font_files=[('Body','arial.ttf'),('Bold','arialbd.ttf'),('Italic','ariali.ttf')]
if 'HIJA_FONT_DIR' not in os.environ and not all((fonts/file).is_file() for _,file in font_files):
    # Sustituto de métricas similares en Linux; no descargar fuentes ni incluirlas en el repo.
    fallback=[Path('/usr/share/fonts/truetype/liberation'),Path('/usr/share/fonts/truetype/liberation2')]
    font_files=[('Body','LiberationSans-Regular.ttf'),('Bold','LiberationSans-Bold.ttf'),('Italic','LiberationSans-Italic.ttf')]
    fonts=next((p for p in fallback if all((p/f).is_file() for _,f in font_files)),fonts)
for name,file in font_files:
    pdfmetrics.registerFont(TTFont(name,str(fonts/file)))
pdfmetrics.registerFontFamily('Body',normal='Body',bold='Bold',italic='Italic',boldItalic='Bold')
ink=colors.HexColor('#040008');muted=colors.HexColor('#455860');green=colors.HexColor('#234F36');acid=colors.HexColor('#AAFF00');light=colors.HexColor('#EDF3EE');border=colors.HexColor('#BECBC5')
style={}
def st(name,face='Body',size=10,leading=14,**kw):
    style[name]=ParagraphStyle(name,fontName=face,fontSize=size,leading=leading,textColor=kw.pop('textColor',ink),**kw)
st('title','Bold',25,30,spaceAfter=7,keepWithNext=True)
st('h2','Bold',15,19,spaceBefore=7,spaceAfter=5,keepWithNext=True)
st('h3','Bold',12.3,17,spaceBefore=8,spaceAfter=4,keepWithNext=True)
st('p','Body',11.4,16.2,spaceAfter=8)
st('bullet','Body',11.1,15.2,spaceAfter=6,leftIndent=12,firstLineIndent=-9)
st('quote','Italic',11,16,spaceBefore=5,spaceAfter=9,leftIndent=10,borderWidth=0.5,borderColor=green,borderPadding=8,backColor=light)
st('gloss','Body',10.6,14.4,spaceAfter=6)
st('cell','Body',10.2,14.3)
st('thead','Bold',10,14,textColor=colors.white)
def esc(s):
    q=html.escape(s);return re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',q)
def para(s,kind='p'):return Paragraph(esc(s),style[kind])
def table(rows):
    data=[[para(v,'thead' if i==0 else 'cell') for v in row] for i,row in enumerate(rows)]
    n=len(rows[0]);w=A4[0]-36*mm-12
    if n==2: widths=[w*.30,w*.70]
    elif n==3:widths=[w*.29,w*.52,w*.19] if rows[0][0]=='Capa' else [w*.51,w*.25,w*.24]
    elif n==4:widths=[w*.40,w*.20,w*.20,w*.20]
    else: widths=[w/n]*n
    t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),green),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,light]),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,0),.8,green),('LINEBELOW',(0,-1),(-1,-1),.5,border),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
    return t
class FlowDiagram(Flowable):
    def __init__(self, labels):
        super().__init__()
        self.labels=labels
        self.width=A4[0]-36*mm-12
        self.height=51
    def draw(self):
        c=self.canv; n=len(self.labels); gap=12; bw=(self.width-(n-1)*gap)/n
        for i,label in enumerate(self.labels):
            x=i*(bw+gap)
            c.setFillColor(light);c.setStrokeColor(green);c.rect(x,5,bw,42,stroke=1,fill=1)
            p=Paragraph(esc(label),ParagraphStyle('flow',fontName='Bold',fontSize=9.3,leading=11.2,alignment=1,textColor=green))
            _,h=p.wrap(bw-10,40)
            p.drawOn(c,x+5,26-h/2)
            if i<n-1:
                c.setStrokeColor(green);c.setLineWidth(1);a=x+bw+2;b=x+bw+gap-2
                c.line(a,26,b,26);c.line(b-3,29,b,26);c.line(b-3,23,b,26)

def build():
    lines=(P/'Cuaderno_Hija.md').read_text(encoding='utf-8-sig').splitlines()
    story=[];i=0
    while i<len(lines):
        s=lines[i].strip();i+=1
        if not s:continue
        if s=='---PAGE---':story.append(PageBreak());continue
        if s.startswith(':::G '):story.append(para(s[5:],'gloss'));continue
        if s.startswith(':::FLOW '):story.append(FlowDiagram([x.strip() for x in s[8:].split('|')]));story.append(Spacer(1,7));continue
        if s.startswith('|'):
            rows=[[x.strip() for x in s.strip('|').split('|')]]
            while i<len(lines) and lines[i].strip().startswith('|'):
                v=lines[i].strip();i+=1
                if re.fullmatch(r'[\s|:\-]+',v):continue
                rows.append([x.strip() for x in v.strip('|').split('|')])
            story.append(table(rows));story.append(Spacer(1,7));continue
        if s.startswith('# '):story.append(para(s[2:],'title'));continue
        if s.startswith('## '):story.append(para(s[3:],'h2'));continue
        if s.startswith('### '):story.append(para(s[4:],'h3'));continue
        if s.startswith('> '):story.append(para(s[2:],'quote'));continue
        if s.startswith('- '):story.append(para('• '+s[2:],'bullet'));continue
        if re.match(r'^\d+\. ',s):story.append(para(s,'bullet'));continue
        story.append(para(s))
    dest=P/'Cuaderno_Hija.pdf'
    doc=SimpleDocTemplate(str(dest),pagesize=A4,leftMargin=18*mm,rightMargin=18*mm,topMargin=20*mm,bottomMargin=20*mm,title='La hija | Cuaderno técnico acumulativo',author='EsquizoAI · El Loko Akrata y Psycho-Dot')
    def decorate(c,d):
        w,h=A4;c.setFillColor(ink);c.rect(0,h-10*mm,w,10*mm,fill=1,stroke=0)
        c.setFont('Bold',8.5);c.setFillColor(acid);c.drawString(18*mm,h-6.4*mm,'ESQUIZOAI / SUB VELUM / CUADERNO DE LABORATORIO')
        c.setStrokeColor(border);c.line(18*mm,14*mm,w-18*mm,14*mm)
        c.setFont('Body',8);c.setFillColor(muted);c.drawString(18*mm,9*mm,'LA HIJA / CUADERNO PÚBLICO / v0.14.1')
        c.drawRightString(w-18*mm,9*mm,f'{d.page:02d}')
    doc.build(story,onFirstPage=decorate,onLaterPages=decorate)
    from comprobar_documentacion import stamp_pdf
    stamp_pdf(P)
    print(dest)
if __name__=='__main__':build()
