"""Union Jack's - Geordie Brown Ale bottle label, 2 options, all vector.

  py -3.12 -I prep.py    # once: logo + traced portrait -> work/
  py -3.12 -I build.py   # -> output/*.svg, *.pdf (exact 64x88 mm), preview PNGs

Die-cut oval 64 x 88 mm (fits the 88 mm label panel of the Steersman 330 ml bottle).
All text is outlined (no fonts needed at the print shop).
"""
import json, re, asyncio
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

HERE = Path(__file__).parent
A, WK, OUT = HERE / "assets", HERE / "work", HERE / "output"
OUT.mkdir(exist_ok=True)
W, H = 64.0, 88.0
CX, CY = W / 2, H / 2
S = 1.25 * 0.85              # client 2026-12-02 "20-25% bigger" (80x110), then 2026-12-15 "15% smaller" -> 68x93.5 mm; artwork drawn in 64x88 units
PW, PH = W * S, H * S
SIZE = f"{PW:g}x{PH:g}mm"
SVG = f'<svg xmlns="http://www.w3.org/2000/svg" width="{PW:g}mm" height="{PH:g}mm" viewBox="0 0 {W:g} {H:g}">'

NAVY, RED, CREAM, WHITE = "#1A237B", "#BD0034", "#F4ECD8", "#FFFFFF"   # navy/red sampled from the UJ logo PDF
def mix(a, b, t):
    a, b = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(a, b))

# ---------- outlined text ----------
class Font:
    def __init__(self, file, **loc):
        self.f = TTFont(A / file)
        self.gs = self.f.getGlyphSet(location=loc or None)
        self.cmap = self.f.getBestCmap()
        self.capH = self.f["OS/2"].sCapHeight
    def _adv(self, s, sc, tr):
        return sum(self.gs[self.cmap[ord(c)]].width for c in s) * sc + tr * (len(s) - 1)
    def text(self, s, cap, x, y, anchor="middle", track=0.0, maxw=None, fill=NAVY):
        """y = baseline, cap = cap height in mm, track in mm. Shrinks to maxw if given."""
        sc = cap / self.capH
        w = self._adv(s, sc, track)
        if maxw and w > maxw:
            sc *= maxw / w; track *= maxw / w; w = maxw
        x0 = {"middle": x - w / 2, "start": x, "end": x - w}[anchor]
        pen = SVGPathPen(self.gs)
        for c in s:
            g = self.gs[self.cmap[ord(c)]]
            g.draw(TransformPen(pen, (sc, 0, 0, -sc, x0, y)))
            x0 += g.width * sc + track
        return f'<path fill="{fill}" d="{pen.getCommands()}"/>', w

COND = Font("Archivo-VF.ttf", wght=800, wdth=62)     # hero: extra-condensed, like the UJ wordmark
SEMI = Font("Archivo-VF.ttf", wght=700, wdth=88)     # bands / tagline
POP = Font("Poppins-SemiBold.ttf")

# ---------- shapes ----------
def ell(inset, dy=0.0):
    rx, ry = CX - inset, CY - inset
    return f"M{CX - rx:.3f},{CY + dy:.3f}a{rx:.3f},{ry:.3f} 0 1,0 {2 * rx:.3f},0a{rx:.3f},{ry:.3f} 0 1,0 {-2 * rx:.3f},0Z"

def band(y_top, y_bot, bow, x0=-2, x1=W + 2):
    """horizontal band whose edges arch up by `bow` mm at the centre."""
    return (f"M{x0},{y_top} Q{CX},{y_top - 2 * bow} {x1},{y_top} L{x1},{y_bot} "
            f"Q{CX},{y_bot - 2 * bow} {x0},{y_bot} Z")

def arc_line(y, bow, inset_x=-2):
    return f"M{inset_x},{y} Q{CX},{y - 2 * bow} {W - inset_x},{y}"

def rays(cx, cy, n, color, r=70):
    import math
    out = []
    for i in range(n):
        a0 = 2 * math.pi * i / n; a1 = a0 + math.pi / n * 0.55
        out.append(f"M{cx},{cy}L{cx + r * math.cos(a0):.2f},{cy + r * math.sin(a0):.2f}"
                   f"L{cx + r * math.cos(a1):.2f},{cy + r * math.sin(a1):.2f}Z")
    return f'<path fill="{color}" d="{"".join(out)}"/>'

# ---------- assets ----------
J = json.load(open(WK / "jack.json"))
LOGO = (WK / "logo.svg").read_text(encoding="utf-8")
LOGO = LOGO[LOGO.index("<svg"):]
LBB = J["logo_bb"]                     # x, y, w, h (pt) of the logo artwork
LPX = J["logo_px"]                     # where that logo sits on the 744 px sketch

def logo(cx, top, width):
    h = width * LBB[3] / LBB[2]
    s = re.sub(r'width="[^"]*" height="[^"]*"', f'x="{cx - width / 2:.3f}" y="{top:.3f}" width="{width:.3f}" height="{h:.3f}" overflow="visible"', LOGO, 1)   # visible: the outer navy/white outline is a stroke outside the bbox
    return s, h

def portrait(cx, logo_cy, bottom, tones):
    """traced sketch. Its (erased) beanie logo is centred under the big vector logo and
    scaled down, so the big logo always covers the hole; scale is set so the sketch's
    cut-off bottom edge ends just under the hero ribbon."""
    hx, hy = LPX["x"] + LPX["w"] / 2, LPX["y"] + LPX["h"] / 2
    k = (bottom - logo_cy) / (J["size"][1] / J["up"] - hy)   # mm per original px
    tx, ty = cx - hx * k, logo_cy - hy * k
    g = [f'<g transform="translate({tx:.3f},{ty:.3f}) scale({k / J["up"]:.6f})">']
    for name in ("base", "light", "mid", "ink"):
        assert not any(p[1] or p[2] for p in J["layers"][name])   # vtracer bw paths are absolute
        d = "".join(p[0] for p in J["layers"][name])
        g.append(f'<path fill="{tones[name]}" d="{d}"/>')
    g.append("</g>")
    return "".join(g)

# ---------- the two options ----------
RT = 54.5                     # hero ribbon top (mm)
LOGO_W, LOGO_TOP = 42.0, 4.6

def label(opt):
    o = [f'<defs><clipPath id="field"><path d="{ell(3.0)}"/></clipPath>'
         f'<clipPath id="above-rib"><rect x="0" y="0" width="{W}" height="{RT + 0.5}"/></clipPath></defs>']
    tones = {"base": CREAM, "light": mix(CREAM, NAVY, 0.16), "mid": mix(CREAM, NAVY, 0.45), "ink": NAVY}
    lg, lh = logo(CX, LOGO_TOP, LOGO_W)
    light = CREAM if opt == 1 else WHITE

    # frame: cream rim (forgiving die-cut) + navy ring (+ option 2: cream keyline)
    o.append(f'<path fill="{CREAM}" d="{ell(0)}"/><path fill="{NAVY}" d="{ell(0.6)}"/>')
    if opt == 2:
        o.append(f'<path fill="none" stroke="{CREAM}" stroke-width="0.3" d="{ell(1.6)}"/>')
    o.append(f'<path fill="{CREAM}" d="{ell(3.0)}"/>')

    o.append('<g clip-path="url(#field)">')
    o.append(f'<g clip-path="url(#above-rib)">{rays(CX, 30, 64, mix(CREAM, NAVY, 0.09))}'
             f'{portrait(CX, LOGO_TOP + lh / 2, RT + 0.9, tones)}</g>')
    o.append(f'<path fill-rule="evenodd" fill="{NAVY}" d="{ell(3.0)} {ell(3.0, 9.0)}"/>')   # top crescent
    if opt == 1:
        o.append(f'<path fill="none" stroke="{RED}" stroke-width="0.35" d="{ell(3.75)}"/>')
        hero, sub_fill = NAVY, CREAM
    else:
        o.append(f'<path fill="{NAVY}" d="{band(RT + 5, 95, 1.0)}"/>')     # navy lower panel
        hero, sub_fill = RED, WHITE
    # hero ribbon: GEORDIE
    o.append(f'<path fill="{hero}" d="{band(RT, 65.0, 1.0)}"/>')
    o.append(f'<path fill="none" stroke="{sub_fill}" stroke-width="0.22" d="{arc_line(RT + 0.85, 1.0)} {arc_line(64.15, 1.0)}"/>')
    o.append(COND.text("GEORDIE", 7.6, CX, 62.6, track=0.35, maxw=44, fill=sub_fill)[0])
    if opt == 1:   # red band: BROWN ALE
        o.append(f'<path fill="{RED}" d="{band(65.0, 70.8, 0.8)}"/>')
        o.append(f'<path fill="none" stroke="{CREAM}" stroke-width="0.22" d="{arc_line(65.75, 0.8)} {arc_line(70.05, 0.8)}"/>')
        o.append(SEMI.text("BROWN ALE", 3.2, CX, 69.5, track=0.55, fill=CREAM)[0])
    o.append("</g>")
    if opt == 2:
        o.append(SEMI.text("BROWN ALE", 3.6, CX, 70.2, track=0.9, fill=CREAM)[0])

    # tagline + numbers
    ink, num = (NAVY, RED) if opt == 1 else (CREAM, CREAM)
    t, w = SEMI.text("A PROPER PUB ALE", 2.0, CX, 74.4, track=0.28, fill=ink); o.append(t)
    for sgn in (-1, 1):
        o.append(f'<path stroke="{RED}" stroke-width="0.4" d="M{CX + sgn * (w / 2 + 0.9):.2f},73.4h{sgn * 1.6}"/>')
    o.append(SEMI.text("ABV 5.5%  •  IBU 25", 1.75, CX, 78.4, track=0.2, fill=num)[0])
    o.append(lg)
    return SVG + "".join(o) + "</svg>"

# ---------- export ----------
async def export(files):
    from playwright.async_api import async_playwright
    import fitz
    async with async_playwright() as p:
        b = await p.chromium.launch(channel="chrome")
        pg = await b.new_page(device_scale_factor=1)
        for f in files:
            html = f'<html><body style="margin:0">{f.read_text(encoding="utf-8")}</body></html>'
            await pg.set_content(html)
            pdf = f.with_suffix(".pdf")
            await pg.pdf(path=str(pdf), width=f"{PW}mm", height=f"{PH}mm", print_background=True,
                         margin=dict(top="0", right="0", bottom="0", left="0"))
            d = fitz.open(pdf)
            top = d[0].mediabox.y1                           # Chrome rounds the page height: trim from the bottom, artwork starts at the top
            d[0].set_mediabox(fitz.Rect(0, top - PH / 25.4 * 72, PW / 25.4 * 72, top))   # exact finished size
            d.save(str(pdf) + ".tmp"); d.close(); Path(str(pdf) + ".tmp").replace(pdf)
            # preview PNG straight from the PDF (proves the PDF is what prints)
            d = fitz.open(pdf); d[0].get_pixmap(dpi=600, alpha=True).save(f.with_suffix(".png")); d.close()
        await b.close()

if __name__ == "__main__":
    files = []
    for opt in (1, 2):
        f = OUT / f"UJ-Geordie-Brown-Ale-Label-Option{opt}-{SIZE}.svg"
        f.write_text(label(opt), encoding="utf-8")
        files.append(f)
    asyncio.run(export(files))
    print("\n".join(str(f) for f in files))
