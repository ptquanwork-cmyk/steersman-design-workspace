# ponytail: throwaway - Canva edit-design ops for Long Menu option 11 from canva/spec.json (layers.py).
# py -3.12 canva/gen.py ins <page_id> [from] [to]   -> insert ops (paint order); slice by layer index for batching
# py -3.12 canva/gen.py fmt '<json [text locators in z-order]>'   -> format_text ops (size, colour, align, lh)
# py -3.12 canva/gen.py pos '<json design_content page>'           -> position_element ops so each text box sits
#                                                                     on its HTML line box (after fonts are set)
import json, math, sys
from pathlib import Path
from PIL import Image
from fontTools.ttLib import TTFont

H = Path(__file__).resolve().parent
spec = json.loads((H / 'spec.json').read_text('utf-8'))
MEDIA = json.loads((H / 'media.json').read_text('utf-8'))
S = spec['rem']; r1 = lambda v: round(v, 1)
FILES = {'logo': H / 'assets/logo.png', **{k: H / f'assets/{k}.png' for k in ('traditional-ring', 'spiced-ring', 'smoked-ring')},
         'karaage-tvc': H.parent / 'assets/karaage-tvc.png', 'platter-tvc': H.parent / 'assets/platter-tvc.png',
         **{k: H.parent / f'assets/ai/{k}.png' for k in ('fx-lp0', 'fx-bf0', 'fx-drop0', 'fx-drop1', 'fx-sausage', 'fx-slices', 'fx-pickle0')}}
ALT = {'logo': 'Steersman Brewery logo', 'karaage-tvc': 'Chicken bites tray', 'platter-tvc': 'Sausage platter tray',
       'traditional-ring': 'Traditional sausage', 'spiced-ring': 'Spiced sausage', 'smoked-ring': 'Smoked sausage'}
BASE = 0.3345   # Bronco: in Chrome the baseline sits 0.3345 em below the line-box centre (hhea 869/-200, any line-height)

# Commissioner bullet glyph (ribbons use it between phrases; Bronco has none) -> drawn as a dot shape
_c = TTFont(H.parent / 'assets/fonts/Commissioner-Regular.ttf'); _g = _c['glyf'][_c.getBestCmap()[0x2022]]
BUL = dict(d=(_g.xMax - _g.xMin) / 2000, cy=(_g.yMin + _g.yMax) / 2 / 2000)


def items():
    """Flatten spec into paint-ordered items; ribbon glyph runs become word texts + bullet dots."""
    out = []
    for l in spec['layers']:
        if l['kind'] != 'glyphs': out.append(l); continue
        ch = [c for c in l['chars'] if not (c['sx'] == 0 and c['sy'] == 0 and c['ex'] == 0)]
        words, cur = [], []
        for c in ch + [{'c': ' '}]:
            if c['c'] in ' •':
                if cur: words.append(cur); cur = []
                if c['c'] == '•': words.append([c])
            else: cur.append(c)
        sz = l['size']
        for w in words:
            a, b = w[0], w[-1]; dx, dy = b['ex'] - a['sx'], b['ey'] - a['sy']; d = math.hypot(dx, dy)
            ux, uy = dy / d, -dx / d          # 'up' normal of the baseline chord
            mx, my = (a['sx'] + b['ex']) / 2, (a['sy'] + b['ey']) / 2
            rot = math.degrees(math.atan2(dy, dx))
            if w[0]['c'] == '•':
                k = BUL['cy'] * sz
                out.append({'kind': 'dot', 'name': 'ribbon-dot', 'cx': mx + ux * k, 'cy': my + uy * k, 'w': BUL['d'] * sz, 'color': '#051C2C'})
            else:
                out.append({'kind': 'text', 'text': ''.join(c['c'] for c in w), 'font': 'bronco', 'size': sz, 'ls': round(l['ls'], 3),
                            'color': '#051C2C', 'cx': mx + ux * BASE * sz, 'cy': my + uy * BASE * sz, 'w': d, 'rot': rot, 'ribbon': True})
    return out


def rrect(w, h, r):
    r = min(r, h / 2, w / 2)
    return (f'M{r:.1f},0 L{w - r:.1f},0 A{r:.1f},{r:.1f} 0 0 1 {w:.1f},{r:.1f} L{w:.1f},{h - r:.1f} A{r:.1f},{r:.1f} 0 0 1 {w - r:.1f},{h:.1f} '
            f'L{r:.1f},{h:.1f} A{r:.1f},{r:.1f} 0 0 1 0,{h - r:.1f} L0,{r:.1f} A{r:.1f},{r:.1f} 0 0 1 {r:.1f},0 Z')


def shape(pid, cx, cy, w, h, path, vbw, vbh, color, rot=0):
    return {'type': 'insert_shape', 'page_id': pid, 'left': r1(cx - w / 2), 'top': r1(cy - h / 2), 'width': r1(w), 'height': r1(h),
            'path': path, 'view_box_width': r1(vbw), 'view_box_height': r1(vbh), 'color': color, 'rotation': round(rot, 2)}


def ins(pid, it):
    k = it['kind']; cx, cy = it.get('cx', 0) * S, it.get('cy', 0) * S; rot = it.get('rot', 0)
    if k == 'poly':
        P = [(x * S, y * S) for x, y in it['pts'][::2]]
        x0, y0 = min(p[0] for p in P), min(p[1] for p in P); w, h = max(p[0] for p in P) - x0, max(p[1] for p in P) - y0
        d = 'M' + ' L'.join(f'{x - x0:.1f},{y - y0:.1f}' for x, y in P) + ' Z'
        return shape(pid, x0 + w / 2, y0 + h / 2, w, h, d, w, h, it['color'])
    if k == 'rect':   # pick-line: 1.5 rem tall, Canva shapes need >= 8 px -> pad the viewBox
        w, t = it['w'] * S, 1.5 * S
        return shape(pid, cx, cy, w, 8, f'M0,{(8 - t) / 2:.2f} L{w:.1f},{(8 - t) / 2:.2f} L{w:.1f},{(8 + t) / 2:.2f} L0,{(8 + t) / 2:.2f} Z', w, 8, it['color'])
    if k == 'pill':
        w, h = it['w'] * S, it['h'] * S
        return shape(pid, cx, cy, w, h, rrect(w, h, it['radius'] * S), w, h, it['color'], rot)
    if k == 'star':
        p = [q.split(',') for q in it['pts'].split()]
        return shape(pid, cx, cy, it['w'] * S, it['h'] * S, 'M' + ' L'.join(f'{x},{y}' for x, y in p) + ' Z', 100, 100, it['color'], rot)
    if k == 'spark':
        return shape(pid, cx, cy, it['w'] * S, it['h'] * S, it['d'], 100, 100, it['color'])
    if k == 'dot':
        d = it['w'] * S; q = d / 2
        return shape(pid, cx, cy, d, d, f'M0,{q:.2f} A{q:.2f},{q:.2f} 0 1,0 {d:.2f},{q:.2f} A{q:.2f},{q:.2f} 0 1,0 0,{q:.2f} Z', d, d, it['color'])
    if k == 'image':
        a = it['asset']; iw, ih = Image.open(FILES[a]).size
        w = (it['w'] + 2 * it.get('ring', 0)) * S; h = w * ih / iw
        return {'type': 'insert_fill', 'page_id': pid, 'asset_type': 'image', 'asset_id': MEDIA[a], 'alt_text': ALT.get(a, a),
                'left': r1(cx - w / 2), 'top': r1(cy - h / 2), 'width': r1(w), 'height': r1(h), 'rotation': round(rot, 2)}
    if k == 'text':
        w = min(2268, (it['w'] + 0.6 * it['size']) * S) if it['w'] < 590 else 2000
        h = 1.19 * it['size'] * S * it.get('lines', 1)
        return {'type': 'add_text', 'page_id': pid, 'text': it['text'], 'left': r1(cx - w / 2), 'top': r1(cy - h / 2), 'width': r1(w),
                'rotation': round(rot, 2)}
    raise ValueError(k)


def canva_size(it): return round(it['size'] * S)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    IT = items(); mode = sys.argv[1]
    if mode == 'ins':
        a = int(sys.argv[3]) if len(sys.argv) > 3 else 0; b = int(sys.argv[4]) if len(sys.argv) > 4 else len(IT)
        print(json.dumps([ins(sys.argv[2], it) for it in IT[a:b]], ensure_ascii=False, separators=(',', ':')))
    elif mode == 'list':
        for i, it in enumerate(IT): print(i, it['kind'], it.get('text', it.get('name', '')).replace('\n', '/'))
    elif mode == 'fmt':
        locs = json.loads(sys.argv[2]); T = [it for it in IT if it['kind'] == 'text']
        assert len(locs) == len(T), (len(locs), len(T))
        ops = []
        for loc, it in zip(locs, T):
            f = {'font_size': canva_size(it), 'color': it['color'], 'text_align': 'center',
                 'line_height': round(it['lh'] / 1.19, 2) if it.get('lines', 1) > 1 else 1,
                 'font_weight': 'bold' if it['font'] == 'comm600' else 'normal'}
            ops.append({'type': 'format_text', 'locator_id': loc, 'formatting': f})
        print(json.dumps(ops, ensure_ascii=False, separators=(',', ':')))
