"""Bar-wall food posters, A2 (420 x 594 mm), one PDF per dish. Real photos only. Run: py -3.12 build.py"""
import pathlib, shutil, subprocess, fitz
from PIL import Image

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent
SRC = ROOT / "../01-Elements/Food Photos - Menu 2026 October"
KIT = ROOT / "../01-Elements/Package to understand Steerman/Steersman-Marketing-Brand-Kit-2026-10-06/09-Fonts-and-Logos"
BRONCO = KIT / "Fonts/Legacy/Bronco.ttf"  # the Steersman display font; no ’ or · glyphs, so copy uses ' and a CSS diamond
LOGO = KIT / "Logos/Logomark/SVG/4.Logomark_Beacon.svg"  # round badge: less text than the logotype, dish name leads
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PRINT, PREVIEW = HERE / "output/PDF", HERE / "output/preview"  # PDF/ = print files only (shop rule)
W, H = 420, 594                      # mm, exact A2 - print shop rejects anything else
Z = W / 210                          # layout below is drawn in A4 mm; A2 is exactly x2
BOX_W, BOX_H, CY = 190, 118, 190     # photo fits inside this box, centred on CY (A4 mm from top)
LOGO_TOP, LOGO_D = 14, 30
BEACON, CANVAS = "#FED141", "#F5E1A4"

DISHES = [  # (file slug, cream line or "", gold line, source photo)
    ("1-Captains-Fried-Karaage-Bites", "Captain's Fried", "Karaage Bites", "Main - Fried Karaage - Feaster"),
    ("2-Sausage-Platter", "Sausage", "Platter", "Main - Sausage Platter"),
    ("3-Crispy-French-Fries", "Crispy", "French Fries", "Snack - Potato Fries"),
    ("4-Tater-Tots", "", "Tater Tots", "Snack - Tater Tots"),
    ("5-Smoked-String-Cheese", "Smoked", "String Cheese", "Snack - Smoked String Cheese"),
]


def trim(stem):
    """Crop the transparent margin; drop the near-invisible alpha haze (<=8) the cut-outs carry. Pixels untouched."""
    dst = HERE / "assets" / f"{stem}.png"
    if not dst.exists():
        dst.parent.mkdir(exist_ok=True)
        im = Image.open(SRC / f"{stem}.png").convert("RGBA")
        a = im.getchannel("A").point(lambda v: 0 if v <= 8 else v)
        im.putalpha(a)
        im.crop(a.getbbox()).save(dst, optimize=True)
    return dst


def page(l1, l2, stem):
    img = trim(stem)
    pw, ph = Image.open(img).size
    s = min(BOX_W / pw, BOX_H / ph)
    w, h = pw * s, ph * s
    name_top = LOGO_TOP + LOGO_D
    name_h = CY - h / 2 - 4 - name_top  # name is centred between the logo and the top of the photo
    cream = f"<span>{l1}</span>" if l1 else ""
    return f"""<article class="page"><div class="art">
  <div class="frame"></div>
  <img class="logo" src="{LOGO.as_uri()}" alt="Steersman Brewery">
  <h1 style="top:{name_top}mm;height:{name_h:.1f}mm">{cream}<span class="hi">{l2}</span></h1>
  <i class="shadow" style="top:{CY + h / 2 - 7:.1f}mm;width:{w * .92:.1f}mm"></i>
  <img class="dish" src="{img.as_uri()}" style="width:{w:.2f}mm;height:{h:.2f}mm;top:{CY - h / 2:.2f}mm" alt="">
  <p class="tag">Good Food<b></b>Cold Beer</p>
</div></article>""", pw / (w * Z / 25.4)


CSS = f"""
@font-face{{font-family:Bronco;src:url({BRONCO.as_uri()})}}
@page{{size:{W}mm {H}mm;margin:0}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.page{{width:{W}mm;height:{H}mm;overflow:hidden}}
.art{{zoom:{Z};width:210mm;height:297mm;position:relative;overflow:hidden;text-align:center;font-family:Bronco;
  background:radial-gradient(ellipse 120mm 95mm at 50% {CY}mm,#241C13 0%,#100C08 50%,#000 85%),#000}}
.frame{{position:absolute;inset:8mm;border:.35mm solid {BEACON};opacity:.75}}
.logo{{position:absolute;top:{LOGO_TOP}mm;left:{(210 - LOGO_D) / 2}mm;width:{LOGO_D}mm;height:{LOGO_D}mm}}
h1{{position:absolute;left:0;right:0;display:flex;flex-direction:column;justify-content:center;
  font-weight:400;font-size:92pt;line-height:.92;text-transform:uppercase;letter-spacing:.02em}}
h1 span{{color:{CANVAS}}} h1 .hi{{color:{BEACON}}}
.shadow{{position:absolute;left:50%;height:20mm;transform:translate(-50%,-50%);
  background:radial-gradient(closest-side,rgba(0,0,0,.6),rgba(0,0,0,0))}}
.dish{{position:absolute;left:50%;transform:translateX(-50%)}}
.tag{{position:absolute;bottom:19mm;left:0;right:0;display:flex;align-items:center;justify-content:center;gap:5mm;
  font-size:20pt;letter-spacing:.14em;text-transform:uppercase;color:{CANVAS}}}
.tag b{{width:2.2mm;height:2.2mm;background:{BEACON};transform:rotate(45deg)}}
.tag::before,.tag::after{{content:"";width:16mm;height:.3mm;background:{BEACON};opacity:.75}}
"""

mm = 72 / 25.4
shutil.rmtree(HERE / "output", ignore_errors=True)  # old A4 set is superseded; never mix sizes in the print folder
PRINT.mkdir(parents=True), PREVIEW.mkdir(parents=True)
previews = []
for slug, l1, l2, stem in DISHES:
    body, ppi = page(l1, l2, stem)
    assert ppi >= 140, (slug, ppi)  # ~150 ppi is the large-format norm for a poster read from a metre away
    html = HERE / "assets" / f"{slug}.html"
    html.write_text(f"<!doctype html><meta charset=utf-8><title>{l1} {l2}</title><style>{CSS}</style>{body}", encoding="utf-8")
    pdf = PRINT / f"Steersman-Bar-Poster-A2-{W}x{H}mm-{slug}.pdf"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
                    "--virtual-time-budget=8000", f"--print-to-pdf={pdf}", html.as_uri()], check=True, capture_output=True)
    doc = fitz.open(pdf)
    assert len(doc) == 1, (slug, len(doc))
    p = doc[0]
    top = p.mediabox.height  # Chrome rounds its page to ~0.1 mm; pin it to exact A2 from the top-left
    p.set_mediabox(fitz.Rect(0, top - H * mm, W * mm, top))
    assert (round(p.rect.width / mm, 2), round(p.rect.height / mm, 2)) == (W, H), p.rect
    txt = "".join(p.get_text().split()).upper()  # letter-spaced tagline extracts as "C O L D"
    assert (l1 + l2).replace(" ", "").upper() in txt and "COLDBEER" in txt, txt
    # safe zone: every text line and the frame >= 5 mm inside the trim
    for b in p.get_text("blocks"):
        assert min(b[0], b[1], p.rect.width - b[2], p.rect.height - b[3]) >= 5 * mm, (slug, b)
    doc.saveIncr()
    png = PREVIEW / f"preview-{slug}.png"
    p.get_pixmap(dpi=55).save(png)
    previews.append(Image.open(png))
    print(slug, f"{round(ppi)} ppi", round(p.rect.width / mm, 2), "x", round(p.rect.height / mm, 2), "mm")

# wall preview: the posters side by side (not a print file)
gap = 30
sheet = Image.new("RGB", (sum(i.width for i in previews) + gap * (len(previews) + 1), previews[0].height + gap * 2), "#3a2a20")
for n, im in enumerate(previews):
    sheet.paste(im, (gap + n * (im.width + gap), gap))
sheet.save(PREVIEW / "preview-all.jpg", quality=88)
