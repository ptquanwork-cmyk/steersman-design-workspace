"""One bottle for all 4 beers: each label is remapped onto the Dark Horse photo (its glass, cap, droplets, light).
All Steersman beer labels share one die-cut (white outline, arched top, black name band), so per column we find the
label's top/bottom outline in the source and stretch that column onto Dark Horse's outline.
-> assets/bottle-<slug>.png. Run: py -3.12 labels.py   (debug overlays: assets/dbg-<slug>.png)
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).parent
ROOT = HERE.parent
A = HERE / "assets"
BOT = ROOT / "../06-Social-Events/Xmas Carousel 25.12/new-bottles"
KIT = ROOT / "../01-Elements/Package to understand Steerman/Steersman-Marketing-Brand-Kit-2026-10-06/07-Products-Transparent-8"
SRC = {"dark-horse": BOT / "dark-horse.png", "flying-bees": BOT / "flying-bees.png",
       "hoppy-monster": BOT / "hoppy-monster.png", "space-pirate": KIT / "08-Space-Pirate-Craft-Beer.png"}
# search bands as fractions of bottle height (label top outline / bottom outline)
TOP, BOTTOM = (.40, .56), (.86, .97)


def load(p):
    im = Image.open(p).convert("RGBA")
    return im.crop(im.getchannel("A").point(lambda v: 255 if v > 60 else 0).getbbox())


def white(rgb):
    mx, mn = rgb.max(-1), rgb.min(-1)
    return (mn > 150) & (mx - mn < 70)  # the label's white/cream outline


def first_edge(col, n=3):
    """index of the first run of >= n white pixels that has non-white right before it (an outline, not a highlight blob)"""
    r = col.copy()
    for k in range(1, n):
        r[:-k] &= col[k:]
    r[1:] &= ~col[:-1]
    r[0] = False
    i = np.nonzero(r)[0]
    return i[0] if len(i) else -1


def robust(raw, w):
    """drop detections far from a wide running median (droplets, glass highlights), fill gaps, light smoothing"""
    xs = np.nonzero(raw >= 0)[0]
    v = np.interp(np.arange(w), xs, raw[xs])
    k = 4  # narrow: keeps the steep perspective curl at the cylinder edges (mirror check already removed highlights)
    pad = np.pad(v, k, mode="edge")
    ref = np.array([np.median(pad[i:i + 2 * k + 1]) for i in range(w)])
    ok = (raw >= 0) & (np.abs(raw - ref) < 6)
    xs = np.nonzero(ok)[0]
    v = np.interp(np.arange(w), xs, raw[xs])
    return np.convolve(np.pad(v, 3, mode="edge"), np.ones(7) / 7, "valid")


def outline(im):
    """per column: label top / bottom outline y, and the silhouette x-range at the label's mid row"""
    rgb = np.asarray(im.convert("RGB")).astype(int)
    al = np.asarray(im.getchannel("A"))
    h, w = al.shape
    wt = white(rgb)
    t0, t1 = int(TOP[0] * h), int(TOP[1] * h)
    b0, b1 = int(BOTTOM[0] * h), int(BOTTOM[1] * h)
    top, bot = np.full(w, -1.0), np.full(w, -1.0)
    for x in range(w):
        if al[(t1 + b0) // 2, x] < 128:
            continue
        i = first_edge(wt[t0:t1, x]);       top[x] = t0 + i if i >= 0 else -1
        i = first_edge(wt[b0:b1, x][::-1]); bot[x] = b1 - 1 - i if i >= 0 else -1
    xs = np.nonzero(al[(t1 + b0) // 2] > 128)[0]
    # glass highlights are always caught ABOVE the real top outline (below the real bottom one); the die is
    # symmetric, so a column far above / below its mirror column is a highlight -> take the mirror's value
    mir = np.clip(np.round(xs.min() + xs.max() - np.arange(w)).astype(int), 0, w - 1)
    tm, bm = top[mir], bot[mir]
    top = np.where((top < 0) | ((tm >= 0) & (top < tm - 15)), tm, top)
    bot = np.where((bot < 0) | ((bm >= 0) & (bot > bm + 15)), bm, bot)
    return robust(top, w), robust(bot, w), xs.min(), xs.max()


def smooth_fit(v, x0, x1, deg=6, it=4):
    """outlier-trimmed polynomial through a source outline (only used for the src label, whose edge is a clean curve)"""
    xs = np.arange(x0, x1 + 1); ys = v[x0:x1 + 1]; keep = np.ones_like(xs, bool)
    t = (xs - (x0 + x1) / 2) / ((x1 - x0) / 2)
    for _ in range(it):
        c = np.polyfit(t[keep], ys[keep], deg)
        r = np.abs(np.polyval(c, t) - ys)
        keep = r < max(2.5, np.percentile(r, 80))
    out = v.copy(); out[x0:x1 + 1] = np.polyval(c, t)
    return out


def thickness(im, top, bot):
    """median white-outline thickness (px) at the top and bottom edges, central columns"""
    wt = white(np.asarray(im.convert("RGB")).astype(int))
    w = wt.shape[1]
    tt, tb = [], []
    for x in range(int(w * .3), int(w * .7)):
        y = int(round(top[x])); n = 0
        while y + n < wt.shape[0] and wt[y + n, x]: n += 1
        tt.append(n)
        y = int(round(bot[x])); n = 0
        while y - n > 0 and wt[y - n, x]: n += 1
        tb.append(n)
    return np.median(tt), np.median(tb)


def remap(src, dst, shade=0.0):
    """paste src's label INTERIOR inside dst's own white die-cut outline (kept, so all edges match):
    x by silhouette, y anchored on the bottom outline with one shared scale, src rows clamped to its interior"""
    ts, bs, sx0, sx1 = outline(src)
    ts, bs = smooth_fit(ts, sx0, sx1), smooth_fit(bs, sx0, sx1)
    td, bd, dx0, dx1 = outline(dst)
    sot, sob = thickness(src, ts, bs)
    dot, dob = thickness(dst, td, bd)
    ts, bs = ts + sot + 1, bs - sob - 1          # src interior
    td, bd = td + dot, bd - dob                  # dst interior (outline stays dst's)
    cs, cd = slice(int(len(ts) * .4), int(len(ts) * .6)), slice(int(len(td) * .4), int(len(td) * .6))
    k = np.median(bs[cs] - ts[cs]) / np.median(bd[cd] - td[cd])  # src label height / dst label height
    S = np.asarray(src).astype(np.float32)
    out = np.asarray(dst).astype(np.float32).copy()
    for x in range(dx0, dx1 + 1):
        u = sx0 + (x - dx0) / (dx1 - dx0) * (sx1 - sx0)
        xi = int(np.clip(round(u), 0, S.shape[1] - 1))
        ys = np.arange(int(np.ceil(td[x] - 1)), int(np.floor(bd[x])) + 1)  # -1: no sliver of dst art under its outline
        v = np.clip(bs[xi] - (bd[x] - ys) * k, ts[xi], bs[xi])   # never sample src glass
        y0 = np.clip(np.floor(v).astype(int), 0, S.shape[0] - 2); f = (v - y0)[:, None]
        col = S[y0, xi] * (1 - f) + S[y0 + 1, xi] * f
        xn = (x - (dx0 + dx1) / 2) / ((dx1 - dx0) / 2)   # flat CG label: add the photos' cylinder falloff
        out[ys, x, :3] = col[:, :3] * (1 - shade * abs(xn) ** 2.4)
    return Image.fromarray(np.uint8(np.clip(out, 0, 255)), "RGBA"), (td, bd, dx0, dx1)


def debug(im, td, bd, x0, x1, name):
    d = im.convert("RGB").copy(); dr = ImageDraw.Draw(d)
    dr.line([(x, td[x]) for x in range(x0, x1 + 1)], fill=(0, 255, 255), width=2)
    dr.line([(x, bd[x]) for x in range(x0, x1 + 1)], fill=(255, 0, 255), width=2)
    d.save(A / f"dbg-{name}.png")


if __name__ == "__main__":
    dh = load(SRC["dark-horse"])
    for name, p in SRC.items():
        src = load(p)
        t, b, x0, x1 = outline(src)
        debug(src, t, b, x0, x1, name)
        if name == "dark-horse":
            dh.save(A / "bottle-dark-horse.png"); continue
        src = src.resize((round(src.width * dh.height / src.height), dh.height), Image.LANCZOS)
        out, _ = remap(src, dh, shade=.28 if name == "space-pirate" else 0)
        out.save(A / f"bottle-{name}.png"); print(name, "ok")
