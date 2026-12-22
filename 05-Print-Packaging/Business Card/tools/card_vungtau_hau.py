# Business card: Phan Chi Hau, sales Vung Tau. Matches the team's Canva black/gold template
# (Phuc Hung / Manny cards). QR -> live central-prices brochure.
# ponytail: reuses helpers from generate_steersman_artifacts.py; icons are drawn vectors, no icon font.
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from generate_steersman_artifacts import (  # noqa: E402
    BLEED, CARD_H, CARD_W, DATA, OUT_ASSETS, OUT_PDF, draw_image_fit, draw_qr, ensure_dirs,
    register_fonts, render_pdf,
)
from reportlab.lib.colors import HexColor, white
from reportlab.lib.units import mm
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas

QR_URL = "https://brochure-central.vercel.app"
# Bronco has no Vietnamese glyphs; team template writes names unaccented ("PHUC HUNG").
NAME = "PHAN CHI HAU"
PHONE = "0933224171"
EMAIL = None  # e.g. "hau@steersman-brewery.com" once confirmed; None hides the row
ADDRESS = ["84 PHAM VIET CHANH STREET, THANH", "MY TAY WARD, HO CHI MINH CITY"]

GOLD = HexColor("#E9BE58")
GOLD_LIGHT = HexColor("#F3D27E")
GOLD_DARK = HexColor("#C99A35")
TEXT_GOLD = HexColor("#E8B84E")
INK = HexColor("#1C1C1C")
F = "Bronco"


def fit(text, size, maxw):
    return min(size, size * maxw / stringWidth(text, F, size))


def rule_diamond(c, x0, x1, y, color, d=1.1 * mm):
    c.setStrokeColor(color); c.setFillColor(color); c.setLineWidth(0.6)
    c.line(x0, y, x1, y)
    cx = (x0 + x1) / 2
    p = c.beginPath(); p.moveTo(cx - d, y); p.lineTo(cx, y + d); p.lineTo(cx + d, y); p.lineTo(cx, y - d); p.close()
    c.setFillColor(white); c.drawPath(p, stroke=0, fill=1)


def stripes(c, x, y, w, h, color, flip=False):
    # hatched corner triangle like the template's corner ornaments
    c.saveState()
    p = c.beginPath()
    if flip:
        p.moveTo(x + w, y); p.lineTo(x + w, y + h); p.lineTo(x, y)
    else:
        p.moveTo(x, y + h); p.lineTo(x, y); p.lineTo(x + w, y + h)
    p.close(); c.clipPath(p, stroke=0, fill=0)
    c.setStrokeColor(color); c.setLineWidth(0.5)
    for i in range(-20, 40):
        o = i * 1.2 * mm
        c.line(x + o, y, x + o + h, y + h)
    c.restoreState()


# --- icons (gold fill, ~3.6mm box, (x, y) = lower-left) ---
def icon_person(c, x, y, s=3.6 * mm):
    c.setFillColor(TEXT_GOLD)
    c.circle(x + s / 2, y + s * 0.72, s * 0.24, stroke=0, fill=1)
    c.roundRect(x + s * 0.1, y, s * 0.8, s * 0.42, s * 0.2, stroke=0, fill=1)


def icon_phone(c, x, y, s=3.6 * mm):
    c.setFillColor(TEXT_GOLD)
    c.roundRect(x + s * 0.25, y, s * 0.5, s, s * 0.1, stroke=0, fill=1)
    c.setFillColor(INK)
    c.rect(x + s * 0.32, y + s * 0.17, s * 0.36, s * 0.66, stroke=0, fill=1)


def icon_mail(c, x, y, s=3.6 * mm):
    c.setFillColor(TEXT_GOLD)
    c.rect(x, y + s * 0.15, s, s * 0.7, stroke=0, fill=1)
    c.setStrokeColor(INK); c.setLineWidth(0.6)
    c.line(x, y + s * 0.85, x + s / 2, y + s * 0.42); c.line(x + s / 2, y + s * 0.42, x + s, y + s * 0.85)


def icon_pin(c, x, y, s=3.6 * mm):
    c.setFillColor(TEXT_GOLD)
    cx, r = x + s / 2, s * 0.34
    c.circle(cx, y + s * 0.62, r, stroke=0, fill=1)
    p = c.beginPath(); p.moveTo(cx - r * 0.85, y + s * 0.5); p.lineTo(cx, y); p.lineTo(cx + r * 0.85, y + s * 0.5); p.close()
    c.drawPath(p, stroke=0, fill=1)
    c.setFillColor(INK); c.circle(cx, y + s * 0.62, r * 0.4, stroke=0, fill=1)


def front(c):
    c.setFillColor(INK); c.rect(0, 0, CARD_W, CARD_H, stroke=0, fill=1)
    # big logo bleeding off the left edge
    draw_image_fit(c, DATA / "logo-steersman.png", -22 * mm, -3 * mm, 66 * mm, 66 * mm)
    # gold page-curl, top-right
    for col, k in ((GOLD_DARK, 0.62), (GOLD, 0.48), (GOLD_LIGHT, 0.3)):
        p = c.beginPath()
        p.moveTo(CARD_W, CARD_H)
        p.lineTo(CARD_W - 30 * mm * k, CARD_H)
        p.curveTo(CARD_W - 14 * mm * k, CARD_H - 1.5 * mm, CARD_W - 4 * mm * k, CARD_H - 6 * mm * k, CARD_W, CARD_H - 15 * mm * k)
        p.close(); c.setFillColor(col); c.drawPath(p, stroke=0, fill=1)
    cx, x0, x1 = 69 * mm, 50 * mm, 88 * mm
    c.setFillColor(TEXT_GOLD)
    s = fit("STEERSMAN", 26, x1 - x0); c.setFont(F, s); c.drawCentredString(cx, 32 * mm, "STEERSMAN")
    rule_diamond(c, x0, x1, 28.5 * mm, TEXT_GOLD)
    c.setFillColor(TEXT_GOLD); c.setFont(F, 15); c.drawCentredString(cx, 20 * mm, "BREWERY")
    bw = stringWidth("BREWERY", F, 15) / 2 + 2 * mm
    c.setStrokeColor(TEXT_GOLD); c.setLineWidth(0.4); c.setDash(0.6, 0.8)
    c.line(x0, 22.5 * mm, cx - bw, 22.5 * mm); c.line(cx + bw, 22.5 * mm, x1, 22.5 * mm); c.setDash()


def back(c):
    c.setFillColor(GOLD); c.rect(0, 0, CARD_W, CARD_H, stroke=0, fill=1)
    stripes(c, 0, CARD_H - 14 * mm, 14 * mm, 14 * mm, GOLD_DARK)
    stripes(c, CARD_W - 16 * mm, 0, 16 * mm, 16 * mm, GOLD_DARK, flip=True)
    # black info panel with hatched corners
    px0, py0, px1, py1 = 8 * mm, 9 * mm, 51 * mm, 51 * mm
    c.setFillColor(INK); c.rect(px0, py0, px1 - px0, py1 - py0, stroke=0, fill=1)
    stripes(c, px1 - 7 * mm, py1 - 7 * mm, 7 * mm, 7 * mm, GOLD, flip=True)
    stripes(c, px0, py0, 7 * mm, 7 * mm, GOLD)
    tx = px0 + 9 * mm
    icon_person(c, px0 + 3.5 * mm, 43 * mm)
    c.setFillColor(TEXT_GOLD); c.setFont(F, fit(NAME, 12, px1 - tx - 2 * mm)); c.drawString(tx, 43.6 * mm, NAME)
    rule_diamond(c, px0 + 3.5 * mm, px1 - 4 * mm, 39 * mm, TEXT_GOLD, d=0.9 * mm)
    rows = [(icon_phone, [PHONE])] + ([(icon_mail, [EMAIL.upper()])] if EMAIL else []) + [(icon_pin, ADDRESS)]
    y = 32.5 * mm
    for icon, lines in rows:
        icon(c, px0 + 3.5 * mm, y - 0.6 * mm)
        c.setFillColor(TEXT_GOLD)
        for i, ln in enumerate(lines):
            c.setFont(F, fit(ln, 6.6 if len(lines) == 1 else 5.4, px1 - tx - 2 * mm))
            c.drawString(tx, y + 0.3 * mm - i * 3 * mm, ln)
        y -= 6.5 * mm + (len(lines) - 1) * 3 * mm
    # right column: logo, QR, caption
    rx = 72 * mm
    draw_image_fit(c, OUT_ASSETS / "logo-black-only.png", rx - 8 * mm, 36.5 * mm, 16 * mm, 16 * mm)
    q = 16 * mm
    draw_qr(c, QR_URL, rx - q / 2, 16.5 * mm, q)
    c.setFillColor(INK); c.setFont(F, 6.2); c.drawCentredString(rx, 11 * mm, "VIEW BROCHURE")
    rule_diamond(c, rx - 10 * mm, rx + 10 * mm, 9.3 * mm, INK, d=0.7 * mm)


if __name__ == "__main__":
    ensure_dirs()
    register_fonts()
    pdf = OUT_PDF / "steersman-business-card-vungtau-phan-chi-hau.pdf"
    c = canvas.Canvas(str(pdf), pagesize=(CARD_W, CARD_H))
    front(c); c.showPage(); back(c); c.showPage(); c.save()
    for p in render_pdf(pdf, pdf.stem, dpi=200):
        print(p)
    print(pdf)
