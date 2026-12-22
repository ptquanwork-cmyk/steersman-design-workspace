"""Render post.html (style 1: bottles + drum) and photo.html (style 2: low-opacity storefront photo, ref Close Kitchen)
-> IG post (1080x1350) + story (1080x1920) PNGs.
Run: py -3.12 build.py
"""
from pathlib import Path

from PIL import Image, ImageEnhance, ImageOps
from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
OUT = HERE / "output"
ASSETS = HERE / "assets"
PHOTO = HERE.parent / "../01-Elements/Package to understand Steerman/Photo/IMG_5216.JPG"  # storefront at night, full crowd
TOP = 1100  # px of the source cut off the top so the lit sign doesn't fight the type

SIZES = {  # (page, query): (w, h, filename)
    ("post.html", "mode=post"): (1080, 1350, "Steersman-Culture-Day-2411-IG-Post-1080x1350.png"),
    ("post.html", "mode=story"): (1080, 1920, "Steersman-Culture-Day-2411-IG-Story-1080x1920.png"),
    ("post.html", "mode=post&text"): (1080, 1350, "Steersman-Culture-Day-2411-IG-Post-Text-Only-1080x1350.png"),
    ("post.html", "mode=story&text"): (1080, 1920, "Steersman-Culture-Day-2411-IG-Story-Text-Only-1080x1920.png"),
    ("photo.html", "mode=post"): (1080, 1350, "Steersman-Culture-Day-2411-Photo-IG-Post-1080x1350.png"),
    ("photo.html", "mode=story"): (1080, 1920, "Steersman-Culture-Day-2411-Photo-IG-Story-1080x1920.png"),
}


def crop(w, h, name):
    src = ImageOps.exif_transpose(Image.open(PHOTO))
    ch = src.height - TOP
    cw = round(ch * w / h)
    x = (src.width - cw) // 2 + 150
    im = src.crop((x, TOP, x + cw, src.height)).resize((w * 2, h * 2), Image.LANCZOS)
    ImageEnhance.Color(im).enhance(0.8).save(ASSETS / name, quality=92)  # a touch muted, like the ref


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    ASSETS.mkdir(exist_ok=True)
    crop(1080, 1350, "photo-post.jpg")
    crop(1080, 1920, "photo-story.jpg")
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        page = b.new_page(device_scale_factor=2)  # 2x supersample -> Lanczos down, crisper type
        for (html, query), (w, h, name) in SIZES.items():
            page.set_viewport_size({"width": w, "height": h})
            page.goto(f"{(HERE / html).as_uri()}?{query}", wait_until="networkidle")
            page.evaluate("document.fonts.ready")
            out = OUT / name
            page.screenshot(path=str(out), clip={"x": 0, "y": 0, "width": w, "height": h})
            Image.open(out).convert("RGB").resize((w, h), Image.LANCZOS).save(out)
        b.close()
    print("done")
