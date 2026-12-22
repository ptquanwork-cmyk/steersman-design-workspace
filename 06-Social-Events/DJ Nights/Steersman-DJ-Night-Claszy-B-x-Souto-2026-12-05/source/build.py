# DJ Night 05.12 - Claszy B x Souto. Layout follows the "Anotha Banga" flyer ref (client 01/12),
# recoloured to Steersman: flat Beacon yellow paper (exact hex) + Horizon ink + Canvas cream highlights.
# Logo top-centre (client rule). Knewave script title in an ink box, halftone DJ cutouts on a starburst,
# date/time ovals, tilted name tag + badge, wide Archivo venue line, ink address bar. No genre text (client).
# Grit lives on the artwork layer only (SVG filter) so the yellow stays #FED141.
# Run: py -3.12 prep.py (once, cutouts) then py -3.12 build.py   (needs Chrome)
import os, re, math, random, subprocess
import numpy as np
from PIL import Image, ImageOps, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE)
A = os.path.join(HERE, 'assets')
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
FONTS = 'file:///C:/Users/quanp/Downloads/CODEX WORKSPACE/Steerman/02-Posters/Dis poster/output/fonts/Banga/'
Y, INK, CREAM = '#FED141', '#003C71', '#F5E1A4'

# ---- weekly copy: change these ----
TITLE = 'DJ Night'
DATE_LABEL, DATE = 'SATURDAY', ('05.12', '2026')
TIME_LABEL, TIME = 'LIVE DJ SET', ('8PM -', 'LATE')
NAMES = 'CLASZY B X SOUTO'
BADGE = 'DJS'
VENUE = 'STEERSMAN BREWERY'
BAR = ['84 PHẠM VIẾT CHÁNH', 'BÌNH THẠNH WARD', 'HO CHI MINH CITY']
# ---- knobs ----
PERIOD = 5.0     # halftone dot pitch, output px (bigger = coarser riso)
TONE = 1.0       # >1 darker photos, <1 lighter (global; per-DJ tone in JOBS)
CONTRAST = 1.7   # >1 pushes photo areas to solid ink / solid cream
GRIT = 1.0       # worn-print specks on the artwork (0 = clean)


def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def halftone(key, w, h, fmt, tone):
    """Cutout -> 2-colour AM halftone (ink dots on cream) + ink outline, rendered at 2x."""
    im = Image.open(os.path.join(A, f'cut-{key}.png')).convert('RGBA')
    W, H = w * 2, h * 2
    im = im.resize((W, H), Image.LANCZOS)
    m = np.asarray(im.getchannel('A')) > 127
    g = np.asarray(ImageOps.grayscale(im.convert('RGB')).filter(ImageFilter.UnsharpMask(6, 80, 2)), float) / 255
    lo, hi = np.percentile(g[m], [3, 97]); g = np.clip((g - lo) / (hi - lo), 0, 1)
    d = np.clip(((1 - g) ** (1 / (TONE * tone)) - .5) * CONTRAST + .5, 0, 1)          # darkness 0..1
    yy, xx = np.mgrid[0:H, 0:W]; t = math.radians(45); f = 2 * math.pi / (PERIOD * 2)
    screen = .5 + .5 * np.cos((xx * math.cos(t) - yy * math.sin(t)) * f) * np.cos((xx * math.sin(t) + yy * math.cos(t)) * f)
    ink = d > screen
    edge = np.asarray(Image.fromarray(m).filter(ImageFilter.MaxFilter(9))) & ~m   # ~2px outline at 1x
    out = np.zeros((H, W, 4), np.uint8)
    out[..., :3] = np.where((ink | edge)[..., None], rgb(INK), rgb(CREAM))
    out[..., 3] = (m | edge) * 255
    name = f'_{fmt}_{key}.png'; Image.fromarray(out).save(os.path.join(A, name))
    return 'assets/' + name


def poly(pts): return ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)


def star(cx, cy, R, r, n, jitter=0, seed=1, rot=0):
    random.seed(seed); pts = []
    for i in range(n * 2):
        a = math.pi * i / n - math.pi / 2 + math.radians(rot)
        rad = R * (1 - jitter * random.random()) if i % 2 == 0 else r
        pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    return poly(pts)


def logo(size):
    s = open(os.path.join(A, 'logo.svg'), encoding='utf-8').read()
    s = re.sub(r'<\?xml.*?\?>', '', s)
    return s.replace('<svg ', f'<svg width={size} height={size} style="fill:{INK};display:block" ', 1)


def speaker(x, y, s, side):
    """Vinyl + tone-arm glyph with a rule running to the page edge (the ref's side icons)."""
    x2 = (-x if side == 'l' else 2000) / s
    return (f'<g transform="translate({x},{y}) scale({s})"><line x1="{-30 if side=="l" else 30}" y1="0" x2="{x2:.0f}" y2="0" stroke="{INK}" stroke-width="5"/>'
            f'<circle r="27" fill="{INK}"/><circle r="17" fill="none" stroke="{Y}" stroke-width="2.5"/><circle r="6" fill="{Y}"/>'
            f'<path d="M22,-32 L30,-24 L14,8" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></g>')


CSS = f'''<!doctype html><meta charset=utf-8><style>
@font-face{{font-family:Kn;src:url("{FONTS}Knewave-Regular.ttf")}}
@font-face{{font-family:Ar;src:url("{FONTS}Archivo[wdth,wght].ttf")}}
*{{margin:0;box-sizing:border-box}}
body{{background:{Y};color:{INK};font-family:Ar;font-weight:900;font-variation-settings:'wdth' 125;overflow:hidden;position:relative}}
.abs{{position:absolute}}
.cap{{text-box:trim-both cap alphabetic;line-height:1;white-space:nowrap}}
#art{{position:absolute;inset:0}}
.box{{position:absolute;background:{INK}}}
.script{{position:absolute;left:50%;top:50%;font-family:Kn;font-weight:400;font-variation-settings:normal;line-height:1;white-space:nowrap}}
.script span{{display:block}} .script .o{{position:absolute;inset:0;color:{INK}}} .script .f{{position:relative;color:{Y}}}
.oval{{position:absolute;background:{INK};color:{Y};border-radius:50%;display:flex;flex-direction:column;align-items:center;justify-content:center}}
.lab{{position:absolute;transform:translateX(-50%);letter-spacing:.06em}}
.tag{{position:absolute;background:{CREAM};display:flex;align-items:center;justify-content:center;border:4px solid {INK}}}
.bar{{position:absolute;background:{INK};color:{Y};display:flex;align-items:center;justify-content:center}}
.bar i{{font-style:normal;opacity:.9}}
</style>'''

def fit(sel, width):  # scale font so the element's rendered width == width
    return (f"for(const e of document.querySelectorAll('{sel}')){{e.style.fontSize='100px';"
            f"e.style.fontSize=(100*{width}/e.getBoundingClientRect().width)+'px'}};")


def page(W, H, fmt, p):
    m = p['m']; bx = p['box']; bu = p['burst']
    figs = ''
    for key, (x, y, h, tone) in p['figs']:    # first = back, last = front; tone <1 = lighter
        cw, ch = Image.open(os.path.join(A, f'cut-{key}.png')).size
        w = round(h * cw / ch)
        figs += f'<img class=abs src="{halftone(key, w, h, fmt, tone)}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">'
    ov = p['oval']; ow, oh, oy, ofs = ov
    ovals = ''
    for cx, lab, (l1, l2) in ((m + ow / 2, DATE_LABEL, DATE), (W - m - ow / 2, TIME_LABEL, TIME)):
        ovals += (f'<div class="lab cap" style="left:{cx}px;top:{oy - oh/2 - ofs*1.25}px;font-size:{ofs*.5}px">{lab}</div>'
                  f'<div class=oval style="left:{cx-ow/2}px;top:{oy-oh/2}px;width:{ow}px;height:{oh}px;gap:{ofs*.22}px">'
                  f'<div class=cap style="font-size:{ofs}px">{l1}</div><div class=cap style="font-size:{ofs}px">{l2}</div></div>')
    tx, ty, tw, th, tfs = p['tag']; bdx, bdy, bdr = p['badge']
    icons = ''.join(speaker(x, y, p['icon'], 'l' if x < W / 2 else 'r') for x, y in p['icons'])
    lx, ly, lsz = p['logo']; sr = p['star']
    body = f'''<div id=art>
<svg class=abs width={W} height={H} style="left:0;top:0">
 <polygon points="{star(*bu[:4], 12, .28, 4, bu[4])}" fill="{INK}"/>
 <polygon points="{star(lx - lsz*1.05, ly + lsz/2, sr, sr*.42, 8)}" fill="{INK}"/>
 <polygon points="{star(lx + lsz*1.05, ly + lsz/2, sr, sr*.42, 8)}" fill="{INK}"/>
 {icons}
</svg>
<div class=abs style="left:{lx - lsz/2}px;top:{ly}px">{logo(lsz)}</div>
{figs}
<div class=box style="left:{m}px;right:{m}px;top:{bx[0]}px;height:{bx[1]}px">
 <div class=script style="transform:translate(-50%,-50%) translate(0,{bx[3]}px) rotate(-5deg)">
  <span class=o style="-webkit-text-stroke:{bx[2]*.07:.1f}px {INK}">{TITLE}</span><span class=f>{TITLE}</span></div></div>
{ovals}
<div class=tag style="left:{tx - tw/2}px;top:{ty - th/2}px;width:{tw}px;height:{th}px;padding-left:{bdr*.9}px;transform:rotate(-4deg)"><div class="cap nm" style="font-size:{tfs}px">{NAMES}</div></div>
<svg class=abs width={bdr*2.4} height={bdr*2.4} style="left:{bdx - bdr*1.2}px;top:{bdy - bdr*1.2}px;overflow:visible">
 <polygon points="{star(bdr*1.2, bdr*1.2, bdr, bdr*.74, 14)}" fill="{CREAM}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>
 <text x="{bdr*1.2}" y="{bdr*1.2}" text-anchor=middle dominant-baseline=central font-family=Ar font-weight=900 font-size="{bdr*.5}"
  style="font-variation-settings:'wdth' 125" fill="{INK}" transform="rotate(-12 {bdr*1.2} {bdr*1.2})">{BADGE}</text></svg>
<div class="abs cap venue" style="left:50%;top:{p['venue']}px;transform:translateX(-50%)">{VENUE}</div>
<div class=bar style="left:{m}px;right:{m}px;top:{p['bar'][0]}px;height:{p['bar'][1]}px;padding:0 {p['bar'][2]*.9}px;font-size:{p['bar'][2]}px">
 <div class=bt style="display:flex;align-items:center;gap:.7em"><span class=cap>★</span>{'<i class=cap>|</i>'.join(f'<span class=cap>{s}</span>' for s in BAR)}<span class=cap>★</span></div></div>
</div>'''
    js = fit('.script', bx[2]) + fit('.venue', W - 2 * m) + fit('.nm', (tw - bdr * .9) * .86) + fit('.bt', W - 2 * m - p['bar'][2] * 1.8)
    return CSS + f'<body style="width:{W}px;height:{H}px">{body}<script>document.fonts.ready.then(()=>{{{js}}})</script>'


def noise(w, h, cell, blur, seed):
    random.seed(seed); np.random.seed(seed)
    n = Image.fromarray((np.random.rand(h // cell + 2, w // cell + 2) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    return np.asarray(n.filter(ImageFilter.GaussianBlur(blur)), float) / 255


def grit(im):
    """Worn riso print: knock paper-coloured specks out of the artwork, sprinkle a little ink dust on the
    paper. Paper pixels outside the dust stay exactly Y (brand rule)."""
    if not GRIT: return im
    a = np.asarray(im).copy(); h, w = a.shape[:2]
    paper = (np.abs(a.astype(int) - rgb(Y)).max(2) < 10)
    holes = (noise(w, h, 3, 1, 1) > 1 - .05 * GRIT) | ((noise(w, h, 60, 10, 2) > .66) & (noise(w, h, 2, .6, 3) > 1 - .12 * GRIT))
    dust = noise(w, h, 3, .8, 4) > 1 - .004 * GRIT
    a[holes & ~paper] = rgb(Y)
    a[dust & paper] = rgb(INK)
    return Image.fromarray(a)


JOBS = {
    'Post-1080x1080': (1080, 1080, dict(
        m=54, logo=(540, 24, 124), star=30,
        box=(166, 150, 860, 22),                       # top, height, script width, script y-offset
        burst=(540, 610, 350, 210, 0),                 # cx, cy, R, r, rotation deg
        figs=[('souto', (528, 362, 486, .75)), ('claszy', (168, 366, 530, .8))],   # key, (left, top, height, tone)
        oval=(196, 94, 600, 34),                       # w, h, centre y, font px
        icons=[(64, 452), (1016, 452), (64, 772), (1016, 772)], icon=.62,
        tag=(630, 852, 640, 64, 40), badge=(318, 866, 60),
        venue=916, bar=(974, 60, 22))),
    'Story-1080x1920': (1080, 1920, dict(
        m=54, logo=(540, 236, 172), star=40,
        box=(470, 214, 900, 30),
        burst=(560, 1050, 470, 290, 9),
        figs=[('souto', (540, 730, 560, .75)), ('claszy', (200, 760, 600, .8))],
        oval=(222, 112, 900, 42),
        icons=[(64, 1050), (1016, 1050), (64, 1330), (1016, 1330)], icon=.8,
        tag=(640, 1406, 700, 80, 48), badge=(318, 1426, 76),
        venue=1496, bar=(1566, 80, 28))),
}

if __name__ == '__main__':   # layers.py imports this file for the Canva export
    for name, (W, H, p) in JOBS.items():
        html = os.path.join(HERE, name + '.html')
        open(html, 'w', encoding='utf-8').write(page(W, H, name.split('-')[0].lower(), p))
        big = os.path.join(HERE, '_' + name + '@2x.png')
        subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files',
                        '--force-device-scale-factor=2', f'--window-size={W},{H}', '--virtual-time-budget=4000',
                        f'--screenshot={big}', 'file:///' + html.replace('\\', '/')], capture_output=True)
        im = Image.open(big).convert('RGB')
        assert im.size == (W * 2, H * 2), im.size
        im = grit(im).resize((W, H), Image.LANCZOS)
        im.save(os.path.join(OUT, f'Steersman-DJ-Night-05Dec-{name}.png'))
        im.save(os.path.join(OUT, f'Steersman-DJ-Night-05Dec-{name}.jpg'), quality=95, subsampling=0)
        os.remove(big)
        # brand rule: background must stay the exact hex - check a corner patch
        px = np.asarray(im)[H // 2 - 4:H // 2 + 4, 6:14].reshape(-1, 3)
        print('ok', name, 'bg sample', tuple(np.median(px, 0).astype(int)), 'want', rgb(Y))
