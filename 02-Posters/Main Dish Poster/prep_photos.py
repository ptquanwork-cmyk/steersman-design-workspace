"""Crop, colour-grade and sharpen the real food photos for the main-dish poster.

No generative AI: only levels / contrast / vibrance / warmth / unsharp-mask and a
Lanczos upscale, so the food texture stays exactly as shot.
Run: py -3.12 prep_photos.py
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

SRC = Path(__file__).parent.parent / "../01-Elements/Food Photos - Menu 2026 October"
OUT = Path(__file__).parent / "assets"

HEROES = {  # name: (source file, upscale factor) -> ~200 ppi at poster size
    "karaage": ("Main - Fried Karaage - Feaster.png", 1.5),
    "platter": ("Main - Sausage Platter.png", 1.4),
}
PORTHOLES = {  # name: (source file, centre x, centre y, square size) in source px
    "traditional": ("Main - Traditional Sausage.png", 1720, 1000, 1160),
    "spiced": ("Main - Spiced Sausages.png", 2360, 1080, 1040),
    "smoked": ("Main - Smoked Sausages.png", 1960, 1020, 1040),
}


def bleed_edges(rgb, a):
    """Fill transparent pixels with nearby food colour so filters don't halo the cut edge."""
    w = a[..., None]
    prem = Image.fromarray(np.uint8(np.clip(rgb * w, 0, 255)))
    acc = Image.fromarray(np.uint8(a * 255))
    blur_p = np.asarray(prem.filter(ImageFilter.GaussianBlur(24)), np.float32)
    blur_a = np.asarray(acc.filter(ImageFilter.GaussianBlur(24)), np.float32)[..., None] / 255
    fill = blur_p / np.maximum(blur_a, 1e-3)
    return np.where(w > 0.5, rgb, fill)


def grade(rgb, a):
    x = rgb / 255.0
    lum = x @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    lo, hi = np.percentile(lum[a > 0.9], [0.4, 99.6])
    lo, hi = lo * 0.5, hi + (1 - hi) * 0.5          # partial levels stretch, keeps highlights
    x = (x - lo) / (hi - lo)
    x = np.clip(x, 0, 1)
    x = x + 0.12 * (x * x * (3 - 2 * x) - x)          # gentle S-curve
    mean = x.mean(-1, keepdims=True)
    sat = x.max(-1, keepdims=True) - x.min(-1, keepdims=True)
    x = mean + (x - mean) * (1 + 0.16 * (1 - sat))    # vibrance: lifts dull tones, spares saturated
    x = x * np.array([1.012, 1.0, 0.985], np.float32)  # a touch warmer, appetising
    return np.clip(x * 255, 0, 255)


def process(img, scale):
    arr = np.asarray(img.convert("RGBA"), np.float32)
    rgb, a = arr[..., :3], arr[..., 3] / 255.0
    rgb = grade(bleed_edges(rgb, a), a)
    im = Image.fromarray(np.uint8(rgb))
    im = im.filter(ImageFilter.UnsharpMask(radius=40, percent=14, threshold=0))   # clarity
    alpha = img.getchannel("A")
    if scale != 1:
        size = (round(im.width * scale), round(im.height * scale))
        im, alpha = im.resize(size, Image.LANCZOS), alpha.resize(size, Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=2.0, percent=70, threshold=2))   # detail
    im.putalpha(alpha)
    return im


def shadow(alpha, scale=0.25, blur=18):
    """Low-res soft shadow from the cut-out silhouette (it is blurred, so res doesn't matter)."""
    small = alpha.resize((round(alpha.width * scale), round(alpha.height * scale)), Image.LANCZOS)
    pad = blur * 3
    canvas = Image.new("L", (small.width + 2 * pad, small.height + 2 * pad), 0)
    canvas.paste(small, (pad, pad))
    sh = canvas.filter(ImageFilter.GaussianBlur(blur))
    out = Image.new("RGBA", sh.size, (0, 0, 0, 0))
    out.putalpha(sh)
    return out, pad / scale  # pad in full-res px, so HTML can position it


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, (f, scale) in HEROES.items():
        src = Image.open(SRC / f)
        src = src.crop(src.getchannel("A").getbbox())
        im = process(src, scale)
        im.save(OUT / f"{name}.png", optimize=False)
        sh, pad = shadow(src.getchannel("A"))
        sh.save(OUT / f"{name}-shadow.png")
        print(name, im.size, "shadow pad(src px)", pad, "src", src.size)
    for name, (f, cx, cy, s) in PORTHOLES.items():
        src = Image.open(SRC / f).crop((cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2))
        im = process(src, 1400 / s)
        bg = Image.new("RGB", im.size, (60, 30, 15))  # porthole is fully covered; flatten to JPEG
        bg.paste(im, mask=im.getchannel("A"))
        bg.save(OUT / f"{name}.jpg", quality=95, subsampling=0)
        print(name, bg.size)
