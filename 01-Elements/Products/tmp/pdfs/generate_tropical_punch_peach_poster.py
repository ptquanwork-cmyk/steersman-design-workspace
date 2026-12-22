# -*- coding: utf-8 -*-
from pathlib import Path
import math

from PIL import Image, ImageFilter
from reportlab.lib.colors import Color, HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output" / "pdf"
TMP = ROOT / "tmp" / "pdfs" / "poster_assets"
OUT.mkdir(parents=True, exist_ok=True)
TMP.mkdir(parents=True, exist_ok=True)

PDF_PATH = OUT / "Tropical_Punch_Peach_Poster.pdf"

# Same page size as Standee.pdf: 800 x 1800 mm.
W, H = 2267.76, 5102.4


def font(name, *paths, fallback="Helvetica"):
    for path in paths:
        p = Path(path)
        if p.exists():
            pdfmetrics.registerFont(TTFont(name, str(p)))
            return name
    return fallback


HEAD = font("ImpactLocal", r"C:\Windows\Fonts\impact.ttf", fallback="Helvetica-Bold")
BODY = font("ArialLocal", r"C:\Windows\Fonts\arial.ttf")
BOLD = font("ArialBoldLocal", r"C:\Windows\Fonts\arialbd.ttf", fallback="Helvetica-Bold")
SERIF = font("GeorgiaBoldLocal", r"C:\Windows\Fonts\georgiab.ttf", fallback="Times-Bold")


def y(top):
    return H - top


def rgb(hex_value, alpha=1):
    c = HexColor(hex_value)
    return Color(c.red, c.green, c.blue, alpha=alpha)


def mix(a, b, t):
    ca, cb = HexColor(a), HexColor(b)
    return Color(
        ca.red + (cb.red - ca.red) * t,
        ca.green + (cb.green - ca.green) * t,
        ca.blue + (cb.blue - ca.blue) * t,
    )


def set_alpha(c, fill=None, stroke=None):
    if fill is not None and hasattr(c, "setFillAlpha"):
        c.setFillAlpha(fill)
    if stroke is not None and hasattr(c, "setStrokeAlpha"):
        c.setStrokeAlpha(stroke)


def path_from_top(c, points):
    p = c.beginPath()
    p.moveTo(points[0][0], y(points[0][1]))
    for x0, t0 in points[1:]:
        p.lineTo(x0, y(t0))
    p.close()
    return p


def draw_gradient_poly(c, points, top_color, bottom_color, steps=120):
    p = path_from_top(c, points)
    ys = [y(t0) for _, t0 in points]
    y_min, y_max = min(ys), max(ys)
    c.saveState()
    c.clipPath(p, stroke=0, fill=0)
    stripe = (y_max - y_min) / steps + 1
    for i in range(steps):
        f = i / max(1, steps - 1)
        c.setFillColor(mix(bottom_color, top_color, f))
        c.rect(-30, y_min + i * stripe, W + 60, stripe + 1, stroke=0, fill=1)
    c.restoreState()


def fill_poly(c, points, color, alpha=1):
    c.saveState()
    set_alpha(c, fill=alpha)
    c.setFillColor(color)
    c.drawPath(path_from_top(c, points), stroke=0, fill=1)
    c.restoreState()


def shadowed(src, dst):
    im = Image.open(src).convert("RGBA")
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    pad = 110
    out = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    alpha = im.getchannel("A").filter(ImageFilter.GaussianBlur(34))
    shadow = Image.new("RGBA", im.size, (0, 0, 0, 110))
    out.paste(shadow, (pad + 24, pad + 34), alpha)
    out.alpha_composite(im, (pad, pad))
    out.save(dst)
    return dst


def draw_image_h(c, path, x0, top, height):
    img = ImageReader(str(path))
    iw, ih = img.getSize()
    width = height * iw / ih
    c.drawImage(img, x0, y(top + height), width=width, height=height, mask="auto")
    return width


def draw_shadow_text(c, text, x0, top, size, fill, shadow, font_name=HEAD, angle=0, center=False):
    c.saveState()
    c.translate(x0, y(top))
    c.rotate(angle)
    c.setFont(font_name, size)
    start = -pdfmetrics.stringWidth(text, font_name, size) / 2 if center else 0
    c.setFillColor(shadow)
    for dx, dy in ((6, -6), (3, -3)):
        c.drawString(start + dx, dy, text)
    c.setFillColor(fill)
    c.drawString(start, 0, text)
    c.restoreState()


def wrap_lines(text, font_name, size, width):
    words = text.split()
    lines, line = [], ""
    for word in words:
        trial = word if not line else f"{line} {word}"
        if pdfmetrics.stringWidth(trial, font_name, size) <= width:
            line = trial
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def draw_wrapped(c, text, x0, top, width, size=31, leading=40, color=HexColor("#12333E")):
    yy = y(top)
    c.setFont(BODY, size)
    c.setFillColor(color)
    for paragraph in text.splitlines():
        if not paragraph.strip():
            yy -= leading * 0.55
            continue
        for line in wrap_lines(paragraph, BODY, size, width):
            c.drawString(x0, yy, line)
            yy -= leading
    return H - yy


def detail_block(c, x0, top, width, accent, body_color, en, vi):
    yy_top = top
    c.setFont(BOLD, 43)
    c.setFillColor(accent)
    c.drawString(x0, y(yy_top), "EN")
    yy_top += 62
    yy_top = draw_wrapped(c, en, x0, yy_top, width, 39, 50, body_color) + 26

    c.setFont(BOLD, 43)
    c.setFillColor(accent)
    c.drawString(x0, y(yy_top), "VI")
    yy_top += 62
    return draw_wrapped(c, vi, x0, yy_top, width, 39, 50, body_color)


def draw_leaf(c, cx, cy, s, angle, fill):
    c.saveState()
    c.translate(cx, cy)
    c.rotate(angle)
    p = c.beginPath()
    p.moveTo(0, 0)
    p.curveTo(s * 0.35, s * 0.22, s * 0.9, s * 0.2, s * 1.1, 0)
    p.curveTo(s * 0.7, -s * 0.24, s * 0.25, -s * 0.18, 0, 0)
    c.setFillColor(fill)
    c.drawPath(p, stroke=0, fill=1)
    c.restoreState()


def draw_lychee(c, cx, cy, s):
    c.saveState()
    set_alpha(c, fill=0.2, stroke=0.24)
    c.setFillColor(rgb("#C71F67"))
    c.setStrokeColor(rgb("#741342"))
    c.circle(cx, cy, s, stroke=1, fill=1)
    c.setFillColor(rgb("#F8B2D0"))
    for i in range(9):
        a = i * math.tau / 9
        c.circle(cx + math.cos(a) * s * 0.56, cy + math.sin(a) * s * 0.56, s * 0.08, stroke=0, fill=1)
    draw_leaf(c, cx + s * 0.55, cy + s * 0.75, s * 0.8, 32, rgb("#2C9D62"))
    c.restoreState()


def draw_peach(c, cx, cy, s):
    c.saveState()
    set_alpha(c, fill=0.22, stroke=0.24)
    c.setFillColor(rgb("#FF8B3D"))
    c.setStrokeColor(rgb("#C85926"))
    c.ellipse(cx - s * 0.95, cy - s * 0.75, cx + s * 0.95, cy + s * 0.8, stroke=1, fill=1)
    c.setStrokeColor(rgb("#D5642E"))
    p = c.beginPath()
    p.moveTo(cx + s * 0.08, cy + s * 0.72)
    p.curveTo(cx - s * 0.12, cy + s * 0.25, cx - s * 0.12, cy - s * 0.25, cx + s * 0.1, cy - s * 0.72)
    c.drawPath(p, stroke=1, fill=0)
    draw_leaf(c, cx + s * 0.48, cy + s * 0.78, s * 0.72, 24, rgb("#3A8B4E"))
    c.restoreState()


def pattern_in_poly(c, points, kind):
    c.saveState()
    c.clipPath(path_from_top(c, points), stroke=0, fill=0)
    if kind == "tropical":
        for row, t0 in enumerate(range(900, 2770, 290)):
            for x0 in range(-80, int(W) + 240, 340):
                draw_lychee(c, x0 + (row % 2) * 165, y(t0), 62)
    else:
        for row, t0 in enumerate(range(2580, 4550, 275)):
            for x0 in range(-120, int(W) + 220, 320):
                draw_peach(c, x0 + (row % 2) * 155, y(t0), 58)
    c.restoreState()


def honeycomb(c):
    c.saveState()
    set_alpha(c, stroke=0.38)
    c.setStrokeColor(rgb("#FFFFFF"))
    c.setLineWidth(6)
    r = 78
    h = math.sin(math.pi / 3) * r
    for row in range(5):
        for col in range(6):
            cx = 1540 + col * r * 1.55 + (row % 2) * r * 0.75
            cy = y(80 + row * h * 1.08)
            pts = []
            for i in range(6):
                a = math.pi / 6 + i * math.tau / 6
                pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
            p = c.beginPath()
            p.moveTo(*pts[0])
            for pt in pts[1:]:
                p.lineTo(*pt)
            p.close()
            c.drawPath(p, stroke=1, fill=0)
    c.restoreState()


def logo(c, cx, cy, r):
    c.saveState()
    c.setFillColor(rgb("#F8C928"))
    c.setStrokeColor(rgb("#111111"))
    c.setLineWidth(5)
    c.circle(cx, cy, r, stroke=1, fill=1)
    c.circle(cx, cy, r * 0.73, stroke=1, fill=0)
    c.setFont(SERIF, r * 1.0)
    c.setFillColor(rgb("#111111"))
    c.drawCentredString(cx, cy - r * 0.33, "S")
    c.setFont(BOLD, r * 0.18)
    c.drawCentredString(cx, cy + r * 0.62, "STEERSMAN")
    c.drawCentredString(cx, cy - r * 0.75, "BREWERY")
    c.restoreState()


tropical_en = "\n".join([
    "AROMA: Fresh lychee with a hint of tropical fruit sweetness.",
    "FLAVOR: Gentle sweetness of lychee with subtle tartness.",
    "MOUTHFEEL: Refreshing and light-bodied.",
])
tropical_vi = "\n".join([
    "HƯƠNG THƠM: Vải tươi điểm chút ngọt của trái cây nhiệt đới.",
    "HƯƠNG VỊ: Vị ngọt dịu của vải cùng chút chua nhẹ.",
    "CẢM GIÁC: Sảng khoái, thân nhẹ.",
])
peach_en = "\n".join([
    "AROMA: Blended scent of banana with citrus.",
    "FLAVOR: Gentle sweetness of peach.",
    "MOUTHFEEL: Slightly-bodied and well-carbonated.",
])
peach_vi = "\n".join([
    "HƯƠNG THƠM: Hương chuối hòa quyện cùng cam chanh.",
    "HƯƠNG VỊ: Vị ngọt dịu của đào.",
    "CẢM GIÁC: Thân nhẹ và carbonation tốt.",
])


c = canvas.Canvas(str(PDF_PATH), pagesize=(W, H))
c.setTitle("Tropical Punch & Peach Poster")

c.setFillColor(rgb("#FFD23A"))
c.rect(0, 0, W, H, stroke=0, fill=1)

footer = [(0, 4320), (W, 4135), (W, 5102.4), (0, 5102.4)]
tropical = [(0, 760), (W, 560), (W, 2700), (0, 2910)]
peach = [(0, 2490), (W, 2290), (W, 4445), (0, 4660)]

fill_poly(c, footer, rgb("#FFD33A"))
draw_gradient_poly(c, tropical, "#A8EDFF", "#5CC8EA")
pattern_in_poly(c, tropical, "tropical")
draw_gradient_poly(c, peach, "#FFD7A3", "#FF9A4D")
pattern_in_poly(c, peach, "peach")

fill_poly(c, [(0, 723), (W, 540), (W, 665), (0, 845)], rgb("#FFF3A6"), 0.62)
fill_poly(c, [(0, 2465), (W, 2265), (W, 2395), (0, 2590)], rgb("#FFFFFF"), 0.28)
fill_poly(c, [(0, 4315), (W, 4135), (W, 4275), (0, 4455)], rgb("#FFE56D"), 0.62)

honeycomb(c)
logo(c, 215, y(230), 165)
draw_shadow_text(c, "STEERSMAN", 490, 145, 140, rgb("#050505"), rgb("#F9D54A"), SERIF)
draw_shadow_text(c, "BREWERY", 500, 270, 70, rgb("#050505"), rgb("#F9D54A"), SERIF)
draw_shadow_text(c, "TROPICAL PUNCH & PEACH", W / 2 + 70, 540, 115, rgb("#0A5F85"), rgb("#F36B21"), HEAD, angle=5, center=True)
draw_shadow_text(c, "HARD SODA", W / 2 + 60, 670, 74, rgb("#F36B21"), rgb("#093F58"), HEAD, angle=5, center=True)

tropical_can = shadowed(ROOT / "Hard Sodas" / "Tropical Punch.png", TMP / "tropical_shadow.png")
peach_can = shadowed(ROOT / "Hard Sodas" / "Peach.png", TMP / "peach_shadow.png")
draw_image_h(c, tropical_can, -95, 1060, 1450)
draw_image_h(c, peach_can, 1320, 3020, 1370)

fill_poly(c, [(820, 1310), (2170, 1190), (2170, 1970), (820, 2090)], rgb("#FFFFFF"), 0.34)
draw_shadow_text(c, "TROPICAL PUNCH", 865, 1045, 104, rgb("#0A5F85"), rgb("#05374B"), HEAD, angle=5)
draw_shadow_text(c, "HARD SODA", 870, 1162, 75, rgb("#0A5F85"), rgb("#05374B"), HEAD, angle=5)
draw_shadow_text(c, "ABV: 6.9%  |  IBU: 0", 910, 1275, 56, rgb("#0C6B8E"), rgb("#D9F8FF"), HEAD, angle=5)
detail_block(c, 930, 1435, 1160, rgb("#E2463D"), rgb("#12333E"), tropical_en, tropical_vi)

fill_poly(c, [(120, 3260), (1325, 3155), (1325, 3920), (120, 4025)], rgb("#FFFFFF"), 0.34)
draw_shadow_text(c, "PEACH", 145, 2915, 118, rgb("#F15D13"), rgb("#84320E"), HEAD, angle=5)
draw_shadow_text(c, "HARD SODA", 150, 3047, 80, rgb("#F15D13"), rgb("#84320E"), HEAD, angle=5)
draw_shadow_text(c, "ABV: 5.5%  |  IBU: 0", 178, 3165, 56, rgb("#F15D13"), rgb("#FFF0C7"), HEAD, angle=5)
detail_block(c, 180, 3370, 1075, rgb("#0A5F85"), rgb("#3B2114"), peach_en, peach_vi)

c.setFont(SERIF, 68)
c.setFillColor(rgb("#111111"))
c.drawString(1440, y(4700), "Check out:")

c.setFillColor(rgb("#2454D6"))
c.roundRect(1445, y(4825), 74, 74, 10, stroke=0, fill=1)
c.setFillColor(rgb("#FFFFFF"))
c.setFont(BOLD, 56)
c.drawCentredString(1482, y(4814), "f")

c.setFillColor(rgb("#F44175"))
c.roundRect(1445, y(4938), 74, 74, 10, stroke=0, fill=1)
c.setFillColor(rgb("#FFFFFF"))
c.setFont(BOLD, 38)
c.drawCentredString(1482, y(4921), "◎")

c.setFont(BOLD, 62)
c.setFillColor(rgb("#111111"))
c.drawString(1545, y(4815), "/Steersmanbrewery")
c.drawString(1545, y(4930), "/steersmanbrewery")

c.showPage()
c.save()
print(PDF_PATH)
