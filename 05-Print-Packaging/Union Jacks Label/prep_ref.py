"""Trace the ref-style engraved fisherman (Figma AI, mockup-src/fisherman-engraving.png)
into vector layers -> work/engraving.json   (used by build_ref.py)
"""
import sys, json, re, io
from pathlib import Path
sys.path.insert(0, r"C:\Users\quanp\AppData\Local\Temp\claude\30b03375761678a6\1c776a64-d7c5-483c-9c46-a36c9148fd00\scratchpad\pylib")
import numpy as np, vtracer
from PIL import Image, ImageFilter
from scipy import ndimage

HERE = Path(__file__).parent
src = Image.open(HERE / "mockup-src/fisherman-engraving.png").convert("L")
UP = 3
img = src.resize((src.width * UP, src.height * UP), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.8))
lum = np.asarray(img).astype(int)

sil = ndimage.binary_fill_holes(ndimage.binary_closing(lum < 235, iterations=15))
sil = ndimage.binary_opening(sil, iterations=6)          # drop stray specks around the beard
masks = {"base": sil, "tint": lum < 205, "ink": lum < 150}
layers = {}
for name, on in masks.items():
    buf = io.BytesIO(); Image.fromarray(np.where(on, 0, 255).astype(np.uint8)).save(buf, "PNG")
    cfg = vtracer.Config(clustering="bw", mode="spline", filter_speckle=5, corner_threshold=60,
                         length_threshold=3.5, splice_threshold=45, path_precision=1)
    out = vtracer.convert_bytes(buf.getvalue(), cfg, format="png")
    paths = re.findall(r'<path d="([^"]+)"', out)
    assert "transform" not in out
    layers[name] = paths
    print(name, len(paths), "paths", sum(map(len, paths)) // 1024, "KB")

# feature rows (source px) for placement: top of beanie, eye line from the darkest row band
rows = (np.asarray(src) < 150)
ys = np.nonzero(rows.any(1))[0]
xs_cuff = np.nonzero(rows[300])[0]
json.dump(dict(size=src.size, up=UP, top=int(ys.min()), cuff=[int(xs_cuff.min()), int(xs_cuff.max())],
               layers=layers), open(HERE / "work/engraving.json", "w"))
print("top", ys.min(), "cuff x", xs_cuff.min(), xs_cuff.max())
