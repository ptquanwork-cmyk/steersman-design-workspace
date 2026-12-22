"""Chroma-cut the Figma-AI prop sheets (ai/sheet-*.png, pure green bg) into separate trimmed PNGs in el/.
Objects = connected blobs after a 30 px dilation (keeps sparkle trails with their sleigh); named left-to-right,
top-to-bottom with the NAMES lists below. Run: py -3.12 cut.py"""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd

H = Path(__file__).parent
NAMES = {  # reading order (rows top->bottom, then x)
    "sheet-a": ["bells", "pinecone", "candycane", "lamp", "santahat", "stocking", "bauble-gold", "bauble-navy"],
    "sheet-b": ["santa", "sleigh"],
    "sheet-c": ["box-lid", "box-open"],
    "sheet-d": ["bauble-glitter", "bauble-red", "candycane-photo", "ribbon-1", "ribbon-2", "ribbon-3"],
}

def key(rgb):
    r, g, b = [rgb[..., i].astype(np.float32) for i in range(3)]
    spill = g - np.maximum(r, b)                      # >0 = greenish
    a = np.clip(1 - (spill - 40) / 90, 0, 1)          # spill<=40 opaque, >=130 clear
    out = rgb.astype(np.float32).copy()
    out[..., 1] = np.minimum(g, np.maximum(r, b) + 12)  # despill edges/reflections
    return out.clip(0, 255).astype(np.uint8), a

for sheet, names in NAMES.items():
    rgb = np.array(Image.open(H / "ai" / f"{sheet}.png").convert("RGB"))
    col, a = key(rgb)
    solid = a > 0.5
    lab, n = nd.label(nd.binary_dilation(solid, iterations=30))
    objs = []
    for i, sl in enumerate(nd.find_objects(lab), 1):
        m = (lab[sl] == i) & (a[sl] > 0.02)
        if m.sum() < 2000: continue
        objs.append((sl, m))
    nrows = 2 if len(names) > 4 else 1   # rows by blob centre, then x
    cy = lambda o: (o[0][0].start + o[0][0].stop) / 2
    ordered = sorted(objs, key=lambda o: (int(cy(o) * nrows / rgb.shape[0]), o[0][1].start))
    assert len(ordered) == len(names), (sheet, len(ordered), [o[0] for o in ordered])
    for (sl, m), name in zip(ordered, names):
        alpha = (a[sl] * m * 255).astype(np.uint8)
        c = col[sl].copy()
        if name.startswith(("ribbon", "bauble-glitter", "bauble-red")):  # gold picked up green reflections: hue 50-140deg -> gold 44deg
            hsv = np.array(Image.fromarray(c).convert("HSV")); h = hsv[..., 0].astype(int)
            hsv[..., 0] = np.where((h > 35) & (h < 100), 31, h)
            c = np.array(Image.fromarray(hsv, "HSV").convert("RGB"))
        im = Image.fromarray(np.dstack([c, alpha]), "RGBA")
        im = im.crop(im.getbbox())
        im.save(H / "el" / f"{name}.png"); print(sheet, name, im.size)
