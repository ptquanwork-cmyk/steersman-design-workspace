from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
OUT = ROOT.parent / "02-Posters/Posters 2026-06 (first set)"

W, H = 1080, 1620

COLORS = {
    "yellow": (248, 204, 45),
    "ink": (18, 17, 15),
    "cream": (246, 236, 215),
    "foam": (250, 245, 232),
    "green": (40, 121, 80),
    "brown": (94, 56, 31),
    "red": (190, 49, 43),
    "orange": (238, 130, 44),
    "pink": (236, 105, 102),
    "teal": (33, 171, 149),
    "purple": (79, 59, 134),
}


def font_path(*names: str) -> str | None:
    folders = [Path("C:/Windows/Fonts"), Path("/usr/share/fonts/truetype")]
    for folder in folders:
        for name in names:
            p = folder / name
            if p.exists():
                return str(p)
    return None


SERIF = font_path("georgiab.ttf", "Georgia.ttf", "timesbd.ttf")
SERIF_REG = font_path("georgia.ttf", "times.ttf")
SANS = font_path("arial.ttf", "segoeui.ttf")
SANS_BOLD = font_path("arialbd.ttf", "seguisb.ttf", "impact.ttf")
CONDENSED = font_path("impact.ttf", "arialbd.ttf")
SCRIPT = font_path("segoesc.ttf", "comic.ttf", "georgiai.ttf")


def f(size: int, kind: str = "sans") -> ImageFont.FreeTypeFont:
    paths = {
        "serif": SERIF,
        "serif_reg": SERIF_REG,
        "sans": SANS,
        "bold": SANS_BOLD,
        "condensed": CONDENSED,
        "script": SCRIPT,
    }
    return ImageFont.truetype(paths.get(kind) or SANS_BOLD or SANS or SERIF, size)


def canvas(w: int = W, h: int = H, color=COLORS["foam"]) -> Image.Image:
    return Image.new("RGBA", (w, h), color + (255,))


def rounded(draw: ImageDraw.ImageDraw, box, r, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def paste_shadow(
    base: Image.Image,
    img: Image.Image,
    xy: tuple[int, int],
    opacity: int = 120,
    blur: int = 18,
    offset: tuple[int, int] = (12, 18),
):
    if img.mode != "RGBA":
        img = img.convert("RGBA")
    alpha = img.getchannel("A")
    shadow = Image.new("RGBA", img.size, (0, 0, 0, opacity))
    shadow.putalpha(alpha.filter(ImageFilter.GaussianBlur(blur)))
    base.alpha_composite(shadow, (xy[0] + offset[0], xy[1] + offset[1]))
    base.alpha_composite(img, xy)


def fit_text(draw, text: str, max_w: int, size: int, kind: str, min_size=18):
    while size >= min_size:
        font = f(size, kind)
        bbox = draw.textbbox((0, 0), text, font=font)
        if bbox[2] - bbox[0] <= max_w:
            return font
        size -= 2
    return f(min_size, kind)


def center_text(draw, box, text, font, fill, spacing=4, anchor="mm"):
    x0, y0, x1, y1 = box
    draw.multiline_text(
        ((x0 + x1) / 2, (y0 + y1) / 2),
        text,
        font=font,
        fill=fill,
        anchor=anchor,
        align="center",
        spacing=spacing,
    )


def resize_cover(img: Image.Image, size: tuple[int, int]) -> Image.Image:
    return ImageOps.fit(img.convert("RGBA"), size, Image.Resampling.LANCZOS)


def logo(size: int) -> Image.Image:
    img = Image.open(ASSETS / "logo-steersman.png").convert("RGBA")
    img.thumbnail((size, size), Image.Resampling.LANCZOS)
    return img


def texture(img: Image.Image, amount: int = 16, seed: int = 0):
    random.seed(seed)
    w, h = img.size
    noise = Image.new("L", (w, h))
    pix = noise.load()
    for y in range(h):
        for x in range(w):
            pix[x, y] = random.randrange(120, 256)
    noise = noise.filter(ImageFilter.GaussianBlur(0.4))
    layer = Image.new("RGBA", (w, h), (0, 0, 0, amount))
    layer.putalpha(noise.point(lambda p: max(0, min(amount, p * amount // 255))))
    img.alpha_composite(layer)


def gradient_bg(w, h, top, bottom) -> Image.Image:
    img = Image.new("RGBA", (w, h))
    draw = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        draw.line([(0, y), (w, y)], fill=c + (255,))
    return img


def mask_bottle(size: tuple[int, int]) -> Image.Image:
    w, h = size
    scale = 4
    m = Image.new("L", (w * scale, h * scale), 0)
    d = ImageDraw.Draw(m)
    s = scale
    body = [int(w * 0.13 * s), int(h * 0.34 * s), int(w * 0.87 * s), int(h * 0.98 * s)]
    d.rounded_rectangle(body, radius=int(w * 0.18 * s), fill=255)
    shoulder = [
        (int(w * 0.21 * s), int(h * 0.38 * s)),
        (int(w * 0.33 * s), int(h * 0.25 * s)),
        (int(w * 0.67 * s), int(h * 0.25 * s)),
        (int(w * 0.79 * s), int(h * 0.38 * s)),
    ]
    d.polygon(shoulder, fill=255)
    d.rounded_rectangle(
        [int(w * 0.37 * s), int(h * 0.05 * s), int(w * 0.63 * s), int(h * 0.34 * s)],
        radius=int(w * 0.06 * s),
        fill=255,
    )
    d.rounded_rectangle(
        [int(w * 0.33 * s), 0, int(w * 0.67 * s), int(h * 0.08 * s)],
        radius=int(w * 0.05 * s),
        fill=255,
    )
    return m.resize(size, Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(0.4))


def mask_can(size: tuple[int, int]) -> Image.Image:
    w, h = size
    scale = 4
    m = Image.new("L", (w * scale, h * scale), 0)
    d = ImageDraw.Draw(m)
    s = scale
    d.rounded_rectangle(
        [int(w * 0.05 * s), int(h * 0.02 * s), int(w * 0.95 * s), int(h * 0.98 * s)],
        radius=int(w * 0.16 * s),
        fill=255,
    )
    d.ellipse([int(w * 0.08 * s), 0, int(w * 0.92 * s), int(h * 0.13 * s)], fill=255)
    d.ellipse([int(w * 0.08 * s), int(h * 0.87 * s), int(w * 0.92 * s), h * s], fill=255)
    return m.resize(size, Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(0.4))


PRODUCTS = {
    "flying": ("object-flying-bees-bottle.png", (31, 0, 123, 340), "bottle"),
    "dark": ("object-dark-horse-bottle.png", (43, 0, 144, 350), "bottle"),
    "hoppy": ("object-hoppy-monster-bottle.png", (26, 0, 119, 340), "bottle"),
    "space": ("object-space-pirate-bottle.png", (25, 0, 132, 350), "bottle"),
    "mango": ("object-mango-can.png", (0, 70, 122, 280), "can"),
    "pink": ("object-pink-guava-can.png", (0, 64, 130, 280), "can"),
    "peach": ("object-peach-can.png", (0, 20, 118, 255), "can"),
    "tropical": ("object-tropical-punch-can.png", (0, 10, 130, 258), "can"),
}


def bg_candidate(rgb: tuple[int, int, int]) -> bool:
    r, g, b = rgb
    mx, mn = max(rgb), min(rgb)
    if mx > 226:
        return True
    if r > 205 and g > 150 and b < 105:
        return True
    if g > 120 and r < 170 and b < 190 and g - r > 16:
        return True
    if b > 125 and g > 105 and r < 165:
        return True
    if r > 170 and b > 100 and g < 170:
        return True
    if r > 175 and g > 80 and b < 135:
        return True
    if mx - mn < 28 and mx > 170:
        return True
    return False


def connected_background_mask(im: Image.Image, shape: Image.Image) -> Image.Image:
    rgb = im.convert("RGB")
    w, h = im.size
    sp = shape.load()
    rp = rgb.load()
    visited = set()
    stack = []
    for y in range(h):
        for x in range(w):
            if not sp[x, y] or not bg_candidate(rp[x, y]):
                continue
            at_image_edge = x == 0 or y == 0 or x == w - 1 or y == h - 1
            at_shape_edge = False
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if nx < 0 or ny < 0 or nx >= w or ny >= h or not sp[nx, ny]:
                    at_shape_edge = True
                    break
            if at_image_edge or at_shape_edge:
                stack.append((x, y))
    while stack:
        x, y = stack.pop()
        if (x, y) in visited or x < 0 or y < 0 or x >= w or y >= h:
            continue
        if not sp[x, y] or not bg_candidate(rp[x, y]):
            continue
        visited.add((x, y))
        stack.extend([(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)])
    mask = Image.new("L", (w, h), 0)
    mp = mask.load()
    for x, y in visited:
        mp[x, y] = 255
    return mask.filter(ImageFilter.GaussianBlur(0.6))


def product(name: str, height: int, angle: float = 0) -> Image.Image:
    file, crop, kind = PRODUCTS[name]
    im = Image.open(ASSETS / file).convert("RGBA").crop(crop)
    mask = mask_bottle(im.size) if kind == "bottle" else mask_can(im.size)
    im.putalpha(mask)
    ratio = height / im.height
    im = im.resize((max(1, int(im.width * ratio)), height), Image.Resampling.LANCZOS)
    if angle:
        im = im.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    return im


def label_card(file: str, size: tuple[int, int]) -> Image.Image:
    im = Image.open(ASSETS / file).convert("RGBA")
    return resize_cover(im, size)


def beer_glow(img: Image.Image, center, radius, color, alpha=60):
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(glow)
    for i in range(radius, 0, -8):
        a = int(alpha * (i / radius) ** 2)
        d.ellipse(
            [center[0] - i, center[1] - i, center[0] + i, center[1] + i],
            fill=color + (a,),
        )
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(20)))


def poster_01_brand_board():
    img = canvas(1440, 1800, (243, 241, 235))
    d = ImageDraw.Draw(img)
    texture(img, 7, 10)
    margin, gap = 36, 28
    cols, rows = 3, 4
    cw = (img.width - margin * 2 - gap * (cols - 1)) // cols
    ch = (img.height - margin * 2 - gap * (rows - 1)) // rows

    def tile(c, r, fill=(250, 248, 240), spanx=1, spany=1):
        x = margin + c * (cw + gap)
        y = margin + r * (ch + gap)
        w = cw * spanx + gap * (spanx - 1)
        h = ch * spany + gap * (spany - 1)
        shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        sd = ImageDraw.Draw(shadow)
        sd.rounded_rectangle([0, 0, w, h], radius=18, fill=(0, 0, 0, 45))
        img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(10)), (x + 6, y + 8))
        rounded(d, [x, y, x + w, y + h], 18, fill, (218, 204, 174), 1)
        return x, y, w, h

    x, y, w, h = tile(0, 0)
    l = logo(300)
    img.alpha_composite(l, (x + (w - l.width) // 2, y + 34))
    d.text((x + 28, y + h - 58), "Logo lockup", font=f(28, "bold"), fill=(58, 55, 48))

    x, y, w, h = tile(1, 0)
    center_text(d, (x + 30, y + 30, x + w - 30, y + h - 20), "Steersman\nBrewery", f(66, "serif"), COLORS["ink"], 6)

    x, y, w, h = tile(2, 0)
    d.text((x + 105, y + 80), "Preserve\nRefine\nSync", font=f(58, "bold"), fill=COLORS["ink"], spacing=6)
    d.text((x + 28, y + h - 58), "Strategic direction", font=f(28, "bold"), fill=(58, 55, 48))

    x, y, w, h = tile(0, 1)
    swatches = [
        ("helm yellow", COLORS["yellow"]),
        ("ink", COLORS["ink"]),
        ("foam", COLORS["cream"]),
        ("hop green", COLORS["green"]),
    ]
    for i, (name, col) in enumerate(swatches):
        sx = x + 16 + i * 104
        rounded(d, [sx, y + 48, sx + 88, y + 136], 12, col)
        label_font = fit_text(d, name, 94, 19, "sans", 14)
        d.text((sx, y + 164), name, font=label_font, fill=COLORS["ink"])
    d.text((x + 28, y + h - 58), "Palette", font=f(28, "bold"), fill=(58, 55, 48))

    x, y, w, h = tile(1, 1)
    card = label_card("product-hoppy-monster.png", (w - 70, h - 94))
    img.alpha_composite(card, (x + 35, y + 26))
    d.text((x + 28, y + h - 48), "Product labels", font=f(28, "bold"), fill=(58, 55, 48))

    x, y, w, h = tile(2, 1)
    card = label_card("product-pink-guava.png", (w - 70, h - 94))
    img.alpha_composite(card, (x + 35, y + 26))
    d.text((x + 28, y + h - 48), "Hard soda system", font=f(28, "bold"), fill=(58, 55, 48))

    x, y, w, h = tile(0, 2)
    menu = label_card("menu-official.jpg", (w - 80, h - 130))
    paste_shadow(img, menu, (x + 40, y + 55), 55, 12, (4, 6))
    d.text((x + 28, y + h - 58), "Official menu", font=f(28, "bold"), fill=(58, 55, 48))

    x, y, w, h = tile(1, 2)
    board = label_card("menu-event-1.png", (w - 70, h - 110))
    paste_shadow(img, board, (x + 35, y + 38), 55, 10, (4, 6))
    d.text((x + 28, y + h - 58), "Event tap board", font=f(28, "bold"), fill=(58, 55, 48))

    x, y, w, h = tile(2, 2)
    for name, px in zip(["flying", "hoppy", "mango", "pink"], [x + 35, x + 135, x + 250, x + 345]):
        p = product(name, 245 if name in ["flying", "hoppy"] else 190)
        paste_shadow(img, p, (px, y + h - p.height - 74), 80, 12, (6, 10))
    d.text((x + 28, y + h - 58), "Lineup mockups", font=f(28, "bold"), fill=(58, 55, 48))

    x, y, w, h = tile(0, 3)
    d.text((x + 40, y + 72), "CRAFT BEER\n& HARD SODA", font=f(56, "condensed"), fill=COLORS["ink"], spacing=2)
    d.text((x + 42, y + 238), "200ml | 330ml | 900ml", font=f(28, "bold"), fill=COLORS["green"])
    d.text((x + 42, y + 294), "tap pours from 40k", font=f(32, "sans"), fill=COLORS["brown"])

    x, y, w, h = tile(1, 3, COLORS["yellow"])
    d.text((x + 34, y + 56), "84 PHAM VIET CHANH", font=f(35, "bold"), fill=COLORS["ink"])
    d.text((x + 34, y + 108), "THANH MY TAY - HO CHI MINH CITY", font=f(23, "sans"), fill=COLORS["ink"])
    d.text((x + 34, y + 177), "076-760-1869", font=f(42, "bold"), fill=COLORS["ink"])
    d.text((x + 34, y + 239), "INFO@STEERSMAN-BREWERY.COM", font=f(17, "bold"), fill=COLORS["ink"])
    l = logo(130)
    img.alpha_composite(l, (x + w - l.width - 28, y + h - l.height - 26))

    x, y, w, h = tile(2, 3, COLORS["green"])
    center_text(d, (x + 34, y + 28, x + w - 34, y + h - 28), "Preserve\nRefine\nSync", f(58, "serif"), COLORS["foam"], 10)
    img.save(OUT / "01-steersman-brand-identity-grid.png")


def draw_tile_pattern(img: Image.Image, box, fill, motif: str):
    d = ImageDraw.Draw(img)
    rounded(d, box, 0, fill)
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    ink = COLORS["ink"] + (190,)
    red = COLORS["red"] + (210,)
    cream = COLORS["cream"] + (210,)
    if motif == "honey":
        for yy in range(y0 + 10, y1, 38):
            for xx in range(x0 + 10, x1, 44):
                r = 16
                pts = [(xx + r * math.cos(math.pi / 3 * k), yy + r * math.sin(math.pi / 3 * k)) for k in range(6)]
                d.line(pts + [pts[0]], fill=ink, width=2)
    elif motif == "waves":
        for yy in range(y0 + 18, y1, 30):
            d.arc([x0 + 10, yy - 14, x1 - 10, yy + 22], 180, 350, fill=cream, width=4)
    elif motif == "beer":
        d.rounded_rectangle([x0 + w * 0.35, y0 + 28, x0 + w * 0.62, y1 - 26], radius=18, outline=ink, width=5)
        d.rectangle([x0 + w * 0.36, y0 + h * 0.45, x0 + w * 0.61, y1 - 30], fill=(255, 191, 46, 210))
        d.ellipse([x0 + w * 0.58, y0 + 64, x0 + w * 0.83, y0 + 132], outline=ink, width=5)
    elif motif == "sun":
        d.ellipse([x0 + 34, y0 + 34, x0 + w - 34, y0 + h - 34], outline=cream, width=8)
        for a in range(0, 360, 30):
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            d.line(
                [
                    (cx + math.cos(math.radians(a)) * 18, cy + math.sin(math.radians(a)) * 18),
                    (cx + math.cos(math.radians(a)) * 82, cy + math.sin(math.radians(a)) * 82),
                ],
                fill=red,
                width=4,
            )
    elif motif == "helm":
        d.ellipse([x0 + 40, y0 + 28, x1 - 40, y1 - 28], outline=ink, width=5)
        center_text(d, box, "S", f(78, "serif"), ink)
    elif motif == "hop":
        for i in range(5):
            cx = x0 + 35 + i * 44
            cy = y0 + h / 2
            d.ellipse([cx, cy - 28, cx + 42, cy + 24], fill=(42, 129, 86, 210), outline=ink, width=2)
    else:
        for i in range(4):
            d.rectangle([x0 + i * w / 4, y0, x0 + (i + 0.55) * w / 4, y1], fill=(255, 255, 255, 42))


def poster_02_story_collage():
    img = canvas(W, H, (246, 233, 211))
    d = ImageDraw.Draw(img)
    texture(img, 12, 20)
    l = logo(112)
    img.alpha_composite(l, (W - l.width - 48, 46))
    d.text((54, 260), "A CRAFT\nPOUR\nWITH\nA STORY", font=f(68, "condensed"), fill=COLORS["ink"], spacing=0)
    d.text((54, 575), "Steersman", font=f(30, "serif"), fill=COLORS["brown"])
    d.text((54, 615), "honey ale / hops / soda", font=f(23, "sans"), fill=COLORS["red"])

    motifs = ["honey", "waves", "sun", "hop", "beer", "helm", "stripe", "honey", "waves", "sun", "hop", "beer"]
    palette = [
        COLORS["orange"], COLORS["yellow"], COLORS["foam"], COLORS["green"],
        COLORS["red"], (245, 182, 89), (240, 217, 161), (237, 100, 60)
    ]
    x0, y0 = 340, 115
    tile_w, tile_h = 168, 168
    idx = 0
    for row in range(7):
        for col in range(3):
            if row in [1, 2, 3, 4] and col == 1:
                continue
            bx = x0 + col * 145 + (20 if row % 2 else 0)
            by = y0 + row * 170
            if by > H - 210:
                continue
            draw_tile_pattern(img, (bx, by, bx + tile_w, by + tile_h), palette[idx % len(palette)], motifs[idx % len(motifs)])
            idx += 1

    beer_glow(img, (620, 770), 330, (247, 170, 41), 42)
    p = product("flying", 910, -1.5)
    paste_shadow(img, p, ((W - p.width) // 2 + 78, 325), 150, 28, (18, 26))
    for i in range(80):
        x = random.randint(505, 725)
        y = random.randint(310, 1080)
        r = random.randint(2, 6)
        d.ellipse([x, y, x + r, y + r], fill=(255, 255, 230, random.randint(75, 155)))

    rounded(d, [72, H - 190, W - 72, H - 90], 0, (247, 202, 45, 255))
    d.text((100, H - 158), "FLYING BEES HONEY ALE  |  4.9% ABV  |  IBU 13  |  85K / 330ML", font=f(29, "bold"), fill=COLORS["ink"])
    d.text((100, H - 115), "84 Pham Viet Chanh - Thanh My Tay - Ho Chi Minh City", font=f(24, "sans"), fill=COLORS["ink"])
    img.save(OUT / "02-steersman-craft-story-collage.png")


def poster_03_golden_double():
    img = gradient_bg(W, H, (246, 220, 148), (229, 185, 94))
    d = ImageDraw.Draw(img)
    texture(img, 12, 30)
    for r in [420, 660, 900]:
        d.ellipse([W // 2 - r, 180 - r // 2, W // 2 + r, 180 + r // 2], outline=(255, 255, 255, 44), width=6)
    l = logo(92)
    img.alpha_composite(l, ((W - l.width) // 2, 50))
    center_text(d, (60, 150, W - 60, 420), "Double Pour\nDouble Cheers", f(96, "serif"), COLORS["brown"], 4)
    d.text((376, 405), "STEERSMAN TAPROOM SETS", font=f(28, "bold"), fill=(95, 60, 35))

    def pedestal(x, y, w, h):
        d.rectangle([x, y, x + w, y + h], fill=(246, 207, 130, 255))
        d.polygon([(x, y), (x + 38, y - 28), (x + w + 38, y - 28), (x + w, y)], fill=(253, 228, 168, 255))
        d.polygon([(x + w, y), (x + w + 38, y - 28), (x + w + 38, y + h - 28), (x + w, y + h)], fill=(216, 163, 78, 255))

    for args in [(90, 905, 180, 260), (345, 840, 250, 330), (705, 900, 200, 280), (130, 1160, 220, 220), (640, 1185, 240, 200)]:
        pedestal(*args)

    placements = [
        ("flying", 420, 115, 640, -2),
        ("dark", 450, 270, 575, 1.5),
        ("hoppy", 450, 446, 545, -1),
        ("space", 440, 624, 622, 2),
        ("mango", 300, 174, 1015, -4),
        ("pink", 300, 746, 1010, 4),
        ("tropical", 260, 455, 970, -2),
    ]
    for name, ht, x, y, ang in placements:
        p = product(name, ht, ang)
        paste_shadow(img, p, (x, y), 105, 18, (8, 16))

    for i in range(34):
        x = random.randint(40, W - 40)
        y = random.randint(230, 1040)
        d.polygon([(x, y), (x + 12, y + 8), (x + 2, y + 25), (x - 10, y + 11)], fill=random.choice([COLORS["yellow"], COLORS["brown"], COLORS["foam"], COLORS["green"]]) + (220,))

    rounded(d, [60, H - 285, W - 60, H - 170], 0, (103, 73, 43, 180), (255, 250, 225), 2)
    deals = [
        ("FLYING BEES", "85K"),
        ("DARK HORSE", "85K"),
        ("HOPPY IPA", "95K"),
        ("SPACE LAGER", "95K"),
        ("HARD SODA", "75K"),
    ]
    x = 78
    for name, price in deals:
        d.text((x, H - 262), name, font=f(19, "bold"), fill=COLORS["cream"])
        d.text((x, H - 228), price, font=f(47, "serif"), fill=(255, 255, 240))
        x += 198
        if x < W - 90:
            d.line([(x - 25, H - 268), (x - 25, H - 186)], fill=(255, 255, 255, 120), width=2)
    d.text((68, H - 120), "SUNDAY TO THURSDAY", font=f(31, "serif"), fill=COLORS["foam"])
    d.text((618, H - 128), "AVAILABLE AT 84 PHAM VIET CHANH", font=f(24, "bold"), fill=COLORS["foam"])
    d.text((372, H - 68), "DRINK RESPONSIBLY", font=f(21, "sans"), fill=(93, 60, 35))
    img.save(OUT / "03-steersman-golden-double-pour.png")


def rayburst(d, cx, cy, r, color):
    for a in range(0, 360, 18):
        x1 = cx + math.cos(math.radians(a)) * (r * 0.55)
        y1 = cy + math.sin(math.radians(a)) * (r * 0.55)
        x2 = cx + math.cos(math.radians(a)) * r
        y2 = cy + math.sin(math.radians(a)) * r
        d.line([(x1, y1), (x2, y2)], fill=color, width=5)


def simple_hand(img, x, y, angle=0, flip=False):
    hand = Image.new("RGBA", (230, 170), (0, 0, 0, 0))
    d = ImageDraw.Draw(hand)
    skin = (224, 166, 130, 255)
    outline = (170, 112, 86, 130)
    d.rounded_rectangle([22, 55, 158, 125], radius=34, fill=skin, outline=outline, width=2)
    for i in range(4):
        d.rounded_rectangle([78 + i * 25, 20, 100 + i * 25, 88], radius=11, fill=skin, outline=outline, width=1)
    d.rounded_rectangle([0, 78, 68, 130], radius=22, fill=skin, outline=outline, width=1)
    d.rectangle([150, 68, 230, 116], fill=skin)
    if flip:
        hand = ImageOps.mirror(hand)
    if angle:
        hand = hand.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
    img.alpha_composite(hand, (x, y))


def poster_04_refreshing_deals():
    img = canvas(W, H, (244, 240, 235))
    d = ImageDraw.Draw(img)
    texture(img, 10, 40)
    d.text((360, 535), "REFRESHING", font=f(55, "bold"), fill=COLORS["red"])
    d.text((350, 610), "DEALS", font=f(86, "bold"), fill=COLORS["red"])
    l = logo(92)
    img.alpha_composite(l, (W - 145, 90))
    d.rectangle([W - 318, 178, W - 42, 225], fill=(120, 41, 135, 230))
    d.text((W - 304, 190), "steersman-brewery.com", font=f(23, "bold"), fill=COLORS["foam"])

    blocks = [
        (205, 110, 300, 280),
        (0, 730, 450, 230),
        (700, 710, 380, 250),
        (0, 1245, 520, 260),
        (760, 1230, 320, 340),
    ]
    for b in blocks:
        d.rectangle([b[0], b[1], b[0] + b[2], b[1] + b[3]], fill=COLORS["yellow"])
        rayburst(d, b[0] + b[2] // 2, b[1] + b[3] // 2, min(b[2], b[3]) // 2 - 10, COLORS["red"])
        d.polygon([(b[0] + 60, b[1] + 80), (b[0] + 110, b[1] + 120), (b[0] + 70, b[1] + 122), (b[0] + 130, b[1] + 190)], fill=(255, 255, 255, 185))

    items = [
        ("mango", 285, 70, 78, 14, "NOW\n50K", "MANGO HARD SODA", 352, 170, 230),
        ("hoppy", 500, 80, 780, -12, "NOW\n95K", "HOPPY MONSTER IPA", 375, 990, 245),
        ("pink", 330, 680, 575, 12, "NOW\n75K", "PINK GUAVA HARD SODA", 800, 685, 245),
        ("space", 500, 755, 1082, -10, "NOW\n95K", "SPACE PIRATE LAGER", 800, 1292, 245),
        ("tropical", 285, 72, 1266, 8, "NOW\n75K", "TROPICAL PUNCH", 292, 1378, 245),
    ]
    hands = [(185, 145, -12, False), (0, 928, 10, False), (845, 665, 185, True), (825, 1238, -170, True), (0, 1358, -5, False)]
    for hx, hy, a, flip in hands:
        simple_hand(img, hx, hy, a, flip)
    for name, ht, x, y, ang, price, desc, bx, by, bw in items:
        p = product(name, ht, ang)
        paste_shadow(img, p, (x, y), 130, 18, (12, 20))
        rounded(d, [bx, by, bx + bw, by + 98], 0, (255, 255, 255, 205), COLORS["red"], 2)
        d.text((bx + 16, by + 12), price, font=f(42, "bold"), fill=COLORS["red"], spacing=-2)
        desc_font = fit_text(d, desc, min(300, W - bx - 30), 25, "bold", 17)
        d.text((bx + 16, by + 111), desc, font=desc_font, fill=COLORS["red"])

    d.text((298, 733), "200ML | 330ML | 900ML", font=f(28, "bold"), fill=COLORS["red"])
    d.text((352, H - 55), "84 PHAM VIET CHANH - STEERSMAN BREWERY", font=f(22, "bold"), fill=COLORS["ink"])
    img.save(OUT / "04-steersman-refreshing-deals.png")


def bolt_layer(size=180, scale=1.0, angle=0):
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    pts = [
        (0.14, 0.42),
        (0.48, 0.05),
        (0.42, 0.36),
        (0.82, 0.28),
        (0.39, 0.92),
        (0.49, 0.54),
    ]
    pts = [(int(x * size * scale + size * (1 - scale) / 2), int(y * size * scale + size * (1 - scale) / 2)) for x, y in pts]
    d.polygon(pts, fill=(255, 255, 255, 220))
    if angle:
        layer = layer.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
    return layer


def outlined_price_card(d, x, y, w, now, was=None):
    h = 122
    rounded(d, [x, y, x + w, y + h], 0, (255, 255, 255, 232), COLORS["red"], 2)
    d.text((x + 18, y + 14), "NOW", font=f(30, "bold"), fill=COLORS["red"])
    d.text((x + 18, y + 48), now, font=f(58, "bold"), fill=COLORS["red"])
    if was:
        d.text((x + w - 112, y + 55), "WAS", font=f(25, "bold"), fill=COLORS["red"])
        d.text((x + w - 112, y + 87), was, font=f(24, "bold"), fill=COLORS["red"])
        d.line([(x + w - 112, y + 101), (x + w - 24, y + 101)], fill=COLORS["red"], width=3)
    return h


def deals_caption(d, x, y, text, width=330):
    lines = text.split("|")
    yy = y
    for line in lines:
        line = line.strip()
        font = fit_text(d, line, width, 28, "bold", 18)
        d.text((x, yy), line, font=font, fill=COLORS["red"])
        yy += font.size + 4


def yellow_action_block(img, box, burst=True, lightning=True):
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=COLORS["yellow"])
    if burst:
        rayburst(d, (x0 + x1) // 2, (y0 + y1) // 2, min(x1 - x0, y1 - y0) // 2 - 8, COLORS["red"])
    if lightning:
        bolt = bolt_layer(150, 0.9, -16)
        img.alpha_composite(bolt, (x0 + 44, y0 + (y1 - y0) // 2 - 52))
        bolt = bolt_layer(108, 0.78, 22)
        img.alpha_composite(bolt, (x1 - 128, y0 + 28))


def poster_06_reference_refreshing_deals():
    img = canvas(W, H, (245, 241, 234))
    d = ImageDraw.Draw(img)
    texture(img, 9, 60)

    for x in range(-160, W, 260):
        d.line([(x, 0), (x + 520, H)], fill=(226, 219, 205, 42), width=3)
    blocks = [
        (202, 86, 500, 392),
        (-12, 720, 454, 960),
        (724, 706, 1090, 956),
        (-18, 1246, 538, 1530),
        (758, 1212, 1092, 1582),
    ]
    for box in blocks:
        yellow_action_block(img, box)

    l = logo(88)
    img.alpha_composite(l, (W - l.width - 58, 76))
    d.rectangle([W - 320, 168, W - 42, 215], fill=(120, 41, 135, 236))
    d.text((W - 304, 180), "steersman-brewery.com", font=f(22, "bold"), fill=COLORS["foam"])

    center_text(d, (260, 510, W - 260, 558), "STEERSMAN BREWERY", f(26, "serif"), (126, 82, 44))
    center_text(d, (240, 568, W - 240, 642), "REFRESHING", f(57, "bold"), COLORS["red"])
    center_text(d, (238, 642, W - 238, 742), "DEALS", f(96, "bold"), COLORS["red"])
    center_text(d, (278, 752, W - 278, 790), "CRAFT BEER  |  HARD SODA", f(25, "bold"), COLORS["ink"])
    center_text(d, (300, 792, W - 300, 824), "84 PHAM VIET CHANH", f(22, "bold"), COLORS["ink"])

    items = [
        ("mango", 350, 62, 64, -16, 498, 207, 258, "50K", "70K", "MANGO HARD SODA|330ML CAN"),
        ("pink", 320, 804, 626, 12, 686, 828, 306, "75K", "95K", "PINK GUAVA HARD SODA|330ML CAN"),
        ("hoppy", 600, 72, 640, -10, 374, 932, 278, "95K", "120K", "HOPPY MONSTER IPA|330ML BOTTLE"),
        ("tropical", 350, 66, 1165, 9, 44, 1104, 264, "75K", "95K", "TROPICAL PUNCH|330ML CAN"),
        ("space", 560, 776, 1030, 9, 500, 1302, 260, "95K", "120K", "SPACE PIRATE LAGER|330ML BOTTLE"),
    ]

    hands = [
        (312, 166, -10, False),
        (865, 662, 184, True),
        (-10, 904, 8, False),
        (-16, 1348, -2, False),
        (816, 1250, -165, True),
    ]
    for hx, hy, a, flip in hands:
        simple_hand(img, hx, hy, a, flip)

    for name, ht, x, y, ang, bx, by, bw, now, was, desc in items:
        p = product(name, ht, ang)
        paste_shadow(img, p, (x, y), 140, 22, (12, 22))
        outlined_price_card(d, bx, by, bw, now, was)
        caption_y = by + 136
        if name == "tropical":
            deals_caption(d, 310, 1216, desc, 310)
        elif name == "space":
            deals_caption(d, 502, 1440, desc, 260)
        else:
            deals_caption(d, bx + 16, caption_y, desc, bw + 70)

    d.text((386, H - 54), "STEERSMAN BREWERY", font=f(24, "serif"), fill=COLORS["ink"])
    img.save(OUT / "06-steersman-refreshing-deals-reference-style.png")


def poster_05_friday_tap_beat():
    img = canvas(W, H, (239, 234, 218))
    d = ImageDraw.Draw(img)
    texture(img, 9, 50)
    d.rectangle([W // 2, 0, W, H], fill=(55, 34, 24, 255))
    for x in range(W // 2, W, 4):
        alpha = int((x - W // 2) / (W // 2) * 55)
        d.line([(x, 0), (x, H)], fill=(22, 13, 10, alpha))

    d.text((70, 205), "FRIDAY\nTAP\nBEAT", font=f(139, "condensed"), fill=COLORS["red"], spacing=44)
    d.text((84, 1025), "fresh pours\nfrom the helm", font=f(58, "script"), fill=(255, 255, 255), spacing=2)
    d.text((72, 1325), "tap pours from 40k", font=f(49, "bold"), fill=COLORS["ink"])
    d.text((72, 1490), "84 Pham Viet Chanh", font=f(28, "bold"), fill=COLORS["ink"])
    d.text((72, 1530), "Steersman Brewery", font=f(24, "sans"), fill=COLORS["ink"])

    l = logo(88)
    img.alpha_composite(l, (70, 70))
    d.text((170, 96), "STEERSMAN\nBREWERY", font=f(28, "serif"), fill=COLORS["ink"], spacing=0)

    strip_x = W // 2 + 70
    y_positions = [120, 460, 800, 1140]
    names = ["hoppy", "dark", "space", "flying"]
    for i, (y, name) in enumerate(zip(y_positions, names)):
        d.rectangle([strip_x, y, W - 70, y + 252], fill=(127, 86, 52, 210))
        d.rectangle([strip_x + 64, y - 32, strip_x + 230, y + 282], fill=(244, 205, 56, 255))
        p = product(name, 320, [-4, 2, -2, 3][i])
        paste_shadow(img, p, (strip_x + 88, y - 50), 120, 16, (8, 14))
        d.text((W // 2 + 24, y + 60), "EVERY" if i == 0 else "FRIDAY" if i == 1 else "ON TAP" if i == 2 else "CHEERS", font=f(33, "sans"), fill=COLORS["foam"])

    d.text((604, 73), "STEERSMAN FRIDAY", font=f(30, "bold"), fill=COLORS["foam"])
    d.text((876, 73), "20%", font=f(62, "bold"), fill=(150, 73, 49))
    img.save(OUT / "05-steersman-friday-tap-beat.png")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    poster_01_brand_board()
    poster_02_story_collage()
    poster_03_golden_double()
    poster_04_refreshing_deals()
    poster_05_friday_tap_beat()
    poster_06_reference_refreshing_deals()
    print(f"Saved posters to {OUT}")


if __name__ == "__main__":
    main()
