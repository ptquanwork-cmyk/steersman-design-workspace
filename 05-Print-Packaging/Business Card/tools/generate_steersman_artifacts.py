from __future__ import annotations

import io
import math
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw
from pypdf import PdfReader, PdfWriter
from reportlab.graphics import renderPDF
from reportlab.graphics.barcode import qr
from reportlab.graphics.shapes import Drawing
from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "Package to understand Steerman"
ICONS = ROOT / "Misc. Icon Pack"
OUT = ROOT / "output"
OUT_PDF = OUT / "pdf"
OUT_PREVIEW = OUT / "previews"
OUT_ASSETS = OUT / "assets"
TMP = ROOT / "tmp" / "pdfs"

BRAND_YELLOW = HexColor("#F2C22F")
BRAND_GOLD = HexColor("#C9962F")
CREAM = HexColor("#FFF7E7")
BLACK = HexColor("#111111")
OFF_BLACK = HexColor("#202020")
LIGHT_GREY = HexColor("#8D8A83")
CARD_W = 96 * mm
CARD_H = 60 * mm
BLEED = 3 * mm
SAFE = 7 * mm
TRIM_W = 90 * mm
TRIM_H = 54 * mm
QR_VALUE = "https://steersman-brewery.com/brochure-no-price"


def ensure_dirs() -> None:
    for path in [OUT_PDF, OUT_PREVIEW, OUT_ASSETS, TMP]:
        path.mkdir(parents=True, exist_ok=True)


def register_fonts() -> None:
    font_path = DATA / "Bronco.ttf"
    if font_path.exists():
        pdfmetrics.registerFont(TTFont("Bronco", str(font_path)))


def image_size(path: Path) -> tuple[int, int]:
    with Image.open(path) as im:
        return im.size


def draw_image_fit(
    c: canvas.Canvas,
    path: Path,
    x: float,
    y: float,
    w: float,
    h: float,
    anchor: str = "center",
) -> None:
    iw, ih = image_size(path)
    scale = min(w / iw, h / ih)
    dw, dh = iw * scale, ih * scale
    if anchor == "center":
        dx = x + (w - dw) / 2
        dy = y + (h - dh) / 2
    elif anchor == "left":
        dx = x
        dy = y + (h - dh) / 2
    else:
        dx = x + w - dw
        dy = y + (h - dh) / 2
    c.drawImage(str(path), dx, dy, dw, dh, mask="auto")


def draw_qr(c: canvas.Canvas, value: str, x: float, y: float, size: float) -> None:
    pad = 1.8 * mm
    c.setFillColor(colors.white)
    c.rect(x - pad, y - pad, size + 2 * pad, size + 2 * pad, stroke=0, fill=1)
    widget = qr.QrCodeWidget(value)
    bounds = widget.getBounds()
    width = bounds[2] - bounds[0]
    height = bounds[3] - bounds[1]
    drawing = Drawing(size, size, transform=[size / width, 0, 0, size / height, 0, 0])
    drawing.add(widget)
    renderPDF.draw(drawing, c, x, y)


def draw_centered(c: canvas.Canvas, text: str, x: float, y: float, font: str, size: float, color=BLACK) -> None:
    c.setFillColor(color)
    c.setFont(font, size)
    c.drawCentredString(x, y, text)


def draw_wrapped(
    c: canvas.Canvas,
    text: str,
    x: float,
    y: float,
    width: float,
    font: str,
    size: float,
    leading: float,
    color=BLACK,
) -> float:
    c.setFillColor(color)
    c.setFont(font, size)
    words = text.split()
    line = ""
    for word in words:
        candidate = f"{line} {word}".strip()
        if pdfmetrics.stringWidth(candidate, font, size) <= width:
            line = candidate
            continue
        c.drawString(x, y, line)
        y -= leading
        line = word
    if line:
        c.drawString(x, y, line)
        y -= leading
    return y


def clean_black_logo() -> Path:
    source = DATA / "logo-steersman.png"
    target = OUT_ASSETS / "logo-black-only.png"
    im = Image.open(source).convert("RGBA")
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    src = im.load()
    dst = out.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = src[x, y]
            if a and r < 90 and g < 90 and b < 90:
                dst[x, y] = (0, 0, 0, a)
    out.save(target)
    return target


def make_no_price_brochure() -> Path:
    source = next(DATA.glob("*.pdf"))
    target = OUT_PDF / "steersman-brochure-no-price.pdf"
    reader = PdfReader(str(source))
    writer = PdfWriter()
    band_specs = {
        3: ("#FED91C", 124),
        5: ("#F38A2E", 124),
        7: ("#6B43A5", 124),
        9: ("#55BD5B", 124),
        11: ("#B66B17", 183),
        13: ("#F06F75", 183),
        15: ("#68B7C1", 183),
        17: ("#F58A39", 183),
    }

    for page_no, page in enumerate(reader.pages, start=1):
        w = float(page.mediabox.width)
        h = float(page.mediabox.height)
        packet = io.BytesIO()
        c = canvas.Canvas(packet, pagesize=(w, h))

        if page_no in band_specs:
            band_color, band_height = band_specs[page_no]
            c.setFillColor(HexColor(band_color))
            c.rect(0, h - band_height, w, band_height, stroke=0, fill=1)
            c.setFillColor(BLACK if page_no not in {7, 15} else colors.white)
            c.setFont("Helvetica-Bold", 16)
            c.drawString(38, h - 62, "PRODUCT PROFILE")
            c.setFont("Helvetica", 9)
            c.drawString(38, h - 80, "Tasting notes and product information")

        if page_no == 18:
            c.setFillColor(BRAND_YELLOW)
            c.rect(0, 0, w, h, stroke=0, fill=1)
            c.setFillColor(BLACK)
            c.setFont("Helvetica-Bold", 42)
            c.drawCentredString(w / 2, h - 172, "PRODUCT LINEUP")
            c.setFont("Helvetica-Bold", 20)
            c.drawCentredString(w / 2, h - 226, "CRAFT BEER + HARD SODA")
            c.setFont("Helvetica", 13)
            c.drawCentredString(w / 2, h - 265, "Keg and package availability on request.")
            c.drawCentredString(w / 2, h - 286, "Please contact Steersman Brewery for current options.")
            logo = DATA / "logo-steersman.png"
            draw_image_fit(c, logo, w / 2 - 95, h / 2 - 95, 190, 190)
            c.setFont("Helvetica-Bold", 12)
            c.drawCentredString(w / 2, 126, "NO PRICE VERSION")
            c.setFont("Helvetica", 10)
            c.drawCentredString(w / 2, 108, "Prepared for QR brochure sharing")

        c.save()
        packet.seek(0)
        if page_no in band_specs or page_no == 18:
            overlay = PdfReader(packet).pages[0]
            page.merge_page(overlay)
        writer.add_page(page)

    with target.open("wb") as fh:
        writer.write(fh)
    return target


def card_common_back(c: canvas.Canvas, bg=CREAM, dark=BLACK, accent=BRAND_GOLD) -> None:
    c.setFillColor(bg)
    c.rect(0, 0, CARD_W, CARD_H, stroke=0, fill=1)
    c.setFillColor(accent)
    c.rect(0, CARD_H - 8 * mm, CARD_W, 8 * mm, stroke=0, fill=1)
    c.setFillColor(dark)
    c.setFont("Helvetica-Bold", 15)
    c.drawString(SAFE, CARD_H - SAFE - 5 * mm, "Wayne Su")
    c.setFont("Helvetica", 7.4)
    y = CARD_H - SAFE - 11 * mm
    for line in [
        "Steersman Brewery",
        "0903 409 590",
        "wayne.su@steersman-brewery.com",
        "84 Pham Viet Chanh",
        "Thanh My Tay, Ho Chi Minh City",
    ]:
        c.drawString(SAFE, y, line)
        y -= 4.1 * mm
    draw_qr(c, QR_VALUE, CARD_W - SAFE - 23 * mm, SAFE + 5 * mm, 23 * mm)
    c.setFillColor(dark)
    c.setFont("Helvetica-Bold", 5.2)
    c.drawCentredString(CARD_W - SAFE - 11.5 * mm, SAFE + 1.6 * mm, "VIEW BROCHURE")


def draw_card_classic(c: canvas.Canvas, side: str) -> None:
    logo = DATA / "logo-steersman.png"
    if side == "front":
        c.setFillColor(CREAM)
        c.rect(0, 0, CARD_W, CARD_H, stroke=0, fill=1)
        c.setStrokeColor(BRAND_GOLD)
        c.setLineWidth(1.1)
        c.rect(BLEED + 1.5 * mm, BLEED + 1.5 * mm, TRIM_W - 3 * mm, TRIM_H - 3 * mm)
        c.setStrokeColor(BLACK)
        c.setLineWidth(0.45)
        c.rect(BLEED + 3 * mm, BLEED + 3 * mm, TRIM_W - 6 * mm, TRIM_H - 6 * mm)
        draw_image_fit(c, logo, CARD_W / 2 - 15 * mm, CARD_H / 2 - 10 * mm, 30 * mm, 30 * mm)
        draw_centered(c, "STEERSMAN BREWERY", CARD_W / 2, 10.8 * mm, "Bronco", 16)
        draw_centered(c, "STEER YOUR OWN LIFE", CARD_W / 2, 7.1 * mm, "Helvetica-Bold", 4.9, LIGHT_GREY)
    else:
        card_common_back(c)


def draw_card_modern(c: canvas.Canvas, side: str) -> None:
    logo = DATA / "logo-steersman.png"
    if side == "front":
        c.setFillColor(BLACK)
        c.rect(0, 0, CARD_W, CARD_H, stroke=0, fill=1)
        c.setFillColor(BRAND_YELLOW)
        c.rect(0, 0, 34 * mm, CARD_H, stroke=0, fill=1)
        draw_image_fit(c, logo, -8 * mm, 2 * mm, 50 * mm, 56 * mm)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 22)
        c.drawString(39 * mm, 34 * mm, "STEERSMAN")
        c.drawString(39 * mm, 25 * mm, "BREWERY")
        c.setFont("Helvetica", 7)
        c.drawString(40 * mm, 17 * mm, "Craft Beer + Hard Soda")
        c.setStrokeColor(BRAND_YELLOW)
        c.setLineWidth(1)
        c.line(40 * mm, 13.5 * mm, 81 * mm, 13.5 * mm)
    else:
        c.setFillColor(BRAND_YELLOW)
        c.rect(0, 0, CARD_W, CARD_H, stroke=0, fill=1)
        c.setFillColor(BLACK)
        c.rect(0, 0, CARD_W, 9 * mm, stroke=0, fill=1)
        c.setFillColor(BLACK)
        c.setFont("Helvetica-Bold", 15)
        c.drawString(SAFE, CARD_H - SAFE - 5 * mm, "Wayne Su")
        c.setFont("Helvetica", 7.3)
        y = CARD_H - SAFE - 11.5 * mm
        for line in [
            "Steersman Brewery",
            "0903 409 590",
            "wayne.su@steersman-brewery.com",
            "84 Pham Viet Chanh",
            "Thanh My Tay, Ho Chi Minh City",
        ]:
            c.drawString(SAFE, y, line)
            y -= 4.15 * mm
        draw_qr(c, QR_VALUE, CARD_W - SAFE - 23 * mm, SAFE + 5 * mm, 23 * mm)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 5.2)
        c.drawCentredString(CARD_W / 2, 3.3 * mm, "STEER YOUR OWN LIFE")


def draw_card_product(c: canvas.Canvas, side: str) -> None:
    flying = DATA / "Products" / "Craft Beer" / "Flying Bees.png"
    mango = DATA / "Products" / "Hard Sodas" / "Mango.png"
    logo = DATA / "logo-steersman.png"
    if side == "front":
        c.setFillColor(CREAM)
        c.rect(0, 0, CARD_W, CARD_H, stroke=0, fill=1)
        c.setFillColor(BRAND_YELLOW)
        c.rect(CARD_W - 31 * mm, 0, 31 * mm, CARD_H, stroke=0, fill=1)
        c.setFillColor(BLACK)
        c.setFont("Helvetica-Bold", 17)
        c.drawString(SAFE, 36 * mm, "STEER YOUR")
        c.drawString(SAFE, 28.5 * mm, "OWN LIFE")
        c.setFont("Helvetica", 7)
        c.drawString(SAFE, 20.5 * mm, "Craft Beer + Hard Soda")
        c.setStrokeColor(BRAND_GOLD)
        c.setLineWidth(1)
        c.line(SAFE, 17.4 * mm, 52 * mm, 17.4 * mm)
        draw_image_fit(c, logo, SAFE, 6.4 * mm, 13 * mm, 13 * mm, anchor="left")
        draw_image_fit(c, flying, CARD_W - 33 * mm, 5 * mm, 17 * mm, 49 * mm)
        draw_image_fit(c, mango, CARD_W - 20 * mm, 7 * mm, 22 * mm, 47 * mm)
    else:
        c.setFillColor(colors.white)
        c.rect(0, 0, CARD_W, CARD_H, stroke=0, fill=1)
        c.setFillColor(CREAM)
        c.rect(BLEED, BLEED, TRIM_W, TRIM_H, stroke=0, fill=1)
        c.setFillColor(BLACK)
        c.setFont("Helvetica-Bold", 13)
        c.drawString(SAFE, CARD_H - SAFE - 4 * mm, "Wayne Su")
        c.setFont("Helvetica", 6.9)
        y = CARD_H - SAFE - 9.6 * mm
        for line in [
            "Steersman Brewery",
            "0903 409 590",
            "wayne.su@steersman-brewery.com",
            "84 Pham Viet Chanh, Ho Chi Minh City",
        ]:
            c.drawString(SAFE, y, line)
            y -= 3.95 * mm
        c.setFillColor(BRAND_YELLOW)
        c.roundRect(CARD_W - SAFE - 27 * mm, SAFE + 2 * mm, 27 * mm, 33 * mm, 2.5 * mm, stroke=0, fill=1)
        draw_qr(c, QR_VALUE, CARD_W - SAFE - 24.7 * mm, SAFE + 8.2 * mm, 22.8 * mm)
        c.setFillColor(BLACK)
        c.setFont("Helvetica-Bold", 5.4)
        c.drawCentredString(CARD_W - SAFE - 13.5 * mm, SAFE + 4.5 * mm, "VIEW BROCHURE")


def make_cards() -> list[Path]:
    concepts = [
        ("01-classic", draw_card_classic),
        ("02-modern-sync", draw_card_modern),
        ("03-product-story", draw_card_product),
    ]
    outputs: list[Path] = []
    combined = OUT_PDF / "steersman-business-card-concepts.pdf"
    c = canvas.Canvas(str(combined), pagesize=(CARD_W, CARD_H))
    for _, drawer in concepts:
        drawer(c, "front")
        c.showPage()
        drawer(c, "back")
        c.showPage()
    c.save()
    outputs.append(combined)

    for slug, drawer in concepts:
        path = OUT_PDF / f"steersman-business-card-{slug}.pdf"
        c = canvas.Canvas(str(path), pagesize=(CARD_W, CARD_H))
        drawer(c, "front")
        c.showPage()
        drawer(c, "back")
        c.showPage()
        c.save()
        outputs.append(path)
    return outputs


def draw_bag_panel(c: canvas.Canvas, side: str, black_logo: Path) -> None:
    w = 280 * mm
    h = 350 * mm
    c.setFillColor(BRAND_YELLOW)
    c.rect(0, 0, w, h, stroke=0, fill=1)
    c.setFillColor(BLACK)
    c.roundRect((w - 110 * mm) / 2, h - 52 * mm, 110 * mm, 35 * mm, 17.5 * mm, stroke=1, fill=0)
    c.setStrokeColor(BLACK)
    c.setLineWidth(1)
    c.roundRect((w - 160 * mm) / 2, h - 67 * mm, 160 * mm, 65 * mm, 6 * mm, stroke=1, fill=0)
    if side == "front":
        draw_image_fit(c, black_logo, 73 * mm, 102 * mm, 134 * mm, 134 * mm)
        draw_centered(c, "STEER YOUR OWN LIFE", w / 2, 83 * mm, "Helvetica-Bold", 17)
        draw_centered(c, "CRAFT BEER & HARD SODA", w / 2, 64 * mm, "Helvetica-Bold", 12)
        c.setLineWidth(1.2)
        c.line(76 * mm, 54 * mm, 204 * mm, 54 * mm)
    else:
        draw_centered(c, "6 SAMPLE CARRIER", w / 2, 230 * mm, "Helvetica-Bold", 23)
        draw_centered(c, "BUILT FOR CANS OR BOTTLES", w / 2, 210 * mm, "Helvetica-Bold", 12)
        c.setFont("Helvetica", 10)
        c.drawCentredString(w / 2, 190 * mm, "Target load: 4.5kg real-use")
        c.drawCentredString(w / 2, 177 * mm, "Vendor confirmation: 9kg static test")
        for row_y in [135 * mm, 108 * mm]:
            for col_x in [105 * mm, 140 * mm, 175 * mm]:
                c.circle(col_x, row_y, 10 * mm, stroke=1, fill=0)
        c.setFont("Helvetica-Bold", 10)
        c.drawCentredString(w / 2, 72 * mm, "steersman-brewery.com")
        c.setFont("Helvetica", 9)
        c.drawCentredString(w / 2, 57 * mm, "84 Pham Viet Chanh - Ho Chi Minh City")


def make_bag_artwork(black_logo: Path) -> list[Path]:
    outputs: list[Path] = []
    art = OUT_PDF / "steersman-sample-bag-artwork.pdf"
    c = canvas.Canvas(str(art), pagesize=(280 * mm, 350 * mm))
    draw_bag_panel(c, "front", black_logo)
    c.showPage()
    draw_bag_panel(c, "back", black_logo)
    c.showPage()
    c.save()
    outputs.append(art)

    spec = OUT_PDF / "steersman-sample-bag-dieline-spec.pdf"
    page_w = 650 * mm
    page_h = 430 * mm
    c = canvas.Canvas(str(spec), pagesize=(page_w, page_h))
    c.setFillColor(colors.white)
    c.rect(0, 0, page_w, page_h, stroke=0, fill=1)
    c.setFillColor(BLACK)
    c.setFont("Helvetica-Bold", 18)
    c.drawString(20 * mm, page_h - 24 * mm, "Steersman Sample Bag Dieline - 100% Scale")
    c.setFont("Helvetica", 9)
    c.drawString(20 * mm, page_h - 31 * mm, "Finished size: 280W x 350H x 120mm bottom gusset. Opaque warm yellow LDPE/PE film, 1-color black print.")

    left_x = 20 * mm
    right_x = 330 * mm
    panel_y = 45 * mm
    for x, label, side in [(left_x, "FRONT", "front"), (right_x, "BACK", "back")]:
        c.saveState()
        c.translate(x, panel_y)
        draw_bag_panel(c, side, black_logo)
        c.restoreState()
        c.setStrokeColor(colors.magenta)
        c.setDash(6, 3)
        c.rect(x, panel_y, 280 * mm, 350 * mm)
        c.setDash()
        c.setFillColor(BLACK)
        c.setFont("Helvetica-Bold", 10)
        c.drawCentredString(x + 140 * mm, panel_y + 356 * mm, label)

    c.setStrokeColor(colors.blue)
    c.setDash(4, 3)
    c.line(left_x, panel_y + 35 * mm, left_x + 280 * mm, panel_y + 35 * mm)
    c.line(right_x, panel_y + 35 * mm, right_x + 280 * mm, panel_y + 35 * mm)
    c.setDash()
    c.setFillColor(colors.blue)
    c.setFont("Helvetica", 8)
    c.drawString(20 * mm, 27 * mm, "Blue guide: bottom gusset fold reference. Magenta guide: cut/seal edge. Guides are not black print artwork.")
    c.drawString(20 * mm, 18 * mm, "Quote notes: confirm handle reinforcement, film thickness for 4.5kg real-use load, 9kg static test, sample fee, and MOQ.")
    c.showPage()

    c.setPageSize(A4)
    aw, ah = A4
    c.setFillColor(colors.white)
    c.rect(0, 0, aw, ah, stroke=0, fill=1)
    c.setFillColor(BLACK)
    c.setFont("Helvetica-Bold", 18)
    c.drawString(22 * mm, ah - 28 * mm, "Vendor Quote Brief")
    c.setFont("Helvetica", 10)
    y = ah - 45 * mm
    lines = [
        "Product: Reinforced plastic sample bag for Steersman Brewery.",
        "Finished size: 280mm W x 350mm H x 120mm bottom gusset.",
        "Material: opaque LDPE/PE, warm yellow film, 1-color black logo print.",
        "Load: carry 6 cans or bottles, approx. 4.5kg real-use, 9kg static test target.",
        "Handle: reinforced die-cut handle, hole 110 x 35mm, patch 160 x 65mm.",
        "",
        "Vendors to quote:",
        "1. Yen Phat Packaging - yenphatpackaging.com",
        "2. Bao Bi Trung Thanh - baobitrungthanh.com",
        "3. Bao Bi Phu Thanh - baobiphuthanh.com",
        "4. Bao Bi Quoc Minh - inbaobiquocminh.com",
        "",
        "Ask each vendor: film thickness, sample timing, MOQ by kg or pcs, 1-color print cost,",
        "reinforced-handle option, delivery timing in HCMC, and whether they can provide a",
        "loaded sample before mass production.",
    ]
    for line in lines:
        c.drawString(22 * mm, y, line)
        y -= 7 * mm
    c.save()
    outputs.append(spec)
    return outputs


def make_brochure_contact_sheet(render_dir: Path, target: Path) -> None:
    imgs = sorted(render_dir.glob("page-*.png"))
    thumbs = []
    for p in imgs:
        im = Image.open(p).convert("RGB")
        im.thumbnail((260, 360))
        canvas_im = Image.new("RGB", (280, 400), (245, 245, 245))
        canvas_im.paste(im, ((280 - im.width) // 2, 25))
        d = ImageDraw.Draw(canvas_im)
        d.text((12, 8), p.stem.replace("page-", "Page "), fill=(0, 0, 0))
        thumbs.append(canvas_im)
    cols = 4
    rows = math.ceil(len(thumbs) / cols)
    sheet = Image.new("RGB", (cols * 280, rows * 400), (225, 225, 225))
    for idx, thumb in enumerate(thumbs):
        sheet.paste(thumb, ((idx % cols) * 280, (idx // cols) * 400))
    sheet.save(target, quality=88)


def render_pdf(pdf_path: Path, prefix: str, dpi: int = 150) -> list[Path]:
    poppler = Path.home() / ".cache" / "codex-runtimes" / "codex-primary-runtime" / "dependencies" / "native" / "poppler" / "Library" / "bin" / "pdftoppm.exe"
    if not poppler.exists():
        raise FileNotFoundError(poppler)
    render_dir = TMP / prefix
    if render_dir.exists():
        shutil.rmtree(render_dir)
    render_dir.mkdir(parents=True)
    subprocess.run(
        [str(poppler), "-png", "-r", str(dpi), str(pdf_path), str(render_dir / "page")],
        check=True,
    )
    outputs = []
    for img in sorted(render_dir.glob("*.png")):
        out = OUT_PREVIEW / f"{prefix}-{img.name}"
        shutil.copy2(img, out)
        outputs.append(out)
    if prefix == "brochure-no-price":
        make_brochure_contact_sheet(render_dir, OUT_PREVIEW / "brochure-no-price-contact-sheet.jpg")
    return outputs


def make_manifest(files: list[Path]) -> Path:
    target = OUT / "steersman-artifacts-manifest.txt"
    lines = [
        "Steersman print artifact package",
        "",
        "Business card size: 96 x 60mm PDF page including 3mm bleed for 90 x 54mm trim.",
        "QR placeholder target: https://steersman-brewery.com/brochure-no-price",
        "Bag size: 280W x 350H x 120mm bottom gusset, reinforced die-cut handle.",
        "",
        "Files:",
    ]
    lines.extend(f"- {p.relative_to(ROOT)}" for p in files)
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return target


def main() -> None:
    ensure_dirs()
    register_fonts()
    black_logo = clean_black_logo()
    outputs = [make_no_price_brochure()]
    outputs.extend(make_cards())
    outputs.extend(make_bag_artwork(black_logo))

    previews = []
    for pdf in outputs:
        if pdf.name == "steersman-brochure-no-price.pdf":
            previews.extend(render_pdf(pdf, "brochure-no-price", dpi=55))
        else:
            previews.extend(render_pdf(pdf, pdf.stem, dpi=170))
    outputs.extend(previews)
    outputs.append(black_logo)
    outputs.append(make_manifest(outputs))

    print("Generated:")
    for path in outputs:
        print(path.relative_to(ROOT))


if __name__ == "__main__":
    main()
