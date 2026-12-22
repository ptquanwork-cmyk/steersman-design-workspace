"""Cut-outs for the Wine & Dine post -> assets/*.png. Real photos only (no renders, nothing painted):
- bottle-tempranillo / bottle-verdejo: TheWineBox restaurant shoot (web/real/up-*.jpg), rembg (work/cut_bottles.py);
  the VN import tax stamp on each capsule is retouched out from the capsule's own pixels.
- glass-red: Pexels 15103775, glass-white: Pexels 51970 (both shot on black). Black -> transparent (additive
  highlights); the real wine pixels get a solid backing so the wine keeps its colour over any background.
- board-*: rembg cut-outs of the Steersman shots (work/cut_food.py), holes filled, a thumb trimmed.
All layers get the same warm grade + luminance sharpening; build.py grades the final image once more.
Run: py -3.12 work/cut_food.py; py -3.12 work/cut_bottles.py (once each), then py -3.12 work/prep.py
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import ConvexHull

HERE = Path(__file__).parent
ROOT = HERE.parent
WEB = ROOT / "web"
# measured lean of each cut-out (body/label edges, glass stems) -> PIL rotate degrees that make it stand straight
STRAIGHT = {"red": -1.27, "white": .8, "tempranillo": -.81, "verdejo": 2.58}
OUT = ROOT / "assets"
OUT.mkdir(exist_ok=True)
WARM = np.array([1.04, 1.0, .92])
LABEL = np.array([.92, .88, .81])     # label paper colour both bottles are matched to


def load(p, box=None, reduce=1):
    im = Image.open(p).convert("RGB" if str(p).endswith(".jpg") else "RGBA")
    if box:
        im = im.crop(box)
    if reduce > 1:
        im = im.reduce(reduce)
    return np.asarray(im).astype(np.float32) / 255


def save(rgb, a, name):
    rgba = np.dstack([np.clip(rgb, 0, 1), np.clip(a, 0, 1)])
    Image.fromarray((rgba * 255 + .5).astype(np.uint8), "RGBA").save(OUT / name)


def blur(x, r):
    return ndimage.gaussian_filter(x, r)


def sharpen(rgb, r, amt):
    """unsharp mask on luminance only (no colour fringes)"""
    lum = rgb.mean(2)
    return np.clip(rgb + amt * (lum - blur(lum, r))[..., None], 0, 1)


def biggest(mask):
    lab, n = ndimage.label(mask)
    return lab == (np.bincount(lab.ravel())[1:].argmax() + 1) if n else mask


# ---------------- glasses (matched pair: Pexels 7282903 red + 7282899 white, same glasses, same shoot) ----------------
def rs(x, size):
    return np.asarray(Image.fromarray(x.astype(np.float32), "F").resize(size, Image.BILINEAR))


def glass(kind):
    """studio shot on a light-grey backdrop -> transmission T (multiply layer) + highlights R (screen layer).
    plate = the backdrop filled in behind the glass; T = I / plate (glass + wine as a real colour filter), R = I - plate.
    Over any scene: out = scene * T + R, so the real wine shows the restaurant through it like real wine would."""
    I = load(HERE / f"raw-glass-{kind}.png")[..., :3]
    M = np.asarray(Image.open(HERE / f"mask-glass-{kind}.png")).astype(np.float32) / 255
    h, w = M.shape
    hole = ndimage.binary_dilation(M > .05, iterations=24)
    sw, sh = w // 4, h // 4
    keep = rs((~hole).astype(np.float32), (sw, sh))
    Is = np.stack([rs(I[..., c], (sw, sh)) for c in range(3)], 2)
    plate = None
    for sg in (120, 60, 30, 15, 8):               # normalized convolution, coarse -> fine
        wgt = blur(keep, sg)
        est = np.stack([blur(Is[..., c] * keep, sg) for c in range(3)], 2) / np.maximum(wgt, 1e-6)[..., None]
        t = np.clip(wgt * 3, 0, 1)[..., None]
        plate = est if plate is None else plate * (1 - t) + est * t
    plate = np.stack([rs(plate[..., c], (w, h)) for c in range(3)], 2)
    T = np.clip(I / np.maximum(plate, 1e-3), 0, 1)
    R = np.clip(I - plate, 0, 1)
    # rembg left the white glass's foot half see-through: use a solid silhouette for the glass effect + edges
    solid = biggest(ndimage.binary_fill_holes(ndimage.binary_closing(M > .25, iterations=4)))
    m = np.maximum(M, blur(solid.astype(np.float32), 1.2))[..., None]
    # wine = coloured / dark pixels inside the bowl, filled wall to wall per row (before any edge work)
    wine = (M > .5) & ((T.max(2) - T.min(2) > .07) | (T.mean(2) < .45))
    wine = biggest(ndimage.binary_opening(wine, iterations=3))
    rows = np.where(wine.any(1))[0]
    for y in rows:
        xs_ = np.where(wine[y])[0]
        wine[y, xs_.min():xs_.max() + 1] = True
    wine &= M > .5
    # glass reads as glass: ~12% loss through two walls (Fresnel) + darker walls at grazing angles
    edge = blur(solid.astype(np.float32) - ndimage.binary_erosion(solid, iterations=9), 3)
    T = sharpen(1 - m * (1 - T), 1.2, .6) ** 1.25 * (1 - .12 * m) * (1 - .45 * edge[..., None])
    R = np.clip(R * m * 2.3, 0, 1)                    # real speculars pushed up
    # backlight seen only through the wine (screen layer under T): warm, brightest at the wine's centre
    cy, cx = rows.mean(), np.where(wine)[1].mean()
    yy, xx = np.mgrid[0:h, 0:w]
    fall = np.exp(-(((yy - cy) / (len(rows) * .9)) ** 2 + ((xx - cx) / (w * .45)) ** 2))
    W = np.array([1.0, .84, .62]) * (.62 * fall * blur(wine.astype(np.float32), 4))[..., None]
    ys, xs = np.where(M > .04)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    lay = {tag: Image.fromarray((np.clip(arr[y0:y1, x0:x1], 0, 1) * 255 + .5).astype(np.uint8))
           for arr, tag in ((T, "T"), (R, "R"), (W, "W"))}
    lay = {t: im.rotate(STRAIGHT[kind], Image.BICUBIC, expand=True, fillcolor=(255,) * 3 if t == "T" else (0,) * 3)
           for t, im in lay.items()}
    t = np.asarray(lay["T"]).min(2) < 247
    ys, xs = np.where(t)
    box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    for tag, im in lay.items():
        im.crop(box).save(OUT / f"glass-{kind}-{tag}.png")


# ---------------- bottles (real photos) ----------------
# VN tax stamp on each capsule, box in raw-bottle-*.png coords (x0, y0, x1, y1)
STAMP = {"tempranillo": (408, 92, 508, 505), "verdejo": (452, 74, 636, 594)}


def destamp(rgb, a, name):
    """refill the stamp from the capsule itself: horizontal shading profile from a clean band under the stamp,
    scaled per row by the clean capsule pixels beside the stamp (keeps the rings/ridges)"""
    x0, y0, x1, y1 = STAMP[name]
    U = np.linspace(0, 1, 256)

    def span(y):
        xs = np.where(a[y] > .9)[0]
        return (xs.min(), xs.max()) if len(xs) > 40 else None

    prof = []
    for y in range(y1 + 6, y1 + 46):
        l, r = span(y)
        prof.append(np.stack([np.interp(U, np.linspace(0, 1, r - l + 1), rgb[y, l:r + 1, c]) for c in range(3)], 1))
    prof = np.mean(prof, 0)
    out = rgb.copy()
    rng = np.random.default_rng(1)
    for y in range(y0, y1):
        if not span(y):
            continue
        l, r = span(y)
        xs = np.arange(l, r + 1)
        u = (xs - l) / max(r - l, 1)
        pu = np.stack([np.interp(u, U, prof[:, c]) for c in range(3)], 1)
        def gain(m):   # clean capsule pixels on one side vs the profile there
            return rgb[y, xs[m]].mean(0) / np.maximum(pu[m].mean(0), 1e-3) if m.sum() > 4 else None
        kl = gain((xs > l + 6) & (xs < x0 - 2) & (xs > x0 - 40))
        kr = gain((xs < r - 6) & (xs > x1 + 2) & (xs < x1 + 40))
        kl, kr = kl if kl is not None else kr, kr if kr is not None else kl
        sel = (xs >= x0 - 8) & (xs < x1 + 8)
        t = np.clip((xs[sel] - x0) / (x1 - x0), 0, 1)[:, None]
        tex = (rgb[y1 + 6 + (y % 40), xs[sel]] - blur(rgb[y1 + 6 + (y % 40)], (6, 0))[xs[sel]]) * .8
        out[y, xs[sel]] = pu[sel] * (kl * (1 - t) + kr * t) + tex + rng.normal(0, .003, (sel.sum(), 3))
    m = np.zeros(a.shape, np.float32)
    m[y0:y1, x0 - 4:x1 + 4] = 1
    return out, ndimage.gaussian_filter(m, (2.0, 4.0))


def rebuild_base(rgb, a):
    """In the Tempranillo shot a plate hides the bottle's base. Rebuild it from a real photo of the same bottle
    (web/real/sag-tempranillo.jpg, base in view): its label-bottom -> base distance is 0.613 x body width, and its
    base (heel + the grey band of thick glass under the wine) is grafted on, scaled, leaned and colour-matched.
    The gap between our last clean row and the graft is our own glass grown straight down."""
    H, W = a.shape
    on = a > .5
    ybot = np.where(on.any(1))[0].max()
    L = np.array([np.argmax(on[y]) if on[y].any() else -1 for y in range(H)])
    R = np.array([W - 1 - np.argmax(on[y, ::-1]) if on[y].any() else -1 for y in range(H)])
    band = np.arange(ybot - 700, ybot - 250)                  # the shot leans ~0.8 deg: sides are fitted lines
    Lf, Rf = (np.poly1d(np.polyfit(band, E[band], 1)) for E in (L, R))
    yf = max(y for y in range(ybot - 500, ybot + 1) if abs(L[y] - Lf(y)) <= 4 and abs(R[y] - Rf(y)) <= 4)
    body = Rf(yf) - Lf(yf)
    c0 = int((Lf(yf) + Rf(yf)) / 2)
    lum = rgb.mean(2)
    lb = max(y for y in range(yf - 600, yf) if lum[y, c0 - 3:c0 + 4].mean() > .6)       # label bottom
    ynew = int(round(lb + .613 * body))

    # the real base, cut from the reference photo (white background)
    s = np.asarray(Image.open(WEB / "real/sag-tempranillo.jpg").convert("RGB")).astype(np.float32) / 255
    son = np.abs(s - 1).max(2) > 30 / 255
    sbot = np.where(son.sum(1) > 3)[0].max()
    sw = np.array([np.ptp(np.where(r)[0]) if r.any() else 0 for r in son])
    sbody = np.median(sw[sbot - 150:sbot - 60])
    g0 = sbot - int(.34 * sbody)
    cols = np.where(son[g0:sbot + 1].any(0))[0]
    x0, x1 = cols.min() - 3, cols.max() + 4
    crop = s[g0:sbot + 3, x0:x1]
    cm = son[g0:sbot + 3, x0:x1].astype(np.float32)
    k = body / sbody
    size = (int(round((x1 - x0) * k)), int(round(crop.shape[0] * k)))
    G = np.asarray(Image.fromarray((crop * 255).astype(np.uint8)).resize(size, Image.LANCZOS)).astype(np.float32) / 255
    GA = np.asarray(Image.fromarray((cm * 255).astype(np.uint8)).resize(size, Image.BILINEAR)).astype(np.float32) / 255
    G = ndimage.gaussian_filter(G, (1, 1, 0))                 # soften the jpeg blocks the 2.9x upscale shows
    hard = GA > .55
    core = ndimage.binary_erosion(hard, iterations=4)        # edge pixels carry the photo's white: take the
    idx = ndimage.distance_transform_edt(~core, return_distances=False, return_indices=True)
    G = G[idx[0], idx[1]]                                     # colour from 4 px inside instead
    GA = np.clip((ndimage.gaussian_filter(hard.astype(np.float32), 1.8) - .5) * 1.5 + .5, 0, 1)  # source-pixel steps smoothed out
    gh, gw = GA.shape
    r0 = np.where(GA[int(gh * .08)] > .5)[0]
    gc, wg = (r0.min() + r0.max()) / 2, np.ptp(r0) + 1         # graft width where it meets our glass
    ytop = ynew - int(round((sbot - g0) * k))                 # graft rows ytop .. ytop+gh-1, its base at ynew

    newH = max(H, ytop + gh + 10)
    rgb = np.concatenate([rgb, np.zeros((newH - H, W, 3), np.float32)]) if newH > H else rgb.copy()
    a = np.concatenate([a, np.zeros((newH - H, W), np.float32)]) if newH > H else a.copy()
    X = np.arange(W, dtype=float)

    # our own glass grown straight down from the clean rows (reflections on a bottle run vertically)
    v = rgb[yf - 40:yf - 10].mean(0)
    prof_a = a[yf - 40:yf - 10].mean(0)
    grain = (rgb[yf - 40:yf - 10] - v) * (a[yf - 40:yf - 10, :, None] > .98)
    y0 = yf - 15
    for kk, y in enumerate(range(y0, newH)):
        dx = Lf(y) - Lf(yf - 25)
        ext = np.stack([np.interp(X - dx, X, v[:, ch]) for ch in range(3)], 1) + .7 * grain[kk % 60 if kk % 60 < 30 else 59 - kk % 60]
        t = np.clip((y - y0) / 20, 0, 1)
        rgb[y] = rgb[y] * (1 - t) + ext * t
        a[y] = a[y] * (1 - t) + np.interp(X - dx, X, prof_a) * t

    # graft: leaned with the bottle, its dark wine band lifted to our glass's dark, cross-faded in over its top third
    top_band = slice(0, gh // 5)
    mid = slice(int(gw * .25), int(gw * .75))
    off = rgb[ytop:ytop + gh // 5, int(c0 - body * .25):int(c0 + body * .25)].reshape(-1, 3).mean(0) \
        - G[top_band, mid].reshape(-1, 3).mean(0)
    ov = gh // 3
    for kk in range(gh):
        y = ytop + kk
        cx = (Lf(y) + Rf(y)) / 2
        xs = gc + (X - cx) * wg / (Rf(ytop) - Lf(ytop) + 1)    # same width as our glass at the seam: no step
        g = np.stack([np.interp(xs, np.arange(gw), G[kk, :, ch], left=1, right=1) for ch in range(3)], 1) + off
        ga = np.interp(xs, np.arange(gw), GA[kk], left=0, right=0)
        t = np.clip(kk / ov, 0, 1)
        t = t * t * (3 - 2 * t)
        rgb[y] = rgb[y] * (1 - t * ga[:, None]) + g * t * ga[:, None]
        a[y] = a[y] * (1 - t) + ga * t
    a[ytop + gh:] = 0
    return np.clip(rgb, 0, 1), a


def bottle(name):
    im = load(HERE / f"raw-bottle-{name}.png")
    rgb, a = im[..., :3], im[..., 3]
    fixed, m = destamp(rgb, a, name)
    rgb = rgb * (1 - m[..., None]) + fixed * m[..., None]
    a = np.where(a > .985, 1, a)
    # the two shots had different exposure/white balance: pin both labels to the same cream
    lab = (a > .9) & (rgb.mean(2) > .6) & (rgb.std(2) < .08)
    rgb = rgb * (LABEL / rgb[lab].mean(0))
    if name == "tempranillo":
        rgb, a = rebuild_base(rgb, a)
    # same key light on both: from the left, falling off round the cylinder
    on = a > .5
    l = np.argmax(on, 1)
    r = a.shape[1] - 1 - np.argmax(on[:, ::-1], 1)
    c, half = (l + r) / 2, np.maximum((r - l) / 2, 1)
    u = np.clip((np.arange(a.shape[1])[None, :] - c[:, None]) / half[:, None], -1, 1)
    rgb = rgb * (1 - .07 * u - .16 * u ** 2)[..., None]
    rgb = sharpen(np.clip(rgb, 0, 1), 1.4, .45)
    ys, xs = np.where(a > .04)
    save(rgb[ys.min():ys.max() + 1, xs.min():xs.max() + 1], a[ys.min():ys.max() + 1, xs.min():xs.max() + 1],
         f"bottle-{name}.png")


# ---------------- boards (real Steersman photos) ----------------
def food_grade(rgb, m):
    """phone shots -> clean, contrasty, appetising: neutral warm whites, full tonal range, clarity, vibrance"""
    lum = rgb @ np.array([.2126, .7152, .0722])
    hi = m & (lum > np.percentile(lum[m], 96))                  # bread crumb + cheese = the white reference
    rgb = rgb * (np.array([.97, .94, .88]) / rgb[hi].mean(0))
    lum = rgb @ np.array([.2126, .7152, .0722])
    lo, top = np.percentile(lum[m], [.8, 99.6])
    rgb = np.clip((rgb - lo) / (top - lo), 0, 1)                # full black-to-white range
    lum = rgb.mean(2)
    rgb = rgb + .32 * (lum - blur(lum, 40))[..., None]          # clarity (local contrast), kept below the HDR look
    rgb = np.clip(rgb, 0, 1)
    lum = rgb.mean(2, keepdims=True)
    rgb = rgb * ((lum + .12 * np.sin(np.pi * lum) * (lum - .5) * 2) / np.maximum(lum, 1e-4))   # S-curve
    g = rgb.mean(2, keepdims=True)
    sat = rgb.max(2, keepdims=True) - rgb.min(2, keepdims=True)
    rgb = g + (rgb - g) * (1 + .22 * (1 - np.clip(sat / .45, 0, 1)))    # vibrance: lift the muted colours most
    rgb = rgb * (1 + (1 - np.abs(g * 2 - 1)) * np.array([.03, 0, -.04]))   # warm the mids: no lavender ham
    return sharpen(np.clip(rgb, 0, 1), 1.5, .45)



def boards_on_table():
    """photo 6: both boards as they sat on a table, shot ~25 deg down -> one cut-out, same angle as the set"""
    rgb = np.asarray(Image.open(HERE / "src-boards.png").convert("RGB")).astype(np.float32) / 255
    a = np.asarray(Image.open(HERE / "mask-boards.png").convert("L")).astype(np.float32) / 255
    # rose glass standing behind the baguettes: cut along the bread tops
    zoom = [(150, 0), (1050, 0), (1050, 560), (900, 520), (740, 490), (700, 470), (560, 445), (520, 415), (400, 385), (240, 365), (150, 420)]
    m = Image.new("L", (a.shape[1], a.shape[0]))
    ImageDraw.Draw(m).polygon([(1100 + x / 3, y / 3) for x, y in zoom], fill=255)
    a = a * (1 - blur(np.asarray(m).astype(np.float32) / 255, 1.2))
    solid = ndimage.binary_opening(ndimage.binary_fill_holes(a > .5), iterations=2)
    lab, n = ndimage.label(solid)
    size = np.bincount(lab.ravel())[1:]
    keep = np.isin(lab, np.where(size > size.max() * .05)[0] + 1)          # the two trays (+ bowls), no crumbs or ghosts
    a = np.maximum(a, blur(keep.astype(np.float32), 1.0) * (a > .2)) * blur(keep.astype(np.float32), 1.5)
    rgb = food_grade(rgb, keep)
    lum = rgb.mean(2, keepdims=True)
    rgb = rgb * (1 - .14 * np.clip((lum - .74) / .26, 0, 1))         # roll off the bread faces so they don't blow out
    ys, xs = np.where(keep)
    y0, y1, x0, x1 = max(ys.min() - 6, 0), ys.max() + 6, max(xs.min() - 6, 0), xs.max() + 6
    rgb, a = rgb[y0:y1, x0:x1], a[y0:y1, x0:x1].copy()
    # stray sliver of rim past the cheese tray's back-right corner
    m = Image.new("L", (a.shape[1], a.shape[0]))
    sliver = [(505, 200), (616, 200), (616, 600), (445, 600), (445, 560), (470, 440), (500, 330)]
    ImageDraw.Draw(m).polygon([(1340 + x / 4, 150 + y / 4) for x, y in sliver], fill=255)
    a *= 1 - np.asarray(m).astype(np.float32) / 255
    save(rgb, a, "boards-table.png")


# ---------------- set: blue velvet curtain + wooden table in perspective (after the Seabird ref) ----------------
# table = square seen from above-front, back corner pointing up; corners in css px: back, right, left, front
# tuned so the table foreshortens like the board photo (bowl rims ~0.4 tall/wide, camera ~25 deg down)
SETS = {"post": ((1080, 1350), (522, 790), (2200, 990), (-900, 1313), (900, 3655)),
        "story": ((1080, 1920), (532, 1075), (2200, 1225), (-900, 1530), (900, 3240))}


def homography(src, dst):
    """3x3 H with dst ~ H @ src for 4 point pairs"""
    A, bb = [], []
    for (x, y), (u, v) in zip(src, dst):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        bb += [u, v]
    return np.append(np.linalg.solve(np.array(A, float), np.array(bb, float)), 1).reshape(3, 3)


def curtain(size):
    """Pexels 4722577 red velvet stage curtain, graded to Steersman Horizon blue (luminance kept, colour remapped)"""
    im = Image.open(WEB / "set" / "full-4722577.jpg").convert("RGB").crop((0, 0, 3700, 4160))
    w, h = size
    sc = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
    x0 = (im.width - w) // 2
    v = np.asarray(im.crop((x0, 0, x0 + w, h))).astype(np.float32)[..., 0] / 255
    lo, hi = np.percentile(v, [2, 99.5])
    v = np.clip((v - lo) / (hi - lo), 0, 1)
    stops = np.array([[0, 5, 14], [0, 40, 80], [0, 66, 124], [60, 118, 178]], np.float32) / 255   # Steersman Horizon #003C71 velvet
    t = np.array([0, .45, .8, 1])
    return np.stack([np.interp(v, t, stops[:, c]) for c in range(3)], 2)


def set_bg(fmt, scale=2):
    (W, H), B, R, L, F = SETS[fmt]
    W2, H2 = W * scale, H * scale
    yy, xx = np.mgrid[0:H2, 0:W2].astype(np.float32) / scale       # css px
    # curtain, lit from the upper left, falling into shadow at the sides and toward the table
    cur = curtain((W2, H2))
    lit = .40 + .70 * np.exp(-(((xx - W * .42) / (W * .48)) ** 2 + ((yy - H * .32) / (H * .42)) ** 2))
    cur = cur * lit[..., None]
    # table: wood photo mapped onto the square
    wood = Image.open(WEB / "set" / "full-6544938.jpg").convert("RGB")       # Pexels smooth oak planks
    wood = wood.resize((wood.width // 2, wood.height // 2), Image.LANCZOS)
    v = np.asarray(wood).astype(np.float32).mean(2) / 255                  # pale raw oak -> warm medium-brown stain
    lo, hi = np.percentile(v, [1, 99.5])
    v = np.clip((v - lo) / (hi - lo), 0, 1)
    ramp = np.array([[38, 18, 8], [112, 60, 28], [168, 104, 58], [214, 160, 104]], np.float32) / 255
    v = np.stack([np.interp(v, [0, .35, .7, 1], ramp[:, c]) for c in range(3)], 2)
    wood = Image.fromarray((v * 255 + .5).astype(np.uint8))
    S = min(wood.size)
    Hm = homography([B, R, L, F], [(0, 0), (S, 0), (0, S), (S, S)])
    Ho = Hm @ np.diag([1 / scale, 1 / scale, 1])                      # output px (2x) -> texture
    co = (Ho / Ho[2, 2]).ravel()[:8]
    tab = np.asarray(wood.crop((0, 0, S, S)).transform((W2, H2), Image.PERSPECTIVE, tuple(co), Image.BICUBIC)).astype(np.float32) / 255
    m = Image.new("L", (W2, H2))
    ImageDraw.Draw(m).polygon([tuple(np.array(p) * scale) for p in (B, R, F, L)], fill=255)
    m = blur(np.asarray(m).astype(np.float32) / 255, .8)
    # sunlight: warm pool on the middle of the table, falling off to a shaded front-left corner and far right
    d = ((xx - W * .46) / (W * .62)) ** 2 + ((yy - (B[1] + H) / 2 * 1.02) / (H * .30)) ** 2
    sun = .42 + .95 * np.exp(-d * 1.2)
    sun *= 1 - .45 * np.clip(((W * .15 - xx) / W + (yy - H * .85) / H) * 2.2, 0, 1)
    tab = tab * sun[..., None] * np.array([1.06, .98, .88])
    # back edges of the table catch the light: thin bright lip
    lip = np.zeros((H2, W2), np.float32)
    lm = Image.new("L", (W2, H2))
    ImageDraw.Draw(lm).line([tuple(np.array(L) * scale), tuple(np.array(B) * scale), tuple(np.array(R) * scale)], fill=255, width=3 * scale)
    lip = blur(np.asarray(lm).astype(np.float32) / 255, 1.2) * .35
    # the table's edge throws a soft shadow onto the curtain just above it
    above = blur(m, 14 * scale) * (1 - m)
    cur = cur * (1 - .55 * above)[..., None]
    out = cur * (1 - m[..., None]) + tab * m[..., None] + lip[..., None] * np.array([1, .86, .66]) * m[..., None]
    Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8)).save(OUT / f"set-{fmt}.jpg", quality=93)


def relight(name, kind):
    """match the set: low warm sun from the left, blue fill off the curtain on the right, warm bounce off the table"""
    im = Image.open(OUT / f"{name}.png").convert("RGBA")
    if name.split("-")[-1] in STRAIGHT:
        im = im.rotate(STRAIGHT[name.split("-")[-1]], Image.BICUBIC, expand=True)
        im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox())
    a = np.asarray(im).astype(np.float32) / 255
    rgb, al = a[..., :3], a[..., 3]
    h, w = al.shape
    if kind == "bottle":
        m = al > .5
        l = np.where(m.any(1), m.argmax(1), 0)
        r = np.where(m.any(1), w - 1 - m[:, ::-1].argmax(1), w - 1)
        u = (np.arange(w)[None] - (l + r)[:, None] / 2) / np.maximum((r - l)[:, None] / 2, 1)   # -1 sun side .. 1 shade side
        key, shade, rim = np.clip(-u, 0, 1) ** 1.5, np.clip(u, 0, 1) ** 1.2, np.clip((u - .78) / .22, 0, 1)
        bounce = np.clip((np.linspace(0, 1, h)[:, None] - .9) / .1, 0, 1) * np.ones((1, w))
        rgb = rgb * (1 + .24 * key[..., None] * np.array([1, .8, .5])) * (1 - .32 * shade[..., None])
        rgb = rgb + .06 * rim[..., None] * np.array([.1, .35, .75]) + .07 * bounce[..., None] * np.array([1, .6, .28])
    else:                                       # board lying flat: falls off away from the sun
        g = 1.12 - .26 * np.linspace(0, 1, w)[None, :]
        rgb = rgb * g[..., None] * np.array([1.04, 1, .92])
    out = np.dstack([np.clip(rgb, 0, 1), al])
    Image.fromarray((out * 255 + .5).astype(np.uint8), "RGBA").save(OUT / f"{name}-lit.png")


if __name__ == "__main__":
    set_bg("post")
    set_bg("story")
    glass("red")
    glass("white")
    bottle("tempranillo")
    bottle("verdejo")
    boards_on_table()
    for n in ("bottle-tempranillo", "bottle-verdejo"):
        relight(n, "bottle")
    relight("boards-table", "board")
    print("assets ok")
