"""Photo layer for the A3 mart posters: tinted AI pool water + flavour glows + AI splash/ice (screen blend)
+ the REAL product files + AI fruit/ingredients -> assets/scene-<poster>.png (2480x3508 = A3 @ 212 dpi).
Type goes on top in poster.html. Run: py -3.12 compose.py [soda|beer]
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).parent
ROOT = HERE.parent
A, AI = HERE / "assets", HERE / "ai"
CANS = ROOT / "../06-Social-Events/Xmas Carousel 25.12/new-cans/graded"        # newest can labels, kit-bright grade
BOTTLES = ROOT / "../06-Social-Events/Xmas Carousel 25.12/new-bottles"         # real bottle photos (Dark Horse, Flying Bees, Hoppy Monster)
KIT = ROOT / "../01-Elements/Package to understand Steerman/Steersman-Marketing-Brand-Kit-2026-10-06/07-Products-Transparent-8"
W, H = 2480, 3508
MM = W / 297  # px per mm

# products left->right in the refs' order; glow = flavour colour of that ref poster
POSTERS = {
    "soda": dict(
        tint=((70, 186, 212), (240, 253, 255)), glow=.30, wet=.15,
        # client 2026-12-12: bigger cans -> 4 can't grow in one A3 row, so the long names (Pink Guava, Tropical
        # Punch) stand in front and Mango / Peach sit 90% behind on the outer sides, max 20% hidden (names clear)
        # (path, glow, cx, base y, height, z) z: 0 = back, drawn first
        place=[(CANS / "mango.png", (255, 214, 70), 336, 2720, 1206, 0),
               (CANS / "pink-guava.png", (247, 150, 170), 877, 2800, 1340, 1),
               (CANS / "tropical-punch.png", (120, 220, 235), 1595, 2800, 1340, 1),
               (CANS / "peach.png", (255, 160, 120), 2144, 2720, 1206, 0)],
        # (piece, cx, bottom y, height, rotate, flip) - drawn in order; tops stay below the can ABV lines (~y2600)
        front=[("soda-11", 690, 2880, 220, 15, 0), ("soda-8", 1330, 2960, 200, 0, 0),
               ("soda-10", 1990, 2965, 260, 20, 0), ("soda-1", 2420, 2965, 260, 4, 1),
               ("soda-0", 120, 2995, 420, -8, 0), ("soda-6", 430, 3045, 430, 8, 0),
               ("soda-3", 900, 3045, 340, -75, 0), ("soda-9", 1150, 3050, 260, -25, 0),
               ("soda-4", 1560, 3048, 340, -10, 0), ("soda-7", 1800, 3050, 230, -12, 0),
               ("soda-5", 2200, 3048, 360, 6, 0)],
        # client 2026-12-12 "hơi trống": fruit, ice and bubbles fly in the water above the cans (soda only,
        # beer stays calm). (piece, cx, cy, height, rotate, flip, blur) - centred; blur = further away
        air=[("soda-9", 1060, 905, 120, 40, 0, 5), ("soda-8", 700, 965, 150, 0, 0, 4),
             ("soda-2", 2050, 1290, 150, -50, 1, 4), ("soda-2", 330, 1060, 210, 35, 0, 0),
             ("soda-9", 165, 1340, 230, -20, 0, 0), ("soda-3", 540, 1290, 210, 22, 0, 0),
             ("soda-11", 905, 1250, 190, -30, 0, 0), ("soda-4", 1240, 1085, 260, 25, 0, 0),
             ("soda-7", 1545, 1300, 170, 15, 0, 0), ("soda-1", 1830, 990, 220, -20, 1, 0),
             ("soda-10", 2330, 1090, 230, 25, 0, 0)],
        # (cx, cy, size, rotate, source box in ai/splash2.png) - screen-blended ice + spray
        ice=[(95, 930, 200, 20, (300, 350, 470, 510)), (1430, 880, 210, -15, (1140, 400, 1330, 560)),
             (2150, 1310, 240, 5, (810, 500, 1040, 690)), (760, 1400, 190, -8, (470, 550, 640, 710))],
        bubbles=(120, 860, 2600),  # count, y range - drawn behind the cans
        rise=1620,                 # extra splash crown behind the cans, sprays up into the fruit (faded out by y~880)
    ),
    "beer": dict(
        tint=((236, 150, 30), (255, 248, 214)), glow=.30, wet=.08,
        base=2800, ph=1900, gap=80,   # client 2026-12-12: bigger bottles (was 1390)
        # one bottle for all 4: each label remapped onto the Dark Horse photo by labels.py (client 2026-12-11)
        products=[(A / "bottle-dark-horse.png", (240, 120, 40)), (A / "bottle-flying-bees.png", (250, 210, 40)),
                  (A / "bottle-hoppy-monster.png", (140, 210, 80)), (A / "bottle-space-pirate.png", (170, 130, 235))],
        front=[("beer-8", 640, 3035, 210, 0, 0), ("beer-5", 1820, 2990, 250, -14, 0),
               ("beer-2", 2380, 3000, 340, 15, 0), ("beer-0", 120, 3010, 360, 8, 1),
               ("beer-7", 380, 3045, 250, 0, 0), ("beer-4", 930, 3045, 320, -4, 0),
               ("beer-1", 1240, 3035, 320, 4, 0), ("beer-3", 1540, 3048, 360, 0, 0),
               ("beer-6", 2110, 3048, 340, 0, 1)],
    ),
}
POSTERS["beer-gold"] = dict(POSTERS["beer"])                          # warm option (refs' palette)
POSTERS["beer"]["tint"] = ((40, 140, 200), (232, 248, 255))            # main: ice blue = "tươi mát"


def arr(im):
    return np.asarray(im, np.float32) / 255


def img(a):
    return Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + .5))


def cover(im, w, h):
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def water(dark, light):
    """gradient-map the pale AI caustics into the poster colour; lighter top for the black headline"""
    L = arr(cover(Image.open(AI / "water.png").convert("L"), W, H))
    lo, hi = np.percentile(L, (2, 99.5))
    L = np.clip((L - lo) / (hi - lo), 0, 1) ** .85
    rgb = np.array(dark) / 255 + (np.array(light) - np.array(dark)) / 255 * L[..., None]
    top = np.clip(1 - np.linspace(0, 1, H) / .42, 0, 1)[:, None, None] ** 1.5 * .38
    bot = np.clip((np.linspace(0, 1, H) - .86) / .14, 0, 1)[:, None, None] * .5   # calm band under the name row
    return rgb * (1 - top - bot) + top + bot


def glow(rgb, cx, cy, rx, ry, col, op=.55):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=255)
    m = arr(m.filter(ImageFilter.GaussianBlur(rx * .45)))[..., None] * op
    return rgb * (1 - m) + np.array(col) / 255 * m


def splash_layer(y_line, k=1.08, flip=False):
    """AI splash on black -> luminance layer; its dense water line (src y~640/864) sits on y_line"""
    s = Image.open(AI / "splash2.png").convert("L")
    if flip:
        s = s.transpose(Image.FLIP_LEFT_RIGHT)
    k = W * k / s.width
    s = s.resize((round(s.width * k), round(s.height * k)), Image.LANCZOS)
    L = np.zeros((H, W), np.float32)
    x0, y0 = (W - s.width) // 2, round(y_line - 640 * k)
    src = arr(s)
    ys, ye = max(0, y0), min(H, y0 + s.height)
    L[ys:ye] = src[ys - y0:ye - y0, -x0:-x0 + W]
    return np.clip((L - .06) / .94, 0, 1) ** .8


def screen(rgb, L, op=1.0):
    L = L[..., None] * op
    edge = np.clip(arr(img(L[..., 0]).filter(ImageFilter.GaussianBlur(5)))[..., None] - L, 0, 1)
    rgb = rgb * (1 - .55 * edge)            # faint darker rim so clear water reads on a light bg
    return 1 - (1 - rgb) * (1 - L * np.array([.97, 1, 1]))


def product(p, h):
    im = Image.open(p).convert("RGBA")
    im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 60 else 0).getbbox())
    return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)


def piece(name, h, rot, flip):
    im = Image.open(A / f"{name}.png").convert("RGBA")
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if rot:
        im = im.rotate(rot, Image.BICUBIC, expand=True)
        im = im.crop(im.getchannel("A").getbbox())
    return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)


def shadow(c, cx, cy, rx, ry, op, blur, col=(10, 40, 50)):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=round(255 * op))
    sh = Image.new("RGBA", (W, H), col + (255,)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(blur)))
    c.alpha_composite(sh)


def soft(im, r):
    """blur an RGBA piece without dark fringes (premultiplied)"""
    a = arr(im)
    pm = np.concatenate([a[..., :3] * a[..., 3:], a[..., 3:]], -1)
    pm = np.stack([arr(img(pm[..., i]).filter(ImageFilter.GaussianBlur(r))) for i in range(4)], -1)
    rgb = pm[..., :3] / np.maximum(pm[..., 3:], 1e-4)
    return Image.fromarray(np.uint8(np.clip(np.concatenate([rgb, pm[..., 3:]], -1), 0, 1) * 255 + .5), "RGBA")


def bubbles(n, y0, y1, seed=7):
    """sparkling-soda bubbles as a luminance layer: thin bright rim + highlight dot"""
    rng = np.random.default_rng(seed)
    m = Image.new("L", (W * 2, H * 2), 0)
    d = ImageDraw.Draw(m)
    for _ in range(n):
        r = rng.uniform(9, 38) * 2
        x, y = rng.uniform(0, W) * 2, rng.uniform(y0, y1) * 2
        v = int(rng.uniform(190, 255))
        d.ellipse((x - r, y - r, x + r, y + r), outline=v, width=max(3, int(r * .14)))
        d.ellipse((x - r * .55, y - r * .6, x - r * .15, y - r * .2), fill=v)
    return arr(m.resize((W, H), Image.LANCZOS))


def ice(cx, cy, size, rot, box):
    s = Image.open(AI / "splash2.png").convert("L").crop(box)
    s = s.rotate(rot, Image.BICUBIC, expand=True)
    k = size / max(s.size)
    s = arr(s.resize((round(s.width * k), round(s.height * k)), Image.LANCZOS))
    yy, xx = np.mgrid[:s.shape[0], :s.shape[1]]
    e = ((xx - s.shape[1] / 2) / (s.shape[1] / 2)) ** 2 + ((yy - s.shape[0] / 2) / (s.shape[0] / 2)) ** 2
    s = np.clip((s - .08) / .92, 0, 1) * np.clip((1 - e) / .35, 0, 1)    # soft oval: no hard crop edge
    L = np.zeros((H, W), np.float32)
    x0, y0 = round(cx - s.shape[1] / 2), round(cy - s.shape[0] / 2)
    xs, ys = max(0, x0), max(0, y0)
    xe, ye = min(W, x0 + s.shape[1]), min(H, y0 + s.shape[0])
    L[ys:ye, xs:xe] = s[ys - y0:ye - y0, xs - x0:xe - x0]
    return L


def build(key):
    P = POSTERS[key]
    if "place" in P:
        items = [(product(p, h), col, cx, base, h, z) for p, col, cx, base, h, z in P["place"]]
    else:  # even row, one size
        base, ph, gap = P["base"], P["ph"], P["gap"]
        ims = [product(p, ph) for p, _ in P["products"]]
        x = (W - sum(im.width for im in ims) - gap * (len(ims) - 1)) / 2
        items = []
        for im, (_, col) in zip(ims, P["products"]):
            items.append((im, col, x + im.width / 2, base, ph, 1)); x += im.width + gap
    base = max(it[3] for it in items)               # water line = front products
    ph = max(it[4] for it in items)

    rgb = water(*P["tint"])
    for im, col, cx, b, h, z in items:
        rgb = glow(rgb, cx, b - h * .5, im.width * .8, h * .5, col, P['glow'])
    sp = splash_layer(base - 20)
    big = splash_layer(base + 60, k=1.45, flip=True)            # taller mirrored crown behind, fills the sides
    rgb = screen(rgb, np.maximum(sp, big), 1.0)                 # splash behind the products
    if "rise" in P:
        up = splash_layer(P["rise"], k=1.25)
        up *= np.clip((np.arange(H) - 880) / 260, 0, 1)[:, None]
        rgb = screen(rgb, up, .95)
    if "bubbles" in P:
        rgb = screen(rgb, bubbles(*P["bubbles"]), 1.0)
    c = img(rgb).convert("RGBA")
    shade_dir = (40, 60, 70) if key == "soda" else (70, 45, 15)
    for name, cx, cy, h, rot, flip, blur in [a for a in P.get("air", []) if a[6]]:   # far pieces behind cans
        im = soft(piece(name, h, rot, flip), blur)
        c.alpha_composite(im, (round(cx - im.width / 2), round(cy - im.height / 2)))

    for im, col, cx, b, h, z in sorted(items, key=lambda it: it[5]):   # back first
        shadow(c, cx, b - 6, im.width * .55, im.width * .09, .45, 18, shade_dir)
        c.alpha_composite(im, (round(cx - im.width / 2), b - im.height))

    if "ice" in P:
        L = np.zeros((H, W), np.float32)
        for cx, cy, size, rot, box in P["ice"]:
            L = np.maximum(L, ice(cx, cy, size, rot, box))
        c = img(screen(arr(c.convert("RGB")), L, 1.0)).convert("RGBA")
    for name, cx, cy, h, rot, flip, blur in [a for a in P.get("air", []) if not a[6]]:  # near pieces, floating
        im = piece(name, h, rot, flip)
        sh = Image.new("RGBA", im.size, shade_dir + (0,))
        sh.putalpha(im.getchannel("A").point(lambda v: v * .3).filter(ImageFilter.GaussianBlur(h * .08)))
        c.alpha_composite(sh, (round(cx - im.width / 2 + h * .08), round(cy - im.height / 2 + h * .16)))
        c.alpha_composite(im, (round(cx - im.width / 2), round(cy - im.height / 2)))

    # splash in front: only the low band (below the can names / bottle labels), fading in
    front = sp.copy()
    fade = np.clip((np.arange(H) - (base - ph * P['wet'])) / (ph * .06), 0, 1)[:, None]
    rgb = screen(arr(c.convert("RGB")), front * fade, 1.0)
    c = img(rgb).convert("RGBA")

    for name, cx, bottom, h, rot, flip in P["front"]:
        im = piece(name, h, rot, flip)
        shadow(c, cx, bottom - 8, im.width * .42, max(10, h * .06), .35, 14, shade_dir)
        c.alpha_composite(im, (round(cx - im.width / 2), bottom - im.height))
    out = A / f"scene-{key}.png"
    c.convert("RGB").save(out)
    # product centres for the HTML name row (mm)
    print(key, "centres mm:", [round(it[2] / MM, 1) for it in items],
          "x-ranges px:", [(round(it[2] - it[0].width / 2), round(it[2] + it[0].width / 2)) for it in items],
          "top mm:", round(min(it[3] - it[4] for it in items) / MM, 1))


if __name__ == "__main__":
    for k in (sys.argv[1:] or POSTERS):
        build(k)
