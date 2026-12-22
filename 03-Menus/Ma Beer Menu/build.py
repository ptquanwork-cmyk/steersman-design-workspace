"""Steersman hard soda page for Mã Beer's drinks menu (styled like their web menu pages, Steersman logo top-right).
v5 (2026-12-03): hero = the newest 330 mL can (was the sailor glass on draft, kept in output/v4-glass-59), fruit behind it.
Run: py -3.12 prep.py (once) then py -3.12 build.py  ->  output/Ma-Beer-Hard-Soda-{VI,EN}-A5-148x210mm.pdf + 1920x2718 PNG
Prices: fill PRICE below and rerun."""
import pathlib
import fitz
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).parent
A = HERE / "assets"
OUT = HERE / "output"
MARK = HERE.parent / "../01-Elements/Package to understand Steerman/Steersman-Marketing-Brand-Kit-2026-10-06/09-Fonts-and-Logos/Logos/Logomark/SVG/6.Logomark_Canvas.svg"
LOGO = HERE.parent / "../01-Elements/Package to understand Steerman/Steersman-Marketing-Brand-Kit-2026-10-06/09-Fonts-and-Logos/Logos/Logotype/Vertical Version/SVG/6.Logotype_Vertical_Canvas.svg"
W, H = 148, 210
BG, CREAM = "#90191A", "#FBEFE2"  # sampled from mabeerdanang.com drinks pages
PRICE = {"pink-guava": "65", "peach": "65"}  # Jayson 2026-12-03: 65k per can (was 59 per glass)  # empty = slot left blank

COPY = {
    "VI": {
        "pink-guava": dict(name="Pink Guava Hard Soda", sub="Soda ổi hồng có cồn · Lon 330ml", abv="4.9%",
                           desc="Soda có cồn từ ổi hồng tươi, hương thơm ngọt như kẹo, vị ổi hồng ngọt dịu, nhiều ga, mát lạnh và dễ uống"),
        "peach": dict(name="Peach Hard Soda", sub="Soda đào có cồn · Lon 330ml", abv="5.0%",
                      desc="Soda có cồn hương đào chín hòa cùng chút cam chanh, vị đào ngọt dịu, thân nhẹ, ga sảng khoái"),
        "unit": "xu / Lon",
    },
    "EN": {
        "pink-guava": dict(name="Pink Guava Hard Soda", sub="Pink guava alcoholic soda · 330ml", abv="4.9%",
                           desc="Brewed with fresh pink guava, candy-sweet aroma, gentle guava sweetness, well carbonated, cold and easy to drink"),
        "peach": dict(name="Peach Hard Soda", sub="Peach alcoholic soda · 330ml", abv="5.0%",
                      desc="Ripe peach with a touch of citrus, gentle peach sweetness, light body and a crisp, refreshing fizz"),
        "unit": "xu / Can",
    },
}

SH, SW = 74, 44  # layout slot (the old glass box, mm): fruit offsets + text column hang off this
GH = 77  # can height mm, bottom-aligned and centred in the slot
gw, gh = Image.open(A / "can-peach.png").size
GW = GH * gw / gh
# fruit behind / around the glass: (element, x, y, width, rotate, z) in mm from the glass box top-left; z<0 = behind
FRUIT = {
    "pink-guava": [("el-guava-1", -14, 8, 30, -30, -2), ("el-guava-4", 22, -6, 30, 20, -2), ("el-guava-0", 20, 10, 34, 12, -1),
                   ("el-guava-2", -16, 22, 34, -14, -1), ("el-guava-5", -14, 62, 22, 0, 1), ("el-guava-3", 30, 60, 28, -18, 1)],
    "peach": [("el-peach-2", 24, -8, 18, 40, -2), ("el-peach-3", -4, -6, 18, -40, -2), ("el-peach-0", -12, 14, 32, -10, -1),
              ("el-peach-5", 20, 20, 34, 14, -1), ("el-peach-6", 30, 63, 22, 0, 1), ("el-peach-1", -19, 52, 27, 10, 1)],
}


def item(key, c, unit, side, top):
    """side='L': glass left, text right (like the ref's first row); 'R' mirrors it."""
    gx = 22 if side == "L" else W - 22 - SW
    els = "".join(
        f'<img class="fx" src="{(A / (f + ".png")).as_uri()}" style="left:{gx + x:.1f}mm;top:{top + y:.1f}mm;width:{w}mm;transform:rotate({r}deg);z-index:{z + 5}">'
        for f, x, y, w, r, z in FRUIT[key])
    p = PRICE[key]
    tx = f"left:{gx + SW + 16:.1f}mm;right:9mm;text-align:left" if side == "L" else f"left:9mm;right:{W - gx + 20:.1f}mm;text-align:right"
    return f"""{els}
<img class="glass" src="{(A / f'can-{key}.png').as_uri()}" style="left:{gx + (SW - GW) / 2:.1f}mm;top:{top + SH - GH}mm;width:{GW:.1f}mm">
<div class="txt" style="{tx};top:{top + 14}mm">
  <h2>{c['name']}</h2><div class="sub">{c['sub']}</div>
  <div class="abv">ABV: {c['abv']}</div>
  <p>{c['desc']}</p>
  <div class="price"><span class="slot">{p}</span>{unit}</div>
</div>"""


def html(lang):
    c = COPY[lang]
    return f"""<!doctype html><meta charset=utf-8><title>Mã Beer x Steersman Hard Soda {lang}</title>
<link href="https://fonts.googleapis.com/css2?family=Mali:wght@400;500;700&display=block" rel="stylesheet">
<style>
@page{{size:{W}mm {H}mm;margin:0}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{-webkit-print-color-adjust:exact;print-color-adjust:exact;background:{BG}}}
.page{{width:{W}mm;height:{H}mm;position:relative;overflow:hidden;background:{BG};color:{CREAM};font-family:Mali}}
.logo{{position:absolute;top:8mm;right:9mm;width:27mm;display:flex;flex-direction:column;align-items:center;gap:2.2mm}}
.logo img{{width:27mm}} .logo .mark{{width:15mm}}
.fx,.glass{{position:absolute}}
.fx{{filter:drop-shadow(.8mm 1.2mm 1.2mm rgba(40,0,0,.45))}}
.glass{{z-index:5;filter:drop-shadow(1.2mm 2mm 2mm rgba(40,0,0,.5))}}
.txt{{position:absolute;z-index:9}}
h2{{font:700 13pt/1.15 Mali;white-space:nowrap}}
.sub{{font:400 9.5pt Mali;opacity:.9;margin-top:.6mm}}
.abv{{font:700 7.5pt Mali;margin-top:2.6mm;letter-spacing:.02em}}
p{{font:400 9.5pt/1.45 Mali;margin-top:2.2mm;text-wrap:pretty}}
.price{{font:700 11pt Mali;margin-top:3mm}}
.slot:empty{{display:inline-block;min-width:9mm}}
</style>
<div class="page">
<div class="logo"><img class="mark" src="{MARK.as_uri()}"><img src="{LOGO.as_uri()}"></div>
{item('pink-guava', c['pink-guava'], c['unit'], 'L', 33)}
{item('peach', c['peach'], c['unit'], 'R', 118)}
</div>"""


def main():
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        pg = b.new_page(viewport={"width": 560, "height": 794}, device_scale_factor=1920 / 559.37)
        for lang in COPY:
            f = HERE / f"menu-{lang}.html"
            f.write_text(html(lang), encoding="utf-8")
            pg.goto(f.as_uri()); pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready")
            base = OUT / f"Ma-Beer-Hard-Soda-{lang}"
            pg.locator(".page").screenshot(path=f"{base}.png")
            pg.pdf(path=f"{base}-A5-148x210mm.pdf", width=f"{W}mm", height=f"{H}mm", print_background=True)
            d = fitz.open(f"{base}-A5-148x210mm.pdf")
            d[0].set_mediabox(fitz.Rect(0, 0, W / 25.4 * 72, H / 25.4 * 72))  # exact A5, see print-shop rule
            assert len(d) == 1; d.saveIncr()
            # A4 = the A5 page placed as vector, scaled 210/148 (A sizes share the ratio)
            a4 = fitz.open(); a4.new_page(width=210 / 25.4 * 72, height=297 / 25.4 * 72).show_pdf_page(a4[0].rect, d, 0)
            a4.save(f"{base}-A4-210x297mm.pdf", garbage=3, deflate=True)
            print(base.name, "A5 + A4", [round(x / 72 * 25.4, 1) for x in a4[0].rect[2:]])
        b.close()


if __name__ == "__main__":
    main()
