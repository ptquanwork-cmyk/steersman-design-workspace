"""Steersman Flying Bees x Vietnom collab poster, exact A5 (148 x 210 mm), price left blank. Run: py -3.12 build.py
v2 (2026-11-27, Jayson): description styled like Vietnom's web menu (sage card, serif + italic, dotted leader),
more detail + origin, beer ingredients drawn behind the bottle, only the 97 Mai Thuc Lan branch.
v3: less text, two posters (EN / VI), bottle centred, menu card across the bottom."""
import math, pathlib, shutil, subprocess, fitz
from PIL import Image, ImageChops

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent
KIT = ROOT / "../01-Elements/Package to understand Steerman/Steersman-Marketing-Brand-Kit-2026-10-06/09-Fonts-and-Logos"
BRONCO = KIT / "Fonts/Legacy/Bronco.ttf"
COMM = KIT / "Fonts/Core/Commissioner-SemiBold.ttf"
MARK = KIT / "Logos/Logomark/SVG/6.Logomark_Canvas.svg"
BOTTLE = ROOT / "Dis poster/output/assets/flying-bees-retouched-v4.png"  # new yellow label, 4.9%
VN_SRC = HERE / "assets/vietnom-source.jpg"  # Vietnom logo on coral, as sent by the client (1350 px square)
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
W, H = 148, 210
CORAL = (236, 99, 91)  # sampled from the Vietnom logo background
CREAM, INK, RED, BEACON = "#FADCC8", "#474342", "#A8232B", "#FED141"
SAGE, SAGE_LINE, GREEN, TEXT = "#DFE4D2", "#AEB79C", "#3F6B47", "#2E2A27"  # Vietnom web menu card
HOP, HOP2, GRAIN, AMBER = "#7DB043", "#A9CE5C", "#F2C14E", "#F09A1A"
A = HERE / "assets"


def assets():
    src = Image.open(VN_SRC).convert("RGB")
    # background: tile the logo-free top band of their artwork (keeps Vietnom's paper texture), mirrored so seams vanish
    band = src.crop((0, 0, 1350, 430)).resize((1748, 557), Image.LANCZOS)
    bg = Image.new("RGB", (1748, 2480), CORAL)
    for i in range(0, 2480, 557):
        bg.paste(band if i // 557 % 2 == 0 else band.transpose(Image.FLIP_TOP_BOTTOM), (0, i))
    bg.save(A / "bg.jpg", quality=92)
    # logo: key out the coral (texture blotches differ <~20, logo colours differ >60), keep original pixels
    logo = src.crop((110, 440, 1290, 960))
    d = ImageChops.difference(logo, Image.new("RGB", logo.size, CORAL)).convert("L")
    alpha = d.point(lambda v: 0 if v < 12 else 255 if v > 30 else (v - 12) * 255 // 18)
    logo.putalpha(alpha)
    logo.crop(alpha.getbbox()).save(A / "vietnom-logo.png")
    b = Image.open(BOTTLE)
    b.crop(b.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()).save(A / "bottle.png")


def hexagon(cx, cy, r):
    return "M" + "L".join(f"{cx + r * math.cos(math.radians(60 * k)):.2f} {cy + r * math.sin(math.radians(60 * k)):.2f}" for k in range(6)) + "Z"


# flat ingredient art in the label's style: thick dark outline, flat fills. Units = mm.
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
    # hop bract = rounded top, pointed tip, drawn top row first so lower bracts overlap like a real cone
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
DIPPER = f"""<g id="dipper"><rect x="-1.1" y="-24" width="2.2" height="20" rx="1.1" fill="#C98B4B" {SW}/>""" + "".join(
    f'<ellipse cx="0" cy="{y}" rx="{rx}" ry="1.5" fill="{AMBER if i % 2 else BEACON}" {SW} stroke-width=".45"/>'
    for i, (y, rx) in enumerate([(-4, 3), (-2, 4), (0, 4.6), (2, 4.6), (4, 4), (6, 3)])) + \
    f'<path d="M-1 7.2c0 3 .2 5.5 1 7.5.8-2 1-4.5 1-7.5z" fill="{AMBER}" {SW} stroke-width=".4"/></g>'


COPY = {  # short copy per version (client: v2 had too much text -> one EN poster, one VI poster)
    "EN": dict(sub="Honey Ale &nbsp;&bull;&nbsp; 4.9% ABV &nbsp;&bull;&nbsp; 13 IBU", sec="BIA &nbsp;/&nbsp; CRAFT BEER",
               kind="HONEY ALE &middot; STEERSMAN BREWERY",
               desc="Brewed with premium honey in Saigon by Steersman, independent since 2019. Light, golden, easy, with a clean honey finish.",
               specs=[("AROMA", "Honey, light fruit"), ("FLAVOR", "Soft malt, honey"), ("BODY", "Light, low bitterness"), ("ABV &middot; IBU", "4.9% &middot; 13")],
               award="CHAIRMAN&rsquo;S SELECTION &middot; ASIA BEER CHAMPIONSHIP 2022"),
    "VI": dict(sub="Ale mật ong &nbsp;&bull;&nbsp; 4.9% &nbsp;&bull;&nbsp; 13 IBU", sec="BIA &nbsp;/&nbsp; BIA THỦ CÔNG",
               kind="ALE MẬT ONG &middot; STEERSMAN BREWERY",
               desc="Ủ cùng mật ong tại Sài Gòn bởi Steersman, nhà bia độc lập từ 2019. Vàng nhẹ, dễ uống, hậu ngọt mật ong.",
               specs=[("HƯƠNG", "Mật ong, trái cây nhẹ"), ("VỊ", "Mạch nha dịu, mật ong"), ("THÂN", "Nhẹ, ít đắng"), ("ĐỘ CỒN &middot; IBU", "4.9% &middot; 13")],
               award="GIẢI CHAIRMAN&rsquo;S SELECTION &middot; ASIA BEER CHAMPIONSHIP 2022"),
}
BH, BT, BX = 87, 65, W / 2   # bottle height / top / centre x (mm): bottle is the centrepiece (v4: bigger)
SY = BT + 42                 # sun centre y
K = 1.14                     # sun + ingredients scaled with the bottle


def html(lang):
    c = COPY[lang]
    bw, bh = Image.open(A / "bottle.png").size
    BW = BH * bw / bh
    specs = "".join(f'<div class="spec"><b>{k}</b><i></i><span>{v}</span></div>' for k, v in c["specs"])
    return f"""<!doctype html><meta charset=utf-8><title>Flying Bees x Vietnom {lang}</title>
<link href="https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,500;0,600;0,700;1,400;1,500&family=Oswald:wght@500;600&family=Patrick+Hand&display=block" rel="stylesheet">
<style>
@font-face{{font-family:Bronco;src:url({BRONCO.as_uri()})}}
@font-face{{font-family:Comm;src:url({COMM.as_uri()})}}
@page{{size:{W}mm {H}mm;margin:0}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.page{{width:{W}mm;height:{H}mm;position:relative;overflow:hidden;background:url({(A / 'bg.jpg').as_uri()}) 0 0/100% 100%;color:{INK}}}
.abs{{position:absolute}}
svg.deco{{position:absolute;inset:0;width:{W}mm;height:{H}mm}}
.lock{{top:8mm;left:0;right:0;display:flex;align-items:center;justify-content:center;gap:4.5mm}}
.lock .mark{{width:21mm}} .lock .vn{{width:58mm}}
.lock b{{font:400 22pt 'Patrick Hand';color:{CREAM}}}
.dash{{top:36.5mm;left:22mm;right:22mm;border-top:.5mm dashed {CREAM};opacity:.8}}
h1{{top:39.5mm;left:0;right:0;text-align:center;font:400 52pt/1 Bronco;letter-spacing:.02em;color:{CREAM};
  text-shadow:.3mm .3mm 0 #F2A08F,.6mm .6mm 0 {INK},.9mm .9mm 0 {INK},1.2mm 1.2mm 0 {INK},1.5mm 1.5mm 0 {INK},1.8mm 1.8mm 0 {INK}}}
.sub{{top:57.5mm;left:0;right:0;text-align:center;font:400 13pt 'Patrick Hand';color:{RED};letter-spacing:.03em}}
.bottle{{top:{BT}mm;left:{BX - BW / 2:.2f}mm;width:{BW:.2f}mm;height:{BH}mm;filter:drop-shadow(1.3mm 1.3mm 0 rgba(71,67,66,.55))}}
/* menu card = Vietnom web menu (The Menews) */
.menu{{top:155mm;left:8mm;right:8mm;height:37mm;background:{SAGE};border:.3mm solid {SAGE_LINE};box-shadow:1.2mm 1.2mm 0 {INK};
  padding:2.6mm 4.2mm 0;color:{TEXT};font-family:'EB Garamond';display:grid;grid-template-columns:1.25fr 1fr;grid-template-rows:auto 1fr;column-gap:4.5mm}}
.menu .rule{{grid-column:1/-1;border-top:.35mm solid {SAGE_LINE};border-bottom:.35mm solid {SAGE_LINE};height:.9mm}}
.menu h2{{font:600 8.5pt Oswald;letter-spacing:.12em;color:{GREEN};margin:2mm 0 1.6mm}}
.item{{display:flex;align-items:baseline;gap:1.4mm;font:600 12.5pt/1 'EB Garamond'}}
.item i{{flex:1;border-bottom:.45mm dotted {TEXT};transform:translateY(-.8mm);opacity:.7}}
.item s{{width:13mm;text-decoration:none}}  /* price slot, left blank on purpose */
.kind{{font:500 6.4pt Oswald;letter-spacing:.13em;color:{GREEN};margin-top:1.1mm}}
.desc{{font:italic 400 9.3pt/1.3 'EB Garamond';margin-top:1.4mm;text-wrap:pretty}}
.right{{border-left:.3mm solid {SAGE_LINE};padding-left:4.5mm;padding-top:4.2mm;margin-bottom:2.6mm}}
.spec{{display:flex;align-items:baseline;gap:1.4mm;font:500 9pt/1.2 'EB Garamond';margin-bottom:1.5mm}}
.spec b{{font:500 6.4pt Oswald;letter-spacing:.1em;color:{GREEN};white-space:nowrap}}
.spec i{{flex:1;border-bottom:.35mm dotted {TEXT};opacity:.45;min-width:2mm;transform:translateY(-.6mm)}}
.spec span{{text-align:right;white-space:nowrap}}
.award{{margin-top:2.2mm;display:flex;align-items:center;gap:1.6mm;font:500 5.6pt/1.3 Oswald;letter-spacing:.06em;color:{GREEN}}}
.award em{{flex:none;width:4.6mm;height:4.6mm;border-radius:50%;background:{BEACON};border:.35mm solid {INK};display:grid;place-items:center;
  font:700 5.5pt 'EB Garamond';color:{INK};font-style:normal}}
.foot{{top:195.8mm;left:16mm;right:16mm;text-align:center;font:7.4pt Comm;color:{CREAM};letter-spacing:.03em;
  border-top:.35mm solid {CREAM};padding-top:2.2mm}}
.foot b{{font-family:Oswald;font-weight:600;letter-spacing:.12em;margin-right:1.6mm}}
</style>
<div class="page">
<svg class="deco" viewBox="0 0 {W} {H}">
  <defs>{BEE}{HOPS}{BARLEY}{COMB}{DIPPER}</defs>
  <g transform="translate({BX} {SY}) scale({K}) translate({-BX} {-SY})">
  <circle cx="{BX + 1.6}" cy="{SY + 1.6}" r="31" fill="{INK}"/><circle cx="{BX}" cy="{SY}" r="31" fill="{BEACON}"/>
  <circle cx="{BX}" cy="{SY}" r="27.5" fill="none" stroke="{INK}" stroke-width=".4" stroke-dasharray="1.6 1.4"/>
  <!-- ingredients fanned out symmetrically behind the bottle: barley + hops (malt & hop), honeycomb + dipper (the honey) -->
  <use href="#barley" transform="translate({BX - 12} {SY - 12}) rotate(-22) scale(1.2)"/>
  <use href="#barley" transform="translate({BX + 12} {SY - 12}) rotate(22) scale(1.2)"/>
  <use href="#barley" transform="translate({BX - 21} {SY + 1}) rotate(-52) scale(1.05)"/>
  <use href="#barley" transform="translate({BX + 21} {SY + 1}) rotate(52) scale(1.05)"/>
  <use href="#hop" transform="translate({BX - 27} {SY + 17}) rotate(-28) scale(1.15)"/>
  <use href="#hop" transform="translate({BX + 27} {SY + 17}) rotate(28) scale(1.15)"/>
  <use href="#comb" transform="translate({BX + 12} {SY + 20}) rotate(6) scale(.85)"/>
  <use href="#dipper" transform="translate({BX - 17} {SY + 30}) rotate(-40) scale(.9)"/>
  </g>
  <g fill="none" stroke="{CREAM}" stroke-width=".55" stroke-dasharray="1.8 1.5" stroke-linecap="round">
    <path d="M119 66c9 3 15 2 18-3"/><path d="M27 90c-6 4-14 3-17-2"/>
  </g>
  <use href="#bee" x="113" y="59" width="14" height="11.5" transform="rotate(-12 120 65)"/>
  <use href="#bee" x="24" y="80" width="13" height="11" transform="rotate(14 30 85)"/>
</svg>
<div class="abs lock"><img class="mark" src="{MARK.as_uri()}" alt="Steersman Brewery"><b>&times;</b><img class="vn" src="{(A / 'vietnom-logo.png').as_uri()}" alt="Vietnom"></div>
<div class="abs dash"></div>
<h1 class="abs">FLYING BEES</h1>
<p class="abs sub">{c['sub']}</p>
<img class="abs bottle" src="{(A / 'bottle.png').as_uri()}" alt="">
<div class="abs menu">
  <div class="rule"></div>
  <div><h2>{c['sec']}</h2>
    <div class="item">Flying Bees (330ml)<i></i><s></s></div>
    <p class="kind">{c['kind']}</p>
    <p class="desc">{c['desc']}</p></div>
  <div class="right">{specs}<div class="award"><em>&#9733;</em><span>{c['award']}</span></div></div>
</div>
<div class="abs foot"><b>VIETNOM</b>97 Mai Thúc Lân, Ngũ Hành Sơn, Đà Nẵng</div>
</div>"""


mm = 72 / 25.4
out = HERE / "output"
shutil.rmtree(out, ignore_errors=True)
(out / "PDF").mkdir(parents=True), (out / "preview").mkdir(parents=True)
assets()
bw, bh = Image.open(A / "bottle.png").size
print("bottle ppi", round(bh / (BH / 25.4)))  # source px / printed inches
for lang in COPY:
    page = A / f"poster-{lang}.html"
    page.write_text(html(lang), encoding="utf-8")
    pdf = out / f"PDF/Steersman-x-Vietnom-Flying-Bees-A5-{W}x{H}mm-{lang}.pdf"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
                    "--virtual-time-budget=15000", f"--print-to-pdf={pdf}", page.as_uri()], check=True, capture_output=True)
    doc = fitz.open(pdf)
    assert len(doc) == 1, (lang, len(doc))  # a too-long text would spill onto page 2
    p = doc[0]
    top = p.mediabox.height  # Chrome rounds the page; pin exact A5 from the top-left
    p.set_mediabox(fitz.Rect(0, top - H * mm, W * mm, top))
    assert (round(p.rect.width / mm, 2), round(p.rect.height / mm, 2)) == (W, H), p.rect
    txt = p.get_text()
    assert "FLYING BEES" in txt and "97 Mai Thúc Lân, Ngũ Hành Sơn, Đà Nẵng" in txt and "Nomnom" not in txt and ("Saigon" in txt) == (lang == "EN"), txt
    fonts = {f[3] for f in p.get_fonts()}
    assert any("Patrick" in f for f in fonts) and "" in fonts, fonts  # web fonts loaded; Chrome embeds variable Garamond/Oswald as unnamed Type3
    for b in p.get_text("blocks"):  # shop rule: text >= 5 mm inside the trim
        assert min(b[0], b[1], p.rect.width - b[2], p.rect.height - b[3]) >= 5 * mm, (lang, b)
    doc.saveIncr()
    p.get_pixmap(dpi=150).save(out / f"preview/preview-{lang}.png")
    print(pdf)
