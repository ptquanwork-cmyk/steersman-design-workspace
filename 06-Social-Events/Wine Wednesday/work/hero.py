"""Slide-1 photo fix on SOURCE #6 (real photo, no AI):
- pink cider in the real stemmed glass -> white wine (recolour in place)
- Steersman beer pint removed (wood/asphalt cloned from the left, seam-corrected), replaced by a copy
  of the same stemmed glass recoloured to red wine, with a drawn glass foot + red caustic
- background above the table edge blurred a bit more (text sits there; darkening is done in CSS)
Run: py -3.12 work/hero.py  -> assets/hero.jpg (1708x2560) + work/hero_check.jpg
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
from geom import BOWL, FOOT, SURF, edge_y  # noqa: E402

HERE = Path(__file__).parent.parent
SRC = HERE.parent / "../01-Elements/SOURCE/2aoborgg28sojf8bzlbu3o2zsnaltofxc4rfwbre6.jpg"
W, H = 1708, 2560
im = np.asarray(Image.open(SRC).convert("RGB")).astype(np.float32)
YY, XX = np.mgrid[0:H, 0:W]
rows = YY.astype(np.float32)

RIM = (1427, 968, 79, 23)  # rim ellipse (cx, cy, a, b)
BODY = [(l, y) for y, l, r in BOWL if y >= 960] + [(r, y) for y, l, r in reversed(BOWL) if y >= 960]
FLARE = [(1403, 1190), (1439, 1190), (1442, 1222), (1462, 1243), (1378, 1243), (1400, 1222)]


def mask(draw_fn, blur=1.2):
    m = Image.new("L", (W, H), 0)
    draw_fn(ImageDraw.Draw(m))
    if blur:
        m = m.filter(ImageFilter.GaussianBlur(blur))
    return np.asarray(m).astype(np.float32)[..., None] / 255


def ell(d, e, **kw):
    cx, cy, a, b = e
    d.ellipse([cx - a, cy - b, cx + a, cy + b], **kw)


def glass(d):  # bowl (rim ellipse + body) + stem flare
    ell(d, RIM, fill=255); d.polygon(BODY, fill=255); d.polygon(FLARE, fill=255)


def gblur(a, r):  # float gaussian ~ 3 box passes (PIL can't blur mode F)
    w = max(1, int(r * 1.15))
    for ax in (0, 1):
        for _ in range(3):
            c = np.cumsum(np.pad(a, [((w + 1, w) if i == ax else (0, 0)) for i in range(a.ndim)], mode="edge"), axis=ax)
            a = (np.take(c, range(2 * w + 1, c.shape[ax]), axis=ax) - np.take(c, range(0, c.shape[ax] - 2 * w - 1), axis=ax)) / (2 * w + 1)
    return a


def lum(a):
    return a[..., 0] * .299 + a[..., 1] * .587 + a[..., 2] * .114


# ---------- liquid recolour ----------
cx, cy, a, b = SURF
bowl_m = mask(lambda d: (ell(d, RIM, fill=255), d.polygon(BODY, fill=255)), 1.0)
below_surf = ((YY > cy) | (((XX - cx) / a) ** 2 + ((YY - cy) / b) ** 2 <= 1)).astype(np.float32)[..., None]
liquid = bowl_m * below_surf
liquid_wide = np.asarray(Image.fromarray((liquid[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9))
                         .filter(ImageFilter.GaussianBlur(2)), np.float32)[..., None] / 255   # catches the pink fringe
Y = lum(im)
sat = im.max(2) - im.min(2)
w_col = np.clip((sat - 6) / 22, 0, 1)[..., None]            # coloured pixels only; glare/rim stay neutral
hi = np.clip((Y - 228) / 22, 0, 1)[..., None] * (1 - w_col)  # specular dots

# white wine: pale straw, real luminance kept
white = np.clip((Y[..., None] * .84 + 18) * np.array([1.08, 1.0, .68], np.float32), 0, 255)
white = im * (1 - w_col) + white * w_col
# red wine: Beer-Lambert through a round bowl + a little environment reflection (matches the AI wine shot ~(40,21,19))
half = np.interp(YY, [r[0] for r in BOWL], [(r[2] - r[1]) / 2 for r in BOWL])
mid = np.interp(YY, [r[0] for r in BOWL], [(r[2] + r[1]) / 2 for r in BOWL])
u = np.clip((XX - mid) / np.maximum(half, 1), -1, 1)
thick = .5 + .5 * np.sqrt(1 - u ** 2) * np.clip((1197 - YY) / 90, .25, 1)
light = np.clip(Y * 1.1 + 20, 0, 255)[..., None]
red = light * np.exp(-np.array([1.35, 2.8, 2.6], np.float32) * thick[..., None] * 1.15) + 14
detail = Y - np.asarray(Image.fromarray(Y.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)), np.float32)
red = red + detail[..., None] * 1.0
red = red * (1 - hi) + im * hi

out = im * (1 - liquid_wide) + white * liquid_wide   # right glass -> white wine, in place
red_full = im * (1 - liquid) + red * liquid           # sprite source -> red wine

# ---------- remove the pint ----------
xs = np.arange(W)
ed = edge_y(xs)
beer = mask(lambda d: (d.rounded_rectangle([548, 900, 800, 1352], 30, fill=255),
                       d.rectangle([548, 1140, 806, 1300], fill=255),
                       d.rectangle([548, 1330, 795, 1403], fill=255)), 6)


def clone_from(dx, f):
    """dest(x, y) <- src(x - dx, y'), rows below the table edge re-aligned so the edge lines up (f: 0 aligned .. 1 plain)."""
    es = edge_y(np.clip(xs - dx, 0, W - 1))
    sy = np.clip(rows + (es - ed)[None, :] * (1 - f), 0, H - 1).astype(int)
    return im[sy, np.clip(XX - dx, 0, W - 1)]


# wood: left clone (240px) + right clone (-110px, only above the cheese board), cross-faded mid-glass
left = clone_from(240, np.clip((rows - 1285) / 35, 0, 1))
right = clone_from(-110, np.zeros_like(rows))
wr = (np.clip((XX - 640) / 80, 0, 1) * np.clip((1290 - rows) / 25, 0, 1))[..., None]
wood = left * (1 - wr) + right * wr
# seam: spread the left-boundary colour difference of the left clone over the patch
inside = np.asarray(Image.fromarray(((beer[..., 0] > .01) * 255).astype(np.uint8)))
ring = ((np.asarray(Image.fromarray(inside).filter(ImageFilter.MaxFilter(41))) > 0) & (inside == 0)
        & (XX < 560) & (rows > ed[None, :] + 4) & (YY < 1398)).astype(np.float32)
den = gblur(ring, 45) + 1e-6
for c in range(3):
    wood[..., c] += gblur((im[..., c] - left[..., c]) * ring, 45) / den * (1 - wr[..., 0])
# asphalt: per-row interpolation between the two sides (smooth, it gets blurred) + the clone's grain
Ls = gblur(im[:, 516:544].mean(1), 8)
Rs = gblur(im[:, 812:840].mean(1), 8)
t = np.clip((XX - 530) / (826 - 530), 0, 1)[..., None]
asph = Ls[:, None, :] * (1 - t) + Rs[:, None, :] * t
asph += left - gblur(left, 6)
sky = np.clip((ed[None, :] - 4 - rows) / 4, 0, 1)[..., None]   # 1 above the table edge
fill = asph * sky + wood * (1 - sky)
out = out * (1 - beer) + fill * beer

# ---------- background blur above the table edge (right glass protected) ----------
protect = mask(lambda d: (glass(d), d.ellipse([FOOT[0] - 90, FOOT[1] - 34, FOOT[0] + 90, FOOT[1] + 34], fill=255)), 0)
protect = np.asarray(Image.fromarray((protect[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))
                     .filter(ImageFilter.GaussianBlur(2)), np.float32) / 255
dist = ed[None, :] - rows
bgm = (np.clip((dist - 6) / 14, 0, 1) * (1 - protect))[..., None]
base = Image.fromarray(out.clip(0, 255).astype(np.uint8))
b1 = np.asarray(base.filter(ImageFilter.GaussianBlur(7)), np.float32)
b2 = np.asarray(base.filter(ImageFilter.GaussianBlur(16)), np.float32)
far = np.clip((dist - 120) / 500, 0, 1)[..., None]
out = out * (1 - bgm) + (b1 * (1 - far) + b2 * far) * bgm

# ---------- red glass: bowl + stem copied from the real glass, x1.06, at the pint's spot ----------
S, (ax, ay), (bx, by) = 1.02, (1420, 1285), (668, 1347)
spr_m = mask(glass, 1.2)[..., 0]
empty = bowl_m[..., 0] * (1 - below_surf[..., 0])               # glass above the wine: mostly see-through
edge_line = mask(lambda d: (ell(d, RIM, outline=255, width=2), d.line(BODY[:len(BODY) // 2], fill=255, width=3),
                            d.line(BODY[len(BODY) // 2:], fill=255, width=3)), 1.0)
red_full = red_full * (1 - .28 * edge_line) + 215 * (.28 * edge_line)
men = mask(lambda d: d.arc([SURF[0] - SURF[2] + 4, SURF[1] - SURF[3], SURF[0] + SURF[2] - 4, SURF[1] + SURF[3]], 10, 170, fill=255, width=3), 1.2)
red_full = red_full * (1 - .45 * men) + np.array([125, 48, 52], np.float32) * (.45 * men)
rgba = np.dstack([red_full, spr_m * 255]).clip(0, 255).astype(np.uint8)
spr = Image.fromarray(rgba, "RGBA").transform((W, H), Image.AFFINE, (1 / S, 0, ax - bx / S, 0, 1 / S, ay - by / S), Image.BICUBIC)
spr = np.asarray(spr, np.float32)
sa = spr[..., 3:4] / 255

# contact shadow + faint red caustic on the wood
fcx, fcy, fa, fb = bx, by + (FOOT[1] - ay) * S, FOOT[2] * S, FOOT[3] * S
shadow = mask(lambda d: d.ellipse([fcx - fa * .95, fcy - fb * .6, fcx + fa * .95, fcy + fb * 1.15], fill=255), 7)
out = out * (1 - .25 * shadow)
caus = mask(lambda d: d.ellipse([fcx - 60, fcy + fb * .75, fcx + 66, fcy + fb * 2.0], fill=255), 12)
out = out * (1 - .3 * caus) + out * np.array([1.15, .76, .78], np.float32) * (.3 * caus)
# glass foot: transparent disc = the wood itself, a faint sheen, thin soft rims
sheen = mask(lambda d: ell(d, (fcx, fcy, fa, fb), fill=255), 1.5)
out = out * (1 - .06 * sheen) + 230 * (.06 * sheen)
inner = mask(lambda d: ell(d, (fcx, fcy + .5, fa - 5, fb - 3.5), outline=255, width=3), 2)
out = out * (1 - .12 * inner)
back = mask(lambda d: d.arc([fcx - fa, fcy - fb, fcx + fa, fcy + fb], 195, 345, fill=255, width=2), 1.4)
front = mask(lambda d: d.arc([fcx - fa, fcy - fb, fcx + fa, fcy + fb], 15, 165, fill=255, width=2), 1.4)
glint = mask(lambda d: (d.ellipse([fcx - fa * .62, fcy + fb * .78, fcx - fa * .3, fcy + fb * 1.02], fill=255),
                        d.ellipse([fcx + fa * .45, fcy + fb * .62, fcx + fa * .7, fcy + fb * .92], fill=255)), 2)
for m_, al in ((back, .22), (front, .42), (glint, .35)):
    out = out * (1 - al * m_) + np.array([238, 235, 228], np.float32) * (al * m_)

out = out * (1 - sa) + spr[..., :3] * sa

(HERE / "assets").mkdir(exist_ok=True)
res = Image.fromarray(out.clip(0, 255).astype(np.uint8))
res.save(HERE / "assets/hero.jpg", quality=95)
res.crop((480, 900, 1580, 1420)).save(HERE / "work/hero_check.png")
print("saved; red centre", res.getpixel((668, 1100)), "white", res.getpixel((1421, 1100)))
