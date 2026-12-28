"""Cap'n Jack's Geordie Brown Ale table talker for Union Jack's, exact A5 (148 x 210 mm), page 1 EN / page 2 VI.
Run: py -3.12 build.py [Bottle|Draft]
v2, customer 2026-12-28: "concept is fine but change the name, tag line and Jack with the same branding as the beer bottle" ->
Jack (with the UJ badge on his hat) + the label's own name ribbons + A PROPER PUB ALE in both languages. No Steersman branding.
Artwork, outlined type and PDF export come from the bottle-label project; the bottle is its mockup photo, so after a
label change run build_ref.py 3 + mockup.py 3 there first. Bottle/pint are cut with a vector clip, not alpha: no soft mask in the PDF.
Draft: plain AI pint (assets/pint-src.png) with the bottle label, minus its date panel, on the glass."""
import asyncio, base64, io, re, shutil, sys
from pathlib import Path
import fitz, numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion, binary_fill_holes, gaussian_filter
from skimage.measure import approximate_polygon, find_contours

HERE = Path(__file__).parent
LABEL = HERE.parent.parent / "05-Print-Packaging/Union Jacks Label"
sys.path.insert(0, str(LABEL))
import build as uj, build_ref as br
from build import CREAM, NAVY, RED, WHITE, Font, mix

W, H = 148, 210
uj.PW, uj.PH = W, H                                   # page size used by uj.export
CX, CY, R = W / 2, 144.0, 35.0                        # flag roundel
BT, BH = 105.0, 84.5                                  # bottle top / height (foot is hidden behind the ribbon)
PT, PB = 105.0, 180.0                                 # pint top / base (stands on the ribbon)
JW, JT = 55.0, 4.8                                    # Jack width / top
K, LT = 1.85, 54.0                                    # name lockup: mm per label unit, top of the navy ribbon at the centre
PANEL, RIB = 185.0, (179.5, 191.5)                    # navy foot, red ribbon top/bottom
HERO = Font("Archivo-VF.ttf", wght=800, wdth=62)
BAND = Font("Archivo-VF.ttf", wght=700, wdth=78)

TAG = "A PROPER PUB ALE"                              # as on the bottle, both languages
COPY = {  # foot lines: (text, cap height, baseline)
    "Bottle": {"EN": [("HAVE ONE WITH YOUR FISH & CHIPS", 5.6, 202.6)], "VI": [("GỌI MỘT CHAI KÈM FISH & CHIPS", 5.6, 202.6)]},
    "Draft": {"EN": [("FRESH ON DRAFT", 5.1, 200.4), ("HAVE ONE WITH YOUR FISH & CHIPS", 2.9, 205.6)],
              "VI": [("BIA TƯƠI RÓT TỪ VÒI", 5.4, 200.8), ("GỌI MỘT LY KÈM FISH & CHIPS", 2.7, 206.0)]},
}
NAME = {"Bottle": "Capn-Jacks-Geordie-Brown-Ale-Table-Talker-A5", "Draft": "Capn-Jacks-Geordie-Brown-Ale-Table-Talker-Draft-A5"}


def bottle():
    """-> (svg image, clip path d); same crop as mockup-src/bottle-mask.png"""
    img = Image.open(LABEL / "output/UJ-Geordie-Brown-Ale-Mockup-Option3.png").convert("RGB").crop((124, 60, 1044, 1970))
    m = binary_fill_holes(np.asarray(Image.open(LABEL / "mockup-src/bottle-mask.png").convert("L")) > 128)
    m[:, :200] = False; m[:, 720:] = False            # drop specks of the neighbour bottle
    return cut(img, m, BT, BH)


def pint():
    """green-screen pint, plus the bottle label on the glass (vector)"""
    a = np.asarray(Image.open(HERE / "assets/pint-src.png").convert("RGB")).astype(int)
    rb = np.maximum(a[..., 0], a[..., 2])
    m = binary_fill_holes(a[..., 1] - rb < 60)
    a[..., 1] = np.minimum(a[..., 1], rb)             # despill
    img, d = cut(Image.fromarray(a.astype("uint8")), m, PT, PB - PT)
    br.DATES.pop(3, None)                             # no production/expiry panel on a glass
    lab = re.sub(r'width="[^"]*" height="[^"]*"', f'x="{CX - 11.5}" y="127.5" width="23" height="{23 * 88 / 64}"', br.label(3), count=1)
    return img + lab, d


def cut(img, m, top, height):
    m = gaussian_filter(binary_erosion(m, iterations=3).astype(float), 2.5)
    c = max(find_contours(m, 0.5), key=len)
    (y0, x0), (y1, x1) = c.min(0), c.max(0)
    k = height / (y1 - y0)
    tx, ty = CX - (x0 + x1) / 2 * k, top - y0 * k
    d = "M" + "L".join(f"{x * k + tx:.3f},{y * k + ty:.3f}" for y, x in approximate_polygon(c, 0.4)) + "Z"
    b = io.BytesIO(); img.save(b, "JPEG", quality=95, subsampling=0)
    uri = "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
    return f'<image href="{uri}" x="{tx:.3f}" y="{ty:.3f}" width="{img.width * k:.3f}" height="{img.height * k:.3f}"/>', d


def flag():
    """Union Flag cropped to a circle, like the one in their logo. Proportions measured on the logo, 30 units high."""
    a, b = 19, 15
    x = f"M{-a},{-b}L{a},{b}M{a},{-b}L{-a},{b}"
    return (f'<circle cx="{CX + 1.4}" cy="{CY + 1.4}" r="{R + 2.6}" fill="{mix(CREAM, NAVY, .22)}"/>'
            f'<circle cx="{CX}" cy="{CY}" r="{R + 2.6}" fill="{NAVY}"/><circle cx="{CX}" cy="{CY}" r="{R + 1}" fill="{WHITE}"/>'
            f'<g clip-path="url(#disc)"><g transform="translate({CX} {CY}) scale({R / 15})">'
            f'<circle r="15" fill="{NAVY}"/><path d="{x}" stroke="{WHITE}" stroke-width="5"/>'
            f'<path d="{x}" stroke="{RED}" stroke-width="3.4" clip-path="url(#pin)"/>'
            f'<path d="M0,-15V15M-15,0H15" stroke="{WHITE}" stroke-width="7.6"/><path d="M0,-15V15M-15,0H15" stroke="{RED}" stroke-width="5.2"/></g></g>')


def lockup():
    """name ribbons exactly as on bottle label option 3 (same fonts, sizes, tilt), navy one running off both edges"""
    n, b = br.RIB_K, br.RED_B
    a, bow, c = br.RIB["ang"], br.RIB["bow"], br.CX
    t0, t1, r0, r1 = n["cy"] - n["h"] / 2, n["cy"] + n["h"] / 2, b["cy"] - b["h"] / 2, b["cy"] + b["h"] / 2
    x0, x1, dark = b["x0"], b["x1"], mix(RED, "#000000", .38)
    tail = lambda x, g: (f'<path fill="{RED}" d="M{x + 2 * g},{r0 + 1.4}H{x - 5.6 * g}L{x - 3.6 * g},{(r0 + r1) / 2 + 1.4}L{x - 5.6 * g},{r1 + 1.4}H{x + 2 * g}Z"/>'
                         f'<path fill="{dark}" d="M{x},{r1}V{r1 + 1.4}H{x + 2 * g}Z"/>')
    line = lambda y: f"M{x0},{y}Q{c},{y - 1.2} {x1},{y}"
    red = (tail(x0, 1) + tail(x1, -1) + f'<path fill="{CREAM}" d="{br.band_path(x0 - .45, x1 + .45, r0 - .45, r1 + .45, .6)}"/>'
           f'<path fill="{RED}" d="{br.band_path(x0, x1, r0, r1, .6)}"/><path fill="none" stroke="{CREAM}" stroke-width=".2" d="{line(r0 + .75)}{line(r1 - .75)}"/>'
           + BAND.text("BROWN ALE", 3.8, c, b["cy"] + 1.5, track=.8, maxw=42, fill=CREAM)[0])
    navy = (f'<path fill="{CREAM}" d="{br.band_path(-20, 84, t0 - .5, t1 + .5, bow)}"/><path fill="{NAVY}" d="{br.band_path(-20, 84, t0, t1, bow)}"/>'
            + BAND.text(br.KICKER[3], 4.4, c, t1 - 13.3, track=.8, maxw=42, fill=CREAM)[0]
            + HERO.text("GEORDIE", 9.8, c, t1 - 2, track=.5, maxw=54, fill=CREAM)[0])
    return f'<g transform="translate({CX - c * K} {LT - t0 * K}) scale({K})">{br.rot(red, b["ang"], c, b["cy"])}{br.rot(navy, a, c, n["cy"])}</g>'


def ribbon(txt):
    t, b = RIB; m = (t + b) / 2; x0, x1 = 21, W - 21
    shape = lambda g: (f"M{x0 - g * 1.6},{t - g}H{x1 + g * 1.6}L{x1 - 3 + g * 1.6},{m}L{x1 + g * 1.6},{b + g}H{x0 - g * 1.6}L{x0 + 3 - g * 1.6},{m}Z")
    return (f'<path d="{shape(1.7)}" fill="{NAVY}"/><path d="{shape(.9)}" fill="{WHITE}"/><path d="{shape(0)}" fill="{RED}"/>'
            + BAND.text(txt, 5.4, CX, m + 2.7, track=1.1, maxw=94, fill=WHITE)[0])


def stat(x, small, big):
    return (f'<path stroke="{RED}" stroke-width=".9" d="M{x - 6},{CY - 12}h12M{x - 6},{CY + 11.6}h12"/>'
            + BAND.text(small, 3.6, x, CY - 4.6, track=.8)[0] + HERO.text(big, 7.4, x, CY + 6.7, track=.3)[0])


def page(kind, lang):
    img, clip = {"Bottle": bottle, "Draft": pint}[kind]()
    head, badge = br.jack(CX, JT, JW, {"base": CREAM, "light": mix(CREAM, NAVY, .16), "mid": mix(CREAM, NAVY, .45), "ink": NAVY})
    foot = "".join(HERO.text(t, cap, CX, y, track=cap * .08, maxw=128, fill=WHITE)[0] for t, cap, y in COPY[kind][lang])
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}"><defs>'
            f'<clipPath id="disc"><circle cx="{CX}" cy="{CY}" r="{R}"/></clipPath><clipPath id="btl"><path d="{clip}"/></clipPath>'
            f'<clipPath id="pin"><path d="M0,0H19V15ZM0,0V15H-19ZM0,0H-19V-15ZM0,0V-15H19Z"/></clipPath></defs>'
            f'<rect width="{W}" height="{H}" fill="{CREAM}"/>{uj.rays(CX, 34, 40, mix(CREAM, NAVY, .07), r=200)}'
            f'{flag()}<rect y="{PANEL}" width="{W}" height="{H - PANEL}" fill="{NAVY}"/>'
            f'<path d="{clip}" fill="{WHITE}" stroke="{WHITE}" stroke-width="2" stroke-linejoin="round"/><g clip-path="url(#btl)">{img}</g>'
            f'{stat(19, "ABV", "5.5%")}{stat(W - 19, "IBU", "25")}{head}{lockup()}{badge}{ribbon(TAG)}{foot}</svg>')


def build(kind):
    wk, out, name = HERE / f"work-{kind}", HERE / "output", NAME[kind]
    wk.mkdir(exist_ok=True); out.mkdir(exist_ok=True)
    svgs = [wk / f"talker-{l}.svg" for l in COPY[kind]]
    for f, l in zip(svgs, COPY[kind]):
        f.write_text(page(kind, l), encoding="utf-8")
    asyncio.run(uj.export(svgs))
    doc = fitz.open()
    for f in svgs:
        doc.insert_pdf(fitz.open(f.with_suffix(".pdf")))
    pdf = out / f"{name}-{W}x{H}mm.pdf"
    doc.save(pdf, garbage=3, deflate=True)
    shutil.rmtree(wk)
    doc = fitz.open(pdf)
    assert len(doc) == 2 and all((round(p.rect.width / 72 * 25.4, 1), round(p.rect.height / 72 * 25.4, 1)) == (W, H) for p in doc)
    objs = [doc.xref_object(x) for x in range(1, doc.xref_length())]
    assert not any("/SMask <<" in o or "/S /Luminosity" in o for o in objs) and not any(i[1] for p in doc for i in p.get_images(full=True)), "soft mask"
    for p, l in zip(doc, COPY[kind]):
        im = p.get_pixmap(dpi=200).pil_image()
        im.crop((0, 0, im.width - 1, im.height - 1)).save(out / f"{name}-{p.number + 1}-{l}.png")   # half-covered edge pixels
    print(pdf, pdf.stat().st_size)


if __name__ == "__main__":
    for kind in sys.argv[1:] or COPY:                 # py -3.12 build.py [Bottle|Draft]
        build(kind)
