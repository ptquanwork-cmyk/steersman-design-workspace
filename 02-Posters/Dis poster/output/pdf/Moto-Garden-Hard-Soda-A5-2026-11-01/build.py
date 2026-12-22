from pathlib import Path
from io import BytesIO
import json
import subprocess
import zipfile

from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject

ROOT = Path(__file__).resolve().parent
WORK = ROOT.parents[2]
ASSETS = ROOT / 'assets'
STEM = 'Moto-Garden-Hard-Soda-A5'
ART = ASSETS / 'Realistic-Product-Artwork.png'
LOGO = ASSETS / 'Moto-Garden-Original-Reference.png'
POPPLER = Path('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/poppler/Library/bin/pdftoppm.exe')
GREEN = '#2A4626'
CREAM = '#F4E7B1'
INK = '#294225'

for name, path in {
    'Display': WORK / 'output/fonts/Bricolage/Bricolage/ttf/BricolageGrotesque-ExtraBold.ttf',
    'Body': WORK / 'output/fonts/Commissioner/Commissioner.012/fonts/static/ttfs/Commissioner-Regular.ttf',
    'Medium': WORK / 'output/fonts/Commissioner/Commissioner.012/fonts/static/ttfs/Commissioner-Medium.ttf',
    'Serif': WORK / 'output/hard-sodas-menu/fonts/PTSerif-Regular.ttf',
}.items():
    pdfmetrics.registerFont(TTFont(name, str(path)))


def centered(c, text, x, top, size, font='Body', color=CREAM, tracking=0):
    c.setFillColor(HexColor(color))
    obj = c.beginText()
    obj.setFont(font, size)
    obj.setCharSpace(tracking)
    width = pdfmetrics.stringWidth(text, font, size) + tracking * max(0, len(text) - 1)
    obj.setTextOrigin(x * mm - width / 2, (210 - top) * mm)
    obj.textOut(text)
    c.drawText(obj)


def original_logo(c):
    # Clip the original screenshot at PDF placement; preserve every logo pixel.
    source_w, source_h = Image.open(LOGO).size
    scale = 28 * mm / 362
    cx, cy, radius = 37 * mm, (210 - 21.5) * mm, 14 * mm
    c.saveState()
    clip = c.beginPath()
    clip.circle(cx, cy, radius)
    c.clipPath(clip, stroke=0, fill=0)
    c.drawImage(str(LOGO), cx - 207.5 * scale, cy - (source_h - 219.5) * scale,
                width=source_w * scale, height=source_h * scale, mask='auto')
    c.restoreState()


def create_pdf(bleed):
    stream = BytesIO()
    width, height = (148 + 2 * bleed) * mm, (210 + 2 * bleed) * mm
    c = canvas.Canvas(stream, pagesize=(width, height), pageCompression=1)
    c.setTitle('Moto Garden Cafe - Peach & Tropical Punch Hard Soda - A5')
    c.setAuthor('Moto Garden Cafe / Steersman')
    c.setSubject('A5 table menu - Peach 79,000 VND / Tropical Punch 85,000 VND')
    c.translate(bleed * mm, bleed * mm)
    iw, ih = Image.open(ART).size
    scale = max((148 + 2 * bleed) * mm / iw, (210 + 2 * bleed) * mm / ih)
    c.drawImage(str(ART), 74 * mm - iw * scale / 2, 105 * mm - ih * scale / 2,
                width=iw * scale, height=ih * scale)

    c.setFillColor(HexColor(GREEN))
    c.rect(-bleed * mm, (210 - 64) * mm, width, (64 + bleed) * mm, stroke=0, fill=1)

    original_logo(c)
    brand = ASSETS / 'Steersman-New-Official-Logo.png'
    brand_w, brand_h = Image.open(brand).size
    brand_height = 57 * mm * brand_h / brand_w
    c.drawImage(str(brand), 69 * mm, (210 - 21.5) * mm - brand_height / 2,
                width=57 * mm, height=brand_height, mask='auto')
    centered(c, '×', 60.5, 24, 19, 'Serif')
    centered(c, 'MOTO GARDEN CAFE', 74, 43, 16.8, 'Serif', tracking=0.45)
    centered(c, 'HARD SODA', 74, 58, 32, 'Display', tracking=0.35)
    c.setStrokeColor(HexColor(CREAM))
    c.setLineWidth(0.22 * mm)
    c.line(13 * mm, (210 - 36.6) * mm, 45.5 * mm, (210 - 36.6) * mm)
    c.line(102.5 * mm, (210 - 36.6) * mm, 135 * mm, (210 - 36.6) * mm)

    c.setFillColor(HexColor(CREAM))
    c.rect(-bleed * mm, -bleed * mm, width, (39 + bleed) * mm, fill=1, stroke=0)
    c.setStrokeColor(HexColor('#B9BC8F'))
    c.setLineWidth(0.25 * mm)
    c.line(74 * mm, 8 * mm, 74 * mm, 31.5 * mm)
    for x, title, price in [(39, 'Peach', '79.000'), (109, 'Tropical Punch', '85.000')]:
        centered(c, title, x, 181.6, 13.5, 'Serif', INK)
        centered(c, 'HARD SODA', x, 187.3, 7.3, 'Medium', INK, tracking=1.3)
        full_width = pdfmetrics.stringWidth(price, 'Display', 22.5) + pdfmetrics.stringWidth(' đ', 'Medium', 12)
        left = x * mm - full_width / 2
        c.setFillColor(HexColor(INK))
        price_text = c.beginText(left, 11.5 * mm)
        price_text.setCharSpace(0)
        price_text.setFont('Display', 22.5)
        price_text.textOut(price)
        price_text.setFont('Medium', 12)
        price_text.textOut(' đ')
        c.drawText(price_text)
    centered(c, 'MOTO GARDEN CAFE', 74, 206.2, 5.5, 'Medium', INK, tracking=1.5)
    c.showPage()
    c.save()
    stream.seek(0)
    reader = PdfReader(stream)
    writer = PdfWriter()
    page = writer.add_page(reader.pages[0])
    page.trimbox = RectangleObject([bleed * mm, bleed * mm, (148 + bleed) * mm, (210 + bleed) * mm])
    page.bleedbox = RectangleObject([0, 0, width, height])
    writer.add_metadata(reader.metadata)
    target = ROOT / (STEM + ('-3mm-Bleed' if bleed else '') + '.pdf')
    with target.open('wb') as handle:
        writer.write(handle)
    return target


def main():
    assert ART.is_file() and LOGO.is_file()
    outputs = [create_pdf(bleed) for bleed in (0, 3)]
    validation = []
    for path, bleed in zip(outputs, (0, 3)):
        reader = PdfReader(path)
        assert len(reader.pages) == 1
        page = reader.pages[0]
        text = page.extract_text()
        for required in ['MOTO GARDEN CAFE', 'HARD SODA', 'Peach', 'Tropical Punch', '79.000', '85.000', 'đ']:
            assert required in text, required
        actual = [float(page.mediabox.width) / mm, float(page.mediabox.height) / mm]
        expected = [148 + bleed * 2, 210 + bleed * 2]
        assert all(abs(a - b) < .01 for a, b in zip(actual, expected))
        assert abs(float(page.trimbox.width) / mm - 148) < .01
        assert abs(float(page.trimbox.height) / mm - 210) < .01
        validation.append({'file': path.name, 'pages': 1, 'page_mm': actual, 'trim_mm': [148, 210], 'text_checked': True})
    for dpi, suffix in [(180, 'Preview'), (600, '600dpi')]:
        subprocess.run([str(POPPLER), '-png', '-singlefile', '-r', str(dpi), str(outputs[0]), str(ROOT / (STEM + '-' + suffix))], check=True)
    subprocess.run([str(POPPLER), '-png', '-singlefile', '-r', '100', str(outputs[1]), str(ROOT / 'assets/Bleed-Preview')], check=True)
    (ROOT / 'VALIDATION.json').write_text(json.dumps(validation, indent=2), encoding='utf-8')
    (ROOT / 'PRINT-NOTES.txt').write_text(
        'MOTO GARDEN CAFE - A5 HARD SODA MENU\n'
        'Trim size: 148 x 210 mm, portrait, one face.\n'
        'Regular PDF: exact A5. Print Actual Size / 100%.\n'
        'Bleed PDF: 154 x 216 mm MediaBox; 148 x 210 mm TrimBox; 3 mm bleed each edge.\n'
        'PNG: rendered at 600 dpi; vector menu text is preserved in both PDFs.\n'
        'Photographic layer: native 1053 x 1493 px (about 181 ppi at A5); PNG export dpi does not add native photographic detail.\n'
        'Logo: unchanged original screenshot pixels, clipped at PDF placement.\n'
        'Steersman: current official Canvas vertical logotype, high-resolution original PNG; SVG source retained.\n'
        'Photo layer: ImageGen-built scene using supplied local Steersman can artwork.\n'
        'Color: RGB, no printer-specific ICC conversion.\n'
        'Prices: Peach Hard Soda 79,000 VND; Tropical Punch Hard Soda 85,000 VND.\n', encoding='utf-8')
    with zipfile.ZipFile(ROOT / (STEM + '-Print-Pack.zip'), 'w', zipfile.ZIP_DEFLATED) as package:
        for path in outputs + [ROOT / (STEM + '-600dpi.png'), ROOT / (STEM + '-Preview.png'), ROOT / 'PRINT-NOTES.txt', ASSETS / 'IMAGEGEN-PROMPTS.txt']:
            package.write(path, path.name)
    print(json.dumps(validation, indent=2))


if __name__ == '__main__':
    main()
