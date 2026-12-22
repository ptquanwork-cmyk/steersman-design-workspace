"""KHUI x Steersman: A3 menu (7 SKUs, VI+EN) + A5 table talkers Beer / Hard Soda (side 1 VI, side 2 EN).
Brief: Wayne 2026-12-04 ("Table Talker A5 Beer VN-Eng (2slide), Table Talker A5 Hard Soda VN-Eng (2 slide), Menu A3 7 SKUs").
Run: py -3.12 build.py   -> output/*.pdf (exact page size, no bleed) + *.png previews
"""
import importlib.util
from pathlib import Path

import fitz
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
A, OUT, ROOT = HERE / "assets", HERE / "output", HERE.parent
KIT = ROOT / "../01-Elements/Package to understand Steerman/Steersman-Marketing-Brand-Kit-2026-10-06/07-Products-Transparent-8"
CANS = ROOT / "../06-Social-Events/Xmas Carousel 25.12/new-cans"  # newest 330 mL labels (see steersman-new-labels-only)
LOGO = A / "khui-logo.webp"  # client "logo white.png" (Wayne's Drive link), cream on transparent

BG, CREAM, ARCH, ORANGE, MUSTARD = "#2A1A12", "#FFF7E6", "#F6E7CB", "#E2632A", "#F0A830"

# price = Wayne's KiotViet list 2026-12-04 (x1000 VND). ABV: newest label; Dark Horse 5.2% = real bottle photo 26/11 (kit says 4.5%)
BEER = [
    dict(key="flying-bees", src=KIT / "05-Flying-Bees-Craft-Beer.png", name="Flying Bees", style="Honey Ale", abv="4.9%", price=63, c="#F2B731",
         VI="Mật ong & trái cây nhẹ, ngọt mạch nha dịu, thân nhẹ, dễ uống",
         EN="Honey & light fruit, gentle malt sweetness, light and easy"),
    dict(key="dark-horse", src=KIT / "06-Dark-Horse-Craft-Beer.png", name="Dark Horse", style="Brown Ale", abv="5.2%", price=63, c="#E8782A",
         VI="Mạch nha caramel, kẹo bơ & cà phê, thân vừa, hậu vị khô",
         EN="Caramel malt, toffee & coffee notes, dry finish"),
    dict(key="hoppy-monster", src=KIT / "07-Hoppy-Monster-Craft-Beer.png", name="Hoppy Monster", style="Session Ale", abv="6.0%", price=67, c="#6DB33F",
         VI="Cam chanh, bưởi & trái cây nhiệt đới, đắng vừa, hậu vị sạch",
         EN="Citrus, grapefruit & tropical hops, clean dry finish"),
]
SODA = [
    dict(key="tropical-punch", ref="02-Tropical-Punch-Hard-Soda.png", name="Tropical Punch", abv="6.5%", price=56, c="#3D7DBF",
         VI="Vải, chanh dây & dâu tây, ngọt dịu, chua nhẹ", EN="Lychee, passion fruit & strawberry, lightly tart"),
    dict(key="mango", ref="03-Mango-Hard-Soda.png", name="Mango", abv="4.9%", price=48, c="#4C8A4F",
         VI="Xoài chín, thoảng vị chanh, mọng nước, sủi ga", EN="Ripe mango, a hint of lime, juicy & fizzy"),
    dict(key="peach", ref="01-Peach-Hard-Soda.png", name="Peach", abv="5.0%", price=53, c="#D0454C",
         VI="Đào chín, chút cam chanh, thân nhẹ, ga sảng khoái", EN="Ripe peach, a touch of citrus, crisp fizz"),
    dict(key="pink-guava", ref="04-Pink-Guava-Hard-Soda.png", name="Pink Guava", abv="4.9%", price=53, c="#D35DB0",
         VI="Ổi hồng tươi, thơm ngọt như kẹo, mát lạnh, dễ uống", EN="Fresh pink guava, candy-sweet, cold & easy"),
]
TXT = {
    "VI": dict(beer="Bia thủ công", beer_sub="Craft beer Steersman · Chai 330ml", soda="Hard Soda",
               soda_sub="Soda có cồn từ nước ép trái cây thật · Lon 330ml", by="Sản xuất bởi Steersman Brewery"),
    "EN": dict(beer="Craft Beer", beer_sub="Steersman craft beer · 330ml bottle", soda="Hard Soda",
               soda_sub="Alcoholic soda with real fruit juice · 330ml can", by="Brewed by Steersman Brewery"),
}


def prep():
    """Bottles: kit 07 cropped to the glass (drops the faint shadow halo). Cans: newest label graded to kit 07 (Ma Beer v6 look)."""
    spec = importlib.util.spec_from_file_location("mabeer_prep", ROOT / "Ma Beer Menu/prep.py")
    grade = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(grade)
    for p in BEER + SODA:
        out = A / f"{p['key']}.png"
        if out.exists():
            continue
        if "src" in p:
            i = Image.open(p["src"]).convert("RGBA")
            i.putalpha(i.getchannel("A").point(lambda v: 0 if v < 40 else v))
        else:
            i = Image.open(CANS / f"{p['key']}.png").convert("RGBA")
            i.thumbnail((1000, 1000 * 4000 // 1546), Image.LANCZOS)
            ref = Image.open(KIT / p["ref"]).convert("RGBA")
            i = grade.grade(i, ref.crop(ref.getchannel("A").getbbox()))
        i.crop(i.getchannel("A").point(lambda v: 255 if v > 128 else 0).getbbox()).save(out)


def wave(w, amp=1.6, period=16, gap=2.6, sw=1.5):
    """Three parallel 70s stripes (mm units, so the stroke stays round at any width)."""
    h = 2 * amp + 2 * gap + sw + 1
    paths = "".join(
        f'<path d="M{-period} {amp + sw / 2 + .5 + k * gap} q{period / 4} {-amp * 2} {period / 2} 0'
        + f" t{period / 2} 0" * int(w / period * 2 + 4)
        + f'" fill="none" stroke="{c}" stroke-width="{sw}" stroke-linecap="round"/>'
        for k, c in enumerate((ORANGE, MUSTARD, CREAM)))
    return f'<svg class="wave" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">{paths}</svg>'


def item(p, lang):
    notes = f'<p class="note">{p["VI"]}</p><p class="note en">{p["EN"]}</p>' if lang == "BI" else f'<p class="note">{p[lang]}</p>'
    meta = f"{p['style']} · {p['abv']}" if "style" in p else f"{p['abv']} ABV"
    return (f'<div class="item" style="--c:{p["c"]}"><div class="art"><i class="arch"></i><img src="{(A / p["key"]).as_uri()}.png"></div>'
            f'<h3>{p["name"]}</h3><p class="meta">{meta}</p>{notes}<p class="price">{p["price"]}K</p></div>')


def head(title, sub):
    return f'<h2 data-t="{title}">{title}</h2><p class="sub">{sub}</p>'


FONTS = ('<link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:ital,wght@0,400;0,500;0,600;1,400'
         '&family=Fraunces:opsz,wght,SOFT,WONK@9..144,600..900,100,1&display=block&subset=vietnamese" rel="stylesheet">')


def css(w, h, s, beer, soda):
    """s = type/spacing scale (A5 = 1). beer/soda = product art box in mm: (box h, product h, arch w, arch h)."""
    return f"""@page{{size:{w}mm {h}mm;margin:0}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{-webkit-print-color-adjust:exact;print-color-adjust:exact;background:{BG}}}
.page{{width:{w}mm;height:{h}mm;overflow:hidden;position:relative;background:{BG};color:{CREAM};break-after:page;
  font:400 {7.4 * s}pt/1.28 'Be Vietnam Pro',sans-serif;text-align:center;display:flex;flex-direction:column;align-items:center;
  padding:{10 * s}mm {7 * s}mm {7 * s}mm}}
.page:last-child{{break-after:auto}}
.logo{{width:{76 * s}mm;display:block}}
h2,h3,.price{{font-family:Fraunces,serif;font-variation-settings:'SOFT' 100,'WONK' 1}}
h2{{position:relative;font-weight:900;font-size:{25 * s}pt;line-height:1;color:{MUSTARD};text-transform:uppercase;letter-spacing:.01em;margin-top:{5 * s}mm;white-space:nowrap}}
h2::before{{content:attr(data-t);position:absolute;left:{.7 * s}mm;top:{.7 * s}mm;color:{ORANGE};z-index:-1}}
h2{{z-index:0}}
.sub{{font-weight:500;font-size:{7.2 * s}pt;letter-spacing:.08em;text-transform:uppercase;margin-top:{2.4 * s}mm;opacity:.9}}
.row{{display:flex;justify-content:center;gap:{2.5 * s}mm;margin-top:auto;padding-top:{6 * s}mm;width:100%}}
.item{{flex:1 1 0;min-width:0;display:flex;flex-direction:column;align-items:center}}
.art{{position:relative;height:var(--ah);width:100%;display:flex;justify-content:center;align-items:flex-end}}
.arch{{position:absolute;bottom:0;left:50%;transform:translateX(-50%);width:var(--aw);height:var(--archh);background:var(--c);border-radius:50mm 50mm 0 0}}
.arch::after{{content:"";position:absolute;inset:{1.3 * s}mm {1.3 * s}mm 0;background:{ARCH};border-radius:50mm 50mm 0 0}}
.art img{{position:relative;height:var(--ph);margin-bottom:{1.5 * s}mm}}
.shelf{{width:100%;height:{.9 * s}mm;background:{CREAM};border-radius:1mm;margin-top:-{.9 * s}mm;position:relative}}
h3{{font-weight:800;font-size:{12.5 * s}pt;line-height:1.05;margin-top:{3.2 * s}mm}}
.meta{{font-weight:600;font-size:{6.6 * s}pt;letter-spacing:.1em;text-transform:uppercase;color:color-mix(in srgb,var(--c) 70%,white);margin-top:{1.2 * s}mm}}
.note{{text-wrap:balance;margin-top:{1.3 * s}mm;opacity:.88;padding:0 {1 * s}mm}}
.note.en{{font-style:italic;opacity:.65;margin-top:{.8 * s}mm}}
.price{{font-weight:900;font-size:{17 * s}pt;line-height:1;color:{MUSTARD};margin-top:auto;padding-top:{2.2 * s}mm}}
.beer{{--ah:{beer[0]}mm;--ph:{beer[1]}mm;--aw:{beer[2]}mm;--archh:{beer[3]}mm}}
.soda{{--ah:{soda[0]}mm;--ph:{soda[1]}mm;--aw:{soda[2]}mm;--archh:{soda[3]}mm}}
.foot{{margin-top:auto;width:100%;display:flex;flex-direction:column;align-items:center;gap:{2.2 * s}mm}}
.by{{font-weight:500;font-size:{6.4 * s}pt;letter-spacing:.16em;text-transform:uppercase;opacity:.75}}
""" + (".soda h3{white-space:nowrap;font-size:11pt}" if s == 1 else "")  # A5 4-up: "Tropical Punch" wrapped and broke the row


def row(cls, items, lang):
    return f'<div class="row {cls}">{"".join(item(p, lang) for p in items)}</div>'


def talker(kind, lang, w=148):
    t, items = TXT[lang], BEER if kind == "beer" else SODA
    return (f'<section class="page"><img class="logo" src="{LOGO.as_uri()}">{head(t[kind], t[kind + "_sub"])}'
            f'{row(kind, items, lang)}<div class="foot">{wave(w)}<p class="by">{t["by"]}</p></div></section>')


def menu(w=297, s=1.2):
    vi, en = TXT["VI"], TXT["EN"]
    return (f'<section class="page"><img class="logo" src="{LOGO.as_uri()}">'
            f'{head(en["beer"], vi["beer"] + " · Chai / Bottle 330ml")}{row("beer", BEER, "BI")}'
            f'<div style="margin-top:{5 * s}mm">{wave(w)}</div>'
            f'{head(en["soda"], "Soda có cồn từ nước ép trái cây thật · Real fruit juice · Lon / Can 330ml")}{row("soda", SODA, "BI")}'
            f'<div class="foot">{wave(w)}<p class="by">{en["by"]}</p></div></section>')


A5 = dict(s=1, beer=(86, 80, 34, 58), soda=(70, 50, 32, 64))  # cans sit in a tall niche: a can as wide as the arch hides it
DOCS = {  # file stem: (w, h, css kwargs, pages)
    "KHUI-Menu-A3-297x420mm": (297, 420, dict(s=1.2, beer=(96, 88, 44, 64), soda=(82, 62, 46, 76)), [menu()]),
    "KHUI-Table-Talker-Beer-A5-148x210mm": (148, 210, A5, [talker("beer", "VI"), talker("beer", "EN")]),
    "KHUI-Table-Talker-Hard-Soda-A5-148x210mm": (148, 210, A5, [talker("soda", "VI"), talker("soda", "EN")]),
}


def main():
    prep()
    OUT.mkdir(exist_ok=True)
    mm = 72 / 25.4
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="chrome")
        pg = b.new_page()
        for stem, (w, h, kw, pages) in DOCS.items():
            f = HERE / f"{stem}.html"
            f.write_text(f"<!doctype html><meta charset=utf-8>{FONTS}<style>{css(w, h, **kw)}</style>{''.join(pages)}", encoding="utf-8")
            pg.goto(f.as_uri()); pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready")
            pdf = OUT / f"{stem}.pdf"
            pg.pdf(path=pdf, width=f"{w}mm", height=f"{h}mm", print_background=True)
            d = fitz.open(pdf)
            assert len(d) == len(pages), (stem, len(d))
            for n, p in enumerate(d):
                top = p.mediabox.y1  # Chrome rounds the page; keep the top-left, trim to the exact size (print-shop rule)
                p.set_mediabox(fitz.Rect(0, top - h * mm, w * mm, top))
                assert (round(p.rect.width / mm, 1), round(p.rect.height / mm, 1)) == (w, h), p.rect
                side = "" if len(d) == 1 else ["-1-VI", "-2-EN"][n]
                p.get_pixmap(dpi=150 if w > 200 else 220).save(OUT / f"{stem}{side}.png")
            d.saveIncr()
            print(stem, len(d), "page(s)")
        b.close()


if __name__ == "__main__":
    main()
