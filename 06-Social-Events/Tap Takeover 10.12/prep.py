"""Assets for the tap takeover poster -> assets/
- ai/*.png (Figma AI xerox photos on black) -> ink-*.png: Canvas-cream ink on transparent, toner grain, trimmed
- hod-logo-src.jpg (client) -> hod-logo.png (crisp red on HoD black patch)
Run: py -3.12 prep.py
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

H = Path(__file__).parent / "assets"
CANVAS = (0xF5, 0xE1, 0xA4)
rng = np.random.default_rng(7)

def ink(src, out, crop=None, lo=70, hi=175):
    im = Image.open(H / "ai" / src).convert("L")
    if crop:  # fractions of the image (keg has a white card frame around it)
        w, h = im.size; im = im.crop((int(crop[0]*w), int(crop[1]*h), int(crop[2]*w), int(crop[3]*h)))
    L = np.asarray(im, np.float32)
    a = np.clip((L - lo) / (hi - lo), 0, 1)
    a = np.where(rng.random(a.shape) < 0.18 * (1 - a) + 0.03, 0, a)  # toner dropout, more in the mids
    # drop isolated specks from the AI backdrop: keep ink only where its neighbourhood has ink too
    nb = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(8)), np.float32)
    a = np.where(nb > 28, a, 0)
    a = (a * 255).astype(np.uint8)
    rgba = np.dstack([np.broadcast_to(np.array(CANVAS, np.uint8), a.shape + (3,)), a])
    o = Image.fromarray(rgba, "RGBA"); o = o.crop(o.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox())
    o.save(H / out); print(out, o.size)

ink("tap-tower.png", "ink-tap-tower.png")
ink("pint.png", "ink-pint.png", crop=(0.26, 0.08, 0.73, 0.90))
ink("keg.png", "ink-keg.png", crop=(0.235, 0.10, 0.775, 0.905))

# HoD logo: redness mask -> exact flat red on flat black, so JPEG mush disappears
src = np.asarray(Image.open(H / "hod-logo-src.jpg").convert("RGB"), np.float32)
red = src[..., 0] - np.maximum(src[..., 1], src[..., 2])
m = np.clip((red - 40) / 50, 0, 1)
RED = np.median(src[m > 0.95], axis=0).astype(np.uint8); BLK = np.array([0x1E, 0x1E, 0x1E], np.uint8)
print("HoD red", "#%02X%02X%02X" % tuple(RED))
mi = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
mm = np.asarray(mi, np.float32)[..., None] / 255
patch = (BLK * (1 - mm) + RED * mm).astype(np.uint8)
Image.fromarray(patch).save(H / "hod-logo.png")
# red-only version (transparent) in case it sits on a dark shape
Image.fromarray(np.dstack([np.broadcast_to(RED, mm.shape[:2] + (3,)), (mm[..., 0] * 255).astype(np.uint8)]), "RGBA").save(H / "hod-logo-red.png")

# record-sleeve wear (Suelo ref): cream scuffs hugging the edges + a few specks; one PNG per format.
# Only covers the edges, so the rest of the bg stays exact Horizon #003C71.
def blur_noise(w, h, r):
    return np.asarray(Image.fromarray((rng.random((h, w)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32) / 255

# Teaser mystery can: plain 330 ml can (HoD format, 66x115 mm), black body, xerox-cream aluminium + highlights.
# Greyscale cylinder render -> same toner threshold as ink() -> cream ink over an Anchor-black silhouette.
def can(out="can-mystery.png", S=3):
    W, Hh = 200 * S, 348 * S
    y = (np.arange(Hh) + .5) / S
    ease = lambda t: t * t * (3 - 2 * t)
    hw = np.where(y < 13, 82, np.where(y < 42, 79 + 21 * ease(np.clip((y - 13) / 29, 0, 1)),
         np.where(y < 318, 100, 100 - 28 * ease(np.clip((y - 318) / 30, 0, 1)))))
    x = (np.arange(W) + .5) / S - 100
    u = x[None, :] / hw[:, None]                              # -1..1 across the can at each height
    mask = np.clip((1 - np.abs(u)) * hw[:, None] * S, 0, 1)   # 1px antialias
    g = lambda c, w: np.exp(-((u - c) / w) ** 2)
    Y = y[:, None] + 0 * u
    alu = 120 + 95 * g(-.45, .5) - 50 * g(.8, .3)             # brushed aluminium
    body = 14 + 215 * g(-.62, .06) + 110 * g(-.47, .025) + 95 * g(.7, .07) + 30 * g(.88, .03)
    L = np.where((Y < 40) | (Y > 322), alu, body)
    L = np.where((np.abs(Y - 9.5) < 1.2) | (np.abs(Y - 40) < 1.5) | (np.abs(Y - 322) < 1.5), 25, L)  # rim / seams
    L += 40 * (blur_noise(W, Hh, 1.5) - .5) * 4
    a = np.clip((L - 70) / 105, 0, 1)
    a = np.where(rng.random(a.shape) < 0.18 * (1 - a) + 0.03, 0, a) * mask
    rgb = np.array([0x05, 0x1C, 0x2C], np.float32) * (1 - a[..., None]) + np.array(CANVAS, np.float32) * a[..., None]
    Image.fromarray(np.dstack([rgb, mask * 255]).astype(np.uint8), "RGBA").save(H / out); print(out, (W, Hh))

SIZES = {"sq": (1080, 1080), "story": (1080, 1920), "ev": (1920, 1005), "fb": (1640, 624)}
for f, (w, h) in SIZES.items():
    n = sum(k * (blur_noise(w, h, r) - .5) for k, r in ((4, 2), (9, 6), (14, 18)))  # rough fbm, ~N(0,.3)
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.minimum.reduce([xx, yy, w - 1 - xx, h - 1 - yy]).astype(np.float32)
    a = np.clip((n + 1.2 * np.exp(-d / 9) - 0.7) * 4, 0, 1)
    big = blur_noise(w, h, 45); thr = np.quantile(big, 0.985)  # a few speckled scuff patches inside
    a = np.maximum(a, ((big > thr) & (rng.random((h, w)) < 0.22)).astype(np.float32) * 0.7)
    a = np.maximum(a, (rng.random((h, w)) < 0.0006).astype(np.float32))  # specks
    a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)), np.uint8)
    rgba = np.dstack([np.broadcast_to(np.array(CANVAS, np.uint8), (h, w, 3)), (a * 0.8).astype(np.uint8)])
    Image.fromarray(rgba, "RGBA").save(H / f"wear-{f}.png"); print("wear", f)

can()

# Beacon (yellow) teaser variant: same art recoloured to Anchor ink; wear stays cream (paper showing through)
ANCHOR = (0x05, 0x1C, 0x2C)
for n in ("ink-pint", "ink-keg"):
    px = np.array(Image.open(H / f"{n}.png").convert("RGBA")); px[..., :3] = ANCHOR
    Image.fromarray(px, "RGBA").save(H / f"{n}-anchor.png")
(H / "steersman-vert-anchor.svg").write_text((H / "steersman-vert-canvas.svg").read_text().replace("#f5e1a4", "#051c2c"))
