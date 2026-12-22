#!/usr/bin/env python
# Fish eye 80 mm Yuzu Lemon: art + mau tu poster On Tap 09, bo cuc theo bo fish eye hard soda nhan moi.
# Chay: py -3.12 fisheye.py  -> ../Fish-Eye-Yuzu-Lemon/ (PDF 80x80 mm dung kich thuoc, PNG 600 dpi nen ngoai trong suot)
import subprocess
import fitz
from build import R, CH, CSS, BEACON, LOGO, P, place, text, fit, uri

D = 80
C = D / 2
p = P['09-Yuzu-Lemon']
OUT = R / 'Fish-Eye-Yuzu-Lemon'
OUT.mkdir(exist_ok=True)


def bone(x0, x1, y):
    """Gach ngang dau xuong, nhu dong ABV tren fish eye hard soda."""
    out = f'<path d="M{x0} {y}H{x1}" stroke="{BEACON}" stroke-width="1"/>'
    for x in (x0, x1):
        out += f'<circle cx="{x}" cy="{y - .55}" r=".62" fill="{BEACON}"/><circle cx="{x}" cy="{y + .55}" r=".62" fill="{BEACON}"/>'
    return out


lg = LOGO / 'Logotype/Vertical Version/SVG/6.Logotype_Vertical_Canvas.svg'
ns = fit('YUZU LEMON', 50, 7.2)
art = (f'<circle cx="{C}" cy="{C}" r="{C}" fill="{p["fill"]}"/>'
       f'<circle cx="{C}" cy="{C}" r="{C - 1.6}" fill="none" stroke="{BEACON}" stroke-width=".9"/>'
       f'<image href="{uri(lg)}" x="{C - 21}" y="7.6" width="42" height="14.6"/>'
       + place(R / 'assets/yuzu.png', C, 53.5, 46, 31)
       + text('YUZU LEMON', C, 60.6, ns, p['ink']) + text('HARD SODA', C, 60.6 + ns * 1.08, ns, p['ink'])
       + text('NEW', C, 72.4, 3.7, BEACON, ls=.25) + bone(C - 15, C - 6.2, 71.1) + bone(C + 6.2, C + 15, 71.1))
html = (f'<!doctype html><meta charset=utf-8><style>{CSS}@page{{size:{D}mm {D}mm;margin:0}}svg{{display:block}}</style>'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{D}mm" height="{D}mm" viewBox="0 0 {D} {D}">{art}</svg>')
f = R / 'build' / 'fisheye.html'
f.write_text(html, encoding='utf8')
pdf = OUT / 'Steersman-Yuzu-Lemon-Fish-Eye-80mm.pdf'
subprocess.run([CH, '--headless=new', '--disable-gpu', '--no-pdf-header-footer', '--allow-file-access-from-files',
                f'--print-to-pdf={pdf}', f.as_uri()], capture_output=True, timeout=170)
f.unlink()
d = fitz.open(pdf)
assert len(d) == 1, len(d)
# Chrome lam tron trang len 80.09 mm -> cat ve dung 80 x 80 mm (nha in can dung kich thuoc)
r = fitz.Rect(0, 0, D * 72 / 25.4, D * 72 / 25.4)
d[0].set_cropbox(r)
d[0].set_mediabox(r)
d.saveIncr()
d[0].get_pixmap(dpi=600, alpha=True).save(OUT / 'Steersman-Yuzu-Lemon-Fish-Eye-80mm-600dpi.png')
print(pdf, d[0].rect)
