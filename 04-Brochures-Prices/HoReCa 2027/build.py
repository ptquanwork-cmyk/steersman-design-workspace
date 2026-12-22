"""HoReCa trifold (A4 landscape, 2 pages) with 2027 keg prices, one per region x EN/VI (client chat 2026-12-15).
Reuses the approved Sep layout (Dis poster/output/build_brochure_v5.py + the VI strings of build_brochure_vi_v2.py)
and patches only: keg price + ABV (from Price List 2027/build.py), new-label product cut-outs, region label, footnote.
Run: py -3.12 build.py  -> Steersman-HoReCa-2027/*.pdf + Steersman-HoReCa-2027.zip (+ preview/*.png for checking)
"""
import ast
import importlib.util
import re
import zipfile
from pathlib import Path

HERE = Path(__file__).parent
WS = HERE.parent
V5 = WS / "../02-Posters/Dis poster/output/build_brochure_v5.py"
VI2 = WS / "../02-Posters/Dis poster/output/build_brochure_vi_v2.py"
DEST, PREV = HERE / "Steersman-HoReCa-2027", HERE / "preview"

spec = importlib.util.spec_from_file_location("pl2027", WS / "Price List 2027/build.py")
pl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pl)
# brochure name -> (abv, keg price per region, cut-out); price list rows are BEER + SODA in PRICES order
ROWS = {}
for i, (name, _, _, abv, _, key) in enumerate(pl.BEER + pl.SODA):
    ROWS[name] = (abv, {r: p[i][1] for (r, _), p in pl.PRICES.items()}, pl.A / f"{key}.png")
BEERS = ["Flying Bees", "Dark Horse", "Space Pirate", "Hoppy Monster"]  # brochure row order
SODAS = ["Mango", "Pink Guava", "Peach", "Tropical Punch"]

REGION = {"Saigon": ("SAIGON REGION", "KHU VỰC SÀI GÒN"),
          "Central": ("CENTRAL REGION", "KHU VỰC MIỀN TRUNG"),
          "Northern": ("NORTHERN REGION", "KHU VỰC MIỀN BẮC")}
LBL = {"EN": "2027 PRICE PER 20L KEG* / {}", "VI": "GIÁ KEG 20L NĂM 2027* / {}"}
FOOT = {"EN": "*2027 prices exclude VAT. Complimentary 2-Tap Kegerator for qualifying partner venues under a continuous keg supply agreement.",
        "VI": "*Giá năm 2027, chưa gồm VAT. Tủ bia 2 vòi miễn phí áp dụng cho đối tác đủ điều kiện theo thỏa thuận cung ứng keg liên tục."}

# VI strings: the T dict literal of build_brochure_vi_v2.py
T = next(ast.literal_eval(n.value) for n in ast.parse(VI2.read_text(encoding="utf-8")).body
         if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "T")


def swap(src, old, new, n=1):
    assert src.count(old) == n, (old, src.count(old))
    return src.replace(old, new)


def source(region):
    s = V5.read_text(encoding="utf-8")
    for short in BEERS + SODAS:
        abv, price, _ = ROWS[short]
        s, k = re.subn(rf"\('({re.escape(short)}[^']*)','[\d.]+',('(?:[^'\\]|\\.)*'),'[\d,]+'\)",
                       lambda m: f"('{m[1]}','{abv}',{m[2]},'{price[region]:,}')", s)
        assert k == 1, short
    s = swap(s, "OUT/'Steersman-HoReCa-English-5-Contacts.pdf'", "PDF", 2)
    s = swap(s, "product_photo(OUT/'Beer-transparent.png',bounds,x,row_y+2.5,22,32)", "imagefit(IMG_B[i],x,row_y+2.5,22,32)")
    s = swap(s, "product_photo(source,bounds,x,row_y+3,24,31)", "imagefit(IMG_S[i],x,row_y+3,24,31)")
    s = swap(s, "para('DRAFT PORTFOLIO / PRICE PER 20L KEG*',", "para(LBL,")
    s = swap(s, "para('PRICE PER 20L KEG*',", "para(LBL,")
    s = swap(s, "para('*Prices exclude VAT. Complimentary 2-Tap Kegerator is available for qualifying partner venues under a continuous keg supply agreement.',", "para(FOOT,")
    s = swap(s, "OUT/f'brochure-english-5contacts-preview-{i+1}.png'", "PREV/f'{PDF.stem}-{i+1}.png'")
    s = swap(s, "p.render(scale=600/72).to_pil().save(OUT/f'Steersman-{side}-English-5-Contacts-600dpi.png',dpi=(600,600),compress_level=6)", "pass")
    s = swap(s, "(OUT/'verified-copy-english-5contacts.txt').write_text(text,encoding='utf-8')", "")
    s = re.sub(r"for s in \[[^\]]*\]:", "for s in CHECKS:", s)
    return s


class Translate(ast.NodeTransformer):
    def visit_Constant(self, node):
        if isinstance(node.value, str) and node.value in T:
            return ast.copy_location(ast.Constant(T[node.value]), node)
        return node


def build(region, lang):
    s = source(region)
    if lang == "VI":  # same type-size tweaks as build_brochure_vi_v2.py
        s = swap(s, "x,y,w,23,WHITE)+4", "x,y,w,20,WHITE)+4")
        s = swap(s, "head('Craft Hard Sodas',x,9,w,22)", "head('Craft Hard Sodas',x,9,w,19)")
        s = swap(s, "x,y,w,11.8,GOLD)", "x,y,w,10.8,GOLD)", 1)
    tree = ast.parse(s)
    if lang == "VI":
        tree = ast.fix_missing_locations(Translate().visit(tree))
    pdf = DEST / f"Steersman-HoReCa-2027-{region}-{lang}.pdf"
    label = REGION[region][lang == "VI"]
    checks = [f"{ROWS[n][1][region]:,} VND" for n in BEERS + SODAS] + [f"{ROWS[n][0]}% ABV" for n in BEERS + SODAS]
    checks += [LBL[lang].format(label), "0934 824 285"]
    exec(compile(tree, str(V5), "exec"), {
        "__file__": str(V5), "__name__": "__main__", "PDF": pdf, "PREV": PREV, "CHECKS": checks,
        "IMG_B": [ROWS[n][2] for n in BEERS], "IMG_S": [ROWS[n][2] for n in SODAS],
        "LBL": LBL[lang].format(label), "FOOT": FOOT[lang]})
    return pdf


if __name__ == "__main__":
    DEST.mkdir(exist_ok=True)
    PREV.mkdir(exist_ok=True)
    pdfs = [build(r, lang) for r in REGION for lang in ("EN", "VI")]
    with zipfile.ZipFile(HERE / f"{DEST.name}.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for p in pdfs:
            z.write(p, f"{DEST.name}/{p.name}")
    print("ok", len(pdfs), "PDFs ->", DEST)
