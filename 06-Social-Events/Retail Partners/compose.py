"""Slide 1 photo layer: AI store counter (ai/bg-store.png) + real graded cans + AI fruit -> assets/scene1.png (1080x1350).
Type goes on top in post.html. Run: py -3.12 compose.py
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).parent
A = HERE / "assets"
CANS = HERE.parent / "Xmas Carousel 25.12/new-cans/graded"  # shared graded cans (grade_cans.py)
EL = HERE.parent / "../03-Menus/Ma Beer Menu/assets"  # guava / peach / ice cut-outs from the Ma Beer job
W, H = 1080, 1350
COUNTER = 1002  # y of the counter's back edge in the bg


def load(p, h, rot=0, flip=False):
    im = Image.open(p).convert("RGBA")
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if rot:
        im = im.rotate(rot, Image.BICUBIC, expand=True)
        im = im.crop(im.getchannel("A").getbbox())
    return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)


def blob(c, cx, cy, rx, ry, op, r):
    """soft dark ellipse = contact / ambient shadow"""
    m = Image.new("L", (W, H), 0)
    from PIL import ImageDraw
    ImageDraw.Draw(m).ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=round(255 * op))
    m = m.filter(ImageFilter.GaussianBlur(r))
    sh = Image.new("RGBA", (W, H), (40, 52, 60, 255)); sh.putalpha(m)
    c.alpha_composite(sh)


def put(c, p, cx, base, h, rot=0, flip=False, shadow=.35, refl=0.0):
    im = load(p, h, rot, flip)
    x, y = round(cx - im.width / 2), base - im.height
    if refl:  # glossy counter: faded mirror under the base
        r = im.transpose(Image.FLIP_TOP_BOTTOM)
        a = np.asarray(r.getchannel("A"), np.float32) * refl * np.linspace(1, 0, r.height)[:, None] ** 2
        r.putalpha(Image.fromarray(np.uint8(a)))
        c.alpha_composite(r.filter(ImageFilter.GaussianBlur(2)), (x, base - 2))
    if shadow:
        blob(c, cx, base - 2, im.width * .5, max(6, im.width * .07), shadow, 9)
        blob(c, cx, base - 1, im.width * .38, 4, min(1, shadow + .3), 3)
    c.alpha_composite(im, (x, y))
    return im


def can_light(p):
    """cylinder shading + cooler store light so the render sits in the photo"""
    im = Image.open(p).convert("RGBA")
    a = np.asarray(im, np.float32) / 255
    xs = np.linspace(-1, 1, im.width)[None, :]
    shade = 1 - .16 * np.clip(xs, 0, 1) ** 1.6 - .10 * np.clip(-xs, 0, 1) ** 2.2  # key light from front-left
    rgb = a[..., :3] * shade[..., None]
    rgb = rgb * np.array([.98, 1.0, 1.03])  # fluorescent store light
    out = Image.fromarray(np.uint8(np.clip(np.dstack([rgb, a[..., 3]]), 0, 1) * 255), "RGBA")
    out.save(A / ("lit-" + p.name))
    return A / ("lit-" + p.name)


if __name__ == "__main__":
    c = Image.open(HERE / "ai/bg-store.png").convert("RGBA").resize((W, H), Image.LANCZOS)
    # behind the cans
    put(c, A / "fr-0.png", 58, 1110, 190, rot=-12, shadow=.3)                 # whole mango, left
    put(c, EL / "el-peach-0.png", 1030, 1100, 185, shadow=.3)                 # whole peach + leaf, right
    # cans: ref order, standing on the counter
    CH, BASE = 452, 1150
    cw = round(CH * 839 / 1600)
    gap = 12
    x0 = (W - (4 * cw + 3 * gap)) / 2 + cw / 2
    for k, name in enumerate(("mango", "tropical-punch", "pink-guava", "peach")):
        put(c, can_light(CANS / f"{name}.png"), x0 + k * (cw + gap), BASE, CH, shadow=.42, refl=.28)
    # front row on the counter edge, kept below the can names (only the ABV line may hide)
    put(c, EL / "el-guava-4.png", 455, 1372, 130, rot=70, shadow=0)            # leaf (mint stand-in)
    put(c, A / "fr-1.png", 135, 1372, 205, rot=8, shadow=.4)                  # mango hedgehog
    put(c, EL / "el-guava-2.png", 325, 1372, 205, rot=-78, shadow=.4)         # guava half
    put(c, EL / "el-guava-5.png", 535, 1318, 100, shadow=.35)                 # ice
    put(c, A / "fr-4.png", 690, 1352, 165, rot=-6, shadow=.4)                 # peach slices
    put(c, A / "fr-2.png", 885, 1335, 150, rot=10, shadow=.4)                 # passion fruit half
    put(c, A / "fr-5.png", 1020, 1395, 175, rot=-14, shadow=.4)               # passion fruit half, cropped
    c.convert("RGB").save(A / "scene1.png")
    assert c.size == (W, H)
    print("scene1 ok")
