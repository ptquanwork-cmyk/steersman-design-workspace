from pathlib import Path
import json
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject
from PIL import Image

ROOT = Path(r'C:\Users\quanp\Downloads\CODEX WORKSPACE\Steerman\02-Posters\Dis poster')
OUT = ROOT / 'output/pdf/murphys-hard-soda-a5'
TMP = ROOT / 'tmp/pdfs/murphys-hard-soda-a5'
OUT.mkdir(parents=True, exist_ok=True)
TMP.mkdir(parents=True, exist_ok=True)
LOGO = Path(r'C:\Users\quanp\AppData\Local\Temp\codex-clipboard-4f54893f-ca14-48c6-a959-51df85dddb5a.png')
PRODUCTS = ROOT / 'Package to understand Steerman/Products/Hard Sodas'
for name, file in [('Editorial','georgia.ttf'),('EditorialItalic','georgiai.ttf'),('Sans','arial.ttf'),('SansBold','arialbd.ttf')]:
    pdfmetrics.registerFont(TTFont(name, str(Path(r'C:\Windows\Fonts') / file)))

NAVY = HexColor('#142D36')
GOLD = HexColor('#A47D3D')
PALE_GOLD = HexColor('#D0BC95')
MUTED = HexColor('#5A6B70')
WHITE = HexColor('#FFFFFF')
W, H = 148*mm, 210*mm

def tracked(c, text, cx, top, size=8, tracking=1.6, font='Sans', color=NAVY):
    width = pdfmetrics.stringWidth(text, font, size) + tracking*(len(text)-1)
    obj = c.beginText(cx-width/2, H-top*mm)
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

def contain(c,path,cx,top,height):
    im = Image.open(path)
    h = height*mm
    w = h*im.width/im.height
    c.drawImage(ImageReader(im), cx-w/2, H-top*mm-h, w,h, mask='auto')
    return {'pixels':list(im.size),'placed_mm':[w/mm,height],'effective_dpi':round(im.height/(height/25.4))}

def artwork(c):
    # Classic pub palette, quiet frame, large product photos and live vector text.
    c.setFillColor(NAVY)
    c.rect(0,0,W,H,fill=1,stroke=0)
    c.setFillColor(WHITE)
    c.rect(5*mm,5*mm,W-10*mm,H-10*mm,fill=1,stroke=0)
    c.setStrokeColor(GOLD)
    c.setLineWidth(.55)
    c.rect(7*mm,7*mm,W-14*mm,H-14*mm,fill=0,stroke=1)
    # Delicate double corner lines, kept well inside the trim.
    for x, sx in [(9,1),(139,-1)]:
        for y, sy in [(9,1),(201,-1)]:
            c.line(x*mm,y*mm,(x+5*sx)*mm,y*mm)
            c.line(x*mm,y*mm,x*mm,(y+5*sy)*mm)

    image_data = {'logo':contain(c,LOGO,74*mm,10,54)}
    centered(c,'Hard Sodas',74*mm,76,'Editorial',32)
    tracked(c,'STEERSMAN BREWERY',74*mm,84.2,size=7.5,tracking=2,color=MUTED)
    rule(c,17,63,89.5)
    rule(c,85,131,89.5)
    # Small four-point ornament.
    c.setFillColor(GOLD)
    p=c.beginPath()
    p.moveTo(74*mm,H-88.1*mm)
    p.lineTo(75.4*mm,H-89.5*mm)
    p.lineTo(74*mm,H-90.9*mm)
    p.lineTo(72.6*mm,H-89.5*mm)
    p.close()
    c.drawPath(p,fill=1,stroke=0)

    for title, cx, file in [('Mango',42,'Mango.png'),('Peach',106,'Peach.png')]:
        image_data[title.lower()] = contain(c,PRODUCTS/file,cx*mm,96,64)
        centered(c,title,cx*mm,172,'Editorial',23)
        tracked(c,'HARD SODA',cx*mm,179,size=7.5,tracking=1.3,color=MUTED)
        centered(c,'80,000₫',cx*mm,191.2,'SansBold',21)
    # A light separator allows the two prices to read as two products.
    c.setStrokeColor(PALE_GOLD)
    c.setLineWidth(.35)
    c.line(74*mm,H-166*mm,74*mm,H-192*mm)
    rule(c,17,131,195.5)
    tracked(c,"MURPHY'S DOWN UNDER",74*mm,200.6,size=6.3,tracking=1.8,color=NAVY)
    return image_data

def make_pdf(name,bleed=0):
    raw=TMP/(name+'.raw.pdf')
    b=bleed*mm
    c=canvas.Canvas(str(raw),pagesize=(W+2*b,H+2*b),pageCompression=1)
    c.setTitle("Murphy's Down Under | Hard Sodas | A5")
    c.setAuthor("Murphy's Down Under / Steersman")
    c.setSubject('Mango Hard Soda and Peach Hard Soda, 80,000 VND each. A5 portrait tabletop menu.')
    c.setFillColor(NAVY)
    c.rect(0,0,W+2*b,H+2*b,stroke=0,fill=1)
    c.translate(b,b)
    data=artwork(c)
    c.showPage()
    c.save()
    reader=PdfReader(raw)
    writer=PdfWriter()
    writer.clone_document_from_reader(reader)
    page=writer.pages[0]
    page.trimbox=RectangleObject([b,b,b+W,b+H])
    page.bleedbox=RectangleObject([0,0,W+2*b,H+2*b])
    writer.add_metadata({'/Title':"Murphy's Hard Soda Menu - A5" + (' - 3mm bleed' if bleed else ''),'/Author':"Murphy's Down Under",'/Subject':'Mango Hard Soda / Peach Hard Soda - 80,000 VND each'})
    result=OUT/(name+'.pdf')
    with result.open('wb') as f:
        writer.write(f)
    return result,data

results=[]
for name,bleed in [('Murphys-Hard-Soda-Menu-A5',0),('Murphys-Hard-Soda-Menu-A5-3mm-Bleed',3)]:
    path,assets=make_pdf(name,bleed)
    reader=PdfReader(path)
    assert len(reader.pages)==1
    page=reader.pages[0]
    text=page.extract_text()
    assert 'Mango' in text and 'Peach' in text and text.count('80,000₫')==2,repr(text)
    assert abs(float(page.trimbox.width)/mm-148)<.001
    assert abs(float(page.trimbox.height)/mm-210)<.001
    results.append({'file':str(path),'pages':1,'media_mm':[round(float(page.mediabox.width)/mm,3),round(float(page.mediabox.height)/mm,3)],'trim_mm':[148,210],'bleed_mm':bleed,'assets':assets,'text':text,'bytes':path.stat().st_size})
(TMP/'qa.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8')
(OUT/'PRINT-NOTES.txt').write_text('MENU DE BAN MURPHY\'S - A5\n\n1. Murphys-Hard-Soda-Menu-A5.pdf: 148 x 210 mm, doc. In Actual size / 100%, khong chon Fit to page.\n2. Murphys-Hard-Soda-Menu-A5-3mm-Bleed.pdf: 154 x 216 mm, tran le 3 mm moi canh. Nha in cat theo TrimBox 148 x 210 mm.\n3. Chu la vector, font da nhung. Anh logo va hai lon duoc nhung o do phan giai cao.\n4. Dung cho khung mica/menu holder A5. Neu khung hien thi hai mat, in hai ban cung thiet ke.\n5. Hai san pham: Mango Hard Soda va Peach Hard Soda. Moi san pham 80,000 VND.\n',encoding='utf-8')
print(json.dumps(results,ensure_ascii=False,indent=2))
