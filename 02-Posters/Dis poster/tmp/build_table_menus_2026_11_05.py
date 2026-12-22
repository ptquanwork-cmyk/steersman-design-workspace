from pathlib import Path
from io import BytesIO

from PIL import Image
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


ROOT = Path(r"C:\Users\quanp\Downloads\CODEX WORKSPACE\Steerman\02-Posters\Dis poster")
OUT = ROOT / "output" / "pdf"
TMP = ROOT / "tmp" / "pdfs" / "table-menus-2026-11-05"
ASSETS = TMP / "assets"
PRODUCTS_DIR = ROOT / "Package to understand Steerman" / "Products" / "Craft Beer"
CLIPBOARD = Path(r"C:\Users\quanp\AppData\Local\Temp")

OUT.mkdir(parents=True, exist_ok=True)
ASSETS.mkdir(parents=True, exist_ok=True)

FONTS = ROOT / "output" / "craft-beer-menu" / "assets"
pdfmetrics.registerFont(TTFont("PTSerif", str(FONTS / "PTSerif-Google-Regular.ttf")))
pdfmetrics.registerFont(TTFont("PTSerifBold", str(FONTS / "PTSerif-Google-Bold.ttf")))
pdfmetrics.registerFont(TTFont("NotoSerifVI", str(FONTS / "NotoSerif-Regular.ttf")))

W, H = A4
INK = HexColor("#242622")
MUTED = HexColor("#5e625d")
GOLD = HexColor("#b49450")
OLIVE = HexColor("#63754c")
PAPER = HexColor("#ffffff")
PALE = HexColor("#f4f0e6")
RULE = HexColor("#ded7c7")
BURGUNDY = HexColor("#783a32")


DATA = {
    "flying": {
        "name": "FLYING BEES",
        "style": "HONEY ALE",
        "abv": "4.9% ABV  |  13 IBU",
        "image": "Flying Bees.png",
        "accent": HexColor("#c59b1e"),
        "en": "Honey and light fruit aromas. Gentle malt sweetness up front leads to a delicious honey finish. Light-bodied, gently bitter and easy to drink.",
        "vi": "Hương mật ong và trái cây thoảng nhẹ. Vị ngọt mạch nha dịu lúc đầu, kết lại bằng hậu vị mật ong thơm. Thân nhẹ, ít đắng và dễ uống.",
    },
    "dark": {
        "name": "DARK HORSE",
        "style": "BROWN ALE",
        "abv": "5.5% ABV  |  45 IBU",
        "image": "Dark Horse.png",
        "accent": HexColor("#a45a37"),
        "en": "Caramel malt and fruity hops. Toffee and coffee notes balance a medium malt body, with a dry finish and smooth carbonation.",
        "vi": "Hương mạch nha caramel hòa cùng hoa bia phảng phất trái cây. Vị kẹo bơ và cà phê cân bằng với thân bia vừa; kết thúc khô, độ sủi hài hòa.",
    },
    "hoppy": {
        "name": "HOPPY MONSTER",
        "style": "SESSION IPA",
        "abv": "6.0% ABV  |  25 IBU",
        "image": "Hoppy Monster.png",
        "accent": HexColor("#6b873d"),
        "en": "Citrus, grapefruit, florals, lime and tropical fruit. Bold hop flavor, balanced bitterness and a clean, dry finish.",
        "vi": "Hương hoa bia nổi bật với cam chanh, bưởi, hương hoa, chanh xanh và trái cây nhiệt đới. Vị hoa bia rõ, đắng vừa; hậu vị sạch và khô.",
    },
    "space": {
        "name": "SPACE PIRATE",
        "style": "GALAXY HOPPED LAGER",
        "abv": "4.2% ABV  |  20 IBU",
        "image": "Space Pirate.png",
        "accent": HexColor("#765989"),
        "en": "Galaxy hop aromas with tropical fruit and peach. Light-bodied and smooth, with fruity character and a crisp, gently bitter finish.",
        "vi": "Hương hoa bia Galaxy mang sắc thái trái cây nhiệt đới và đào. Lager thân nhẹ, êm mượt, vị trái cây cùng hậu vị giòn mát, hơi đắng.",
    },
}


def crop_screenshot_logo(src: Path, box, output: Path):
    img = Image.open(src).convert("RGB").crop(box)
    img.save(output, format="PNG", optimize=True)
    return output


ajo_logo_path = crop_screenshot_logo(
    CLIPBOARD / "codex-clipboard-e17233f2-ecef-4dd9-b1dc-68c2d37b3366.png",
    (101, 87, 372, 391),
    ASSETS / "ajo-logo-crop.png",
)
tropical_logo_path = crop_screenshot_logo(
    CLIPBOARD / "codex-clipboard-10624b75-33cb-4d70-939e-6759d506f586.png",
    (55, 111, 349, 321),
    ASSETS / "tropical-home-logo-crop.png",
)


def crop_bottle(path: Path):
    image = Image.open(path).convert("RGBA")
    alpha = image.getchannel("A")
    bbox = alpha.getbbox()
    return image.crop(bbox) if bbox else image


BOTTLES = {key: crop_bottle(PRODUCTS_DIR / data["image"]) for key, data in DATA.items()}


def draw_fit_image(c, img, x, y, max_w, max_h):
    iw, ih = img.size
    scale = min(max_w / iw, max_h / ih)
    dw, dh = iw * scale, ih * scale
    c.drawImage(ImageReader(img), x + (max_w - dw) / 2, y + (max_h - dh) / 2,
                width=dw, height=dh, mask="auto", preserveAspectRatio=True, anchor="c")


def wrap(value, font, size, max_width):
    words = value.split()
    rows, current = [], ""
    for word in words:
        trial = (current + " " + word).strip()
        if pdfmetrics.stringWidth(trial, font, size) <= max_width:
            current = trial
        else:
            if current:
                rows.append(current)
            current = word
    if current:
        rows.append(current)
    return rows


def draw_paragraph(c, text, x, y, width, font, size, leading, color, max_lines=None):
    rows = wrap(text, font, size, width)
    if max_lines is not None and len(rows) > max_lines:
        raise ValueError(f"Copy needs {len(rows)} lines (max {max_lines}): {text}")
    c.setFillColor(color)
    c.setFont(font, size)
    for row in rows:
        c.drawString(x, y, row)
        y -= leading
    return y


def centered_tracking(c, value, x, y, font, size, tracking, color):
    width = pdfmetrics.stringWidth(value, font, size) + max(0, len(value) - 1) * tracking
    c.setFont(font, size)
    c.setFillColor(color)
    cursor = x - width / 2
    for i, char in enumerate(value):
        c.drawString(cursor, y, char)
        cursor += pdfmetrics.stringWidth(char, font, size)
        if i < len(value) - 1:
            cursor += tracking


def draw_ajo_product(c, data, x, w):
    # Product bottle is prominent, with concise tasting copy and the requested price.
    img_w, img_h = 55, 186
    draw_fit_image(c, BOTTLES["hoppy" if data["name"] == "HOPPY MONSTER" else "space"],
                   x + 3, 69, img_w, img_h)
    tx, tw = x + 64, w - 69
    c.setFillColor(data["accent"])
    c.setFont("PTSerifBold", 12.2)
    c.drawString(tx, 238, data["name"])
    c.setFillColor(INK)
    c.setFont("PTSerifBold", 8.2)
    c.drawString(tx, 220, data["style"])
    c.setFillColor(MUTED)
    c.setFont("PTSerif", 7.2)
    c.drawString(tx, 204, data["abv"])
    summary = data["en"]
    draw_paragraph(c, summary, tx, 181, tw, "PTSerif", 8.1, 10.8, INK, max_lines=5)
    c.setStrokeColor(data["accent"])
    c.setLineWidth(0.8)
    c.line(tx, 88, tx + 27, 88)
    c.setFillColor(MUTED)
    c.setFont("PTSerif", 7.2)
    c.drawString(tx, 74, "330 ml bottle")
    c.setFillColor(BURGUNDY)
    c.setFont("PTSerifBold", 12)
    c.drawRightString(tx + tw, 50, "95,000đ")


def draw_ajo_panel(c):
    ph = H / 2
    c.setFillColor(PAPER)
    c.rect(0, 0, W, ph, fill=1, stroke=0)

    # Fine, understated double rule keeps the menu close to a semi-fine-dining insert.
    c.setStrokeColor(GOLD)
    c.setLineWidth(0.9)
    c.rect(16, 16, W - 32, ph - 32, fill=0, stroke=1)
    c.setStrokeColor(HexColor("#e5ddd0"))
    c.setLineWidth(0.45)
    c.rect(20, 20, W - 40, ph - 40, fill=0, stroke=1)

    draw_fit_image(c, Image.open(ajo_logo_path).convert("RGB"), W / 2 - 39, 325, 78, 84)
    centered_tracking(c, "BIRRE ARTIGIANALI", W / 2, 306, "PTSerifBold", 9, 1.1, BURGUNDY)
    c.setStrokeColor(GOLD)
    c.setLineWidth(0.65)
    c.line(W / 2 - 86, 294, W / 2 - 18, 294)
    c.line(W / 2 + 18, 294, W / 2 + 86, 294)
    c.setFillColor(GOLD)
    c.circle(W / 2, 294, 2, stroke=0, fill=1)

    left_x, col_w, gap = 34, 255, 17
    right_x = left_x + col_w + gap
    c.setStrokeColor(RULE)
    c.setLineWidth(0.65)
    c.line(W / 2, 42, W / 2, 278)
    draw_ajo_product(c, DATA["hoppy"], left_x, col_w)
    draw_ajo_product(c, DATA["space"], right_x, col_w)
    centered_tracking(c, "UNA SELEZIONE SPECIALE", W / 2, 31, "PTSerif", 6.6, 0.6, MUTED)


def build_ajo_table_stand(path: Path):
    c = canvas.Canvas(str(path), pagesize=A4, pageCompression=1)
    c.setTitle("AJO Trattoria Italiana - Craft Beer Table Stand")
    c.setAuthor("AJO Trattoria Italiana")
    ph = H / 2
    c.saveState()
    c.translate(0, ph)
    draw_ajo_panel(c)
    c.restoreState()
    c.saveState()
    c.translate(W, ph)
    c.rotate(180)
    draw_ajo_panel(c)
    c.restoreState()
    # Discreet fold registration ticks at the two trim-safe edges.
    c.setStrokeColor(HexColor("#d8d2c8"))
    c.setLineWidth(0.35)
    c.line(7, ph, 16, ph)
    c.line(W - 16, ph, W - 7, ph)
    c.showPage()
    c.save()


def draw_tropical_header(c, page_no):
    # Logo stays in the upper-left corner, with title centered in the open field.
    logo = Image.open(tropical_logo_path).convert("RGB")
    draw_fit_image(c, logo, 29, H - 86, 100, 69)
    c.setFillColor(INK)
    c.setFont("PTSerifBold", 23)
    c.drawCentredString(W / 2 + 25, H - 51, "CRAFT BEER")
    centered_tracking(c, "BIA THỦ CÔNG", W / 2 + 25, H - 69, "NotoSerifVI", 8.2, 1.4, OLIVE)
    c.setFillColor(MUTED)
    c.setFont("PTSerif", 7.2)
    c.drawRightString(W - 31, H - 83, f"{page_no:02d} / 02")
    c.setStrokeColor(GOLD)
    c.setLineWidth(0.9)
    c.line(29, H - 98, W - 29, H - 98)


def draw_tropical_product(c, data, bottom, height):
    c.setFillColor(data["accent"])
    c.roundRect(30, bottom + 25, 3.2, height - 50, 1.6, stroke=0, fill=1)

    img = BOTTLES["flying" if data["name"] == "FLYING BEES" else
                 "dark" if data["name"] == "DARK HORSE" else
                 "hoppy" if data["name"] == "HOPPY MONSTER" else "space"]
    draw_fit_image(c, img, 36, bottom + 20, 111, height - 40)

    tx = 158
    tw = W - tx - 34
    c.setFillColor(data["accent"])
    c.setFont("PTSerifBold", 18)
    c.drawString(tx, bottom + height - 43, data["name"])
    c.setFillColor(INK)
    c.setFont("PTSerifBold", 9.4)
    c.drawString(tx, bottom + height - 62, data["style"])
    c.setFillColor(MUTED)
    c.setFont("PTSerif", 8.2)
    c.drawString(tx, bottom + height - 78, data["abv"])

    c.setStrokeColor(data["accent"])
    c.setLineWidth(0.8)
    c.line(tx, bottom + height - 91, tx + 30, bottom + height - 91)

    c.setFillColor(OLIVE)
    c.setFont("NotoSerifVI", 7.1)
    c.drawString(tx, bottom + height - 111, "TASTING NOTES")
    y = draw_paragraph(c, data["en"], tx, bottom + height - 128, tw,
                       "PTSerif", 8.6, 11.5, INK, max_lines=4)
    c.setFillColor(OLIVE)
    c.setFont("NotoSerifVI", 7.1)
    c.drawString(tx, y - 5, "MÔ TẢ HƯƠNG VỊ")
    y = draw_paragraph(c, data["vi"], tx, y - 20, tw,
                       "NotoSerifVI", 8.3, 11.4, INK, max_lines=4)

    c.setFillColor(MUTED)
    c.setFont("PTSerif", 7.4)
    c.drawString(tx, bottom + 27, "330 ml bottle")


def build_tropical_a4(path: Path):
    c = canvas.Canvas(str(path), pagesize=A4, pageCompression=1)
    c.setTitle("Tropical Home - Craft Beer A4 Menu")
    c.setAuthor("Tropical Home")
    rows = [
        (1, (DATA["flying"], DATA["dark"])),
        (2, (DATA["hoppy"], DATA["space"])),
    ]
    for page_no, beers in rows:
        c.setFillColor(PAPER)
        c.rect(0, 0, W, H, fill=1, stroke=0)
        draw_tropical_header(c, page_no)
        top = H - 111
        bottom_margin = 34
        row_h = (top - bottom_margin) / 2
        draw_tropical_product(c, beers[0], bottom_margin + row_h, row_h)
        draw_tropical_product(c, beers[1], bottom_margin, row_h)
        c.setStrokeColor(RULE)
        c.setLineWidth(0.65)
        c.line(31, bottom_margin + row_h, W - 31, bottom_margin + row_h)
        c.setStrokeColor(GOLD)
        c.setLineWidth(1.2)
        c.line(31, 26, W - 31, 26)
        c.showPage()
    c.save()


ajo_out = OUT / "AJO-Italian-Table-Stand-A4-2026-11-05.pdf"
tropical_out = OUT / "Tropical-Home-Craft-Beer-A4-2026-11-05.pdf"
build_ajo_table_stand(ajo_out)
build_tropical_a4(tropical_out)
print(ajo_out)
print(tropical_out)
