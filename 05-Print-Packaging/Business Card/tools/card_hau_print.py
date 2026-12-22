# Phan Chi Hau name card, rebuilt 1:1 from the team's Canva design (pages 5-6) as a
# print-ready vector PDF: 90x55 mm trim, 3 mm full-bleed page (no white frame or marks), no raster anywhere.
# Coordinates are pixels measured on the Canva screenshot (574 x 357 px card), mapped to mm.
# Run with Python312 (needs qrcode + PyMuPDF); Chrome does the SVG -> PDF step.
import subprocess
from pathlib import Path

import fitz
import qrcode

ROOT = Path(__file__).resolve().parents[1]
FONT = ROOT / "Package to understand Steerman" / "Bronco.ttf"
# Bronco has no '@'; a static OFL narrow font keeps it TrueType (a variable font would embed as Type3)
AT_FONT = Path(r"C:\Windows\Fonts\LiberationSansNarrow-Bold.ttf")
LOGO = ROOT.parents[1] / "06-Social-Events/Event 10.10/Yeshi-Wayne/assets" / "Steersman-current-round-anchor.svg"
OUT = ROOT / "output" / "pdf" / "Steersman-Name-Card-Phan-Chi-Hau-PRINT.pdf"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
QR_URL = "https://brochure-central.vercel.app/"  # same URL + ECC M as the Canva QR (module-identical)

TRIM_W, TRIM_H, BLEED, SLUG = 90.0, 55.0, 3.0, 0.0  # mm; no slug = full-bleed page, no white frame or marks
PX_W, PX_H = 574.0, 357.0  # card size on the Canva screenshot
BX, BY = BLEED * PX_W / TRIM_W, BLEED * PX_H / TRIM_H  # bleed in px units

INK, GOLD, ICON, DISC, NAVY = "#1B1A1A", "#F9CC3D", "#F9CC3D", "#F9CC3D", "#051C2C"  # F9CC3D = official logo yellow
BACK_BG, LIGHT, LATTICE_BG = "#F9CC3D", "#FCE08C", "#EDBD2F"

# Material Design icon paths (Apache-2.0), 24-unit grid
P_PERSON = "M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z"
P_PHONE = ("M20.01 15.38c-1.23 0-2.42-.2-3.53-.56-.35-.12-.74-.03-1.01.24l-1.57 1.97c-2.83-1.35-5.48-3.9-6.89-6.83"
           "l1.95-1.66c.27-.28.35-.67.24-1.02-.37-1.11-.56-2.3-.56-3.53 0-.54-.45-.99-.99-.99H4.19C3.65 3 3 3.24 3 3.99"
           " 3 13.28 10.73 21 20.01 21c.71 0 .99-.63.99-1.18v-3.45c0-.54-.45-.99-.99-.99z")
P_PIN = "M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7zm0 10.2c-1.77 0-3.2-1.43-3.2-3.2s1.43-3.2 3.2-3.2 3.2 1.43 3.2 3.2-1.43 3.2-3.2 3.2z"


def logo_svg(x, y, size):
    src = LOGO.read_text(encoding="utf-8")
    body = src[src.index("<g"):src.rindex("</svg>")].replace('class="cls-1"', f'fill="{NAVY}"')
    return f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 271.06 271.26">{body}</svg>'


def qr_svg(x, y, size):
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0)
    q.add_data(QR_URL); q.make(fit=True)
    m = q.get_matrix(); n = len(m); s = size / n
    d = []
    for r, row in enumerate(m):
        c = 0
        while c < n:
            if row[c]:
                c0 = c
                while c < n and row[c]:
                    c += 1
                d.append(f"M{x + c0 * s:.3f} {y + r * s:.3f}h{(c - c0) * s:.3f}v{s:.3f}h{-(c - c0) * s:.3f}z")
            else:
                c += 1
    return f'<path fill="#000" d="{"".join(d)}"/>'


def text(s, x, base, cap, width, fill, anchor="start", extra=""):
    # font-size from measured cap height (Bronco capHeight = 0.671 em); textLength pins the measured width
    return (f'<text x="{x}" y="{base}" font-size="{cap / 0.671:.2f}" textLength="{width}" lengthAdjust="spacing" '
            f'text-anchor="{anchor}" fill="{fill}" {extra}>{s}</text>')


def icon(path, x, y, sx, sy, ox, oy):
    return f'<path fill="{ICON}" transform="translate({x} {y}) scale({sx} {sy}) translate({-ox} {-oy})" d="{path}"/>'


def diamond(cx, cy, hw, hh, fill):
    return f'<path fill="{fill}" d="M{cx - hw} {cy}L{cx} {cy - hh}L{cx + hw} {cy}L{cx} {cy + hh}Z"/>'


def front():
    B = f"{-BX} {-BY}"
    # curve runs back along its start tangent into the top bleed so no yellow block shows above the trim
    corner = f"M271 -16L421 3C470 10 545 45 574 95L590 125L{PX_W + BX} 125L{PX_W + BX} {-BY}L271 {-BY}Z"
    return f"""
<defs><linearGradient id="shade" x1="528" y1="0" x2="572" y2="0" gradientUnits="userSpaceOnUse">
 <stop offset="0" stop-color="#C0951F" stop-opacity="0"/><stop offset=".55" stop-color="#C0951F" stop-opacity=".75"/>
 <stop offset="1" stop-color="#C0951F" stop-opacity="0"/></linearGradient></defs>
<rect x="{-BX}" y="{-BY}" width="{PX_W + 2 * BX}" height="{PX_H + 2 * BY}" fill="{INK}"/>
<g transform="translate(0 -3)"><!-- top border removed on request: lift the corner curl to the edge -->
<path fill="#F9CC3D" d="{corner}"/>
<path fill="#B88F1E" d="M421 3C470 10 545 45 574 95L574 89C552 42 488 10 441 3Z"/>
<path fill="#DDAF2A" d="M441 3C488 10 552 42 574 89L574 80C556 40 502 10 462 3Z"/>
<path fill="url(#shade)" d="M528 3L558 3C563 30 568 58 572 86C560 55 546 25 528 3Z"/>
<path fill="{INK}" d="M481 3C522 12 560 44 572 92C566 48 530 14 491 3Z"/></g>
<circle cx="21.3" cy="178.5" r="190" fill="{DISC}"/>
{logo_svg(21.3 - 190, 178.5 - 190, 380)}
{text("STEERSMAN", 280, 162, 40, 228, GOLD)}
<rect x="279" y="186" width="231" height="2" fill="{GOLD}"/>
{diamond(394.5, 187, 7, 7, "#FFFFFF")}
{text("BREWERY", 330, 240, 27, 130, GOLD)}
<g stroke="{GOLD}" stroke-width="1" stroke-dasharray="1 1"><line x1="279" y1="226.5" x2="318" y2="226.5"/><line x1="471" y1="226.5" x2="510" y2="226.5"/></g>
""", B


def back_corner():
    # corner triangle + light band + 3 stripes, top-left; mirrored for bottom-right (Canva's grid texture dropped on request)
    return f"""
<path fill="{LATTICE_BG}" d="M{-BX - 2} {-BY - 2}L53.4 {-BY - 2}L{-BX - 2} 59.7Z"/>
<path fill="{LIGHT}" d="M53.4 {-BY - 2}L61.3 {-BY - 2}L{-BX - 2} 68.9L{-BX - 2} 59.7Z"/>
<rect x="42" y="0" width="131" height="2.4" fill="{LIGHT}"/>
<rect x="38" y="4.8" width="130" height="2.4" fill="{LIGHT}"/>
<rect x="34" y="9.6" width="129" height="2.4" fill="{LIGHT}"/>"""


def chamfer_fill():
    # fill for the panel's cut corners (top-right; mirrored for bottom-left)
    return f"""
<path fill="{LATTICE_BG}" d="M256 36L301 36L301 81Z"/>
<path fill="{LIGHT}" d="M256 36L266 36L301 71L301 81Z"/>"""


def back():
    B = f"{-BX} {-BY}"
    cx, cy = PX_W / 2, PX_H / 2
    # edge-hugging corner shading; ellipse sizes fitted to pixel samples of the Canva back
    vignettes = "".join(
        f'<radialGradient id="v{i}" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" '
        f'gradientTransform="translate({x} {y}) scale({rx} {ry})"><stop offset="0" stop-color="#C9A02A" stop-opacity="{a}"/>'
        f'<stop offset="1" stop-color="#C9A02A" stop-opacity="0"/></radialGradient>'
        for i, (x, y, rx, ry, a) in enumerate([(PX_W, 0, 120, 45, 1), (PX_W, 0, 45, 120, 1), (0, PX_H, 60, 45, .5), (0, PX_H, 45, 90, .5)]))
    return f"""
<defs>{vignettes}</defs>
<rect x="{-BX}" y="{-BY}" width="{PX_W + 2 * BX}" height="{PX_H + 2 * BY}" fill="{BACK_BG}"/>
{"".join(f'<rect x="{-BX}" y="{-BY}" width="{PX_W + 2 * BX}" height="{PX_H + 2 * BY}" fill="url(#v{i})"/>' for i in range(4))}
{back_corner()}
<g transform="rotate(180 {cx} {cy})">{back_corner()}</g>
<path fill="{INK}" d="M36 36L256 36L301 81L301 322L81 322L36 277Z"/>
{chamfer_fill()}
<g transform="rotate(180 168.5 179)">{chamfer_fill()}</g>
{icon(P_PERSON, 57, 68, 1.94, 1.94, 4, 4)}
{text("PHAN CHI HAU", 108, 97, 20, 129, GOLD)}
<rect x="57" y="118" width="225" height="2" fill="{GOLD}"/>
{diamond(169.5, 119, 6.3, 6.3, "#FFFFFF")}
{icon(P_PHONE, 53, 150, 1.5, 1.5, 3, 3)}
{text("0933224171", 97, 171.5, 13, 76, GOLD)}
<rect x="49" y="193.5" width="36" height="23.5" rx="2.2" fill="{ICON}"/>
<path d="M50.5 195.5L67 208L83.5 195.5" fill="none" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>
{text('HAU<tspan font-family="AtFont">@</tspan>STEERSMAN-BREWERY.COM', 97.5, 210, 11, 178.5, GOLD)}
{icon(P_PIN, 49, 238, 1.75, 1.65, 5, 2)}
{text("84 PHAM VIET CHANH STREET, THANH", 96, 248, 11, 194, GOLD)}
{text("MY TAY WARD, HO CHI MINH CITY", 96, 270.5, 11, 168, GOLD)}
{logo_svg(377, 37, 101)}
<rect x="363" y="150" width="128" height="128" fill="#FFFFFF"/>
{qr_svg(371, 158, 112)}
{text("VIEW BROCHURE", 427, 305, 12, 94, "#000000", "middle")}
<rect x="363" y="314.5" width="128" height="2.2" fill="{NAVY}"/>
{diamond(427, 315.6, 5.5, 3.8, NAVY)}
""", B


def page(svg_body):
    vb = f"{-BX} {-BY} {PX_W + 2 * BX} {PX_H + 2 * BY}"
    W, H = TRIM_W + 2 * (BLEED + SLUG), TRIM_H + 2 * (BLEED + SLUG)
    return f"""<div class="pg"><svg width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">
<svg x="{SLUG}" y="{SLUG}" width="{TRIM_W + 2 * BLEED}" height="{TRIM_H + 2 * BLEED}" viewBox="{vb}" preserveAspectRatio="none" overflow="hidden">{svg_body}</svg></svg></div>"""


def build():
    W, H = TRIM_W + 2 * (BLEED + SLUG), TRIM_H + 2 * (BLEED + SLUG)
    html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: Bronco; src: url("{FONT.as_uri()}"); }}
@font-face {{ font-family: AtFont; src: url("{AT_FONT.as_uri()}"); }}
@page {{ size: {W + 1}mm {H + 1}mm; margin: 0; }}
html, body {{ margin: 0; background: #fff; }}
.pg {{ width: {W}mm; height: {H}mm; overflow: hidden; break-after: page; }}
.pg:last-child {{ break-after: auto; }}
svg {{ display: block; }} text {{ font-family: Bronco, Bahnschrift, sans-serif; }}
</style></head><body>{page(front()[0])}{page(back()[0])}</body></html>"""
    src = OUT.with_suffix(".html")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    src.write_text(html, encoding="utf-8")
    tmp = OUT.with_name(OUT.stem + ".tmp.pdf")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
                    "--virtual-time-budget=5000", f"--print-to-pdf={tmp}", src.as_uri()], check=True, capture_output=True)
    doc = fitz.open(tmp)
    assert doc.page_count == 2, doc.page_count
    mm = 72 / 25.4
    for p in doc:  # Chrome rounds page size to whole px, so print 1 mm larger and crop to the exact size
        hp = p.mediabox.height
        p.set_mediabox(fitz.Rect(0, hp - H * mm, W * mm, hp))
        # BleedBox defaults to the MediaBox, which is now exactly the bleed area
        t = (SLUG + BLEED) * mm
        p.set_trimbox(fitz.Rect(t, t, t + TRIM_W * mm, t + TRIM_H * mm))
    doc.set_metadata({"title": "Steersman Name Card - Phan Chi Hau (print)", "author": "Steersman Brewery"})
    doc.save(OUT, garbage=3, deflate=True)
    doc.close(); tmp.unlink()
    # sanity: vector only, Bronco embedded
    d = fitz.open(OUT)
    for p in d:
        assert not p.get_images(), "raster image found"
        assert all(f[2] != "Type3" for f in p.get_fonts()), "Type3 font found"
    print("fonts:", sorted({f[3] for p in d for f in p.get_fonts()}))
    print(OUT)


if __name__ == "__main__":
    build()
