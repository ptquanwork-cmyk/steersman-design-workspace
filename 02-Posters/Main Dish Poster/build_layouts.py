"""Render the 3 Long Menu layout options from layouts.html.
py -3.12 build_layouts.py           -> exact 600x1200 mm PDFs + 200 dpi JPG + comparison sheet
py -3.12 build_layouts.py preview   -> quick PNGs only
py -3.12 build_layouts.py 7 8       -> only those options, into output/long-menu-flying-food
"""
import sys
from pathlib import Path

import fitz
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
OUT = HERE / "output" / "long-menu-6-options"
URL = (HERE / "layouts.html").as_uri()
NAMES = {1: "Zigzag-Sticker", 2: "Giant-Type", 3: "Ribbon-Stack", 4: "Crunch-Burst", 5: "Diner-Table", 6: "Retail-Promo",
         7: "Flying-Everywhere", 8: "Up-To-The-Sky", 9: "Clean-Pop", 10: "Clean-Split",
         11: "Ribbon-Stack-Flying", 12: "Crunch-Flying", 13: "Diner-Flying"}
MM = 72 / 25.4


def load(page, query):
    page.goto(f"{URL}?{query}", wait_until="networkidle")
    page.evaluate("document.fonts.ready")


if __name__ == "__main__":
    only = [int(a) for a in sys.argv[1:] if a.isdigit()]
    if only:
        OUT = HERE / "output" / "long-menu-flying-food"
        NAMES = {v: NAMES[v] for v in only}
    else:
        NAMES = {v: n for v, n in NAMES.items() if v <= 6}
    OUT.mkdir(parents=True, exist_ok=True)
    preview = "preview" in sys.argv[1:]
    thumbs = []
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")  # bundled chromium not installed
        page = b.new_page()
        for v, name in NAMES.items():
            stem = OUT / f"Steersman-Long-Menu-Option-{v}-{name}-60x120cm"
            if preview:
                page.set_viewport_size({"width": 900, "height": 1800})
                load(page, f"v={v}&px=900")
                page.screenshot(path=str(OUT / f"_preview-{v}.png"))
                thumbs.append(OUT / f"_preview-{v}.png")
                continue
            load(page, f"v={v}")
            raw = stem.with_suffix(".raw.pdf")
            page.pdf(path=str(raw), width="600mm", height="1200mm", print_background=True, prefer_css_page_size=True,
                     margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
            d = fitz.open(raw)
            d[0].set_mediabox(fitz.Rect(0, 0, 600 * MM, 1200 * MM))  # Chromium rounds to whole px
            d.save(stem.with_name(stem.name + "-PRINT.pdf"))
            jpg = stem.with_name(stem.name + "-200dpi.jpg")
            d[0].get_pixmap(dpi=200).save(jpg, jpg_quality=95)
            d.close()
            raw.unlink()
            thumbs.append(jpg)
        b.close()
    Image.MAX_IMAGE_PIXELS = None
    ims = [Image.open(t).convert("RGB").resize((900, 1800), Image.LANCZOS) for t in thumbs]
    cols = min(3, len(ims)); rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (920 * cols + 20, rows * 1840 + 40), (235, 235, 235))
    for i, im in enumerate(ims):
        sheet.paste(im, (20 + i % cols * 920, 40 + i // cols * 1840))
    sheet.save(OUT / ("_compare.jpg" if preview else "Steersman-Long-Menu-Options-" + "-".join(map(str, NAMES)) + "-Compare.jpg"), quality=90)
    print("done", OUT)
