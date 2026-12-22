"""Steersman Dark Horse + Flying Bees x Grandma Vượng's, exact A5 (148 x 210 mm), 100k / bottle. Run: py -3.12 build.py
2026-12-15: venue poster = Vietnom/Missteak layout (lockup, Bronco headline, product on a sun, menu card, footer),
two bottles side by side, recoloured to Grandma Vượng's maroon / cream / portrait yellow; price tags copy their menu.
No soft masks (phone viewers draw them as dark boxes): pass 1 rasters all art (no text) to one opaque 300 dpi PNG,
pass 2 prints that PNG + vector text only."""
import math, pathlib, shutil, fitz
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent
KIT = ROOT / "../01-Elements/Package to understand Steerman/Steersman-Marketing-Brand-Kit-2026-10-06/09-Fonts-and-Logos"
BRONCO = KIT / "Fonts/Legacy/Bronco.ttf"
COMM = KIT / "Fonts/Core/Commissioner-SemiBold.ttf"
MARK = KIT / "Logos/Logomark/SVG/6.Logomark_Canvas.svg"
BOTTLES = ROOT / "Mart Combo Posters/assets"  # matched pair: same glass/cap/light; DH label reads 5.2%
A = HERE / "assets"
W, H = 148, 210
BG, CREAM, YEL, INK, BEACON = "#861A17", "#F4E9D8", "#F6D77B", "#2A0B0A", "#FED141"  # maroon = their logo plate
HOP, HOP2, GRAIN, AMBER, BEAN = "#7DB043", "#A9CE5C", "#F2C14E", "#F09A1A", "#6B3E22"


def assets():
    Image.open(A / "grandma-logo-source.jpg").convert("RGB").crop((59, 59, 1939, 1939)).resize((900, 900), Image.LANCZOS).save(A / "grandma-logo.jpg", quality=95)


def hexagon(cx, cy, r):
    return "M" + "L".join(f"{cx + r * math.cos(math.radians(60 * k)):.2f} {cy + r * math.sin(math.radians(60 * k)):.2f}" for k in range(6)) + "Z"


# flat ingredient art from Missteak Poster/build.py (units = mm) + coffee bean for Dark Horse's toffee/coffee notes
SW = f'stroke="{INK}" stroke-width=".55" stroke-linejoin="round"'
BEE = f"""<symbol id="bee" viewBox="-12 -10 24 20">
  <ellipse cx="-3" cy="-6" rx="4" ry="5.5" transform="rotate(-25 -3 -6)" fill="#fff" stroke="{INK}" stroke-width=".9"/>
  <ellipse cx="3" cy="-6.5" rx="3.6" ry="5" transform="rotate(20 3 -6.5)" fill="#fff" stroke="{INK}" stroke-width=".9"/>
  <ellipse cx="0" cy="1" rx="8" ry="5.4" fill="{BEACON}" stroke="{INK}" stroke-width="1"/>
  <path d="M-3 -3.8v9.6M1 -4.3v10.6M5 -3.3v8.6" stroke="{INK}" stroke-width="1.7"/>
  <circle cx="-8.6" cy=".4" r="2.3" fill="{INK}"/><path d="M8 1l3 .2" stroke="{INK}" stroke-width="1.2"/>
</symbol>"""
HOPS = f"""<g id="hop"><path d="M0-11c1-3 3-4 6-4" fill="none" {SW} stroke-width=".7"/>
  <path d="M1-12c4-5 11-4 12 1-5 3-10 2-12-1z" fill="{HOP2}" {SW}/>""" + "".join(
    f'<path d="M{x - r:.2f} {y:.2f}c0-{r * 1.3:.2f} {2 * r:.2f}-{r * 1.3:.2f} {2 * r:.2f} 0c0 {r:.2f}-{r * .5:.2f} {r * 1.7:.2f}-{r:.2f} {r * 2.1:.2f}'
    f'c-{r * .5:.2f}-{r * .4:.2f}-{r:.2f}-{r * 1.1:.2f}-{r:.2f}-{r * 2.1:.2f}z" fill="{HOP if i % 2 else HOP2}" {SW}/>'
    for i, (x, y, r) in enumerate([(0, -11, 3), (-2.9, -8.6, 2.9), (2.9, -8.6, 2.9), (0, -6.4, 3), (-3, -3.8, 2.8),
                                   (3, -3.8, 2.8), (0, -1.4, 2.8), (-2.2, 1.2, 2.4), (2.2, 1.2, 2.4), (0, 3.6, 2.2)])) + "</g>"
BARLEY = f'<g id="barley"><path d="M0 22V-13" fill="none" {SW} stroke-width=".7"/>' + "".join(
    f'<g transform="translate({s * 1.5} {y}) rotate({s * 28})"><path d="M0-3l{s * 1.2}-5.5" fill="none" stroke="{INK}" stroke-width=".35"/>'
    f'<ellipse rx="1.45" ry="2.6" fill="{GRAIN}" {SW} stroke-width=".45"/></g>'
    for y in range(-11, 9, 3) for s in (-1, 1)) + f'<ellipse cx="0" cy="-13.5" rx="1.3" ry="2.3" fill="{GRAIN}" {SW} stroke-width=".45"/></g>'
COMB = '<g id="comb">' + "".join(
    f'<path d="{hexagon(q * 6.3, r * 7.27 + (q % 2) * 3.64, 4.2)}" fill="{AMBER if (q + r) % 3 == 0 else BEACON}" {SW}/>'
    for q, r in [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (1, -1), (3, 0), (3, 1)]) + \
    f'<path d="M12.6 14.5c0 3 1.2 5 1.2 6.5a1.2 1.2 0 0 1-2.4 0c0-1.5 1.2-3.5 1.2-6.5z" fill="{AMBER}" {SW} stroke-width=".4"/></g>'
BEANS = f'<g id="bean"><ellipse rx="2.7" ry="3.8" fill="{BEAN}" {SW}/><path d="M-.2-3.4c-1.3 1.6 1.3 3.6-.1 6.8" fill="none" stroke="{INK}" stroke-width=".5"/></g>'
STAR = "M" + "L".join(f"{(13 if k % 2 == 0 else 11.2) * math.cos(math.pi * k / 16):.2f} {(13 if k % 2 == 0 else 11.2) * math.sin(math.pi * k / 16):.2f}" for k in range(32)) + "Z"

BH, BT = 86, 70              # bottle height / top (mm)
CX, SY, SR = W / 2, 113, 36  # sun centre / radius
BEERS = [("DARK HORSE", CX - 14.5), ("FLYING BEES", CX + 14.5)]  # name, x centre
PRICE = "100k"


def accent(d, y, k=1):
    """Bronco has no Vietnamese accents: draw one above the letter, extruded like the h1 text-shadow."""
    layers = [(o, INK) for o in (1.8, 1.5, 1.2, .9, .6)] + [(.3, YEL), (0, CREAM)]
    return f'<svg class="acc" style="top:{y}mm" viewBox="-5 -5 10 10">' + "".join(f'<path d="{d}" fill="{c}" transform="translate({o} {o}) scale({k})"/>' for o, c in layers) + "</svg>"


CIRC = "M-2.5 1.2L-.8-1.7H.8L2.5 1.2H.9L0-.4L-.9 1.2Z"
HOOK = "M-1.5-1.1C-1.5-2.4-.7-3 .3-3C1.5-3 2.2-2.3 2.2-1.4C2.2-.2 .9-.1 .9 1.2H-.5C-.5-.5 .8-.6 .8-1.3C.8-1.7 .6-1.9 .3-1.9C0-1.9-.2-1.7-.2-1.1Z"
COPY = {  # tagline = client wording 2026-12-16; IBU from the brochure, DH ABV from the bottle label; VI terms from the brochure
    "EN": dict(h1="CRAFT BEER", sub="The perfect pairing for artisan bánh mì &amp; charcuterie", per="/ BOTTLE",
               foot="Craft beer brewed in Saigon since 2019",
               beers=[("BROWN ALE &middot; 5.2% &middot; 25 IBU", "Caramel malt, toffee and a hint of coffee. Smooth, dry finish."),
                      ("HONEY ALE &middot; 4.9% &middot; 13 IBU", "Brewed with premium honey. Light, golden and easy to drink.")]),
    "VI": dict(h1=f'BIA TH<span>U{accent(HOOK, -5.2, .88)}</span> C<span>O{accent(CIRC, -4.95)}</span>NG',
               sub="Kết hợp hoàn hảo với bánh mì thủ công &amp; thịt nguội", per="/ CHAI",
               foot="Bia thủ công nấu tại Sài Gòn từ 2019",
               beers=[("BIA BROWN ALE &middot; 5.2% &middot; 25 IBU", "Malt caramel hòa cùng kẹo bơ và chút cà phê. Hậu vị khô, êm."),
                      ("BIA ALE MẬT ONG &middot; 4.9% &middot; 13 IBU", "Ủ cùng mật ong cao cấp. Nhẹ, vàng óng và dễ uống.")]),
}


def html(lang):
    c = COPY[lang]
    bw, bh = Image.open(BOTTLES / "bottle-dark-horse.png").size
    BW = BH * bw / bh
    bottles = "".join(f'<img class="abs a bottle" style="left:{x - BW / 2:.2f}mm" src="{(BOTTLES / f"bottle-{n.lower().replace(" ", "-")}.png").as_uri()}" alt="">'
                      for n, x in BEERS)
    cards = "".join(f'<div class="beer"><div class="row"><b>{n}</b><i></i><s>{PRICE}</s></div><p class="kind">{k}</p><p class="desc">{d}</p></div>'
                    for (n, _), (k, d) in zip(BEERS, c["beers"]))
    u = lambda dx, dy, r, s: f'transform="translate({CX + dx} {SY + dy}) rotate({r}) scale({s})"'
    return f"""<!doctype html><meta charset=utf-8><title>Steersman x Grandma Vuong's</title>
<link href="https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@1,400&family=Oswald:wght@500;600;700&family=Patrick+Hand&display=block" rel="stylesheet">
<style>
@font-face{{font-family:Bronco;src:url({BRONCO.as_uri()})}}
@font-face{{font-family:Comm;src:url({COMM.as_uri()})}}
@page{{size:{W}mm {H}mm;margin:0}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.page{{width:{W}mm;height:{H}mm;position:relative;overflow:hidden;background:{BG};color:{INK}}}
.abs{{position:absolute}}
/* .a = art (rastered in pass 1), .t = text (vector in pass 2) */
.art .t{{visibility:hidden}} .txt .a{{visibility:hidden}} .txt .a .t{{visibility:visible}} .txt .page{{background:none}}
.bgimg{{position:absolute;inset:0;width:{W}mm;height:{H}mm}}
svg.deco{{position:absolute;inset:0;width:{W}mm;height:{H}mm}}
.lock{{top:7mm;left:0;right:0;display:flex;align-items:center;justify-content:center;gap:4.5mm}}
.lock .mark{{width:20mm}}
.lock .gv{{width:30mm;height:30mm;border-radius:50%;border:.8mm solid {CREAM}}}
.lock b{{font:400 22pt 'Patrick Hand';color:{CREAM}}}
.dash{{top:40.5mm;left:22mm;right:22mm;border-top:.5mm dashed {CREAM};opacity:.8}}
h1{{top:43mm;left:0;right:0;text-align:center;font:400 50pt/1 Bronco;letter-spacing:.02em;color:{CREAM};
  text-shadow:.3mm .3mm 0 {YEL},.6mm .6mm 0 {INK},.9mm .9mm 0 {INK},1.2mm 1.2mm 0 {INK},1.5mm 1.5mm 0 {INK},1.8mm 1.8mm 0 {INK}}}
.VI h1{{top:45.6mm;font-size:46pt}} .VI .sub{{top:61.6mm}}
h1{{z-index:0}} h1 span{{position:relative}} .acc{{z-index:-1;position:absolute;left:50%;width:10mm;height:10mm;margin-left:-5.2mm;overflow:visible}}
.sub{{top:61mm;left:0;right:0;text-align:center;font:400 13pt 'Patrick Hand';color:{YEL};letter-spacing:.03em}}
.bottle{{top:{BT}mm;width:{BW:.2f}mm;height:{BH}mm;filter:drop-shadow(1.3mm 1.3mm 0 rgba(42,11,10,.55))}}
.badge{{left:13mm;top:70mm;width:28mm;height:28mm;transform:rotate(-10deg);display:grid;place-items:center;text-align:center;color:{BG}}}
.badge b{{display:block;font:700 19pt/1 Oswald;letter-spacing:.01em}} .badge span{{display:block;font:600 6pt Oswald;letter-spacing:.14em;margin-top:.4mm}}
/* menu card: Grandma Vượng's menu = cream card, maroon condensed names, maroon price tag */
.menu{{top:161mm;left:8mm;right:8mm;background:{CREAM};border-radius:2.5mm;box-shadow:1.2mm 1.2mm 0 {INK};
  padding:3.6mm 4.4mm 3.8mm;display:grid;grid-template-columns:1fr 1fr;column-gap:8.8mm;position:absolute}}
.beer+.beer{{border-left:.3mm solid #D9C6AE;margin-left:-4.4mm;padding-left:4.4mm}}
.row{{display:flex;align-items:center;gap:1.4mm;font:600 13pt/1 Oswald;color:{BG};letter-spacing:.01em}}
.row i{{flex:1;border-bottom:.45mm dotted {BG};opacity:.5;transform:translateY(1.2mm)}}
.row s{{text-decoration:none;background:{BG};color:{CREAM};font:600 11pt/1 Oswald;padding:.9mm 1.6mm .8mm}}
.kind{{font:500 6.4pt Oswald;letter-spacing:.13em;color:{INK};margin-top:1.8mm;opacity:.8}}
.desc{{font:italic 400 9.6pt/1.28 'EB Garamond';color:{INK};margin-top:1.2mm;text-wrap:pretty}}
.foot{{top:196mm;left:16mm;right:16mm;text-align:center;font:7.4pt Comm;color:{CREAM};letter-spacing:.03em;
  border-top:.35mm solid {CREAM};padding-top:2.2mm}}
.foot b{{font-family:Oswald;font-weight:600;letter-spacing:.12em;margin-right:1.6mm}}
</style>
<div class="page {lang}">
<svg class="deco a" viewBox="0 0 {W} {H}">
  <defs>{BEE}{HOPS}{BARLEY}{COMB}{BEANS}</defs>
  <circle cx="{CX + 1.6}" cy="{SY + 1.6}" r="{SR}" fill="{INK}"/><circle cx="{CX}" cy="{SY}" r="{SR}" fill="{YEL}"/>
  <circle cx="{CX}" cy="{SY}" r="{SR - 4}" fill="none" stroke="{INK}" stroke-width=".4" stroke-dasharray="1.6 1.4"/>
  <!-- malt + hops fanned out behind both bottles; coffee beans by Dark Horse, honeycomb by Flying Bees -->
  <use href="#barley" {u(-27, -19, -32, 1.3)}/><use href="#barley" {u(27, -19, 32, 1.3)}/>
  <use href="#barley" {u(-36, 0, -62, 1.12)}/><use href="#barley" {u(36, 0, 62, 1.12)}/>
  <use href="#hop" {u(-37, 19, -28, 1.2)}/><use href="#hop" {u(37, 19, 28, 1.2)}/>
  <use href="#bean" {u(-31, 33, -30, 1.05)}/><use href="#bean" {u(-38, 30, 20, .95)}/><use href="#bean" {u(-27, 39, 70, .9)}/>
  <use href="#comb" {u(19, 25, 6, .8)}/>
  <g fill="none" stroke="{CREAM}" stroke-width=".55" stroke-dasharray="1.8 1.5" stroke-linecap="round">
    <path d="M118 77c9 3 15 2 18-3"/><path d="M126 108c5-4 6-10 3-14"/>
  </g>
  <use href="#bee" x="111" y="70" width="14" height="11.5" transform="rotate(-12 118 76)"/>
  <use href="#bee" x="119" y="108" width="12" height="10" transform="rotate(10 125 113)"/>
  <g transform="translate(27 84) rotate(-10)"><path d="{STAR}" transform="translate(1.3 1.3)" fill="{INK}"/><path d="{STAR}" fill="{BEACON}" stroke="{INK}" stroke-width=".45"/>
    <circle r="9.6" fill="none" stroke="{BG}" stroke-width=".35" stroke-dasharray="1.2 1"/></g>
</svg>
<div class="abs lock"><img class="a mark" src="{MARK.as_uri()}" alt="Steersman Brewery"><b class="t">&times;</b><img class="a gv" src="{(A / 'grandma-logo.jpg').as_uri()}" alt="Grandma Vượng's"></div>
<div class="abs a dash"></div>
<h1 class="abs t">{c["h1"]}</h1>
<p class="abs t sub">{c["sub"]}</p>
{bottles}
<div class="abs t badge"><div><b>{PRICE}</b><span>{c["per"]}</span></div></div>
<div class="menu a">{cards.replace('class="beer"', 'class="beer t"')}</div>
<div class="abs t foot"><b>STEERSMAN BREWERY</b>{c["foot"]} &nbsp;&middot;&nbsp; 330ml</div>
</div>
<script>
const m = new URLSearchParams(location.search).get('m'); document.body.className = m;
if (m == 'txt') document.querySelector('.page').insertAdjacentHTML('afterbegin', '<img class="bgimg" src="art.png">');
</script>"""


mm = 72 / 25.4
out = HERE / "output"
shutil.rmtree(out, ignore_errors=True)
out.mkdir()
assets()
pdfs = {l: out / f"Steersman-x-Grandma-Vuong-A5-{W}x{H}mm-{l}.pdf" for l in COPY}
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")  # bundled chromium missing on this machine
    pg = b.new_page(viewport={"width": 560, "height": 794}, device_scale_factor=300 / 96)
    for lang, pdf in pdfs.items():
        page_html = A / f"poster-{lang}.html"
        page_html.write_text(html(lang), encoding="utf-8")
        if lang == "EN":  # the art layer has no text, so one raster serves both languages
            pg.goto(page_html.as_uri() + "?m=art", wait_until="networkidle")
            pg.locator(".page").screenshot(path=str(A / "art.png"))
            Image.open(A / "art.png").convert("RGB").save(A / "art.png")  # opaque: no alpha -> no image soft mask
        pg.goto(page_html.as_uri() + "?m=txt", wait_until="networkidle")
        pg.evaluate("document.fonts.ready")
        pg.emulate_media(media="screen")
        pg.pdf(path=str(pdf), width=f"{W}mm", height=f"{H}mm", print_background=True)
    b.close()

for lang, pdf in pdfs.items():
    doc = fitz.open(pdf)
    assert len(doc) == 1, len(doc)  # a too-long text would spill onto page 2
    p = doc[0]
    top = p.mediabox.y1  # Chrome rounds the page; pin exact A5 from the top-left (print-shop rule)
    p.set_mediabox(fitz.Rect(0, top - H * mm, W * mm, top))
    assert (round(p.rect.width / mm, 2), round(p.rect.height / mm, 2)) == (W, H), p.rect
    txt = " ".join(p.get_text().split())
    want = {"EN": ("CRAFT BEER", "The perfect pairing for artisan bánh mì & charcuterie", "BOTTLE"),
            "VI": ("Kết hợp hoàn hảo với bánh mì thủ công & thịt nguội", "CHAI", "Sài Gòn")}[lang]
    assert all(s in txt for s in want + ("DARK HORSE", "FLYING BEES", "100k", "5.2%", "4.9%")), txt
    for blk in p.get_text("blocks"):  # shop rule: text >= 5 mm inside the trim
        assert min(blk[0], blk[1], p.rect.width - blk[2], p.rect.height - blk[3]) >= 5 * mm, blk
    soft = [x for x in range(1, doc.xref_length()) if "/SMask" in doc.xref_object(x) or "/S /Luminosity" in doc.xref_object(x)]
    assert not soft and not any(im[1] for im in p.get_images(full=True)), f"soft mask {soft}"  # phone viewers -> dark boxes
    doc.saveIncr()
    p.get_pixmap(dpi=150).pil_save(out / f"Steersman-x-Grandma-Vuong-A5-{lang}.jpg", quality=92)
    print(lang, "ok")
