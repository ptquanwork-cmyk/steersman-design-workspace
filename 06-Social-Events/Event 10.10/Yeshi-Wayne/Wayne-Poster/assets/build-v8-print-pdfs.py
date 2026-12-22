from pathlib import Path
import json
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject

root = Path(__file__).resolve().parent.parent
out = root / 'V8-Print-54.5x74.5cm'
assets = out / 'assets'
spec = json.loads((out / 'print-specification.json').read_text(encoding='utf-8'))

for bleed in (False, True):
    name = 'Wayne-V8-PRINT-54.5x74.5cm' + ('-BLEED-3mm' if bleed else '') + '.pdf'
    page_w, page_h = (551, 751) if bleed else (545, 745)
    margin = 3 if bleed else 0
    temp = assets / ('bleed-intermediate.pdf' if bleed else 'trim-intermediate.pdf')
    c = canvas.Canvas(str(temp), pagesize=(page_w * mm, page_h * mm), pageCompression=1)
    c.setTitle('Wayne V8 - 545 x 745 mm' + (' - 3 mm bleed' if bleed else ''))
    c.setAuthor('Steersman / Yeshi')
    c.setSubject('Approved V8; full colour; matte laminate; actual size 100%; no crop or redraw')
    c.setFillColorRGB(255/255, 246/255, 220/255)
    c.rect(0, 0, page_w*mm, page_h*mm, stroke=0, fill=1)
    if bleed:
        # Only the outermost photographic columns extend beyond TrimBox.
        # This avoids embedding a second full-poster bitmap.
        for side, x in [('left', 0), ('right', 548)]:
            c.drawImage(ImageReader(str(assets / (side + '-bleed-edge.png'))),
                        x*mm, (3+31.875)*mm, width=3*mm, height=681.25*mm, mask=None)
    # Overlay the same exact interior on both versions. Preserve the 4:5 artwork ratio.
    c.setFillColorRGB(1, 246/255, 220/255)
    c.rect(margin*mm, margin*mm, 545*mm, 745*mm, stroke=0, fill=1)
    c.drawImage(ImageReader(str(assets / 'V8-Approved-Art-300dpi.png')),
                margin*mm, (margin+31.875)*mm, width=545*mm, height=681.25*mm, mask=None)
    c.showPage()
    c.save()
    reader = PdfReader(str(temp))
    page = reader.pages[0]
    page.trimbox = RectangleObject([margin*mm, margin*mm, (margin+545)*mm, (margin+745)*mm])
    page.bleedbox = RectangleObject([0, 0, page_w*mm, page_h*mm])
    page.cropbox = RectangleObject([0, 0, page_w*mm, page_h*mm])
    writer = PdfWriter()
    writer.add_page(page)
    writer.add_metadata(reader.metadata)
    with (out / name).open('wb') as stream:
        writer.write(stream)
    print(name, page_w, page_h)
