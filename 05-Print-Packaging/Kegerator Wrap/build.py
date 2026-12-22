"""Steersman kegerator wrap: 4 exact-size print PDFs (no bleed), an A3 spec sheet in cm, and a 3D preview.
Run: py -3.12 build.py      Change the measurements below and re-run; everything follows them."""
import base64, io, json, pathlib, subprocess
import fitz
from PIL import Image, ImageDraw

# ---- measurements (cm), as given by the team -------------------------------------------------------------
W, D, H = 54, 68, 97          # front/back width, side depth, total height incl. stainless top (front 54 cm: team update 2026-11-20)
TOWER = 55                    # tap tower above the top (not wrapped)
SLAB, KICK = 6, 2.5           # top band = stainless top edge; bottom = caster gap (both read from the photo)
BODY = H - SLAB - KICK        # cabinet face below the stainless top
# front hardware as fractions of front width (u) / body height (v), measured on the photo with a homography
FRAME = 0.049                 # fixed white frame left of the door (hinge side)
GAP = (0.645, 0.66)           # door | compressor-column gap
HANDLE = (0.62, 0.66, 0.04, 0.29)   # u0 u1 v0 v1, recessed pull on the door's right edge
DISPLAY = (0.765, 0.937, 0.035, 0.112)
VENT = (0.72, 0.96, 0.69, 1.0)      # compressor air intake: must stay uncovered
HOSE = (D - 5, SLAB + 3)      # beer-line hole on the LEFT side, cm from the side panel's top-left (front edge is on the right)

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent
KIT = ROOT / "../01-Elements/Package to understand Steerman/Steersman-Marketing-Brand-Kit-2026-10-06/09-Fonts-and-Logos"
BRONCO = KIT / "Fonts/Legacy/Bronco.ttf"            # Steersman display font: no ◆ · ° & glyphs
COMM = KIT / "Fonts/Core/Commissioner-SemiBold.ttf"
MARK = KIT / "Logos/Logomark/SVG/4.Logomark_Beacon.svg"
MARK_C = KIT / "Logos/Logomark/SVG/6.Logomark_Canvas.svg"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
ANCHOR, BEACON, HORIZON, CANVAS = "#051C2C", "#FED141", "#003C71", "#F5E1A4"
OUT, ASSETS = HERE / "output", HERE / "assets"
PT = 72 / 2.54                 # PDF points per cm


def waves(w, top):
    """Two-layer sea at the bottom of the cabinet face, from y=top to the body bottom. Yellow line on the crest only
    (stroking the closed shape also drew a line along the panel's sides and bottom)."""
    h = H - KICK - top

    def crest(amp, base, wl, phase):
        x, d = -phase, f"M{-phase} {base}"
        while x < w + wl:
            d += f" Q{x + wl / 4:.2f} {base - amp:.2f} {x + wl / 2:.2f} {base:.2f} T{x + wl:.2f} {base:.2f}"
            x += wl
        return d
    back, front = crest(1.1, 2.2, 14, 3), crest(1.3, 4.6, 18, 9)
    return f"""<svg class="sea" viewBox="0 0 {w} {h}" preserveAspectRatio="none" style="top:{top}cm;width:{w}cm;height:{h}cm">
  <path d="{back} V{h + 1} H-3 Z" fill="#0A2E4F"/>
  <path d="{front} V{h + 1} H-9 Z" fill="{HORIZON}"/>
  <path d="{front}" fill="none" stroke="{BEACON}" stroke-width=".22"/>
</svg>"""


def band(w):
    """Whole phrases only, spread evenly, so no word is cut at a corner."""
    words = ["STEERSMAN BREWERY", "STEER YOUR OWN WAY", "CRAFT BEER ON TAP"] if w > 85 else ["STEERSMAN BREWERY", "CRAFT BEER ON TAP"]
    size = 2.7                                     # one size on every face: they print as one continuous strip
    return f'<div class="band" style="font-size:{size}cm">' + "<b></b>".join(f"<span>{t}</span>" for t in words) + "</div>"


def tag(text, w_cm, x, y, size=2.1, rule=7):
    return f'<p class="tag" style="left:{x}cm;top:{y}cm;width:{w_cm}cm;font-size:{size}cm;--rule:{rule}cm">{text}</p>'


def fit(text, cls, x, y, w, maxcm, extra=""):
    """Text centred on x, shrunk to fit width w (cm), never above maxcm font size."""
    return f'<div class="fitbox" style="left:{x - w / 2}cm;top:{y}cm;width:{w}cm"><span class="{cls}" data-w="{w}" data-max="{maxcm}" {extra}>{text}</span></div>'


def front():
    x0, x1 = FRAME * W, GAP[0] * W
    dc, dw = (x0 + x1) / 2, x1 - x0
    c0 = GAP[1] * W
    cc, cw = (c0 + W) / 2, W - c0
    L = min(0.78 * dw, 32)                          # narrow door (~32 cm): logo and words stacked to use the height
    y = SLAB + 5
    zone0 = SLAB + DISPLAY[3] * BODY + 4            # between display and vent
    zone1 = SLAB + VENT[2] * BODY - 4
    return f"""
<img class="mark" src="{MARK.as_uri()}" style="left:{dc - L / 2}cm;top:{y}cm;width:{L}cm">
{fit("CRAFT<br>BEER", "big cv", dc, y + L + 4, dw * .86, 12)}
{fit("ON TAP", "big bc", dc, y + L + 25, dw * .86, 12)}
{tag("STEER YOUR OWN WAY", dw, x0, SLAB + BODY - 19, 1.5, 2.5)}
<div class="vert" style="left:{cc}cm;top:{(zone0 + zone1) / 2}cm">
  <span class="big bc" data-w="{zone1 - zone0}" data-max="{cw * .62}">ICE COLD</span></div>
{waves(W, SLAB + BODY - 11)}"""


def side():
    """Plain on purpose (user, 2026-11-19): only the faint logomark watermark and the sea, no logo or tagline."""
    return f"""
<img class="wm" src="{MARK_C.as_uri()}" style="left:{D / 2 - 60}cm;top:{SLAB + 20}cm;width:120cm">
{waves(D, SLAB + BODY - 9)}"""


def back():
    L = min(44, W - 12)
    y = SLAB + 5
    return f"""
<img class="wm" src="{MARK_C.as_uri()}" style="left:{W / 2 - 70}cm;top:{SLAB - 30}cm;width:140cm">
<img class="mark" src="{MARK.as_uri()}" style="left:{W / 2 - L / 2}cm;top:{y}cm;width:{L}cm">
{fit('STEER YOUR<br><span class="bc">OWN WAY</span>', "big cv", W / 2, y + L + 7, W - 12, 12)}
{waves(W, SLAB + BODY - 11)}"""


CSS = f"""
@font-face{{font-family:Bronco;src:url({BRONCO.as_uri()})}}
@font-face{{font-family:Comm;src:url({COMM.as_uri()})}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.panel{{position:relative;overflow:hidden;font-family:Bronco;color:{CANVAS};background:{ANCHOR}}}  /* flat brand hex, no glow (client rule 2026-11-20) */
.band{{position:absolute;left:0;top:0;right:0;height:{SLAB}cm;background:{BEACON};color:{ANCHOR};white-space:nowrap;
  display:flex;align-items:center;justify-content:space-evenly;font-size:3.1cm;line-height:1;letter-spacing:.06em;overflow:hidden}}
.band span{{padding-top:.35cm}} .band b{{flex:none;width:.9cm;height:.9cm;background:{ANCHOR};transform:rotate(45deg)}}
.kick{{position:absolute;left:0;right:0;bottom:0;height:{KICK}cm;background:{ANCHOR}}}
.mark,.wm{{position:absolute;display:block}} .wm{{opacity:.045}}
.fitbox{{position:absolute;text-align:center;white-space:nowrap}}
.big{{display:inline-block;font-size:10cm;line-height:.82;letter-spacing:.02em}}
.cv{{color:{CANVAS}}} .bc{{color:{BEACON}}}
.vert{{position:absolute;transform:translate(-50%,-50%) rotate(-90deg);white-space:nowrap}}
.tag{{position:absolute;display:flex;align-items:center;justify-content:center;gap:1.2cm;letter-spacing:.16em;color:{CANVAS};line-height:1}}
.tag b{{width:.8cm;height:.8cm;background:{BEACON};transform:rotate(45deg)}}
.tag::before,.tag::after{{content:"";width:var(--rule);height:.18cm;background:{BEACON}}}
.sea{{position:absolute;left:0}}
"""
FIT_JS = """<script>
document.fonts.ready.then(()=>{
  for (const e of document.querySelectorAll('[data-w]')) {
    const cm = 37.7953, max = parseFloat(e.dataset.max) * cm, fs = parseFloat(getComputedStyle(e).fontSize);
    e.style.fontSize = Math.min(max, fs * parseFloat(e.dataset.w) * cm / e.scrollWidth) + 'px';
  }
});
</script>"""


def render_pdf(name, w, body, title, h=H, edges=True):
    """One panel, w x h cm. `edges` adds the yellow slab band on top and the caster gap at the bottom (not on the top face)."""
    html = ASSETS / f"{name}.html"
    html.write_text(f"""<!doctype html><meta charset=utf-8><title>{title}</title>
<style>@page{{size:{w}cm {h}cm;margin:0}}{CSS}</style>
<div class="panel" style="width:{w}cm;height:{h}cm">{body}{band(w) + '<div class="kick"></div>' if edges else ''}</div>{FIT_JS}""", encoding="utf-8")
    pdf = OUT / f"Steersman-Kegerator-Wrap-{name}-{w * 10:g}x{h * 10:g}mm.pdf"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
                    "--virtual-time-budget=10000", f"--print-to-pdf={pdf}", html.as_uri()], check=True, capture_output=True)
    doc = fitz.open(pdf)
    assert len(doc) == 1, (name, len(doc))
    p = doc[0]
    top = p.mediabox.height          # Chrome rounds the page to whole CSS px; pin it to the exact size from the top-left
    p.set_mediabox(fitz.Rect(0, top - h * PT, w * PT, top))
    assert (round(p.rect.width / PT, 2), round(p.rect.height / PT, 2)) == (w, h), p.rect
    doc.saveIncr()
    png = ASSETS / f"{name}.png"
    p.get_pixmap(dpi=40).save(png)       # ~15.7 px/cm, for the spec sheet and 3D textures
    print(f"{pdf.name}: {p.rect.width / PT:.2f} x {p.rect.height / PT:.2f} cm")
    return pdf, png


# ---- spec sheet (A3 landscape, 2 pages, all numbers in cm) ---------------------------------------------------
PHOTO = ASSETS / "kegerator-photo.jpg"
FRONT_QUAD = [(620, 937), (1152, 860), (1127, 1657), (632, 1825)]   # photo px: front face TL TR BR BL (below the top)


def cutouts():
    """name, panel, x, y, w, h (cm from the panel's top-left)."""
    r = lambda u0, u1, v0, v1: (round(u0 * W, 1), round(SLAB + v0 * BODY, 1), round((u1 - u0) * W, 1), round((v1 - v0) * BODY, 1))
    return [("Khe cửa (rọc)", "1-FRONT", *r(GAP[0], GAP[1], 0, 1)),
            ("Tay nắm cửa", "1-FRONT", *r(*HANDLE)),
            ("Màn hình nhiệt độ", "1-FRONT", *r(*DISPLAY)),
            ("Lưới gió máy nén", "1-FRONT", *r(*VENT)),
            ("Lỗ ống bia", "2-LEFT", HOSE[0] - 1.5, HOSE[1] - 1.5, 3, 3)]


def rectified_photo(w_px):
    """Front face from the photo, perspective-corrected to the W x BODY rectangle."""
    import numpy as np
    src = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float)
    A = []
    for (x, y), (u, v) in zip(src, FRONT_QUAD):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y, -u], [0, 0, 0, x, y, 1, -v * x, -v * y, -v]]
    Hm = np.linalg.svd(np.array(A))[2][-1].reshape(3, 3)
    h_px = round(w_px * BODY / W)
    M = Hm @ np.diag([1 / w_px, 1 / h_px, 1])
    M /= M[2, 2]
    out = ASSETS / "photo-front-rectified.jpg"
    Image.open(PHOTO).transform((w_px, h_px), Image.PERSPECTIVE, M.flatten()[:8].tolist(), Image.BICUBIC).save(out, quality=90)
    return out


def spec(pngs):
    cuts = cutouts()

    def dim_h(x1, x2, y, label, size=3.2):
        return (f'<line class="dl" x1="{x1}" y1="{y}" x2="{x2}" y2="{y}"/><line class="dl" x1="{x1}" y1="{y - 2}" x2="{x1}" y2="{y + 2}"/>'
                f'<line class="dl" x1="{x2}" y1="{y - 2}" x2="{x2}" y2="{y + 2}"/>'
                f'<text class="dt" x="{(x1 + x2) / 2}" y="{y - 1.4}" font-size="{size}">{label}</text>')

    def dim_v(x, y1, y2, label, size=3.2):
        return (f'<line class="dl" x1="{x}" y1="{y1}" x2="{x}" y2="{y2}"/><line class="dl" x1="{x - 2}" y1="{y1}" x2="{x + 2}" y2="{y1}"/>'
                f'<line class="dl" x1="{x - 2}" y1="{y2}" x2="{x + 2}" y2="{y2}"/>'
                f'<text class="dt" x="{x - 1.4}" y="{(y1 + y2) / 2}" font-size="{size}" transform="rotate(-90 {x - 1.4} {(y1 + y2) / 2})">{label}</text>')

    def cm(v):
        return f"{v:g}".replace(".", ",") + " cm"

    def zones(x0, y0, s, w):          # top band + caster gap guides
        return (f'<line class="zl" x1="{x0}" y1="{y0 + SLAB * s}" x2="{x0 + w * s}" y2="{y0 + SLAB * s}"/>'
                f'<line class="zl" x1="{x0}" y1="{y0 + (H - KICK) * s}" x2="{x0 + w * s}" y2="{y0 + (H - KICK) * s}"/>')

    # page 1: the strip that gets printed, 1 cm real = 1.4 mm
    s, x0, y0 = 1.4, 30, 62
    SW = 2 * (W + D)
    strip_png = ASSETS / "strip.png"
    fitz.open(STRIP)[0].get_pixmap(dpi=40).save(strip_png)
    p1 = f'<image href="{strip_png.as_uri()}" x="{x0}" y="{y0}" width="{SW * s}" height="{H * s}"/>'
    offs, x = {}, 0
    for key, w in LOOP:
        offs[key] = x
        name = {"2-LEFT": "HÔNG TRÁI", "1-FRONT": "MẶT TRƯỚC", "3-RIGHT": "HÔNG PHẢI", "4-BACK": "MẶT SAU"}[key]
        p1 += f'<text class="pn" x="{x0 + (x + w / 2) * s}" y="{y0 - 12}">{name}</text>'
        p1 += dim_h(x0 + x * s, x0 + (x + w) * s, y0 - 5, cm(w))
        x += w
    for n, k, cx, cy, cw, ch in cuts:
        p1 += f'<rect class="cut" x="{x0 + (offs[k] + cx) * s}" y="{y0 + cy * s}" width="{cw * s}" height="{ch * s}"/>'
    p1 += dim_h(x0, x0 + SW * s, y0 + H * s + 8, f"dải 4 mặt {cm(SW)}", 4)
    p1 += dim_v(x0 - 5, y0, y0 + H * s, cm(H), 4)
    p1 += f'<text class="lr" x="{x0}" y="{y0 + H * s + 16}">&#8592; góc sau-trái (mối nối)</text>'
    p1 += f'<text class="lr" x="{x0 + SW * s}" y="{y0 + H * s + 16}" text-anchor="end">góc sau-trái (mối nối) &#8594;</text>'
    notes = [("h", "BẢNG THAM KHẢO, KHÔNG IN"),
             ("b", f"File in: DẢI 4 MẶT {SW} x {H} cm = hông trái + trước + hông phải + sau, liền một dải. In 100%, không bleed. Nóc KHÔNG dán."),
             ("", "1. Bắt đầu ở góc sau-trái: dán hông trái, ôm qua góc sang mặt trước, hông phải, rồi mặt sau. Chỉ có 1 mối nối, ở góc sau-trái."),
             ("", f"2. Dải vàng {cm(SLAB)} trên cùng ôm mép mặt bàn inox, chạy liền 4 phía. {cm(KICK)} cuối dải là khe bánh xe: cắt bỏ."),
             ("", "3. Mặt trước: rọc theo khe cửa (bản lề bên trái). KHÔNG dán đè lưới gió máy nén và màn hình nhiệt độ: khoét theo viền thật."),
             ("", "4. Hông trái: khoét lỗ ống bia gần góc trên phía trước. Khung đỏ = vị trí khoét đo từ ảnh, lệch khoảng 2 cm: đo theo máy thật."),
             ("", f"5. Nếu không dán mặt sau: cắt bỏ {cm(W)} cuối dải. Vật liệu: decal PVC cast + cán màng mờ chống trầy, chịu nước.")]
    p1 += "".join(f'<text class="{ {"h": "nh", "b": "nb"}.get(c, "nt") }" x="{x0}" y="{y0 + H * s + 34 + i * 7}">{t}</text>'
                  for i, (c, t) in enumerate(notes))

    # page 2: front at 1:4 with every cut-out, next to the perspective-corrected photo
    s, x0, y0 = 2.5, 30, 44
    RX = x0 + W * s + 25                       # right column: photo + cut-out table
    p2 =f'<image href="{pngs["1-FRONT"].as_uri()}" x="{x0}" y="{y0}" width="{W * s}" height="{H * s}"/>' + zones(x0, y0, s, W)
    rows = ""
    for i, (n, k, cx, cy, cw, ch) in enumerate(cuts):
        if k == "1-FRONT":
            p2 += f'<rect class="cut" x="{x0 + cx * s}" y="{y0 + cy * s}" width="{cw * s}" height="{ch * s}"/>'
            p2 += f'<circle cx="{x0 + (cx + cw / 2) * s}" cy="{y0 + (cy + ch / 2) * s}" r="3" fill="#E5322D"/><text class="num" x="{x0 + (cx + cw / 2) * s}" y="{y0 + (cy + ch / 2) * s + 1.3}">{i + 1}</text>'
        ry = 191 + i * 8
        rows += (f'<text class="tb" x="{RX}" y="{ry}">{i + 1}. {n}{" (hông trái)" if k == "2-LEFT" else ""}</text>'
                 f'<text class="tb" x="{RX + 52}" y="{ry}">{cm(cx)[:-3]}</text><text class="tb" x="{RX + 65}" y="{ry}">{cm(cy)[:-3]}</text>'
                 f'<text class="tb" x="{RX + 78}" y="{ry}">{cm(cw)[:-3]}</text><text class="tb" x="{RX + 91}" y="{ry}">{cm(ch)[:-3]}</text>')
    door0, door1 = FRAME * W, GAP[0] * W
    p2 += dim_h(x0, x0 + W * s, y0 - 12, cm(W), 4)
    p2 += dim_h(x0 + door0 * s, x0 + door1 * s, y0 - 4, f"cánh cửa {cm(round(door1 - door0, 1))}", 3.2)
    p2 += dim_h(x0 + GAP[1] * W * s, x0 + W * s, y0 - 4, f"cột máy {cm(round(W - GAP[1] * W, 1))}", 3.2)
    p2 += dim_v(x0 - 12, y0, y0 + H * s, cm(H), 4)
    p2 += dim_v(x0 - 4, y0 + SLAB * s, y0 + (H - KICK) * s, f"thân tủ {cm(BODY)}", 3.2)
    ph = rectified_photo(600)
    PH = 95                                    # photo height (mm), width follows the real proportions
    p2 += (f'<text class="ph" x="{RX}" y="50">ẢNH THẬT, NẮN PHỐI CẢNH</text>'
           f'<image href="{ph.as_uri()}" x="{RX}" y="55" width="{PH * W / BODY}" height="{PH}" preserveAspectRatio="none"/>'
           f'<text class="nt" x="{RX}" y="{61 + PH}">Ảnh máy thật nắn về khung {W} x {cm(BODY)} để đối chiếu</text>'
           f'<text class="nt" x="{RX}" y="{66 + PH}">vị trí cửa, tay nắm, màn hình và lưới gió.</text>'
           f'<text class="ph" x="{RX}" y="176">VÙNG KHOÉT (cm, tính từ góc trên-trái tấm)</text>'
           f'<text class="th" x="{RX + 52}" y="183">X</text><text class="th" x="{RX + 65}" y="183">Y</text>'
           f'<text class="th" x="{RX + 78}" y="183">Rộng</text><text class="th" x="{RX + 91}" y="183">Cao</text>'
           + rows)
    svg = lambda body, title: f"""<section><svg viewBox="0 0 420 297" width="420mm" height="297mm">
<text class="ttl" x="24" y="20">STEERSMAN<tspan class="ttl2"> / KEGERATOR WRAP / {title}</tspan></text>
<text class="sub" x="396" y="20" text-anchor="end">{W} x {D} x {H} cm / tháp vòi {TOWER} cm không dán / THAM KHẢO, KHÔNG IN</text>{body}</svg></section>"""
    css = f"""@font-face{{font-family:Bronco;src:url({BRONCO.as_uri()})}}@font-face{{font-family:Comm;src:url({COMM.as_uri()})}}
@page{{size:420mm 297mm;margin:0}}*{{margin:0;padding:0}}section{{width:420mm;height:297mm;background:#fff;overflow:hidden}}section+section{{break-before:page}}svg{{display:block}}
text{{font-family:Comm;fill:{ANCHOR}}}.ttl{{font-family:Bronco;font-size:11px;fill:{ANCHOR}}}.ttl2{{font-family:Comm;font-size:5.4px}}
.sub{{font-size:3.4px}}.pn{{font-size:5px;font-weight:600;text-anchor:middle;letter-spacing:.06em}}.ph{{font-size:4.4px;font-weight:600;letter-spacing:.04em}}
.dl{{stroke:#E5322D;stroke-width:.3}}.dt{{fill:#E5322D;text-anchor:middle;font-weight:600}}.lr{{font-size:3px}}
.zl{{stroke:#fff;stroke-width:.35;stroke-dasharray:1.6 1}}.zt{{font-size:2.8px}}
.cut{{fill:rgba(229,50,45,.18);stroke:#E5322D;stroke-width:.45;stroke-dasharray:1.4 .8}}
.nt{{font-size:3.5px}}.nh{{font-size:5px;font-weight:600;fill:#E5322D}}.nb{{font-size:3.6px;font-weight:600}}.fl{{font-size:3.2px;font-weight:600;text-anchor:middle;fill:#E5322D}}.wt{{font-size:5.6px;font-weight:600}}.wn{{font-size:3.6px}}
.num{{fill:#fff;font-size:3.6px;text-anchor:middle;font-weight:600}}.tb{{font-size:3.4px}}.th{{font-size:3.2px;font-weight:600}}"""
    html = ASSETS / "spec.html"
    html.write_text(f"<!doctype html><meta charset=utf-8><title>Kegerator wrap spec</title><style>{css}</style>"
                    + svg(p1, "FILE IN DẠNG DẢI 4 MẶT, TỈ LỆ 1:7") + svg(p2, "MẶT TRƯỚC, TỈ LỆ 1:4"), encoding="utf-8")
    pdf = OUT / "Steersman-Kegerator-Wrap-SPEC-so-do-A3.pdf"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
                    "--virtual-time-budget=8000", f"--print-to-pdf={pdf}", html.as_uri()], check=True, capture_output=True)
    doc = fitz.open(pdf)
    assert len(doc) == 2, len(doc)
    for i, p in enumerate(doc):
        top = p.mediabox.height
        p.set_mediabox(fitz.Rect(0, top - 29.7 * PT, 42 * PT, top))
        p.get_pixmap(dpi=110).save(OUT / f"preview-spec-{i + 1}.png")
    doc.saveIncr()
    print(pdf.name)


# ---- 3D preview: textures = the print artwork, with the uncovered hardware painted where the wrap is cut ------
def prototype(pngs):
    k = 40 / 2.54                                   # px per cm of the 40-dpi renders

    def box(im, x, y, w, h, **kw):
        ImageDraw.Draw(im).rectangle([x * k, y * k, (x + w) * k, (y + h) * k], **kw)

    tex = {}
    for key, im in ((k_, Image.open(p).convert("RGB")) for k_, p in pngs.items()):
        if key == "1-FRONT":
            for n, _, x, y, w, h in cutouts():
                if n.startswith("Khe"):
                    box(im, x, y, w, h, fill="#0b0f12")
                elif n.startswith("Tay"):
                    box(im, GAP[0] * W - 1.6, y + 1, 1.6, h - 2, fill="#121518")
                elif n.startswith("Màn"):
                    box(im, x, y, w, h, fill="#9fb2c1")
                    box(im, x + w * .15, y + h * .15, w * .7, h * .7, fill="#0c0c0c")
                    box(im, x + w * .5, y + h * .38, w * .22, h * .24, fill="#e04034")
                elif n.startswith("Lưới"):
                    box(im, x, y, w, h, fill="#9fb2c1")
                    p = 1.15
                    for i in range(int((w - 1.5) / p)):
                        for j in range(int((h - 1.5) / p)):
                            box(im, x + 1 + i * p, y + 1 + j * p, .7, .7, fill="#1a2027")
        if key == "2-LEFT":
            hx, hy = HOSE
            ImageDraw.Draw(im).ellipse([(hx - 1.2) * k, (hy - 1.2) * k, (hx + 1.2) * k, (hy + 1.2) * k], fill="#0b0f12")
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=88)
        tex[key] = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    data = dict(W=W, D=D, H=H, SLAB=SLAB, KICK=KICK, TOWER=TOWER, FRAME=FRAME, GAP=GAP, tex=tex)
    page = (HERE / "prototype-3d.html").read_text(encoding="utf-8").replace("__DATA__", json.dumps(data))
    out = OUT / "Steersman-Kegerator-Wrap-3D.html"
    out.write_text(page, encoding="utf-8")
    print(out.name, f"{out.stat().st_size / 1e6:.1f} MB")


# ---- print as one strip (team, 2026-11-25; the worktop is NOT wrapped) -------------------------------------------
# left + front + right + back butted in wrap order: one continuous band round the cabinet, one seam at the back-left corner
LOOP = [("2-LEFT", D), ("1-FRONT", W), ("3-RIGHT", D), ("4-BACK", W)]
STRIP = OUT / f"Steersman-Kegerator-Wrap-DAI-4-MAT-{2 * (W + D) * 10:g}x{H * 10:g}mm.pdf"


def strip(pdfs):
    """The print file: vector, artwork only, exact size."""
    doc = fitz.open()
    page = doc.new_page(width=2 * (W + D) * PT, height=H * PT)
    # under-paint the panel colours so anti-aliased seams between butted panels show navy/yellow, not white
    rgb = lambda hx: [int(hx[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    page.draw_rect(page.rect, color=None, fill=rgb(ANCHOR))
    page.draw_rect(fitz.Rect(0, 0, page.rect.width, SLAB * PT), color=None, fill=rgb(BEACON))
    x = 0
    for key, w in LOOP:
        r = fitz.Rect(x, 0, x + w * PT, H * PT)
        page.show_pdf_page(r, fitz.open(pdfs[key]), 0)
        x = r.x1
    assert round(x / PT, 2) == 2 * (W + D)
    doc.save(STRIP, garbage=3, deflate=True)
    print(f"{STRIP.name}: {page.rect.width / PT:.2f} x {page.rect.height / PT:.2f} cm")

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    ASSETS.mkdir(exist_ok=True)
    for old in OUT.glob("Steersman-Kegerator-Wrap-*.pdf"):   # sizes are in the names: drop files from the old measurements
        old.unlink()
    panels = {"1-FRONT": (W, front()), "2-LEFT": (D, side()), "3-RIGHT": (D, side()), "4-BACK": (W, back())}
    built = {k: render_pdf(k, w, body, f"Steersman kegerator wrap {k}") for k, (w, body) in panels.items()}
    pngs = {k: png for k, (_, png) in built.items()}
    strip({k: pdf for k, (pdf, _) in built.items()})
    spec(pngs)
    prototype(pngs)
