"""Wayne layers for the 9:16 Suntory-ref story -> components/.
Sources: 1010/Wayne-Poster/V8/assets (real-photo cutouts, brightened) + brand-kit product cutouts.
Run: py -3.12 prep_wayne.py
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

H = Path(__file__).parent
W8 = H.parent / "Event 10.10/Yeshi-Wayne/Wayne-Poster/V8/assets"
KIT = H.parent / "../01-Elements/Package to understand Steerman/Steersman-Marketing-Brand-Kit-2026-10-06/07-Products-Transparent-8"
C = H / "components"


def erase(im, *polys):
    a = im.getchannel("A"); d = ImageDraw.Draw(a)
    for p in polys: d.polygon(p, fill=0)
    im.putalpha(a); return im


def finish(im, k=2):
    im = im.crop(im.getbbox()); im = im.resize((im.width * k, im.height * k), Image.LANCZOS)
    rgb = im.convert("RGB").filter(ImageFilter.UnsharpMask(2, 60, 2)); rgb.putalpha(im.getchannel("A"))
    return rgb


# chicken row: left pose, raised hand (top-left) will hold the cutlet; bottle under the hand erased; mirrored so face sits left
im = Image.open(W8 / "left-cutout-brightened.png").convert("RGBA").crop((0, 0, 893, 760))
im = erase(im, [(0, 95), (118, 95), (118, 310), (0, 310)])
x = np.asarray(im).copy(); top = x[:110, :160]                     # dark bottle cap/neck poking out of the raised fist
top[..., 3] = np.where(top[..., :3].mean(-1) < 95, 0, top[..., 3]); im = Image.fromarray(x)
# rounded bust bottom instead of a hard horizontal crop line
m = Image.new("L", im.size, 0); ImageDraw.Draw(m).ellipse((-100, -400, 1000, 760), fill=255)  # centred under the face; spares the raised arm
im.putalpha(Image.fromarray(np.minimum(np.asarray(im.getchannel("A")), np.asarray(m.filter(ImageFilter.GaussianBlur(2))))))
finish(ImageOps.mirror(im)).save(C / "wayne-chicken.png")

# hard-soda row: right pose, raised hand (top-right) will hold the can; bottle + background crumbs at the right edge erased
im = Image.open(W8 / "right-cutout-brightened.png").convert("RGBA").crop((0, 0, 1167, 760))
im = erase(im, [(935, 125), (1150, 125), (1150, 380), (1100, 428), (930, 438)],[(1140, 330), (1167, 330), (1167, 640), (1140, 640)])
finish(im).save(C / "wayne-soda.png")

# beer row: hero close-up already holding Flying Bees + Hoppy Monster; strip the cream sticker border
im = Image.open(W8 / "hero-cutout-trimmed.png").convert("RGBA")
x = np.asarray(im).astype(np.int16); a = x[..., 3]
r, g, b = x[..., 0], x[..., 1], x[..., 2]
cream = (r > 200) & (g > .88 * r) & (b > 120)           # sticker border ~(252,239,199); skin has g/r < .86
# grow from the transparent outside through cream pixels only (geodesic flood), so bright skin inside is never touched
out = a < 40
for _ in range(90):
    out = (np.asarray(Image.fromarray(out.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(3))) > 0) & (cream | (a < 40))
a = np.where(out, 0, a).astype(np.uint8)
a = np.asarray(Image.fromarray(a).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.8)))
im.putalpha(Image.fromarray(a))
im = erase(im, [(0, 430), (62, 430), (62, 900), (0, 900)],        # ragged V3-extraction flakes off both forearms
           [(1000, 470), (1082, 470), (1082, 982), (1000, 982)])
finish(im, 1).save(C / "wayne-beer.png")

can = Image.open(KIT / "01-Peach-Hard-Soda.png").convert("RGBA"); can.crop(can.getbbox()).save(C / "can-peach.png")
print("ok")
