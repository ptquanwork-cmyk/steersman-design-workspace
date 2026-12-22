"""Steersman x Amorano: A5 double-sided tabletop beer menu (148 x 210 mm). Run: py -3.12 build.py   (prep.py = one-off logo/plate cut-outs)
Side 1 tomato red = pasta beers 89,000; side 2 basil green = steak beers 99,000. Zig-zag rows, thin rules, numbered dishes and price pills copy Amorano's menu.
Two passes (from Grandma Vuong Poster): 1 rasters the art to an opaque 300 dpi PNG, 2 prints that PNG + vector text -> no PDF soft masks."""
import pathlib, sys, fitz
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent
KIT = ROOT / "../01-Elements/Package to understand Steerman/Steersman-Marketing-Brand-Kit-2026-10-06/09-Fonts-and-Logos"
A, OUT = HERE / "assets", HERE / "output"
W, H, mm = 148, 210, 72 / 25.4
B = 2                         # mm rendered past the trim, then cropped off: Chrome rounds page sizes and would leave a hairline
NAME = f"Steersman-x-Amorano-Beer-Menu-A5-{W}x{H}mm"

# ABV/IBU: brochure + labels, Dark Horse 5.2% as on its bottle. Dish = number + name in MENU AMORANO-3.pdf
SIDES = [
    dict(bg="#7E1C21", glow="#A32B2E", ink="#3A0B0D", h1="Una birra with your pasta?", vi="Mì Ý ngon hơn khi có bia thủ công", price="89,000", beers=[
        dict(key="flying-bees", name="FLYING BEES", spec="Honey Ale &middot; 4.9% ABV &middot; 13 IBU", en="Golden and light, with a gentle honey finish.",
             vi="Vàng óng, nhẹ, hậu vị mật ong dịu.", no="04", dish="Creamy Chicken Breast Pasta", plate="creamy-chicken"),
        dict(key="dark-horse", name="DARK HORSE", spec="Brown Ale &middot; 5.2% ABV &middot; 25 IBU", en="Caramel malt, toffee and a hint of coffee.",
             vi="Malt caramel, kẹo bơ và chút cà phê.", no="05", dish="Bolognese Pasta", plate="bolognese")]),
    dict(bg="#183D25", glow="#2A6440", ink="#0A1F12", h1="Una birra with your steak?", vi="Bít tết ngon hơn khi có bia thủ công", price="99,000", beers=[
        dict(key="hoppy-monster", name="HOPPY MONSTER", spec="Session IPA &middot; 6.0% ABV &middot; 45 IBU", en="Citrus, grapefruit and bold hops. Clean, dry finish.",
             vi="Cam chanh, bưởi, hậu vị khô và sạch.", no="16", dish="Beef Steak", plate="beef-steak", mirror=True),
        dict(key="space-pirate", name="SPACE PIRATE", spec="Galaxy Hopped Lager &middot; 4.2% ABV &middot; 20 IBU", en="Peach and tropical fruit. Light, smooth and easy.",
             vi="Đào và trái cây nhiệt đới. Nhẹ, êm, dễ uống.", no="18", dish="Salmon with Passion Fruit Sauce", plate="salmon-passion")]),
]
CREAM, BEACON = "#FFF6E2", "#FED141"
BH = 74                       # bottle height mm; glass is to scale (12 cm vs 23 cm)
GH = BH * .53


def row(b, i, s):
    img = lambda p, cls: f'<img class="a {cls}" src="{p.as_uri()}" alt="">'
    return f"""<section class="row {'flip' if i else ''}">
{img(A / f"plate-{b['plate']}.png", "plate" + " mirror" * b.get("mirror", 0))}
{img(ROOT / f"../02-Posters/Mart Combo Posters/assets/bottle-{b['key']}.png", "bottle")}
{img(ROOT / f"../01-Elements/Glass Lineup/output/glasses/Steersman-Glass-{b['key'].title()}.png", "glass")}
<div class="txt t"><h2>{b['name']}</h2><p class="spec">{b['spec']}</p>
<p class="en">{b['en']}</p><p class="vi">{b['vi']}</p>
<p class="price">{s['price']}<small>VND</small></p>
<p class="pair"><b>{b['no']}</b><span>Perfect with / Hợp với<br><i>{b['dish']}</i></span></p></div></section>"""


def page(s):
    return f"""<div class="sheet" style="--bg:{s['bg']};--glow:{s['glow']};--ink:{s['ink']}"><article class="page">
<header class="a"><img class="mark" src="{(KIT / 'Logos/Logomark/SVG/6.Logomark_Canvas.svg').as_uri()}" alt=""><em></em><img class="amo" src="{(A / 'amorano-logo-cream.png').as_uri()}" alt=""></header>
<h1 class="t">{s['h1']}</h1><p class="sub t">{s['vi']}</p>
{''.join(row(b, i, s) for i, b in enumerate(s['beers']))}
<footer class="t">Brewed in Saigon by Steersman Brewery. 330ml bottle.</footer></article></div>"""


HTML = f"""<!doctype html><meta charset=utf-8><title>Steersman x Amorano</title>
<link href="https://fonts.googleapis.com/css2?family=Libre+Caslon+Text:ital@1&display=block" rel="stylesheet">
<style>
@font-face{{font-family:Bronco;src:url("{(KIT / 'Fonts/Legacy/Bronco.ttf').as_uri()}")}}
@font-face{{font-family:Comm;src:url("{(KIT / 'Fonts/Core/Commissioner-Regular.ttf').as_uri()}")}}
@font-face{{font-family:Comm;font-weight:600;src:url("{(KIT / 'Fonts/Core/Commissioner-SemiBold.ttf').as_uri()}")}}
@page{{size:{W + 2 * B}mm {H + 2 * B}mm;margin:0}}
*{{margin:0;padding:0;box-sizing:border-box}} body{{-webkit-print-color-adjust:exact}}
.art .t{{visibility:hidden}} .txt .a{{visibility:hidden}}
.sheet{{width:{W + 2 * B}mm;height:{H + 2 * B}mm;padding:{B}mm;overflow:hidden;background:radial-gradient(circle at 50% 46%,var(--glow),var(--bg) 78%) 0 0/100% 100%}} .sheet+.sheet{{break-before:page}}
.page{{width:{W}mm;height:{H}mm;position:relative;color:{CREAM};font-family:Comm}}
.page>*,.row>*{{position:absolute}}
header{{top:7mm;left:0;right:0;display:flex;justify-content:center;align-items:center;gap:5mm}}
header .mark{{width:19mm}} header .amo{{width:39mm}} header em{{width:.3mm;height:14mm;background:{CREAM};opacity:.55}}
h1{{top:31.5mm;white-space:nowrap;left:0;right:0;text-align:center;font:italic 400 26pt/1.15 'Libre Caslon Text'}}
.sub{{top:44mm;left:0;right:0;text-align:center;font-size:10.5pt}}
.row{{left:0;width:{W}mm;height:{BH}mm;top:54.5mm}} .row.flip{{top:127mm}}
.plate{{width:78mm;left:-37mm;top:-1.5mm;filter:drop-shadow(0 1.6mm 2.2mm rgba(0,0,0,.45))}}
.bottle{{height:{BH}mm;left:31mm;top:0;filter:drop-shadow(1mm 1.2mm 1.6mm rgba(0,0,0,.5))}}
.glass{{height:{GH * 1497 / 1387:.2f}mm;left:51.2mm;bottom:-.6mm;filter:drop-shadow(1mm 1.2mm 1.6mm rgba(0,0,0,.5))}}
.row .txt{{left:80mm;width:60mm;top:9mm}} .mirror{{transform:scaleX(-1)}}
.flip .plate{{left:auto;right:-37mm}} .flip .bottle{{left:auto;right:31mm}} .flip .glass{{left:auto;right:51.2mm}} .flip .txt{{left:8mm;top:9.5mm}}
h2{{font:400 25pt/1 Bronco;letter-spacing:.02em;white-space:nowrap}}
.spec{{font-size:8pt;font-weight:600;margin-top:1.2mm;padding-bottom:2.2mm;border-bottom:.25mm solid {CREAM};white-space:nowrap}}
.en{{font-size:10pt;line-height:1.3;margin-top:2.4mm;text-wrap:balance}} .vi{{font-size:8.4pt;line-height:1.35;margin-top:.8mm;color:#F3DFC8;text-wrap:balance}}
.price{{display:inline-block;margin-top:3mm;background:{BEACON};color:var(--ink);border-radius:9mm;font:600 21pt/1 Comm;padding:2mm 4.6mm 2.1mm;letter-spacing:-.01em}} .price small{{font-size:10pt;margin-left:1.2mm;letter-spacing:0}}
.pair{{display:flex;align-items:center;gap:2mm;margin-top:3mm;font-size:8pt;line-height:1.3}}
.pair b{{flex:none;width:7.4mm;height:7.4mm;border-radius:50%;background:{CREAM};color:var(--ink);display:grid;place-items:center;font-size:9.5pt}} .pair i{{font:italic 400 9pt/1.2 'Libre Caslon Text';white-space:nowrap}}
footer{{bottom:7mm;left:8mm;font-size:7pt;line-height:1.4;color:#F3DFC8}}
</style><body>{''.join(map(page, SIDES))}
<script>const m=new URLSearchParams(location.search).get('m');document.body.className=m;
if(m=='txt')document.querySelectorAll('.sheet').forEach((p,i)=>p.style.backgroundImage=`url(art-${{i+1}}.png)`)</script>"""


def render():
    OUT.mkdir(exist_ok=True)
    f = A / "menu.html"; f.write_text(HTML, encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        pg = b.new_page(viewport={"width": 560, "height": 1600}, device_scale_factor=300 / 96)
        pg.goto(f.as_uri() + "?m=art", wait_until="networkidle")
        for i in range(len(SIDES)):
            png = A / f"art-{i + 1}.png"
            pg.locator(".sheet").nth(i).screenshot(path=str(png)); Image.open(png).convert("RGB").save(png)
        pg.goto(f.as_uri() + "?m=txt", wait_until="networkidle"); pg.evaluate("document.fonts.ready")
        pg.pdf(path=str(OUT / f"{NAME}.pdf"), width=f"{W + 2 * B}mm", height=f"{H + 2 * B}mm", print_background=True)
        b.close()


def check():
    d = fitz.open(OUT / f"{NAME}.pdf")
    assert len(d) == 2, len(d)
    for i, (p, s) in enumerate(zip(d, SIDES)):
        top = p.mediabox.y1; p.set_mediabox(fitz.Rect(B * mm, top - (B + H) * mm, (B + W) * mm, top - B * mm))   # exact A5, print-shop rule
        assert (round(p.rect.width / mm, 2), round(p.rect.height / mm, 2)) == (W, H), p.rect
        t = " ".join(p.get_text().split())
        assert t.count(s["price"]) == 2 and all(b["name"] in t and b["dish"] in t and b["vi"] in t for b in s["beers"]), t
        for x0, y0, x1, y1, w, *_ in p.get_text("words"):
            assert min(x0, y0, p.rect.width - x1, p.rect.height - y1) >= 5 * mm, w         # 5 mm safe zone
        foot, dish = p.search_for("Brewed in Saigon")[0], p.search_for(s["beers"][1]["dish"])[-1]
        assert foot.y0 - dish.y1 >= 3 * mm and dish.x1 <= 71 * mm, (foot, dish)            # footer clear of the pairing, pairing clear of the glass
        assert not any(im[1] for im in p.get_images(full=True))
        p.get_pixmap(dpi=200).pil_save(OUT / f"{NAME}-side-{i + 1}.png")
    assert not [x for x in range(1, d.xref_length()) if "/SMask" in d.xref_object(x) and "/SMask /None" not in d.xref_object(x)]
    d.saveIncr(); print("ok")


render(); check()
