"""Hard Soda Menu A4: the client's Canva PDF with the new-label cans, EN + VI.   py -3.12 build.py
Edits the PDF in place (background, logo and arched title stay Canva's own)."""
import io
from pathlib import Path
import fitz
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt

HERE = Path(__file__).parent
ROOT = HERE.parent.parent
CANS = ROOT / "06-Social-Events/Xmas Carousel 25.12/new-cans/graded"
KIT = ROOT / "01-Elements/Package to understand Steerman"
font = lambda p: fitz.Font(fontfile=str(p))
BRONCO = font(KIT / "Bronco.ttf")
BOLD = font(ROOT / "02-Posters/Dis poster/output/craft-beer-menu/assets/PTSerif-Google-Bold.ttf")
BODY = font(ROOT / "02-Posters/Dis poster/output/craft-beer-menu/assets/NotoSerif-Regular.ttf")  # PT Serif has no Vietnamese
SANS = font(KIT / "Steersman-Marketing-Brand-Kit-2026-10-06/09-Fonts-and-Logos/Fonts/Core/BricolageGrotesque-SemiBold.ttf")
DARK, GREY, LIGHT = (.141, .153, .176), (.212, .224, .243), (.38, .4, .42)

CAN_H = 174  # pt; the old cans were 170
# can centre x, can bottom y | text x, ABV baseline | "330 ml" x, baseline | first body baseline
# ABV = what the new can prints. VI copy = the A5 EN/VI menu already delivered (Dis poster/output/final).
ITEMS = {
    "pink-guava": dict(can=(144.7, 298.3), abv=("4.9", 290.97, 201.04), ml=(289.45, 274.31), body=(291.5, 226.8), vi=[
        "Hương ổi hồng tươi mát hòa cùng vị ngọt", "tựa kẹo cao su. Vị ổi dịu nhẹ, kết cấu", "thanh thoát và độ sủi sống động."]),
    "peach": dict(can=(445.8, 474.5), abv=("5.0", 42.37, 378.32), ml=(38.56, 454.83), body=(42.4, 404), vi=[
        "Hương đào và cam chanh hòa quyện cùng", "vị ngọt đào nhẹ nhàng. Thanh nhẹ và có", "độ sủi hài hòa."]),
    "tropical-punch": dict(can=(136.7, 656.1), abv=("6.5", 291.54, 560.08), ml=(288.87, 637.05), body=(291.5, 585.4), vi=[
        "Hương vải tươi hòa cùng vị ngọt của trái", "cây nhiệt đới. Ngọt dịu, chua nhẹ, thanh", "mát và dễ uống."]),
    "mango": dict(can=(445.5, 829.4), abv=("4.9", 42.37, 734.91), ml=(38.85, 810.47), body=(42.4, 762.5), vi=[
        "Hương xoài chín tươi mát điểm chút vị chua", "của chanh xanh. Mọng vị, sủi nhẹ và để lại", "hậu vị ngọt vừa phải."]),
}
TAGLINE_VI = "CÙNG CON TÀU. THÊM HƯƠNG VỊ."


def can(name):
    """Graded can for a pale page: neutral metal (the grade tints it) and a shaded rim so it does not melt into the white."""
    im = Image.open(CANS / f"{name}.png").convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    a = np.asarray(im.resize((round(1000 * im.width / im.height), 1000), Image.LANCZOS)).astype(float)  # ~410 dpi
    rgb = a[..., :3]
    sat = 1 - rgb.min(-1) / np.maximum(rgb.max(-1), 1)
    y = np.arange(1000)[:, None]
    metal = (sat < .22) & ((y < 245) | (y > 900))  # the label sits between; its lettering is left alone
    rgb[metal] = rgb[metal].mean(-1, keepdims=True)
    d = distance_transform_edt(np.pad(a[..., 3] > 128, 1))[1:-1, 1:-1]
    rgb *= (1 - .5 * np.exp(-d / 16))[..., None]
    return Image.fromarray(a.clip(0, 255).astype("uint8"))


def put(page, x, y, text, f, size, color, track=0.0, centre=False):
    if centre:
        x -= (f.text_length(text, size) + track * (len(text) - 1)) / 2
    tw = fitz.TextWriter(page.rect, color=color)
    if track:
        for ch in text:
            g = f if f.has_glyph(ord(ch)) else SANS  # Bronco has no "|"
            tw.append((x, y), ch, g, size)
            x += g.text_length(ch, size) + track
    else:
        x = tw.append((x, y), text, f, size)[1][0]
    tw.write_text(page)
    return x


def build(lang):
    doc = fitz.open(HERE / "source/Hard Soda Menu.pdf")
    page = doc[0]
    drop = []  # thin strips through the x-height, so neighbouring lines are not caught
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            t = "".join(s["text"] for s in l["spans"])
            serif = l["spans"][0]["font"].startswith("PTSerif")
            if "IBU" in t or (lang == "VI" and (serif or t.startswith("S A M E"))):
                x0, _, x1, _ = l["bbox"]
                y = l["spans"][0]["origin"][1]
                drop.append(t)
                page.add_redact_annot((x0, y - 3.5, x1, y - 1.5), fill=False)
    assert len(drop) == (4 if lang == "EN" else 4 + 4 + 10 + 1), drop
    page.apply_redactions(images=0, graphics=0)

    for x in {i[0] for i in page.get_images() if i[2] == 1254}:  # the old can sheet, placed five times
        page.delete_image(x)
    for name, it in ITEMS.items():
        im = can(name)
        w = CAN_H * im.width / im.height
        buf = io.BytesIO(); im.save(buf, "PNG")
        cx, by = it["can"]
        page.insert_image((cx - w / 2, by - CAN_H, cx + w / 2, by), stream=buf.getvalue())
        abv, x, y = it["abv"]
        put(page, x, y, f"{abv}% ABV | 0 IBU", BRONCO, 10, DARK, .62)
        if lang == "VI":
            x, y = it["body"]
            for i, line in enumerate(it["vi"]):
                assert put(page, x, y + i * 14, line, BODY, 11, GREY) < x + 250, line
            put(page, *it["ml"], "Lon 330 ml", BOLD, 10.5, GREY, .3)
    if lang == "VI":
        put(page, 294.4, 832.8, TAGLINE_VI, SANS, 6, LIGHT, .9, centre=True)

    mb = page.mediabox  # Canva exports 595.5 x 842.25; the print shop wants exactly 210 x 297 mm
    W, H = 210 * 72 / 25.4, 297 * 72 / 25.4
    x, y = mb.x0 + (mb.width - W) / 2, mb.y0 + (mb.height - H) / 2
    page.set_mediabox(fitz.Rect(x, y, x + W, y + H))
    doc.set_metadata({"title": f"Steersman Hard Soda Menu {lang}", "author": "Steersman Brewery"})
    out = HERE / f"output/Steersman-Hard-Soda-Menu-A4-210x297mm-{lang}.pdf"
    doc.save(out, garbage=4, deflate=True)

    page = fitz.open(out)[0]
    assert abs(page.rect.width - W) < .01 and abs(page.rect.height - H) < .01
    text = page.get_text().replace(" ", "")
    assert all(f"{it['abv'][0]}%ABV" in text for it in ITEMS.values()) and "6.9%" not in text and "5.5%" not in text
    page.get_pixmap(dpi=200).save(out.with_suffix(".png"))
    print(out.name, out.stat().st_size // 1024, "KB")


for lang in ("EN", "VI"):
    build(lang)
