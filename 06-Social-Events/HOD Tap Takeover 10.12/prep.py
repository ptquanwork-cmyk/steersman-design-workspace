# HOD x Steersman tap takeover - teaser art layers.
# Figma-AI photos on chroma green (assets/gen-*.png) -> keyed cutouts -> 1-bit "xerox stamp" in Canvas cream
# (Suelo x Pablo ref look), plus the can silhouette as a lighter-blue blob (Oslow ref's cup blob).
# Output: assets/el-*.png (transparent). Run: py -3.12 prep.py
import os
import numpy as np
from PIL import Image, ImageFilter

A = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')
CREAM, BLOB = (245, 225, 164), (26, 81, 133)   # Canvas #F5E1A4 ink; blob = Horizon lifted ~12% (#1A5185)
GRAIN = 1.0     # knob: xerox grain clump size (px at source res)


def key(name):
    """chroma-green key -> (rgb float, alpha bool) cropped to the object."""
    a = np.asarray(Image.open(os.path.join(A, f'gen-{name}.png')).convert('RGB')).astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    gdom = g - np.maximum(r, b)
    m = gdom < 60                                   # object = not strongly green
    m = np.asarray(Image.fromarray(m).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3)))
    a[..., 1] = np.minimum(g, np.maximum(r, b) + 10)  # despill
    ys, xs = np.where(m); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    return a[y0:y1, x0:x1], m[y0:y1, x0:x1]


def noise(h, w, sigma, seed):
    rng = np.random.default_rng(seed)
    n = Image.fromarray((rng.random((h, w)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(sigma))
    n = np.asarray(n, float); return (n - n.min()) / (n.max() - n.min())


def stamp(name, gamma=1.0, outline=3, seed=1):
    rgb, m = key(name)
    g = rgb @ [.3, .59, .11] / 255
    lo, hi = np.percentile(g[m], [4, 96]); g = np.clip((g - lo) / (hi - lo), 0, 1) ** gamma
    h, w = m.shape
    n = noise(h, w, GRAIN, seed)
    n = np.clip((n - .5) * 2.8 + .5, 0, 1)            # widen so mid-greys break into grain
    ink = (g > n) & m
    edge = np.asarray(Image.fromarray(m).filter(ImageFilter.MaxFilter(outline * 2 + 1))) & ~np.asarray(
        Image.fromarray(m).filter(ImageFilter.MinFilter(3)))
    ink |= edge
    wear = noise(h, w, 6, seed + 7) > .78             # worn print: knock out patches of specks
    ink &= ~(wear & (noise(h, w, .7, seed + 9) > .55))
    out = np.zeros((h, w, 4), np.uint8); out[..., :3] = CREAM; out[..., 3] = ink * 255
    Image.fromarray(out).save(os.path.join(A, f'el-{name}.png'))
    return m


def blob(m):
    """Can silhouette -> soft-edged lighter-blue blob, slightly rough like the Oslow cup."""
    h, w = m.shape
    rough = noise(h, w, 4, 3) - .5
    d = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)), float) / 255
    a = (d + rough * .25) > .5
    out = np.zeros((h, w, 4), np.uint8); out[..., :3] = BLOB; out[..., 3] = a * 255
    Image.fromarray(out).save(os.path.join(A, 'el-blob.png'))


if __name__ == '__main__':
    stamp('tap', gamma=.9, seed=1)
    can = stamp('can', gamma=1.1, seed=2)
    stamp('glass', gamma=.8, seed=3)
    blob(can)
    for n in ('tap', 'can', 'glass', 'blob'):
        im = Image.open(os.path.join(A, f'el-{n}.png')); a = np.asarray(im)[..., 3]
        assert a.any() and a.mean() < 250, n
        print(n, im.size, f'ink {a.mean() / 2.55:.0f}%')
