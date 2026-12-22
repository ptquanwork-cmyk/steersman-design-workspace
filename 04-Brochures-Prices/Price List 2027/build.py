"""Steersman 2027 price list, one A4 landscape sheet per region (brief: client chat 2026-12-07, "simple graphic like" HoD's 2027 list).
Run: py -3.12 build.py  -> output/Steersman-Price-List-2027-<Region>.pdf (exact 297x210, no bleed) + .png
"""
from pathlib import Path

import fitz
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
ROOT = HERE.parent
KITD = ROOT / "../01-Elements/Package to understand Steerman/Steersman-Marketing-Brand-Kit-2026-10-06"
FONT = KITD / "09-Fonts-and-Logos/Fonts/Core"
LOGO = KITD / "09-Fonts-and-Logos/Logos"
A, OUT = HERE / "assets", HERE / "output"
ANCHOR, BEACON, HORIZON, CANVAS = "#051C2C", "#FED141", "#003C71", "#F5E1A4"

# name, style EN, style VI (brochure content.json), ABV (newest label; Dark Horse 5.2% = real bottle 26/11), IBU, image
BEER = [
    ("Flying Bees", "Honey Ale", "Bia ale mật ong", "4.9", 13, "flying-bees"),
    ("Dark Horse", "Brown Ale", "Bia brown ale", "5.2", 25, "dark-horse"),
    ("Hoppy Monster", "Session IPA", "Bia session IPA", "6.0", 45, "hoppy-monster"),
    ("Space Pirate", "Lager", "Bia lager", "4.2", 20, "space-pirate"),
]
SODA = [
    ("Mango", "Hard Soda", "Soda xoài chín có cồn", "4.9", None, "mango"),
    ("Pink Guava", "Hard Soda", "Soda ổi hồng có cồn", "4.9", None, "pink-guava"),
    ("Peach", "Hard Soda", "Soda đào tươi có cồn", "5.0", None, "peach"),
    ("Tropical Punch", "Hard Soda", "Soda trái cây nhiệt đới có cồn", "6.5", None, "tropical-punch"),
]
# client table 2027 (bottle/can, keg), same row order as BEER + SODA
PRICES = {
    ("Saigon", "Sài Gòn"): [(45000, 1800000), (45000, 1800000), (48000, 2000000), (48000, 2000000),
                            (33000, 1500000), (36000, 1650000), (36000, 1650000), (39000, 1700000)],
    ("Central", "Miền Trung"): [(47000, 1900000), (47000, 1900000), (50000, 2100000), (50000, 2100000),
                                (35000, 1600000), (38000, 1750000), (38000, 1750000), (41000, 1800000)],
    ("Northern", "Miền Bắc"): [(49000, 2000000), (49000, 2000000), (52000, 2200000), (52000, 2200000),
                               (36000, 1700000), (39000, 1850000), (39000, 1850000), (42000, 1900000)],
}
# client 2026-12-10: same Northern prices, no region pill; file name hides the region too
JOBS = [(f"Steersman-Price-List-2027-{r}", r, vi, p) for (r, vi), p in PRICES.items()]
JOBS.append(("Steersman-Price-List-2027", None, None, PRICES[("Northern", "Miền Bắc")]))
CASE = 24  # ponytail: case = 24 x unit, same rule as the live brochure "Box of 24"


def prep():
    """Reuse the KHUI cut-outs (new labels); Space Pirate isn't there, so crop it from kit 07 the same way."""
    A.mkdir(exist_ok=True)
    for _, _, _, _, _, key in BEER + SODA:
        out = A / f"{key}.png"
        if out.exists():
            continue
        src = ROOT / "../03-Menus/KHUI Menu/assets" / f"{key}.png"
        if src.exists():
            out.write_bytes(src.read_bytes())
            continue
        i = Image.open(KITD / "07-Products-Transparent-8/08-Space-Pirate-Craft-Beer.png").convert("RGBA")
        i.putalpha(i.getchannel("A").point(lambda v: 0 if v < 40 else v))
        i.crop(i.getchannel("A").point(lambda v: 255 if v > 128 else 0).getbbox()).save(out)


def money(v):
    return f"{v:,}"


CSS = f"""
@font-face{{font-family:D;src:url('{(FONT / "BricolageGrotesque-ExtraBold.ttf").as_uri()}');font-weight:800}}
@font-face{{font-family:D;src:url('{(FONT / "BricolageGrotesque-SemiBold.ttf").as_uri()}');font-weight:600}}
@font-face{{font-family:B;src:url('{(FONT / "Commissioner-Regular.ttf").as_uri()}');font-weight:400}}
@font-face{{font-family:B;src:url('{(FONT / "Commissioner-SemiBold.ttf").as_uri()}');font-weight:600}}
@page{{size:297mm 210mm;margin:0}}*{{box-sizing:border-box;margin:0}}
body{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.page{{width:297mm;height:210mm;background:{CANVAS};position:relative;overflow:hidden;display:flex;flex-direction:column;font-family:B;color:{ANCHOR}}}
header{{background:{ANCHOR};height:47mm;flex:none;position:relative;text-align:center;padding-top:6mm;overflow:hidden;border-bottom:1.2mm solid {BEACON}}}
header.noreg{{padding-top:10.5mm}}header .logo{{height:9.5mm;position:relative}}
header .wheel{{position:absolute;width:66mm;top:-10mm}}
header .wl{{left:-16mm}}header .wr{{right:-16mm}}
h1{{font:800 29pt/1 D;color:{BEACON};margin-top:3.4mm;letter-spacing:.4pt;position:relative}}
h2{{font:800 16pt/1 D;color:{CANVAS};margin-top:1.8mm;position:relative}}
.region{{display:inline-block;margin-top:2.8mm;background:{BEACON};color:{ANCHOR};font:600 9pt/1 B;padding:1.5mm 5.5mm;border-radius:9mm;position:relative;letter-spacing:.2pt}}
.region b{{font-weight:600;text-transform:uppercase;letter-spacing:.8pt}}
.cols,.row{{display:grid;grid-template-columns:17mm 1fr 30mm 40mm 44mm 44mm;align-items:center}}
.thead{{display:flex;background:{HORIZON};color:{CANVAS};height:12mm;flex:none;margin:0 10mm}}
.thead .gap{{width:13mm;flex:none}}.thead .cols{{flex:1}}
.th{{text-align:center;font:800 7.6pt/1.15 D;letter-spacing:.5pt;text-transform:uppercase}}
.th i{{display:block;font:400 6.4pt/1.2 B;font-style:normal;letter-spacing:.2pt;text-transform:none;opacity:.85;margin-top:.5mm}}
.th.l{{text-align:left}}
main{{flex:1;margin:0 10mm;display:flex;flex-direction:column;gap:2mm;padding:2mm 0 2.5mm}}
.group{{flex:1 1 0;min-height:0;display:flex}}
.tag{{width:13mm;flex:none;display:flex;align-items:center;justify-content:center;writing-mode:vertical-rl;transform:rotate(180deg);text-align:center}}
.tag b{{font:800 10.5pt/1 D;letter-spacing:1.6pt;text-transform:uppercase}}.tag i{{font:600 6.6pt/1 B;font-style:normal;letter-spacing:.6pt;margin-left:1.4mm;text-transform:uppercase}}
.beer .tag{{background:{ANCHOR};color:{BEACON}}}.soda .tag{{background:{HORIZON};color:{CANVAS}}}
.rows{{flex:1;display:flex;flex-direction:column}}
.row{{flex:1 1 0;min-height:0;border-bottom:.3mm solid rgba(5,28,44,.22)}}.row:last-child{{border-bottom:0}}
.row .img{{display:flex;align-items:center;justify-content:center}}
.row img{{height:15.5mm;width:14mm;object-fit:contain}}
.name b{{display:block;font:800 13.5pt/1 D;text-transform:uppercase;letter-spacing:.3pt}}
.name i{{display:block;font:400 7.4pt/1.2 B;font-style:normal;margin-top:.9mm}}
.abv{{text-align:center;font:600 10.5pt/1 D}}.abv s{{text-decoration:none;opacity:.45;margin:0 .6mm}}
.p{{text-align:center;font:800 14pt/1 D;color:{HORIZON}}}
footer{{background:{ANCHOR};color:{CANVAS};height:17mm;flex:none;display:flex;align-items:center;justify-content:space-between;padding:0 12mm;border-top:1.2mm solid {BEACON}}}
footer .vat{{font:600 9pt/1.25 B;color:{BEACON}}}footer .small{{font:400 6.8pt/1.35 B;margin-top:.8mm}}
footer .r{{text-align:right}}footer .tl{{font:800 12pt/1 D;color:{BEACON};letter-spacing:.8pt}}footer .web{{font:600 8pt/1.3 B;margin-top:1mm}}
"""


def rows(items, prices):
    out = []
    for (name, en, vi, abv, ibu, key), (unit, keg) in zip(items, prices):
        out.append(
            f'<div class="row"><div class="img"><img src="{(A / f"{key}.png").as_uri()}"></div>'
            f'<div class="name"><b>{name}</b><i>{en} · {vi}</i></div>'
            f'<div class="abv">{abv}%<s>|</s>{ibu if ibu else "—"}</div>'
            f'<div class="p">{money(unit)}</div><div class="p">{money(unit * CASE)}</div><div class="p">{money(keg)}</div></div>')
    return "".join(out)


def page(region, vi, prices):
    wheel = (LOGO / "Logomark/SVG/5.Logomark_Horizon.svg").as_uri()
    th = ''.join(f'<div class="th{c}">{a}<i>{b}</i></div>' for c, a, b in [
        ("", "", ""), (" l", "Product", "Tên sản phẩm"), ("", "ABV | IBU", "Độ cồn | Độ đắng"),
        ("", "Bottle / Can 330ml", "Chai / Lon 330ml"), ("", "Case 24 × 330ml", "Thùng 24 chai / lon"), ("", "Keg 20L", "Keg 20 lít")])
    return f"""<section class="page">
<header{"" if region else ' class="noreg"'}><img class="wheel wl" src="{wheel}"><img class="wheel wr" src="{wheel}">
<img class="logo" src="{(LOGO / "Logotype/Horizontal Version/SVG/6.Logotype_Horizontal_Canvas.svg").as_uri()}">
<h1>2027 PRODUCT PRICE LIST</h1><h2>BẢNG GIÁ SẢN PHẨM 2027</h2>
{f'<div class="region"><b>For {region} Region</b> &nbsp;|&nbsp; Áp dụng khu vực {vi}</div>' if region else ""}</header>
<div class="thead"><div class="gap"></div><div class="cols">{th}</div></div>
<main><div class="group beer"><div class="tag"><b>Craft Beer</b><i>Bia thủ công</i></div><div class="rows">{rows(BEER, prices[:4])}</div></div>
<div class="group soda"><div class="tag"><b>Hard Soda</b><i>Soda có cồn</i></div><div class="rows">{rows(SODA, prices[4:])}</div></div></main>
<footer><div><p class="vat">All prices in VND, EXCLUDING 10% VAT &nbsp;|&nbsp; Giá tính bằng VND, chưa bao gồm 10% VAT</p>
<p class="small">For adults 18+ only. Please enjoy responsibly. &nbsp;|&nbsp; Chỉ dành cho người từ 18 tuổi. Vui lòng thưởng thức có trách nhiệm.</p></div>
<div class="r"><p class="tl">STEER YOUR OWN LIFE</p><p class="web">steersmanbrewery.com &nbsp;·&nbsp; @steersmanbrewery</p></div></footer>
</section>"""


def main():
    prep()
    OUT.mkdir(exist_ok=True)
    mm = 72 / 25.4
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="chrome")
        pg = b.new_page()
        for stem, region, vi, prices in JOBS:
            f = HERE / f"{stem}.html"
            f.write_text(f"<!doctype html><meta charset=utf-8><style>{CSS}</style>{page(region, vi, prices)}", encoding="utf-8")
            pg.goto(f.as_uri()); pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready")
            pdf = OUT / f"{stem}.pdf"
            pg.pdf(path=pdf, width="297mm", height="210mm", print_background=True)
            d = fitz.open(pdf)
            assert len(d) == 1, (stem, len(d))
            p = d[0]
            top = p.mediabox.y1  # Chrome rounds the page; trim to the exact size (print-shop rule)
            p.set_mediabox(fitz.Rect(0, top - 210 * mm, 297 * mm, top))
            assert (round(p.rect.width / mm, 1), round(p.rect.height / mm, 1)) == (297, 210), p.rect
            text = p.get_text()
            assert ("khu vực" in text) == bool(region), stem
            for unit, keg in prices:  # every client price (and its case total) made it onto the sheet
                assert money(unit) in text and money(keg) in text and money(unit * CASE) in text, (stem, unit, keg)
            p.get_pixmap(dpi=200).save(OUT / f"{stem}.png")
            d.saveIncr()
            print(stem, "ok")
        b.close()


if __name__ == "__main__":
    main()
