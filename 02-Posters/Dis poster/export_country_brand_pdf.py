"""Export A4 with 300-DPI photography and outlined vector brand typography."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'tmp' / 'font-tools'))
from fontTools.pens.basePen import BasePen
from fontTools.svgLib.path import parse_path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject

PREFIX = sys.argv[1] if len(sys.argv) > 1 else 'Country-BBQ-x-Steersman_A4-brand-v4'
OUT = ROOT / 'output'
SVG = '{http://www.w3.org/2000/svg}'

class PDFPathPen(BasePen):
    def __init__(self, path):
        super().__init__(None)
        self.path = path
    def _moveTo(self, point):
        self.path.moveTo(*point)
    def _lineTo(self, point):
        self.path.lineTo(*point)
    def _curveToOne(self, p1, p2, p3):
        self.path.curveTo(*p1, *p2, *p3)
    def _closePath(self):
        self.path.close()
    def _endPath(self):
        pass

def main():
    pw, ph = 216 * mm, 303 * mm
    tmp = ROOT / 'tmp' / 'pdfs' / f'{PREFIX}-vector-temp.pdf'
    tmp.parent.mkdir(parents=True, exist_ok=True)
    final = OUT / 'pdf' / f'{PREFIX}-print.pdf'
    pdf = canvas.Canvas(str(tmp), pagesize=(pw, ph), pageCompression=1)
    pdf.setTitle('Country BBQ x Steersman - A4 Country Brand Revision')
    pdf.setAuthor('Steersman Brewery / Country BBQ')
    pdf.drawImage(str(OUT / f'{PREFIX}-photography.png'), 0, 0, pw, ph, mask='auto')
    typography = ET.parse(OUT / f'{PREFIX}-typography.svg').getroot()
    pdf.saveState()
    pdf.transform(pw / 2551, 0, 0, -ph / 3579, 0, ph)
    for group in typography:
        if group.tag != SVG + 'g':
            continue
        coords = group.get('transform').removeprefix('translate(').removesuffix(')').split()
        pdf.saveState()
        pdf.translate(float(coords[0]), float(coords[1]))
        pdf.setFillColor(HexColor(group.get('fill')))
        for element in group:
            if element.tag != SVG + 'path':
                continue
            path = pdf.beginPath()
            parse_path(element.get('d'), PDFPathPen(path))
            pdf.drawPath(path, fill=1, stroke=0, fillMode=1)
        pdf.restoreState()
    pdf.restoreState()
    pdf.showPage()
    pdf.save()
    writer = PdfWriter()
    writer.clone_document_from_reader(PdfReader(tmp))
    page = writer.pages[0]
    page.trimbox = RectangleObject([3*mm, 3*mm, pw-3*mm, ph-3*mm])
    page.bleedbox = RectangleObject([0, 0, pw, ph])
    page.cropbox = RectangleObject([0, 0, pw, ph])
    writer.add_metadata({'/Title':f'Country BBQ x Steersman - A4 Brand {PREFIX.rsplit("-", 1)[-1]}',
                         '/Subject':'A4 210 x 297 mm trim; 3 mm bleed; vector Kairos Pro / SVN-Gotham typography'})
    with final.open('wb') as file:
        writer.write(file)
    print(final)

if __name__ == '__main__':
    main()
