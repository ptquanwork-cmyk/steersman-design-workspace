"""Editable-in-Canva export (no Canva connector needed): one vector PDF per format, text stays live
(Bricolage/Commissioner embedded), logos/ink art/blob stay separate elements. Drag the PDF into Canva -> Upload -> click it.
Run: py -3.12 canva_pdf.py [poster|teaser]   -> out/canva/<name>.pdf
"""
import sys
import fitz
from playwright.sync_api import sync_playwright
from build import FMT, PAGES, H

html, prefix, fmts, *q = PAGES[sys.argv[1] if len(sys.argv) > 1 else "poster"]
out = H / "out" / "canva"; out.mkdir(exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", args=["--allow-file-access-from-files"])
    for f in fmts:
        w, h, name = FMT[f]
        pg = b.new_page(viewport={"width": w, "height": h})
        pg.goto(f"{(H / html).as_uri()}?f={f}{''.join(q)}"); pg.wait_for_selector("body[data-ready]")
        o = out / f"{prefix}-{name}.pdf"
        pg.add_style_tag(content="html,body{overflow:hidden!important}")  # art bleeding off-canvas (fb tower) made a page 2
        pg.pdf(path=o, width=f"{w}px", height=f"{h}px", print_background=True, page_ranges="1",
               margin={k: "0" for k in ("top", "right", "bottom", "left")})
        pg.close()
        d = fitz.open(o)  # self-check: exactly one page, live text present, brand fonts embedded
        assert d.page_count == 1, (o.name, d.page_count)
        assert "TAKE" in d[0].get_text(), o.name
        fonts = sorted({x[3].split("+")[-1] for x in d[0].get_fonts()})
        print(o.name, d[0].rect, fonts)
    b.close()
