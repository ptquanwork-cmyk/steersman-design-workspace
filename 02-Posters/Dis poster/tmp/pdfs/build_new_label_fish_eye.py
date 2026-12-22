import json
from pathlib import Path
import build_fish_eye as base

base.OUT = base.ROOT / 'output/pdf/hard-soda-new-label-fish-eye-80mm-2026-10-03'
base.ART = base.OUT / 'PNG'
base.MASTER = base.OUT / 'Steersman-New-Hard-Soda-Fish-Eye-80mm.pdf'
base.SHEET = base.OUT / 'Steersman-New-Hard-Soda-Fish-Eye-A4-Actual-Size.pdf'
base.MANIFEST = base.ROOT / 'tmp/pdfs/fish-eye-new-clean-manifest.json'
specs = json.loads(base.MANIFEST.read_text(encoding='utf-8'))
colors = {s['path']: s['background_rgb'] for s in specs}
original_draw = base.draw_disc

def draw_disc(c, path, x, y, diameter):
    c.saveState()
    c.setFillColorRGB(*colors[str(path)])
    c.circle(x+diameter/2, y+diameter/2, diameter/2, stroke=0, fill=1)
    clip = c.beginPath()
    clip.circle(x+diameter/2, y+diameter/2, diameter/2)
    c.clipPath(clip, stroke=0, fill=0)
    artwork_size = diameter * 1.015
    offset = (artwork_size-diameter)/2
    c.drawImage(str(path),x-offset,y-offset,artwork_size,artwork_size,mask='auto')
    c.restoreState()

base.draw_disc = draw_disc
base.main()
(base.OUT/'HUONG-DAN-IN.txt').write_text('BỘ FISH EYE 8 CM - LABEL HARD SODA MỚI\n\nMango / Pink Guava / Tropical Punch / Peach.\nNguồn nhận diện: New Brochures/Hard Soda_Sticker Label (1).pdf.\nĐường kính thành phẩm: 80 mm. PDF 80mm có 4 trang, mỗi trang một vị.\nPDF A4 có cả bốn vị trên một trang. In Actual size / 100%; không Fit to page.\nPNG nền ngoài trong suốt, nền bên trong kín màu, xuất từ PDF ở 600 dpi.\nChi tiết gốc AI 1254 x 1254 px tương đương khoảng 398 dpi ở 8 cm; xuất 600 dpi không tăng chi tiết gốc.\nĐây là thiết kế raster chuyển bố cục bằng built-in ImageGen, không phải vector nguyên bản.\nMango 4.9% ABV / Pink Guava 4.9% ABV / Tropical Punch 6.9% ABV / Peach 5.5% ABV, xác minh trên file label mới.\nĐã giữ bố cục logo thương hiệu, hình minh họa và màu theo label mới; bỏ nội dung mặt sau và dung tích lon.\nPDF ở kích thước thành phẩm, không có bleed. Cắt theo chu vi tròn.\nPROMPTS.json lưu các prompt đã dùng.\n',encoding='utf-8')
