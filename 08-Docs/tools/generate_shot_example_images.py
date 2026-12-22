import html
import math
import random
import re
import sys
import unicodedata
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
OUT = ROOT / "example"

sys.path.insert(0, str(ROOT / "tools"))
from build_weekly_promo_checklist_docx import content  # noqa: E402


W, H = 1080, 1350
DARK = (10, 8, 5)
SURFACE = (20, 16, 8)
AMBER = (196, 124, 43)
CREAM = (245, 230, 200)
MUTED = (122, 101, 71)
RED_SAUCE = (142, 45, 22)
FOAM = (253, 238, 204)

PRODUCT_FILES = [
    ASSETS / "object-mango-can.png",
    ASSETS / "object-peach-can.png",
    ASSETS / "object-pink-guava-can.png",
    ASSETS / "object-tropical-punch-can.png",
    ASSETS / "object-hoppy-monster-bottle.png",
    ASSETS / "object-space-pirate-bottle.png",
    ASSETS / "object-dark-horse-bottle.png",
    ASSETS / "object-flying-bees-bottle.png",
]


def font(size, bold=False):
    candidates = [
        Path("C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf"),
        Path("C:/Windows/Fonts/calibrib.ttf" if bold else "C:/Windows/Fonts/calibri.ttf"),
        Path("C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size)
    return ImageFont.load_default()


FONT_TITLE = font(34, True)
FONT_BODY = font(25)
FONT_SMALL = font(21)
FONT_TINY = font(17)
FONT_LABEL = font(22, True)


def slugify(text, max_len=60):
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return text[:max_len].strip("-") or "shot"


def wrap_text(draw, text, width, font_obj):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        test = word if not current else f"{current} {word}"
        if draw.textbbox((0, 0), test, font=font_obj)[2] <= width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def gradient_background(seed):
    rng = random.Random(seed)
    top = (
        max(0, DARK[0] + rng.randint(-4, 8)),
        max(0, DARK[1] + rng.randint(-3, 8)),
        max(0, DARK[2] + rng.randint(-2, 8)),
    )
    bottom = (
        34 + rng.randint(-5, 18),
        20 + rng.randint(-4, 14),
        8 + rng.randint(-2, 9),
    )
    strip = Image.new("RGB", (1, H))
    pix = strip.load()
    for y in range(H):
        t = y / (H - 1)
        glow = math.sin(t * math.pi) * 0.16
        color = tuple(int(top[i] * (1 - t) + bottom[i] * t + AMBER[i] * glow) for i in range(3))
        pix[0, y] = color
    img = strip.resize((W, H))
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay, "RGBA")

    for _ in range(22):
        r = rng.randint(18, 92)
        x = rng.randint(-80, W + 80)
        y = rng.randint(0, H - 120)
        alpha = rng.randint(20, 62)
        od.ellipse((x - r, y - r, x + r, y + r), fill=(AMBER[0], AMBER[1], AMBER[2], alpha))
    overlay = overlay.filter(ImageFilter.GaussianBlur(12))
    img = Image.alpha_composite(img.convert("RGBA"), overlay)

    vignette = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vignette, "RGBA")
    for i in range(18):
        alpha = int(9 + i * 3.8)
        vd.rectangle((i * 12, i * 12, W - i * 12, H - i * 12), outline=(0, 0, 0, alpha), width=25)
    img = Image.alpha_composite(img, vignette)
    return img


def add_counter(img, height=260):
    d = ImageDraw.Draw(img, "RGBA")
    y0 = H - height
    d.rectangle((0, y0, W, H), fill=(18, 12, 8, 235))
    for y in range(y0 + 20, H, 32):
        d.line((0, y, W, y + 18), fill=(95, 53, 22, 52), width=3)
    d.rectangle((0, y0, W, y0 + 12), fill=(AMBER[0], AMBER[1], AMBER[2], 70))


def draw_safe_zone(img, side="right"):
    d = ImageDraw.Draw(img, "RGBA")
    if side == "left":
        box = (70, 170, 430, 900)
    elif side == "top":
        box = (120, 110, 960, 430)
    else:
        box = (650, 170, 1010, 900)
    x1, y1, x2, y2 = box
    dash = 18
    for x in range(x1, x2, dash * 2):
        d.line((x, y1, min(x + dash, x2), y1), fill=(245, 230, 200, 150), width=2)
        d.line((x, y2, min(x + dash, x2), y2), fill=(245, 230, 200, 150), width=2)
    for y in range(y1, y2, dash * 2):
        d.line((x1, y, x1, min(y + dash, y2)), fill=(245, 230, 200, 150), width=2)
        d.line((x2, y, x2, min(y + dash, y2)), fill=(245, 230, 200, 150), width=2)
    d.rounded_rectangle(box, radius=22, fill=(0, 0, 0, 30))
    d.text((x1 + 24, y1 + 22), "TEXT SAFE AREA", font=FONT_TINY, fill=(245, 230, 200, 170))


def draw_bar_scene(img, seed, taps=True, empty_space=True):
    rng = random.Random(seed)
    d = ImageDraw.Draw(img, "RGBA")
    # back wall and shelves
    d.rectangle((80, 150, 1000, 800), fill=(18, 14, 10, 180), outline=(142, 82, 35, 80), width=3)
    for y in (270, 430, 590):
        d.line((120, y, 960, y), fill=(AMBER[0], AMBER[1], AMBER[2], 80), width=4)
        for x in range(145, 925, 58):
            h = rng.randint(58, 110)
            d.rounded_rectangle((x, y - h, x + 22, y - 7), radius=7, fill=(50, 35, 20, 190), outline=(230, 180, 110, 55))
            d.ellipse((x + 4, y - h - 11, x + 18, y - h + 3), fill=(230, 170, 90, 100))
    if taps:
        for i, x in enumerate(range(300, 805, 70)):
            d.rounded_rectangle((x, 668, x + 22, 830), radius=8, fill=(95, 80, 62, 220))
            d.rectangle((x - 11, 650, x + 33, 675), fill=(170, 110, 48, 220))
            d.arc((x - 38, 805, x + 60, 890), 190, 340, fill=(220, 180, 130, 170), width=6)
    add_counter(img, 300)
    if empty_space:
        draw_safe_zone(img, "right" if seed % 2 else "left")


def draw_beer_glass(img, cx, cy, scale=1.0, beer=(219, 135, 36), foam=True):
    d = ImageDraw.Draw(img, "RGBA")
    w = int(116 * scale)
    h = int(260 * scale)
    top_w = int(w * 1.12)
    pts = [(cx - top_w // 2, cy), (cx + top_w // 2, cy), (cx + w // 2, cy + h), (cx - w // 2, cy + h)]
    d.polygon(pts, fill=(245, 245, 240, 36), outline=(255, 246, 220, 170))
    d.polygon([(cx - top_w // 2 + 9, cy + 36), (cx + top_w // 2 - 9, cy + 36), (cx + w // 2 - 8, cy + h - 18), (cx - w // 2 + 8, cy + h - 18)], fill=(*beer, 200))
    if foam:
        d.rounded_rectangle((cx - top_w // 2 + 6, cy + 18, cx + top_w // 2 - 6, cy + 56), radius=18, fill=(*FOAM, 230))
        for i in range(4):
            bx = cx - top_w // 2 + 26 + i * 30
            d.ellipse((bx, cy + 13, bx + 28, cy + 42), fill=(255, 247, 220, 210))
    d.line((cx - top_w // 2 + 18, cy + 42, cx - w // 2 + 18, cy + h - 30), fill=(255, 255, 245, 90), width=max(2, int(4 * scale)))
    d.ellipse((cx - w // 2 - 8, cy + h - 10, cx + w // 2 + 8, cy + h + 14), fill=(0, 0, 0, 70))


def draw_taster(img, cx, cy, scale=1.0, beer=(220, 136, 38)):
    draw_beer_glass(img, cx, cy, scale * 0.48, beer, foam=True)


def draw_shooter(img, cx, cy, scale=1.0, color=(196, 124, 43)):
    d = ImageDraw.Draw(img, "RGBA")
    w, h = int(74 * scale), int(126 * scale)
    pts = [(cx - w // 2, cy), (cx + w // 2, cy), (cx + int(w * 0.36), cy + h), (cx - int(w * 0.36), cy + h)]
    d.polygon(pts, fill=(255, 255, 255, 42), outline=(255, 245, 220, 180))
    d.polygon(
        [(cx - w // 2 + 7, cy + 35), (cx + w // 2 - 7, cy + 35), (cx + int(w * 0.32), cy + h - 10), (cx - int(w * 0.32), cy + h - 10)],
        fill=(*color, 210),
    )
    d.ellipse((cx - int(w * 0.4), cy + h - 4, cx + int(w * 0.4), cy + h + 12), fill=(0, 0, 0, 75))


def paste_product(img, path, center, max_h=520, rotate=0):
    if not path.exists():
        return
    product = Image.open(path).convert("RGBA")
    product = ImageOps.contain(product, (int(max_h * 0.55), max_h))
    if rotate:
        product = product.rotate(rotate, expand=True, resample=Image.Resampling.BICUBIC)
    shadow = Image.new("RGBA", product.size, (0, 0, 0, 0))
    alpha = product.split()[-1]
    shadow.putalpha(alpha.filter(ImageFilter.GaussianBlur(14)))
    sx = int(center[0] - product.width / 2 + 20)
    sy = int(center[1] - product.height / 2 + 26)
    img.alpha_composite(Image.new("RGBA", product.size, (0, 0, 0, 145)), (sx, sy))
    img.alpha_composite(product, (int(center[0] - product.width / 2), int(center[1] - product.height / 2)))


def draw_flight_scene(img, seed, title=""):
    rng = random.Random(seed)
    draw_bar_scene(img, seed, taps=False, empty_space="hero" in title.lower() or seed % 2 == 0)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle((185, 880, 895, 1045), radius=40, fill=(54, 34, 19, 235), outline=(AMBER[0], AMBER[1], AMBER[2], 120), width=4)
    colors = [(238, 184, 84), (222, 137, 36), (190, 90, 33), (118, 58, 31), (245, 151, 68)]
    for i, x in enumerate(range(270, 830, 112)):
        draw_taster(img, x, 735 + rng.randint(-10, 12), 1.15, colors[i % len(colors)])
    d.text((225, 1080), "Flight tray angle / top-down variant", font=FONT_BODY, fill=(*CREAM, 210))


def draw_product_scene(img, seed, title=""):
    rng = random.Random(seed)
    draw_bar_scene(img, seed, taps=False, empty_space=False)
    add_counter(img, 320)
    if any(k in title.lower() for k in ["lineup", "all beers", "range", "comparison"]):
        xs = [180, 300, 420, 540, 660, 780, 900]
        for i, x in enumerate(xs):
            paste_product(img, PRODUCT_FILES[(i + seed) % len(PRODUCT_FILES)], (x, 820 + (i % 2) * 26), max_h=380, rotate=(-5 if i % 2 else 4))
    else:
        paste_product(img, PRODUCT_FILES[seed % len(PRODUCT_FILES)], (460, 760), max_h=600, rotate=(-4 if "3/4" in title else 0))
        draw_beer_glass(img, 705, 700, 0.85, (225, 140, 38), foam=True)
    if any(k in title.lower() for k in ["hero", "poster", "background", "safe", "space"]):
        draw_safe_zone(img, "right")


def draw_food_scene(img, seed, title=""):
    rng = random.Random(seed)
    draw_bar_scene(img, seed, taps=False, empty_space=False)
    add_counter(img, 360)
    d = ImageDraw.Draw(img, "RGBA")
    # plate
    d.ellipse((210, 765, 725, 1100), fill=(235, 220, 195, 230), outline=(250, 240, 220, 180), width=5)
    d.ellipse((265, 825, 670, 1060), fill=(75, 48, 28, 110), outline=(180, 130, 85, 120), width=2)
    for i in range(6):
        x = 315 + (i % 3) * 92 + rng.randint(-12, 12)
        y = 850 + (i // 3) * 92 + rng.randint(-12, 12)
        d.rounded_rectangle((x, y, x + 118, y + 56), radius=28, fill=(184, 88, 38, 235), outline=(245, 160, 72, 145), width=3)
        d.arc((x + 10, y + 8, x + 110, y + 58), 0, 180, fill=(255, 205, 120, 80), width=2)
    d.ellipse((610, 890, 735, 1010), fill=(235, 225, 205, 240), outline=(250, 242, 225, 180), width=3)
    d.ellipse((635, 913, 710, 988), fill=(*RED_SAUCE, 235))
    if "dip" in title.lower() or "action" in title.lower() or "serving" in title.lower():
        draw_hand(img, 760, 835, angle=-25)
    draw_beer_glass(img, 805, 735, 0.9, (220, 132, 34), foam=True)
    if any(k in title.lower() for k in ["spread", "top-down", "hero"]):
        draw_safe_zone(img, "top")


def draw_hand(img, cx, cy, angle=0):
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle((cx - 35, cy - 12, cx + 160, cy + 32), radius=22, fill=(191, 132, 88, 230))
    d.ellipse((cx - 58, cy - 24, cx - 8, cy + 28), fill=(204, 148, 101, 235))
    d.rounded_rectangle((cx + 128, cy - 30, cx + 172, cy + 54), radius=18, fill=(30, 26, 22, 240))


def draw_people_scene(img, seed, title=""):
    rng = random.Random(seed)
    draw_bar_scene(img, seed, taps=True, empty_space=False)
    add_counter(img, 300)
    d = ImageDraw.Draw(img, "RGBA")
    centers = [285, 460, 635, 805] if any(k in title.lower() for k in ["group", "ladies", "friends", "cheers"]) else [410, 650]
    for i, x in enumerate(centers):
        head_y = 545 + rng.randint(-18, 16)
        d.ellipse((x - 42, head_y - 42, x + 42, head_y + 42), fill=(174, 116, 78, 225))
        d.rounded_rectangle((x - 62, head_y + 48, x + 62, head_y + 260), radius=42, fill=(38 + i * 12, 30 + i * 8, 23, 230))
        arm_y = head_y + 150
        if i % 2 == 0:
            d.line((x + 36, arm_y, x + 130, arm_y - 60), fill=(181, 122, 83, 230), width=22)
            draw_taster(img, x + 150, arm_y - 135, 0.85, (222, 138, 42))
        else:
            d.line((x - 36, arm_y, x - 128, arm_y - 60), fill=(181, 122, 83, 230), width=22)
            draw_taster(img, x - 150, arm_y - 135, 0.85, (236, 160, 65))
    if "cheers" in title.lower() or "ladies" in title.lower():
        d.line((410, 520, 680, 500), fill=(255, 235, 190, 80), width=2)
    if any(k in title.lower() for k in ["hero", "social", "cover"]):
        draw_safe_zone(img, "top")


def draw_shooter_scene(img, seed, title=""):
    draw_bar_scene(img, seed, taps=False, empty_space=True)
    add_counter(img, 350)
    colors = [(196, 124, 43), (215, 65, 77), (104, 175, 132), (222, 180, 62), (165, 92, 190), (232, 114, 58)]
    for i, x in enumerate(range(240, 865, 112)):
        draw_shooter(img, x, 760 + (i % 2) * 22, 1.22, colors[i % len(colors)])
    if "action" in title.lower() or "pour" in title.lower():
        d = ImageDraw.Draw(img, "RGBA")
        d.line((600, 560, 690, 730), fill=(235, 175, 75, 210), width=8)
        d.rounded_rectangle((545, 475, 680, 560), radius=25, fill=(50, 35, 22, 210), outline=(230, 180, 100, 110))


def draw_pour_scene(img, seed, title=""):
    draw_bar_scene(img, seed, taps=True, empty_space=False)
    add_counter(img, 330)
    d = ImageDraw.Draw(img, "RGBA")
    # bartender silhouette
    d.ellipse((270, 350, 380, 460), fill=(165, 108, 72, 230))
    d.rounded_rectangle((220, 465, 430, 820), radius=60, fill=(30, 25, 22, 240))
    d.line((420, 560, 640, 690), fill=(180, 120, 82, 230), width=34)
    d.rounded_rectangle((585, 625, 690, 705), radius=20, fill=(70, 50, 35, 230), outline=(220, 170, 105, 120))
    d.line((680, 705, 720, 850), fill=(235, 175, 72, 220), width=10)
    draw_beer_glass(img, 740, 865, 0.95, (225, 134, 34), foam=False)
    d.rounded_rectangle((145, 385, 235, 455), radius=18, fill=(AMBER[0], AMBER[1], AMBER[2], 160))


def draw_exterior_scene(img, seed, title=""):
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle((0, 0, W, H), fill=(13, 11, 10, 255))
    d.rectangle((80, 255, 1000, 1065), fill=(35, 27, 20, 245), outline=(AMBER[0], AMBER[1], AMBER[2], 95), width=5)
    d.rectangle((185, 430, 890, 575), fill=(20, 13, 8, 240), outline=(AMBER[0], AMBER[1], AMBER[2], 180), width=5)
    d.text((300, 468), "STEERMAN", font=font(58, True), fill=(245, 218, 170, 245))
    for x in (185, 430, 675):
        d.rectangle((x, 650, x + 160, 930), fill=(255, 178, 80, 45), outline=(245, 190, 120, 110), width=3)
    d.rectangle((460, 705, 620, 1065), fill=(18, 12, 8, 245), outline=(190, 120, 56, 160), width=4)
    d.rectangle((0, 1065, W, H), fill=(20, 18, 16, 255))
    for x in range(0, W, 90):
        d.ellipse((x, 1100, x + 55, 1120), fill=(245, 180, 90, 20))
    draw_safe_zone(img, "top")


def draw_detail_scene(img, seed, title=""):
    draw_bar_scene(img, seed, taps=False, empty_space=False)
    d = ImageDraw.Draw(img, "RGBA")
    if "menu" in title.lower():
        menu = ASSETS / "menu-official.jpg"
        if menu.exists():
            m = Image.open(menu).convert("RGBA")
            m = ImageOps.contain(m, (500, 720))
            img.alpha_composite(m, (150, 390))
        paste_product(img, PRODUCT_FILES[seed % len(PRODUCT_FILES)], (760, 780), max_h=430)
    elif "logo" in title.lower() or "coaster" in title.lower():
        d.ellipse((260, 480, 820, 1040), fill=(38, 27, 16, 245), outline=(AMBER[0], AMBER[1], AMBER[2], 155), width=8)
        logo = ASSETS / "logo-steersman.png"
        if logo.exists():
            lg = Image.open(logo).convert("RGBA")
            lg = ImageOps.contain(lg, (380, 380))
            img.alpha_composite(lg, (350, 575))
    elif "texture" in title.lower() or "macro" in title.lower():
        for i in range(80):
            x = random.Random(seed + i).randint(0, W)
            y = random.Random(seed * 2 + i).randint(230, 1080)
            r = random.Random(seed * 3 + i).randint(12, 70)
            d.ellipse((x - r, y - r, x + r, y + r), fill=(AMBER[0], AMBER[1], AMBER[2], random.Random(seed + i).randint(15, 65)))
        draw_beer_glass(img, 540, 610, 1.55, (224, 136, 36), foam=True)
    else:
        paste_product(img, PRODUCT_FILES[seed % len(PRODUCT_FILES)], (540, 735), max_h=520)
        draw_safe_zone(img, "right")
    add_counter(img, 220)


def classify(title, detail):
    t = f"{title} {detail}".lower()
    if any(k in t for k in ["exterior", "signage", "mặt tiền", "bien hieu"]):
        return "exterior"
    if "shooter" in t:
        return "shooter"
    if any(k in t for k in ["wing", "food", "món", "plate", "dip", "sauce", "spread", "pairing", "fries", "ingredient"]):
        return "food"
    if any(k in t for k in ["ladies", "friends", "cheers", "people", "group", "lifestyle", "first sip", "walking", "arrival", "khách", "bạn"]):
        return "people"
    if any(k in t for k in ["bartender", "pour", "tap handles", "tap close", "serving", "hand-off", "staff", "rót", "phục vụ"]):
        return "pour"
    if any(k in t for k in ["flight", "taster", "color comparison", "hard soda"]):
        return "flight"
    if any(k in t for k in ["product", "can", "bottle", "sku", "label", "lineup", "beer hero", "glass beauty", "beer color", "individual"]):
        return "product"
    if any(k in t for k in ["menu", "logo", "texture", "macro", "coaster", "bottle cap", "tab", "detail"]):
        return "detail"
    if any(k in t for k in ["bar", "tap wall", "ambience", "venue", "background", "empty safe", "table ready"]):
        return "bar"
    return "bar"


SCENE_DRAWERS = {
    "bar": draw_bar_scene,
    "flight": draw_flight_scene,
    "product": draw_product_scene,
    "food": draw_food_scene,
    "people": draw_people_scene,
    "shooter": draw_shooter_scene,
    "pour": draw_pour_scene,
    "exterior": draw_exterior_scene,
    "detail": draw_detail_scene,
}


def add_caption(img, category_label, number, title, purpose):
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle((54, 52, 404, 103), radius=22, fill=(0, 0, 0, 120), outline=(196, 124, 43, 90), width=2)
    d.text((78, 65), f"{category_label.upper()}  {number:02d}", font=FONT_LABEL, fill=(*CREAM, 230))
    d.rectangle((0, H - 225, W, H), fill=(0, 0, 0, 170))
    title_lines = wrap_text(d, title, 900, FONT_TITLE)[:2]
    y = H - 205
    for line in title_lines:
        d.text((72, y), line, font=FONT_TITLE, fill=CREAM)
        y += 42
    purpose_text = purpose.replace("\n", " ")
    purpose_lines = wrap_text(d, purpose_text, 880, FONT_SMALL)[:3]
    y += 4
    for line in purpose_lines:
        d.text((74, y), line, font=FONT_SMALL, fill=(220, 195, 160))
        y += 29


def make_image(category_key, category_label, number, row):
    done, priority, title, detail, purpose = row
    seed = abs(hash((category_key, number, title))) % (2**31)
    img = gradient_background(seed)
    scene = classify(title, detail)
    drawer = SCENE_DRAWERS[scene]
    drawer(img, seed, title)
    add_caption(img, category_label, number, title, f"Priority {priority} | {purpose}")
    return img.convert("RGB")


def make_contact_sheet(records):
    thumb_w, thumb_h = 216, 270
    cols = 5
    rows = math.ceil(len(records) / cols)
    sheet = Image.new("RGB", (cols * thumb_w, rows * (thumb_h + 54)), (20, 16, 8))
    d = ImageDraw.Draw(sheet)
    for idx, record in enumerate(records):
        img = Image.open(record["path"]).convert("RGB")
        img = ImageOps.fit(img, (thumb_w, thumb_h), method=Image.Resampling.LANCZOS)
        x = (idx % cols) * thumb_w
        y = (idx // cols) * (thumb_h + 54)
        sheet.paste(img, (x, y))
        code = record["code"]
        name = record["title"][:24] + ("..." if len(record["title"]) > 24 else "")
        d.text((x + 8, y + thumb_h + 6), code, font=font(16, True), fill=CREAM)
        d.text((x + 8, y + thumb_h + 27), name, font=font(14), fill=(218, 190, 150))
    out = OUT / "00_contact_sheet_all_shots.jpg"
    sheet.save(out, quality=92, optimize=True)
    return out


def write_index(records, contact_path):
    grouped = {}
    for record in records:
        grouped.setdefault(record["category_label"], []).append(record)
    parts = [
        "<!doctype html>",
        "<html><head><meta charset='utf-8'><title>Steerman Shot Examples</title>",
        "<style>body{margin:0;background:#0a0805;color:#f5e6c8;font-family:Arial,sans-serif}main{padding:32px}h1{margin:0 0 6px;font-size:30px}h2{margin-top:34px;color:#c47c2b}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:18px}.card{background:#141008;border:1px solid #3d2a14;border-radius:8px;overflow:hidden}.card img{width:100%;display:block}.card div{padding:10px 12px}.code{color:#c47c2b;font-weight:700;font-size:13px}.title{font-size:14px;line-height:1.35}.purpose{color:#c9b18b;font-size:12px;line-height:1.35}.contact{max-width:100%;border:1px solid #3d2a14;border-radius:8px}</style>",
        "</head><body><main>",
        "<h1>Steerman Weekly Promotion - Shot Example Folder</h1>",
        "<p>Generated reference images for photoshoot briefing. Use these as composition examples, not final campaign photos.</p>",
        f"<p><a style='color:#c47c2b' href='{contact_path.name}'>Open contact sheet</a></p>",
        f"<img class='contact' src='{contact_path.name}' alt='Contact sheet'>",
    ]
    for category_label, items in grouped.items():
        parts.append(f"<h2>{html.escape(category_label)}</h2><div class='grid'>")
        for item in items:
            rel = item["path"].name
            parts.append(
                "<article class='card'>"
                f"<a href='{rel}'><img src='{rel}' alt='{html.escape(item['title'])}'></a>"
                "<div>"
                f"<div class='code'>{html.escape(item['code'])}</div>"
                f"<div class='title'>{html.escape(item['title'])}</div>"
                f"<div class='purpose'>{html.escape(item['purpose'])}</div>"
                "</div></article>"
            )
        parts.append("</div>")
    parts.append("</main></body></html>")
    (OUT / "index.html").write_text("\n".join(parts), encoding="utf-8")

    readme_lines = [
        "# Steerman weekly promotion shot examples",
        "",
        "Generated reference images for photoshoot briefing.",
        "",
        f"- Total shot images: {len(records)}",
        "- Open `index.html` to browse thumbnails.",
        "- Open `00_contact_sheet_all_shots.jpg` for one-page overview.",
        "",
    ]
    for record in records:
        readme_lines.append(f"- `{record['path'].name}` - {record['title']} ({record['purpose']})")
    (OUT / "README.md").write_text("\n".join(readme_lines), encoding="utf-8")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    data = content()
    categories = [
        ("quick", "Quick capture"),
        ("venue", "Venue ambience"),
        ("product", "Beer product"),
        ("food", "Food pairing"),
        ("promo", "Promo days"),
        ("people", "Lifestyle action"),
    ]

    records = []
    for cat_idx, (category_key, category_label) in enumerate(categories, start=1):
        for number, row in enumerate(data[category_key], start=1):
            title = row[2]
            purpose = row[4]
            filename = f"{cat_idx:02d}_{category_key}_{number:02d}_{slugify(title)}.jpg"
            path = OUT / filename
            img = make_image(category_key, category_label, number, row)
            img.save(path, quality=92, optimize=True)
            records.append(
                {
                    "code": f"{cat_idx:02d}-{number:02d}",
                    "category": category_key,
                    "category_label": category_label,
                    "title": title,
                    "purpose": purpose,
                    "path": path,
                }
            )
            print(path)
    contact = make_contact_sheet(records)
    write_index(records, contact)
    print(f"Generated {len(records)} shot example images in {OUT}")


if __name__ == "__main__":
    main()
