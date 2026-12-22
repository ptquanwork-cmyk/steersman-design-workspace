"""Prep vector assets for the Union Jack's Geordie Brown Ale label.

1. assets/uj-logo.pdf  -> work/logo.svg   (client vector logo, cropped to its bbox)
2. assets/jack-sketch.png (744px raster) -> work/jack.json
   Logo on the beanie is erased (the vector logo is drawn on top in build.py),
   the sketch is upscaled 4x and split into 3 ink tones, each traced to vector
   paths with vtracer. Result: a 3-tone screen-print style vector portrait.
"""
import sys, json, re, io
from pathlib import Path
sys.path.insert(0, r"C:\Users\quanp\AppData\Local\Temp\claude\30b03375761678a6\1c776a64-d7c5-483c-9c46-a36c9148fd00\scratchpad\pylib")
import fitz, numpy as np, vtracer
from PIL import Image, ImageFilter

HERE = Path(__file__).parent
A, W = HERE / "assets", HERE / "work"
W.mkdir(exist_ok=True)

# ---------- logo ----------
doc = fitz.open(A / "uj-logo.pdf"); page = doc[0]
bb = fitz.Rect()
for d in page.get_drawings():
    bb |= d["rect"]
svg = page.get_svg_image(text_as_path=True)
svg = re.sub(r'viewBox="[^"]*"', f'viewBox="{bb.x0:.3f} {bb.y0:.3f} {bb.width:.3f} {bb.height:.3f}"', svg, 1)
svg = re.sub(r'width="[^"]*" height="[^"]*"', f'width="{bb.width:.3f}" height="{bb.height:.3f}"', svg, 1)
(W / "logo.svg").write_text(svg, encoding="utf-8")

# red bbox of the vector logo (pt) vs raster logo on the beanie (px) -> alignment
Z = 4
pix = page.get_pixmap(matrix=fitz.Matrix(Z, Z), alpha=False)
lv = np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, 3).astype(int)
def red_bbox(rgb):
    m = (rgb[..., 0] > 150) & (rgb[..., 1] < 80) & (rgb[..., 2] < 110)
    ys, xs = np.nonzero(m)
    return xs.min(), xs.max(), ys.min(), ys.max()
vx0, vx1, vy0, vy1 = [v / Z for v in red_bbox(lv)]
sk = np.array(Image.open(A / "jack-sketch.png").convert("RGB")).astype(int)
rx0, rx1, ry0, ry1 = red_bbox(sk)
s = (rx1 - rx0) / (vx1 - vx0)                     # px per pt
sy = (ry1 - ry0) / (vy1 - vy0)
assert abs(s / sy - 1) < 0.03, (s, sy)            # same aspect -> it is the same logo
logo_px = dict(x=rx0 - (vx0 - bb.x0) * s, y=ry0 - (vy0 - bb.y0) * s, w=bb.width * s, h=bb.height * s)

# ---------- erase raster logo (vector silhouette, dilated) ----------
H = sk.shape[0]
mpix = page.get_pixmap(matrix=fitz.Matrix(s, s), clip=bb, alpha=True)
sil = Image.frombytes("RGBA", (mpix.w, mpix.h), mpix.samples).split()[3]
canvas = Image.new("L", (sk.shape[1], H), 0)
canvas.paste(sil, (round(logo_px["x"]), round(logo_px["y"])))
canvas = canvas.filter(ImageFilter.MaxFilter(9))   # ponytail: 4px grow covers antialias + white keyline
sk[np.array(canvas) > 20] = 255

# ---------- tone split + trace ----------
UP = 4
img = Image.fromarray(sk.astype(np.uint8)).resize((sk.shape[1] * UP, H * UP), Image.LANCZOS)
img = img.filter(ImageFilter.GaussianBlur(1.2))
lum = np.asarray(img.convert("L")).astype(int)
TONES = {"light": 232, "mid": 175, "ink": 118}      # luminance cut-offs (lower = darker)
from scipy import ndimage
# base = solid silhouette (holes filled) -> knocks the sunburst out behind the face
sil = ndimage.binary_fill_holes(ndimage.binary_closing(lum < 240, iterations=12))
masks = {"base": sil, **{n: lum < t for n, t in TONES.items()}}
layers = {}
for name, on in masks.items():
    m = np.where(on, 0, 255).astype(np.uint8)       # black = ink
    buf = io.BytesIO(); Image.fromarray(m).save(buf, "PNG")
    cfg = vtracer.Config(clustering="bw", binary_threshold=128, mode="spline", filter_speckle=6,
                         corner_threshold=60, length_threshold=4.0, splice_threshold=45, path_precision=1)
    out = vtracer.convert_bytes(buf.getvalue(), cfg, format="png")
    if name == "light": (W / "trace-sample.svg").write_text(out[:3000])
    paths = re.findall(r'<path d="([^"]+)"[^>]*?(?:transform="translate\(([-\d.]+),([-\d.]+)\)")?', out)
    layers[name] = [(d, float(x or 0), float(y or 0)) for d, x, y in paths]
    print(name, len(paths), "paths", sum(len(d) for d, _, _ in paths) // 1024, "KB")

json.dump(dict(size=[sk.shape[1] * UP, H * UP], up=UP, logo_px=logo_px, logo_bb=[bb.x0, bb.y0, bb.width, bb.height],
               layers=layers), open(W / "jack.json", "w"))
print("logo on sketch (px):", {k: round(v, 1) for k, v in logo_px.items()})
