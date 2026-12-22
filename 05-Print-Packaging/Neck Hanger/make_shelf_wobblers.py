"""Steersman shelf wobblers: one round badge (hangs on a clear plastic wobbler strip glued on the back),
the can/bottle breaks out of the top of the circle and the die-cut follows its silhouette.

Run (after mockup_prep.py, which cleans the product photos):  python make_shelf_wobblers.py
Out: output-wobbler/  print PDF (3 mm bleed, dieline layer), cut previews, overview
"""
import io
from pathlib import Path

import fitz
from PIL import Image, ImageChops, ImageDraw, ImageFilter

import make_neck_hangers as nh
from make_neck_hangers import (ANCHOR, BEACON, BODY_B, HEAD, LOGOS, ITEMS, ctext, fit_font, font, is_light, logo,
                               mix, paste_shadow, px, radial, rgb, text_w, wrap)

ROOT = Path(__file__).resolve().parent
PHOTOS = ROOT / "mockup_assets"  # haze-free photos from mockup_prep.py
OUT = ROOT / "output-wobbler"

BLEED = 3.0
W = 100.0  # circle diameter = overall width (mm)
R = W / 2
CY = 100.0  # circle centre; main() lowers it so the product's top just touches the page top
H = CY + R
DIE_OFFSET = 1.4  # die keeps this much colour around the product silhouette


def place_product(item):
    """Product image + its top-left paste position (px, bleed canvas). Leans left like the reference."""
    can = item["kind"] == "can"
    im = Image.open(PHOTOS / f"{item['key']}-photo.png").convert("RGBA")
    h = px(74 if can else 106)
    im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS).rotate(9, Image.BICUBIC, expand=True)
    cx, cy = px(BLEED + (31 if can else 29)), px(BLEED + (CY + 1 if can else CY - 9))
    return im, (cx - im.width // 2, cy - im.height // 2)


def die_mask(item):
    size = (px(W + 2 * BLEED), px(H + 2 * BLEED))
    m = Image.new("L", size, 0)
    d = ImageDraw.Draw(m)
    o = px(BLEED)
    d.ellipse([o, o + px(CY - R), o + px(W), o + px(CY + R)], fill=255)
    p, xy = place_product(item)
    pa = Image.new("L", size, 0)
    pa.paste(p.getchannel("A"), xy)
    pa = pa.filter(ImageFilter.GaussianBlur(px(DIE_OFFSET))).point(lambda v: 255 if v > 12 else 0)
    m = ImageChops.lighter(m, pa)
    # round off the joins so the die-maker gets no hairline corners
    return m.filter(ImageFilter.GaussianBlur(px(0.6))).point(lambda v: 255 if v > 127 else 0)


def art(item):
    size = (px(W + 2 * BLEED), px(H + 2 * BLEED))
    base = rgb(item["color"])
    light = is_light(base)
    ink = rgb(ANCHOR) if light else (255, 255, 255)
    accent = rgb(ANCHOR) if light else rgb(BEACON)
    cx, cy = px(BLEED + W / 2), px(BLEED + CY)
    dark = mix(base, (0, 0, 0), 0.18 if light else 0.45)

    bg = radial(size, (cx, cy), px(56), mix(base, (255, 255, 255), 0.2), dark).convert("RGBA")
    d = ImageDraw.Draw(bg, "RGBA")
    # watermark + inner ring
    mark = logo(LOGOS / "Logomark" / "PNG" / "2.Logomark_Whitepng.png", 78,
                (5, 28, 44, 18) if light else (255, 255, 255, 16))
    bg.alpha_composite(mark, (cx - mark.width // 2, cy - mark.height // 2))
    for inset, wdt, a in ((3.0, 0.45, 200), (4.0, 0.2, 90)):
        r = px(R - inset)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=ink + (a,), width=px(wdt))

    # logo top-centre inside the circle (nudged right of the product)
    lg = logo(LOGOS / "Logotype" / "Horizontal Version" / "PNG" / "2.Logotype_Horizontal_White.png", 30,
              ink + (255,))
    lx = px(BLEED + 60)  # clear of the can lid
    bg.alpha_composite(lg, (lx - lg.width // 2, px(BLEED + CY - 36.5) - lg.height // 2))
    cat = "HARD SODA" if item["kind"] == "can" else "CRAFT BEER"
    ctext(d, lx, px(BLEED + CY - 32), cat, font(BODY_B, 2.4), accent, tracking=0.6)

    # bubbles + product breaking out of the circle
    nh.bubbles(d, (px(BLEED + 6), px(BLEED + CY - 20), px(BLEED + 44), px(BLEED + CY + 44)), 28, (255, 255, 255),
               sum(map(ord, item["key"])))
    p, xy = place_product(item)
    paste_shadow(bg, p, xy, blur_mm=2.0, off_mm=(1.6, 2.0), alpha=170)

    # name block, right
    x_c = px(BLEED + 72)
    y = px(BLEED + CY - 27)
    for line in item["name"]:
        f = fit_font(d, line, HEAD, 33, 10.5)
        ctext(d, x_c, y, line, f, ink)
        y += f.getbbox(line)[3] + px(0.8)
    f = fit_font(d, item["style"], BODY_B, 33, 4.0)
    y += px(1.0)
    ctext(d, x_c, y, item["style"], f, accent, tracking=0.15)
    y += f.getbbox(item["style"])[3] + px(3.4)

    s = f"{item['abv']} ABV"
    f = font(HEAD, 4.8)
    pw, ph = text_w(d, s, f) + px(6), px(8)
    d.rounded_rectangle([x_c - pw / 2, y, x_c + pw / 2, y + ph], radius=ph / 2,
                        fill=rgb(ANCHOR) if light else rgb(BEACON))
    d.text((x_c, y + ph / 2), s, font=f, fill=rgb(BEACON) if light else rgb(ANCHOR), anchor="mm")
    y += ph + px(3.2)
    f = font(nh.BODY, 2.9)
    for line in wrap(d, item["flavor"], f, px(32)):
        ctext(d, x_c, y, line, f, ink + (235,))
        y += px(3.7)
    y += px(1.6)
    tag = "REAL FRUIT JUICE" if item["kind"] == "can" else "SERVE ICE COLD"
    ctext(d, x_c, y, tag, font(BODY_B, 2.5), accent, tracking=0.3)
    ctext(d, x_c, y + px(4.2), "18+ · ENJOY RESPONSIBLY", font(BODY_B, 1.8), ink + (190,), tracking=0.15)
    return bg


def png_bytes(im):
    b = io.BytesIO()
    im.save(b, "PNG")
    return b.getvalue()


def main():
    global CY, H
    OUT.mkdir(exist_ok=True)
    # one circle + product only: trim the page top to the highest product silhouette
    top = min(die_mask(i).getbbox()[1] for i in ITEMS) / px(1) - BLEED
    CY = float(-(-(CY - top) // 1))  # whole mm so the page size is a clean 100 x H
    H = CY + R
    pt = 72 / 25.4
    doc = fitz.open()
    layer = doc.add_ocg("Dieline - KHONG IN", on=True)
    cuts = []
    for item in ITEMS:
        a = art(item).convert("RGB")
        m = die_mask(item)
        jpg = OUT / f"{item['key']}-wobbler-print.jpg"
        a.save(jpg, quality=95, dpi=(nh.DPI, nh.DPI))
        page = doc.new_page(width=(W + 2 * BLEED) * pt, height=(H + 2 * BLEED) * pt)
        page.insert_image(page.rect, filename=str(jpg))
        edge = m.filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 64 else 0).filter(ImageFilter.MaxFilter(5))
        page.insert_image(page.rect, stream=png_bytes(Image.merge("RGBA", (
            Image.new("L", m.size, 236), Image.new("L", m.size, 0), Image.new("L", m.size, 140), edge))), oc=layer)
        page.insert_text(fitz.Point(4, 8), f"{' '.join(item['name'])} - shelf wobbler {W:.0f} x {H:.0f} mm",
                         fontsize=4.5, color=(0.4, 0.4, 0.4), oc=layer)
        page.set_trimbox(fitz.Rect(BLEED * pt, BLEED * pt, (W + BLEED) * pt, (H + BLEED) * pt))
        cut = a.convert("RGBA")
        cut.putalpha(m)
        # full bleed canvas (known mm size) for the Blender shelf mockup
        cut.resize((cut.width // 2, cut.height // 2), Image.LANCZOS).save(PHOTOS / f"{item['key']}-wobbler-3d.png")
        cut = cut.crop(m.getbbox())
        cut.save(OUT / f"{item['key']}-wobbler-preview.png", dpi=(nh.DPI, nh.DPI))
        cuts.append(cut)
        print("ok", item["key"])
    bleed_pdf = OUT / f"Steersman-Shelf-Wobblers-{W:.0f}x{H:.0f}mm-bleed3mm.pdf"
    doc.save(bleed_pdf, garbage=3, deflate=True)
    # main print file: page = exact finished size (print shop reads the page size, not the TrimBox)
    exact = fitz.open(bleed_pdf)
    for page in exact:
        page.set_mediabox(fitz.Rect(BLEED * pt, BLEED * pt, (W + BLEED) * pt, (H + BLEED) * pt))
    exact.save(OUT / f"Steersman-Shelf-Wobblers-{W:.0f}x{H:.0f}mm.pdf", garbage=3, deflate=True)

    th = 900
    ims = [c.resize((int(c.width * th / c.height), th), Image.LANCZOS) for c in cuts]
    gap = 40
    sheet = Image.new("RGB", (sum(i.width for i in ims) + gap * (len(ims) + 1), th + 2 * gap), "#1b1b1b")
    x = gap
    for i in ims:
        sheet.paste(i, (x, gap), i)
        x += i.width + gap
    sheet.save(OUT / "overview-wobblers.jpg", quality=92)


if __name__ == "__main__":
    main()
