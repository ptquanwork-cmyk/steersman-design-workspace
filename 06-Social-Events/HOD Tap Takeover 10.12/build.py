# HOD x Steersman Tap Take-over - Design 1 TEASER (HOD not revealed: Steersman logo only, mystery can + "?").
# Refs: Oslow "Bar Take-over" (date | logo | time row, big grotesk headline over a cup-shaped blob) +
# Suelo x Pablo (xerox-stamp object illustrations in cream on flat blue).
# Flat Horizon #003C71 bg (exact brand hex), Canvas cream ink, Beacon accent. Bricolage (head) + Commissioner.
# Run: py -3.12 prep.py (once) then py -3.12 build.py  ->  output/*.png + layers/<fmt>.json (for Canva)
import json, os
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

H = Path(__file__).parent
OUT, LAY = H / 'output', H / 'layers'
F = (H.parent / '../02-Posters/Dis poster/output/fonts').as_uri()
BG, CREAM, BEACON = '#003C71', '#F5E1A4', '#FED141'

# ---- copy (brief) ----
DATE, TIME = '10TH<br>DECEMBER', '6PM -<br>LATE'
ADDR = '84 Pham Viet Chanh, Binh Thanh District'
SUB = 'SPECIAL BREWERY'
Q = '?'

# ---- layouts: text = (anchor l|c|r, x, top, font px | 'fit:<width>'); img = (anchor, x, top, height) ----
FMT = {
    'post-1x1': (1080, 1080, dict(
        logo=('c', 540, 58, 270), date=('l', 60, 64, 40), time=('r', 1020, 64, 40), addr=('c', 540, 148, 19),
        blob=('c', 540, 196, 800), head=('c', 540, 262, 'fit:960'), sub=('c', 540, 628, 28), q=('c', 540, 668, 270),
        tap=('l', 46, 600, 470), glass=('r', 1034, 668, 400), one_line=False)),
    'story-9x16': (1080, 1920, dict(
        logo=('c', 540, 200, 330), date=('l', 60, 206, 48), time=('r', 1020, 206, 48), addr=('c', 540, 306, 23),
        blob=('c', 540, 400, 1150), head=('c', 540, 520, 'fit:960'), sub=('c', 540, 918, 34), q=('c', 540, 968, 400),
        tap=('l', 40, 1150, 640), glass=('r', 1040, 1250, 540), one_line=False)),
    'fb-event-cover': (1920, 1005, dict(
        logo=('c', 960, 50, 320), date=('l', 80, 56, 54), time=('r', 1840, 56, 54), addr=('c', 960, 146, 22),
        blob=('c', 960, 190, 800), head=('c', 960, 318, 'fit:1220'), sub=('c', 960, 540, 36), q=('c', 960, 596, 300),
        tap=('l', 70, 380, 640), glass=('r', 1850, 440, 580), one_line=True)),
    'fb-page-cover': (1640, 624, dict(
        logo=('c', 820, 28, 240), date=('l', 290, 34, 44), time=('r', 1350, 34, 44), addr=('c', 820, 104, 21),
        blob=('c', 820, 110, 520), head=('c', 820, 166, 'fit:1000'), sub=('c', 820, 330, 26), q=('c', 820, 366, 200),
        tap=('l', 70, 150, 480), glass=('r', 1570, 200, 420), one_line=True)),
}

TEXT = {  # id: (html, family, weight, color, letter-spacing em, line-height)
    'date': (DATE, 'BG', 700, CREAM, .01, 1.0),
    'time': (TIME, 'BG', 700, CREAM, .01, 1.0),
    'addr': (ADDR, 'CM', 500, CREAM, .06, 1.2),
    'sub': (SUB, 'CM', 700, BEACON, .28, 1.0),
    'q': (Q, 'BG', 800, BEACON, 0, 1.0),
}
IMG = {'blob': 'assets/el-blob.png', 'tap': 'assets/el-tap.png', 'glass': 'assets/el-glass.png', 'logo': 'assets/logo-cream.svg'}
ORDER = ['blob', 'tap', 'glass', 'logo', 'date', 'time', 'addr', 'head', 'sub', 'q']   # back -> front


def css_x(anchor, x):
    return {'l': f'left:{x}px', 'c': f'left:{x}px;transform:translateX(-50%)', 'r': f'right:calc(100% - {x}px)'}[anchor]


def page(W, Hh, p):
    els = ''
    for k in ORDER:
        if k in IMG:
            a, x, top, h = p[k]
            src = (H / IMG[k]).as_uri()
            if k == 'logo':  # width given for the logo
                els += f'<img id=logo class=el src="{src}" style="position:absolute;{css_x(a, x)};top:{top}px;width:{h}px">'
            else:
                els += f'<img id={k} class=el src="{src}" style="position:absolute;{css_x(a, x)};top:{top}px;height:{h}px">'
        elif k == 'head':
            a, x, top, fs = p['head']
            txt = 'TAP TAKE-OVER' if p['one_line'] else 'TAP<br>TAKE-OVER'
            els += (f'<div id=head class="el txt" data-fit="{fs[4:]}" style="position:absolute;{css_x(a, x)};top:{top}px;'
                    f'font-family:BG;font-weight:800;color:{CREAM};line-height:.9;letter-spacing:-.01em;text-align:center">{txt}</div>')
        else:
            html, fam, wt, col, ls, lh = TEXT[k]; a, x, top, fs = p[k]
            al = {'l': 'left', 'c': 'center', 'r': 'right'}[a]
            els += (f'<div id={k} class="el txt" style="position:absolute;{css_x(a, x)};top:{top}px;font-family:{fam};font-weight:{wt};'
                    f'font-size:{fs}px;color:{col};letter-spacing:{ls}em;line-height:{lh};text-align:{al}">{html}</div>')
    return f'''<!doctype html><meta charset=utf-8><style>
@font-face{{font-family:BG;font-weight:700;src:url("{F}/Bricolage/Bricolage/ttf/BricolageGrotesque-Bold.ttf")}}
@font-face{{font-family:BG;font-weight:800;src:url("{F}/Bricolage/Bricolage/ttf/BricolageGrotesque-ExtraBold.ttf")}}
@font-face{{font-family:CM;font-weight:500;src:url("{F}/Commissioner/Commissioner.012/fonts/static/ttfs/Commissioner-Medium.ttf")}}
@font-face{{font-family:CM;font-weight:700;src:url("{F}/Commissioner/Commissioner.012/fonts/static/ttfs/Commissioner-Bold.ttf")}}
*{{margin:0}} body{{width:{W}px;height:{Hh}px;background:{BG};overflow:hidden;position:relative}}
.txt{{white-space:nowrap;text-box:trim-both cap alphabetic}}
</style><body>{els}<script>
document.fonts.ready.then(()=>{{for(const e of document.querySelectorAll('[data-fit]')){{
 e.style.fontSize='100px'; const w=Math.max(...[...e.getClientRects()].map(r=>r.width)); e.style.fontSize=(100*e.dataset.fit/w)+'px';}}
 document.body.dataset.ready=1;}});
</script>'''


INFO = """() => [...document.querySelectorAll('.el')].map(e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e);
  return {id: e.id, txt: e.classList.contains('txt'), text: e.innerText, box: [r.left, r.top, r.width, r.height],
          size: parseFloat(s.fontSize), weight: s.fontWeight, family: s.fontFamily, color: s.color, align: s.textAlign,
          ls: s.letterSpacing, lh: s.lineHeight}; })"""

if __name__ == '__main__':
    OUT.mkdir(exist_ok=True); LAY.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome', args=['--allow-file-access-from-files'])
        for name, (W, Hh, p) in FMT.items():
            f = H / f'_{name}.html'; f.write_text(page(W, Hh, p), 'utf-8')
            pg = b.new_page(viewport={'width': W, 'height': Hh}, device_scale_factor=2)
            pg.goto(f.as_uri()); pg.wait_for_selector('body[data-ready]')
            png = OUT / f'HOD-x-Steersman-Teaser-{name}.png'
            pg.screenshot(path=png)
            im = Image.open(png).convert('RGB').resize((W, Hh), Image.LANCZOS); im.save(png)
            assert im.getpixel((W - 3, Hh // 2)) == (0, 60, 113) or name.startswith('fb'), im.getpixel((W - 3, Hh // 2))
            info = pg.evaluate(INFO)
            (LAY / f'{name}.json').write_text(json.dumps({'w': W, 'h': Hh, 'els': info}, ensure_ascii=False, indent=1), 'utf-8')
            print('ok', name, im.size, 'bg', im.getpixel((3, 3)))
        b.close()
