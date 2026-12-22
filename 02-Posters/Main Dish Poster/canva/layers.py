# Long Menu option 11 -> Canva layer spec (every element its own layer, all text live).
# py -3.12 canva/layers.py  ->  canva/spec.json (rem units, paint order) + canva/assets/*.png (uploads)
# Canva page = 2268 x 4535 px (= 600 x 1200 mm at Canva's 96 px/in), so 1 rem = 3.78 px.
import json, math
from pathlib import Path
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
AS = HERE / "assets"; AS.mkdir(exist_ok=True)

JS = r"""() => {
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const rot = el => { const m = getComputedStyle(el).transform; if (!m || m === 'none') return 0;
  const v = m.match(/matrix\(([^)]+)\)/)[1].split(',').map(Number); return Math.atan2(v[1], v[0]) * 180 / Math.PI; };
const ctr = el => { const b = el.getBoundingClientRect(); return [b.left + b.width / 2, b.top + b.height / 2]; };
const box = (el, r) => { const [cx, cy] = ctr(el); return {cx, cy, w: el.offsetWidth, h: el.offsetHeight, rot: r ?? rot(el)}; };
const fs = el => parseFloat(getComputedStyle(el).fontSize), ls = el => (parseFloat(getComputedStyle(el).letterSpacing) || 0) / fs(el);
const txt = (el, s, font, r, extra = {}) => ({kind: 'text', text: s, font, size: fs(el), ls: +ls(el).toFixed(3),
  color: getComputedStyle(el).color, ...box(el, r), ...extra});
const L = [];
// 1. ribbons: band outline + per-word glyph runs + bullet dots
for (const i of [0, 1]) {
  const p = $('#r' + i), n = p.getTotalLength(), up = [], dn = [];
  for (let s = 0; s <= n; s += 2) {
    const a = p.getPointAtLength(Math.max(0, s - 1)), b = p.getPointAtLength(Math.min(n, s + 1)), c = p.getPointAtLength(s);
    const dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy), nx = -dy / d, ny = dx / d;
    up.push([c.x + nx * 19, c.y + ny * 19]); dn.push([c.x - nx * 19, c.y - ny * 19]);
  }
  L.push({kind: 'poly', name: 'ribbon' + (i + 1), pts: up.concat(dn.reverse()), color: '#FED141'});
  const t = p.parentNode.querySelectorAll('text')[i], N = t.getNumberOfChars(), raw = t.textContent;
  const ch = [];
  for (let k = 0; k < N; k++) {
    let s, e, r; try { s = t.getStartPositionOfChar(k); e = t.getEndPositionOfChar(k); r = t.getRotationOfChar(k); } catch (_) { continue; }
    const ext = t.getExtentOfChar(k);
    ch.push({k, c: raw[k], sx: s.x, sy: s.y, ex: e.x, ey: e.y, r, ew: ext.width});
  }
  L.push({kind: 'glyphs', ribbon: i, size: 22, ls: 1 / 22, chars: ch, len: n});
}
L.push({kind: 'image', name: 'logo', asset: 'logo', ...box($('.logo'))});
const k1 = $('.k1'), ka = $('.k2a'), kb = $('.k2b'), s1 = $('.s1'), s2 = $('.s2');
L.push(txt(k1, "CAPTAIN'S FRIED", 'bronco'));
const span2 = (a, b) => { const A = a.getBoundingClientRect(), B = b.getBoundingClientRect();
  return {cx: (A.left + B.right) / 2, cy: (A.top + A.bottom) / 2, w: B.right - A.left, h: A.height, rot: 0}; };
L.push({...txt(ka, 'CHICKEN BITES', 'bronco'), ...span2(ka, kb)});
const pk = $('.pick'), [i1, i2] = pk.querySelectorAll('i');
for (const [j, el] of [[1, i1], [2, i2]]) L.push({kind: 'rect', name: 'pick-line' + j, ...box(el, 0), color: '#F5E1A4'});
{ const r = document.createRange(); r.selectNodeContents(pk); const nodes = [...pk.childNodes].filter(n => n.nodeType === 3 && n.textContent.trim());
  r.selectNode(nodes[0]); const b = r.getBoundingClientRect();
  L.push({...txt(pk, 'PICK YOUR FLAVOR', 'bronco'), cx: b.left + b.width / 2, cy: b.top + b.height / 2, w: b.width, h: b.height, rot: 0}); }
L.push({...txt(s1, 'SAUSAGE PLATTER', 'bronco'), ...span2(s1, s2)});
// z-index 3, DOM order
const burst = (el, name, color, lines) => {
  L.push({kind: 'star', name, ...box(el), color: el.querySelector('polygon').getAttribute('fill'),
          pts: el.querySelector('polygon').getAttribute('points')});
  for (const [sel, s] of lines) { const e = el.querySelector(sel); L.push(txt(e, s, 'bronco', rot(el), {lines: s.split('\n').length,
    lh: parseFloat(getComputedStyle(e).lineHeight) / fs(e)})); }
};
burst($('.kb'), 'burst-4-flavors', null, [['b', '4'], ['span', 'FLAVORS!']]);
$$('.flavors li').forEach((li, j) => {
  const r = rot(li), [b, s] = li.children;
  L.push({kind: 'pill', name: 'flavor-pill' + (j + 1), ...box(li), radius: 12, color: '#FED141'});
  L.push(txt(b, b.textContent, 'bronco', r)); L.push(txt(s, s.textContent, 'comm400', r));
});
$$('.kinds li').forEach((li, j) => {
  const r = rot(li), img = li.querySelector('img'), b = li.querySelector('b'), s = li.querySelector('span');
  L.push({kind: 'pill', name: 'kind-pill' + (j + 1), ...box(li), radius: 40, color: '#FED141'});
  L.push({kind: 'image', name: 'kind-photo' + (j + 1), asset: img.getAttribute('src').split('/').pop().replace('.jpg', '-ring'), ...box(img, r), ring: 2.4});
  L.push(txt(b, b.textContent, 'bronco', r)); L.push(txt(s, s.textContent, 'comm600', r));
});
$$('.spark').forEach((el, j) => { const b = el.getBoundingClientRect();
  L.push({kind: 'spark', name: 'sparkle' + (j + 1), cx: b.left + b.width / 2, cy: b.top + b.height / 2, w: b.width, h: b.height, rot: 0,
          color: el.querySelector('path').getAttribute('fill'), d: el.querySelector('path').getAttribute('d')}); });
const fx = $$('.fx').map(el => ({el, z: +el.style.zIndex}));
for (const z of [3, 5]) for (const {el} of fx.filter(f => f.z === z))
  L.push({kind: 'image', name: el.getAttribute('src').split('/').pop().replace('.png', ''), asset: el.getAttribute('src').split('/').pop().replace('.png', ''), ...box(el)});
burst($('.sb'), 'burst-share', null, [['b', 'SHARE\nWITH THE\nCREW!']]);
return L;
}"""


def rgb(s):
    v = [int(x) for x in s[s.index('(') + 1:s.index(')')].split(',')[:3]]
    return '#%02X%02X%02X' % tuple(v)


def ring(src, out, d=46, ring=2.4, px=520):
    """object-fit:cover circle photo with the 2.4 rem anchor ring (box-shadow), as a transparent PNG."""
    im = Image.open(src).convert('RGB'); s = min(im.size)
    T = d + 2 * ring; k = px / T; ip = round(d * k)
    im = im.crop(((im.width - s) // 2, (im.height - s) // 2, (im.width + s) // 2, (im.height + s) // 2)).resize((ip, ip), Image.LANCZOS)
    big = Image.new('RGBA', (px * 4, px * 4), (0, 0, 0, 0))
    ImageDraw.Draw(big).ellipse((0, 0, px * 4 - 1, px * 4 - 1), fill=(5, 28, 44, 255))
    o = Image.new('RGBA', (px, px)); o.alpha_composite(big.resize((px, px), Image.LANCZOS))
    m = Image.new('L', (ip * 4, ip * 4), 0); ImageDraw.Draw(m).ellipse((0, 0, ip * 4 - 1, ip * 4 - 1), fill=255)
    off = (px - ip) // 2; o.paste(im, (off, off), m.resize((ip, ip), Image.LANCZOS))
    o.save(out)


if __name__ == '__main__':
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome')
        pg = b.new_page(viewport={'width': 600, 'height': 1200})
        pg.goto((ROOT / 'layouts.html').as_uri() + '?v=11&px=600', wait_until='networkidle'); pg.evaluate('document.fonts.ready')
        L = pg.evaluate(JS)
        # logo SVG -> PNG at ~300 dpi of its printed width (150 mm)
        lg = next(l for l in L if l['kind'] == 'image' and l['name'] == 'logo')
        pg2 = b.new_page(viewport={'width': 1800, 'height': 1800})
        pg2.goto((ROOT / 'assets/logo/logotype-beacon.svg').as_uri())
        svg = pg2.query_selector('svg'); bb = svg.bounding_box()
        pg2.set_viewport_size({'width': 1800, 'height': round(1800 * bb['height'] / bb['width'])})
        pg2.evaluate("() => { const s = document.querySelector('svg'); s.setAttribute('width', '1800'); s.removeAttribute('height'); }")
        pg2.query_selector('svg').screenshot(path=str(AS / 'logo.png'), omit_background=True)
        lp = Image.open(AS / 'logo.png'); lp.crop(lp.getchannel('A').getbbox()).save(AS / 'logo.png')  # svg sits mid-viewport
        b.close()
    for l in L:
        if l.get('color', '').startswith('rgb'): l['color'] = rgb(l['color'])
    for n in ('traditional', 'spiced', 'smoked'): ring(ROOT / f'assets/{n}.jpg', AS / f'{n}-ring.png')
    json.dump({'page': [2268, 4535], 'rem': 2268 / 600, 'bg': '#051C2C', 'layers': L},
              open(HERE / 'spec.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    for l in L:
        if l['kind'] == 'glyphs':
            vis = [c for c in l['chars']]
            print('ribbon', l['ribbon'], 'chars', len(vis), 'pathlen', round(l['len']), ''.join(c['c'] for c in vis)[:200])
            print('   first', vis[0], '\n   last', vis[-1])
        else:
            print(l['kind'], l.get('name', l.get('text')), {k: round(v, 1) for k, v in l.items() if k in ('cx', 'cy', 'w', 'h', 'rot', 'size')})
    print(Image.open(AS / 'logo.png').size)
