"""Minimal Illustrator native-art -> SVG for vector logos.
ponytail: handles m/l/c/v/y paths, Xa/XA/g/G colours, w, compound *u/*U, D fill rule,
one radial gradient (Bb..BB) approximated by its stop colours. No text, no rasters, no clips.
"""
import sys
sys.stdout.reconfigure(encoding='utf-8')

src, dst = sys.argv[1], sys.argv[2]
layers_wanted = set(sys.argv[3].split(',')) if len(sys.argv) > 3 else None

def rgb(r, g, b):
    return '#%02X%02X%02X' % tuple(round(float(v) * 255) for v in (r, g, b))

fill, stroke, width, rule = '#000000', 'none', 1, 'nonzero'
pending_grad = None
path, compound, compound_ops = [], None, []
out, layer, cur = [], None, (0, 0)
H = 2500  # flip y; final viewBox is computed from points

xs, ys, tmp = [], [], []
def pt(x, y):
    x, y = float(x), H - float(y)
    tmp.append((x, y))
    return f'{x:.2f} {y:.2f}'

def emit(d, op):
    if op in 'nN' or not d:
        return
    xs.extend(x for x, _ in tmp); ys.extend(y for _, y in tmp); tmp.clear()
    f = fill if op in 'fFbB' else 'none'
    s = stroke if op in 'sSbB' else 'none'
    attrs = f'fill="{f}" fill-rule="{"evenodd" if rule == "evenodd" else "nonzero"}"'
    if s != 'none':
        attrs += f' stroke="{s}" stroke-width="{width}"'
    out.append((layer, f'<path d="{d}" {attrs}/>'))

for raw in open(src, encoding='latin-1'):
    line = raw.strip()
    if line.startswith('%_') or not line:
        continue
    if line.endswith(' Ln') and line.startswith('('):
        layer = line[1:line.rindex(')')].encode('latin-1').decode('utf-8', 'replace')
        continue
    parts = line.split()
    op, a = parts[-1], parts[:-1]
    if op == 'Xa' and len(a) == 7: fill = rgb(*a[4:7]); continue
    if op == 'XA' and len(a) == 7: stroke = rgb(*a[4:7]); continue
    if op == 'g' and len(a) == 1: fill = rgb(a[0], a[0], a[0]); continue
    if op == 'G' and len(a) == 1: stroke = rgb(a[0], a[0], a[0]); continue
    if op == 'D' and len(a) == 1: rule = 'evenodd' if a[0] == '1' else 'nonzero'; continue
    if op == 'Bg': pending_grad = True; continue
    if line.endswith(' w') and len(a) == 1:
        width = float(a[0]); continue
    if line.startswith('0 w') and line.endswith(' m'):  # "0 w5345 1247 m" glued form
        width = 0; parts = line[3:].split(); op, a = 'm', parts[:2]
    if op == 'm' and len(a) == 2:
        path.append('M' + pt(*a)); cur = a; continue
    if op in 'lL' and len(a) == 2:
        path.append('L' + pt(*a)); cur = a; continue
    if op in 'cC' and len(a) == 6:
        path.append('C' + ' '.join(pt(a[i], a[i+1]) for i in (0, 2, 4))); cur = a[4:6]; continue
    if op in 'vV' and len(a) == 4:  # first control = current point
        path.append('C' + ' '.join(pt(*p) for p in (cur, a[0:2], a[2:4]))); cur = a[2:4]; continue
    if op in 'yY' and len(a) == 4:  # second control = end point
        path.append('C' + ' '.join(pt(*p) for p in (a[0:2], a[2:4], a[2:4]))); cur = a[2:4]; continue
    if op == '*' and a == ['(N)']:  # guide line: drop it
        path = []; tmp.clear(); continue
    if op == '*u': compound, compound_ops = [], []; continue
    if op == '*U':
        if compound:
            emit(' '.join(compound), compound_ops[-1])
        compound = None; continue
    if op in ('f', 'F', 's', 'S', 'b', 'B', 'n', 'N') and not a:
        d = ' '.join(path) + (' Z' if op in 'fsbn' else '')
        path = []
        if compound is not None:
            compound.append(d); compound_ops.append(op)
        else:
            emit(d, op)
        continue

keep = [s for l, s in out if layers_wanted is None or l in layers_wanted]
used = [(l) for l, s in out]
print('layers with paths:', {l: used.count(l) for l in set(used)})
x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
open(dst, 'w', encoding='utf-8').write(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0-10:.1f} {y0-10:.1f} {x1-x0+20:.1f} {y1-y0+20:.1f}">'
    + '\n'.join(keep) + '</svg>')
print('bbox', x0, y0, x1, y1)
