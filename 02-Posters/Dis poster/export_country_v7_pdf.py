"""Extra A5 print file; photography raster, brand typography outlined vector."""
import xml.etree.ElementTree as ET
from pathlib import Path
from export_country_brand_pdf import PDFPathPen, parse_path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'output' / 'Country-BBQ-v7-Panoma'
TMP = ROOT / 'tmp' / 'pdfs' / 'country-feedback-v7-A5.pdf'
FINAL = OUT / 'Country-BBQ-x-Steersman_A5-v7-print.pdf'
source = ET.parse(OUT / 'Country-BBQ-x-Steersman_A5-v7-bleed-source.svg').getroot()
vx, vy, vw, vh = map(float, source.get('viewBox').split())
pw, ph = 154*mm, 216*mm
pdf = canvas.Canvas(str(TMP),pagesize=(pw,ph),pageCompression=1)
pdf.setTitle('Country BBQ x Steersman - Restaurant v7 - A5')
pdf.setAuthor('Steersman Brewery / Country BBQ')
pdf.drawImage(str(OUT / 'Country-BBQ-x-Steersman_A5-v7-photography.png'),0,0,pw,ph)
pdf.saveState()
pdf.transform(pw/vw,0,0,-ph/vh,-vx*pw/vw,ph+vy*ph/vh)
for group in source.iter():
    if not group.get('data-font'):
        continue
    x,y=map(float,group.get('transform').removeprefix('translate(').removesuffix(')').split())
    pdf.saveState()
    pdf.translate(x,y)
    pdf.setFillColor(HexColor(group.get('fill')))
    for element in group:
        path=pdf.beginPath()
        parse_path(element.get('d'),PDFPathPen(path))
        pdf.drawPath(path,fill=1,stroke=0,fillMode=1)
    pdf.restoreState()
pdf.restoreState()
pdf.showPage()
pdf.save()
writer=PdfWriter()
writer.clone_document_from_reader(PdfReader(TMP))
page=writer.pages[0]
page.trimbox=RectangleObject([3*mm,3*mm,151*mm,213*mm])
page.bleedbox=RectangleObject([0,0,pw,ph])
writer.add_metadata({'/Title':'Country BBQ x Steersman - A5 v7',
                     '/Subject':'148 x 210 mm trim, 3 mm bleed, outlined Kairos Pro and SVN-Gotham'})
with FINAL.open('wb') as stream:
    writer.write(stream)
check=PdfReader(FINAL)
assert len(check.pages)==1
assert abs(float(check.pages[0].trimbox.width)/mm-148)<.001
assert abs(float(check.pages[0].trimbox.height)/mm-210)<.001
print(FINAL)
# Print shop reads the page size literally: ship the exact 148 x 210 mm trim page.
import fitz
doc = fitz.open(FINAL)
doc[0].set_mediabox(fitz.Rect(3*mm, 3*mm, 151*mm, 213*mm))
EXACT = OUT / 'Country-BBQ-x-Steersman_A5-v7-148x210mm.pdf'
doc.save(EXACT, garbage=3, deflate=True)
doc.close()
with fitz.open(EXACT) as check_doc:
    w, h = (v / mm for v in check_doc[0].rect[2:])
assert abs(w-148) < .01 and abs(h-210) < .01, (w, h)
FINAL.unlink()  # bleed version only on request
print(EXACT, round(w, 2), round(h, 2))
