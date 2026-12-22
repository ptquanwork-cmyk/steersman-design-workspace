# Split the DJ Night layout into Canva layers (client 02/12: "mọi element move được, text edit được").
# -> canva/assets/*.png  (title, logo, DJ halftones, vinyl glyph: uploaded once, reused on both pages)
#    canva/<Page>.json   (back-to-front list of shapes / images / texts in Canva px)
# Shapes (burst, stars, box, ovals, tag, badge, bar, icon rules) become native Canva shapes.
# Text becomes editable Canva text; the Canva API can't set a font, so fonts are picked in the editor after.
# Run: py -3.12 layers.py   (after build.py)
import json, os, re
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
import build as B

D = os.path.join(B.HERE, 'canva'); AS = os.path.join(D, 'assets'); os.makedirs(AS, exist_ok=True)
SOLO = """sel => { document.body.style.background = 'transparent';
  document.querySelectorAll('#art > *, #art svg > *').forEach(e => e.style.visibility = 'hidden');
  const t = document.querySelector(sel); t.style.visibility = 'visible';
  t.querySelectorAll('*').forEach(e => e.style.visibility = 'visible');
  document.querySelectorAll('.box').forEach(e => e.style.background = 'transparent'); }"""


def holes(a):
    """Same worn-print specks as build.grit, punched out of a layer's alpha."""
    h, w = a.shape[:2]
    m = (B.noise(w, h, 3, 1, 1) > 1 - .05 * B.GRIT) | ((B.noise(w, h, 60, 10, 2) > .62 + .04) & (B.noise(w, h, 2, .6, 3) > 1 - .12 * B.GRIT))
    a[..., 3][m] = 0
    return a


def solo(pg, url, sel, save=None):
    """Render one element alone at 2x; return its box in page px (and save it, specked, if asked)."""
    pg.goto(url); pg.wait_for_timeout(600); pg.evaluate(SOLO, sel)
    f = os.path.join(D, '_solo.png'); pg.screenshot(path=f, omit_background=True)
    a = np.asarray(Image.open(f).convert('RGBA')).copy(); os.remove(f)
    bb = Image.fromarray(a[..., 3]).getbbox()
    if save: Image.fromarray(holes(a)).crop(bb).save(os.path.join(AS, save))
    return [bb[0] / 2, bb[1] / 2, (bb[2] - bb[0]) / 2, (bb[3] - bb[1]) / 2]


def path_of(pts):
    """Polygon (page px) -> (left, top, w, h, svg path in its own box)."""
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    l, t = min(xs), min(ys); w, h = max(xs) - l, max(ys) - t
    return l, t, w, h, 'M' + ' L'.join(f'{x - l:.1f},{y - t:.1f}' for x, y in pts) + ' Z'


def pts(s): return [tuple(map(float, q.split(','))) for q in s.split()]


def shape(name, l, t, w, h, path, color=None, stroke=None, sw=0, rot=0):
    o = dict(kind='shape', name=name, left=round(l, 1), top=round(t, 1), width=round(w, 1), height=round(h, 1),
             path=path, vbw=round(w, 1), vbh=round(h, 1), rotation=rot)
    if color: o['color'] = color
    if stroke: o.update(stroke_color=stroke, stroke_weight=sw)
    return o


def rect(name, l, t, w, h, **k): return shape(name, l, t, w, h, f'M0,0 L{w:.1f},0 L{w:.1f},{h:.1f} L0,{h:.1f} Z', **k)


def ellipse(name, l, t, w, h, **k):
    return shape(name, l, t, w, h, f'M0,{h/2:.1f} A{w/2:.1f},{h/2:.1f} 0 1,0 {w:.1f},{h/2:.1f} A{w/2:.1f},{h/2:.1f} 0 1,0 0,{h/2:.1f} Z', **k)


def text(name, s, cx, cy, size, color, rot=0, fit=None, bold=True):
    """cx, cy = where the text's centre must land; fit = target width (scale font to it) else keep size."""
    return dict(kind='text', name=name, text=s, cx=round(cx, 1), cy=round(cy, 1), size=round(size), color=color,
                rotation=rot, fit=fit and round(fit), bold=bold)


VINYL_BOX = (-27, -34.5, 59.5, 61.5)   # glyph extent in speaker() local units (circle r27 + tone arm)


def spec(W, H, p, title_box, logo_box):
    m = p['m']; bx = p['box']; bu = p['burst']; lx, ly, lsz = p['logo']; sr = p['star']
    L = [shape('burst', *path_of(pts(B.star(*bu[:4], 12, .28, 4, bu[4])))[:5], color=B.INK)]
    for i, sx in enumerate((lx - lsz * 1.05, lx + lsz * 1.05)):
        L.append(shape(f'star{i+1}', *path_of(pts(B.star(sx, ly + lsz / 2, sr, sr * .42, 8))), color=B.INK))
    s = p['icon']
    for i, (x, y) in enumerate(p['icons']):
        l, r = (0, x - 30 * s) if x < W / 2 else (x + 30 * s, W)
        L.append(rect(f'icon-rule{i+1}', l, y - 2.5 * s, r - l, 5 * s, color=B.INK))
        vx, vy, vw, vh = VINYL_BOX
        L.append(dict(kind='image', name=f'icon{i+1}', asset='vinyl', left=x + vx * s, top=y + vy * s, width=vw * s, height=vh * s))
    L.append(dict(kind='image', name='logo', asset='logo', left=logo_box[0], top=logo_box[1], width=logo_box[2], height=logo_box[3]))
    for key, (x, y, h, _) in p['figs']:
        cw, ch = Image.open(os.path.join(B.A, f'cut-{key}.png')).size
        L.append(dict(kind='image', name=key, asset=key, left=x, top=y, width=round(h * cw / ch, 1), height=h))
    L.append(rect('title-box', m, bx[0], W - 2 * m, bx[1], color=B.INK))
    L.append(dict(kind='image', name='title', asset='title', left=title_box[0], top=title_box[1], width=title_box[2], height=title_box[3]))
    ow, oh, oy, ofs = p['oval']
    for i, (cx, lab, (l1, l2)) in enumerate(((m + ow / 2, B.DATE_LABEL, B.DATE), (W - m - ow / 2, B.TIME_LABEL, B.TIME))):
        L.append(ellipse(f'oval{i+1}', cx - ow / 2, oy - oh / 2, ow, oh, color=B.INK))
        L.append(text(f'oval{i+1}-label', lab, cx, oy - oh / 2 - ofs * 1.25 + ofs * .18, ofs * .5, B.INK))
        L.append(text(f'oval{i+1}-text', f'{l1}\n{l2}', cx, oy, ofs, B.Y))
    tx, ty, tw, th, tfs = p['tag']; bdx, bdy, bdr = p['badge']
    L.append(rect('tag', tx - tw / 2, ty - th / 2, tw, th, color=B.CREAM, stroke=B.INK, sw=4, rot=-4))
    pad = bdr * .9   # names sit right of the badge
    L.append(text('names', B.NAMES, tx + pad / 2, ty + pad / 2 * -.07, tfs, B.INK, rot=-4, fit=(tw - pad) * .86))
    L.append(shape('badge', *path_of(pts(B.star(bdx, bdy, bdr, bdr * .74, 14))), color=B.CREAM, stroke=B.INK, sw=4))
    L.append(text('badge-text', B.BADGE, bdx, bdy, bdr * .5, B.INK, rot=-12))
    L.append(text('venue', B.VENUE, W / 2, p['venue'] + 22, 60, B.INK, fit=W - 2 * m))
    by, bh, bfs = p['bar']
    L.append(rect('bar', m, by, W - 2 * m, bh, color=B.INK))
    L.append(text('bar-text', '★  ' + '  |  '.join(B.BAR) + '  ★', W / 2, by + bh / 2, bfs, B.Y, fit=W - 2 * m - bfs * 1.8))
    return L


with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', args=['--allow-file-access-from-files'])
    for name, (W, H, p) in B.JOBS.items():
        url = 'file:///' + os.path.join(B.HERE, name + '.html').replace('\\', '/')
        pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=2)
        big = name.startswith('Story')                     # story = larger, so its PNGs are the uploads
        tb = solo(pg, url, '.script', 'title.png' if big else None)
        lb = solo(pg, url, '#art > div.abs', 'logo.png' if big else None)
        json.dump({'width': W, 'height': H, 'bg': B.Y, 'layers': spec(W, H, p, tb, lb)},
                  open(os.path.join(D, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('ok', name)
    # DJ halftones (story scale) + vinyl glyph
    for k in ('claszy', 'souto'):
        Image.fromarray(holes(np.asarray(Image.open(os.path.join(B.A, f'_story_{k}.png')).convert('RGBA')).copy())).save(os.path.join(AS, f'{k}.png'))
    vx, vy, vw, vh = VINYL_BOX
    g = re.sub(r'<line[^>]*/>', '', B.speaker(0, 0, 1, 'l')).replace('translate(0,0) scale(1)', '')
    pg = b.new_page(viewport={'width': 600, 'height': 620}, device_scale_factor=1)
    pg.set_content(f'<body style="margin:0;background:transparent"><svg width=600 height=620 viewBox="{vx} {vy} {vw} {vh}">{g}</svg>')
    pg.screenshot(path=os.path.join(AS, 'vinyl.png'), omit_background=True)
    b.close()
for f in sorted(os.listdir(AS)): print(f, Image.open(os.path.join(AS, f)).size)
