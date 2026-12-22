from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

from generate_steersman_artifacts import (
    BLACK,
    BRAND_GOLD,
    BRAND_YELLOW,
    CREAM,
    OUT,
    OUT_ASSETS,
    OUT_PDF,
    OUT_PREVIEW,
    clean_black_logo,
    draw_centered,
    draw_image_fit,
    ensure_dirs,
    register_fonts,
    render_pdf,
)


PANEL_W = 280 * mm
PANEL_H = 350 * mm
GUSSET = 120 * mm
HANDLE_W = 110 * mm
HANDLE_H = 35 * mm
PATCH_W = 160 * mm
PATCH_H = 65 * mm


def recolor_logo(source: Path, target: Path, color: tuple[int, int, int]) -> Path:
    from PIL import Image

    im = Image.open(source).convert("RGBA")
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    src = im.load()
    dst = out.load()
    for y in range(im.height):
        for x in range(im.width):
            _, _, _, a = src[x, y]
            if a:
                dst[x, y] = (*color, a)
    out.save(target)
    return target


def draw_handle(c: canvas.Canvas, body, ink, patch_fill=None) -> None:
    x = (PANEL_W - PATCH_W) / 2
    y = PANEL_H - 67 * mm
    if patch_fill:
        c.setFillColor(patch_fill)
        c.roundRect(x, y, PATCH_W, PATCH_H, 6 * mm, stroke=0, fill=1)
    c.setStrokeColor(ink)
    c.setLineWidth(1.2)
    c.roundRect(x, y, PATCH_W, PATCH_H, 6 * mm, stroke=1, fill=0)
    c.setFillColor(body)
    c.roundRect((PANEL_W - HANDLE_W) / 2, PANEL_H - 52 * mm, HANDLE_W, HANDLE_H, 17.5 * mm, stroke=1, fill=1)


def draw_bottle(c: canvas.Canvas, x: float, y: float, h: float, ink) -> None:
    w = h * 0.25
    c.setStrokeColor(ink)
    c.setLineWidth(1.1)
    c.roundRect(x - w / 2, y, w, h * 0.68, 3 * mm, stroke=1, fill=0)
    c.rect(x - w * 0.22, y + h * 0.67, w * 0.44, h * 0.25, stroke=1, fill=0)
    c.rect(x - w * 0.28, y + h * 0.9, w * 0.56, h * 0.06, stroke=1, fill=0)


def draw_can(c: canvas.Canvas, x: float, y: float, h: float, ink) -> None:
    w = h * 0.42
    c.setStrokeColor(ink)
    c.setLineWidth(1.1)
    c.roundRect(x - w / 2, y, w, h, 4 * mm, stroke=1, fill=0)
    c.ellipse(x - w / 2, y + h - 4 * mm, x + w / 2, y + h, stroke=1, fill=0)


def draw_capacity_grid(c: canvas.Canvas, x: float, y: float, ink) -> None:
    c.setStrokeColor(ink)
    c.setLineWidth(1.1)
    for row in range(2):
        for col in range(3):
            c.circle(x + col * 25 * mm, y - row * 24 * mm, 9.5 * mm, stroke=1, fill=0)


def side_text(c: canvas.Canvas, text: str, x: float, y: float, ink, size: float = 11) -> None:
    c.saveState()
    c.translate(x, y)
    c.rotate(90)
    draw_centered(c, text, 0, 0, "Helvetica-Bold", size, ink)
    c.restoreState()


def front_v01(c: canvas.Canvas, logo_black: Path) -> None:
    c.setFillColor(BRAND_YELLOW)
    c.rect(0, 0, PANEL_W, PANEL_H, stroke=0, fill=1)
    draw_handle(c, BRAND_YELLOW, BLACK)
    draw_image_fit(c, logo_black, 72 * mm, 112 * mm, 136 * mm, 136 * mm)
    draw_centered(c, "STEER YOUR OWN LIFE", PANEL_W / 2, 88 * mm, "Helvetica-Bold", 17)
    draw_centered(c, "CRAFT BEER & HARD SODA", PANEL_W / 2, 70 * mm, "Helvetica-Bold", 10)
    c.setStrokeColor(BLACK)
    c.line(76 * mm, 60 * mm, 204 * mm, 60 * mm)
    c.setStrokeColor(BRAND_GOLD)
    c.rect(10 * mm, 10 * mm, PANEL_W - 20 * mm, PANEL_H - 20 * mm, stroke=1, fill=0)


def back_v01(c: canvas.Canvas, logo_black: Path) -> None:
    c.setFillColor(BRAND_YELLOW)
    c.rect(0, 0, PANEL_W, PANEL_H, stroke=0, fill=1)
    draw_handle(c, BRAND_YELLOW, BLACK)
    draw_image_fit(c, logo_black, 90 * mm, 185 * mm, 100 * mm, 100 * mm)
    draw_centered(c, "6 SAMPLE CARRIER", PANEL_W / 2, 162 * mm, "Helvetica-Bold", 22)
    draw_centered(c, "FOR CANS OR BOTTLES", PANEL_W / 2, 145 * mm, "Helvetica-Bold", 10)
    draw_capacity_grid(c, 92 * mm, 112 * mm, BLACK)
    draw_bottle(c, 207 * mm, 90 * mm, 58 * mm, BLACK)
    draw_centered(c, "REINFORCED DIE-CUT HANDLE", PANEL_W / 2, 58 * mm, "Helvetica-Bold", 9)
    draw_centered(c, "280W x 350H x 120mm GUSSET", PANEL_W / 2, 43 * mm, "Helvetica", 9)


def front_v02(c: canvas.Canvas, logo_gold: Path) -> None:
    c.setFillColor(BLACK)
    c.rect(0, 0, PANEL_W, PANEL_H, stroke=0, fill=1)
    c.setFillColor(BRAND_YELLOW)
    c.rect(0, 0, 34 * mm, PANEL_H, stroke=0, fill=1)
    draw_handle(c, BLACK, BRAND_YELLOW, BRAND_YELLOW)
    draw_image_fit(c, logo_gold, 44 * mm, 96 * mm, 210 * mm, 210 * mm)
    side_text(c, "STEERSMAN BREWERY", 18 * mm, 132 * mm, BLACK)
    draw_centered(c, "6 SAMPLE CARRIER", PANEL_W / 2, 65 * mm, "Helvetica-Bold", 16, BRAND_YELLOW)
    draw_centered(c, "CRAFT BEER & HARD SODA", PANEL_W / 2, 51 * mm, "Helvetica-Bold", 8, BRAND_YELLOW)
    draw_centered(c, "4.5KG LOAD", PANEL_W / 2, 40 * mm, "Helvetica-Bold", 8, BRAND_YELLOW)


def back_v02(c: canvas.Canvas, logo_gold: Path) -> None:
    c.setFillColor(BLACK)
    c.rect(0, 0, PANEL_W, PANEL_H, stroke=0, fill=1)
    c.setFillColor(BRAND_YELLOW)
    c.rect(PANEL_W - 24 * mm, 0, 24 * mm, PANEL_H, stroke=0, fill=1)
    draw_handle(c, BLACK, BRAND_YELLOW, BRAND_YELLOW)
    draw_centered(c, "STEERSMAN", PANEL_W / 2, 218 * mm, "Bronco", 34, BRAND_YELLOW)
    draw_centered(c, "BREWERY", PANEL_W / 2, 197 * mm, "Helvetica-Bold", 12, BRAND_YELLOW)
    draw_image_fit(c, logo_gold, 98 * mm, 156 * mm, 84 * mm, 84 * mm)
    for x in [109 * mm, 140 * mm, 171 * mm]:
        draw_bottle(c, x, 106 * mm, 54 * mm, BRAND_YELLOW)
    draw_centered(c, "6 SAMPLE CARRIER", PANEL_W / 2, 82 * mm, "Helvetica-Bold", 14, BRAND_YELLOW)
    draw_centered(c, "4.5KG LOAD", PANEL_W / 2, 66 * mm, "Helvetica-Bold", 9, BRAND_YELLOW)
    side_text(c, "STEER YOUR OWN LIFE", PANEL_W - 12 * mm, 102 * mm, BLACK, 8)


def front_v03(c: canvas.Canvas, logo_black: Path) -> None:
    body = HexColor("#FFF2D3")
    c.setFillColor(body)
    c.rect(0, 0, PANEL_W, PANEL_H, stroke=0, fill=1)
    c.setFillColor(BRAND_YELLOW)
    c.rect(0, 0, 18 * mm, PANEL_H, stroke=0, fill=1)
    c.rect(PANEL_W - 18 * mm, 0, 18 * mm, PANEL_H, stroke=0, fill=1)
    draw_handle(c, body, BRAND_GOLD, BRAND_YELLOW)
    draw_image_fit(c, logo_black, 116 * mm, 198 * mm, 48 * mm, 48 * mm)
    draw_centered(c, "STEERSMAN", PANEL_W / 2, 161 * mm, "Bronco", 42)
    draw_centered(c, "BREWERY", PANEL_W / 2, 140 * mm, "Helvetica", 14, BRAND_GOLD)
    draw_centered(c, "STEER YOUR OWN LIFE", PANEL_W / 2, 116 * mm, "Helvetica-Bold", 12)
    c.setFillColor(BRAND_YELLOW)
    c.roundRect(87 * mm, 92 * mm, 106 * mm, 19 * mm, 2 * mm, stroke=0, fill=1)
    draw_centered(c, "CRAFT BEER & HARD SODA", PANEL_W / 2, 98 * mm, "Helvetica-Bold", 8)
    side_text(c, "STEER YOUR OWN LIFE", 9 * mm, 86 * mm, BLACK, 8)
    side_text(c, "STEER YOUR OWN LIFE", PANEL_W - 9 * mm, 86 * mm, BLACK, 8)


def back_v03(c: canvas.Canvas, logo_black: Path) -> None:
    body = HexColor("#FFF2D3")
    c.setFillColor(body)
    c.rect(0, 0, PANEL_W, PANEL_H, stroke=0, fill=1)
    c.setFillColor(BRAND_YELLOW)
    c.rect(0, 0, 18 * mm, PANEL_H, stroke=0, fill=1)
    c.rect(PANEL_W - 18 * mm, 0, 18 * mm, PANEL_H, stroke=0, fill=1)
    draw_handle(c, body, BRAND_GOLD, BRAND_YELLOW)
    draw_centered(c, "6 CANS OR BOTTLES", PANEL_W / 2, 226 * mm, "Helvetica-Bold", 15)
    for x in [112 * mm, 140 * mm, 168 * mm]:
        draw_bottle(c, x, 132 * mm, 74 * mm, HexColor("#C9B37A"))
    draw_image_fit(c, logo_black, 107 * mm, 120 * mm, 66 * mm, 66 * mm)
    draw_centered(c, "STEER YOUR OWN LIFE", PANEL_W / 2, 99 * mm, "Helvetica-Bold", 12)
    c.setFillColor(BRAND_YELLOW)
    c.roundRect(86 * mm, 74 * mm, 108 * mm, 18 * mm, 2 * mm, stroke=0, fill=1)
    draw_centered(c, "CRAFT BEER & HARD SODA", PANEL_W / 2, 80 * mm, "Helvetica-Bold", 8)


VARIANTS = [
    {
        "slug": "v01-heritage-carrier",
        "title": "Sample Bag V01 - Heritage Carrier",
        "material": "Opaque warm yellow LDPE/PE film, 1-color black print.",
        "front": front_v01,
        "back": back_v01,
    },
    {
        "slug": "v02-modern-black-panel",
        "title": "Sample Bag V02 - Modern Black Panel",
        "material": "Matte black LDPE/PE film, yellow print; vendor to confirm ink opacity.",
        "front": front_v02,
        "back": back_v02,
    },
    {
        "slug": "v03-clean-retail-sample",
        "title": "Sample Bag V03 - Clean Retail Sample",
        "material": "Warm cream/yellow opaque LDPE/PE film, black print with yellow side/handle panels.",
        "front": front_v03,
        "back": back_v03,
    },
]


def draw_spec_page(c: canvas.Canvas, variant: dict, logo_black: Path, logo_gold: Path) -> None:
    page_w = 650 * mm
    page_h = 430 * mm
    c.setPageSize((page_w, page_h))
    c.setFillColor(colors.white)
    c.rect(0, 0, page_w, page_h, stroke=0, fill=1)
    c.setFillColor(BLACK)
    c.setFont("Helvetica-Bold", 18)
    c.drawString(20 * mm, page_h - 24 * mm, f"{variant['title']} Dieline - 100% Scale")
    c.setFont("Helvetica", 9)
    c.drawString(20 * mm, page_h - 31 * mm, f"Finished size: 280W x 350H x 120mm bottom gusset. {variant['material']}")
    left_x = 20 * mm
    right_x = 330 * mm
    panel_y = 45 * mm
    for x, label, side in [(left_x, "FRONT", "front"), (right_x, "BACK", "back")]:
        c.saveState()
        c.translate(x, panel_y)
        variant[side](c, logo_gold if variant["slug"] == "v02-modern-black-panel" else logo_black)
        c.restoreState()
        c.setStrokeColor(colors.magenta)
        c.setDash(6, 3)
        c.rect(x, panel_y, PANEL_W, PANEL_H)
        c.setDash()
        c.setFillColor(BLACK)
        c.setFont("Helvetica-Bold", 10)
        c.drawCentredString(x + PANEL_W / 2, panel_y + PANEL_H + 6 * mm, label)
    c.setStrokeColor(colors.blue)
    c.setDash(4, 3)
    c.line(left_x, panel_y + 35 * mm, left_x + PANEL_W, panel_y + 35 * mm)
    c.line(right_x, panel_y + 35 * mm, right_x + PANEL_W, panel_y + 35 * mm)
    c.setDash()
    c.setFillColor(colors.blue)
    c.setFont("Helvetica", 8)
    c.drawString(20 * mm, 27 * mm, "Blue guide: bottom gusset fold reference. Magenta guide: cut/seal edge. Guides are not print artwork.")
    c.drawString(20 * mm, 18 * mm, "Quote notes: confirm handle reinforcement, film thickness for 4.5kg real-use load, 9kg static test, sample fee, and MOQ.")
    c.showPage()


def draw_quote_page(c: canvas.Canvas, variant: dict) -> None:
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
        f"Design: {variant['title']}.",
        "Product: Reinforced plastic sample bag for Steersman Brewery.",
        "Finished size: 280mm W x 350mm H x 120mm bottom gusset.",
        f"Material/print: {variant['material']}",
        "Load: carry 6 cans or bottles, approx. 4.5kg real-use, 9kg static test target.",
        "Handle: reinforced die-cut handle, hole 110 x 35mm, patch 160 x 65mm.",
        "",
        "Ask vendor to confirm: film thickness, sample timing, MOQ by kg or pcs,",
        "print cost, reinforced-handle option, delivery timing in HCMC, and loaded",
        "sample before mass production.",
    ]
    for line in lines:
        c.drawString(22 * mm, y, line)
        y -= 7 * mm


def make_variant_pdf(variant: dict, logo_black: Path, logo_gold: Path) -> Path:
    path = OUT_PDF / f"steersman-sample-bag-{variant['slug']}.pdf"
    logo = logo_gold if variant["slug"] == "v02-modern-black-panel" else logo_black
    c = canvas.Canvas(str(path), pagesize=(PANEL_W, PANEL_H))
    variant["front"](c, logo)
    c.showPage()
    variant["back"](c, logo)
    c.showPage()
    draw_spec_page(c, variant, logo_black, logo_gold)
    draw_quote_page(c, variant)
    c.save()
    return path


def main() -> None:
    ensure_dirs()
    register_fonts()
    logo_black = clean_black_logo()
    logo_gold = recolor_logo(logo_black, OUT_ASSETS / "logo-gold-only.png", (242, 194, 47))
    outputs = [make_variant_pdf(variant, logo_black, logo_gold) for variant in VARIANTS]
    previews = []
    for path in outputs:
        previews.extend(render_pdf(path, path.stem, dpi=130))
    manifest = OUT / "sample-bag-variants-manifest.txt"
    manifest.write_text(
        "Steersman sample bag variant PDFs\n\n"
        + "\n".join(f"- {p.relative_to(Path.cwd())}" for p in outputs + previews)
        + "\n",
        encoding="utf-8",
    )
    print("Generated:")
    for path in outputs + previews + [manifest]:
        print(path.relative_to(Path.cwd()))


if __name__ == "__main__":
    main()
