from __future__ import annotations

import html
import json
from pathlib import Path

from PIL import Image
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle


ROOT = Path(__file__).resolve().parents[1]
DOCS = Path(__file__).resolve().parent
GENERATED = DOCS / "generated"
OUT = ROOT / "output" / "pdf" / "STEERSMAN_Brochure_Saigon_Prices.pdf"
LOGO = ROOT / "assets" / "logo" / "steersman-logomark-anchor.png"
FONT_DIR = DOCS / "fonts"
W, H = A4
M = 36
CONTENT_W = W - 2 * M

ANCHOR = colors.HexColor("#051C2C")
BEACON = colors.HexColor("#FED141")
HORIZON = colors.HexColor("#003C71")
CANVAS = colors.HexColor("#F5E1A4")
PAPER = colors.HexColor("#FBFAF5")
MUTED = colors.HexColor("#64707A")
LINE = colors.HexColor("#D8DDD9")

ASSETS = {
    "flying-bees-honey-ale": "flying-bees.jpg",
    "dark-horse-brown-ale": "dark-horse.jpg",
    "hoppy-monster-session-ipa": "hoppy-monster.jpg",
    "space-pirate-lager": "space-pirate.jpg",
    "peach-hard-soda": "hard-soda-peach.jpg",
    "tropical-punch-hard-soda": "hard-soda-tropical-punch.jpg",
    "mango-hard-soda": "hard-soda-mango.jpg",
    "pink-guava-hard-soda": "hard-soda-pink-guava.jpg",
}
ACCENTS = {
    "flying-bees-honey-ale": "#E7B91F", "dark-horse-brown-ale": "#965A40",
    "hoppy-monster-session-ipa": "#E75647", "space-pirate-lager": "#168FB3",
    "peach-hard-soda": "#F28A63", "tropical-punch-hard-soda": "#E44970",
    "mango-hard-soda": "#EAAE14", "pink-guava-hard-soda": "#E5598E",
}


def register_fonts() -> None:
    pdfmetrics.registerFont(TTFont("Bricolage", str(FONT_DIR / "Bricolage/ttf/BricolageGrotesque-Regular.ttf")))
    pdfmetrics.registerFont(TTFont("BricolageSemi", str(FONT_DIR / "Bricolage/ttf/BricolageGrotesque-SemiBold.ttf")))
    pdfmetrics.registerFont(TTFont("BricolageExtra", str(FONT_DIR / "Bricolage/ttf/BricolageGrotesque-ExtraBold.ttf")))
    pdfmetrics.registerFont(TTFont("Commissioner", str(FONT_DIR / "Commissioner.012/fonts/static/ttfs/Commissioner-Regular.ttf")))
    pdfmetrics.registerFont(TTFont("CommissionerSemi", str(FONT_DIR / "Commissioner.012/fonts/static/ttfs/Commissioner-SemiBold.ttf")))


def esc(text: str) -> str:
    return html.escape(text).replace("\n", "<br/>")


def style(name: str, font: str = "Commissioner", size: float = 8.2,
          leading: float = 10, color=ANCHOR, align=TA_LEFT, after: float = 0) -> ParagraphStyle:
    return ParagraphStyle(name, fontName=font, fontSize=size, leading=leading,
                          textColor=color, alignment=align, spaceAfter=after)


BODY = style("body")
BODY_SMALL = style("body-small", size=7.4, leading=9)
LEAD = style("lead", font="CommissionerSemi", size=8.5, leading=10.2)
CENTER_SMALL = style("center-small", size=7.3, leading=8.5, color=MUTED, align=TA_CENTER)


def p(text: str, st=BODY) -> Paragraph:
    return Paragraph(esc(text), st)


def rich(text: str, st=BODY) -> Paragraph:
    return Paragraph(text, st)


def header_footer(c: canvas.Canvas, page: int) -> None:
    c.setFillColor(ANCHOR)
    c.setFont("CommissionerSemi", 6.8)
    c.drawString(M, H - 22, "STEERSMAN  /  PRODUCT BROCHURE")
    c.setFillColor(HORIZON)
    c.drawRightString(W - M, H - 22, "STEER YOUR OWN WAY")
    c.setFillColor(MUTED)
    c.setFont("Commissioner", 6.4)
    c.drawString(M, 19, "steersmanbrewery.com  /  @steersmanbrewery")
    c.drawRightString(W - M, 19, f"{page:02d} / 10")


def draw_paragraph(c: canvas.Canvas, paragraph: Paragraph, x: float, top: float,
                   width: float) -> float:
    _, height = paragraph.wrap(width, H)
    paragraph.drawOn(c, x, top - height)
    return top - height


def draw_image(c: canvas.Canvas, path: Path, cx: float, y: float,
               max_w: float, max_h: float) -> tuple[float, float]:
    with Image.open(path) as image:
        iw, ih = image.size
    scale = min(max_w / iw, max_h / ih)
    width, height = iw * scale, ih * scale
    c.drawImage(ImageReader(str(path)), cx - width / 2, y, width, height,
                preserveAspectRatio=True, mask="auto")
    return width, height


def story_page(c: canvas.Canvas, data: dict) -> None:
    header_footer(c, 1)
    draw_image(c, LOGO, W / 2, H - 103, 44, 44)
    c.setFillColor(ANCHOR)
    c.setFont("BricolageExtra", 42)
    c.drawCentredString(W / 2, H - 142, "STEERSMAN")
    c.setFillColor(HORIZON)
    c.setFont("BricolageSemi", 14)
    c.drawCentredString(W / 2, H - 163, data["meta"]["tagline"])
    c.setFont("CommissionerSemi", 6.8)
    c.drawString(M, H - 194, f"{data['story']['eyebrow']['en'].upper()}  /  {data['story']['eyebrow']['vi'].upper()}")
    c.setFillColor(ANCHOR)
    c.setFont("BricolageSemi", 17)
    c.drawString(M, H - 218, data["story"]["title"]["en"])
    c.setFillColor(HORIZON)
    c.setFont("BricolageSemi", 10.5)
    c.drawString(M, H - 236, data["story"]["title"]["vi"])

    en = [p("ENGLISH", style("lang-en", font="CommissionerSemi", size=6.8, leading=8, color=HORIZON))]
    vi = [p("TIẾNG VIỆT", style("lang-vi", font="CommissionerSemi", size=6.8, leading=8, color=HORIZON))]
    for block in data["story"]["body"]:
        en.append(p(block["en"], BODY_SMALL))
        vi.append(p(block["vi"], BODY_SMALL))
    en.append(p(data["story"]["closing"]["en"], style("closing-en", font="CommissionerSemi", size=7.7, leading=9, color=HORIZON)))
    vi.append(p(data["story"]["closing"]["vi"], style("closing-vi", font="CommissionerSemi", size=7.7, leading=9, color=HORIZON)))
    table = Table([[en, vi]], colWidths=[CONTENT_W / 2] * 2, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7), ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6), ("LINEBEFORE", (1, 0), (1, -1), 0.5, LINE),
    ]))
    _, th = table.wrap(CONTENT_W, 260)
    table.drawOn(c, M, H - 250 - th)
    lineup_y = 58
    draw_image(c, GENERATED / "steersman-lineup.jpg", W / 2, lineup_y, CONTENT_W - 28, 120)


def product_page(c: canvas.Canvas, product: dict, page: int) -> None:
    header_footer(c, page)
    accent = colors.HexColor(ACCENTS[product["slug"]])
    category = "CRAFT BEER / BIA THỦ CÔNG" if product["category"] == "craft-beer" else "HARD SODA / SODA CÓ CỒN"
    c.setFillColor(accent)
    c.setFont("CommissionerSemi", 6.8)
    c.drawString(M, H - 49, f"{page:02d} / 10  ·  {category}")
    c.setFillColor(ANCHOR)
    c.setFont("BricolageExtra", 27)
    c.drawString(M, H - 80, product["name"])
    c.setFillColor(accent)
    c.setFont("BricolageSemi", 9.2)
    c.drawString(M, H - 96, f"{product['style']['en']}  /  {product['style']['vi']}")

    image_path = GENERATED / "product-crops" / ASSETS[product["slug"]]
    draw_image(c, image_path, W / 2, H - 294, 116, 185)

    specs = [("ABV / ĐỘ CỒN", f"{product['abv']}%")]
    if product["category"] == "craft-beer":
        specs.append(("IBU", str(product["ibu"])))
    specs.append(("VOLUME / DUNG TÍCH", f"{product['volumeMl']} ml"))
    if product["category"] == "hard-soda":
        specs.append(("CLAIMS", "REAL FRUIT · GLUTEN FREE"))
    spec_cells = []
    for label, value in specs:
        spec_cells.append([p(label, style(f"spec-label-{label}", font="CommissionerSemi", size=6, leading=7, color=MUTED, align=TA_CENTER)),
                           p(value, style(f"spec-value-{label}", font="BricolageSemi", size=12.5 if label != "CLAIMS" else 8.3, leading=14, color=accent, align=TA_CENTER))])
    spec = Table([spec_cells], colWidths=[CONTENT_W / len(specs)] * len(specs), hAlign="LEFT")
    spec.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F4F1E5")),
        ("BOX", (0, 0), (-1, -1), 0.5, LINE), ("INNERGRID", (0, 0), (-1, -1), 0.5, LINE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    _, sh = spec.wrap(CONTENT_W, 80)
    spec_y = H - 306 - sh
    spec.drawOn(c, M, spec_y)

    is_beer = product["category"] == "craft-beer"
    unit_en = "BOTTLE" if is_beer else "CAN"
    unit_vi = "CHAI" if is_beer else "LON"
    price_labels = [
        (f"PRICE / {unit_en}", f"GIÁ {unit_vi}", product["bottleCanPrice"]),
        ("BOX OF 24", "THÙNG 24", f'{product["boxOf24Price"]}\n({product["unitPrice"]["en"]})'),
        ("KEG — 20 LITERS", "KEG — 20 LÍT", product["kegPrice"]),
        (f"RECOMMENDED SELLING PRICE / {unit_en}", f"GIÁ BÁN LẺ ĐỀ XUẤT / {unit_vi}", product["recommendedBottleCanPrice"]),
    ]
    price_cells = []
    for index, (en_label, vi_label, value) in enumerate(price_labels):
        price_cells.append([
            p(en_label, style(f"price-en-{page}-{index}", font="CommissionerSemi", size=4.8, leading=5.6, color=MUTED, align=TA_CENTER)),
            p(vi_label, style(f"price-vi-{page}-{index}", font="CommissionerSemi", size=4.8, leading=5.6, color=MUTED, align=TA_CENTER)),
            p(value, style(f"price-value-{page}-{index}", font="BricolageSemi", size=10.2, leading=11.5, color=accent, align=TA_CENTER)),
        ])
    price = Table([price_cells], colWidths=[CONTENT_W / 4] * 4, hAlign="LEFT")
    price.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), PAPER), ("BOX", (0, 0), (-1, -1), 0.5, LINE),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, LINE), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3),
    ]))
    _, ph = price.wrap(CONTENT_W, 80)
    price_y = spec_y - ph - 5
    price.drawOn(c, M, price_y)

    labels = {
        "en": {"description": "DESCRIPTION", "aroma": "AROMA", "flavor": "FLAVOR", "mouthfeel": "MOUTHFEEL", "ingredients": "INGREDIENTS"},
        "vi": {"description": "MÔ TẢ", "aroma": "HƯƠNG THƠM", "flavor": "NỐT VỊ", "mouthfeel": "CẢM GIÁC", "ingredients": "THÀNH PHẦN"},
    }
    keys = ["description", "aroma", "flavor", "mouthfeel"] + (["ingredients"] if "ingredients" in product else [])
    rows = [[p("ENGLISH", style("head-en", font="CommissionerSemi", size=6.8, leading=8, color=colors.white, align=TA_CENTER)),
             p("TIẾNG VIỆT", style("head-vi", font="CommissionerSemi", size=6.8, leading=8, color=colors.white, align=TA_CENTER))]]
    for key in keys:
        cells = []
        for lang in ("en", "vi"):
            source = product[key] if key in ("description", "ingredients") else product["sensory"][key]
            label = labels[lang][key]
            font = "CommissionerSemi" if key == "description" else "Commissioner"
            size = 7.5 if key != "ingredients" else 7.0
            cells.append(rich(f"<b>{esc(label)}</b><br/>{esc(source[lang])}",
                              style(f"{page}-{key}-{lang}", font=font, size=size, leading=size + 1.5, color=ANCHOR)))
        rows.append(cells)
    details = Table(rows, colWidths=[CONTENT_W / 2] * 2, hAlign="LEFT", repeatRows=1)
    details.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), ANCHOR), ("BOX", (0, 0), (-1, -1), 0.5, LINE),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, LINE), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 1), (-1, -1), 7), ("RIGHTPADDING", (0, 1), (-1, -1), 7),
        ("TOPPADDING", (0, 1), (-1, -1), 4), ("BOTTOMPADDING", (0, 1), (-1, -1), 4),
    ]))
    _, dh = details.wrap(CONTENT_W, 400)
    details.drawOn(c, M, price_y - dh - 5)


def pack_page(c: canvas.Canvas, data: dict) -> None:
    header_footer(c, 10)
    packs = data["packs"]
    c.setFillColor(BEACON)
    c.setFont("CommissionerSemi", 6.8)
    c.drawString(M, H - 49, "10 / 10  ·  PACKS / QUY CÁCH")
    c.setFillColor(ANCHOR)
    c.setFont("BricolageExtra", 23)
    c.drawString(M, H - 80, packs["title"]["en"])
    c.setFillColor(HORIZON)
    c.setFont("BricolageSemi", 10.5)
    c.drawString(M, H - 97, packs["title"]["vi"])
    intro = Table([[p(packs["intro"]["en"], BODY), p(packs["intro"]["vi"], BODY)]],
                  colWidths=[CONTENT_W / 2] * 2)
    intro.setStyle(TableStyle([("LINEBEFORE", (1, 0), (1, -1), 0.5, LINE),
                               ("VALIGN", (0, 0), (-1, -1), "TOP"),
                               ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7)]))
    _, ih = intro.wrap(CONTENT_W, 80)
    intro.drawOn(c, M, H - 111 - ih)
    draw_image(c, GENERATED / "steersman-lineup.jpg", W / 2, H - 291, CONTENT_W - 45, 105)

    options = {o["id"]: o for o in packs["options"]}
    def cell(option_id: str, accent) -> Paragraph:
        o = options[option_id]
        text = f"<font name='BricolageSemi' color='{accent.hexval()}' size='10'>{esc(o['title']['en'])}</font><br/>" \
               f"<b>{esc(o['title']['vi'])}</b><br/>{esc(o['description']['en'])}<br/><font color='#64707A'>{esc(o['description']['vi'])}</font>"
        return Paragraph(text, style(f"pack-{option_id}", size=7.3, leading=9))
    matrix = [
        [p("LINE / DÒNG", style("line-head", font="CommissionerSemi", size=6.5, leading=8, color=colors.white, align=TA_CENTER)),
         p("MIXED 4 / LỐC 4", style("four-head", font="CommissionerSemi", size=6.5, leading=8, color=colors.white, align=TA_CENTER)),
         p("CASE 24 / THÙNG 24", style("case-head", font="CommissionerSemi", size=6.5, leading=8, color=colors.white, align=TA_CENTER))],
        [rich("CRAFT BEER<br/>BIA THỦ CÔNG", style("beer-line", font="BricolageSemi", size=8, leading=10, color=HORIZON, align=TA_CENTER)),
         cell("craft-beer-mixed-4", HORIZON), cell("craft-beer-case-24", HORIZON)],
        [rich("HARD SODA<br/>SODA CÓ CỒN", style("soda-line", font="BricolageSemi", size=8, leading=10, color=colors.HexColor("#E44970"), align=TA_CENTER)),
         cell("hard-soda-mixed-4", colors.HexColor("#E44970")), cell("hard-soda-case-24", colors.HexColor("#E44970"))],
    ]
    table = Table(matrix, colWidths=[100, (CONTENT_W - 100) / 2, (CONTENT_W - 100) / 2])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), ANCHOR), ("BACKGROUND", (0, 1), (0, -1), colors.HexColor("#F4F1E5")),
        ("BOX", (0, 0), (-1, -1), 0.5, LINE), ("INNERGRID", (0, 0), (-1, -1), 0.5, LINE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6), ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    _, th = table.wrap(CONTENT_W, 300)
    table.drawOn(c, M, H - 305 - th)

    footer = data["footer"]
    y = H - 320 - th
    c.setFillColor(HORIZON)
    c.setFont("CommissionerSemi", 6.5)
    c.drawCentredString(W / 2, y, f"{footer['contactLabel']['en'].upper()}  /  {footer['contactLabel']['vi'].upper()}")
    c.setFillColor(ANCHOR)
    c.setFont("BricolageSemi", 12)
    c.drawCentredString(W / 2, y - 18, f"{footer['website']}  ·  {footer['instagram']}")
    c.setFillColor(MUTED)
    c.setFont("Commissioner", 6.6)
    c.drawCentredString(W / 2, y - 34, f"{footer['responsibleDrinking']['en']}  /  {footer['responsibleDrinking']['vi']}")


def main() -> None:
    register_fonts()
    data = json.loads((ROOT / "content.json").read_text(encoding="utf-8"))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(OUT), pagesize=A4, pageCompression=1)
    story_page(c, data)
    c.showPage()
    for page, product in enumerate(data["products"], start=2):
        product_page(c, product, page)
        c.showPage()
    pack_page(c, data)
    c.save()
    print(OUT)


if __name__ == "__main__":
    main()
