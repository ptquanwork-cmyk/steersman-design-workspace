"""Steersman x A6 Garden (Hoi An): plain white menu-update stickers, one per flavour, 175 x 13 mm, set like one more entry in their A4 drink list. Run: py -3.12 build.py
Client 2026-12-23: white, the menu's own font, "Steersman Peach Hard Soda / ABV / can / 330ml / price", entry about 0.8 cm tall. One sticker per flavour so the gap between entries is set when sticking.
Font match by letter shape = Rubik Medium (bold names) + Inter Regular (can / 330ml / price); columns, sizes and 5.2 mm line pitch measured on the photo.
Price in thousands, e.g. "85"; None leaves the price column empty to write in by hand."""
import pathlib, fitz
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
A, OUT = HERE / "assets", HERE / "output"
W, H, B, R, mm = 175, 13, 2, 1.5, 72 / 25.4      # B = mm rendered past the trim then cropped off (Chrome rounds page sizes); R = corner radius for the cutter
X, TOPS = 24.5, (94.4, 107.5)                    # preview only: where the two stickers sit on the A4 page, mm
NAME, UNIT, VOL, PRICE = 28.6, 110.1, 148.5, 195.55            # their column edges on the page, mm (PRICE = right edge)
BASE = 5.13, 10.33                               # baselines on the sticker, mm
SODAS = [("Peach", "5.0%", None), ("Pink Guava", "4.9%", None)]   # client's pick 2026-12-23 11:42; ABV = what the new cans print
MENU = {"Heart of Darkness Pale Ale": ("b", 51.33), "ABV 4.2%": ("b", 18.1), "glass": ("", 9.84), "330ml": ("", 11.8)}   # widths on the photo, mm


def html(name, abv, price):
    t = lambda x, y, s, c="": f'<text x="{x - X + B:.2f}" y="{y + B:.2f}" class="{c}">{s}</text>'
    rows = t(NAME, BASE[0], f"Steersman {name} Hard Soda", "b") + t(NAME, BASE[1], f"ABV {abv}", "b") + t(UNIT, BASE[0], "can") + t(VOL, BASE[0], "330ml") + (t(PRICE, BASE[0], price, "r") if price else "")
    return f"""<!doctype html><meta charset=utf-8><link href="https://fonts.googleapis.com/css2?family=Rubik:wght@500&family=Inter:wght@400&display=block" rel="stylesheet">
<style>@page{{size:{W + 2 * B}mm {H + 2 * B}mm;margin:0}} body{{margin:0}} svg{{display:block;width:{W + 2 * B}mm;height:{H + 2 * B}mm}}
text{{font:400 4.1px Inter;fill:#111}} .b{{font:500 4.15px Rubik;word-spacing:-.25px}} .r{{text-anchor:end}}</style>
<svg viewBox="0 0 {W + 2 * B} {H + 2 * B}">{rows}</svg>"""


def finish(pdf, soda):
    d = fitz.open(pdf); assert len(d) == 1, len(d)
    p = d[0]; top = p.mediabox.y1
    p.set_mediabox(fitz.Rect(B * mm, top - (B + H) * mm, (B + W) * mm, top - B * mm))      # exact finished size, print-shop rule
    assert (round(p.rect.width / mm, 2), round(p.rect.height / mm, 2)) == (W, H), p.rect
    t = " ".join(p.get_text().split()); assert all(v in t for v in soda if v) and "can" in t and "330ml" in t, t
    assert p.search_for("Hard Soda")[0].x1 < (UNIT - X - 4) * mm                           # name stays clear of the "can" column
    im = p.get_pixmap(dpi=600).pil_image().convert("RGB"); k = 600 / 25.4
    x0, y0, x1, y1 = (v / k for v in ImageChops.invert(im.convert("L")).point(lambda v: 255 * (v > 60)).getbbox())
    print(f"ink {y1 - y0:.2f} mm tall, margins top {y0:.2f} bottom {H - y1:.2f} left {x0:.2f}")
    assert min(y0, H - y1) >= 2.2 and x0 >= 4 and W - x1 >= 3.9 and 7.8 <= y1 - y0 <= 8.6   # client: entry about 0.8 cm tall
    d.saveIncr()
    return im


def mockup(ims, dst):
    """Stickers on the client's own photo (flattened to A4 at 5 px/mm), lit like the paper around them."""
    s, z = 5, 3
    raw = Image.open(A / "a6-craft-beer-page-flat.png").convert("RGB"); pg = raw.resize((raw.width * z, raw.height * z), Image.LANCZOS)
    blank = pg.filter(ImageFilter.GaussianBlur(25)).point(lambda v: min(255, int(v * 1.02)))   # paper light, taken from the empty band before anything is pasted
    for im, top in zip(ims, TOPS):
        x, y, w, h = (round(v * s * z) for v in (X, top, W, H)); box = (x, y, x + w, y + h)
        m = Image.new("L", pg.size); ImageDraw.Draw(m).rounded_rectangle(box, R * s * z, fill=255)
        light = blank.crop((x, round(101 * s * z), x + w, round(101 * s * z) + h))
        pg.paste((165, 165, 165), (1, 1), m.filter(ImageFilter.GaussianBlur(2)).point(lambda v: v // 2))
        pg.paste(ImageChops.multiply(im.resize((w, h), Image.LANCZOS), light), (x, y), m.crop(box))
    pg.crop((0, 0, 210 * s * z, 215 * s * z)).save(dst, quality=92)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True); page = A / "sticker-white.html"; ims = []
    with sync_playwright() as pw:
        br = pw.chromium.launch(channel="chrome"); pg = br.new_page()
        for soda in SODAS:
            stem = OUT / f"Steersman-x-A6-Garden-Sticker-White-{soda[0].replace(' ', '-')}-{W}x{H}mm"
            page.write_text(html(*soda), encoding="utf-8"); pg.goto(page.as_uri(), wait_until="networkidle"); pg.evaluate("document.fonts.ready")
            assert pg.evaluate("['Rubik','Inter'].every(n=>[...document.fonts].some(f=>f.family.includes(n)&&f.status=='loaded'))"), "menu fonts did not load (needs internet)"
            if not ims:                                                                    # calibration: the menu's own words must come out as wide as on the photo
                for s, (c, want) in MENU.items():
                    got = pg.evaluate("([t,c])=>{const s=document.querySelector('svg'),e=document.createElementNS('http://www.w3.org/2000/svg','text');e.textContent=t;e.setAttribute('class',c);s.append(e);const w=e.getComputedTextLength();e.remove();return w}", [s, c])
                    print(f"{s}: {got:.2f} mm, photo {want}"); assert abs(got / want - 1) < .05, s
            pg.pdf(path=f"{stem}.pdf", width=f"{W + 2 * B}mm", height=f"{H + 2 * B}mm", print_background=True)
            ims.append(finish(f"{stem}.pdf", soda)); ims[-1].save(f"{stem}.png", dpi=(600, 600))
        br.close()
    mockup(ims, OUT / "Preview-on-A6-menu.jpg"); print("ok")
