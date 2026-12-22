"""Build the two-page A5 craft beer menu from the approved layout.

Bottle images are inserted from the supplied source files with their original
aspect ratios. Decorative ingredients are the only AI-generated artwork.
"""

from pathlib import Path
from PIL import Image
from reportlab.lib.pagesizes import A5
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
SOURCES = ROOT / "Package to understand Steerman"
VIRTUAL_W, VIRTUAL_H = 1270, 1800
PAPER_W, PAPER_H = A5
DARK = HexColor("#20242a")
GOLD = HexColor("#c29a42")
LINE = HexColor("#d8bc76")

pdfmetrics.registerFont(TTFont("Bronco", str(SOURCES / "Bronco.ttf")))
pdfmetrics.registerFont(TTFont("PTSerif", str(ROOT / "output/hard-sodas-menu/fonts/PTSerif-Regular.ttf")))
pdfmetrics.registerFont(TTFont("PTSerifBold", str(OUT / "assets/PTSerif-Bold.ttf")))
pdfmetrics.registerFont(TTFont("NotoSerifVI", str(OUT / "assets/NotoSerif-Regular.ttf")))

ingredient_sheet = Image.open(OUT / "assets/ingredient-clusters.png").convert("RGBA")
bottles_dir = SOURCES / "Products" / "Craft Beer"
logo = Image.open(
    SOURCES / "New Logo and Font/Logo/Logomark/PNG/1.Logomark_Black.png"
).convert("RGBA")

PRODUCTS = [
    {
        "name": "FLYING BEES",
        "style": "HONEY ALE",
        "abv": "4.9% ABV  |  13 IBU",
        "bottle": "Flying Bees.png",
        "crop": (0, 0, 768, 512),
        "en": "Honey and light fruit aromas. Gentle malt sweetness up front leads to a delicious honey finish. Light-bodied, gently bitter and easy to drink.",
        "vi": "Hương mật ong và trái cây thoảng nhẹ. Vị ngọt mạch nha dịu lúc đầu, kết lại bằng hậu vị mật ong thơm. Thân nhẹ, ít đắng và dễ uống.",
    },
    {
        "name": "DARK HORSE",
        "style": "BROWN ALE",
        "abv": "5.5% ABV  |  45 IBU",
        "bottle": "Dark Horse.png",
        "crop": (768, 0, 1536, 512),
        "en": "Caramel malt and fruity hops. Toffee and coffee notes balance a medium malt body, with a dry finish and smooth carbonation.",
        "vi": "Hương mạch nha caramel hòa cùng hoa bia phảng phất trái cây. Vị kẹo bơ và cà phê cân bằng với thân bia vừa; kết thúc khô, độ sủi hài hòa.",
    },
    {
        "name": "HOPPY MONSTER",
        "style": "SESSION IPA",
        "abv": "6.0% ABV  |  25 IBU",
        "bottle": "Hoppy Monster.png",
        "crop": (0, 512, 768, 1024),
        "en": "Citrus, grapefruit, florals, lime and tropical fruit. Bold hop flavor, balanced bitterness and a clean, dry finish.",
        "vi": "Hương hoa bia nổi bật với cam chanh, bưởi, hương hoa, chanh xanh và trái cây nhiệt đới. Vị hoa bia rõ, đắng vừa; hậu vị sạch và khô.",
    },
    {
        "name": "SPACE PIRATE",
        "style": "GALAXY HOPPED LAGER",
        "abv": "4.2% ABV  |  20 IBU",
        "bottle": "Space Pirate.png",
        "crop": (768, 512, 1536, 1024),
        "en": "Galaxy hop aromas with tropical fruit and peach. Light-bodied and smooth, with fruity character and a crisp, gently bitter finish.",
        "vi": "Hương hoa bia Galaxy mang sắc thái trái cây nhiệt đới và đào. Lager thân nhẹ, êm mượt, vị trái cây cùng hậu vị giòn mát, hơi đắng.",
    },
]


def at_y(top):
    return VIRTUAL_H - top


def text(c, x, top, value, font, size, color=DARK):
    c.setFillColor(color)
    c.setFont(font, size)
    c.drawString(x, at_y(top), value)


def centered(c, x, top, value, font, size, color=DARK):
    c.setFillColor(color)
    c.setFont(font, size)
    c.drawCentredString(x, at_y(top), value)


def line(c, x1, top1, x2, top2, color=LINE, width=1.5):
    c.setStrokeColor(color)
    c.setLineWidth(width)
    c.line(x1, at_y(top1), x2, at_y(top2))


def wrap(value, font, size, max_width):
    words = value.split()
    lines, current = [], ""
    for word in words:
        trial = (current + " " + word).strip()
        if pdfmetrics.stringWidth(trial, font, size) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_image(c, img, x, top, w, h):
    c.drawImage(ImageReader(img), x, at_y(top + h), w, h, mask="auto")


def bottle_image(name):
    img = Image.open(bottles_dir / name).convert("RGBA")
    return img.crop(img.getbbox())


def fit_font(value, font, wanted, max_width):
    size = wanted
    while pdfmetrics.stringWidth(value, font, size) > max_width:
        size -= 1
    return size


def draw_header(c):
    line(c, 375, 48, 410, 48, GOLD, 2.2)
    line(c, 850, 48, 885, 48, GOLD, 2.2)
    centered(c, 630, 66, "STEERSMAN BREWERY", "Bronco", 56)
    title = "CRAFT BEER"
    size = fit_font(title, "Bronco", 150, 660)
    centered(c, 625, 220, title, "Bronco", size, HexColor("#111519"))
    # Use the exact Steersman mark supplied with the products, over a
    # pale yellow disk like the reference PDF.
    c.setFillColor(HexColor("#ffdf67"))
    c.circle(1091, at_y(136), 94, stroke=0, fill=1)
    draw_image(c, logo, 994, 39, 194, 194)


def draw_product(c, p, index, language):
    top = 264 + index * 374
    left_product = index % 2 == 0
    cluster = ingredient_sheet.crop(p["crop"])
    cluster_x = 37 if left_product else 725
    draw_image(c, cluster, cluster_x, top + 78, 495, 285)

    bottle = bottle_image(p["bottle"])
    bottle_h = 354
    bottle_w = bottle_h * bottle.width / bottle.height
    bottle_cx = 292 if left_product else 966
    # Width always follows the source aspect ratio; no non-uniform scaling.
    draw_image(c, bottle, bottle_cx - bottle_w / 2, top + 6, bottle_w, bottle_h)

    tx = 616 if left_product else 89
    tw = 570 if left_product else 545
    name_size = fit_font(p["name"], "Bronco", 49, tw)
    text(c, tx, top + 93, p["name"], "Bronco", name_size)
    style_size = fit_font(p["style"], "Bronco", 49, tw)
    text(c, tx, top + 132, p["style"], "Bronco", style_size)
    text(c, tx, top + 165, p["abv"], "PTSerifBold", 21)
    line(c, tx, top + 181, tx + 112, top + 181, GOLD, 2.2)

    copy = p[language]
    size = 26 if language == "en" else 25
    max_lines = 4
    body_font = "PTSerif" if language == "en" else "NotoSerifVI"
    while True:
        rows = wrap(copy, body_font, size, tw)
        if len(rows) <= max_lines:
            break
        size -= 0.5
    leading = 27
    for j, row in enumerate(rows):
        text(c, tx, top + 220 + j * leading, row, body_font, size)

    price_y = top + 331
    text(c, tx, price_y, "330 ml bottle", "PTSerifBold", 23)
    price_line_x = tx + pdfmetrics.stringWidth("330 ml bottle", "PTSerifBold", 23) + 17
    line(c, price_line_x, price_y + 4, tx + tw - 14, price_y + 4, DARK, 2)
    if index < 3:
        line(c, 46, top + 368, 1224, top + 368, LINE, 1.5)


def draw_footer(c):
    line(c, 400, 1779, 455, 1779, GOLD, 2)
    line(c, 811, 1779, 866, 1779, GOLD, 2)
    centered(c, 633, 1787, "SAME CREW. MORE FLAVOURS.", "Bronco", 21)


def build():
    result = OUT / "Steersman-Craft-Beer-A5-EN-VI-v2.pdf"
    c = canvas.Canvas(str(result), pagesize=A5, pageCompression=1)
    c.setTitle("Steersman Craft Beer A5 - English and Vietnamese")
    c.setAuthor("Steersman Brewery")
    for language in ("en", "vi"):
        c.saveState()
        c.scale(PAPER_W / VIRTUAL_W, PAPER_H / VIRTUAL_H)
        c.setFillColor(HexColor("#ffffff"))
        c.rect(0, 0, VIRTUAL_W, VIRTUAL_H, stroke=0, fill=1)
        draw_header(c)
        for index, product in enumerate(PRODUCTS):
            draw_product(c, product, index, language)
        draw_footer(c)
        c.restoreState()
        c.showPage()
    c.save()
    print(result)


if __name__ == "__main__":
    build()
