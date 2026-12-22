"""Assets for the Mã Beer hard soda menu. Run: py -3.12 prep.py
1. glass-<flavor>.png: the real Steersman sailor glass (premium golden asset) with the liquid recoloured per flavour.
2. el-<flavor>-<n>.png: AI fruit elements (Figma / Gemini, chroma backdrop) keyed into separate pieces.
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).parent
A = HERE / "assets"
GLASS_SRC = HERE.parent / "../02-Posters/Dis poster/output/premium-beer-assets/Steersman-Golden-Beer.png"
CAN_SRC = HERE.parent / "../06-Social-Events/Xmas Carousel 25.12/new-cans"  # newest labels, see steersman-new-labels-only
KIT = HERE.parent / "../01-Elements/Package to understand Steerman/Steersman-Marketing-Brand-Kit-2026-10-06/07-Products-Transparent-8"
CAN_REF = {"pink-guava": "04-Pink-Guava-Hard-Soda.png", "peach": "01-Peach-Hard-Soda.png"}  # colour target only
# liquid colour knobs: target hue (deg), saturation x, value x.  ponytail: eyeballed, swap for a real pour photo if off
LIQUID = {"pink-guava": (350, .42, 1.10), "peach": (26, .52, 1.10)}  # v2: client said too deep


def glass():
    i = Image.open(GLASS_SRC).convert("RGBA")
    a = i.getchannel("A").point(lambda v: 0 if v < 40 else v)  # drop the glow halo
    i.putalpha(a)
    i = i.crop(a.point(lambda v: 255 if v > 200 else 0).getbbox())
    rgb = np.asarray(i.convert("RGB").convert("HSV"), np.float32)
    h, s, v = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    liquid = np.clip((s - 40) / 50, 0, 1) * ((h > 8) & (h < 60))  # golden beer; foam, print and clear glass have no hue
    for name, (deg, ks, kv) in LIQUID.items():
        o = np.stack([np.where(liquid > 0, deg / 360 * 255, h), s * (1 - liquid * (1 - ks)), np.clip(v * (1 + liquid * (kv - 1)), 0, 255)], -1)
        out = Image.fromarray(np.uint8(o), "HSV").convert("RGB").convert("RGBA")
        out.putalpha(i.getchannel("A"))
        out.save(A / f"glass-{name}.png")


def key(img):
    rgb = np.asarray(img.convert("RGB"), np.float32)
    border = np.concatenate([rgb[:6].reshape(-1, 3), rgb[-6:].reshape(-1, 3), rgb[:, :6].reshape(-1, 3), rgb[:, -6:].reshape(-1, 3)])
    K = np.median(border, 0)
    d = np.sqrt(((rgb - K) ** 2).sum(-1))
    a = np.clip((d - 60) / 90, 0, 1)
    fg = np.clip((rgb - (1 - a[..., None]) * K) / np.maximum(a[..., None], .05), 0, 255)  # un-mix the backdrop
    # kill spill: the backdrop channel(s) can't exceed the others on the fringe
    if K[1] > K[0]:  # green screen
        fg[..., 1] = np.minimum(fg[..., 1], np.maximum(fg[..., 0], fg[..., 2]) + 8)
    else:  # magenta
        g = fg[..., 1]
        fg[..., 0] = np.where(a < .97, np.minimum(fg[..., 0], g + (fg[..., 0] - g) * a), fg[..., 0])
        fg[..., 2] = np.minimum(fg[..., 2], (fg[..., 0] + g) / 2 + 12)
    return fg, a


def components(a, min_area=1500, q=4):
    # ponytail: label at 1/4 res with a numpy region grow (no scipy here)
    m = Image.fromarray(np.uint8((a > .5) * 255))
    small = np.asarray(m.resize((m.width // q, m.height // q), Image.BOX).point(lambda v: 255 if v > 127 else 0)) > 0
    left, out = small.copy(), []
    while left.any():
        ys, xs = np.nonzero(left)
        comp = np.zeros_like(left); comp[ys[0], xs[0]] = True
        while True:
            g = comp.copy()
            g[1:] |= comp[:-1]; g[:-1] |= comp[1:]
            g[:, 1:] |= g[:, :-1].copy(); g[:, :-1] |= g[:, 1:].copy()
            g &= left
            if (g == comp).all():
                break
            comp = g
        left &= ~comp
        if comp.sum() * q * q >= min_area:
            big = np.asarray(Image.fromarray(np.uint8(comp * 255)).resize(m.size, Image.NEAREST).filter(ImageFilter.MaxFilter(9))) > 0
            out.append(big)
    return out


def fruit():
    for name in ("guava", "peach"):
        src = Image.open(A / f"ai/{name}-src.png")
        fg, a = key(src)
        for n, comp in enumerate(components(a)):
            aa = a * comp
            rgba = np.dstack([fg, aa * 255]).astype(np.uint8)
            im = Image.fromarray(rgba, "RGBA")
            im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox())
            im.save(A / f"el-{name}-{n}.png")
            print(name, n, im.size)


SLOPE = 4  # max output steps per input step in a grade curve


def _curve(x, xs, ys):  # histogram match: map x so the xs distribution becomes the ys distribution
    q = np.linspace(0, 100, 257)
    g = np.arange(256, dtype=np.float32)
    lut = np.interp(g, np.percentile(xs, q) + np.arange(257) * 1e-3, np.percentile(ys, q))
    # 2026-12-09 fix: when src and ref art differ (kit Mango has more orange), the raw match has cliffs
    # (Mango R 69->29 but 72->246 = orange streak down the green label's highlight). Cap the slope, from
    # whichever end keeps the src's dominant colours where they were (Peach's cliff sits under its label red).
    t = lut - SLOPE * g
    lo = np.minimum.accumulate(t) + SLOPE * g              # capped rising from the dark end
    hi = np.maximum.accumulate(t[::-1])[::-1] + SLOPE * g  # capped from the bright end
    w = np.bincount(np.clip(xs, 0, 255).astype(int), minlength=256)
    lut = lo if w @ np.abs(lo - lut) <= w @ np.abs(hi - lut) else hi
    return np.interp(x, g, lut)


def _sat(rgb):
    mx = rgb.max(-1); return (mx - rgb.min(-1)) / np.maximum(mx, 1)


def grade(src, ref):
    """Recolour src can to ref's look: label inks and bare aluminium matched separately (one global match browns the metal)."""
    s, r = np.asarray(src.convert("RGB"), np.float32), np.asarray(ref.convert("RGB"), np.float32)
    As, Ar = np.asarray(src.getchannel("A")) > 200, np.asarray(ref.getchannel("A")) > 200
    m = np.clip((_sat(s) - .15) / .15, 0, 1)  # 1 = label colour, 0 = metal / white ink
    ls, lr, ms, mr = As & (m > .99), Ar & (_sat(r) > .30), As & (m < .01), Ar & (_sat(r) < .15)
    lab, met = s.copy(), s.copy()
    for c in range(3):
        lab[..., c] = _curve(s[..., c], s[..., c][ls], r[..., c][lr])
        met[..., c] = _curve(s[..., c], s[..., c][ms], r[..., c][mr])
    o = Image.fromarray(np.uint8(np.clip(lab * m[..., None] + met * (1 - m[..., None]), 0, 255))).convert("RGBA")
    o.putalpha(src.getchannel("A"))
    return o


def can():
    # v5 (2026-12-03, Jayson): hero = newest 330 mL can instead of the glass; crop the 4000px square to the can
    # v6 (2026-12-03, Jayson "màu lon hơi tối, làm sáng và thật như này" + kit 07 renders): colour-graded to the kit renders,
    # keeping the newest label (kit Peach still prints the old 5.5% ABV)
    for name in LIQUID:
        i = Image.open(CAN_SRC / f"{name}.png")
        i = i.crop(i.getchannel("A").getbbox())
        i.thumbnail((2000, 1600), Image.LANCZOS)  # ~550 ppi at 74 mm, keeps the PDF small
        ref = Image.open(KIT / CAN_REF[name]).convert("RGBA")
        grade(i.convert("RGBA"), ref.crop(ref.getchannel("A").getbbox())).save(A / f"can-{name}.png")


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["can"]:
        can(); sys.exit()
    glass()
    fruit()
    can()
    g = Image.open(A / "glass-peach.png")
    assert g.getchannel("A").getpixel((0, 0)) == 0 and g.getchannel("A").getpixel((g.width // 2, g.height // 2)) > 240
