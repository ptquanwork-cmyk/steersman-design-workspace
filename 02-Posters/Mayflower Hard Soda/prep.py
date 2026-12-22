"""Pull Mayflower moodboard pieces out of their menu PDF + build the NEW stamp -> assets/.
Run once: py -3.12 prep.py
  ship.svg / flowers.svg / fret.svg : their vector line-art (cover) and red fret corner (drinks page)
  mf-logo.png / mf-stamp.png        : their white logo + 五月花 stamp (embedded rasters)
  new-stamp.png                     : 五月花 stamp frame + grit, characters swapped for N/E/W (red)
"""
from pathlib import Path
import fitz
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).parent
A = HERE / "assets"
MENU = Path(r"C:/Users/quanp/Downloads/Mayflower Menu - Jun, 2025.pdf")
FONT = HERE.parent / "Mart Combo Posters/assets/fonts/Archivo.ttf"
RED = (232, 68, 44)  # NEW stamp: brighter than their #C94736 so it pops on black


def svg(drawings, path, fill):
    """PyMuPDF drawings (lines/curves/rects, filled) -> one SVG cropped to their bbox."""
    box = fitz.Rect()
    for d in drawings:
        box |= d["rect"]
    f = lambda p: f"{p.x - box.x0:.2f} {p.y - box.y0:.2f}"
    out = []
    for d in drawings:
        s, cur = [], None
        for it in d["items"]:
            if it[0] == "re":
                r = it[1]; s.append(f"M{f(r.tl)}L{f(r.tr)}L{f(r.br)}L{f(r.bl)}Z"); cur = None; continue
            if it[0] == "qu":
                q = it[1]; s.append(f"M{f(q.ul)}L{f(q.ur)}L{f(q.lr)}L{f(q.ll)}Z"); cur = None; continue
            p0 = it[1]
            if cur is None or abs(cur.x - p0.x) > .01 or abs(cur.y - p0.y) > .01:
                s.append(f"M{f(p0)}")
            s.append(f"L{f(it[2])}" if it[0] == "l" else f"C{f(it[2])} {f(it[3])} {f(it[4])}")
            cur = it[-1]
        if d.get("closePath"):
            s.append("Z")
        rule = "evenodd" if d.get("even_odd") else "nonzero"
        out.append(f'<path fill-rule="{rule}" d="{"".join(s)}"/>')
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {box.width:.2f} {box.height:.2f}" '
                    f'fill="{fill}">{"".join(out)}</svg>', encoding="utf-8")
    return box


def raster(doc, xref):
    pm = fitz.Pixmap(doc, xref)
    sm = doc.extract_image(xref).get("smask")
    if sm:
        pm = fitz.Pixmap(pm, fitz.Pixmap(doc, sm))
    if pm.n - pm.alpha != 3:  # their rasters are CMYK
        pm = fitz.Pixmap(fitz.csRGB, pm)
    im =Image.frombytes("RGBA", (pm.width, pm.height), pm.samples)
    return im.crop(im.getbbox())


def new_stamp(stamp):
    """Their 五月花 stamp, characters erased, turned landscape, NEW written across, grit kept -> red on a black panel."""
    a = np.array(stamp.getchannel("A")).astype(np.float32)
    h, w = a.shape
    # frame stroke = outermost solid run (>15 px thick, grit specks are smaller) on each side of the centre
    cy, cx = h // 2, w // 2

    def frame_inner(line, c, step):
        idx = list(range(c, len(line))) if step > 0 else list(range(c, -1, -1))
        runs, start = [], None
        for k in idx + [None]:
            on = k is not None and line[k] > 128
            if on and start is None:
                start = k
            elif not on and start is not None:
                runs.append((start, prev)); start = None
            prev = k
        return [r for r in runs if abs(r[1] - r[0]) > 15][-1][0]  # inner edge of the outermost thick run

    x0, x1 = frame_inner(a[cy], cx, -1) + 8, frame_inner(a[cy], cx, 1) - 8
    col = a[:, x0 + 25]  # just inside the left stroke: no characters there, only the frame top/bottom
    y0, y1 = frame_inner(col, cy, -1) + 8, frame_inner(col, cy, 1) - 8
    print("stamp inner", x0, x1, y0, y1, "of", w, h)
    grit = a.copy()
    grit[y0:y1, x0:x1] = 0  # wipe 五月花
    # client 2026-12-12 "chỉnh chữ new ngang": turn frame + grit 90° (landscape), write NEW left to right
    grit = np.rot90(grit).copy()  # CCW: (x, y) -> (y, w-1-x)
    x0, x1, y0, y1 = y0, y1, w - 1 - x1, w - 1 - x0
    h, w = grit.shape
    txt = Image.new("L", (w, h), 0)
    dr = ImageDraw.Draw(txt)
    fnt = ImageFont.truetype(str(FONT), 100)
    fnt.set_variation_by_axes([900, 108])  # Archivo [wght, wdth]: heavy, a touch wide (League Spartan feel)
    l, t, r, b = dr.textbbox((0, 0), "NEW", font=fnt)
    size = int(100 * min(0.80 * (x1 - x0) / (r - l), 0.62 * (y1 - y0) / (b - t)))
    fnt = ImageFont.truetype(str(FONT), size); fnt.set_variation_by_axes([900, 108])
    l, t, r, b = dr.textbbox((0, 0), "NEW", font=fnt)
    dr.text(((x0 + x1) / 2 - (l + r) / 2, (y0 + y1) / 2 - (t + b) / 2), "NEW", font=fnt, fill=255)
    t = np.array(txt).astype(np.float32)
    # same worn print as their characters: knock random specks out of the letters
    rng = np.random.default_rng(5)
    holes = rng.random(t.shape) < 0.006  # sparse chips, letters stay solid like 五月花
    for _ in range(2):
        holes |= np.roll(holes, 1, 0) | np.roll(holes, 1, 1)
    t[holes] = 0
    red = np.clip(grit + t, 0, 255) / 255
    # solid black panel inside the frame (tucked under the stroke) so the stamp reads on the red band and on the can
    panel = Image.new("L", (w, h), 0)
    ImageDraw.Draw(panel).rounded_rectangle((x0 - 26, y0 - 26, x1 + 26, y1 + 26), radius=70, fill=255)
    panel = np.array(panel) / 255
    alpha = np.maximum(red, panel)
    rgb = np.array(RED, np.float32) * (red / np.maximum(alpha, 1e-6))[..., None]  # red over black
    out = np.dstack([rgb, alpha * 255]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


GLASS_SRC = HERE.parent / "Dis poster/output/premium-beer-assets/Steersman-Golden-Beer.png"
# liquid knobs (target hue deg, sat x, value x). Guava + peach = Mã Beer v2 values the client already approved.
# Tropical v4 (client: "not cherry looking, slightly less pink than guava"): paler, a touch warmer than guava.
LIQUID = {"pink-guava": (350, .42, 1.10), "peach": (26, .52, 1.10), "tropical-punch": (356, .30, 1.10)}
# v5 ice (user: stock ice looked fake): real-looking cubes from ONE photo of clear bar ice on black
# (Figma AI gpt-image, assets/ai/ice-src.png). Luminance = alpha, so the clear body lets the soda show through
# and only the frosty core + edges read, like real ice. Boxes = the 6 cubes in that photo (src px).
ICE_SRC = A / "ai/ice-src.png"
CUBE_BOX = [(48, 318, 296, 566), (326, 332, 522, 520), (486, 346, 752, 614),
            (768, 332, 998, 542), (1012, 388, 1288, 624), (1268, 334, 1490, 532)]
# cubes that touch a neighbour in the photo get an outline (src px) so a neighbour's edge can't ride along
CUBE_POLY = {1: [(328, 334), (521, 334), (521, 416), (499, 426), (499, 520), (328, 520)],
             2: [(486, 428), (664, 346), (756, 526), (584, 616)],
             4: [(1014, 400), (1150, 388), (1272, 436), (1278, 604), (1150, 626), (1014, 566)],
             5: [(1283, 334), (1490, 334), (1490, 532), (1283, 532)]}
# per glass: (cube, scale, x left, waterline y, above-water fraction, mirror) in glass px; back cubes first
# (higher on the surface ellipse), front cubes last. A different mix per glass so no two look pasted.
FLOAT = {
    "pink-guava":     [(5, .92, 92, 40, .52, False), (1, .96, 470, 36, .56, True),
                       (2, .90, 236, 64, .44, False), (3, .90, 520, 68, .42, True)],
    "peach":          [(3, .90, 70, 42, .40, True), (0, .86, 456, 44, .38, False),  # lower: NEW stamp sits above
                       (4, .86, 236, 66, .36, False), (5, .92, 548, 68, .36, True)],
    "tropical-punch": [(2, .88, 84, 40, .52, True), (4, .86, 456, 38, .54, False),
                       (3, .92, 286, 66, .42, False), (0, .88, 520, 70, .42, True)],
}
FOAM_END, SURFACE, PAD, HEAD = 262, 70, 170, 110  # fill rows; liquid line (front rim); canvas pad; fixed headroom (poster.html)


def blur(x, r):
    return np.asarray(Image.fromarray(np.clip(x, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32)


def cubes():
    """6 cubes as (rgb white-ish, alpha 0-1, silhouette 0-1) float arrays, each cut by its own filled outline."""
    from scipy import ndimage
    src = np.asarray(Image.open(ICE_SRC).convert("RGB"), np.float32)
    out = []
    for i, (x0, y0, x1, y1) in enumerate(CUBE_BOX):
        c = src[y0:y1, x0:x1]
        lum = c.max(-1)
        a = np.clip((lum - 16) / 239, 0, 1)  # black point kills the dark wet floor
        if i in CUBE_POLY:
            poly = Image.new("L", (x1 - x0, y1 - y0), 0)
            ImageDraw.Draw(poly).polygon([(x - x0, y - y0) for x, y in CUBE_POLY[i]], fill=255)
            a = a * (blur(np.asarray(poly, np.float32), 1.5) / 255)
        lab, n = ndimage.label(ndimage.binary_closing(a > .10, iterations=2))  # light closing: neighbours stay apart
        m = lab == (1 + np.argmax(ndimage.sum(lab > 0, lab, range(1, n + 1))))  # the cube, not a neighbour's edge
        m = ndimage.binary_fill_holes(ndimage.binary_closing(m, iterations=7))
        sil = blur(ndimage.binary_dilation(m, iterations=3) * 255., 2) / 255
        rgb = np.clip(c / np.maximum(a[..., None], .02), 0, 255)  # un-premultiply off black
        out.append((rgb, a * sil, sil))
    return out


def over(dst, rgb, a, y, x):
    """straight-alpha 'over' of rgb/a (float, a 0-1) into dst RGBA float canvas at (y, x), clipped to the canvas."""
    H, W = dst.shape[:2]
    h, w = a.shape
    ys, xs = slice(max(y, 0), min(y + h, H)), slice(max(x, 0), min(x + w, W))
    sy, sx = slice(ys.start - y, ys.stop - y), slice(xs.start - x, xs.stop - x)
    d = dst[ys, xs]
    sa, da = a[sy, sx][..., None], d[..., 3:] / 255
    oa = sa + da * (1 - sa)
    d[..., :3] = (rgb[sy, sx] * sa + d[..., :3] * da * (1 - sa)) / np.maximum(oa, 1e-6)
    d[..., 3:] = oa * 255


def place(cube, k, mirror):
    rgb, a, sil = cube
    im = lambda x, mode: Image.fromarray(np.uint8(np.clip(x, 0, 255)), mode)
    size = (int(a.shape[1] * k), int(a.shape[0] * k))
    tr = (lambda i: i.transpose(Image.FLIP_LEFT_RIGHT)) if mirror else (lambda i: i)
    rgb = np.asarray(tr(im(rgb, "RGB").resize(size, Image.LANCZOS)), np.float32)
    a = np.asarray(tr(im(a * 255, "L").resize(size, Image.LANCZOS)), np.float32) / 255
    sil = np.asarray(tr(im(sil * 255, "L").resize(size, Image.LANCZOS)), np.float32) / 255
    return rgb, a, sil


def over_ice(glass, orig_l, name):
    """Foam -> fizzy liquid up to the rim, then real ice floating: clear above its waterline, ghosted + tinted under it."""
    g = np.asarray(glass, np.float32)
    rgb, al = g[..., :3].copy(), g[..., 3]
    inside = al > 200
    band = np.where(inside[232:262, :, None], rgb[232:262], np.nan)  # clean liquid just under the old foam
    base = np.nanmedian(band, 0)  # per-column liquid colour (keeps the cylinder shading)
    base = np.where(np.isnan(base), rgb[240], base)
    hp = (orig_l - blur(orig_l, 5))[:FOAM_END, :, None]  # foam bubbles/droplets -> fizz in the liquid; rim line stays
    hp = hp * np.clip((205 - np.arange(FOAM_END)) / 25, 0, 1)[:, None, None]  # but not the foam's bottom edge (was a line)
    fill = np.clip(base[None] + hp * .7, 0, 255)
    w = np.clip((FOAM_END - np.arange(FOAM_END)) / 34, 0, 1)[:, None, None]  # foam fully replaced, blend inside clean liquid
    rgb[:FOAM_END] = w * fill + (1 - w) * rgb[:FOAM_END]
    liq = np.nanmedian(base, 0) / 255
    H, W = al.shape
    canvas = np.zeros((H + PAD, W, 4), np.float32)
    canvas[PAD:, :, :3], canvas[PAD:, :, 3] = rgb, al
    xs = np.arange(W)  # interior span per row, 14 px in from the glass edge
    lo = np.array([np.argmax(r) if r.any() else W for r in inside]) + 14
    hi = np.array([W - np.argmax(r[::-1]) if r.any() else 0 for r in inside]) - 14
    CUBES = cubes()
    for ci, k, x0, wl, frac, mirror in FLOAT[name]:
        c_rgb, a, sil = place(CUBES[ci], k, mirror)
        h, wd = a.shape
        top = int(wl - frac * h)  # glass coords
        assert top >= -HEAD, (name, ci, top)  # stays inside the fixed headroom poster.html is sized for
        ys = np.arange(top, top + h)[:, None]
        d = ys - wl  # >0 under the liquid
        under = np.clip(d / 5, 0, 1)
        rows = np.clip(ys[:, 0], 0, H - 1)
        gx = xs[x0:x0 + wd][None]
        walls = (gx >= lo[rows][:, None]) & (gx <= hi[rows][:, None])
        tint = np.clip(liq * 1.15, 0, 1)  # RGB 0-1
        # 1) refraction: clear ice shows the drink darker + richer through its body (not where frosty/bright)
        fade = np.where(d > 0, np.exp(-d / (.35 * h)) * walls, 1.0)
        body = sil * (1 - a) * fade * np.where(d > 0, .16, .26)
        Y, X = top + PAD, x0
        reg = canvas[max(Y, 0):Y + h, X:X + wd]
        bb = body[max(-Y, 0):max(-Y, 0) + reg.shape[0], :reg.shape[1]][..., None]
        reg[..., :3] = reg[..., :3] * (1 - bb) + reg[..., :3] * tint * .72 * bb
        # 2) light: frosty core + edges. Above water near-white (a hint of the drink), under water a tinted ghost
        # under water you mostly see a cube's edges, not its frosty core (that read as fog)
        edge = np.clip(a - blur(a * 255, 5) / 255, 0, 1)
        ghost = np.clip(.22 * a + 1.2 * edge, 0, 1) * np.exp(-np.clip(d, 0, None) / (.40 * h)) * walls
        aa = a * (1 - under) + ghost * under
        col = (1 - under)[..., None] * c_rgb * (.86 + .14 * tint) + under[..., None] * 255 * (.45 + .55 * tint)
        # 3) meniscus: thin bright line where the cube meets the surface
        men = np.exp(-((d + 1.5) / 2.4) ** 2) * sil * .5
        aa = np.maximum(aa, men)
        col = col * (1 - men[..., None]) + 255 * men[..., None]
        over(canvas, col, aa, Y, X)
    # front rim lip back on top of the ice (glass in front of what floats inside)
    lip = np.clip(orig_l - blur(orig_l, 8), 0, 255)[40:95, :, None] * .8
    seg = canvas[PAD + 40:PAD + 95]
    seg[..., :3] = np.clip(seg[..., :3] + lip * (seg[..., 3:] > 0), 0, 255)
    out = Image.fromarray(canvas[PAD - HEAD:].astype(np.uint8), "RGBA")  # fixed crop: body + 62 px, as poster.html expects
    return out


def floor_cubes():
    """Cubes 3 + 0 with a little of their wet spot, for the floor in front of the glasses."""
    src = np.asarray(Image.open(ICE_SRC).convert("RGB"), np.float32)
    for n, (ci, base, ext) in enumerate([(3, 540, 70), (0, 560, 70)]):
        x0, y0, x1, y1 = CUBE_BOX[ci]
        c = src[y0:base + ext, x0:x1]
        a = np.clip((c.max(-1) - 16) / 239, 0, 1)
        h, w = a.shape
        yy = np.arange(h)[:, None] + y0
        a = a * np.exp(-np.clip(yy - base, 0, None) / 26)  # reflection/puddle fades fast
        edge = np.ones((h, w)); edge[:6] = edge[-6:] = 0; edge[:, :6] = edge[:, -6:] = 0
        a = a * blur(edge * 255, 5) / 255
        rgb = np.clip(c / np.maximum(a[..., None], .02), 0, 255)
        Image.fromarray(np.dstack([rgb, a * 255]).astype(np.uint8), "RGBA").save(A / f"ice-floor-{n}.png")


def glasses():
    """Real Steersman sailor glass (golden beer asset) with the beer recoloured per flavour (Mã Beer prep.glass)."""
    i = Image.open(GLASS_SRC).convert("RGBA")
    a = i.getchannel("A").point(lambda v: 0 if v < 40 else v)  # drop the glow halo
    i.putalpha(a)
    i = i.crop(a.point(lambda v: 255 if v > 200 else 0).getbbox())
    hsv = np.asarray(i.convert("RGB").convert("HSV"), np.float32)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    liquid = np.clip((s - 40) / 50, 0, 1) * ((h > 8) & (h < 60))  # golden beer; foam, print, clear glass have no hue
    for name, (deg, ks, kv) in LIQUID.items():
        o = np.stack([np.where(liquid > 0, deg / 360 * 255, h), s * (1 - liquid * (1 - ks)),
                      np.clip(v * (1 + liquid * (kv - 1)), 0, 255)], -1)
        out = Image.fromarray(np.uint8(o), "HSV").convert("RGB").convert("RGBA")
        out.putalpha(i.getchannel("A"))
        out = over_ice(out, np.asarray(i.convert("L"), np.float32), name)
        out.save(A / f"glass-{name}.png")
        print("glass", name, out.size, "body", i.size)  # poster.html scales by out.h / body.h


if __name__ == "__main__":
    A.mkdir(exist_ok=True)
    doc = fitz.open(MENU)
    cover = doc[0].get_drawings()
    white = [d for d in cover if d.get("fill") == (1.0, 1.0, 1.0) and d["rect"].width < 400]
    ship = [d for d in white if d["rect"].y0 >= 470 and d["rect"].x0 >= 330]
    flowers = [d for d in white if d["rect"].y1 <= 600 and d not in ship]
    print("ship", len(ship), svg(ship, A / "ship.svg", "#fff"))
    print("flowers", len(flowers), svg(flowers, A / "flowers.svg", "#fff"))
    fret = [d for d in doc[10].get_drawings() if d.get("fill") and d["fill"][0] > .7 and d["fill"][1] < .5 and d["rect"].y1 < 200]
    print("fret", len(fret), svg(fret, A / "fret.svg", "#C94736"))
    logo = raster(doc, 83); logo.save(A / "mf-logo.png"); print("logo", logo.size)
    stamp = raster(doc, 104); stamp.save(A / "mf-stamp.png"); print("stamp", stamp.size)
    new_stamp(stamp).save(A / "new-stamp.png")
    # v3 (Jayson 2026-12-12): Mayflower pours hard soda ON TAP -> glasses, not cans (v1/v2 cans kept in output/)
    glasses()
    # fruit cutouts already keyed: mart soda poster (guava, peach, lychee, passion fruit, strawberry, mint)
    # + Mã Beer elements (guava/peach whole, halves, leaves, ice)
    import shutil
    for n in (0, 2, 3, 4, 5, 7, 8, 9, 10, 11):
        shutil.copy(HERE.parent / f"Mart Combo Posters/assets/soda-{n}.png", A / f"fruit-{n}.png")
    for f in ("guava-0", "guava-1", "guava-2", "guava-3", "peach-0", "peach-2", "peach-4", "peach-5", "peach-6"):
        shutil.copy(HERE.parent / f"../03-Menus/Ma Beer Menu/assets/el-{f}.png", A / f"el-{f}.png")
    floor_cubes()
    print("done")
