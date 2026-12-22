"""Wednesday Wine & Dine -> out/Wine-Dine-{post,story}.png (+ -notext).
Two passes so one grade covers every photo layer: render the scene (2x), grade it here, render the type on top.
Run: py -3.12 work/prep.py (when cut-outs change), then py -3.12 build.py
"""
from pathlib import Path

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
from scipy import ndimage

HERE = Path(__file__).parent
OUT = HERE / "out"
SIZES = {"post": (1080, 1350), "story": (1080, 1920)}


def grade(path):
    """one look for everything: soft S-curve, warm highlights / neutral-cool shadows, matte blacks, vignette, fine grain"""
    x = np.asarray(Image.open(path).convert("RGB")).astype(np.float32) / 255
    h, w, _ = x.shape
    lum = x @ np.array([.2126, .7152, .0722], np.float32)
    s = lum + 0.10 * np.sin(2 * np.pi * lum) * (lum > .08)          # gentle S, leaves deep blacks alone
    x = x * (s / np.maximum(lum, 1e-4))[..., None]
    hi = np.clip((lum - .35) / .65, 0, 1)[..., None]
    x = x * (1 + hi * np.array([.04, .01, -.05])) * (1 + (1 - hi) * np.array([-.01, 0, .02]))
    x = .018 + x * (1 - .018)                                          # matte black
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r2 = ((xx - w / 2) / (w * .62)) ** 2 + ((yy - h * .55) / (h * .62)) ** 2
    x = x * (1 - .22 * np.clip(r2, 0, 1.6) ** 1.6)[..., None]   # softer: keep the food bright
    rng = np.random.default_rng(7)
    g = ndimage.gaussian_filter(rng.normal(0, 1, (h, w)).astype(np.float32), .6) * .011
    x = x + g[..., None]
    Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)).save(path)


def sharp_down(src, dst, size):
    im = Image.open(src).convert("RGB").resize(size, Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    lum = a.mean(2)
    a = a + .35 * (lum - ndimage.gaussian_filter(lum, .9))[..., None]
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(dst)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    page_url = (HERE / "wine-dine.html").as_uri()
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        for f, (w, h) in SIZES.items():
            page = b.new_page(device_scale_factor=2, viewport={"width": w, "height": h})
            scene = OUT / f"_scene-{f}@2x.png"
            page.goto(f"{page_url}?f={f}&layer=scene", wait_until="networkidle")
            page.screenshot(path=str(scene), clip={"x": 0, "y": 0, "width": w, "height": h})
            grade(scene)
            sharp_down(scene, OUT / f"Wine-Dine-{f}-notext.png", (w, h))
            page.goto(f"{page_url}?f={f}&layer=text&bg={scene.name and 'out/' + scene.name}", wait_until="networkidle")
            page.evaluate("document.fonts.ready")
            full = OUT / f"_full-{f}@2x.png"
            page.screenshot(path=str(full), clip={"x": 0, "y": 0, "width": w, "height": h})
            Image.open(full).convert("RGB").resize((w, h), Image.LANCZOS).save(OUT / f"Wine-Dine-{f}.png")
            page.close()
        b.close()
    print("done")
