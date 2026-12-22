"""Client's stemless glass (src/stemless-glass.jpg, real photo on white) with red / white wine poured in.
Wine = Beer-Lambert tint multiplied into the real glass photo (colours sampled from the real wine shots),
then white -> alpha so the cut-outs drop onto any light page.  py -3.12 work/stemless.py"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "cut-outs"
S = 4                                                    # 500 px photo -> 2000 px
# all geometry below in source-photo pixels (measured on the 500 px jpg)
CX = 250.0
RIM = (63.5, 101.0, 6.5)                                 # rim ellipse: centre y, half width, half height
FLOOR = (396.0, 95.0, 15.0)                              # inner floor of the bowl
FILL = 272.0                                             # wine level (~1/3 of the glass, at the belly)
WINE = {"red": np.array([.24, .008, .03]),               # transmission across the widest chord (real red, p5, deeper)
        "white": np.array([.93, .90, .66])}              # Verdejo: pale straw (real white glass, p50)


def load():
    big = Image.open(ROOT / "src/stemless-glass.jpg").convert("RGB").resize((500 * S,) * 2, Image.LANCZOS)
    big = big.filter(ImageFilter.UnsharpMask(radius=2.5, percent=70, threshold=1))
    I = np.asarray(big).astype(np.float32) / 255
    I = np.clip(I / .985, 0, 1)                          # jpeg off-white -> clean white
    # outline from the real glass only (the photo's soft grey halo under the base is dropped)
    sil = ndimage.binary_fill_holes(ndimage.binary_closing(I.mean(2) < .9, iterations=S * 3))
    lab, n = ndimage.label(sil)
    sil = lab == 1 + np.argmax(ndimage.sum(sil, lab, range(1, n + 1)))
    rim = (np.arange(I.shape[0]) < 80 * S)[:, None] & (I.mean(2) < .985)     # faint back rim sits above it
    keep = ndimage.gaussian_filter((ndimage.binary_dilation(sil, iterations=S) | rim).astype(np.float32), S * .5)
    I = 1 - (1 - I) * keep[..., None]
    return I, sil


def wine(I, sil, kind):
    H, W = sil.shape
    y = (np.arange(H)[:, None] + .5) / S
    x = (np.arange(W)[None, :] + .5) / S
    inner = ndimage.binary_erosion(sil, iterations=3 * S)
    # half width of the bowl on each row -> horizontal path length through the wine
    cols = np.where(inner.any(1), [np.ptp(r.nonzero()[0]) / 2 / S if r.any() else 0 for r in inner], 0)[:, None]
    u = np.clip((x - CX) / np.maximum(cols, 1), -1, 1)
    a_s = cols[int(FILL * S)]                                         # surface half width
    t = (FILL - RIM[0]) / (FLOOR[0] - RIM[0])
    b_s = a_s * ((1 - t) * RIM[2] / RIM[1] + t * FLOOR[2] / FLOOR[1])  # perspective opens up going down
    us = np.clip((x - CX) / a_s, -1, 1)
    top, front = FILL - b_s * np.sqrt(1 - us ** 2), FILL + b_s * np.sqrt(1 - us ** 2)
    uf = (x - CX) / FLOOR[1]
    floor = FLOOR[0] + FLOOR[2] * np.sqrt(np.clip(1 - uf ** 2, 0, 1)) - 40 * np.clip(np.abs(uf) - 1, 0, None)

    def soft(d):                                                       # 1 inside (d > 0), 1-px source feather
        return np.clip(d * S / 2 + .5, 0, 1)

    body = soft(y - top) * soft(floor - y) * ndimage.gaussian_filter(inner.astype(np.float32), S * .6)
    L = np.sqrt(1 - u ** 2) * cols / a_s                               # chord relative to the widest one
    surf = soft(front - y) * soft(y - top)                             # the surface, seen from just above
    L = L * (1 - .15 * surf)
    base = ndimage.gaussian_filter(ndimage.binary_erosion(sil, iterations=6 * S).astype(np.float32), 2 * S) * soft(y - floor) * .6                                 # wine glowing through the thick base
    k = -np.log(WINE[kind])
    T = np.exp(-k * (body * L + base * .8)[..., None])
    J = I * T
    # meniscus: thin bright line where the surface meets the glass at the back, darker at the front
    rim_back = np.exp(-((y - top) * S / 1.6) ** 2) * (np.abs(us) < .985) * inner
    rim_front = np.exp(-((y - front) * S / 1.4) ** 2) * (np.abs(us) < .985) * inner
    J = J + (1 - J) * (.45 if kind == "red" else .3) * rim_back[..., None]
    J = J * (1 - .18 * rim_front[..., None])
    # the window light the glass wall throws over the wine (two soft vertical streaks)
    streak = .14 * np.exp(-((u + .55) / .07) ** 2) + .08 * np.exp(-((u - .7) / .04) ** 2)
    J = J + (1 - J) * (streak * body * (1 - surf) * (1 if kind == "red" else .5))[..., None]
    return np.clip(J, 0, 1)


def to_rgba(J):
    a = 1 - J.min(2)                                                   # white -> alpha (exact over white)
    C = np.where(a[..., None] > 1e-3, (J - (1 - a[..., None])) / np.maximum(a[..., None], 1e-3), 0)
    rgba = np.dstack([np.clip(C, 0, 1), a])
    ys, xs = np.where(a > 3 / 255)
    box = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1))
    return Image.fromarray((rgba[box] * 255 + .5).astype(np.uint8), "RGBA"), box


if __name__ == "__main__":
    I, sil = load()
    for kind, name in (("red", "03-Red-wine-glass"), ("white", "04-White-wine-glass")):
        J = wine(I, sil, kind)
        im, box = to_rgba(J)
        im.save(OUT / f"{name}.png", optimize=True)
        back = Image.new("RGBA", im.size, "white")              # over white it must give back the poured photo
        back.alpha_composite(im)
        err = np.abs(np.asarray(back.convert("RGB")) / 255 - J[box]).max()
        assert err < 4 / 255, err
        print(name, im.size, "max err over white", round(err * 255, 1))
