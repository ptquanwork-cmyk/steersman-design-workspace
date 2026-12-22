# ponytail: throwaway - per text layer, cream-ink bbox in the approved render vs the Canva export -> dx/dy to nudge.
# py -3.12 work/canva-d2/measure.py   (needs export/p1..p4.png from export-design)
import json
from pathlib import Path
import numpy as np
from PIL import Image

H = Path(__file__).resolve().parents[2]
spec = json.loads((H / "canva/spec.json").read_text("utf-8"))
OUT = {"sq": "1x1", "story": "9x16-story", "ev": "FB-event-cover", "fb": "FB-page-cover"}


def ink(img, x, y, w, h, pad):
    a = np.asarray(img.convert("RGB"), dtype=int)
    H_, W_ = a.shape[:2]
    x0, x1 = max(70, int(x)), min(W_ - 70, int(x + w))  # skip worn page edges
    y0, y1 = max(0, int(y - pad)), min(H_, int(y + h + pad))
    m = (np.abs(a[y0:y1, x0:x1] - (245, 225, 164)).max(-1) < 45)
    ys, xs = np.nonzero(m)
    if not len(ys): return None
    return x0 + xs.min(), y0 + ys.min(), x0 + xs.max(), y0 + ys.max()


for i, f in enumerate(OUT, 1):
    ref = Image.open(H / f"out/Steersman-x-HoD-Tap-Takeover-{OUT[f]}.png")
    got = Image.open(Path(__file__).parent / f"export/p{i}.png")
    for l in spec[f]["layers"]:
        if l["kind"] != "text": continue
        x, y, w, h = l["box"]
        pad = max(20, 0.35 * l["size"])
        if l["id"] == "x": x, w = x - 10, w + 20
        a, b = ink(ref, x, y, w, h, pad), ink(got, x - 0.15 * w, y, w * 1.3, h, pad)
        if not a or not b: print(f, l["id"], "no ink", a, b); continue
        dx = round(((a[0] + a[2]) - (b[0] + b[2])) / 2)
        print(f"{f:5} {l['id']:6} size {l['size']:>3}  ref top {a[1]:>4} canva top {b[1]:>4}  dy {a[1]-b[1]:+4}  "
              f"dx(center) {dx:+4}  width ref {a[2]-a[0]} canva {b[2]-b[0]}")
