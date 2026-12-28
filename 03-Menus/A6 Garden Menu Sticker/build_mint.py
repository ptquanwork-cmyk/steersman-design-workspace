"""Steersman x A6 Garden (Hoi An): hard soda menu-update sticker, 165 x 20 mm, for the free band under "Beer Flight" in their A4 drink list. Run: py -3.12 build_mint.py. NOT USED: the client chose the plain white one (build.py)
Look = A6 food menu (client 2026-12-23): mint panel, watercolour spots, tapered swash, English black / Vietnamese teal.
PRICE in thousands, e.g. "85"; None leaves the white box empty to write in by hand (user's choice).
Two passes (from Amorano Menu): 1 rasters the art to an opaque 600 dpi PNG, 2 prints that PNG + vector text -> no PDF soft masks."""
import pathlib, fitz
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
KIT = HERE.parents[1] / "01-Elements/Package to understand Steerman/Steersman-Marketing-Brand-Kit-2026-10-06/09-Fonts-and-Logos"
A, OUT = HERE / "assets", HERE / "output/not-used-mint"
W, H, B, R, mm = 165, 20, 2, 2.5, 72 / 25.4      # B = mm rendered past the trim then cropped off (Chrome rounds page sizes); R = corner radius for the cutter
MINT, BRIGHT, TEAL, INK = "#D1F1EC", "#18AE9F", "#0B7F74", "#1D2828"   # panel, heading teal, ink sampled from the food menu; TEAL = heading teal darkened so 7 pt text reads
PRICE = None
# same price tier in the 2027 list, so one price box fits both. ABV = what the new cans print
SODAS = [("pink-guava", "PINK GUAVA", "4.9%", "Fresh guava, bubblegum, lively fizz", "Ổi hồng tươi mát, sủi sống động"),
         ("peach", "PEACH", "5.0%", "Peach and citrus, light and fizzy", "Đào và cam chanh, ngọt thanh, sủi nhẹ")]
STEM = OUT / f"Steersman-x-A6-Garden-Sticker-Hard-Soda-Pink-Guava-Peach-{W}x{H}mm"


def prep():
    """Watercolour wash. (assets/can-*.png = one-off output of can() in ../Hard Soda Menu/build.py: neutral metal, shaded rim for pale pages.)"""
    px = 300 / 25.4; w, h = round((W + 2 * B) * px), round((H + 2 * B) * px); rng = np.random.default_rng(6)
    im = Image.new("RGB", (w, h), MINT)
    def blot(x, y, r, col, a, soft):
        t = np.linspace(0, 2 * np.pi, 90, endpoint=False); rad = r * (1 + sum(rng.normal(0, .16 / n) * np.sin(n * t + rng.uniform(0, 6.3)) for n in range(2, 8)))
        m = Image.new("L", (w, h)); ImageDraw.Draw(m).polygon([(x * px + q * px * np.cos(u), y * px + q * px * np.sin(u)) for q, u in zip(rad, t)], fill=255)
        m = m.filter(ImageFilter.GaussianBlur(soft * px)); inner = m.filter(ImageFilter.GaussianBlur(max(r * .22, .08) * px))
        rim = ImageChops.subtract(m, inner)                                                # pigment gathers at the edge, like real watercolour
        im.paste(col, (0, 0), Image.blend(m, ImageChops.add(m, rim, .5), .6).point(lambda v: int(v * a)))
    for x in np.linspace(4, W, 9):                                                         # soft clouds
        blot(x + rng.uniform(-6, 6), rng.uniform(0, H + 4), rng.uniform(4, 8), "#8FDCD6" if rng.random() < .6 else "#A5DDF0", .30, 1.6)
    for x, y in [(21, 4), (24, 21), (64, 5), (75, 20), (79, 4), (128, 4.5), (136, 21.5), (166, 5), (3.5, 19)]:   # splashes in the gaps, clear of the copy
        blot(x, y, rng.uniform(.9, 1.7), "#5CC4DB" if rng.random() < .5 else "#4DC4B6", .42, .06)
        for _ in range(4):
            blot(x + rng.normal(0, 2.4), y + rng.normal(0, 1.3), rng.uniform(.15, .5), "#5CC4DB" if rng.random() < .5 else "#4DC4B6", .5, .03)
    im.save(A / "wash.png")


def html():
    uri = lambda p: p.resolve().as_uri()
    items = "".join(f"""<section><img class="a" src="{uri(A / f'can-{k}.png')}" alt=""><div class="t"><h2>{n}<svg viewBox="0 0 100 6" preserveAspectRatio="none"><path d="M0 3.2L100 0L0 6z" fill="{BRIGHT}"/></svg></h2>
<p class="spec">Hard Soda<i></i>ABV {abv}</p><p>{en}</p><p class="vi">{vi}</p></div></section>""" for k, n, abv, en, vi in SODAS)
    return f"""<!doctype html><meta charset=utf-8><style>
@font-face{{font-family:Bronco;src:url("{uri(KIT / 'Fonts/Legacy/Bronco.ttf')}")}}
@font-face{{font-family:Comm;src:url("{uri(KIT / 'Fonts/Core/Commissioner-Regular.ttf')}")}}
@font-face{{font-family:Comm;font-weight:600;src:url("{uri(KIT / 'Fonts/Core/Commissioner-SemiBold.ttf')}")}}
@page{{size:{W + 2 * B}mm {H + 2 * B}mm;margin:0}} *{{margin:0;padding:0;box-sizing:border-box}} body{{-webkit-print-color-adjust:exact}}
.art .t{{visibility:hidden}} .txt .a{{visibility:hidden}}
.sheet{{width:{W + 2 * B}mm;height:{H + 2 * B}mm;padding:{B}mm {B + 3}mm;background:url(wash.png) 0 0/100% 100%;display:flex;align-items:center;color:{INK};font:400 7pt/1.22 Comm;overflow:hidden;white-space:nowrap}}
.txt .sheet{{background-image:url(art.png)}}
.mark{{width:14mm;margin-right:4mm}}
section{{display:flex;align-items:center;gap:2.4mm;width:57mm}} section img{{height:17.6mm;filter:drop-shadow(.3mm .4mm .4mm rgba(10,70,65,.35))}}
h2{{font:400 14.5pt/1 Bronco;letter-spacing:.02em;color:{TEAL};width:max-content}} h2 svg{{display:block;width:calc(100% + 5mm);height:1mm}}
.spec{{font-weight:600;font-size:7.2pt;margin:.15mm 0 .15mm}} .spec i{{display:inline-block;width:.25mm;height:2mm;background:{BRIGHT};margin:0 1.3mm}} .vi{{color:{TEAL};margin-top:.5mm}}
.price{{margin-left:auto;width:26.5mm;height:15mm;border:.45mm solid {BRIGHT};border-radius:1.8mm;background:#fff;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;padding-bottom:1mm}}
.price b{{font:600 25pt/.86 Comm;letter-spacing:-.02em}} .price small{{font-weight:600;font-size:7pt;line-height:1.15}} .price .vol{{font-size:5.8pt;color:{TEAL}}}
</style><body><div class="sheet"><img class="mark t" src="{uri(KIT / 'Logos/Logomark/SVG/1.Logomark_Black.svg')}" alt="">{items}
<div class="price t"><b>{PRICE or ''}</b><small>.000 VND / LON</small><small class="vol">330ML CAN</small></div></div>
<script>document.body.className=new URLSearchParams(location.search).get('m')</script>"""


def finish(pdf):
    d = fitz.open(pdf); assert len(d) == 1, len(d)
    p = d[0]; top = p.mediabox.y1
    p.set_mediabox(fitz.Rect(B * mm, top - (B + H) * mm, (B + W) * mm, top - B * mm))      # exact finished size, print-shop rule
    assert (round(p.rect.width / mm, 2), round(p.rect.height / mm, 2)) == (W, H), p.rect
    t = " ".join(p.get_text().split())
    assert all(v in t for s in SODAS for v in s[1:]) and (not PRICE or PRICE in t), t
    for x0, y0, x1, y1, w, *_ in p.get_text("words"):
        assert min(x0, y0, p.rect.width - x1, p.rect.height - y1) >= 1.8 * mm, w           # line boxes; ink sits further in
    left, right = (W - 29.5) * mm, (W - 3) * mm                                            # the white price box
    for s in filter(None, (PRICE, ".000 VND / LON", "330ML CAN")):
        q = p.search_for(s)[-1]; assert q.x0 >= left + 1.5 * mm and q.x1 <= right - 1.5 * mm, (s, q)
    ends = [max(q.x1 for s in S[3:] for q in p.search_for(s)) for S in SODAS]
    assert ends[0] < 75 * mm and left - ends[1] >= 3 * mm, [e / mm for e in ends]          # clear of the second can / the box
    assert not [x for x in range(1, d.xref_length()) if "/SMask" in d.xref_object(x) and "/SMask /None" not in d.xref_object(x)]
    d.saveIncr()
    return p.get_pixmap(dpi=600).pil_image().convert("RGB")


def mockup(im, dst):
    """Sticker on the client's own photo, flattened to A4 at 5 px/mm: x 28.5, y 97.5 mm = 3 mm under 'Beer Flight', 3 mm above the bottles."""
    s, z = 5, 3
    pg = Image.open(A / "a6-craft-beer-page-flat.png").convert("RGB"); pg = pg.resize((pg.width * z, pg.height * z), Image.LANCZOS)
    x, y, w, h = (round(v * s * z) for v in (28.5, 97.5, W, H))
    m = Image.new("L", pg.size); ImageDraw.Draw(m).rounded_rectangle((x, y, x + w, y + h), R * s * z, fill=255)
    pg.paste((90, 90, 90), (2, 3), m.filter(ImageFilter.GaussianBlur(4)).point(lambda v: v // 2))
    light = Image.open(A / "a6-craft-beer-page-flat.png").convert("L").resize(pg.size).filter(ImageFilter.GaussianBlur(40)).crop((x, y, x + w, y + h)).point(lambda v: min(255, v * 255 // 225))
    pg.paste(ImageChops.multiply(im.resize((w, h), Image.LANCZOS), Image.merge("RGB", [light] * 3)), (x, y), m.crop((x, y, x + w, y + h)))
    pg.crop((0, 0, 210 * s * z, 215 * s * z)).save(dst, quality=92)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True); prep(); page = A / "sticker.html"; page.write_text(html(), encoding="utf-8")
    with sync_playwright() as pw:
        br = pw.chromium.launch(channel="chrome"); pg = br.new_page(viewport={"width": 700, "height": 120}, device_scale_factor=600 / 96)
        pg.goto(page.as_uri() + "?m=art", wait_until="networkidle"); pg.locator(".sheet").screenshot(path=str(A / "art.png")); Image.open(A / "art.png").convert("RGB").save(A / "art.png")
        pg.goto(page.as_uri() + "?m=txt", wait_until="networkidle"); pg.evaluate("document.fonts.ready")
        pg.pdf(path=f"{STEM}.pdf", width=f"{W + 2 * B}mm", height=f"{H + 2 * B}mm", print_background=True); br.close()
    im = finish(f"{STEM}.pdf"); im.save(f"{STEM}.png", dpi=(600, 600)); mockup(im, f"{STEM}-on-menu.jpg"); print("ok")
