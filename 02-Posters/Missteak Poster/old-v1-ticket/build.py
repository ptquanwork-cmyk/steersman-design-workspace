# Missteak x Steersman A5 poster: poster.html -> exact 148x210 mm PDF + 300 dpi PNG. py -3.12 build.py
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
KIT = HERE.parent / "../01-Elements/Package to understand Steerman/Steersman-Marketing-Brand-Kit-2026-10-06"
SUBS = {
    "LOGO_SS": KIT / "09-Fonts-and-Logos/Logos/Logotype/Horizontal Version/PNG/2.Logotype_Horizontal_White.png",
    "BEER_BEES": HERE.parent / "Vietnom Collab/assets/bottle.png",  # same retouched bottle as the Vietnom poster
}
html = (HERE / "poster.html").read_text(encoding="utf-8")
for k, p in SUBS.items():
    html = html.replace(k, p.as_uri())
page_file = HERE / "_render.html"
page_file.write_text(html, encoding="utf-8")

OUT = HERE / "output"; OUT.mkdir(exist_ok=True)
name = "Missteak-x-Steersman_Flying-Bees_A5-148x210mm"
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": 560, "height": 794}, device_scale_factor=300 / 96)
    pg.goto(page_file.as_uri(), wait_until="networkidle")
    pg.evaluate("document.fonts.ready")
    pg.screenshot(path=OUT / f"{name}.png", clip={"x": 0, "y": 0, "width": 148 / 25.4 * 96, "height": 210 / 25.4 * 96})
    pg.pdf(path=OUT / f"{name}.pdf", width="148mm", height="210mm", print_background=True)
    b.close()
page_file.unlink()

# Chrome rounds the page to whole points (148.17x210.23); the shop needs exact A5, so trim the box.
import fitz
pdf = OUT / f"{name}.pdf"
d = fitz.open(pdf)
pw, ph = 148 / 25.4 * 72, 210 / 25.4 * 72
d[0].set_mediabox(fitz.Rect(0, d[0].rect.height - ph, pw, d[0].rect.height))
d.save(pdf, incremental=True, encryption=0)
r = fitz.open(pdf)[0].rect
assert abs(r.width / 72 * 25.4 - 148) < .01 and abs(r.height / 72 * 25.4 - 210) < .01, r
print("done", OUT)
