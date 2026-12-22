"""Render poster.html -> output/ print PDFs per poster x language: exact A3 297x420 mm and A4 210x297 mm
(no bleed/marks; A4 = the A3 page scaled, same ratio) + A3 PNG preview.
Run: py -3.12 prep.py (once) ; py -3.12 compose.py ; py -3.12 build.py [soda beer beer-gold]
"""
import sys
from pathlib import Path
import fitz
sys.stdout.reconfigure(encoding="utf-8")  # folder name "Tiếng Việt" on a cp1258 console
from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
OUT = HERE / "output"
NAMES = {"soda": "Steersman-Hard-Soda-Mart-Poster", "beer": "Steersman-Craft-Beer-Mart-Poster",
         "beer-gold": "Steersman-Craft-Beer-Mart-Poster-option-gold"}
LANGS = ("vi", "en")

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    keys = sys.argv[1:] or list(NAMES)
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")  # bundled chromium missing on this machine
        page = b.new_page(device_scale_factor=2, viewport={"width": 1123, "height": 1588})
        for k, l in [(k, l) for k in keys for l in LANGS]:
            name = f"{NAMES[k]}-{l.upper()}"
            page.goto(f"{(HERE / 'poster.html').as_uri()}?p={k}&l={l}", wait_until="networkidle")
            page.evaluate("document.fonts.ready")
            # nothing may spill past the trim: pills, footer and badge stay inside the page
            bad = page.evaluate("""[...document.querySelectorAll('.name,.foot,.badge,h1,.sub,.tag')].filter(e => {
                const r = e.getBoundingClientRect(); return r.left < 0 || r.right > innerWidth + .5 || r.bottom > innerHeight + .5 }).map(e => e.className || e.tagName)""")
            assert not bad, f"{k}: off page {bad}"
            # client 2026-12-12: one-line headline must clear the badge; the bigger name pills must not touch
            hit = page.evaluate("""(() => { const r = e => e.getBoundingClientRect(), o = (a, b) => a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom;
                const p = [...document.querySelectorAll('.name')].map(r), h = r(document.querySelector('h1')), b = r(document.querySelector('.badge svg'));
                return { pills: p.some((a, i) => p.some((c, j) => i < j && o(a, c))), head: o(h, b) || o(h, r(document.querySelector('.logo'))) } })()""")
            assert not hit["pills"] and not hit["head"], f"{k}: overlap {hit}"
            page.emulate_media(media="screen")
            pdf = OUT / f"{name}-A3-297x420mm.pdf"
            page.pdf(path=str(pdf), width="297mm", height="420mm", print_background=True)
            d = fitz.open(pdf)
            assert len(d) == 1, (k, len(d))
            pg, MM = d[0], 72 / 25.4
            top = pg.mediabox.y1  # Chrome rounds the page (420.2); keep top-left, trim to exact A3 (print-shop rule)
            pg.set_mediabox(fitz.Rect(0, top - 420 * MM, 297 * MM, top))
            assert (round(pg.rect.width / MM, 1), round(pg.rect.height / MM, 1)) == (297, 420), pg.rect
            pg.get_pixmap(dpi=110).save(OUT / f"{name}-preview.png")
            # no soft masks / masked images: phone PDF viewers render them as dark boxes (client 2026-12-12)
            soft = [x for x in range(1, d.xref_length()) if "/SMask <<" in d.xref_object(x) or "/S /Luminosity" in d.xref_object(x)]
            assert not soft and not any(im[1] for im in pg.get_images(full=True)), f"{name}: soft mask {soft}"
            d.saveIncr()
            a4 = fitz.open()  # A4 = same artwork scaled 210/297 (vector type stays vector)
            a4.new_page(width=210 * MM, height=297 * MM).show_pdf_page(fitz.Rect(0, 0, 210 * MM, 297 * MM), d, 0)
            assert (round(a4[0].rect.width / MM, 1), round(a4[0].rect.height / MM, 1)) == (210, 297)
            a4.save(OUT / f"{name}-A4-210x297mm.pdf", garbage=3, deflate=True)
            print(name, "ok A3 297x420 + A4 210x297")
        b.close()
    # client hand-off: one folder, a set per language (2026-12-13 "2 ver anh việt vào 1 folder"): per poster
    # 1 JPG (A3) + 1 PDF (page 1 A3, page 2 A4). Gold beer option stays in output/ only.
    import shutil
    PACK = HERE / "Steersman Mart Posters"
    shutil.rmtree(PACK, ignore_errors=True)
    for l, folder in (("vi", "Tiếng Việt"), ("en", "English")):
        (PACK / folder).mkdir(parents=True)
        for k, title in (("soda", "Steersman-Hard-Soda-Poster"), ("beer", "Steersman-Craft-Beer-Poster")):
            d = fitz.open()
            for size in ("A3-297x420mm", "A4-210x297mm"):
                d.insert_pdf(fitz.open(OUT / f"{NAMES[k]}-{l.upper()}-{size}.pdf"))
            f = PACK / folder / f"{title}-{l.upper()}"
            d.save(f.with_suffix(".pdf"), garbage=4, deflate=True)  # 4 = merge the identical scene images
            d[0].get_pixmap(dpi=150).pil_save(f.with_suffix(".jpg"), quality=92, optimize=True)
            print("packed", folder, title, len(d), "pages")
    shutil.make_archive(str(PACK), "zip", HERE, PACK.name)
