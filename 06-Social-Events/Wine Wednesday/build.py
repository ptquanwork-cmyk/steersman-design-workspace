"""Wednesday Wine & Dine IG carousel -> out/*.png (1080x1350).
1 overview (real photo, glasses -> wine via work/hero.py), 2 cold cut, 3 cheese platter, 4 wines (Figma AI, ai/wine-v2.png).
Run: py -3.12 work/hero.py   (only when the photo fix changes)
     py -3.12 build.py
"""
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
OUT = HERE / "out"
NAMES = {1: "1-overview", 2: "2-cold-cut", 3: "3-cheese-platter", 4: "4-wine"}

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        page = b.new_page(device_scale_factor=2, viewport={"width": 1080, "height": 1350})
        for s, name in NAMES.items():
            for text, suffix in (("1", ""), ("0", "-notext")):
                page.goto(f"{(HERE / 'carousel.html').as_uri()}?s={s}&text={text}", wait_until="networkidle")
                page.evaluate("document.fonts.ready")
                out = OUT / f"Wine-Dine-{name}{suffix}.png"
                page.screenshot(path=str(out), clip={"x": 0, "y": 0, "width": 1080, "height": 1350})
                Image.open(out).convert("RGB").resize((1080, 1350), Image.LANCZOS).save(out)
        b.close()
    print("done")
