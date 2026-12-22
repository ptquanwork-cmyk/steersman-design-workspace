"""Steersman A4 brochure (June 2026, "BrochureSTCentral") in Traditional Chinese for the Taiwan distributor, no prices.
Edits the live-text Illustrator PDF in place: old text/prices/stamps are redacted, art stays vector.
Client (2026-12-16): Taiwan still ships the OLD packaging, so keep the original design, logo, cans and ABV: only translate and
remove prices. The version with the new logo/labels is build_new_design.py.
Run: py -3.12 build.py -> output/*.pdf + translation check table (.docx) + preview/*.png"""
import io
import re
from pathlib import Path

import fitz
from docx import Document
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from fontTools.ttLib import TTCollection

HERE = Path(__file__).parent
SRC = Path.home() / "Downloads/Brochure Keg Price Central (Compress) 2.6.2026.pdf"
OUT, PRE = HERE / "output", HERE / "preview"
PDF = OUT / "Steersman-Brochure-Taiwan-ZH-TW.pdf"
DARK, WHITE = (.13, .12, .12), (1, 1, 1)

_b = io.BytesIO()
TTCollection(r"C:/Windows/Fonts/msjhbd.ttc").fonts[0].save(_b)  # Microsoft JhengHei Bold: Taiwan glyph forms
FONTBUF = _b.getvalue()
FONT = fitz.Font(fontbuffer=FONTBUF)

LABELS = [("Aroma", "香氣"), ("Appearance", "顏色"), ("Flavor", "風味"), ("Mouthfeel", "口感")]
STORY = [
    ("Steer your own life", "人生，由你掌舵"),
    ("The Story", "品牌故事"),
    ("Our journey began in 2019 with a mother’s gift to our Brewmaster—a painting and a reminder: “Starting a business is like sailing a ship. Remember why you started, and you will always be the captain of your own life.” That spirit of independence is in every drop we brew.",
     "故事始於 2019 年。母親送給我們的釀酒師一幅畫，以及一句叮嚀：「創業就像揚帆出海。記住你為何啟航，你就永遠是自己人生的船長。」這份獨立自主的精神，就在我們釀造的每一滴酒裡。"),
    ("The Craft", "釀造之道"),
    ("What started in a small Binh Tan dorm room is now poured at over 150 bars, restaurants and convenient stores across Vietnam. From premium craft beers to our signature Hard Sodas made with natural local fruits, we brew for everyone—from the connoisseur to the curious beginner.",
     "從胡志明市平新郡的一間小宿舍起步，如今我們的酒已進駐越南各地超過 150 家酒吧、餐廳與便利商店。從優質精釀啤酒，到以在地天然水果製作的招牌氣泡酒，我們為每一個人而釀，無論你是資深酒友，還是好奇的新手。"),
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
         notes=[("Prominent galaxy hop with tropical profile and peach notes", "鮮明的 Galaxy 啤酒花香氣，\n帶有熱帶水果味道"), ("Pale gold", "淺金色"),
                ("Fresh with fruity, medium hop bitterness", "清新果香，酒花苦味適中"),
                ("Smooth, light-bodied lager with medium-high carbonation", "滑順輕盈的拉格，\n氣泡感中高")]),
    dict(src=6, en="Hoppy Monster Session IPA", zh="酒花怪獸 Session IPA", abv="6", ibu=45,
         tag=("Steersman: What’s the secret to brewing a good Session IPA? Monster: You just need to add lots of hops!",
              "舵手：釀出好喝 Session IPA 的祕訣是什麼？\n怪獸：酒花加好加滿就對了！"),
         notes=[("Intense citrusy, floral, and tropical hops", "濃郁的柑橘與熱帶水果的香氣"), ("Light gold with a hint of hazy", "淡金色，略為混濁"),
                ("Strong hop with medium-low malt flavor. Medium bitterness and clean, dry finish", "酒花風味強勁，\n麥芽風味中低；\n苦味適中，尾韻乾爽俐落"),
                ("Medium-light body with extra smooth texture and medium-high carbonation", "酒體適中，口感滑順")]),
    dict(src=10, en="Mango Hard Soda", zh="芒果 氣泡酒", abv="5", can=True,
         tag=("Really fresh mango.", "真正新鮮的芒果。"),
         notes=[("Fresh mango aroma with hint of sour", "新鮮芒果香，帶一絲微酸"), ("White, pale golden color", "芒果金黃"),
                ("Mango with slightly lime sourness", "除了芒果口味外，\n帶有淡淡萊姆酸"),
                ("Juicy, fizzy and medium sweetness aftertaste", "豐富的水果味，\n甜度與酸度適中")]),
    dict(src=12, en="Pink Guava Hard Soda", zh="紅心芭樂 氣泡酒", abv="5", can=True,
         tag=("Really fresh guava.", "真正新鮮的芭樂。"),
         notes=[("Fresh pink guava with bubble gum sweetness", "新鮮紅心芭樂香，\n帶有泡泡糖般的甜香"), ("Glassy flamingo pink", "清透的粉紅色"),
                ("Gentle sweetness of pink guava", "紅心芭樂的甜味"), ("Slightly-bodied and well-carbonated", "酒體輕盈，氣泡充足")]),
    dict(src=14, en="Tropical Punch Hard Soda", zh="熱帶水果 氣泡酒", abv="6.9", can=True,
         tag=("Fresh Tropical Punch.", "新鮮的熱帶水果風味。"),
         notes=[("Fresh lychee aroma, a hint of tropical fruit sweetness.", "新鮮荔枝香氣，\n帶一點熱帶水果的甜味"), ("Light pink", "淡粉色"),
                ("Gentle sweetness of lychee with subtle tartness", "荔枝的甜，\n伴隨著百香果的酸"), ("Refreshing and light-bodied", "整體清爽略甜")]),
    dict(src=16, en="Peach Hard Soda", zh="水蜜桃 氣泡酒", abv="5.5", can=True,
         tag=("Really fresh peach.", "真正新鮮的水蜜桃。"),
         notes=[("Bright and juicy with soft floral notes, refreshing sweetness.", "水蜜桃的香氣帶點花香"),
                ("Clear, glassy peach tone with a soft translucent glow. Tiny bubbles dance lightly, giving it a fresh, lively sparkle", "水蜜桃自帶的淡黃色"),
                ("Gentle sweetness of peach.", "水蜜桃的溫和甜味"), ("Slightly-bodied and well-carbonated.", "酒體輕盈，氣泡充足")]),
]
ORDER = [1] + [n for p in P for n in (p["src"], p["src"] + 1)] + [18, 19]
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


def clean(page, rects):
    miter(page, True)
    for r in rects:
        page.add_redact_annot(fitz.Rect(r), fill=False)
    page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,
                          graphics=fitz.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED, text=fitz.PDF_REDACT_TEXT_REMOVE)
    miter(page, False)


def story(page):
    clean(page, [(100, 284, 500, 323), (214, 328, 382, 370), (116, 503, 279, 545), (60, 388, 538, 486), (60, 562, 412, 696)])
    put(page, 297.5, 314, STORY[0][1], 31, align="c")
    put(page, 297.5, 358, STORY[1][1], 26, WHITE, "c")
    put(page, 197, 533, STORY[3][1], 26, WHITE, "c")
    for text, y, w in ((STORY[2][1], 409, 468), (STORY[4][1], 584, 345)):
        for i, l in enumerate(wrap(text, 15.5, w)):
            put(page, 67, y + i * 23.5, l, 15.5)


def title(page, p):
    ink = p.get("ink", DARK)
    can = p.get("can")
    clean(page, [(200, 572, 385, 668), (50, 715, 548, 812)])
    cx = 297.5 if not can else 288
    put(page, 297.5, 590, p["zh"], 31, ink, "c")
    if can:
        put(page, cx, 628, f"酒精濃度 {p['abv']}%", 23, WHITE, "c")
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
    ink = p.get("ink", DARK)
    y = 92 if not can else 120
    put(page, 41, y, p["zh"], 38, WHITE, stroke=DARK)
    put(page, 42, y + 30, p["en"], 17, ink)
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


def keg(page):
    rows = [(84, y - 10, 580, y + 18) for n, y in KEG_Y.items()]
    clean(page, [(70, 18, 480, 146), (180, 226, 405, 268), (180, 497, 405, 540)] + rows)
    put(page, 297.5, 84, "桶裝系列", 58, (.97, .57, .13), "c", stroke=DARK, sw=.1)
    put(page, 297.5, 111, "免費提供生啤酒機", 17, DARK, "c")
    put(page, 297.5, 136, "20 公升桶裝", 18, (.97, .57, .13), "c", stroke=DARK, sw=.1)
    put(page, 297.5, 260, "精釀啤酒", 32, (.96, .86, .06), "c", stroke=DARK, sw=.14)
    put(page, 297.5, 531, "氣泡酒", 32, (.96, .86, .06), "c", stroke=DARK, sw=.14)
    for p in P:
        y = next(v for k, v in KEG_Y.items() if p["en"].startswith(k))
        put(page, 98, y + 7, p["zh"], 21, WHITE, stroke=DARK, sw=.15)
        put(page, 99, y + 23, p["en"], 11)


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
             ("18", "Free kegerator provided", "免費提供生啤酒機"), ("18", "Craft beer / Hard soda", "精釀啤酒／氣泡酒"), ("19", "Thank you! / Contact", "謝謝您！／聯絡我們")]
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
    check_table()
    print(PDF.stat().st_size / 1048576, "MB")


if __name__ == "__main__":
    main()
