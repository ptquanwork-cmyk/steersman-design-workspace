#!/usr/bin/env python
# Dung artwork decal 2 ban. Don vi mm, in 1:1 qua Chrome -> PDF -> PNG preview.
import subprocess, sys, fitz
from pathlib import Path
from PIL import Image

R = Path(__file__).resolve().parent.parent
CH = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
A, B, H, C, W = '#051C2C', '#FED141', '#003C71', '#F5E1A4', '#FFFFFF'
BL = 10  # bleed mm


def lg(n): return f'../assets/logos/{n}.svg'
def st(n): return f'../assets/stickers/{n}.png'


def img(src, x, y, w, rot=0, z=''):
    return f'<img src="{src}" style="position:absolute;left:{x}mm;top:{y}mm;width:{w}mm;transform:rotate({rot}deg);{z}">'


def S(n, cx, cy, w, rot=0):  # sticker dat theo tam
    i = Image.open(R / 'assets/stickers' / f'{n}.png')
    return img(st(n), cx - w / 2, cy - w * i.height / i.width / 2, w, rot)


def txt(t, x, y, size, col, w=None, weight=800, ls=0, align='left', rot=0, lh=.92):
    ww = f'width:{w}mm;' if w else 'white-space:nowrap;'
    return (f'<div style="position:absolute;left:{x}mm;top:{y}mm;{ww}font:{weight} {size}mm/{lh} BG;'
            f'color:{col};letter-spacing:{ls}em;text-align:{align};transform:rotate({rot}deg)">{t}</div>')


def tag(x, y, w, size, col):
    return (f'<div style="position:absolute;left:{x}mm;top:{y}mm;width:{w}mm;white-space:nowrap;text-align:center;'
            f'font:800 {size}mm/1 BG;color:{col}">CRAFT BEER / HARD SODA</div>')


def wave(w, top, amp, wl, col, ph, bottom):
    d = f'M{-wl + ph} {top}'
    for i in range((int(w / wl) + 3) * 2):
        d += f' q{wl / 4} {(-1 if i % 2 == 0 else 1) * amp * 2} {wl / 2} 0'
    return f'<path d="{d} V{bottom} H{-wl * 2} Z" fill="{col}"/>'


def waves(w, h, layers):  # layers: (top, amp, wavelength, color, phase)
    v = f'{-BL} {-BL} {w + 2 * BL} {h + 2 * BL}'
    body = ''.join(wave(w + 2 * BL, t, a, l, c, p, h + BL) for t, a, l, c, p in layers)
    return (f'<svg style="position:absolute;left:{-BL}mm;top:{-BL}mm;width:{w + 2 * BL}mm;'
            f'height:{h + 2 * BL}mm" viewBox="{v}">{body}</svg>')


def rect(x, y, w, h, col):
    return f'<div style="position:absolute;left:{x}mm;top:{y}mm;width:{w}mm;height:{h}mm;background:{col}"></div>'


def seal(cx, cy, d, rot=0, bg=B, ink='3.Logomark_Anchor', ring=W):
    # logo tron dang sticker die-cut: logo goc, chi them nen
    return (f'<div style="position:absolute;left:{cx - d / 2}mm;top:{cy - d / 2}mm;width:{d}mm;height:{d}mm;'
            f'border-radius:50%;background:{ring};transform:rotate({rot}deg)">'
            f'<div style="position:absolute;inset:{d * .035}mm;border-radius:50%;background:{bg}"></div>'
            f'<img src="{lg(ink)}" style="position:absolute;left:{d * .07}mm;top:{d * .07}mm;width:{d * .86}mm"></div>')


def pill(t, cx, cy, size, bg, ink, rot=0, ring=W):
    return (f'<div style="position:absolute;left:{cx}mm;top:{cy}mm;transform:translate(-50%,-50%) rotate({rot}deg);'
            f'white-space:nowrap;font:800 {size}mm/1 BG;color:{ink};background:{bg};'
            f'padding:{size * .42}mm {size * .7}mm {size * .5}mm;border:{size * .13}mm solid {ring};'
            f'border-radius:{size * .45}mm">{t}</div>')


CSS = '''@font-face{font-family:BG;src:url(../assets/fonts/BricolageGrotesque-ExtraBold.ttf);font-weight:800}
@font-face{font-family:BG;src:url(../assets/fonts/BricolageGrotesque-SemiBold.ttf);font-weight:600}
html,body{margin:0;padding:0}*{box-sizing:border-box}'''


def page(path, w, h, bg, body):
    bgcss = f'background:{bg};' if bg else ''
    html = (f'<!doctype html><meta charset=utf-8><style>{CSS}@page{{size:{w + 2 * BL}mm {h + 2 * BL}mm;margin:0}}'
            f'.p{{position:relative;width:{w + 2 * BL}mm;height:{h + 2 * BL}mm;overflow:hidden;{bgcss}'
            f'-webkit-print-color-adjust:exact;print-color-adjust:exact}}'
            f'.t{{position:absolute;left:{BL}mm;top:{BL}mm;width:{w}mm;height:{h}mm}}</style>'
            f'<div class=p><div class=t>{body}</div></div>')
    f = R / 'build' / (Path(path).stem + '.html')
    f.write_text(html, encoding='utf8')
    pdf = R / path
    pdf.parent.mkdir(exist_ok=True, parents=True)
    subprocess.run([CH, '--headless=new', '--disable-gpu', '--no-pdf-header-footer',
                    '--allow-file-access-from-files', f'--print-to-pdf={pdf}', f.as_uri()],
                   capture_output=True, timeout=170)
    d = fitz.open(pdf)
    pt = 72 / 25.4
    r = d[0].rect
    assert len(d) == 1, (path, len(d))
    assert abs(r.width / pt - (w + 2 * BL)) < 1 and abs(r.height / pt - (h + 2 * BL)) < 1, (path, r.width / pt, r.height / pt)
    # PNG cat dung trim, dung lam texture mockup va preview
    z = min(3000 / (max(w, h) * pt), 2.6)
    clip = fitz.Rect(BL * pt, BL * pt, (w + BL) * pt, (h + BL) * pt)
    pm = d[0].get_pixmap(matrix=fitz.Matrix(z, z), clip=clip, alpha=not bg)
    pm.save(pdf.with_suffix('.png'))
    print(path, pm.width, pm.height)
    d.close()
    f.unlink()


HW, HH, SW, SH = 600, 300, 580, 1840
FRT, FRB, FRS, FRH = 50, 65, 50, 1300
GW, GH, BW, BH, KW, KH = 460, 150, 300, 40, 440, 35
SEA = 1400


def strips(D, bg, ink, wheel, horiz):
    page(D + '04a-Khung-tren_560x50.pdf', 560, FRT, bg, img(lg(horiz), 130, 14.5, 300))
    page(D + '04b-Khung-duoi_560x65.pdf', 560, FRB, bg,
         txt('STEER YOUR OWN LIFE', 0, 17, 30, ink, w=560, align='center', lh=1)
         + img(lg(wheel), 36, 12, 41) + img(lg(wheel), 483, 12, 41))
    page(D + '04c-Khung-doc_50x1300.pdf', FRS, FRH, bg,
         ''.join(img(lg(wheel), 8, 30 + i * 125, 34) for i in range(11)))
    page(D + '06-Chan-tu_300x40.pdf', BW, BH, bg, img(lg(horiz), 60, 12.5, 180))
    for n, t in [('beer', 'CRAFT BEER'), ('soda', 'HARD SODA')]:
        page(D + f'07-Nep-ke-{n}_440x35.pdf', KW, KH, bg,
             img(lg(wheel), 12, 5, 25) + txt(t, 48, 7.4, 20.5, ink, lh=1) + img(lg(horiz), 262, 11.5, 166))


def A_():
    D = 'A-The-Helm/A-'
    sea = waves(SW, SH, [(SEA - 16, 20, 290, H, 70), (SEA + 18, 20, 290, A, 0)])
    page(D + '01-Hop-den_600x300.pdf', HW, HH, A,
         waves(HW, HH, [(262, 9, 120, H, 0)])
         + img(lg('4.Logomark_Beacon'), 48, 32, 212)
         + img(lg('4.Logotype_Vertical_Beacon'), 286, 62, 270)
         + rect(286, 152, 270, 1.6, B)
         + tag(286, 168, 270, 19, W))
    page(D + '02-Hong-trai_580x1840.pdf', SW, SH, B,
         img(lg('3.Logotype_Vertical_Anchor'), 45, 100, 490)
         + tag(45, 262, 490, 34.5, A)
         + img(lg('wheel_anchor'), -150, 500, 880) + sea
         + txt('STEER YOUR<br>OWN LIFE', 20, SEA + 104, 76, B, w=540, align='center', lh=1.06))
    page(D + '03-Hong-phai_580x1840.pdf', SW, SH, B,
         txt('STEER<br>YOUR<br>OWN<br>LIFE', 42, 100, 156, A, lh=.98)
         + img(lg('3.Logomark_Anchor'), 100, 800, 380) + sea
         + img(lg('4.Logotype_Vertical_Beacon'), 80, SEA + 95, 420)
         + tag(80, SEA + 232, 420, 29.5, W))
    page(D + '05-Kinh-duoi_460x150.pdf', GW, GH, None,
         waves(GW, GH, [(52, 9, 115, B, 57), (70, 9, 115, A, 0)])
         + img(lg('4.Logotype_Horizontal_Beacon'), 80, 100, 300))
    strips(D, A, B, 'wheel_beacon', '4.Logotype_Horizontal_Beacon')


def A2_():
    # 10/11/2026: theo so do thuc te. Hong 490 x 1770, hop den 550 x 270 (khung lot long ngang 490).
    # Bo "Steer your own life" o hai hong, giu logo + ten thuong hieu.
    D = 'A-The-Helm-v2/A2-'
    w, h, sea_y = 490, 1770, 1345
    sea = waves(w, h, [(sea_y - 16, 20, 290, H, 70), (sea_y + 18, 20, 290, A, 0)])
    page(D + '01-Hop-den_550x270.pdf', 550, 270, A,
         # 18/11: bo song xanh theo yeu cau, can giua noi dung theo chieu cao
         img(lg('4.Logomark_Beacon'), 50, 47.5, 175)
         + img(lg('4.Logotype_Vertical_Beacon'), 250, 73.5, 250)
         + rect(250, 155.5, 250, 1.4, B)
         + tag(250, 168.5, 250, 17.6, W))
    page(D + '02-Hong-trai_490x1770.pdf', w, h, B,
         img(lg('3.Logotype_Vertical_Anchor'), 30, 110, 430)
         + tag(30, 245, 430, 30.3, A)
         + img(lg('wheel_anchor'), -165, 545, 820) + sea
         + img(lg('4.Logomark_Beacon'), 125, sea_y + 95, 240))
    page(D + '03-Hong-phai_490x1770.pdf', w, h, B,
         img(lg('3.Logomark_Anchor'), 30, 200, 430)
         + img(lg('3.Logotype_Vertical_Anchor'), 40, 760, 410)
         + tag(40, 890, 410, 28.9, A)
         + img(lg('wheel_anchor'), -55, sea_y - 220, 600) + sea
         + img(lg('4.Logotype_Horizontal_Beacon'), 65, sea_y + 175, 360))


def tone(x, y, d):
    return img(lg('wheel_horizon'), x, y, d, z='opacity:.55;')


def B_():
    D = 'B-The-Crew/B-'
    bwave = waves(SW, SH, [(1735, 18, 290, H, 0)])
    page(D + '01-Hop-den_600x300.pdf', HW, HH, B,
         S('captain_honey', 84, 188, 200, -4) + S('monster', 517, 186, 200, 4)
         + img(lg('3.Logotype_Vertical_Anchor'), 182, 44, 236)
         + rect(182, 112, 236, 1.6, A)
         + tag(182, 124, 236, 16.6, A)
         + S('hop', 300, 208, 62, -10) + S('bee_barley', 232, 212, 72, 10) + S('bee_hops', 368, 212, 72, -10))
    page(D + '02-Hong-trai_580x1840.pdf', SW, SH, A,
         tone(-260, 560, 1100) + bwave + seal(205, 215, 330, -8) + S('bee_hops', 455, 190, 170, 12)
         + S('captain_monster', 290, 640, 510, -3)
         + pill('STEER YOUR OWN LIFE', 290, 930, 40, B, A, -3)
         + S('bottle_flying', 95, 1205, 120, -9) + S('bottle_hoppy', 225, 1195, 120, -3)
         + S('bottle_dark', 355, 1195, 120, 3) + S('bottle_plain', 485, 1205, 120, 9)
         + pill('CRAFT BEER', 290, 1448, 50, A, B, 2, ring=B)
         + S('glass_light', 105, 1625, 112, -8) + S('tray', 295, 1625, 215, 3) + S('hop', 480, 1615, 115, 10))
    page(D + '03-Hong-phai_580x1840.pdf', SW, SH, A,
         tone(-240, 120, 1100) + bwave + S('captain_honey', 225, 330, 390, -4) + seal(445, 160, 200, 10)
         + S('bee_barley', 465, 440, 165, -8)
         + pill('STEER YOUR OWN LIFE', 290, 640, 40, B, A, 3)
         + S('monster', 175, 860, 280, -4) + S('captain_horse', 400, 845, 290, 5)
         + S('p_peach_hard_soda', 100, 1200, 138, -7) + S('p_tropical_punch_hard_soda', 228, 1195, 134, -2)
         + S('p_mango_hard_soda', 352, 1195, 134, 2) + S('p_pink_guava_hard_soda', 480, 1200, 138, 7)
         + pill('HARD SODA', 290, 1425, 50, A, B, -2, ring=B)
         + S('boat', 135, 1600, 160, -5) + S('glass_dark', 300, 1610, 110, 4) + S('surf', 455, 1600, 125, 6))
    page(D + '05-Kinh-duoi_460x150.pdf', GW, GH, None,
         waves(GW, GH, [(96, 8, 115, B, 57)])
         + S('captain_honey', 92, 128, 150, -3) + S('monster', 368, 128, 150, 3) + S('hop', 230, 110, 60, -8))
    strips(D, B, A, 'wheel_anchor', '3.Logotype_Horizontal_Anchor')


if __name__ == '__main__':
    w = sys.argv[1] if len(sys.argv) > 1 else 'AB'
    if 'A' in w: A_()
    if 'B' in w: B_()
    if '2' in w: A2_()
