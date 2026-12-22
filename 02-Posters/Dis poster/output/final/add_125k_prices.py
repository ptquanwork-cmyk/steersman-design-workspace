"""Add prices to the final A5 craft beer and hard soda posters.

The source pages are retained as PDF content. Only four text overlays per page
are added, centered above the existing blank price lines.
"""

from io import BytesIO
from pathlib import Path

import pdfplumber
from pypdf import PdfReader, PdfWriter, PageObject, Transformation
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A5
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
HARD_SOURCE = Path("C:/Users/quanp/Downloads/Hard Sodas Poster A5.pdf")
CRAFT_SOURCE = ROOT / "output/craft-beer-menu/Steersman-Craft-Beer-A5-EN-VI (3).pdf"
PAGE_W, PAGE_H = A5

pdfmetrics.registerFont(
    TTFont("PTSerifBold", str(ROOT / "output/craft-beer-menu/assets/PTSerif-Bold.ttf"))
)
pdfmetrics.registerFont(TTFont("NotoSerifBold", str(OUT / "NotoSerif-Bold.ttf")))


def price_overlay(word_positions, source_width, source_height, is_hard, language):
    """Return one A5 overlay page containing only four price strings."""
    sx, sy = PAGE_W / source_width, PAGE_H / source_height
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=A5)
    c.setFillColor(HexColor("#252b31"))
    font = "PTSerifBold" if language == "en" else "NotoSerifBold"
    value = "125,000 VND" if language == "en" else "125.000đ"
    for row_index, word in enumerate(sorted(word_positions, key=lambda w: w["top"])):
        right_side = row_index % 2 == 0
        if is_hard:
            center_x = (900 if right_side else 345) * sx
        else:
            center_x = 322 if right_side else 145.5
        # Match the existing "330 ml" text line while keeping the underline.
        baseline_from_top = (word["top"] + word["size"] * 0.75) * sy - 1.3
        size = 12.0
        c.setFont(font, size)
        c.drawCentredString(center_x, PAGE_H - baseline_from_top, value)
    c.showPage()
    c.save()
    buf.seek(0)
    return PdfReader(buf).pages[0]


def build(source, destination, is_hard):
    reader = PdfReader(source)
    assert len(reader.pages) == 2, f"Expected English and Vietnamese pages: {source}"
    writer = PdfWriter()
    with pdfplumber.open(source) as extracted:
        for index, (page, text_page) in enumerate(zip(reader.pages, extracted.pages)):
            words = [
                w for w in text_page.extract_words(extra_attrs=["size"])
                if w["text"] == "330"
            ]
            assert len(words) == 4, f"Expected four price positions on page {index + 1}"
            sw, sh = float(page.mediabox.width), float(page.mediabox.height)
            if is_hard:
                target = writer.add_blank_page(width=PAGE_W, height=PAGE_H)
                target.merge_transformed_page(
                    page, Transformation().scale(PAGE_W / sw, PAGE_H / sh)
                )
            else:
                writer.add_page(page)
                target = writer.pages[-1]
            target.merge_page(
                price_overlay(words, sw, sh, is_hard, "en" if index == 0 else "vi")
            )
    writer.add_metadata({
        "/Title": ("Steersman Hard Sodas" if is_hard else "Steersman Craft Beer") + " - A5 EN/VI - 125k",
        "/Author": "Steersman Brewery",
    })
    with destination.open("wb") as stream:
        writer.write(stream)
    print(destination)


if __name__ == "__main__":
    build(CRAFT_SOURCE, OUT / "Steersman-Craft-Beer-A5-EN-VI-125k.pdf", False)
    build(HARD_SOURCE, OUT / "Steersman-Hard-Sodas-A5-EN-VI-125k.pdf", True)
