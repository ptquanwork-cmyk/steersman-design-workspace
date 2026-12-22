"""Render post.html -> IG post (1080x1350) + story (1080x1920) PNGs.
Run: py -3.12 build.py
"""
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
OUT = HERE / "output"
URL = (HERE / "post.html").as_uri()
SIZES = {  # query: (w, h, filename)
    "mode=post": (1080, 1350, "Steersman-Teachers-Day-2011-IG-Post-1080x1350.png"),
    "mode=story": (1080, 1920, "Steersman-Teachers-Day-2011-IG-Story-1080x1920.png"),
    "mode=post&text": (1080, 1350, "Steersman-Teachers-Day-2011-IG-Post-Text-Only-1080x1350.png"),
    "mode=story&text": (1080, 1920, "Steersman-Teachers-Day-2011-IG-Story-Text-Only-1080x1920.png"),
}

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(device_scale_factor=2)  # 2x supersample -> Lanczos down, crisper type
        for query, (w, h, name) in SIZES.items():
            page.set_viewport_size({"width": w, "height": h})
            page.goto(f"{URL}?{query}", wait_until="networkidle")
            page.evaluate("document.fonts.ready")
            out = OUT / name
            page.screenshot(path=str(out), clip={"x": 0, "y": 0, "width": w, "height": h})
            Image.open(out).convert("RGB").resize((w, h), Image.LANCZOS).save(out)
        b.close()
    print("done")
