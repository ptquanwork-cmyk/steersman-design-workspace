# Builds the two A4 Tropical Home craft beer pages: python build.py
import subprocess, pathlib, tempfile, time, fitz
from PIL import Image

O = pathlib.Path(__file__).parent
KIT = O.parent.parent / "01-Elements/Package to understand Steerman/Steersman-Marketing-Brand-Kit-2026-10-06"
TH = pathlib.Path(r"C:\Users\quanp\AppData\Local\Temp\claude\19f917c7d154f0af\5487e001-23ec-4fb6-9cdb-a9ab71230711\images\2.jpg")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
uri = lambda p: pathlib.Path(p).resolve().as_uri()

# Tropical Home logo: supplied as JPG on white. Turn the white into alpha so it sits on the cream page.
if TH.exists():
    im = Image.open(TH).convert("RGB")
    im = im.resize((im.width * 3, im.height * 3), Image.LANCZOS)
    px = []
    for r, g, b in im.get_flattened_data():
        al = min(max((1 - min(r, g, b) / 255 - .06) / .88, 0), 1)  # .06 drops JPEG haze around the marks
        un = lambda c: int(min(max((c / 255 - (1 - al)) / max(al, .01), 0), 1) * 255)
        px.append((un(r), un(g), un(b), int(al * 255)))
    out = Image.new("RGBA", im.size)
    out.putdata(px)
    out.crop(out.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox()).save(O / "tropical-home-logo.png")

# Bottles trimmed to their visible edges, so sizing in CSS is the real bottle size.
BEERS = {
    "bees": ("05-Flying-Bees-Craft-Beer.png", "Flying Bees", "Honey Ale", "Honey · Malt · Easy",
             "Honey and a light fruitiness on the nose. Gentle malt sweetness, then a delicious honey finish.", "#FED141"),
    "horse": ("06-Dark-Horse-Craft-Beer.png", "Dark Horse", "Brown Ale", "Caramel · Toffee · Coffee",
              "Caramel malt with fruity hops. Toffee and coffee notes, medium body and a dry finish.", "#F39A4C"),
    "hoppy": ("07-Hoppy-Monster-Craft-Beer.png", "Hoppy Monster", "Session Ale", "Citrus · Tropical · Clean",
              "A big hop aroma of citrus, grapefruit, lime and tropical fruit. Smooth, with a clean, dry finish.", "#93DE70"),
    "pirate": ("08-Space-Pirate-Craft-Beer.png", "Space Pirate", "Galaxy Hopped Lager", "Tropical · Peach · Smooth",
               "Galaxy hops bring tropical fruit and peach. A smooth, light-bodied lager with fruity hop bitterness.", "#BE93D4"),
}
for k, b in BEERS.items():
    p = Image.open(KIT / "07-Products-Transparent-8" / b[0]).convert("RGBA")
    p.crop(p.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()).save(O / f"bottle-{k}.png")

PRICE = "125,000₫"  # same for all four beers at Tropical Home

def row(k, flip):
    _, name, style, words, desc, color = BEERS[k]
    return f"""<section class="row{' flip' if flip else ''}">
  <div class="stage" style="--c:{color}"><i></i><img class="el" src="element-{k}.png" alt=""><img class="bottle" src="bottle-{k}.png" alt="{name} bottle"></div>
  <div class="copy">
    <h2>{name}</h2>
    <dl><div><dt>Style</dt><dd>{style}</dd></div><div><dt>Size</dt><dd>330 ml</dd></div></dl>
    <p class="words">{words}</p>
    <p class="desc">{desc}</p>
    <p class="price">{PRICE}</p>
  </div>
</section>"""

def page(a, b):
    return f"""<article class="page">
<header>
  <img class="sm" src="{uri(KIT / '09-Fonts-and-Logos/Logos/Logotype/Vertical Version/SVG/3.Logotype_Vertical_Anchor.svg')}" alt="Steersman Brewery">
  <h1>Craft Beer</h1>
  <img class="th" src="tropical-home-logo.png" alt="Tropical Home">
</header>
{row(a, False)}
{row(b, True)}
<footer><b>Steer your own life</b><span>info@steersman-brewery.com</span></footer>
</article>"""

F = KIT / "09-Fonts-and-Logos/Fonts/Core"
html = f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>Steersman x Tropical Home A4</title>
<style>
@font-face{{font-family:Bric;font-weight:800;src:url("{uri(F/'BricolageGrotesque-ExtraBold.ttf')}")}}
@font-face{{font-family:Comm;font-weight:400;src:url("{uri(F/'Commissioner-Regular.ttf')}")}}
@font-face{{font-family:Comm;font-weight:600;src:url("{uri(F/'Commissioner-SemiBold.ttf')}")}}
@font-face{{font-family:Comm;font-weight:700;src:url("{uri(F/'Commissioner-Bold.ttf')}")}}
@page{{size:210mm 297mm;margin:0}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.page{{width:210mm;height:297mm;padding:9mm 13mm 8mm;background:#FFFBF0;color:#051C2C;font-family:Comm;
  display:grid;grid-template-rows:33mm 113mm 113mm 9mm;row-gap:4mm;overflow:hidden;break-after:page}}
header{{display:grid;grid-template-columns:52mm 1fr 52mm;align-items:center;border-bottom:1.2mm solid #FED141;padding-bottom:3mm}}
header .sm{{width:46mm;height:auto;justify-self:start}}
header .th{{height:29mm;justify-self:end}}
h1{{font:800 31pt/1 Bric;text-transform:uppercase;text-align:center;letter-spacing:.01em}}
.row{{display:grid;grid-template-columns:66mm 1fr;column-gap:9mm;align-items:center;min-height:0}}
.row.flip{{grid-template-columns:1fr 66mm}}
.row.flip .stage{{order:2}}
.stage{{position:relative;height:113mm;display:flex;justify-content:center;align-items:flex-end}}
.stage i{{position:absolute;left:0;right:0;bottom:0;height:86%;background:var(--c);border-radius:33mm 33mm 3mm 3mm}}
.stage .el{{position:absolute;left:50%;bottom:2mm;width:78mm;height:auto;transform:translateX(calc(-50% - 2mm))}}
.flip .stage .el{{transform:translateX(calc(-50% + 2mm))}}
.stage .bottle{{position:relative;height:109mm;margin-bottom:3mm;width:auto}}
h2{{font:800 40pt/1.02 Bric;letter-spacing:-.005em}}
dl{{display:flex;gap:9mm;margin:4mm 0 3.5mm;padding:3mm 0;border-block:.35mm solid #051C2C40}}
dt{{font:700 10.5pt/1.2 Comm;letter-spacing:.09em;text-transform:uppercase;color:#003C71}}
dd{{font:600 16pt/1.3 Comm}}
.words{{font:700 17pt/1.3 Comm;color:#003C71;margin-bottom:2.5mm}}
.desc{{font:400 17pt/1.4 Comm;text-wrap:pretty}}
.price{{font:800 27pt/1 Bric;margin-top:5mm;color:#051C2C}}
footer{{display:flex;justify-content:space-between;align-items:center;border-top:.35mm solid #051C2C;font-size:11pt}}
footer b{{font:700 11pt Comm;letter-spacing:.08em;text-transform:uppercase}}
</style>
{page('bees', 'horse')}
{page('hoppy', 'pirate')}
</html>"""
(O / "poster.html").write_text(html, encoding="utf-8")

pdf = O / "Steersman-x-Tropical-Home-Craft-Beer-A4.pdf"
pdf.unlink(missing_ok=True)
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as prof:
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
                    f"--user-data-dir={prof}", f"--print-to-pdf={pdf}", (O / "poster.html").as_uri()], timeout=90)
    for _ in range(60):  # the Windows launcher can return before the print finishes
        if pdf.exists() and pdf.stat().st_size > 1000:
            break
        time.sleep(1)
    time.sleep(1)

doc = fitz.open(pdf)
assert doc.page_count == 2, doc.page_count
for i, pg in enumerate(doc):
    assert abs(pg.rect.width - 595.3) < 2 and abs(pg.rect.height - 841.9) < 2, pg.rect
    pg.get_pixmap(dpi=300).save(O / f"Steersman-x-Tropical-Home-Craft-Beer-A4-page{i+1}.png")
print(sorted({f[3] for pg in doc for f in pg.get_fonts()}))
