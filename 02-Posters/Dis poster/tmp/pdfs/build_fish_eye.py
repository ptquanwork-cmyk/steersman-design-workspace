from pathlib import Path
import json
import shutil
from zipfile import ZipFile, ZIP_DEFLATED
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject
from PIL import Image

ROOT = Path(r'C:\Users\quanp\Downloads\CODEX WORKSPACE\Steerman\02-Posters\Dis poster')
OUT = ROOT / 'output/pdf/hard-soda-fish-eye-80mm-2026-10-03'
ART = OUT / 'PNG'
MASTER = OUT / 'Steersman-Hard-Soda-Fish-Eye-80mm.pdf'
SHEET = OUT / 'Steersman-Hard-Soda-Fish-Eye-A4-Actual-Size.pdf'
MANIFEST = ROOT / 'tmp/pdfs/fish-eye-manifest.json'

def draw_disc(c, path, x, y, diameter):
    c.saveState()
    clip = c.beginPath()
    clip.circle(x + diameter / 2, y + diameter / 2, diameter / 2)
    c.clipPath(clip, stroke=0, fill=0)
    c.drawImage(str(path), x, y, diameter, diameter, mask='auto')
    c.restoreState()

def main():
    specs = json.loads(MANIFEST.read_text(encoding='utf-8'))
    ART.mkdir(parents=True, exist_ok=True)
    (OUT / 'Original-Generated-Artwork').mkdir(exist_ok=True)
    c = canvas.Canvas(str(MASTER), pagesize=(80*mm, 80*mm), pageCompression=1)
    c.setTitle('Steersman Hard Soda - Four 80 mm Round Fish Eye Labels')
    c.setAuthor('Steersman Brewery')
    c.setSubject('Mango, Pink Guava, Tropical Punch, Peach. Trim diameter 80 mm.')
    for item in specs:
        src = Path(item['path'])
        with Image.open(src) as im:
            assert im.mode in ('RGB', 'RGBA') and im.size[0] == im.size[1]
            item['native_pixels'] = im.size[0]
            item['effective_dpi_at_80mm'] = round(im.size[0] / (80 / 25.4), 1)
        shutil.copy2(src, OUT / 'Original-Generated-Artwork' / (item['slug']+'.png'))
        draw_disc(c, src, 0, 0, 80*mm)
        c.showPage()
    c.save()
    reader = PdfReader(MASTER)
    writer = PdfWriter()
    writer.clone_document_from_reader(reader)
    for page in writer.pages:
        page.trimbox = RectangleObject([0, 0, 80*mm, 80*mm])
        page.bleedbox = RectangleObject([0, 0, 80*mm, 80*mm])
    with MASTER.open('wb') as f:
        writer.write(f)

    c = canvas.Canvas(str(SHEET), pagesize=(210*mm, 297*mm), pageCompression=1)
    c.setTitle('Steersman Hard Soda - A4 Print Sheet - 80 mm Each')
    c.setAuthor('Steersman Brewery')
    c.setFillColorRGB(.08, .12, .10)
    c.setFont('Helvetica-Bold', 18)
    c.drawCentredString(105*mm, 279*mm, 'STEERSMAN BREWERY')
    c.setFont('Helvetica', 9)
    c.drawCentredString(105*mm, 271*mm, 'HARD SODA / FOUR ROUND TAP LABELS / DIAMETER 80 mm')
    positions = [(15, 175), (115, 175), (15, 75), (115, 75)]
    for item, (x,y) in zip(specs, positions):
        draw_disc(c, item['path'], x*mm, y*mm, 80*mm)
        c.setFont('Helvetica-Bold', 9)
        c.drawCentredString((x+40)*mm, (y-7)*mm, item['title'])
    c.setFont('Helvetica', 9)
    c.drawCentredString(105*mm, 27*mm, 'PRINT AT ACTUAL SIZE / 100% - DO NOT FIT TO PAGE')
    c.setLineWidth(.25)
    c.line(90*mm, 17*mm, 120*mm, 17*mm)
    c.line(90*mm, 15.5*mm, 90*mm, 18.5*mm)
    c.line(120*mm, 15.5*mm, 120*mm, 18.5*mm)
    c.setFont('Helvetica', 7)
    c.drawCentredString(105*mm, 12*mm, '30 mm scale check')
    c.save()
    assert len(PdfReader(MASTER).pages) == 4
    assert len(PdfReader(SHEET).pages) == 1
    for pg in PdfReader(MASTER).pages:
        assert abs(float(pg.mediabox.width)/mm - 80) < .001
        assert abs(float(pg.mediabox.height)/mm - 80) < .001
    (OUT / 'SPECIFICATIONS.json').write_text(json.dumps(specs, indent=2, ensure_ascii=False), encoding='utf-8')
    (OUT / 'HUONG-DAN-IN.txt').write_text('BỘ 4 FISH EYE HARD SODA - STEERSMAN BREWERY\n\nMango / Pink Guava / Tropical Punch / Peach.\nĐường kính cắt thành phẩm: 80 mm (8 cm).\nPDF 80mm: 4 trang, mỗi trang một vị, khổ 80 x 80 mm, hình tròn đúng 80 mm.\nPDF A4: bốn hình tròn 80 mm trên một trang. In Actual size / 100%; không Fit to page.\nPNG: nền ngoài hình tròn trong suốt, xuất từ PDF ở 600 dpi.\nOriginal-Generated-Artwork: ảnh gốc AI 1254 x 1254 px, tương đương khoảng 398 dpi ở 8 cm. PNG 600 dpi là bản xuất, không tăng chi tiết gốc.\nThiết kế được chuyển bố cục bằng built-in ImageGen từ label cũ; đây là bản raster, không phải vector gốc.\nĐã bỏ ABV, dung tích và thông tin mặt sau theo bố cục fish eye mẫu.\nFile này ở kích thước thành phẩm, không có bleed. Cắt theo chu vi hình tròn.\n', encoding='utf-8')
    print(str(OUT))

if __name__ == '__main__':
    main()
