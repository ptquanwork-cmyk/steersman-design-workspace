"""One-off asset prep: key the Amorano logo off white (script + tagline -> cream, food art kept), fill see-through holes in the plate cut-outs."""
import pathlib
import numpy as np
from PIL import Image
from scipy import ndimage as nd
A = pathlib.Path(__file__).parent / "assets"
CREAM = (255, 246, 226)

im = np.asarray(Image.open(A / "amorano-logo-source.jpg").convert("RGB")).astype(float)
dark = 255 - im.min(2)
lab, n = nd.label(dark > 40)
boxes = nd.find_objects(lab)
sizes = nd.sum(np.ones_like(lab), lab, range(1, n + 1))
food = 1 + max((i for i, b in enumerate(boxes) if b[0].stop > 430 and b[0].start < 340), key=lambda i: sizes[i])
art = nd.binary_fill_holes(lab == food)                       # pasta + tomato + basil silhouette
art &= ~((im.min(2) > 205) & (np.arange(im.shape[0])[:, None] > 418) & (np.arange(im.shape[1]) > 785))  # printed ground shadow under the tomato
art = nd.binary_opening(art, iterations=1)
near = nd.binary_dilation(art, iterations=14)
a = np.clip(dark / 205, 0, 1); a[a < .06] = 0                 # script red / tagline gold: coverage from darkness
ys = np.arange(im.shape[0])[:, None]
a = np.where(ys > 450, np.clip(dark / 185, 0, 1) * (dark > 14), a)
rgb = np.empty_like(im); rgb[:] = CREAM
soft = nd.gaussian_filter(nd.binary_erosion(art, iterations=1).astype(float), .8)
keep = near & ~np.isin(lab, [i + 1 for i, b in enumerate(boxes) if i + 1 != food and sizes[i] > 1500])
a = np.where(keep, soft, a); rgb[keep] = im[keep]
out = Image.fromarray(np.dstack([rgb, a * 255]).round().astype("uint8"), "RGBA")
out.crop(out.getchannel("A").point(lambda v: 255 * (v > 30)).getbbox()).save(A / "amorano-logo-cream.png")

for f in A.glob("plate-*.png"):
    p = Image.open(f); al = np.asarray(p.getchannel("A"))
    solid = nd.binary_erosion(nd.binary_fill_holes(al > 128), iterations=3)
    white = Image.new("RGBA", p.size, (236, 233, 230, 255)); white.alpha_composite(p)   # plate white behind the holes
    p.paste(white, (0, 0), Image.fromarray((solid * 255).astype("uint8"))); p.save(f)
