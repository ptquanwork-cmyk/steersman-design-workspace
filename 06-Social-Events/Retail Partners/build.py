"""Render post.html -> output/ 2 IG carousel slides (1080x1350 PNG) + both as a 2-page PDF.
Run: py -3.12 prep.py (once) ; py -3.12 compose.py ; py -3.12 build.py
"""
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
OUT = HERE / "output"
SLIDES = {"1": "Steersman-Retail-Partners-1-Find-Us-1080x1350.png", "2": "Steersman-Retail-Partners-2-Store-List-1080x1350.png"}

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")  # bundled chromium missing on this machine
        page = b.new_page(device_scale_factor=2, viewport={"width": 1080, "height": 1350})
        for s, name in SLIDES.items():
            page.goto(f"{(HERE / 'post.html').as_uri()}?s={s}", wait_until="networkidle")
            page.evaluate("document.fonts.ready")
            # store list must fit its card: no column may overflow
            assert page.evaluate("[...document.querySelectorAll('#s2 .col')].every(c => c.scrollHeight <= c.clientHeight + 1)"), "list overflows"
            out = OUT / name
            page.screenshot(path=str(out))
            Image.open(out).convert("RGB").resize((1080, 1350), Image.LANCZOS).save(out)
        # 2-page PDF, live text + embedded images (Chrome print)
        page.goto(f"{(HERE / 'post.html').as_uri()}?s=all", wait_until="networkidle")
        page.evaluate("document.fonts.ready")
        page.emulate_media(media="screen")
        page.pdf(path=str(OUT / "Steersman-Retail-Partners-1080x1350.pdf"), prefer_css_page_size=True, print_background=True)
        b.close()
    print("done")
