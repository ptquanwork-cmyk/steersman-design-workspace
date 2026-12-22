"""Tuesday Mega Chicken template components for Canva.
assets/gen-chicken.png (Figma AI, magenta bg) -> components/chicken.png (cutout) + chicken-shadow.png,
logo copy, and preview/ composites (post 1080x1350, story 1080x1920; with / without chicken).
Run: py -3.12 build.py
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

H = Path(__file__).parent
C = H / "components"; P = H / "preview"
C.mkdir(exist_ok=True); P.mkdir(exist_ok=True)
LOGO = H.parent / "../01-Elements/Package to understand Steerman/Steersman-Marketing-Brand-Kit-2026-10-06/09-Fonts-and-Logos/Logos/Logotype/Horizontal Version/PNG/3.Logotype_Horizontal_Anchor.png"
BEACON = (0xFE, 0xD1, 0x41)
# layout in px: logo width/top, chicken width/centre-y. Mirrored in the Canva pages.
LAYOUT = {"post": (1080, 1350, 520, 92, 1000, 760), "story": (1080, 1920, 520, 270, 1040, 1080)}


def cut(src):
    rgb = np.asarray(src.convert("RGB"), np.float32)
    K = np.median(np.concatenate([rgb[:8].reshape(-1, 3), rgb[-8:].reshape(-1, 3)]), 0)
    m = np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1]          # magenta-ness
    t1 = (min(K[0], K[2]) - K[1]) * .72
    a = np.clip((t1 - m) / (t1 - 25), 0, 1)
    fg = np.clip((rgb - (1 - a[..., None]) * K) / np.maximum(a[..., None], .05), 0, 255)
    fg[..., 2] = np.minimum(fg[..., 2], (fg[..., 0] + fg[..., 1]) / 2 + 12)  # pink spill
    a = np.clip((a - .12) / .88, 0, 1)
    # keep only the big blob (drop stray specks): ponytail: bbox of solid alpha, crumbs inside it stay
    ys, xs = np.nonzero(a > .02)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    x = fg[y0:y1, x0:x1] / 255
    x = x + .12 * (x * x * (3 - 2 * x) - x)                         # TVC contrast
    im = Image.fromarray(np.dstack([x * 255, a[y0:y1, x0:x1] * 255]).astype(np.uint8), "RGBA")
    im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
    rgb2, al = im.convert("RGB").filter(ImageFilter.UnsharpMask(2.2, 90, 2)), im.getchannel("A")
    e = np.asarray(rgb2).astype(np.int16); edge = np.asarray(al) < 250
    e[..., 2] = np.where(edge, np.minimum(e[..., 2], e[..., 1] + 2), e[..., 2])  # food never bluer than green
    out = Image.fromarray(e.astype(np.uint8)); out.putalpha(al)
    return out


def shadow(ch):
    pad = 120
    a = Image.new("L", (ch.width + 2 * pad, ch.height + 2 * pad), 0)
    a.paste(ch.getchannel("A"), (pad, pad))
    a = a.filter(ImageFilter.GaussianBlur(40)).point(lambda v: v * .45)
    sh = Image.new("RGBA", a.size, (90, 50, 0, 0)); sh.putalpha(a)        # warm brown, reads on yellow
    return sh, pad


ch = cut(Image.open(H / "assets/gen-chicken.png"))
ch.save(C / "chicken.png")
sh, pad = shadow(ch)
sh.save(C / "chicken-shadow.png")
logo = Image.open(LOGO).convert("RGBA"); logo = logo.crop(logo.getbbox())
logo.save(C / "logo-anchor.png")
print("chicken", ch.size, "shadow", sh.size, "logo", logo.size)

for name, (W, Hh, lw, ly, cw, cy) in LAYOUT.items():
    for with_ch in (False, True):
        bg = Image.new("RGBA", (W, Hh), BEACON + (255,))
        if with_ch:
            s = cw / ch.width
            c2 = ch.resize((cw, round(ch.height * s)), Image.LANCZOS)
            s2 = sh.resize((round(sh.width * s), round(sh.height * s)), Image.LANCZOS)
            x, y = (W - cw) // 2, cy - c2.height // 2
            bg.alpha_composite(s2, (x - round(pad * s) + 18, y - round(pad * s) + 34))
            bg.alpha_composite(c2, (x, y))
        l2 = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)
        bg.alpha_composite(l2, ((W - lw) // 2, ly))
        bg.convert("RGB").save(P / f"{name}-{'chicken' if with_ch else 'blank'}.png")
assert Image.open(P / "post-blank.png").getpixel((5, 1300)) == BEACON  # flat exact brand bg
