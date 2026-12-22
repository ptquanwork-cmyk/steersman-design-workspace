from __future__ import annotations

import shutil
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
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
    TMP,
    clean_black_logo,
    draw_centered,
    draw_image_fit,
    ensure_dirs,
    register_fonts,
    render_pdf,
)
from generate_sample_bag_variants import recolor_logo


W = 280
H = 350
SIDE = 120
BOTTOM = 120
PATCH = (60, 267, 160, 65)
HOLE = (85, 282, 110, 35)


def p(mm_value: float) -> float:
    return mm_value * mm


def draw_dim(c: canvas.Canvas, x1, y1, x2, y2, label, vertical=False) -> None:
    c.setStrokeColor(colors.HexColor("#4C4C4C"))
    c.setFillColor(colors.HexColor("#222222"))
    c.setLineWidth(0.45)
    c.line(x1, y1, x2, y2)
    tick = 3 * mm
    if vertical:
        c.line(x1 - tick, y1, x1 + tick, y1)
        c.line(x2 - tick, y2, x2 + tick, y2)
        c.saveState()
        c.translate(x1 + 5 * mm, (y1 + y2) / 2)
        c.rotate(90)
        c.setFont("Helvetica-Bold", 7)
        c.drawCentredString(0, 0, label)
        c.restoreState()
    else:
        c.line(x1, y1 - tick, x1, y1 + tick)
        c.line(x2, y2 - tick, x2, y2 + tick)
        c.setFont("Helvetica-Bold", 7)
        c.drawCentredString((x1 + x2) / 2, y1 - 5 * mm, label)


def draw_handle_real(c: canvas.Canvas, body, ink, patch_fill=None, dashed=False) -> None:
    x, y, w, h = PATCH
    hx, hy, hw, hh = HOLE
    if patch_fill:
        c.setFillColor(patch_fill)
        c.roundRect(x, y, w, h, 7, stroke=0, fill=1)
    c.setStrokeColor(ink)
    c.setLineWidth(1.1)
    if dashed:
        c.setDash(2, 2)
    c.roundRect(x, y, w, h, 7, stroke=1, fill=0)
    c.setDash()
    c.setFillColor(body)
    c.roundRect(hx, hy, hw, hh, 17.5, stroke=1, fill=1)


def draw_logo(c: canvas.Canvas, logo: Path, x, y, w, h) -> None:
    draw_image_fit(c, logo, x, y, w, h)


def label_box(c: canvas.Canvas, x, y, w, h, label, ink=colors.red) -> None:
    c.setStrokeColor(ink)
    c.setLineWidth(0.5)
    c.setDash(3, 2)
    c.rect(x, y, w, h, stroke=1, fill=0)
    c.setDash()
    c.setFillColor(ink)
    c.setFont("Helvetica", 5.5)
    c.drawString(max(x + 2, 2), y + h + 2, label)


def draw_bottle_real(c: canvas.Canvas, x, y, h, ink) -> None:
    w = h * 0.25
    c.setStrokeColor(ink)
    c.setLineWidth(1)
    c.roundRect(x - w / 2, y, w, h * 0.68, 3, stroke=1, fill=0)
    c.rect(x - w * 0.22, y + h * 0.67, w * 0.44, h * 0.25, stroke=1, fill=0)
    c.rect(x - w * 0.28, y + h * 0.9, w * 0.56, h * 0.06, stroke=1, fill=0)


def draw_can_real(c: canvas.Canvas, x, y, h, ink) -> None:
    w = h * 0.42
    c.setStrokeColor(ink)
    c.setLineWidth(1)
    c.roundRect(x - w / 2, y, w, h, 4, stroke=1, fill=0)


def draw_capacity(c: canvas.Canvas, cx, cy, ink) -> None:
    c.setStrokeColor(ink)
    c.setLineWidth(1)
    for row in range(2):
        for col in range(3):
            c.circle(cx + col * 22, cy - row * 22, 8.5, stroke=1, fill=0)


def side_text_real(c: canvas.Canvas, text, x, y, ink, size=12) -> None:
    c.saveState()
    c.translate(x, y)
    c.rotate(90)
    c.setFillColor(ink)
    c.setFont("Bronco", size)
    c.drawCentredString(0, 0, text)
    c.restoreState()


def v01(face: str, c: canvas.Canvas, logo_black: Path, logo_gold: Path, guides=False) -> None:
    body = BRAND_YELLOW
    ink = BLACK
    c.setFillColor(body)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    if face in {"front", "back"}:
        draw_handle_real(c, body, ink, dashed=guides)
    if face == "front":
        draw_logo(c, logo_black, 66, 124, 148, 148)
        draw_centered(c, "STEER YOUR OWN LIFE", W / 2, 101, "Bronco", 22, ink)
        c.setStrokeColor(ink)
        c.line(72, 86, 208, 86)
        draw_centered(c, "CRAFT BEER & HARD SODA", W / 2, 75, "Helvetica-Bold", 8.5, ink)
        c.setStrokeColor(BRAND_GOLD)
        c.rect(10, 10, W - 20, H - 20, stroke=1, fill=0)
        if guides:
            label_box(c, 66, 124, 148, 148, "logo 148x148")
            label_box(c, 42, 93, 196, 22, "headline 196x22")
            label_box(c, 78, 69, 124, 12, "subline 124x12")
    elif face == "back":
        draw_logo(c, logo_black, 86, 184, 108, 108)
        draw_centered(c, "6 SAMPLE", W / 2, 158, "Helvetica-Bold", 17, ink)
        draw_centered(c, "CARRIER", W / 2, 140, "Helvetica-Bold", 17, ink)
        draw_centered(c, "FOR CANS OR BOTTLES", W / 2, 122, "Helvetica-Bold", 8, ink)
        draw_capacity(c, 86, 94, ink)
        draw_bottle_real(c, 198, 70, 55, ink)
        draw_centered(c, "REINFORCED DIE-CUT HANDLE", W / 2, 45, "Helvetica-Bold", 7, ink)
        draw_centered(c, "280W x 350H x 120mm GUSSET", W / 2, 32, "Helvetica", 7, ink)
        if guides:
            label_box(c, 86, 184, 108, 108, "logo 108x108")
            label_box(c, 56, 135, 168, 32, "capacity title 168x32")
    elif face == "side":
        c.setFillColor(body)
        c.rect(0, 0, SIDE, H, stroke=0, fill=1)
        side_text_real(c, "STEER YOUR OWN LIFE", SIDE / 2, 180, ink, 13)
        draw_logo(c, logo_black, 41, 34, 38, 38)
        if guides:
            label_box(c, 41, 34, 38, 38, "side logo 38x38")


def v02(face: str, c: canvas.Canvas, logo_black: Path, logo_gold: Path, guides=False) -> None:
    body = BLACK
    ink = BRAND_YELLOW
    c.setFillColor(body)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    if face == "front":
        c.setFillColor(BRAND_YELLOW)
        c.rect(0, 0, 28, H, stroke=0, fill=1)
        draw_handle_real(c, body, ink, BRAND_YELLOW, dashed=guides)
        draw_logo(c, logo_gold, -50, 105, 250, 250)
        draw_centered(c, "6 SAMPLE CARRIER", W / 2, 62, "Helvetica-Bold", 16, ink)
        draw_centered(c, "CRAFT BEER & HARD SODA", W / 2, 48, "Helvetica-Bold", 8, colors.white)
        draw_centered(c, "4.5KG LOAD", W / 2, 35, "Helvetica-Bold", 9, ink)
        if guides:
            label_box(c, -50, 105, 250, 250, "cropped logo 250x250", colors.red)
            label_box(c, 54, 52, 172, 22, "title 172x22", colors.red)
    elif face == "back":
        c.setFillColor(BRAND_YELLOW)
        c.rect(W - 24, 0, 24, H, stroke=0, fill=1)
        draw_handle_real(c, body, ink, BRAND_YELLOW, dashed=guides)
        draw_centered(c, "STEERSMAN", W / 2, 219, "Bronco", 34, ink)
        draw_centered(c, "BREWERY", W / 2, 197, "Bronco", 17, ink)
        for x in [100, 140, 180]:
            draw_bottle_real(c, x, 112, 62, ink)
        draw_centered(c, "6 SAMPLE CARRIER", W / 2, 82, "Helvetica-Bold", 15, ink)
        draw_centered(c, "CRAFT BEER & HARD SODA", W / 2, 68, "Helvetica-Bold", 8, colors.white)
        draw_centered(c, "4.5KG LOAD", W / 2, 55, "Helvetica-Bold", 9, ink)
        draw_logo(c, logo_gold, 238, 38, 32, 32)
        if guides:
            label_box(c, 64, 196, 152, 32, "wordmark 152x32", colors.red)
            label_box(c, 82, 112, 116, 62, "bottle icons 116x62", colors.red)
    elif face == "side":
        c.setFillColor(BRAND_YELLOW)
        c.rect(0, 0, SIDE, H, stroke=0, fill=1)
        side_text_real(c, "STEERSMAN BREWERY", SIDE / 2, 181, BLACK, 15)
        draw_logo(c, logo_black, 41, 34, 38, 38)
        if guides:
            label_box(c, 41, 34, 38, 38, "side logo 38x38", colors.red)


def v03(face: str, c: canvas.Canvas, logo_black: Path, logo_gold: Path, guides=False) -> None:
    body = HexColor("#FFF0CF")
    ink = BLACK
    c.setFillColor(body)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    if face in {"front", "back"}:
        c.setFillColor(BRAND_YELLOW)
        c.rect(0, 0, 18, H, stroke=0, fill=1)
        c.rect(W - 18, 0, 18, H, stroke=0, fill=1)
        draw_handle_real(c, body, BRAND_GOLD, BRAND_YELLOW, dashed=guides)
    if face == "front":
        draw_logo(c, logo_black, 113, 203, 54, 54)
        draw_centered(c, "STEERSMAN", W / 2, 161, "Bronco", 41, ink)
        draw_centered(c, "BREWERY", W / 2, 140, "Bronco", 21, BRAND_GOLD)
        draw_centered(c, "STEER YOUR OWN LIFE", W / 2, 116, "Helvetica-Bold", 13, ink)
        c.setFillColor(BRAND_YELLOW)
        c.roundRect(83, 89, 114, 20, 2, stroke=0, fill=1)
        draw_centered(c, "CRAFT BEER & HARD SODA", W / 2, 95, "Helvetica-Bold", 8, ink)
        if guides:
            label_box(c, 113, 203, 54, 54, "logo 54x54")
            label_box(c, 44, 151, 192, 32, "wordmark 192x32")
            label_box(c, 83, 89, 114, 20, "yellow label 114x20")
    elif face == "back":
        draw_centered(c, "6 CANS OR BOTTLES", W / 2, 226, "Helvetica-Bold", 15, ink)
        for x in [104, 140, 176]:
            draw_bottle_real(c, x, 126, 74, HexColor("#CDBB82"))
        draw_logo(c, logo_black, 106, 119, 68, 68)
        draw_centered(c, "STEER YOUR OWN LIFE", W / 2, 98, "Helvetica-Bold", 12, ink)
        c.setFillColor(BRAND_YELLOW)
        c.roundRect(82, 72, 116, 20, 2, stroke=0, fill=1)
        draw_centered(c, "CRAFT BEER & HARD SODA", W / 2, 78, "Helvetica-Bold", 8, ink)
        if guides:
            label_box(c, 82, 126, 116, 74, "bottle silhouettes 116x74")
            label_box(c, 106, 119, 68, 68, "logo 68x68")
    elif face == "side":
        c.setFillColor(BRAND_YELLOW)
        c.rect(0, 0, SIDE, H, stroke=0, fill=1)
        side_text_real(c, "STEER YOUR OWN LIFE", SIDE / 2, 181, ink, 13)
        draw_logo(c, logo_black, 41, 34, 38, 38)
        if guides:
            label_box(c, 41, 34, 38, 38, "side logo 38x38")


VARIANTS = [
    {
        "slug": "v01-heritage-carrier",
        "title": "SAMPLE BAG V01 HERITAGE CARRIER",
        "draw": v01,
        "material": "Opaque yellow LDPE/PE, 1-color black print",
    },
    {
        "slug": "v02-modern-black-panel",
        "title": "SAMPLE BAG V02 MODERN BLACK PANEL",
        "draw": v02,
        "material": "Opaque black LDPE/PE with yellow side/handle panels, yellow ink",
    },
    {
        "slug": "v03-clean-retail-sample",
        "title": "SAMPLE BAG V03 CLEAN RETAIL SAMPLE",
        "draw": v03,
        "material": "Warm cream LDPE/PE with yellow side/handle panels, black ink",
    },
]


PLACEMENTS = {
    "v01-heritage-carrier": [
        ("Front logo", "front", 66, 124, 148, 148),
        ("Front headline", "front", 42, 93, 196, 22),
        ("Front subline", "front", 78, 69, 124, 12),
        ("Back logo", "back", 86, 184, 108, 108),
        ("Back capacity title", "back", 56, 135, 168, 32),
        ("Side logo", "side", 41, 34, 38, 38),
    ],
    "v02-modern-black-panel": [
        ("Front cropped logo", "front", -50, 105, 250, 250),
        ("Front title", "front", 54, 52, 172, 22),
        ("Back wordmark", "back", 64, 196, 152, 32),
        ("Back bottle icons", "back", 82, 112, 116, 62),
        ("Side wordmark", "side", 47, 94, 26, 174),
        ("Side logo", "side", 41, 34, 38, 38),
    ],
    "v03-clean-retail-sample": [
        ("Front logo", "front", 113, 203, 54, 54),
        ("Front wordmark", "front", 44, 151, 192, 32),
        ("Front yellow label", "front", 83, 89, 114, 20),
        ("Back bottle silhouettes", "back", 82, 126, 116, 74),
        ("Back logo", "back", 106, 119, 68, 68),
        ("Side logo", "side", 41, 34, 38, 38),
    ],
}


def draw_panel(c: canvas.Canvas, draw_fn, face, x, y, scale, logo_black, logo_gold, guides=False) -> None:
    c.saveState()
    c.translate(x, y)
    c.scale(mm * scale, mm * scale)
    draw_fn(face, c, logo_black, logo_gold, guides=guides)
    c.restoreState()


def draw_mockup(c: canvas.Canvas, draw_fn, x, y, scale, logo_black, logo_gold, slug) -> None:
    # ponytail: lightweight mockup only; use a real 3D render if production photography matters.
    c.saveState()
    c.translate(x, y)
    c.scale(mm * scale, mm * scale)
    if slug == "v02-modern-black-panel":
        c.setFillColor(BRAND_YELLOW)
    else:
        c.setFillColor(HexColor("#DCA91E"))
    side = c.beginPath()
    side.moveTo(0, 0)
    side.lineTo(SIDE * 0.45, 18)
    side.lineTo(SIDE * 0.45, H - 18)
    side.lineTo(0, H - 2)
    side.close()
    c.drawPath(side, stroke=0, fill=1)
    c.setStrokeColor(HexColor("#7A621D"))
    c.line(SIDE * 0.45, 18, SIDE * 0.45, H - 18)
    c.translate(SIDE * 0.45, 0)
    draw_fn("front", c, logo_black, logo_gold, guides=False)
    c.setFillColor(colors.Color(1, 1, 1, alpha=0.10))
    for i in range(7):
        c.rect(18 + i * 30, 0, 10, H, stroke=0, fill=1)
    c.restoreState()


def draw_overview_page(c: canvas.Canvas, variant, logo_black, logo_gold) -> None:
    page_w = 650 * mm
    page_h = 430 * mm
    c.setPageSize((page_w, page_h))
    c.setFillColor(HexColor("#F7F2EA"))
    c.rect(0, 0, page_w, page_h, stroke=0, fill=1)
    c.setFillColor(BLACK)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(10 * mm, page_h - 12 * mm, variant["title"])

    draw_mockup(c, variant["draw"], 14 * mm, 25 * mm, 0.92, logo_black, logo_gold, variant["slug"])
    draw_panel(c, variant["draw"], "front", 360 * mm, 112 * mm, 0.78, logo_black, logo_gold, guides=True)
    draw_dim(c, 360 * mm, 104 * mm, (360 + W * 0.78) * mm, 104 * mm, "280mm")
    draw_dim(c, (360 + W * 0.78 + 8) * mm, 112 * mm, (360 + W * 0.78 + 8) * mm, (112 + H * 0.78) * mm, "350mm", vertical=True)

    x = 590 * mm
    y = 308 * mm
    c.setFillColor(BLACK)
    c.circle(x - 9 * mm, y, 4 * mm, stroke=0, fill=1)
    c.circle(x, y, 4 * mm, stroke=0, fill=1)
    c.circle(x + 9 * mm, y, 4 * mm, stroke=0, fill=1)
    c.circle(x - 9 * mm, y - 10 * mm, 4 * mm, stroke=0, fill=1)
    c.circle(x, y - 10 * mm, 4 * mm, stroke=0, fill=1)
    c.circle(x + 9 * mm, y - 10 * mm, 4 * mm, stroke=0, fill=1)
    draw_centered(c, "6 SAMPLE", x, y - 25 * mm, "Helvetica-Bold", 10)
    draw_centered(c, "CARRIER", x, y - 31 * mm, "Helvetica-Bold", 10)

    draw_dim(c, x - 25 * mm, y - 80 * mm, x + 25 * mm, y - 80 * mm, "120mm SIDE")
    c.setFont("Helvetica-Bold", 10)
    c.drawCentredString(x, y - 104 * mm, "FOR CANS")
    c.drawCentredString(x, y - 111 * mm, "OR BOTTLES")

    c.setFillColor(colors.white)
    c.roundRect(344 * mm, 25 * mm, 250 * mm, 60 * mm, 4 * mm, stroke=0, fill=1)
    c.setFillColor(BLACK)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(354 * mm, 67 * mm, "SPECIFICATION")
    c.setFont("Helvetica", 8)
    lines = [
        "SIZE: 280W x 350H x 120mm side/bottom gusset",
        f"MATERIAL: {variant['material']}",
        "HANDLE: reinforced die-cut, patch 160W x 65H, hole 110W x 35H",
        "CAPACITY: 6 cans or bottles, target 4.5kg real-use / 9kg static test",
    ]
    yy = 54 * mm
    for line in lines:
        c.drawString(354 * mm, yy, f"- {line}")
        yy -= 9 * mm
    c.showPage()


def draw_dieline_page(c: canvas.Canvas, variant, logo_black, logo_gold) -> None:
    page_w = 780 * mm
    page_h = 430 * mm
    c.setPageSize((page_w, page_h))
    c.setFillColor(colors.white)
    c.rect(0, 0, page_w, page_h, stroke=0, fill=1)
    c.setFillColor(BLACK)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(14 * mm, page_h - 18 * mm, f"{variant['title']} - DETAILED ARTWORK + DIMENSIONS")
    c.setFont("Helvetica", 8)
    c.drawString(14 * mm, page_h - 25 * mm, "All coordinates are in millimeters from the bottom-left corner of each face. Magenta boxes mark graphic bounds.")

    scale = 0.76
    y = 50 * mm
    positions = [
        ("FRONT 280W x 350H", "front", 14 * mm, y),
        ("BACK 280W x 350H", "back", 250 * mm, y),
        ("LEFT SIDE 120W x 350H", "side", 486 * mm, y),
        ("RIGHT SIDE 120W x 350H", "side", 610 * mm, y),
    ]
    for label, face, x, py in positions:
        draw_panel(c, variant["draw"], face, x, py, scale, logo_black, logo_gold, guides=True)
        c.setStrokeColor(colors.magenta)
        c.setDash(5, 3)
        width = W if face in {"front", "back"} else SIDE
        c.rect(x, py, width * scale * mm, H * scale * mm, stroke=1, fill=0)
        c.setDash()
        c.setFillColor(BLACK)
        c.setFont("Helvetica-Bold", 8)
        c.drawCentredString(x + width * scale * mm / 2, py + H * scale * mm + 6 * mm, label)
        draw_dim(c, x, py - 7 * mm, x + width * scale * mm, py - 7 * mm, f"{width}mm")
        draw_dim(c, x + width * scale * mm + 6 * mm, py, x + width * scale * mm + 6 * mm, py + H * scale * mm, "350mm", vertical=True)

    c.setFillColor(HexColor("#F7F2EA"))
    c.rect(14 * mm, 16 * mm, 260 * mm, 22 * mm, stroke=0, fill=1)
    c.setFillColor(BLACK)
    c.setFont("Helvetica-Bold", 8)
    c.drawString(18 * mm, 30 * mm, "BOTTOM GUSSET")
    c.setFont("Helvetica", 8)
    c.drawString(18 * mm, 23 * mm, "280mm width x 120mm depth. Match body color/side panel color per selected version.")
    c.showPage()


def draw_table_page(c: canvas.Canvas, variant) -> None:
    c.setPageSize(A4)
    aw, ah = A4
    c.setFillColor(colors.white)
    c.rect(0, 0, aw, ah, stroke=0, fill=1)
    c.setFillColor(BLACK)
    c.setFont("Helvetica-Bold", 13)
    c.drawString(18 * mm, ah - 22 * mm, variant["title"])
    c.setFont("Helvetica-Bold", 11)
    c.drawString(18 * mm, ah - 29 * mm, "GRAPHIC PLACEMENT TABLE")
    c.setFont("Helvetica", 9)
    c.drawString(18 * mm, ah - 39 * mm, "Origin: bottom-left of each face. Units: mm. Finished bag: front/back 280x350, side 120x350, bottom 280x120.")
    c.drawString(18 * mm, ah - 46 * mm, "Handle patch: x=60 y=267 w=160 h=65. Handle hole: x=85 y=282 w=110 h=35.")

    x0 = 18 * mm
    y = ah - 65 * mm
    cols = [0, 60, 92, 116, 140, 164]
    headers = ["Graphic", "Face", "X", "Y", "W", "H"]
    c.setFillColor(HexColor("#F2C22F"))
    c.rect(x0, y - 5 * mm, 178 * mm, 9 * mm, stroke=0, fill=1)
    c.setFillColor(BLACK)
    c.setFont("Helvetica-Bold", 8)
    for h, dx in zip(headers, cols):
        c.drawString(x0 + dx * mm, y - 2 * mm, h)
    y -= 12 * mm
    c.setFont("Helvetica", 8)
    for row in PLACEMENTS[variant["slug"]]:
        for value, dx in zip(row, cols):
            c.drawString(x0 + dx * mm, y, str(value))
        y -= 8 * mm
    y -= 8 * mm
    c.setFont("Helvetica-Bold", 10)
    c.drawString(x0, y, "Vendor checks")
    y -= 9 * mm
    c.setFont("Helvetica", 8.5)
    for line in [
        "Confirm material thickness for 4.5kg carry load and 9kg static load test.",
        "Confirm reinforced die-cut handle construction before mass production.",
        "Confirm side gusset print alignment if printing on side panels.",
        "Request one loaded sample with 6 cans/bottles before bulk order.",
    ]:
        c.drawString(x0, y, f"- {line}")
        y -= 7 * mm
    c.showPage()


def make_pdf(variant, logo_black, logo_gold) -> Path:
    target = OUT_PDF / f"steersman-sample-bag-{variant['slug']}.pdf"
    c = canvas.Canvas(str(target))
    draw_overview_page(c, variant, logo_black, logo_gold)
    draw_dieline_page(c, variant, logo_black, logo_gold)
    draw_table_page(c, variant)
    c.save()
    return target


def make_contact(previews: list[Path]) -> Path:
    from PIL import Image, ImageDraw

    overview = [p for p in previews if p.name.endswith("page-1.png")]
    thumbs = []
    for path in overview:
        im = Image.open(path).convert("RGB")
        im.thumbnail((720, 500))
        tile = Image.new("RGB", (760, 560), (245, 242, 235))
        tile.paste(im, ((760 - im.width) // 2, 44))
        d = ImageDraw.Draw(tile)
        d.text((20, 16), path.stem.replace("steersman-sample-bag-", "").upper(), fill=(20, 20, 20))
        thumbs.append(tile)
    sheet = Image.new("RGB", (760 * len(thumbs), 560), (225, 222, 216))
    for i, thumb in enumerate(thumbs):
        sheet.paste(thumb, (760 * i, 0))
    target = OUT_PREVIEW / "sample-bag-technical-layouts-contact-sheet.png"
    sheet.save(target)
    return target


def main() -> None:
    ensure_dirs()
    register_fonts()
    logo_black = clean_black_logo()
    logo_gold = recolor_logo(logo_black, OUT_ASSETS / "logo-gold-only.png", (242, 194, 47))
    pdfs = [make_pdf(variant, logo_black, logo_gold) for variant in VARIANTS]
    previews: list[Path] = []
    for pdf in pdfs:
        previews.extend(render_pdf(pdf, pdf.stem, dpi=120))
    contact = make_contact(previews)
    manifest = OUT / "sample-bag-technical-layouts-manifest.txt"
    manifest.write_text(
        "Steersman sample bag technical layouts\n\n"
        + "\n".join(f"- {path.relative_to(Path.cwd())}" for path in [*pdfs, *previews, contact])
        + "\n",
        encoding="utf-8",
    )
    print("Generated:")
    for path in [*pdfs, contact, manifest]:
        print(path.relative_to(Path.cwd()))


if __name__ == "__main__":
    main()
