"""Export every post element as a plain transparent PNG -> cut-outs/ (for Canva / reuse).
py -3.12 work/cutouts.py"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
A, OUT = ROOT / "assets", ROOT / "cut-outs"
OUT.mkdir(exist_ok=True)
# backgrounds the glass alpha is fitted over: black, white, Horizon, table wood, cream
BGS = np.array([[0, 0, 0], [255, 255, 255], [0, 60, 113], [168, 104, 58], [255, 248, 236]]) / 255


def f32(name):
    return np.asarray(Image.open(A / name).convert("RGB")).astype(np.float32) / 255


def glass_rgba(kind):
    """The post draws a glass as screen(W) -> multiply(T) -> screen(R): out = A*bg + B per channel.
    A normal PNG gives (1-a)*bg + a*C, so fit the alpha a and colour C that match best over BGS
    (least squares: 1-a = variance-weighted mean of A, C carries the wine tint at the mean bg)."""
    T, R, W = (f32(f"glass-{kind}-{t}.png") for t in "TRW")
    Am = (1 - W) * T * (1 - R)
    B = W * T * (1 - R) + R
    mu, var = BGS.mean(0), BGS.var(0)
    keep = np.clip((Am * var).sum(2) / var.sum(), 0, 1)          # = 1 - a
    a = 1 - keep
    C = np.clip((B + (Am - keep[..., None]) * mu) / np.maximum(a, 1e-3)[..., None], 0, 1)
    a[a < 2 / 255] = 0
    return np.dstack([C, a]), (Am, B)


def fill_holes(rgba):
    """rembg left a few see-through slivers inside the trays: fill them from the surrounding pixels."""
    m = rgba[..., 3] > .5
    holes = ndimage.binary_fill_holes(m) & ~m
    w = ndimage.gaussian_filter(m.astype(np.float32), 5)
    for c in range(3):
        est = ndimage.gaussian_filter(rgba[..., c] * m, 5) / np.maximum(w, 1e-4)
        rgba[..., c][holes] = est[holes]
    rgba[..., 3][holes] = 1
    return rgba


def crop(rgba):
    ys, xs = np.where(rgba[..., 3] > 3 / 255)
    return rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()


def cheese_side(c, x_end=505):
    """The cold-cut tray hid the left part of the cheese tray's dark front side (and left a ragged bite).
    Rebuild that side as a band under the rim, thickness and colour taken from the visible part on the right."""
    a, lum = c[..., 3], c[..., :3].mean(2)
    H = a.shape[0]
    low = np.array([max(np.where((a[:, x] > .5) & (lum[:, x] > .22))[0], default=-99) for x in range(x_end + 40)])
    fit = np.polyval(np.polyfit(np.arange(100, 430), low[100:430], 1), np.arange(x_end + 40))
    rim = np.where(np.abs(low - fit) < 4, low, fit)                     # real edge, line where it is ragged
    bot = np.array([np.where(a[:, x] > .5)[0].max() for x in range(x_end, x_end + 40)])
    h_end = float(np.mean(bot - rim[x_end:]))
    prof = np.array([[c[int(rim[x] + 1 + t * (bot[x - x_end] - rim[x] - 1)), x, :3]
                      for x in range(x_end, x_end + 40)] for t in np.linspace(0, 1, 16)]).mean(1)
    for x in range(x_end):
        if low[x] < 0:                                                   # empty column at the far tip
            continue
        y0, h = int(rim[x]) + 1, h_end * (.62 + .38 * x / x_end)          # thinner as the tray recedes
        c[y0:, x, 3] = 0
        ys = np.arange(y0, min(H, y0 + int(h) + 2))
        t = (ys - y0) / h
        c[ys, x, :3] = np.array([np.interp(np.clip(t, 0, 1), np.linspace(0, 1, 16), prof[:, k]) for k in range(3)]).T
        c[ys, x, 3] = np.clip(h - (ys - y0), 0, 1)
    return c


def save(rgba, name):
    im = Image.fromarray((np.clip(rgba, 0, 1) * 255 + .5).astype(np.uint8), "RGBA")
    im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 3 else 0).getbbox())
    im.save(OUT / name, optimize=True)
    print(name, im.size)


if __name__ == "__main__":
    for src, dst in (("bottle-tempranillo-lit", "01-Bayanegra-Tempranillo-bottle"),
                     ("bottle-verdejo-lit", "02-Bayanegra-Verdejo-bottle")):
        save(np.asarray(Image.open(A / f"{src}.png")).astype(np.float32) / 255, f"{dst}.png")

    # ponytail: 03/04 glasses now come from work/stemless.py (client's stemless glass); stemmed set kept as -stemmed
    for kind, dst in (("red", "03-Red-wine-glass-stemmed"), ("white", "04-White-wine-glass-stemmed")):
        rgba, (Am, B) = glass_rgba(kind)
        save(rgba, f"{dst}.png")
        for bg in BGS[2:4]:   # check: PNG over Horizon / wood vs the post's real blend
            err = np.abs(((1 - rgba[..., 3:]) * bg + rgba[..., 3:] * rgba[..., :3]) - (Am * bg + B))
            print(f"  {kind} glass vs post blend over {np.round(bg * 255)}: mean err {err.mean() * 255:.1f}/255")

    # the two trays touch: split along the gap between the cheese tray's front rim and the cold-cut rim
    boards = fill_holes(np.asarray(Image.open(A / "boards-table-lit.png")).astype(np.float32) / 255)
    seam = Image.new("L", (boards.shape[1], boards.shape[0]), 0)
    ImageDraw.Draw(seam).polygon([(0, 0), (585, 0), (585, 255), (900, 328), (1000, 346), (1040, 377),
                                  (1063, 390), (1090, 420), (1090, 768), (0, 768)], fill=255)
    cold = np.asarray(seam).astype(np.float32)[..., None] / 255
    tip = np.zeros(cold.shape[:2], bool)
    tip[365:410, 1015:1070] = True                      # cheese-tray shadow sliver hugging the cold-cut corner
    cold[tip & (boards[..., :3].mean(2) < .12)] = 0
    save(boards * np.dstack([np.ones_like(cold)] * 3 + [cold]), "05-Cold-cut-platter.png")
    save(cheese_side(crop(boards * np.dstack([np.ones_like(cold)] * 3 + [1 - cold]))), "06-Cheese-platter.png")
    save(boards, "07-Both-platters-as-in-post.png")
