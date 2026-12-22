"""poster.html -> output/ exact A4 210x297 mm print PDF (no bleed/marks) + PNG.
Run: py -3.12 prep.py (once) ; py -3.12 build.py
"""
from pathlib import Path
import fitz
from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
OUT = HERE / "output"
NAME = "Mayflower-x-Steersman-Hard-Soda-Poster"

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")  # bundled chromium missing on this machine
        page = b.new_page(device_scale_factor=1, viewport={"width": 794, "height": 1123})
        page.goto((HERE / "poster.html").as_uri(), wait_until="networkidle")
        page.evaluate("document.fonts.ready")
        # print-shop safe zone: every text block >= 5 mm inside the trim
        mm = 96 / 25.4
        bad = page.evaluate("""m => [...document.querySelectorAll('h1,h2,.sub,.tags,.col p,.price,.foot,.warn,.lock')].filter(e => {
            const r = e.getBoundingClientRect(), t = [...e.getClientRects()];
            const range = document.createRange(); range.selectNodeContents(e); const q = range.getBoundingClientRect();
            return q.left < 5*m || q.right > innerWidth - 5*m || q.bottom > innerHeight - 5*m }).map(e => e.className || e.tagName)""", mm)
        assert not bad, f"text inside 5 mm of trim: {bad}"
        pdf = OUT / f"{NAME}-A4-210x297mm.pdf"
        page.pdf(path=str(pdf), width="210mm", height="297mm", print_background=True)
        d = fitz.open(pdf)
        assert len(d) == 1, len(d)
        pg, MM = d[0], 72 / 25.4
        top = pg.mediabox.y1  # Chrome rounds the page; keep top-left, trim to exact A4 (print-shop rule)
        pg.set_mediabox(fitz.Rect(0, top - 297 * MM, 210 * MM, top))
        assert (round(pg.rect.width / MM, 1), round(pg.rect.height / MM, 1)) == (210, 297), pg.rect
        d.saveIncr()
        pg.get_pixmap(dpi=200).save(OUT / f"{NAME}-A4.png")
        pg.get_pixmap(dpi=70).save(HERE / "preview.png")
        b.close()
    print("ok 210x297mm")
