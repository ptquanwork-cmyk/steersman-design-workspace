"""Steersman A4 brochure (June 2026, "BrochureSTCentral") in Traditional Chinese for the Taiwan distributor, no prices.
Edits the live-text Illustrator PDF in place: old text/prices/stamps are redacted, art stays vector.
The 4 soda cans (old labels) are replaced by the current cans; soda ABV = printed on the current cans.
Run: py -3.12 build.py -> output/*.pdf + translation check table (.docx) + preview/*.png"""
import io
import re
from pathlib import Path

import fitz
from docx import Document
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from fontTools.ttLib import TTCollection
from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = Path(__file__).parent
SRC = Path.home() / "Downloads/Brochure Keg Price Central (Compress) 2.6.2026.pdf"
KIT = HERE.parent / "../01-Elements/Package to understand Steerman"
BADGE = fitz.open(HERE.parent / "../01-Elements/Logo Beacon Badge/Steersman-Logo-Beacon-Badge.pdf")  # new logomark, Anchor/black on Beacon disc
CANS = HERE.parent / "../06-Social-Events/Xmas Carousel 25.12/new-cans/graded"
OUT, PRE = HERE / "output", HERE / "preview-new-design"
PDF = OUT / "Steersman-Brochure-Taiwan-ZH-TW-NEW-DESIGN.pdf"
WHITE_RGB = (255, 255, 255)
DARK, WHITE = (.13, .12, .12), (1, 1, 1)

_b = io.BytesIO()
TTCollection(r"C:/Windows/Fonts/msjhbd.ttc").fonts[0].save(_b)  # Microsoft JhengHei Bold: Taiwan glyph forms
FONTBUF = _b.getvalue()
FONT = fitz.Font(fontbuffer=FONTBUF)

LABELS = [("Aroma", "香氣"), ("Appearance", "酒色"), ("Flavor", "風味"), ("Mouthfeel", "口感")]
STORY = [
    ("Steer your own life", "人生，由你掌舵"),
    ("The Story", "品牌故事"),
    ("Our journey began in 2019 with a mother’s gift to our Brewmaster—a painting and a reminder: “Starting a business is like sailing a ship. Remember why you started, and you will always be the captain of your own life.” That spirit of independence is in every drop we brew.",
     "故事始於 2019 年。母親送給我們的釀酒師一幅畫，以及一句叮嚀：「創業就像揚帆出海。記住你為何啟航，你就永遠是自己人生的船長。」這份獨立自主的精神，就在我們釀造的每一滴酒裡。"),
    ("The Craft", "釀造之道"),
    ("What started in a small Binh Tan dorm room is now poured at over 150 bars, restaurants and convenient stores across Vietnam. From premium craft beers to our signature Hard Sodas made with natural local fruits, we brew for everyone—from the connoisseur to the curious beginner.",
     "從胡志明市平新郡的一間小宿舍起步，如今我們的酒已進駐越南各地超過 150 家酒吧、餐廳與便利商店。從優質精釀啤酒，到以在地天然水果製作的招牌硬蘇打，我們為每一個人而釀，無論你是資深酒友，還是好奇的新手。"),
]
# src = 1-based title page in SRC (spec page follows); order = the 5.8 MB file the client sent
P = [
    dict(src=2, en="Flying Bees Honey Ale", zh="飛行蜜蜂 蜂蜜艾爾", abv="4.9", ibu=13,
         tag=("Bees fly great distances to visit thousands of flowers to produce honey; you just need to open a bottle of Flying Bees.",
              "蜜蜂飛越千里、探訪千萬朵花，只為釀出蜂蜜；\n而你，只需要打開一瓶 Flying Bees。"),
         notes=[("Honey and slightly fruity", "蜂蜜香，帶有淡淡果香"), ("Light gold", "淡金色"),
                ("Gentle malt sweetness up front, then a delicious honey finish.", "入口是溫和的麥芽甜味，\n隨後是迷人的蜂蜜尾韻"),
                ("Low bitterness and high drinkability. Light body and medium carbonation", "苦味低、非常易飲；\n酒體輕盈，氣泡感適中")]),
    dict(src=4, en="Dark Horse Brown Ale", zh="黑馬 棕色艾爾", abv="5.5", ibu=25,
         tag=("Don’t be afraid of the dark. Start with one sip.", "別怕黑，\n先喝一口就好。"),
         notes=[("Caramel malt with fruity hops", "焦糖麥芽香，\n伴隨果香調酒花"), ("Dark brown", "深棕色"),
                ("Delicious toffee coffee balanced with medium-body malt.", "香濃的太妃糖與咖啡風味，\n與中等酒體的麥芽相互平衡"),
                ("Dry finish with medium low bitterness. Medium body and medium carbonation", "尾韻乾爽，苦味中低；\n酒體與氣泡感適中")]),
    dict(src=8, en="Space Pirate Lager", zh="太空海盜 拉格", abv="4.2", ibu=20, ink=WHITE,
         tag=("Light-bodied and refreshing with a Galaxy hoppy finish.", "酒體輕盈、清爽暢快，\n尾韻綻放 Galaxy 酒花香。"),
         notes=[("Prominent galaxy hop with tropical profile and peach notes", "鮮明的 Galaxy 酒花香，\n帶有熱帶水果調性\n與水蜜桃氣息"), ("Pale gold", "淺金色"),
                ("Fresh with fruity, medium hop bitterness", "清新果香，酒花苦味適中"),
                ("Smooth, light-bodied lager with medium-high carbonation", "滑順輕盈的拉格，\n氣泡感中高")]),
    dict(src=6, en="Hoppy Monster Session IPA", zh="酒花怪獸 Session IPA", abv="6", ibu=45,
         tag=("Steersman: What’s the secret to brewing a good Session IPA? Monster: You just need to add lots of hops!",
              "舵手：釀出好喝 Session IPA 的祕訣是什麼？\n怪獸：酒花加好加滿就對了！"),
         notes=[("Intense citrusy, floral, and tropical hops", "濃郁的柑橘、花香\n與熱帶水果調酒花香"), ("Light gold with a hint of hazy", "淡金色，略帶朦朧"),
                ("Strong hop with medium-low malt flavor. Medium bitterness and clean, dry finish", "酒花風味強勁，\n麥芽風味中低；\n苦味適中，尾韻乾爽俐落"),
                ("Medium-light body with extra smooth texture and medium-high carbonation", "酒體中等偏輕，\n口感格外滑順，\n氣泡感中高")]),
    dict(src=10, en="Mango Hard Soda", zh="芒果 硬蘇打", abv="4.9", can="mango",
         tag=("Really fresh mango.", "真正新鮮的芒果。"),
         notes=[("Fresh mango aroma with hint of sour", "新鮮芒果香，帶一絲微酸"), ("White, pale golden color", "清透的淡金色"),
                ("Mango with slightly lime sourness", "芒果滋味，帶有淡淡的萊姆酸"),
                ("Juicy, fizzy and medium sweetness aftertaste", "多汁爽口、氣泡活潑，\n餘味甜度適中")]),
    dict(src=12, en="Pink Guava Hard Soda", zh="紅心芭樂 硬蘇打", abv="4.9", can="pink-guava",
         tag=("Really fresh guava.", "真正新鮮的芭樂。"),
         notes=[("Fresh pink guava with bubble gum sweetness", "新鮮紅心芭樂香，\n帶有泡泡糖般的甜香"), ("Glassy flamingo pink", "清透的紅鶴粉色"),
                ("Gentle sweetness of pink guava", "紅心芭樂的溫和甜味"), ("Slightly-bodied and well-carbonated", "酒體輕盈，氣泡充足")]),
    dict(src=14, en="Tropical Punch Hard Soda", zh="熱帶水果 硬蘇打", abv="6.5", can="tropical-punch",
         tag=("Fresh Tropical Punch.", "新鮮的熱帶水果風味。"),
         notes=[("Fresh lychee aroma, a hint of tropical fruit sweetness.", "新鮮荔枝香，\n帶一絲熱帶水果的甜美"), ("Light pink", "淡粉紅色"),
                ("Gentle sweetness of lychee with subtle tartness", "荔枝的溫和甜味，\n伴隨細緻微酸"), ("Refreshing and light-bodied", "清爽暢快，酒體輕盈")]),
    dict(src=16, en="Peach Hard Soda", zh="水蜜桃 硬蘇打", abv="5.0", can="peach",
         tag=("Really fresh peach.", "真正新鮮的水蜜桃。"),
         notes=[("Bright and juicy with soft floral notes, refreshing sweetness.", "明亮多汁的桃香，\n帶有柔和花香與清爽甜感"),
                ("Clear, glassy peach tone with a soft translucent glow. Tiny bubbles dance lightly, giving it a fresh, lively sparkle", "清透的蜜桃色，光澤柔和；\n細緻氣泡輕盈躍動，\n閃耀清新活力"),
                ("Gentle sweetness of peach.", "水蜜桃的溫和甜味"), ("Slightly-bodied and well-carbonated.", "酒體輕盈，氣泡充足")]),
]
ORDER = [1] + [n for p in P for n in (p["src"], p["src"] + 1)] + [18, 19]
# keg page characters: official stickers for the beers, characters of the current can labels for the sodas
STICKER = {"Flying Bees": "Misc. Icon Pack/Icon - Steersman Honey Comb.jpg", "Dark Horse": "Misc. Icon Pack/Icon - Steersman Dark Horse.jpg",
           "Hoppy Monster": "Misc. Icon Pack/Icon - Steersman Hoppy.jpg", "Space Pirate": "../../03-Menus/AJO Table Stand/assets/char-pirate.png",
           "Peach": 0, "Tropical Punch": 1, "Mango": 2, "Pink Guava": 3}  # number = page of the vector label PDF
BOTTLE_LOGO = {"Flying": (238.3, 238, 29.5), "Dark": (247.1, 238.6, 29.5), "Space": (243.4, 229.4, 35), "Hoppy": (257.3, 237.5, 29.5)}
KEG_Y = {"Flying Bees": 290, "Dark Horse": 348, "Hoppy Monster": 406, "Space Pirate": 464, "Mango": 568, "Pink Guava": 628, "Tropical Punch": 684, "Peach": 741}
NO_START = "，。、；：！？」）%"


def wrap(text, size, width):
    """Greedy CJK wrap; Latin words stay whole, closing punctuation never starts a line; then balanced."""
    def run(w):
        lines = []
        for para in text.split("\n"):
            cur = ""
            for t in re.findall(r"[A-Za-z0-9.]+ ?|.", para):
                if cur and FONT.text_length((cur + t).rstrip(), size) > w and t not in NO_START:
                    if cur[-1] in "「（":
                        t, cur = cur[-1] + t, cur[:-1]
                    lines.append(cur.strip())
                    cur = t
                else:
                    cur += t
            lines.append(cur.strip())
        return lines
    n, w = len(run(width)), width
    while w > width * .5 and len(run(w - 4)) == n:
        w -= 4
    return run(w)


def put(page, x, y, text, size, color=DARK, align="l", stroke=None, sw=.16):
    """One line, baseline y; optional outline drawn under the fill (like the original price lettering)."""
    w = FONT.text_length(text, size)
    x -= {"l": 0, "c": w / 2, "r": w}[align]
    assert 10 < x and x + w < 585, (page.number, text, x, x + w)
    page.insert_font(fontname="TW", fontbuffer=FONTBUF)
    if stroke:
        page.insert_text((x, y), text, fontsize=size, fontname="TW", color=stroke, fill=stroke, render_mode=2, border_width=sw, miter_limit=1)
    page.insert_text((x, y), text, fontsize=size, fontname="TW", color=color)
    return x, w


def miter(page, off):
    """MuPDF inflates a stroke's bbox by its miter limit (PDF default 10 on the title and keg pages), so outlined price
    glyphs escape REMOVE_IF_COVERED. Set it to ~1 before redacting, back to 10 afterwards."""
    doc = page.parent
    page.clean_contents()
    x = page.get_contents()[0]
    c = doc.xref_stream(x)
    c = b"1.009 M\n" + c if off else c.replace(b"1.009 M", b"10 M")
    doc.update_stream(x, c)


def clean(page, rects, images=False):
    miter(page, True)
    for r in rects:
        page.add_redact_annot(fitz.Rect(r), fill=False)
    page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_REMOVE if images else fitz.PDF_REDACT_IMAGE_NONE,
                          graphics=fitz.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED, text=fitz.PDF_REDACT_TEXT_REMOVE)
    miter(page, False)


def bottle(key):
    """Bottle photo with the new label. Dark Horse = web brochure master (new logo, 5.5% label), its money recoloured green."""
    if key != "dark-horse":
        return Image.open(HERE.parent / f"Price List 2027/assets/{key}.png").convert("RGBA")
    im = Image.open(HERE.parent / "New Brochures/steersman-brochure/assets/products/masters/dark-horse.png").convert("RGBA")
    im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 60 else 0).getbbox())
    px = im.load()
    for y in range(1728, 1832):
        for x in range(20, 106):
            c = px[x, y][:3]
            lum = sum(c) / 3
            if max(c) - min(c) < 55 and 45 < lum < 165:  # grey bank notes; outlines are darker, highlights lighter
                g = min(1, lum / 105)
                px[x, y] = (int(20 * g), int(158 * g), int(84 * g), px[x, y][3])
    return im


# bottle photo on the spec page: file, then centre x, y and diameter of the label logo in photo pixels (None = already new)
BOTTLE = {"Flying": ("flying-bees", (206.2, 792.6, 142)), "Dark": ("dark-horse", None),
          "Space": ("space-pirate", (193.5, 747.5, 143)), "Hoppy": ("hoppy-monster", (196.9, 746.6, 149))}


def put_bottle(page, key):
    name, logo = BOTTLE[key]
    im = bottle(name)
    k = 604 / im.height
    x, y, w = 483 - im.width * k / 2, 144, im.width * k
    put_image(page, im, (x, y, x + w, y + 604))
    if logo:
        new_logo(page, x + logo[0] * k, y + logo[1] * k, logo[2] * k)


def put_can(page, key, box, outline=0):
    """Current can (JPEG + grey mask, small file) with its bottom/right/centre on box = (cx, bottom, height)."""
    im = Image.open(CANS / f"{key}.png").convert("RGBA")
    if outline:  # dark cartoon outline for the illustrated title pages
        pad = outline + 4
        c = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
        c.paste(im, (pad, pad))
        a = c.getchannel("A").point(lambda v: 255 if v > 128 else 0)
        for _ in range(outline // 4):
            a = a.filter(ImageFilter.MaxFilter(9))
        im = Image.new("RGBA", c.size, (33, 31, 31, 255))
        im.alpha_composite(c)
        im.putalpha(a.filter(ImageFilter.GaussianBlur(1.5)))
    jpg, mask = io.BytesIO(), io.BytesIO()
    im.convert("RGB").save(jpg, "JPEG", quality=90, subsampling=0, optimize=True)
    im.getchannel("A").save(mask, "PNG")
    cx, bottom, h = box
    w = h * im.width / im.height
    page.insert_image(fitz.Rect(cx - w / 2, bottom - h, cx + w / 2, bottom), stream=jpg.getvalue(), mask=mask.getvalue())


def character(key):
    """Die-cut sticker (RGBA): background flood-filled away, white edge."""
    src = STICKER[key]
    if isinstance(src, str):
        im = Image.open(KIT / src)
        if im.mode != "RGBA":  # yellow card, the sticker already has its white edge
            im = im.convert("RGB").resize((1000, 1000), Image.LANCZOS)
            m = im.copy()
            ImageDraw.floodfill(m, (2, 2), (255, 0, 255), thresh=90)
            a = ImageChops.difference(m, Image.new("RGB", im.size, (255, 0, 255))).convert("L").point(lambda v: 255 if v else 0)
            im.putalpha(a.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1)))
    else:
        page = fitz.open(KIT / "Hard Soda_Sticker Label (1).pdf")[src]
        clip = fitz.Rect(200, 54, 388, 182)
        z = 6
        px = page.get_pixmap(matrix=fitz.Matrix(z, z), clip=clip)
        art = Image.frombytes("RGB", (px.width, px.height), px.samples)
        bg = art.getpixel((3, 3))
        cx, cy, rr = (353.2 - clip.x0) * z, (70.8 - clip.y0) * z, 17 * z  # "Real Fruit Juice" seal is not part of the character
        ImageDraw.Draw(art).ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=bg)
        pad = 30
        im = Image.new("RGB", (art.width + 2 * pad, art.height + 2 * pad), bg)
        im.paste(art, (pad, pad))
        m = im.copy()
        ImageDraw.floodfill(m, (1, 1), (255, 0, 255) if src != 3 else (0, 255, 0), thresh=24)
        key_c = (255, 0, 255) if src != 3 else (0, 255, 0)
        a = ImageChops.difference(m, Image.new("RGB", im.size, key_c)).convert("L").point(lambda v: 255 if v else 0)
        a = a.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.MinFilter(15))  # keep thin shading lines that touch the outside
        edge = a
        for _ in range(3):
            edge = edge.filter(ImageFilter.MaxFilter(9))
        edge = edge.filter(ImageFilter.GaussianBlur(4)).point(lambda v: max(0, min(255, (v - 110) * 8)))
        out = Image.new("RGB", im.size, WHITE_RGB)
        out.paste(im, (0, 0), a.filter(ImageFilter.GaussianBlur(.8)))
        out.putalpha(edge)
        im = out
    return im.crop(im.getchannel("A").point(lambda v: 255 if v > 60 else 0).getbbox())


def put_image(page, im, rect):
    """RGBA -> JPEG + grey mask, fitted and centred in rect."""
    flat = Image.new("RGB", im.size, WHITE_RGB)
    flat.paste(im, (0, 0), im.getchannel("A").point(lambda v: 255 if v else 0))
    jpg, mask = io.BytesIO(), io.BytesIO()
    flat.save(jpg, "JPEG", quality=92, subsampling=0, optimize=True)
    im.getchannel("A").save(mask, "PNG")
    page.insert_image(fitz.Rect(rect), stream=jpg.getvalue(), mask=mask.getvalue(), keep_proportion=True)


def new_logo(page, cx, cy, d):
    page.show_pdf_page(fitz.Rect(cx - d / 2, cy - d / 2, cx + d / 2, cy + d / 2), BADGE, 0)


def story(page):
    clean(page, [(100, 284, 500, 323), (214, 328, 382, 370), (116, 503, 279, 545), (60, 388, 538, 486), (60, 562, 412, 696)])
    clean(page, [(183, 41, 412.5, 271), (437, 550, 453.5, 566.5)])
    new_logo(page, 297.6, 156.1, 226)
    new_logo(page, 445.2, 558.2, 14)  # label of the bottle the sailor holds
    put(page, 297.5, 314, STORY[0][1], 31, align="c")
    put(page, 297.5, 358, STORY[1][1], 26, WHITE, "c")
    put(page, 197, 533, STORY[3][1], 26, WHITE, "c")
    for text, y, w in ((STORY[2][1], 409, 468), (STORY[4][1], 584, 345)):
        for i, l in enumerate(wrap(text, 15.5, w)):
            put(page, 67, y + i * 23.5, l, 15.5)


def title(page, p):
    ink = p.get("ink", DARK)
    can = p.get("can")
    clean(page, [(200, 572, 385, 668), (50, 715, 548, 812), (457, 32, 561, 136)])
    new_logo(page, 509.3, 84, 98)
    if p["en"].split()[0] in BOTTLE_LOGO:  # old logo on the drawn label: the opaque new disc covers it
        new_logo(page, *BOTTLE_LOGO[p["en"].split()[0]])
    if can:
        clean(page, [(160, 122, 336, 430)], images=True)
        put_can(page, can, (252, 436, 318), 24)
    cx = 297.5 if not can else 288
    put(page, 297.5, 590, p["zh"], 31, ink, "c")
    if can:
        put(page, cx, 628, f"酒精濃度 {p['abv']}%", 23, ink, "c")
    else:
        put(page, cx, 624, f"苦度 {p['ibu']} IBU", 21, ink, "c")
        put(page, cx, 653, f"酒精濃度 {p['abv']}%", 21, ink, "c")
    size, lh = (28, 40) if can else (20, 33)
    ls = wrap(p["tag"][1], size, 500)
    for i, l in enumerate(ls):
        put(page, 297.5, 766 + size * .36 + (i - (len(ls) - 1) / 2) * lh, l, size, WHITE, "c")


def spec(page, p):
    can = p.get("can")
    top, bot = (239, 762) if can else (194, 717)
    clean(page, [(30, 30, 592, 180 if not can else 200), (30, top + 4, 594, bot - 4)])
    clean(page, [(375, top + 4, 594, bot - 4)], images=True)
    ink = p.get("ink", DARK)
    y = 92 if not can else 120
    put(page, 41, y, p["zh"], 38, WHITE, stroke=DARK)
    put(page, 42, y + 30, p["en"], 17, ink)
    facts = f"酒精濃度 {p['abv']}%" + (f"  ｜  苦度 {p['ibu']} IBU" if p.get("ibu") else "") + "  ｜  330 毫升"
    put(page, 42, y + 56, facts, 16, ink)
    xs, w = 114, 244
    blocks = [wrap(zh, 18, w) for _, zh in p["notes"]]
    free = (bot - top) - sum(len(b) * 28 for b in blocks)
    gap = free / 5
    yy = top + gap
    for (_, lab), b in zip(LABELS, blocks):
        put(page, 41, yy + 18, lab, 20)
        for i, l in enumerate(b):
            put(page, xs, yy + 18 + i * 28, l, 18)
        yy += len(b) * 28 + gap
    if can:
        sh = page.new_shape()  # flat floor shadow, no blur (soft masks break on phones)
        sh.draw_oval(fitz.Rect(381, bot - 34, 564, bot - 14))
        sh.finish(fill=(.82, .82, .82), color=None)
        sh.commit()
        put_can(page, can, (472.5, bot - 24, 372))
    else:
        put_bottle(page, p["en"].split()[0])


def keg(page):
    rows = [(84, y - 10, 580, y + 18) for n, y in KEG_Y.items()]
    clean(page, [(70, 18, 480, 146), (180, 226, 405, 268), (180, 497, 405, 540)] + rows)
    clean(page, [(25, 271, 97, 492), (25, 545, 97, 775)], images=True)
    put(page, 297.5, 84, "桶裝系列", 58, (.97, .57, .13), "c", stroke=DARK, sw=.1)
    put(page, 297.5, 126, "20 公升桶裝", 22, DARK, "c")
    put(page, 297.5, 260, "精釀啤酒", 32, (.96, .86, .06), "c", stroke=DARK, sw=.14)
    put(page, 297.5, 531, "硬蘇打", 32, (.96, .86, .06), "c", stroke=DARK, sw=.14)
    for p in P:
        y = next(v for k, v in KEG_Y.items() if p["en"].startswith(k))
        put_image(page, character(next(k for k in KEG_Y if p["en"].startswith(k))), (32, y - 20, 91, y + 28))
        put(page, 98, y + 7, p["zh"], 21, WHITE, stroke=DARK, sw=.15)
        put(page, 99, y + 23, p["en"], 11)
        put(page, 553, y + 11, f"{p['abv']}% ABV", 18, WHITE, "r", stroke=DARK, sw=.15)


def thanks(page):
    clean(page, [(150, 170, 440, 245), (160, 360, 430, 625)])
    put(page, 297.5, 226, "謝謝您！", 50, WHITE, "c")
    put(page, 297.5, 372, "聯絡我們", 22, WHITE, "c")
    for i, (n, tel, mail) in enumerate([("Wayne Su", "+84 903 409 590", "wayne.su"), ("Ben Nguyen", "+84 989 840 071", "ben"),
                                        ("Ma Phuc", "+84 348 952 025", "phuc"), ("Manuel Alvarado", "+84 357 490 265", "manny")]):
        put(page, 297.5, 419 + i * 58, f"{n}：{tel}", 16, WHITE, "c")
        put(page, 297.5, 440 + i * 58, f"{mail}@steersman-brewery.com", 15, WHITE, "c")


def check_table():
    d = Document()
    s = d.sections[0]
    s.page_width, s.page_height = Cm(29.7), Cm(21)
    s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Cm(1.5)
    st = d.styles["Normal"]
    st.font.name, st.font.size = "Microsoft JhengHei", Pt(10)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft JhengHei")
    d.add_heading("Steersman brochure – translation check (English → 繁體中文)", 1)
    t = d.add_table(1, 4, style="Table Grid")
    rows = [("1", en, zh) for en, zh in STORY]
    for i, p in enumerate(P):
        a = 2 + 2 * i
        rows += [(str(a), p["en"], p["zh"]), (str(a), *p["tag"])]
        rows += [(str(a + 1), f"{l[0]}: {en}", f"{l[1]}：{zh}") for l, (en, zh) in zip(LABELS, p["notes"])]
    rows += [("2–17", "ABV / IBU (bitterness) / 330 ml", "酒精濃度／苦度 IBU／330 毫升"), ("18", "Keg range / 20 liters keg", "桶裝系列／20 公升桶裝"),
             ("18", "Craft beer / Hard soda", "精釀啤酒／硬蘇打"), ("19", "Thank you! / Contact", "謝謝您！／聯絡我們")]
    for c, v in zip(t.rows[0].cells, ("Page", "English", "繁體中文", "Correction / 修正")):
        c.text = ""; c.paragraphs[0].add_run(v).bold = True
    for r in rows:
        for c, v in zip(t.add_row().cells, r):
            c.text = v.replace("\n", "")
    t.autofit = False
    for r in t.rows:
        for c, w in zip(r.cells, (1.5, 10.2, 9, 6)):
            c.width = Cm(w)
    d.save(OUT / "Steersman-Taiwan-Translation-Check.docx")


def main():
    OUT.mkdir(exist_ok=True); PRE.mkdir(exist_ok=True)
    doc = fitz.open(SRC)
    story(doc[0])
    for p in P:
        title(doc[p["src"] - 1], p)
        spec(doc[p["src"]], p)
    keg(doc[17]); thanks(doc[18])
    doc.select([n - 1 for n in ORDER])
    doc.set_metadata({"title": "STEERSMAN BREWERY 產品手冊", "author": "Steersman Brewery"})
    doc.subset_fonts()
    doc.save(PDF, garbage=4, deflate=True, clean=True)
    out = fitz.open(PDF)
    assert len(out) == 19
    for i, pg in enumerate(out):
        t = pg.get_text()
        assert not re.search(r"vnd|VAT|price|\d,\d{3}|per\s+(can|bottle)|FREE|[ăâđêôơưạảấầẩậắằẵặẹẻẽếềểễệịỉọỏốồổỗộớờởợụủứừửữựỳỵỷỹ]", t, re.I), (i + 1, t)
        assert pg.rect.width == doc[i].rect.width
        pg.get_pixmap(dpi=110).save(PRE / f"p{i + 1:02}.png")
    print(PDF.stat().st_size / 1048576, "MB")


if __name__ == "__main__":
    main()
