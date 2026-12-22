from pathlib import Path
import json
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT.parents[1] / '05-Print-Packaging/Steersman-Craft-Beer-Fish-Eye-2026-10-25/PNG'
OUT = ROOT / 'output/pdf/Steersman-Craft-Beer-Fish-Eye-4-Pages-80mm.pdf'
OUT.parent.mkdir(parents=True, exist_ok=True)
items = [
    ('Flying-Bees', 'FLYING BEES', 'HONEY ALE', '4.9%', '#ffe000'),
    ('Dark-Horse', 'DARK HORSE', 'BROWN ALE', '5.5%', '#341603'),
    ('Hoppy-Monster', 'HOPPY MONSTER', 'SESSION IPA', '6.0%', '#07502b'),
    ('Space-Pirate', 'SPACE PIRATE', 'LAGER', '4.2%', '#02183a'),
]
c = canvas.Canvas(str(OUT), pagesize=A4, pageCompression=1)
c.setTitle('Steersman Craft Beer - Four Fish-Eye Labels - 80 mm')
c.setAuthor('Steersman')
c.setSubject('Four A4 pages. One 80 mm circular label per page. Print at Actual size / 100%.')
W,H=A4
D=80*mm
x=(W-D)/2
y=(H-D)/2
for i,(slug,name,style,abv,bg) in enumerate(items,1):
    c.setFillColor(HexColor('#ffffff')); c.rect(0,0,W,H,stroke=0,fill=1)
    c.setFillColor(HexColor('#18251f'))
    c.setFont('Helvetica',10)
    c.drawCentredString(W/2,H-30*mm,'STEERSMAN BREWERY / CRAFT BEER')
    c.setFont('Helvetica-Bold',20)
    c.drawCentredString(W/2,H-43*mm,name)
    c.setFont('Helvetica',10)
    c.drawCentredString(W/2,H-51*mm,f'{style} / {abv} ABV')
    # Opaque disc below source alpha; original artwork stays unmodified.
    c.setFillColor(HexColor(bg))
    c.circle(W/2,H/2,D/2-0.5*mm,stroke=0,fill=1)
    c.drawImage(str(SRC/(slug+'-Fish-Eye.png')),x,y,D,D,mask='auto')
    c.setFillColor(HexColor('#333333'))
    c.setFont('Helvetica-Bold',10)
    c.drawCentredString(W/2,y-11*mm,'FINISHED DIAMETER: 80 mm')
    c.setFont('Helvetica',9)
    c.drawCentredString(W/2,38*mm,'PRINT AT ACTUAL SIZE / 100% - DO NOT FIT TO PAGE')
    c.setStrokeColor(HexColor('#777777')); c.setLineWidth(.4)
    ry=28*mm
    c.line(W/2-15*mm,ry,W/2+15*mm,ry)
    for rx in [W/2-15*mm,W/2+15*mm]: c.line(rx,ry-1.5*mm,rx,ry+1.5*mm)
    c.setFont('Helvetica',8)
    c.drawCentredString(W/2,ry-5*mm,'30 mm scale check')
    c.drawRightString(W-18*mm,12*mm,f'{i} / 4')
    c.showPage()
c.save()
r=PdfReader(str(OUT))
assert len(r.pages)==4
for p,(_,name,style,abv,_) in zip(r.pages,items):
    text=p.extract_text()
    assert name in text and abv in text
    assert abs(float(p.mediabox.width)-W)<.01
    assert len(p.images)==1
    assert p.images[0].image.size==(1254,1254)
print(json.dumps({'pdf':str(OUT),'pages':len(r.pages),'sheet':'A4','label_diameter_mm':80,'embedded_source_pixels':1254,'effective_dpi':round(1254/(80/25.4),1)},indent=2))
