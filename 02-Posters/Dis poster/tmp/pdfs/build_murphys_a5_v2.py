from pathlib import Path
import json
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject

ROOT=Path(r'C:\Users\quanp\Downloads\CODEX WORKSPACE\Steerman\02-Posters\Dis poster')
OUT=ROOT/'output/pdf/murphys-hard-soda-a5-v2'
TMP=ROOT/'tmp/pdfs/murphys-hard-soda-a5-v2'
OUT.mkdir(parents=True,exist_ok=True)
TMP.mkdir(parents=True,exist_ok=True)
HERO=OUT/'assets/mango-peach-new-label-hero.png'
LOGO=Path(r'C:\Users\quanp\AppData\Local\Temp\codex-clipboard-4f54893f-ca14-48c6-a959-51df85dddb5a.png')
for name,file in [('Editorial','georgia.ttf'),('Sans','arial.ttf'),('SansBold','arialbd.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(Path(r'C:\Windows\Fonts')/file)))
NAVY=HexColor('#142D36')
GOLD=HexColor('#A47D3D')
PALE_GOLD=HexColor('#D0BC95')
MUTED=HexColor('#5A6B70')
WHITE=HexColor('#FFFFFF')
W,H=148*mm,210*mm

def tracked(c,text,cx,top,size=8,tracking=1.6,font='Sans',color=NAVY):
    width=pdfmetrics.stringWidth(text,font,size)+tracking*(len(text)-1)
    obj=c.beginText(cx-width/2,H-top*mm)
    obj.setFont(font,size)
    obj.setCharSpace(tracking)
    obj.setFillColor(color)
    obj.textOut(text)
    c.drawText(obj)

def centered(c,text,cx,top,font,size,color=NAVY):
    c.setFillColor(color)
    c.setFont(font,size)
    c.drawCentredString(cx,H-top*mm,text)

def rule(c,x1,x2,top,color=PALE_GOLD,width=.5):
    c.setStrokeColor(color)
    c.setLineWidth(width)
    c.line(x1*mm,H-top*mm,x2*mm,H-top*mm)

def artwork(c):
    c.setFillColor(NAVY)
    c.rect(0,0,W,H,fill=1,stroke=0)
    c.setFillColor(WHITE)
    c.rect(5*mm,5*mm,W-10*mm,H-10*mm,fill=1,stroke=0)
    c.setStrokeColor(GOLD)
    c.setLineWidth(.55)
    c.rect(7*mm,7*mm,W-14*mm,H-14*mm,fill=0,stroke=1)
    for x,sx in [(9,1),(139,-1)]:
        for y,sy in [(9,1),(201,-1)]:
            c.line(x*mm,y*mm,(x+5*sx)*mm,y*mm)
            c.line(x*mm,y*mm,x*mm,(y+5*sy)*mm)
    c.drawImage(str(LOGO),50.5*mm,H-57*mm,47*mm,47*mm,mask='auto')
    centered(c,'Hard Sodas',74*mm,69,'Editorial',32)
    tracked(c,'STEERSMAN BREWERY',74*mm,77,size=7.5,tracking=2,color=MUTED)
    rule(c,17,63,82)
    rule(c,85,131,82)
    c.setFillColor(GOLD)
    p=c.beginPath()
    p.moveTo(74*mm,H-80.6*mm)
    p.lineTo(75.4*mm,H-82*mm)
    p.lineTo(74*mm,H-83.4*mm)
    p.lineTo(72.6*mm,H-82*mm)
    p.close()
    c.drawPath(p,fill=1,stroke=0)

    im=Image.open(HERO)
    # Preserve the AI asset and its alpha; position without raster resampling.
    width=130*mm
    height=width*im.height/im.width
    max_height=85*mm
    if height>max_height:
        height=max_height
        width=height*im.width/im.height
    top=85*mm+(85*mm-height)/2
    c.drawImage(ImageReader(im),(W-width)/2,H-top-height,width,height,mask='auto')
    for title,cx,color in [('Mango',54,HexColor('#0B5831')),('Peach',94,HexColor('#9A2634'))]:
        centered(c,title,cx*mm,176,'Editorial',23,color)
        tracked(c,'HARD SODA',cx*mm,182.4,size=7.5,tracking=1.3,color=MUTED)
        centered(c,'80,000₫',cx*mm,193,'SansBold',21)
    c.setStrokeColor(PALE_GOLD)
    c.setLineWidth(.35)
    c.line(74*mm,H-172*mm,74*mm,H-193*mm)
    rule(c,17,131,196)
    tracked(c,"MURPHY'S DOWN UNDER",74*mm,200.8,size=6.3,tracking=1.8)
    return {'pixels':list(im.size),'placed_mm':[width/mm,height/mm],'effective_dpi':round(im.width/(width/mm/25.4)),'transparent':im.mode=='RGBA'}

results=[]
for bleed in [0,3]:
    name='Murphys-Hard-Soda-Menu-A5-v2'+('-3mm-Bleed' if bleed else '')
    b=bleed*mm
    raw=TMP/(name+'.raw.pdf')
    c=canvas.Canvas(str(raw),pagesize=(W+2*b,H+2*b),pageCompression=1)
    c.setTitle("Murphy's Hard Sodas - New Labels - A5")
    c.setAuthor("Murphy's Down Under")
    c.setFillColor(NAVY)
    c.rect(0,0,W+2*b,H+2*b,stroke=0,fill=1)
    c.translate(b,b)
    asset=artwork(c)
    c.showPage()
    c.save()
    writer=PdfWriter()
    writer.clone_document_from_reader(PdfReader(raw))
    page=writer.pages[0]
    page.trimbox=RectangleObject([b,b,W+b,H+b])
    page.bleedbox=RectangleObject([0,0,W+2*b,H+2*b])
    writer.add_metadata({'/Title':"Murphy's Hard Sodas - A5 v2"+(' - 3mm Bleed' if bleed else ''),'/Subject':'Mango and Peach, 80,000 VND each. New Steersman labels with fruit, ice and soda splash.'})
    final=OUT/(name+'.pdf')
    with final.open('wb') as f:
        writer.write(f)
    reader=PdfReader(final)
    assert len(reader.pages)==1
    page=reader.pages[0]
    text=page.extract_text()
    assert text.count('80,000₫')==2
    assert 'Mango' in text and 'Peach' in text
    assert abs(float(page.trimbox.width)/mm-148)<.001
    assert abs(float(page.trimbox.height)/mm-210)<.001
    for key,font in page['/Resources']['/Font'].get_object().items():
        f=font.get_object()
        if str(f.get('/BaseFont'))!='/Helvetica':
            assert f['/FontDescriptor'].get_object().get('/FontFile2')
    results.append({'file':str(final),'trim_mm':[148,210],'bleed_mm':bleed,'hero':asset,'bytes':final.stat().st_size,'price_count':2})
(TMP/'qa.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8')
(OUT/'PRINT-NOTES.txt').write_text('A5 doc: 148 x 210 mm. In Actual size / 100%.\nBan 3mm Bleed: 154 x 216 mm, cat theo TrimBox A5.\nChu vector, font nhung. Logo Murphy\'s goc giu nguyen.\nNhan Steersman moi: Mango xanh la, Peach burgundy.\nHinh hero tao bang built-in ImageGen theo anh lon va nhan moi.\nMoi san pham 80,000 VND.\n',encoding='utf-8')
print(json.dumps(results,indent=2,ensure_ascii=False))
