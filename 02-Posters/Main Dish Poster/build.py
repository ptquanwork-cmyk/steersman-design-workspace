"""Render poster.html -> print PDF (vector text/logo, full-res photos) + social PNGs.
Run: py -3.12 build.py [preview]
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
OUT = HERE / "output"
URL = (HERE / "poster.html").as_uri()

SOCIAL = {  # name: (mode, width px, height px)
    "Steersman-Main-Dish-IG-Story-1080x1920.png": ("story", 1080, 1920),
    "Steersman-Main-Dish-IG-Post-1-Karaage-1080x1080.png": ("sq1", 1080, 1080),
    "Steersman-Main-Dish-IG-Post-2-Sausage-1080x1080.png": ("sq2", 1080, 1080),
}


PDF = OUT / "Steersman-Main-Dish-Poster-60x120cm-PRINT.pdf"
MM = 72 / 25.4


def fix_print_pdf():
    """Chromium rounds the page to whole CSS px (600.03 x 1200.15 mm); print shop needs it exact.
    Also writes a 200 dpi JPG fallback for shops that can't take PDF."""
    import fitz
    tmp = PDF.with_suffix(".raw.pdf")
    PDF.replace(tmp)
    d = fitz.open(tmp)
    d[0].set_mediabox(fitz.Rect(0, 0, 600 * MM, 1200 * MM))  # trims 0.15 mm of flat background
    d.save(PDF)
    d[0].get_pixmap(dpi=200).save(OUT / "Steersman-Main-Dish-Poster-60x120cm-200dpi.jpg", jpg_quality=95)
    d.close()
    tmp.unlink()


def shot(page, mode, w, h, out):
    page.set_viewport_size({"width": w, "height": h})
    page.goto(f"{URL}?px={w}&mode={mode}", wait_until="networkidle")
    page.evaluate("document.fonts.ready")
    page.screenshot(path=str(out), clip={"x": 0, "y": 0, "width": w, "height": h})
    from PIL import Image
    im = Image.open(out)
    if im.width != w:  # rendered at 2x: Lanczos down to exact IG size, crisper than a 1x render
        im.convert("RGB").resize((w, h), Image.LANCZOS).save(out)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        if sys.argv[1:] == ["preview"]:
            page = b.new_page(device_scale_factor=1)
            shot(page, "poster", 900, 1800, OUT / "_preview-poster.png")
            for name, (mode, w, h) in SOCIAL.items():
                shot(page, mode, w, h, OUT / f"_preview-{mode}.png")
        else:
            page = b.new_page(device_scale_factor=1)
            page.goto(URL, wait_until="networkidle")
            page.evaluate("document.fonts.ready")
            page.pdf(path=str(PDF),
                     width="600mm", height="1200mm", print_background=True,
                     margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
                     prefer_css_page_size=True)
            fix_print_pdf()
            page = b.new_page(device_scale_factor=2)  # 2x supersample, downsized by IG anyway
            for name, (mode, w, h) in SOCIAL.items():
                shot(page, mode, w, h, OUT / name)
        b.close()
    print("done")
