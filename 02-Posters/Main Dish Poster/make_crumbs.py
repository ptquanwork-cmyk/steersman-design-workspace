"""Flying crumbs cut from the real karaage crust (assets/karaage.png): irregular flakes with a baked
soft shadow, for the 'movement' look. Real photo pixels only. Run: py -3.12 make_crumbs.py"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

A = Path(__file__).parent / "assets"
src = Image.open(A / "karaage.png").convert("RGBA")
random.seed(11)
# crust centres (karaage.png px): golden lemon-pepper / cajun pieces and orange buffalo pieces
CENTRES = [(2250, 620), (2400, 760), (2150, 900), (3200, 1000), (3350, 1500)]  # crust only, no shadow gaps
for i, (cx, cy) in enumerate(CENTRES):
    s = random.randint(90, 170)
    patch = src.crop((cx - s, cy - s, cx + s, cy + s))
    q = 4  # supersampled polygon mask for a clean anti-aliased edge
    m = Image.new("L", (2 * s * q, 2 * s * q), 0)
    n = random.randint(15, 22)
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n + random.uniform(-.25, .25)
        r = s * q * random.uniform(.55, .95)
        pts.append((s * q + r * math.cos(a), s * q + r * math.sin(a)))
    ImageDraw.Draw(m).polygon(pts, fill=255)
    m = m.resize((2 * s, 2 * s), Image.LANCZOS)
    m = Image.composite(m, Image.new("L", m.size, 0), patch.getchannel("A"))  # stay inside the food
    crumb = patch.copy()
    crumb.putalpha(m)
    pad = 24
    out = Image.new("RGBA", (2 * s + 2 * pad, 2 * s + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("L", out.size, 0)
    sh.paste(m.point(lambda v: v * 0.45), (pad + 6, pad + 10))
    out.putalpha(sh.filter(ImageFilter.GaussianBlur(7)))
    out.alpha_composite(crumb, (pad, pad))
    out = out.crop(out.getbbox())
    out.save(A / f"crumb-{i}.png", optimize=True)
    print(i, out.size)
