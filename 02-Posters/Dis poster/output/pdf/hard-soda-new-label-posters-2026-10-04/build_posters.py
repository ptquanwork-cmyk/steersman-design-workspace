from pathlib import Path
import json, hashlib, subprocess, zipfile
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from PIL import Image
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent
WORK = ROOT.parents[2]
FONT = WORK / 'output/fonts'
pdfmetrics.registerFont(TTFont('Bricolage', str(FONT/'Bricolage/Bricolage/ttf/BricolageGrotesque-ExtraBold.ttf')))
pdfmetrics.registerFont(TTFont('Commissioner', str(FONT/'Commissioner/Commissioner.012/fonts/static/ttfs/Commissioner-Bold.ttf')))
POPPLER = Path(r'C:\Users\quanp\.cache\codex-runtimes\codex-primary-runtime\dependencies\native\poppler\Library\bin\pdftoppm.exe')
ITEMS = [
    ('Peach', ['PEACH'], '5.5%', 'FRAGRANT, BUBBLY PEACH.'),
    ('Tropical-Punch', ['TROPICAL', 'PUNCH'], '6.9%', 'BOLD, FRUITY & TROPICAL.'),
    ('Pink-Guava', ['PINK', 'GUAVA'], '4.9%', 'CRISP, AROMATIC PINK GUAVA.'),
    ('Mango', ['MANGO'], '4.9%', 'SWEET & TANGY MANGO.'),
]

def fitted(c, value, x, y, width, max_size, font='Bricolage'):
    size = min(max_size, width / pdfmetrics.stringWidth(value, font, 1))
    c.setFont(font, size)
    c.drawString(x, y, value)
    return size

results=[]
for slug, title, abv, tasting in ITEMS:
    art = ROOT/'artwork'/f'{slug}.png'
    pdf = ROOT/'PDF'/f'Steersman-{slug}-Hard-Soda.pdf'
    c = canvas.Canvas(str(pdf), pagesize=(128*mm, 160*mm), pageCompression=1)
    c.setTitle(f'Steersman {slug.replace("-", " ")} Hard Soda - new label')
    c.setAuthor('Steersman')
    c.saveState()
    c.scale(128*mm/1000, 160*mm/1250)
    c.drawImage(str(art), 0, 0, 1000, 1250)
    c.setFillColor(HexColor('#111111'))
    c.setFont('Commissioner', 18)
    c.drawString(52, 1203, 'STEERSMAN BREWERY')
    c.drawRightString(948, 1203, 'HARD SODA / 330 ML')
    if len(title)==1:
        fitted(c, title[0], 44, 1030, 902, 225)
    else:
        fitted(c, title[0], 48, 1070, 900, 149)
        fitted(c, title[1], 48, 960 if slug=='Pink-Guava' else 945, 900, 149)
    c.saveState()
    c.translate(125, 590)
    c.rotate(90)
    fitted(c, 'HARD SODA', 0, 0, 330, 85)
    c.restoreState()
    c.setLineWidth(1.6)
    c.line(52, 130, 948, 130)
    c.setFont('Commissioner', 31)
    c.drawString(52, 82, f'{abv} ABV / 330 ML')
    c.setFont('Commissioner', 23)
    c.drawRightString(948, 86, 'BEST SERVED CHILLED')
    c.setFont('Commissioner', 18)
    c.drawString(52, 43, tasting)
    c.restoreState()
    c.showPage()
    c.save()
    png = ROOT/'PNG'/f'Steersman-{slug}-2400x3000'
    subprocess.run([str(POPPLER), '-singlefile', '-png', '-scale-to-x', '2400', '-scale-to-y', '3000', str(pdf), str(png)], check=True, capture_output=True)
    preview = ROOT/'preview'/f'{slug}'
    subprocess.run([str(POPPLER), '-singlefile', '-png', '-scale-to-x', '800', '-scale-to-y', '1000', str(pdf), str(preview)], check=True, capture_output=True)
    reader = PdfReader(str(pdf))
    text = reader.pages[0].extract_text()
    assert len(reader.pages)==1 and abv in text and 'HARD SODA' in text and '330 ML' in text
    assert abs(float(reader.pages[0].mediabox.width)/(128*mm)-1)<0.001
    assert Image.open(png.with_suffix('.png')).size==(2400,3000)
    source_size = Image.open(art).size
    fonts=reader.pages[0]['/Resources']['/Font']
    embedded = [str(v.get_object().get('/BaseFont')) for v in fonts.values()]
    results.append({'flavor':slug, 'abv':abv, 'can_ml':330, 'artwork_native_px':source_size, 'png_export_px':[2400,3000], 'pdf_size_mm':[128,160], 'raster_effective_ppi_at_pdf_size':round(source_size[0]/(128/25.4),1), 'fonts':embedded, 'pdf_text':text, 'pdf_bytes':pdf.stat().st_size})

# Review sheet is a scratch PDF, rendered to the handoff preview.
review = ROOT/'preview'/'review-sheet.pdf'
c = canvas.Canvas(str(review), pagesize=(800,1000))
for i,(slug,*_) in enumerate(ITEMS):
    c.drawImage(str(ROOT/'preview'/f'{slug}.png'), (i%2)*400, (1-i//2)*500, 400,500)
c.showPage(); c.save()
subprocess.run([str(POPPLER), '-singlefile', '-png', '-scale-to-x', '1600', '-scale-to-y', '2000', str(review), str(ROOT/'Preview-4-Posters')], check=True, capture_output=True)
(ROOT/'VALIDATION.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(results,ensure_ascii=False,indent=2))
