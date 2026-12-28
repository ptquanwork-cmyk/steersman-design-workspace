"""Brand-kit A5 hard soda menu + price + Last Hope logo. Edits the vector PDF in place (EN = p1, VI = p3)."""
from pathlib import Path
import fitz

HERE = Path(__file__).parent
KIT = HERE.parents[1] / "01-Elements/Package to understand Steerman/Steersman-Marketing-Brand-Kit-2026-10-06"
FONT = str(KIT / "09-Fonts-and-Logos/Fonts/Core/BricolageGrotesque-SemiBold.ttf")
PRICE = {"Peach": "90,000đ", "Tropical Punch": "90,000đ", "Mango": "90,000đ", "Pink Guava": "90,000đ"}
RIGHT, SIZE, HORIZON = 388.56, 20, (0, 0x3C / 255, 0x71 / 255)  # RIGHT = end of the row divider
LOGO = fitz.Rect(390.56 - 76, 65, 390.56, 141)  # right edge = wordmark/footer margin

doc = fitz.open(KIT / "02-Menu-A5-A6-No-Prices/Steersman-Menu-A5-EN-VI.pdf")
doc.select([0, 2])
font = fitz.Font(fontfile=FONT)
for page, lang in zip(doc, ("EN", "VI")):
    spans = [s for b in page.get_text("dict")["blocks"] for l in b.get("lines", []) for s in l["spans"]]
    rows = {s["text"].strip(): s["origin"][1] for s in spans}
    for name, price in PRICE.items():
        page.insert_text((RIGHT - font.text_length(price, SIZE), rows[name]), price,
                         fontname="price", fontfile=FONT, fontsize=SIZE, color=HORIZON)
    page.insert_image(LOGO, filename=HERE / "assets/last-hope.jpg")
    assert page.get_text().count("90,000đ") == 4, lang
    page.get_pixmap(dpi=400).save(HERE / f"output/Steersman-x-Last-Hope-Hard-Soda-Menu-A5-{lang}.png")
doc.save(HERE / "output/Steersman-x-Last-Hope-Hard-Soda-Menu-A5-148x210mm-EN-VI.pdf", garbage=4, deflate=True)
