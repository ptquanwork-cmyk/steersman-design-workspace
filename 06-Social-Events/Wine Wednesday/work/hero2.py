"""Slide-1 photo v2 (client round 2): real table photo SOURCE #6 with
- the Steersman beer pint and the pink "mini" glass removed (they are not wine glasses),
- Bayanegra Tempranillo + tall red-wine glass (left) and Bayanegra Verdejo + tall white-wine glass (right),
  cut from ai/wine-v3.png (Figma AI, same ~25deg camera angle) and set into the scene with contact shadows,
  the sauce cup and baguettes kept in front,
- the background above the table blurred hard and darkened so the flat header fades in cleanly.
Run: py -3.12 work/hero2.py -> assets/hero2.jpg (1708x2560) + work/hero2_check.png
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
from geom import BOWL, FOOT, edge_y  # noqa: E402
import v3geom  # noqa: E402

HERE = Path(__file__).parent.parent
SRC = HERE.parent / "../01-Elements/SOURCE/2aoborgg28sojf8bzlbu3o2zsnaltofxc4rfwbre6.jpg"
W, H = 1708, 2560
im = np.asarray(Image.open(SRC).convert("RGB")).astype(np.float32)
YY, XX = np.mgrid[0:H, 0:W]
rows = YY.astype(np.float32)
xs = np.arange(W)
ed = edge_y(xs)
NAVY = np.array([18, 24, 32], np.float32)


def mask(draw_fn, blur=1.2, size=(W, H)):
    m = Image.new("L", size, 0)
    draw_fn(ImageDraw.Draw(m))
    if blur:
        m = m.filter(ImageFilter.GaussianBlur(blur))
    return np.asarray(m).astype(np.float32)[..., None] / 255


def gblur(a, r):  # float gaussian ~ 3 box passes
    w = max(1, int(r * 1.15))
    for ax in (0, 1):
        for _ in range(3):
            c = np.cumsum(np.pad(a, [((w + 1, w) if i == ax else (0, 0)) for i in range(a.ndim)], mode="edge"), axis=ax)
            a = (np.take(c, range(2 * w + 1, c.shape[ax]), axis=ax) - np.take(c, range(0, c.shape[ax] - 2 * w - 1), axis=ax)) / (2 * w + 1)
    return a


def lum(a):
    return a[..., 0] * .299 + a[..., 1] * .587 + a[..., 2] * .114


def clone_from(src, dx, aligned):
    """dest(x, y) <- src(x - dx, y'), rows below the table edge re-aligned so the edges line up."""
    es = edge_y(np.clip(xs - dx, 0, W - 1))
    sy = np.clip(rows + (es - ed)[None, :] * aligned, 0, H - 1).astype(int)
    return src[sy, np.clip(XX - dx, 0, W - 1)]


def side_interp(src, x0, x1, xl, xr):
    """per-row linear blend between the mean colour left of the hole (xl..xl+28) and right of it (xr..xr+28)"""
    L = gblur(src[:, xl:xl + 28].mean(1), 8)
    R = gblur(src[:, xr:xr + 28].mean(1), 8)
    t = np.clip((XX - x0) / (x1 - x0), 0, 1)[..., None]
    return L[:, None, :] * (1 - t) + R[:, None, :] * t


Y = lum(im)
sky = np.clip((ed[None, :] - 4 - rows) / 4, 0, 1)[..., None]          # 1 above the table edge

# ---------- 1. remove the beer pint (as in hero.py) ----------
beer = mask(lambda d: (d.rounded_rectangle([548, 900, 800, 1352], 30, fill=255),
                       d.rectangle([548, 1140, 806, 1300], fill=255),
                       d.rectangle([548, 1330, 795, 1403], fill=255)), 6)
left = clone_from(im, 240, 1 - np.clip((rows - 1285) / 35, 0, 1))
right = clone_from(im, -110, np.ones_like(rows))
wr = (np.clip((XX - 640) / 80, 0, 1) * np.clip((1290 - rows) / 25, 0, 1))[..., None]
wood = left * (1 - wr) + right * wr
inside = np.asarray(Image.fromarray(((beer[..., 0] > .01) * 255).astype(np.uint8)))
ring = ((np.asarray(Image.fromarray(inside).filter(ImageFilter.MaxFilter(41))) > 0) & (inside == 0)
        & (XX < 560) & (rows > ed[None, :] + 4) & (YY < 1398)).astype(np.float32)
den = gblur(ring, 45) + 1e-6
for c in range(3):
    wood[..., c] += gblur((im[..., c] - left[..., c]) * ring, 45) / den * (1 - wr[..., 0])
asph = side_interp(im, 530, 826, 516, 812) + (left - gblur(left, 6))
# the clone seams show now that no glass stands there: wood = real colour-by-depth-below-the-edge profiles from both
# sides of the hole (right side only above the cheese board), plus the clone's fine grain
def depth_prof(xs_):
    return np.stack([im[np.clip((edge_y(xs_) + d).astype(int), 0, H - 1), xs_].mean(0) for d in range(260)])
pL, pR = depth_prof(np.arange(518, 546)), depth_prof(np.arange(808, 832))
dep = np.clip((rows - ed[None, :]).astype(int), 0, 259)
tr = (np.clip((XX - 548) / (806 - 548), 0, 1) * np.clip((1330 - rows) / 40, 0, 1))[..., None]
prof_fill = pL[dep] * (1 - tr) + pR[dep] * tr + (left - gblur(left, 3)) * .35
low_rows = np.clip((rows - 1295) / 30, 0, 1)[..., None]     # near the board the side samples hit its rim: keep the clone
wood = prof_fill * (1 - low_rows) + wood * low_rows
out = im * (1 - beer) + (asph * sky + wood * (1 - sky)) * beer

# ---------- 2. remove the pink mini glass (keep the baguettes in front of its foot) ----------
bread = ((Y > 140) & (im[..., 0] - im[..., 2] > 28) & (YY > 1232) & (XX > 1180) & (XX < 1580)).astype(np.uint8) * 255
bread = np.asarray(Image.fromarray(bread).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(5))
                   .filter(ImageFilter.GaussianBlur(1)), np.float32)[..., None] / 255
body = [(l, y) for y, l, r in BOWL] + [(r, y) for y, l, r in reversed(BOWL)]
fx, fy, fa, fb = FOOT
pink = mask(lambda d: (d.polygon(body, fill=255), d.ellipse([1424 - 82, 965 - 25, 1424 + 82, 965 + 25], fill=255),
                       d.rectangle([1398, 1185, 1446, 1240], fill=255),
                       d.ellipse([fx - 92, fy - 38, fx + 92, fy + 40], fill=255)), 0)
pink = np.asarray(Image.fromarray((pink[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(13))
                  .filter(ImageFilter.GaussianBlur(4)), np.float32)[..., None] / 255 * (1 - bread)   # grow past the glass's bright rim
wood2 = clone_from(out, 1000, np.ones_like(rows))          # wood + table edge from the clean left of the table
asph2 = side_interp(out, 1300, 1545, 1268, 1548)
# wood under the old mini glass: cloning left a visible wedge (it is no longer hidden by a glass), so use the
# real wood's colour-by-depth-below-the-edge profile from just right of the hole + only the clone's fine grain
xr = np.arange(1548, 1578)
prof = np.stack([out[np.clip((edge_y(xr) + d).astype(int), 0, H - 1), xr].mean(0) for d in range(160)])
dep = np.clip((rows - ed[None, :]).astype(int), 0, 159)
wood2 = prof[dep] + (wood2 - gblur(wood2, 3)) * .35
fill2 = asph2 * sky + wood2 * (1 - sky)
step = out * (1 - pink) + fill2 * pink                       # rows above the foot filled first...
low = (rows > 1236)[..., None]                               # ...then under the foot: mirror the clean wood above
mir = step[np.clip(2 * 1236 - YY, 0, H - 1), XX]
fill2 = np.where(low, mir, fill2)
out = out * (1 - pink) + fill2 * pink

# ---------- 3. background: heavy blur + darken (clean, no recognisable smudges) ----------
TCX, TCY, TA, TB = 1100, 1600, 1045, 467          # table-top ellipse fitted to the left rim (x<600)
u = np.clip((XX - TCX) / TA, -1, 1)
top_y = np.where(XX < 600, TCY - TB * np.sqrt(1 - u ** 2), ed[None, :])
top_y = np.where(XX < TCX - TA, H, top_y)            # left of the table: all background
# below the rim, find the table by colour: per row the span between the outermost warm-wood pixels (the table is convex,
# so the food inside the span stays table); grey asphalt / black pedestal outside the span = background
warm = ((im[..., 0] - im[..., 2]) > 9).astype(np.uint8) * 255
warm = np.asarray(Image.fromarray(warm).filter(ImageFilter.MedianFilter(9)), np.uint8) > 127
lo = np.where(warm.any(1), warm.argmax(1), W)
hi = np.where(warm.any(1), W - 1 - warm[:, ::-1].argmax(1), -1)
lo = np.round(np.convolve(np.pad(lo.astype(np.float32), 7, mode="edge"), np.ones(15) / 15, "valid")).astype(int)  # smooth the outline
under = (rows > 1450) & ((XX < lo[:, None] - 3) | (XX > hi[:, None] + 3))
dist = np.where(under, 99, top_y - rows)
bgm = np.clip((dist - 3) / 8, 0, 1)[..., None]
blurred = gblur(out, 34)
dark = blurred * .5 + NAVY * .3
out = out * (1 - bgm) + dark * bgm
base = out.copy()                                            # scene before the bottles/glasses (for occluders)

# ---------- 4. bottles + tall glasses from the AI wine shot ----------
v3 = np.asarray(Image.open(HERE / "ai/wine-v3.png").convert("RGB")).astype(np.float32)
VH, VW = v3.shape[:2]
VYY, VXX = np.mgrid[0:VH, 0:VW]
UNITS = [  # (objects, v3 anchor, dest anchor, scale) - round 4: two glasses side by side, the bottle beside them (right)
    (["red_glass"], (381, 1002), (420, 1335), 1.0),
    (["white_glass"], (764, 1020), (600, 1325), 1.0),
    (["tempranillo"], (226, 942), (775, 1240), .98),
]
v3geom.FEET["white_glass"] = (764, 997, 80, 23)
v3geom.FEET["red_glass"] = (381, 982, 80, 22)
# Light in the real photo: soft daylight from behind-left (steel cups bright on the left, boards cast soft shadows
# toward the camera) -> shadows fall forward and a little to the right.
SHDIR = np.array([.35, 1.0]) / np.hypot(.35, 1.0)


def cast(bx, by, w, length, steps=16):
    """soft shadow: ellipses stamped from the base toward SHDIR, widening and fading (drawn far->near so near wins)"""
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    for i in reversed(range(steps)):
        t = i / (steps - 1)
        cx, cy = bx + SHDIR[0] * length * t, by + SHDIR[1] * length * t
        rx = w * .5 * (1 + .55 * t)
        ry = rx * .3
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=int(255 * (1 - t) ** 1.3))
    return np.asarray(m.filter(ImageFilter.GaussianBlur(14)), np.float32)[..., None] / 255


allobj = np.asarray(v3geom.mask(list(v3geom.OBJ), (VW, VH), blur=0), np.float32) / 255
keep = np.asarray(Image.fromarray(((1 - allobj) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(7)), np.float32) / 255
bgest = np.dstack([gblur(v3[..., c] * keep, 22) for c in range(3)]) / (gblur(keep, 22)[..., None] + 1e-6)
sprites = []
for names, va, da, S in UNITS:
    m = np.asarray(v3geom.mask(names, (VW, VH), blur=0.9), np.float32) / 255
    col = v3.copy()
    alpha = m.copy()
    see = np.asarray(v3geom.mask([n for n in names if n != "tempranillo"], (VW, VH), blur=0), np.float32) / 255 > .5
    diff = np.linalg.norm(v3 - bgest, axis=2)
    af = np.clip(diff / 55, .1, 1)
    alpha = np.where(see, m * af, alpha)                    # glass: unmix the AI background seen through it
    col = np.where(see[..., None], np.clip((v3 - (1 - af[..., None]) * bgest) / af[..., None], 0, 255), col)
    # grade toward the overcast table photo: a touch cooler, less saturated, slightly softer contrast
    g = lum(col)[..., None]
    col = (g + (col - g) * .88) * np.array([1.0, 1.0, 1.03], np.float32) * 1.03
    col = np.clip(128 + (col - 128) * .94, 0, 255)
    rgba = Image.fromarray(np.dstack([col, alpha * 255]).astype(np.uint8), "RGBA")
    spr = rgba.transform((W, H), Image.AFFINE, (1 / S, 0, va[0] - da[0] / S, 0, 1 / S, va[1] - da[1] / S), Image.BICUBIC)
    spr = np.asarray(spr.filter(ImageFilter.GaussianBlur(.6)), np.float32)   # the photo is a little softer than the AI shot
    n = names[0]
    if n in v3geom.FEET:                                     # glass: faint contact ring + light shadow + wine caustic
        cx, cy, a_, b_ = v3geom.FEET[n]
        fx_, fy_ = da[0] + (cx - va[0]) * S, da[1] + (cy - va[1]) * S
        contact = mask(lambda d: d.ellipse([fx_ - a_ * S, fy_ - b_ * S * .7, fx_ + a_ * S, fy_ + b_ * S * 1.15], fill=255), 3)
        out = out * (1 - .38 * contact)
        out = out * (1 - .34 * cast(fx_, fy_, a_ * 2 * S, 130))
        tint = np.array([1.2, .78, .8] if n == "red_glass" else [1.08, 1.04, .88], np.float32)
        cau = mask(lambda d: d.ellipse([fx_ + 26 - 50, fy_ + 58 - 17, fx_ + 26 + 50, fy_ + 58 + 17], fill=255), 10)
        out = out * (1 - .5 * cau) + out * tint * (.5 * cau)
    else:                                                    # bottle: dark contact + longer soft cast shadow
        bw = 2 * 76 * S
        contact = mask(lambda d: d.ellipse([da[0] - bw * .52, da[1] - 14, da[0] + bw * .52, da[1] + 9], fill=255), 4)
        out = out * (1 - .65 * contact)
        out = out * (1 - .56 * cast(da[0], da[1], bw, 200))
    sprites.append((da[1], spr))
for _, spr in sorted(sprites, key=lambda t: t[0]):          # back to front
    sa = spr[..., 3:4] / 255
    out = out * (1 - sa) + spr[..., :3] * sa

# ---------- 5. things that stand in front: the sauce cup and the baguettes ----------
cup = mask(lambda d: (d.ellipse([1109, 1185, 1298, 1262], fill=255), d.polygon([(1109, 1222), (1298, 1222), (1280, 1352), (1125, 1352)], fill=255)), 1.0)
occ = np.maximum(cup, bread)
out = out * (1 - occ) + base * occ

(HERE / "assets").mkdir(exist_ok=True)
res = Image.fromarray(out.clip(0, 255).astype(np.uint8))
res.save(HERE / "assets/hero2.jpg", quality=95)
res.crop((150, 500, 1708, 1500)).resize((1090, 700), Image.LANCZOS).save(HERE / "work/hero2_check.png")
print("saved")
