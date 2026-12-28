"""A4 + A5 hard soda menu (new cans) + price + Last Hope logo. Patches ../Hard Soda Menu/output, so build that first.   py -3.12 build_a4.py"""
from pathlib import Path
import fitz

HERE = Path(__file__).parent
FONT = str(HERE.parents[1] / "02-Posters/Dis poster/output/craft-beer-menu/assets/PTSerif-Google-Bold.ttf")  # same face as "330 ml"
PRICE, SIZE, DARK = "90,000đ", 17, (.141, .153, .176)
LOGO = fitz.Rect(42.4, 28.6, 126.4, 112.6)  # left text margin; centred on the round badge opposite

for lang in ("EN", "VI"):
    doc = fitz.open(HERE.parent / f"Hard Soda Menu/output/Steersman-Hard-Soda-Menu-A4-210x297mm-{lang}.pdf")
    page = doc[0]
    size = page.rect
    spans = [s for b in page.get_text("dict")["blocks"] for l in b.get("lines", []) for s in l["spans"]]
    rows = [s["origin"] for s in spans if "330 ml" in s["text"]]
    assert len(rows) == 4, rows
    for x, y in rows:  # the printed rule ends 179 pt after "330 ml" starts; the price closes it
        page.insert_text((x + 184, y + 1), PRICE, fontname="price", fontfile=FONT, fontsize=SIZE, color=DARK)
    page.insert_image(LOGO, filename=HERE / "assets/last-hope.jpg")
    assert page.get_text().count(PRICE) == 4 and page.rect == size
    out = HERE / f"output/Steersman-x-Last-Hope-Hard-Soda-Menu-A4-210x297mm-{lang}.pdf"
    doc.set_metadata({"title": f"Steersman x Last Hope Hard Soda Menu {lang}", "author": "Steersman Brewery"})
    doc.save(out, garbage=4, deflate=True)
    fitz.open(out)[0].get_pixmap(dpi=200).save(out.with_suffix(".png"))

    # A5: the A4 at 69% on matching paper colour, so the tagline sits 5 mm from the trim (a straight 70.5% leaves 2 mm)
    mm = 72 / 25.4
    a5 = fitz.open()
    page = a5.new_page(width=148 * mm, height=210 * mm)
    page.draw_rect(page.rect, color=None, fill=(253 / 255, 253 / 255, 251 / 255))
    x, y = (148 - 210 * .69) / 2, 1.8
    page.show_pdf_page(fitz.Rect(x * mm, y * mm, (x + 210 * .69) * mm, (y + 297 * .69) * mm), fitz.open(out), 0)
    assert page.get_text().count(PRICE) == 4
    out = HERE / f"output/Steersman-x-Last-Hope-Hard-Soda-Menu-A5-148x210mm-{lang}.pdf"
    a5.set_metadata({"title": f"Steersman x Last Hope Hard Soda Menu A5 {lang}", "author": "Steersman Brewery"})
    a5.save(out, garbage=4, deflate=True)
    fitz.open(out)[0].get_pixmap(dpi=300).save(out.with_suffix(".png"))
