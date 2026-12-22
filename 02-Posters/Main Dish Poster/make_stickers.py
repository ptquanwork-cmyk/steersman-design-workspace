"""Sticker treatment for the graded cut-outs: thick white die-cut border + a solid hard shadow
(same canvas, so CSS only has to offset it). Food pixels are untouched.
Run after prep_photos.py:  py -3.12 make_stickers.py
"""
from pathlib import Path

from PIL import Image, ImageFilter

A = Path(__file__).parent / "assets"
JOBS = {  # name: (border as % of width, shadow colour)
    "karaage": (0.011, (5, 28, 44)),     # Anchor shadow on Beacon
    "platter": (0.010, (254, 209, 65)),  # Beacon shadow on Anchor
    "beer-flying-bees": (0.045, (5, 28, 44)),
    "beer-dark-horse": (0.045, (5, 28, 44)),
}


def dilate(alpha, r):
    """Rounded dilation by ~r px: blur + threshold at 1/4 res, then smooth anti-aliased upscale."""
    q = 4
    small = alpha.resize((alpha.width // q, alpha.height // q), Image.LANCZOS)
    small = small.filter(ImageFilter.GaussianBlur(r / q / 1.42)).point(lambda v: 255 if v > 20 else 0)
    big = small.resize(alpha.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.2))
    return big.point(lambda v: max(0, min(255, (v - 128) * 4 + 128)))


for name, (pct, rgb) in JOBS.items():
    food = Image.open(A / f"{name}.png")
    r = round(food.width * pct)
    pad = r * 2
    canvas = Image.new("RGBA", (food.width + 2 * pad, food.height + 2 * pad), (0, 0, 0, 0))
    canvas.paste(food, (pad, pad))
    mask = dilate(canvas.getchannel("A"), r)
    sticker = Image.new("RGBA", canvas.size, (255, 255, 255, 0))
    sticker.putalpha(mask)
    sticker.alpha_composite(canvas)
    sticker.save(A / f"{name}-sticker.png")
    for suffix, col in [("", rgb), ("-anchor", (5, 28, 44)), ("-beacon", (254, 209, 65))]:
        shadow = Image.new("RGBA", canvas.size, col + (0,))
        shadow.putalpha(mask)
        shadow.save(A / f"{name}-hard-shadow{suffix}.png", optimize=True)
    print(name, sticker.size, "border px", r, "pad px", pad)
