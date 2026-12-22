#!/usr/bin/env python
# Bo poster ON TAP: A3 + bleed 3mm, in 1:1 qua Chrome -> PDF -> PNG. Don vi mm.
# Chay: python build.py [slug ...]   (khong tham so = ca bo)
import subprocess, sys
from pathlib import Path
import fitz
from PIL import Image, ImageFont

R = Path(__file__).resolve().parent.parent
KIT = R.parent.parent / '05-Print-Packaging/Steersman-Fridge-Decal-2026-11-06/assets'
CH = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
W, H, BL = 297, 420, 3
CX = W / 2
ANCHOR, BEACON, HORIZON, CANVAS, WHITE, INK = '#051C2C', '#FED141', '#003C71', '#F5E1A4', '#FFFFFF', '#0B0B0B'

# Hinh dang tay cam voi: vai bo tron, thon xuong co
TOP, NECK, PW, NW = 14, 222, 196, 46
L, Rr = CX - PW / 2, CX + PW / 2
PADDLE = (f'M{L} {TOP + 40} Q{L} {TOP} {L + 40} {TOP} H{Rr - 40} Q{Rr} {TOP} {Rr} {TOP + 40} V168 '
          f'C{Rr} 196 {CX + NW / 2 + 2} 190 {CX + NW / 2} {NECK} H{CX - NW / 2} C{CX - NW / 2 - 2} 190 {L} 196 {L} 168 Z')

import json
SBG = json.loads((R / 'assets/soda_bg.json').read_text())
# ibu: brochure brand kit 06/10/2026 (13/25/45/20)
# abv: bia theo nhan chai moi nhat (Dark Horse 5.2% = anh chai that 26/11); soda theo lon moi nhat (26/11)
P = {
    '00-Steersman': dict(fill=HORIZON, ink=BEACON, art='captain_cheer', logo=True, style='CRAFT BEER & HARD SODA',
                         glass='glass_light', stream='#F4B73A'),
    '01-Flying-Bees': dict(fill=BEACON, ink=ANCHOR, art='captain_honey', name='FLYING BEES', style='HONEY ALE',
                           glass='glass_light', stream='#F4B73A', abv='4.9%', ibu='13',
                           notes=['Honey & light fruit', 'Gentle malt sweetness', 'Light, easy drinking']),
    '02-Dark-Horse': dict(fill='#F39A3D', ink=ANCHOR, art='captain_horse', name='DARK HORSE', style='BROWN ALE',
                          glass='glass_dark', stream='#6A3119', abv='5.2%', ibu='25',
                          notes=['Caramel malt', 'Toffee & coffee notes', 'Dry, medium body']),
    '03-Hoppy-Monster': dict(fill='#6CC24A', ink=ANCHOR, art='captain_monster', name='HOPPY MONSTER', style='SESSION IPA',
                             glass='glass_light', stream='#F4B73A', abv='6.0%', ibu='45',
                             notes=['Citrus & grapefruit', 'Tropical hop aroma', 'Clean, dry finish']),
    '04-Space-Pirate': dict(fill='#7A55B3', ink=BEACON, art='pirate', name='SPACE PIRATE', style='GALAXY HOPPED LAGER',
                            glass='glass_light', stream='#F4B73A', abv='4.2%', ibu='20',
                            notes=['Galaxy hops', 'Tropical & peach notes', 'Smooth, light-bodied']),
    '05-Mango': dict(soda='mango', glass='glass_light', stream='#F4C95D', abv='4.9%',
                     notes=['Fresh ripe mango', 'A hint of lime', 'Juicy & fizzy']),
    '06-Pink-Guava': dict(soda='guava', glass='glass_guava', stream='#F08FA6', abv='4.9%',
                          notes=['Fresh pink guava', 'Gentle sweetness', 'Light & well carbonated']),
    '07-Tropical-Punch': dict(soda='tropical', glass='glass_tropical', stream='#F4B9C4', abv='6.5%',
                              notes=['Lychee & tropical fruit', 'Subtle tartness', 'Refreshing & light']),
    '08-Peach': dict(soda='peach', glass='glass_peach', stream='#F5A06A', abv='5.0%',
                     notes=['Gentle peach sweetness', 'Light body', 'Well carbonated']),
    # Yuzu Lemon: san pham moi, chua co ABV/mo ta -> o ABV ghi NEW
    '09-Yuzu-Lemon': dict(yuzu=True, fill='#11756F', ink='#FFE9A6', glass='glass_light', stream='#F6E27A', abv='NEW',
                          notes=['Yuzu & lemon', 'Hard soda']),
}
for p in P.values():
    if 'soda' in p:
        p['fill'] = SBG[p['soda']]

RAIL = 226
FONT = KIT / 'fonts/BricolageGrotesque-ExtraBold.ttf'
FONT6 = KIT / 'fonts/BricolageGrotesque-SemiBold.ttf'
LOGO = R.parent.parent / '01-Elements/Package to understand Steerman/Steersman-Marketing-Brand-Kit-2026-10-06/09-Fonts-and-Logos/Logos'


def fit(t, maxw, maxs, ls=0, font=FONT):
    """Co chu (mm) lon nhat de chuoi t vua maxw."""
    f = ImageFont.truetype(str(font), 1000)
    w = f.getlength(t) / 1000 + ls * (len(t) - 1)
    return min(maxs, maxw / w)


def uri(p): return Path(p).as_uri()
def sticker(n): return R / 'assets' / f'{n}.png' if (R / 'assets' / f'{n}.png').exists() else KIT / 'stickers' / f'{n}.png'


def place(path, cx, cy_bottom, maxw, maxh):
    i = Image.open(path)
    s = min(maxw / i.width, maxh / i.height)
    w, h = i.width * s, i.height * s
    return f'<image href="{uri(path)}" x="{cx - w / 2}" y="{cy_bottom - h}" width="{w}" height="{h}"/>'


def text(t, x, y, size, col, anchor='middle', ls=0, weight=800):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{col}" text-anchor="{anchor}" '
            f'letter-spacing="{ls}" font-weight="{weight}">{t}</text>')


def diecut(d, fill, sw=1.5, halo=3.2):
    """Vien sticker cua brand: halo trang + net den."""
    return (f'<path d="{d}" fill="none" stroke="{WHITE}" stroke-width="{halo * 2 + sw}" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round"/>')


def faucet():
    y = RAIL + 20
    body = f'M{CX - 21} {y} H{CX + 21} V{y + 10} Q{CX + 21} {y + 14} {CX + 17} {y + 14} H{CX - 17} Q{CX - 21} {y + 14} {CX - 21} {y + 10} Z'
    spout = f'M{CX - 11} {y + 14} H{CX + 11} L{CX + 7.5} {y + 26} H{CX - 7.5} Z'
    return (diecut(spout, '#C9D1D6') + diecut(body, '#E4E9EC')
            + f'<rect x="{CX - 14}" y="{y + 3}" width="5" height="8" rx="2.5" fill="{WHITE}"/>'
            + f'<path d="M{CX + 3} {y + 16} L{CX + 2} {y + 24}" stroke="{WHITE}" stroke-width="2.4" stroke-linecap="round"/>')


def rail():
    y0, y1 = RAIL, RAIL + 20
    out = f'<rect x="-3" y="{y0}" width="{W + 6}" height="{y1 - y0}" fill="{BEACON}"/>'
    out += f'<path d="M-3 {y0}H{W + 3}M-3 {y1}H{W + 3}" stroke="{INK}" stroke-width="1.5"/>'
    for cx in (74, W - 74):
        out += text('STEER YOUR OWN LIFE', cx, y0 + 12.6, 7.4, ANCHOR, ls=.5)
    for cx in (16, W - 16):
        out += f'<image href="{uri(KIT / "logos/wheel_anchor.svg")}" x="{cx - 6.5}" y="{y0 + 3.5}" width="13" height="13"/>'
    return out


def collar():
    return (f'<rect x="{CX - 29}" y="{RAIL - 8}" width="58" height="11" rx="3" fill="{INK}" stroke="{WHITE}" stroke-width="2.2"/>'
            f'<path d="M{CX - 22} {RAIL - 2.5}H{CX + 22}" stroke="#55606A" stroke-width="1.4" stroke-linecap="round"/>')


def paddle(p):
    clip = f'<clipPath id="pd"><path d="{PADDLE}"/></clipPath>'
    inner = ''
    if 'soda' in p:
        # nhan dan moi: o giua label (219 x 222 pt), nen paddle = mau nen label nen khong lo mep
        s = .79
        f = R / 'assets' / f'soda_{p["soda"]}.png'
        inner = f'<image href="{uri(f)}" x="{CX - 219 * s / 2}" y="{TOP + 4}" width="{219 * s}" height="{222 * s}"/>'
    elif p.get('yuzu'):
        # dung theo bo cuc nhan dan moi: wordmark doc, art, ten 2 dong
        lg = LOGO / 'Logotype/Vertical Version/SVG/6.Logotype_Vertical_Canvas.svg'
        inner = f'<image href="{uri(lg)}" x="{CX - 46}" y="{TOP + 9}" width="92" height="32"/>'
        inner += place(R / 'assets/yuzu.png', CX, 167, 150, 104)
        inner += text('YUZU LEMON', CX, 181, 11.5, p['ink'])
        inner += text('HARD SODA', CX, 194, 11.5, p['ink'])
    else:
        inner = f'<image href="{uri(KIT / "logos/wheel_anchor.svg")}" x="{CX - 120}" y="-34" width="240" height="240" opacity=".07"/>'
        inner += place(sticker(p['art']), CX, 158, 172, 134)
        # dai ten cong nhu nhan chai that
        inner += f'<path d="M0 160 Q{CX} 138 {W} 160 V240 H0 Z" fill="{INK}"/>'
        inner += f'<path d="M0 160 Q{CX} 138 {W} 160" fill="none" stroke="{WHITE}" stroke-width="1.6"/>'
        if p.get('logo'):
            inner += f'<image href="{uri(KIT / "logos/4.Logotype_Horizontal_Beacon.svg")}" x="{CX - 72}" y="157" width="144" height="23.5"/>'
            inner += text(p['style'], CX, 193, 7.4, WHITE, ls=.6)
        else:
            ns = fit(p['name'], 164, 27)
            inner += text(p['name'], CX, 178, ns, p['fill'] if p['fill'] != '#7A55B3' else BEACON)
            inner += text(p['style'], CX, 193, 8, WHITE, ls=.7)
    return clip + diecut(PADDLE, p['fill']) + f'<g clip-path="url(#pd)">{inner}</g>' + f'<path d="{PADDLE}" fill="none" stroke="{INK}" stroke-width="1.5"/>'


def lower(p):
    g = sticker(p['glass'])
    i = Image.open(g)
    gh = 126
    gw = gh * i.width / i.height
    gx, gy = CX - gw / 2, 410 - gh
    stream = (f'<path d="M{CX - 4.5} 270 L{CX - 3.4} 300 H{CX + 3.4} L{CX + 4.5} 270 Z" fill="{p["stream"]}" stroke="{WHITE}" stroke-width="1.6"/>')
    glass = f'<image href="{uri(g)}" x="{gx}" y="{gy}" width="{gw}" height="{gh}"/>'
    left = text('ON', 58, 334, 41, BEACON) + text('TAP', 58, 370, 41, BEACON)
    rx = W - 58
    if 'abv' in p:
        # cot thong tin san pham
        big = p['abv']
        if 'ibu' in p:
            # bia: ABV | IBU canh nhau, cung co chu
            bs = min(fit(big, 40, 20), fit(p['ibu'], 30, 20))
            ax, ix = rx - 18, rx + 24
            right = text(big, ax, 318, bs, BEACON) + text(p['ibu'], ix, 318, bs, BEACON)
            right += text('ABV', ax, 327.5, 4.4, CANVAS, ls=.5, weight=600) + text('IBU', ix, 327.5, 4.4, CANVAS, ls=.5, weight=600)
            right += f'<path d="M{rx + 7} 303V329" stroke="{BEACON}" stroke-width=".8"/>'
        else:
            right = text(big, rx, 318, fit(big, 72, 25), BEACON)
            right += text('ALC. / VOL.' if big != 'NEW' else 'ON TAP NOW', rx, 327.5, 4.4, CANVAS, ls=.5, weight=600)
        right += f'<path d="M{rx - 16} 334H{rx + 16}" stroke="{BEACON}" stroke-width=".8"/>'
        ns = min(fit(n, 76, 5.2, font=FONT6) for n in p['notes'])
        for k, n in enumerate(p['notes']):
            right += text(n, rx, 344 + k * ns * 1.42, ns, CANVAS, weight=600)
        right += f'<image href="{uri(KIT / "logos/4.Logomark_Beacon.svg")}" x="{rx - 11}" y="371" width="22" height="22"/>'
        right += text('DRINK RESPONSIBLY', rx, 400, 3.6, CANVAS, ls=.35, weight=600)
    else:
        right = (f'<image href="{uri(KIT / "logos/4.Logomark_Beacon.svg")}" x="{rx - 31}" y="304" width="62" height="62"/>'
                 + text('DRINK RESPONSIBLY', rx, 381, 3.6, CANVAS, ls=.35, weight=600))
    return stream + glass + left + right


CSS = f'''@font-face{{font-family:BG;src:url({uri(KIT / "fonts/BricolageGrotesque-ExtraBold.ttf")});font-weight:800}}
@font-face{{font-family:BG;src:url({uri(KIT / "fonts/BricolageGrotesque-SemiBold.ttf")});font-weight:600}}
html,body{{margin:0;padding:0}}text{{font-family:BG}}'''


def render(slug, p):
    pw, ph = W + 2 * BL, H + 2 * BL
    wheel = f'<image href="{uri(KIT / "logos/wheel_horizon.svg")}" x="{CX - 215}" y="{-85}" width="430" height="430" opacity=".26"/>'
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{pw}mm" height="{ph}mm" viewBox="{-BL} {-BL} {pw} {ph}">'
           f'<rect x="{-BL}" y="{-BL}" width="{pw}" height="{ph}" fill="{ANCHOR}"/>{wheel}'
           f'{lower(p)}{faucet()}{rail()}{paddle(p)}{collar()}</svg>')
    html = (f'<!doctype html><meta charset=utf-8><style>{CSS}@page{{size:{pw}mm {ph}mm;margin:0}}'
            f'svg{{display:block}}</style>{svg}')
    f = R / 'build' / f'{slug}.html'
    f.write_text(html, encoding='utf8')
    pdf = R / 'PDF-in-A3' / f'Steersman-On-Tap-{slug}-A3-297x420mm.pdf'
    subprocess.run([CH, '--headless=new', '--disable-gpu', '--no-pdf-header-footer', '--allow-file-access-from-files',
                    f'--print-to-pdf={pdf}', f.as_uri()], capture_output=True, timeout=170)
    d = fitz.open(pdf)
    pt = 72 / 25.4
    r = d[0].rect
    assert len(d) == 1, (slug, len(d))
    assert abs(r.width / pt - pw) < 1 and abs(r.height / pt - ph) < 1, (slug, r.width / pt, r.height / pt)
    clip = fitz.Rect(BL * pt, BL * pt, (W + BL) * pt, (H + BL) * pt)
    pm = d[0].get_pixmap(dpi=216, clip=clip)
    png = R / 'PNG-gui-khach' / f'Steersman-On-Tap-{slug}.png'
    pm.save(png)
    d[0].set_cropbox(clip)
    d[0].set_mediabox(clip)
    d.saveIncr()
    d.close()
    f.unlink()
    print(slug, pm.width, pm.height)


if __name__ == '__main__':
    for k in sys.argv[1:] or P:
        render(k, P[k])
