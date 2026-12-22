# Cut the 4 new-label can renders (same 3D template, white bg + soft floor shadow) -> new-cans/*.png
# Mask = per-row left/right silhouette edge from all 4 images (can is convex per row), so shadow never leaks in.
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

D = Path(__file__).parent / "new-cans"
NAMES = ["peach", "pink-guava", "mango", "tropical-punch"]
T = 228  # silver edge <= ~222, floor shadow >= ~233

ims = {n: Image.open(D / f"{n}.jpg").convert("RGB") for n in NAMES}
g = np.min([np.asarray(im.convert("L")) for im in ims.values()], axis=0)  # union of the 4
H, W = g.shape
mask = np.zeros((H, W), np.float32)
dark = g < T
rows = np.where(dark.any(1))[0]
for y in rows:
    xs = np.where(dark[y])[0]
    mask[y, xs[0]:xs[-1] + 1] = 1
# keep the main body only (drop stray specks), then a lens-like soft edge
m = Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(.8))
bbox = m.point(lambda v: 255 if v > 128 else 0).getbbox()
for n, im in ims.items():
    out = im.convert("RGBA")
    out.putalpha(m)
    out.crop(bbox).save(D / f"{n}.png")
    print(n, bbox)

if __name__ == "__main__":
    # self-check: corners transparent, can centre opaque
    a = np.asarray(Image.open(D / "peach.png"))[..., 3]
    assert a[0, 0] == 0 and a[-1, -1] == 0 and a[a.shape[0] // 2, a.shape[1] // 2] == 255
    print("ok", a.shape)
