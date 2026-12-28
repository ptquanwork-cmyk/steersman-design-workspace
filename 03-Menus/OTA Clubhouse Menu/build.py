"""OTA Clubhouse x Steersman hard soda menu, A5 VI + EN.   py -3.12 build.py
Type = ../Hard Soda Menu (Canva page) recoloured in place; the scene behind it is rebuilt at 600 dpi on OTA black,
because the Canva background is a 185 dpi picture with a smudge where its old cans were painted out."""
import io, re
from pathlib import Path
import fitz
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from scipy import ndimage

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
CANS = ROOT / "06-Social-Events/Xmas Carousel 25.12/new-cans/graded"
MA, MART = ROOT / "03-Menus/Ma Beer Menu/assets", ROOT / "02-Posters/Mart Combo Posters"
RET, ICE = ROOT / "06-Social-Events/Retail Partners/assets", ROOT / "02-Posters/Mayflower Hard Soda/assets/ai/ice-src.png"
FONT = str(ROOT / "02-Posters/Dis poster/output/craft-beer-menu/assets/PTSerif-Google-Bold.ttf")
BLACK, ORANGE = (17, 17, 17), (242, 170, 79)  # sampled from the OTA mark
rgb = lambda c: tuple(v / 255 for v in c)
WHITE, BODY = (1, 1, 1), (.86, .85, .83)
PRICE = {274: "90,000đ", 455: "90,000đ", 637: "95,000đ", 810: "90,000đ"}  # by row baseline; 637 = Tropical Punch

MM, DPI, FIT = 72 / 25.4, 600, .69  # the A4 page at 69% keeps everything 5 mm inside the A5 trim
OX, OY = (148 - 210 * FIT) / 2 * MM, 1.8 * MM
K = DPI / 72
px = lambda x, y: (round((OX + x * FIT) * K), round((OY + y * FIT) * K))  # A4 pt -> scene px
S = FIT * K

# can centre x, bottom y | then (file, dx from can centre, bottom dy, width pt, rotation, mirrored), back to front
G, P, M, R = MA / "el-guava-", MA / "el-peach-", MART / "assets/soda-", RET / "fr-"
f = lambda base, n: Path(f"{base}{n}.png")
SCENE = {
    "pink-guava": dict(at=(144.7, 298.3), splash=0, back=[
        (f(G, 1), 96, -62, 62, 62, False), (f(G, 4), 106, -34, 42, -22, False), (f(G, 0), -72, -14, 92, 0, True), (f(G, 2), 80, -8, 78, -14, False)],
        front=[(f(G, 6), -78, 0, 70, 6, False)], ice=[(3, 47, 2, 27), (0, -38, 3, 25)]),
    "peach": dict(at=(445.8, 474.5), splash=1, back=[
        (f(G, 1), 92, -66, 52, 70, False), ("orange", 80, -26, 74, 0, False), (f(P, 0), -74, -16, 96, 0, False)],
        front=[(f(P, 5), -84, 1, 66, 8, False), (f(P, 1), 82, 0, 66, 0, True)], ice=[(3, 45, 2, 26), (0, -43, 2, 27)]),
    "tropical-punch": dict(at=(136.7, 656.1), splash=2, back=[
        (f(G, 4), -84, -56, 40, 10, True), (f(G, 1), 92, -58, 58, 66, False), (f(M, 7), -62, -36, 46, -8, False), (f(M, 7), -90, -12, 48, 14, True), (f(R, 2), 84, -8, 84, 6, False)],
        front=[(f(M, 8), -64, 0, 42, 0, False)], ice=[(4, 48, 3, 30), (1, -36, 3, 22)]),
    "mango": dict(at=(445.5, 829.4), splash=3, lift=-5, back=[
        (f(G, 1), 104, -84, 56, 6, True), (f(R, 0), 78, -14, 66, -10, True), (f(M, 6), -78, -8, 98, 0, False)],
        front=[(MART / "assets/beer-5.png", 88, 0, 62, 4, False)], ice=[(4, 46, 2, 27), (0, -42, -3, 24)]),
}
SPLASH = [(0, False), (0, True), (180, False), (180, True)]  # crop start, mirrored: a different piece of water per can
CUBE = [(48, 318, 296, 566), (326, 332, 522, 520), (486, 346, 752, 614), (768, 332, 998, 542), (1012, 388, 1288, 624), (1268, 334, 1490, 532)]


def crisp(im, w, amount=90):
    """Resize a cut-out and sharpen it. The rim (1-2 px of the old pink/green backdrop) takes the colour just inside it."""
    a = np.asarray(im)
    core = ndimage.binary_erosion(ndimage.binary_fill_holes(a[..., 3] > 128), iterations=2)
    near = ndimage.distance_transform_edt(~core, return_distances=False, return_indices=True)
    c = Image.fromarray(a[..., :3][tuple(near)])
    m = Image.fromarray(np.where(core, 255, a[..., 3]).astype("uint8")).filter(ImageFilter.MinFilter(3))  # keying left some flesh see-through
    size = (round(w), round(im.height * w / im.width))
    c = c.resize(size, Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2, amount, 2))
    return Image.merge("RGBA", (*c.split(), m.resize(size, Image.LANCZOS)))


def orange():
    """The half grapefruit from the mart poster, turned into an orange."""
    im = Image.open(MART / "assets/beer-3.png").convert("RGBA")
    a = np.asarray(im).astype(float) / 255
    h, s, v = (np.asarray(c).astype(float) / 255 for c in im.convert("RGB").convert("HSV").split())
    h = np.where(h > .5, h - 1, h)
    h2 = np.clip(.085 + (h - .02) * .35, .07, .13)
    hsv = np.dstack([h2, np.clip(s * 1.35, 0, 1), np.clip(v * 1.06, 0, 1)])
    out = np.asarray(Image.fromarray((hsv * 255).astype("uint8"), "HSV").convert("RGB"))
    return Image.fromarray(np.dstack([out, (a[..., 3] * 255).astype("uint8")]))


def put(page, src, cx, by, w, rot=0, flip=False, amount=90):
    im = orange() if src == "orange" else src if isinstance(src, Image.Image) else Image.open(src).convert("RGBA")
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    im = crisp(im, w * S, amount)
    if rot:
        im = im.rotate(rot, Image.BICUBIC, expand=True)
        im = im.crop(im.getchannel("A").getbbox())
    x, y = px(cx, by)
    x, y = x - im.width // 2, y - im.height
    m = Image.new("L", (im.width + 80, im.height + 80), 0)  # tight contact shadow, never darker than the page itself
    m.paste(im.getchannel("A"), (40, 40))
    m = m.filter(ImageFilter.GaussianBlur(12)).point(lambda v: v * 6 // 10)
    box = (x - 40, y - 40, x + im.width + 40, y + im.height + 40)
    page.paste(Image.composite(Image.new("RGB", m.size, BLACK), page.crop(box), m), box[:2])
    page.paste(im, (x, y), im)


def light(page, im, x, y):
    """Water and ice shot on black: add their light to the page."""
    box = (x, y, x + im.width, y + im.height)
    page.paste(ImageChops.screen(page.crop(box), im), box[:2])


def can(name):
    im = Image.open(CANS / f"{name}.png").convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    a = np.asarray(im).astype(float)
    c, n = a[..., :3], im.height
    sat = 1 - c.min(-1) / np.maximum(c.max(-1), 1)
    y = np.arange(n)[:, None] / n
    metal = (sat < .22) & ((y < .245) | (y > .9))  # the grade tints the aluminium; the label is left alone
    c[metal] = c[metal].mean(-1, keepdims=True)
    return Image.fromarray(a.clip(0, 255).astype("uint8"))


def scene():
    page = Image.new("RGB", (round(148 * MM * K), round(210 * MM * K)), BLACK)
    d = ImageDraw.Draw(page)
    for y in (293.3, 478, 653.8):  # shelf lines, behind the products
        d.rectangle((*px(22, y - .4), *px(573.6, y + .4)), fill=tuple(round(v * .62) for v in ORANGE))
    water, ice = (np.asarray(Image.open(p).convert("RGB")).astype(float) for p in (MART / "ai/splash2.png", ICE))
    for name, it in SCENE.items():
        cx, by = it["at"]
        x0, flip = SPLASH[it["splash"]]
        w = (water[40:800, x0:x0 + 1356] - 60).clip(0) * 255 / 195  # drops the grey haze, keeps the bright water
        yy, xx = np.mgrid[0:760, 0:1356]
        env = 1 - np.hypot((xx - 678) / 678, (720 - yy).clip(0) / 1150)
        w = (w - 255 * (1 - np.clip(env / .2, 0, 1))[..., None]).clip(0)  # a dome that breaks up into drops, no soft fade
        im = Image.fromarray(w.astype("uint8"))
        im = im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
        W = round(262 * S)
        im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)
        x, y = px(cx, by + it.get("lift", 3))
        light(page, im, x - W // 2, y - im.height)
        for e in it["back"]:
            src, dx, dy, wd, rot, fl = e
            put(page, src, cx + dx, by + dy, wd, rot, fl)
        c = can(name)
        put(page, c, cx, by, 174 * c.width / c.height, amount=35)
        for src, dx, dy, wd, rot, fl in it["front"]:
            put(page, src, cx + dx, by + dy, wd, rot, fl)
        for n, dx, dy, wd in it["ice"]:
            x0, y0, x1, y1 = CUBE[n]
            c = ((ice[y0:y1, x0:x1] - 14).clip(0) * 1.25).clip(0, 255)
            lab, k = ndimage.label(ndimage.binary_closing(c.max(-1) > 34, iterations=4))
            m = lab == 1 + np.argmax(ndimage.sum(lab > 0, lab, range(1, k + 1)))
            m = ndimage.binary_erosion(ndimage.binary_fill_holes(m), iterations=2)
            size = (round(wd * S), round(wd * S * m.shape[0] / m.shape[1]))
            m = Image.fromarray((m * 255).astype("uint8")).resize(size, Image.LANCZOS)
            c = Image.fromarray(c.astype("uint8")).resize(size, Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.5, 60, 2))
            x, y = px(cx + dx, by + dy)
            x, y = x - size[0] // 2, y - size[1]
            box = (x, y, x + size[0], y + size[1])
            under = page.crop(box)  # the cube dims what is behind it, so it reads as solid ice and not as a ghost
            page.paste(ImageChops.screen(under.point(lambda v: v * 3 // 10), c), box[:2], m)
    return page


def words(lang):
    """The Canva page with pictures and white paper removed and the type recoloured for black."""
    doc = fitz.open(HERE.parent / f"Hard Soda Menu/output/Steersman-Hard-Soda-Menu-A4-210x297mm-{lang}.pdf")
    page = doc[0]
    rows = [s["origin"] for b in page.get_text("dict")["blocks"] for l in b.get("lines", []) for s in l["spans"] if "330 ml" in s["text"]]
    for i in page.get_images(full=True):
        if i[2] != 814:  # keep the round Steersman badge
            page.delete_image(i[0])
    c = lambda t: "%.4g %.4g %.4g" % t
    ink = {".1412 .1529 .1765": WHITE, ".0549 .0784 .098": rgb(ORANGE), ".2118 .2235 .2431": BODY, ".3804 .4 .4196": BODY,
           ".141 .153 .176": rgb(ORANGE), ".212 .224 .243": BODY, ".38 .4 .42": (.7, .69, .67)}
    for x in range(1, doc.xref_length()):
        if x in page.get_contents() or doc.xref_get_key(x, "Subtype")[1] == "/Form":
            s = doc.xref_stream(x).decode("latin1")
            t = s.replace("0 0 794 1123 re f", "0 0 0 0 re n")
            for f_, y0, y1 in (("15.61", 31, 32.5), ("16.02", 32, 30.5)):  # EN: Canva left two middle lines off the even leading
                t = t.replace(f"/F20 {f_} Tf 1 0 0 -1 0 {y0} Tm", f"/F20 {f_} Tf 1 0 0 -1 0 {y1} Tm")
            for op in ("rg", "RG"):  # PEACH shares the headline's ink in the Canva file; it belongs with the other names
                t = t.replace(f".0549 .0784 .098 {op}", f"1 1 1 {op}", 1)
            for a, b in ink.items():
                t = re.sub(re.escape(a) + r" (rg|RG)", lambda m, b=b: f"{c(b)} {m[1]}", t)
            if t != s:
                doc.update_stream(x, t.encode("latin1"))
    page = doc.reload_page(page)

    o = rgb(ORANGE)
    line = lambda x0, x1, y, w: page.draw_line((x0, y), (x1, y), color=o, width=w)
    for x0, x1, y in ((169, 191, 19.8), (397.3, 419.9, 19.8), (190, 214.7, 831.8), (371.3, 396, 831.8),
                      (291.5, 346.5, 209), (42.4, 96, 387), (291.5, 346.5, 569), (42.4, 96, 747.6)):
        line(x0, x1, y, 1.1)
    for x, y in rows:
        line(x + 63, x + 178, y + .5, .8)
        price = PRICE[min(PRICE, key=lambda k: abs(k - y))]
        page.insert_text((x + 184, y + 1), price, fontname="price", fontfile=FONT, fontsize=17, color=o)
    page.draw_circle((513.85, 71.05), 44.8, color=rgb(BLACK), width=1.3)  # hides a yellow hairline outside the badge's black ring
    for svg, r in (("ota-mark", (55.6, 27, 107.6, 79)), ("ota-wordmark", (28.6, 90, 134.6, 105.87))):
        page.show_pdf_page(fitz.Rect(r), fitz.open("pdf", fitz.open(HERE / f"assets/{svg}.svg").convert_to_pdf()), 0)
    return doc


if __name__ == "__main__":
    buf = io.BytesIO()
    scene().save(buf, "JPEG", quality=93, subsampling=0, dpi=(DPI, DPI))
    for lang in ("VI", "EN"):
        a5 = fitz.open()
        page = a5.new_page(width=148 * MM, height=210 * MM)
        page.insert_image(page.rect, stream=buf.getvalue())
        page.show_pdf_page(fitz.Rect(OX, OY, OX + 210 * FIT * MM, OY + 297 * FIT * MM), words(lang), 0)
        got = [(round(w[1]), w[4]) for w in page.get_text("words") if w[4].endswith("000đ")]
        assert [p for _, p in sorted(got)] == ["90,000đ", "90,000đ", "95,000đ", "90,000đ"], got
        a5.set_metadata({"title": f"Steersman x OTA Clubhouse Hard Soda Menu A5 {lang}", "author": "Steersman Brewery"})
        out = HERE / f"output/Steersman-x-OTA-Clubhouse-Hard-Soda-Menu-A5-148x210mm-{lang}.pdf"
        out.parent.mkdir(exist_ok=True)
        a5.save(out, garbage=4, deflate=True)
        fitz.open(out)[0].get_pixmap(dpi=300).save(out.with_suffix(".png"))
        print(out.name, out.stat().st_size // 1024, "KB")
