from pathlib import Path
import json
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.graphics.shapes import Drawing, Group, Polygon
from reportlab.graphics.svgpath import SvgPath
from reportlab.graphics import renderPDF
import xml.etree.ElementTree as ET
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject

ROOT=Path(r'C:\Users\quanp\Downloads\CODEX WORKSPACE\Steerman\02-Posters\Dis poster')
OUT=ROOT/'output/pdf/murphys-steersman-hard-soda-a5-serving'
TMP=ROOT/'tmp/pdfs/murphys-steersman-hard-soda-a5-serving'
OUT.mkdir(parents=True,exist_ok=True)
TMP.mkdir(parents=True,exist_ok=True)
HERO=OUT/'assets/mango-peach-can-and-glass.png'
LOGO=ROOT/'Package to understand Steerman/New Logo and Font/Logo/Logotype/Vertical Version/SVG/3.Logotype_Vertical_Anchor.svg'
VENUE_LOGO=Path(r'C:\Users\quanp\AppData\Local\Temp\codex-clipboard-4f54893f-ca14-48c6-a959-51df85dddb5a.png')
for name,file in [('Editorial','georgia.ttf'),('Sans','arial.ttf'),('SansBold','arialbd.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(Path(r'C:\Windows\Fonts')/file)))
NAVY=HexColor('#0B202B')
GOLD=HexColor('#A47D3D')
PALE_GOLD=HexColor('#D0BC95')
MUTED=HexColor('#283E48')
WHITE=HexColor('#FFFFFF')
W,H=148*mm,210*mm

def tracked(c,text,cx,top,size=8,tracking=1.6,font='Sans',color=NAVY):
    width=pdfmetrics.stringWidth(text,font,size)+tracking*(len(text)-1)
    obj=c.beginText(cx-width/2,H-top*mm)
    obj.setFont(font,size)
    obj.setCharSpace(tracking)
    obj.setFillColor(color)
    obj.textOut(text)
    obj.setCharSpace(0)
    c.drawText(obj)

def centered(c,text,cx,top,font,size,color=NAVY):
    c.setFillColor(color)
    c.setFont(font,size)
    c.drawCentredString(cx,H-top*mm,text)

def rule(c,x1,x2,top,color=PALE_GOLD,width=.5):
    c.setStrokeColor(color)
    c.setLineWidth(width)
    c.line(x1*mm,H-top*mm,x2*mm,H-top*mm)

def vector_wordmark(c,x,top,width):
    root=ET.parse(LOGO).getroot()
    _,_,source_w,source_h=map(float,root.get('viewBox').split())
    drawing=Drawing(source_w,source_h)
    group=Group()
    group.transform=(1,0,0,-1,0,source_h)
    color=HexColor('#051C2C')
    for element in root.iter():
        tag=element.tag.split('}')[-1]
        if tag=='path':
            group.add(SvgPath(element.get('d'),fillColor=color,strokeColor=None,fillMode=1))
        elif tag=='polygon':
            points=[float(n) for n in element.get('points').replace(',',' ').split()]
            group.add(Polygon(points,fillColor=color,strokeColor=None))
    drawing.add(group)
    scale=width*mm/source_w
    c.saveState()
    c.translate(x*mm,H-top*mm-source_h*scale)
    c.scale(scale,scale)
    renderPDF.draw(drawing,c,0,0)
    c.restoreState()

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
    # The venue and brewery form one balanced header; use original artwork.
    c.drawImage(str(VENUE_LOGO),15*mm,H-51*mm,42*mm,42*mm,mask='auto')
    vector_wordmark(c,73,23,62)
    c.setStrokeColor(PALE_GOLD)
    c.setLineWidth(.5)
    c.line(66*mm,H-17*mm,66*mm,H-45*mm)
    centered(c,'Hard Soda Menu',74*mm,60,'Editorial',27)
    tracked(c,'CRAFTED IN VIETNAM',74*mm,66.5,size=8.0,tracking=1.5,color=MUTED)
    rule(c,17,63,70)
    rule(c,85,131,70)
    c.setFillColor(GOLD)
    p=c.beginPath()
    p.moveTo(74*mm,H-68.6*mm)
    p.lineTo(75.4*mm,H-70*mm)
    p.lineTo(74*mm,H-71.4*mm)
    p.lineTo(72.6*mm,H-70*mm)
    p.close()
    c.drawPath(p,fill=1,stroke=0)

    im=Image.open(HERO)
    # Preserve the AI asset and its alpha; position without raster resampling.
    # Use the existing hero slot; enlarged vessels stay inside its bounds.
    width=114*mm
    height=width*im.height/im.width
    top=103*mm-height/2
    c.saveState()
    clip=c.beginPath()
    clip.rect(17*mm,H-133*mm,114*mm,60*mm)
    c.clipPath(clip,stroke=0,fill=0)
    c.drawImage(ImageReader(im),(W-width)/2,H-top-height,width,height,mask='auto')
    c.restoreState()
    descriptions={
        'Mango':[
            ('AROMA','Ripe mango with a bright citrus tang.'),
            ('FLAVOUR','Gentle sweetness with a hint of lime.'),
            ('FINISH','Juicy and fizzy, with a lightly sweet finish.')
        ],
        'Peach':[
            ('AROMA','Fresh peach with delicate floral notes.'),
            ('FLAVOUR','Light, balanced and refreshing.'),
            ('FINISH','Lively bubbles with a smooth, fresh finish.')
        ]
    }
    desc_style=ParagraphStyle('Tasting',fontName='Sans',fontSize=9.5,leading=11.5,textColor=NAVY)
    for title,cx,abv,color in [('Mango',43,4.9,HexColor('#0B5831')),('Peach',105,5.5,HexColor('#9A2634'))]:
        centered(c,title,cx*mm,140,'Editorial',23,color)
        tracked(c,'HARD SODA',cx*mm,146.1,size=8.2,tracking=1.0,color=MUTED)
        centered(c,f'{abv:.1f}% ABV  |  330 ml',cx*mm,153.5,'SansBold',10.5,color)
        desc_y=H-158*mm
        for label,body in descriptions[title]:
            paragraph=Paragraph(f'<font name="SansBold" color="{color.hexval()}">{label}:</font> {body}',desc_style)
            _,ph=paragraph.wrap(52*mm,30*mm)
            paragraph.drawOn(c,(cx-26)*mm,desc_y-ph)
            desc_y-=ph+1.0*mm
        assert desc_y>H-190*mm,(title,desc_y/mm)
        centered(c,'80,000₫',cx*mm,195,'SansBold',23)
    c.setStrokeColor(PALE_GOLD)
    c.setLineWidth(.35)
    c.line(74*mm,H-137*mm,74*mm,H-195*mm)
    rule(c,17,131,197)
    tracked(c,"MURPHY'S DOWN UNDER",74*mm,201.2,size=7.2,tracking=1.4)
    return {'pixels':list(im.size),'placed_mm':[width/mm,height/mm],'effective_dpi':round(im.width/(width/mm/25.4)),'transparent':im.mode=='RGBA','steersman_logo':'vector paths','murphys_logo_dpi':round(2048/(42/25.4)),'description_pt':9.5,'abv_pt':10.5}

results=[]
for bleed in [0,3]:
    name='Murphys-Steersman-Hard-Soda-Menu-A5-Serving'+('-3mm-Bleed' if bleed else '')
    b=bleed*mm
    raw=TMP/(name+'.raw.pdf')
    c=canvas.Canvas(str(raw),pagesize=(W+2*b,H+2*b),pageCompression=1)
    c.setTitle("Murphy's x Steersman - Hard Soda Menu - A5")
    c.setAuthor('Steersman Brewery')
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
    writer.add_metadata({'/Title':"Murphy's x Steersman - A5 Final"+(' - 3mm Bleed' if bleed else ''),'/Subject':'Two original logos. Mango 4.9% ABV and Peach 5.5% ABV, 330 ml and 80,000 VND each, with aroma, flavour and finish notes.'})
    final=OUT/(name+'.pdf')
    with final.open('wb') as f:
        writer.write(f)
    reader=PdfReader(final)
    assert len(reader.pages)==1
    page=reader.pages[0]
    text=page.extract_text()
    assert text.count('80,000₫')==2
    assert 'Mango' in text and 'Peach' in text
    assert '4.9% ABV' in text and '5.5% ABV' in text and text.count('330 ml')==2
    assert all(text.count(label)==2 for label in ['AROMA:','FLAVOUR:','FINISH:'])
    assert abs(float(page.trimbox.width)/mm-148)<.001
    assert abs(float(page.trimbox.height)/mm-210)<.001
    def verify_visible_font(text,cm,tm,font,size):
        if text.strip():
            assert font and font.get('/FontDescriptor'),(text,font)
            assert font['/FontDescriptor'].get_object().get('/FontFile2')
    page.extract_text(visitor_text=verify_visible_font)
    results.append({'file':str(final),'trim_mm':[148,210],'bleed_mm':bleed,'hero':asset,'bytes':final.stat().st_size,'price_count':2})
(TMP/'qa.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8')
(OUT/'PRINT-NOTES.txt').write_text('A5 doc: 148 x 210 mm. In Actual size / 100%.\nBan 3mm Bleed: 154 x 216 mm, cat theo TrimBox A5.\nChu vector, font nhung. Mo ta 9.5 pt; ABV 10.5 pt.\nLogo Steersman moi: vector tu SVG goc; logo Murphy\'s: anh goc 2048 px, khoang 1239 dpi o kich thuoc dat.\nHinh hero: 342 dpi. PNG xem/in: 600 dpi, xuat tu PDF.\nHai cap lon + ly cao theo anh tham khao cua khach.\nMango 4.9% ABV / Peach 5.5% ABV; ca hai 330 ml.\nMo ta aroma, flavour va finish doi chieu Hard Soda_Sticker Label (1).pdf.\nMoi san pham 80,000 VND.\n',encoding='utf-8')
print(json.dumps(results,indent=2,ensure_ascii=False))
