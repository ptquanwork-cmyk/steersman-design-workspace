# ponytail: throwaway - measure Canva-vs-HTML text offsets (ink centroids) and emit position_element ops.
# py -3.12 canva/align.py <canva-export.png>                  -> table of shifts (px)
# py -3.12 canva/align.py <canva-export.png> '<json elements>' -> position_element ops (elements = read-design text elements)
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw
from gen import items, S, H

T = [it for it in items() if it['kind'] == 'text']
LOCS = json.loads((H / 'locs.json').read_text())
arr = lambda f: np.asarray(Image.open(f).convert('RGB'), dtype=np.int16)
ref, bare, cv = arr(H / 'ref-text.png'), arr(H / 'ref-notext.png'), arr(sys.argv[1])
ink = lambda a: np.abs(a - bare).sum(2) > 90


def mask(it, hpad):
    cx, cy, rot, sz = it['cx'] * S, it['cy'] * S, math.radians(it['rot']), it['size'] * S
    w, h = it['w'] * S + 0.15 * sz, sz * (it.get('lines', 1) * it.get('lh', 1) + hpad)
    c, s = math.cos(rot), math.sin(rot)
    pts = [(cx + x * c - y * s, cy + x * s + y * c) for x, y in ((-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2))]
    m = Image.new('L', (2268, 4535)); ImageDraw.Draw(m).polygon(pts, fill=1); return np.asarray(m, bool)


def cen(m):
    ys, xs = np.nonzero(m); return (xs.mean(), ys.mean(), len(xs)) if len(xs) else (np.nan, np.nan, 0)


IR, IC = ink(ref), ink(cv)
out = []
for loc, it in zip(LOCS, T):
    hx, hy, hn = cen(IR & mask(it, 0.3)); kx, ky, kn = cen(IC & mask(it, 0.9))
    out.append((loc, it, hx - kx, hy - ky, kn / max(hn, 1)))
if len(sys.argv) == 2:
    for loc, it, dx, dy, r in out:
        print(f"{it['text'][:22].replace(chr(10), '/'):24} size {it['size'] * S:6.1f}  dx {dx:6.1f}  dy {dy:6.1f}  ink ratio {r:4.2f}")
else:
    E = {e['locator_id']: e for e in json.loads(sys.argv[2])}
    ops = []
    for loc, it, dx, dy, r in out:
        e = E[loc]; a = math.radians(e['rotation']); w, h = e['width'], e['height']
        hw = (abs(w * math.cos(a)) + abs(h * math.sin(a))) / 2; hh = (abs(w * math.sin(a)) + abs(h * math.cos(a))) / 2
        cx, cy = e['left'] + w / 2 + dx, e['top'] + h / 2 + dy
        ops.append({'type': 'position_element', 'locator_id': loc, 'left': round(cx - hw, 1), 'top': round(cy - hh, 1)})
    print(json.dumps(ops, separators=(',', ':')))
