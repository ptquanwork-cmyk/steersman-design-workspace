"""Steersman neck hangers / can collars for mini-mart shelves.

Run:  python make_neck_hangers.py
Out:  output/  (PNG previews, print PDF with 3 mm bleed + dieline pages, overview)

Hard sodas are cans -> CAN COLLAR (ring slips over the can top, tag folds down).
Craft beers are bottles -> NECK HANGER (hole with 4 stretch slits over the crown).
"""
import math
from pathlib import Path

import fitz
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
KIT = ROOT.parent / "../01-Elements/Package to understand Steerman" / "Steersman-Marketing-Brand-Kit-2026-10-06"
PRODUCTS = KIT / "07-Products-Transparent-8"
FONTS = KIT / "09-Fonts-and-Logos" / "Fonts" / "Core"
LOGOS = KIT / "09-Fonts-and-Logos" / "Logos"
OUT = ROOT / "output"

DPI = 600
PX = DPI / 25.4  # px per mm
BLEED = 3.0
W = 80.0  # die width, mm
R = 40.0  # badge radius
STEM = 26.0  # stem width
# ponytail: physical sizes below are standard 330 ml values; confirm with a printed proof on a real can/bottle.
CAN_HOLE_D = 59.0  # 330 ml can lid ~54-57 mm, collar rests on the shoulder
BOTTLE_HOLE_D = 28.0  # long-neck crown ~26 mm; slits let it stretch

ANCHOR, BEACON, CANVAS = "#051C2C", "#FED141", "#F5E1A4"

# ABV: newest can/bottle label wins. Hoppy Monster + Space Pirate labels show no ABV -> description sheet.
ITEMS = [
    dict(key="peach", kind="can", img="01-Peach-Hard-Soda.png", color="#A51D33",
         name=["PEACH"], style="HARD SODA", abv="5.5%",
         aroma="Banana blended with citrus", flavor="Gentle sweetness of peach",
         mouth="Slightly-bodied, well-carbonated"),
    dict(key="tropical-punch", kind="can", img="02-Tropical-Punch-Hard-Soda.png", color="#1D3566",
         name=["TROPICAL", "PUNCH"], style="HARD SODA", abv="6.9%",
         aroma="Fresh lychee, hint of tropical fruit", flavor="Gentle lychee sweetness, subtle tartness",
         mouth="Refreshing and light-bodied"),
    dict(key="mango", kind="can", img="03-Mango-Hard-Soda.png", color="#17502F",
         name=["MANGO"], style="HARD SODA", abv="4.9%",
         aroma="Fresh mango with a hint of sour", flavor="Ripe mango, slight lime sourness",
         mouth="Juicy, fizzy, medium-sweet finish"),
    dict(key="pink-guava", kind="can", img="04-Pink-Guava-Hard-Soda.png", color="#D92F78",
         name=["PINK", "GUAVA"], style="HARD SODA", abv="4.9%",
         aroma="Pink guava with bubble-gum sweetness", flavor="Gentle sweetness of pink guava",
         mouth="Slightly-bodied, well-carbonated"),
    dict(key="flying-bees", kind="bottle", img="05-Flying-Bees-Craft-Beer.png", color="#FFCF1F",
         name=["FLYING", "BEES"], style="HONEY ALE", abv="4.9%",
         aroma="Honey, slightly fruity", flavor="Gentle malt sweetness, honey finish",
         mouth="Low bitterness, light body"),
    dict(key="dark-horse", kind="bottle", img="06-Dark-Horse-Craft-Beer.png", color="#EE7F16",
         name=["DARK", "HORSE"], style="BROWN ALE", abv="4.5%",
         aroma="Caramel malt with fruity hops", flavor="Toffee & coffee, medium malt body",
         mouth="Dry finish, medium-low bitterness"),
    dict(key="hoppy-monster", kind="bottle", img="07-Hoppy-Monster-Craft-Beer.png", color="#2FA83A",
         name=["HOPPY", "MONSTER"], style="SESSION ALE", abv="6.0%",
         aroma="Citrus, grapefruit, lime, tropical", flavor="Big hop flavour, clean dry finish",
         mouth="Medium-light body, very smooth"),
    dict(key="space-pirate", kind="bottle", img="08-Space-Pirate-Craft-Beer.png", color="#6E3699",
         name=["SPACE", "PIRATE"], style="GALAXY HOPPED LAGER", abv="4.2%",
         aroma="Galaxy hops, tropical & peach", flavor="Low malt, fruity hop bite",
         mouth="Smooth, light-bodied lager"),
]


def px(mm):
    return int(round(mm * PX))


def font(name, size_mm):
    return ImageFont.truetype(str(FONTS / name), px(size_mm))


HEAD = "BricolageGrotesque-ExtraBold.ttf"
BODY_B = "Commissioner-Bold.ttf"
BODY = "Commissioner-Regular.ttf"


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def is_light(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2] > 160


# ---------- geometry (mm, die origin at top-left, no bleed) ----------
def layout(kind):
    if kind == "can":
        return dict(H=180.0, top=("ring", 40.0), stem=(74.0, 104.0), fold=80.0, badge=140.0)
    return dict(H=150.0, top=("bar", 44.0), stem=(40.0, 74.0), fold=None, badge=110.0)


def die_mask(kind, ss=2):
    """L mask of the die shape (bleed canvas), supersampled for clean edges."""
    g = layout(kind)
    s = PX * ss
    w, h = int((W + 2 * BLEED) * s), int((g["H"] + 2 * BLEED) * s)
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    o = BLEED

    def box(x0, y0, x1, y1):
        return [(x0 + o) * s, (y0 + o) * s, (x1 + o) * s, (y1 + o) * s]

    cx = W / 2
    if g["top"][0] == "ring":
        cy = g["top"][1]
        d.ellipse(box(cx - R, cy - R, cx + R, cy + R), fill=255)
    else:
        d.rounded_rectangle(box(0, 0, W, g["top"][1]), radius=10 * s, fill=255)
    d.rectangle(box(cx - STEM / 2, g["stem"][0], cx + STEM / 2, g["stem"][1]), fill=255)
    cy = g["badge"]
    d.ellipse(box(cx - R, cy - R, cx + R, cy + R), fill=255)
    # hole
    if g["top"][0] == "ring":
        hr, hy = CAN_HOLE_D / 2, g["top"][1]
    else:
        hr, hy = BOTTLE_HOLE_D / 2, g["top"][1] / 2
    d.ellipse(box(cx - hr, hy - hr, cx + hr, hy + hr), fill=0)
    if g["top"][0] == "bar":
        for a in (45, 135, 225, 315):  # stretch slits
            r1, r2 = hr, hr + 4
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            d.line([((cx + ca * r1 + o) * s, (hy + sa * r1 + o) * s),
                    ((cx + ca * r2 + o) * s, (hy + sa * r2 + o) * s)], fill=0, width=int(0.5 * s))
    return m.resize((px(W + 2 * BLEED), px(g["H"] + 2 * BLEED)), Image.LANCZOS)


# ---------- drawing helpers ----------
def text_w(d, s, f):
    return d.textlength(s, font=f)


def fit_font(d, s, name, max_mm, cap_mm):
    size = cap_mm
    while size > 2 and text_w(d, s, font(name, size)) > px(max_mm):
        size -= 0.2
    return font(name, size)


def ctext(d, cx, y, s, f, fill, tracking=0.0):
    """Centered text with optional tracking (mm). y = top in px."""
    if not tracking:
        d.text((cx - text_w(d, s, f) / 2, y), s, font=f, fill=fill)
        return
    tr = px(tracking)
    total = sum(text_w(d, ch, f) for ch in s) + tr * (len(s) - 1)
    x = cx - total / 2
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill)
        x += text_w(d, ch, f) + tr


def ltext(d, x, y, s, f, fill):
    d.text((x, y), s, font=f, fill=fill)


def logo(path, width_mm, color=None):
    im = Image.open(path).convert("RGBA")
    im = im.crop(im.getbbox())
    w = px(width_mm)
    im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    if color:
        solid = Image.new("RGBA", im.size, color[:3])
        a = color[3] if len(color) == 4 else 255
        solid.putalpha(im.getchannel("A").point(lambda v: v * a // 255))
        im = solid
    return im


def product(path, height_mm, angle):
    im = Image.open(path).convert("RGBA")
    im = im.crop(im.getbbox())
    h = px(height_mm)
    im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
    return im.rotate(angle, resample=Image.BICUBIC, expand=True)


def paste_shadow(canvas, im, xy, blur_mm=1.6, off_mm=(1.2, 1.6), alpha=150):
    a = im.getchannel("A").point(lambda v: v * alpha // 255)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sh.putalpha(a)
    pad = px(blur_mm * 3)
    big = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    big.paste(sh, (pad, pad))
    big = big.filter(ImageFilter.GaussianBlur(px(blur_mm)))
    canvas.alpha_composite(big, (xy[0] - pad + px(off_mm[0]), xy[1] - pad + px(off_mm[1])))
    canvas.alpha_composite(im, xy)


def radial(size, center, radius, inner, outer):
    """RGB radial gradient (computed small, upscaled)."""
    k = 8
    w, h = size[0] // k, size[1] // k
    g = Image.radial_gradient("L").resize((int(2 * radius / k), int(2 * radius / k)))
    m = Image.new("L", (w, h), 255)
    m.paste(g, (int(center[0] / k - radius / k), int(center[1] / k - radius / k)))
    m = m.resize(size, Image.BILINEAR)
    return Image.composite(Image.new("RGB", size, outer), Image.new("RGB", size, inner), m)


def bubbles(d, box, n, color, seed):
    import random
    rnd = random.Random(seed)
    x0, y0, x1, y1 = box
    for _ in range(n):
        r = px(rnd.uniform(0.4, 1.6))
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        a = rnd.randint(50, 120)
        d.ellipse([x - r, y - r, x + r, y + r], outline=color + (a,), width=max(2, r // 4))
        hr = max(1, r // 3)
        d.ellipse([x - r // 2 - hr, y - r // 2 - hr, x - r // 2 + hr, y - r // 2 + hr], fill=color + (a,))


def ring_text(canvas, cx, cy, radius, s, f, fill):
    """Characters around a circle, reading clockwise from the top."""
    d = ImageDraw.Draw(canvas)
    widths = [text_w(d, ch, f) for ch in s]
    total = sum(widths)
    ang = -math.pi / 2  # spacing is stretched so the text closes the loop
    asc = f.getbbox("H")[3]
    for ch, cw in zip(s, widths):
        a = ang + (cw / total) * math.pi  # centre of this char's arc
        tile = Image.new("RGBA", (int(cw) + 8, asc + 8), (0, 0, 0, 0))
        ImageDraw.Draw(tile).text((4, 0), ch, font=f, fill=fill)
        rot = tile.rotate(-math.degrees(a + math.pi / 2), resample=Image.BICUBIC, expand=True)
        x = cx + radius * math.cos(a) - rot.width / 2
        y = cy + radius * math.sin(a) - rot.height / 2
        canvas.alpha_composite(rot, (int(x), int(y)))
        ang += (cw / total) * 2 * math.pi


# ---------- artwork ----------
def art(item, side):
    g = layout(item["kind"])
    size = (px(W + 2 * BLEED), px(g["H"] + 2 * BLEED))
    base = rgb(item["color"])
    light = is_light(base)
    ink = rgb(ANCHOR) if light else (255, 255, 255)
    accent = rgb(ANCHOR) if light else rgb(BEACON)
    cx = px(BLEED + W / 2)
    by = px(BLEED + g["badge"])

    # background: deep color everywhere, glow behind the badge
    dark = mix(base, (0, 0, 0), 0.18 if light else 0.45)
    bg = radial(size, (cx, by), px(46), mix(base, (255, 255, 255), 0.18), dark).convert("RGBA")
    top_y = px(BLEED + (g["top"][1] if g["top"][0] == "ring" else g["top"][1] / 2))
    top = radial(size, (cx, top_y), px(46), base, dark).convert("RGBA")
    # soft fade across the stem: no hard horizontal edge between top part and badge
    f0, f1 = px(BLEED + g["stem"][0]), px(BLEED + g["stem"][1])
    fade = Image.new("L", (1, size[1]), 0)
    fade.putdata([255 if y < f0 else 0 if y > f1 else int(255 * (f1 - y) / (f1 - f0)) for y in range(size[1])])
    bg = Image.composite(top, bg, fade.resize(size))
    d = ImageDraw.Draw(bg, "RGBA")

    # badge: faint watermark logomark, centred + inner ring
    mark = logo(LOGOS / "Logomark" / "PNG" / "2.Logomark_Whitepng.png", 62,
                (5, 28, 44, 18) if light else (255, 255, 255, 16))
    bg.alpha_composite(mark, (cx - mark.width // 2, by - mark.height // 2))
    rr = px(R - 2.6)
    ring_col = ink + (200,)
    d.ellipse([cx - rr, by - rr, cx + rr, by + rr], outline=ring_col, width=px(0.45))
    rr2 = px(R - 3.6)
    d.ellipse([cx - rr2, by - rr2, cx + rr2, by + rr2], outline=ink + (90,), width=px(0.2))

    # top part decoration
    if g["top"][0] == "ring":
        ry = px(BLEED + g["top"][1])
        mid = (R + CAN_HOLE_D / 2) / 2
        for rad, wdt in ((CAN_HOLE_D / 2 + 1.0, 0.3), (R - 1.0, 0.3)):
            r_ = px(rad)
            d.ellipse([cx - r_, ry - r_, cx + r_, ry + r_], outline=ink + (170,), width=px(wdt))
        ring_text(bg, cx, ry, px(mid),
                  f"STEERSMAN BREWERY  •  {item['style']}  •  REAL FRUIT JUICE  •  ",
                  font(BODY_B, 3.0), accent + (255,))
    else:
        hy = px(BLEED + g["top"][1] / 2)
        r_ = px(BOTTLE_HOLE_D / 2 + 2.2)
        d.ellipse([cx - r_, hy - r_, cx + r_, hy + r_], outline=ink + (170,), width=px(0.35))
        f = font(HEAD, 3.4)
        for x_mm, word in ((BLEED + 10.5, "CRAFT"), (BLEED + W - 10.5, "BEER")):
            tile = Image.new("RGBA", (px(20), px(6)), (0, 0, 0, 0))
            ImageDraw.Draw(tile).text((px(10), px(3)), word, font=f, fill=accent, anchor="mm")
            tile = tile.rotate(90 if x_mm < cx / PX else -90, expand=True, resample=Image.BICUBIC)
            bg.alpha_composite(tile, (px(x_mm) - tile.width // 2, hy - tile.height // 2))

    # stem label
    sy0 = px(BLEED + (g["fold"] or g["stem"][0] + 4))
    sy1 = px(BLEED + g["stem"][1]) - px(2.5)
    sc = (sy0 + sy1) // 2
    cat = "HARD SODA" if item["kind"] == "can" else "CRAFT BEER"
    d.rectangle([cx - px(STEM / 2) - 2, sc - px(5), cx + px(STEM / 2) + 2, sc + px(5)], fill=dark)
    ctext(d, cx, sc - px(3.4), cat, font(HEAD, 3.6), accent, tracking=0.25)
    ctext(d, cx, sc + px(1.0), "330 ML", font(BODY_B, 2.4), ink, tracking=0.35)

    if side == "front":
        front(bg, item, cx, by, ink, accent, light)
    else:
        back(bg, item, cx, by, ink, accent, light)
    return bg


def front(bg, item, cx, by, ink, accent, light):
    d = ImageDraw.Draw(bg, "RGBA")
    # logo top-center
    lg = logo(LOGOS / "Logotype" / "Vertical Version" / "PNG" / "2.Logotype_Vertical_White.png", 30,
              ink + (255,))
    bg.alpha_composite(lg, (cx - lg.width // 2, by - px(R - 6.5)))

    # bubbles behind product
    bubbles(d, (cx - px(32), by - px(18), cx + px(2), by + px(30)), 26, (255, 255, 255),
            sum(map(ord, item["key"])))

    # product, tilted, left
    can = item["kind"] == "can"
    p = product(PRODUCTS / item["img"], 50 if can else 62, 8)
    pcx, pcy = cx - px(15.5 if can else 15), by + px(7 if can else 6)
    paste_shadow(bg, p, (pcx - p.width // 2, pcy - p.height // 2))

    # name block, right
    x_c = cx + px(17.5)
    y = by - px(15.5)
    for line in item["name"]:
        f = fit_font(d, line, HEAD, 32, 8.4)
        hgt = f.getbbox(line)[3]
        ctext(d, x_c, y, line, f, ink)
        y += hgt + px(0.6)
    style = item["style"]
    f = fit_font(d, style, BODY_B, 31, 3.6)
    y += px(0.8)
    ctext(d, x_c, y, style, f, accent, tracking=0.15)
    y += f.getbbox(style)[3] + px(3)

    # ABV pill
    s = f"{item['abv']} ABV"
    f = font(HEAD, 4.0)
    tw = text_w(d, s, f)
    pw, ph = tw + px(5), px(6.6)
    pill_fill = rgb(ANCHOR) if light else rgb(BEACON)
    pill_ink = rgb(BEACON) if light else rgb(ANCHOR)
    d.rounded_rectangle([x_c - pw / 2, y, x_c + pw / 2, y + ph], radius=ph / 2, fill=pill_fill)
    d.text((x_c, y + ph / 2), s, font=f, fill=pill_ink, anchor="mm")
    y += ph + px(2.4)
    tag = "REAL FRUIT JUICE" if can else "SERVE ICE COLD"
    ctext(d, x_c, y, tag, font(BODY_B, 2.2), ink, tracking=0.2)


def wrap(d, s, f, max_px):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if text_w(d, t, f) <= max_px:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    return lines + [cur]


def back(bg, item, cx, by, ink, accent, light):
    d = ImageDraw.Draw(bg, "RGBA")
    lg = logo(LOGOS / "Logotype" / "Horizontal Version" / "PNG" / "2.Logotype_Horizontal_White.png", 34,
              ink + (255,))
    y = by - px(R - 9.5)
    bg.alpha_composite(lg, (cx - lg.width // 2, y))
    y += lg.height + px(3.4)

    name = " ".join(item["name"])
    f = fit_font(d, name, HEAD, 56, 7.0)
    ctext(d, cx, y, name, f, ink)
    y += f.getbbox(name)[3] + px(1.4)
    f = font(BODY_B, 3.0)
    ctext(d, cx, y, item["style"], f, accent, tracking=0.35)
    y += px(5.2)
    d.line([cx - px(9), y, cx + px(9), y], fill=accent, width=px(0.35))
    y += px(2.6)

    lab, body = font(BODY_B, 2.5), font(BODY, 3.0)
    for k, v in (("AROMA", item["aroma"]), ("FLAVOR", item["flavor"]), ("MOUTHFEEL", item["mouth"])):
        ctext(d, cx, y, k, lab, accent, tracking=0.45)
        y += px(3.2)
        for line in wrap(d, v, body, px(52)):
            ctext(d, cx, y, line, body, ink)
            y += px(3.9)
        y += px(1.6)

    s = f"{item['abv']} ABV  ·  330 ML"
    f = font(HEAD, 3.6)
    ctext(d, cx, y + px(0.6), s, f, ink, tracking=0.1)
    ctext(d, cx, by + px(R - 10), "18+  ·  ENJOY RESPONSIBLY", font(BODY_B, 2.2), ink + (210,), tracking=0.2)


# ---------- output ----------
def dieline_png(kind):
    """Magenta cut outline (transparent PNG) traced from the die mask, so it matches previews exactly."""
    # ponytail: raster outline at 600 dpi; redraw as a vector path if the die-maker asks for one
    m = die_mask(kind, ss=1)
    edge = m.filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 64 else 0).filter(ImageFilter.MaxFilter(5))
    return _png(Image.merge("RGBA", (
        Image.new("L", m.size, 236), Image.new("L", m.size, 0), Image.new("L", m.size, 140), edge)))


def _png(im):
    import io
    b = io.BytesIO()
    im.save(b, "PNG")
    return b.getvalue()


def main():
    OUT.mkdir(exist_ok=True)
    pt = 72 / 25.4
    doc = fitz.open()
    die_layer = doc.add_ocg("Dieline - KHONG IN", on=True)
    fronts = []
    masks = {k: die_mask(k) for k in ("can", "bottle")}
    dies = {k: dieline_png(k) for k in ("can", "bottle")}
    GAP = 12.0  # mm between front and back on the long page
    for item in ITEMS:
        g = layout(item["kind"])
        m = masks[item["kind"]]
        ph = g["H"] + 2 * BLEED  # one side incl. bleed
        # one long page per product: FRONT on top, BACK below
        page = doc.new_page(width=(W + 2 * BLEED) * pt, height=(2 * ph + GAP) * pt)
        for i, side in enumerate(("front", "back")):
            a = art(item, side).convert("RGB")
            jpg = OUT / f"{item['key']}-{side}-print.jpg"
            a.save(jpg, quality=95, dpi=(DPI, DPI))
            y0 = i * (ph + GAP) * pt
            r = fitz.Rect(0, y0, page.rect.width, y0 + ph * pt)
            page.insert_image(r, filename=str(jpg))
            page.insert_image(r, stream=dies[item["kind"]], oc=die_layer)
            if g["fold"]:
                fy = y0 + (BLEED + g["fold"]) * pt
                page.draw_line(fitz.Point((BLEED + W / 2 - STEM / 2) * pt, fy),
                               fitz.Point((BLEED + W / 2 + STEM / 2) * pt, fy),
                               color=(0, 0.6, 0.9), width=0.6, dashes="[2 1.5] 0", oc=die_layer)
        label = f"{' '.join(item['name'])} {item['style']}  -  ^ MAT TRUOC  /  v MAT SAU"
        page.insert_text(fitz.Point(3 * pt, (ph + GAP / 2 + 1) * pt), label, fontsize=5.5, color=(0, 0, 0))
        page.insert_text(fitz.Point(3 * pt, (ph + GAP / 2 + 3.6) * pt),
                         "Layer Dieline: magenta = cat" + ("  ·  cyan net dut = gap" if g["fold"] else ""),
                         fontsize=4.5, color=(0.35, 0.35, 0.35), oc=die_layer)
        for side in ("front", "back"):
            a = Image.open(OUT / f"{item['key']}-{side}-print.jpg")
            cut = a.convert("RGBA")
            cut.putalpha(m)
            cut = cut.crop(m.getbbox())
            cut.save(OUT / f"{item['key']}-{side}-preview.png", dpi=(DPI, DPI))
            if side == "front":
                fronts.append(cut)
            print("ok", item["key"], side)
    doc.save(OUT / "Steersman-Neck-Hangers-PRINT.pdf", garbage=3, deflate=True)

    # overview sheet
    th = 900
    ims = [f.resize((int(f.width * th / f.height), th), Image.LANCZOS) for f in fronts]
    gap = 40
    sheet = Image.new("RGB", (sum(i.width for i in ims) + gap * (len(ims) + 1), th + 2 * gap), "#1b1b1b")
    x = gap
    for i in ims:
        sheet.paste(i, (x, gap + th - i.height), i)
        x += i.width + gap
    sheet.save(OUT / "overview-fronts.jpg", quality=92)


if __name__ == "__main__":
    main()
