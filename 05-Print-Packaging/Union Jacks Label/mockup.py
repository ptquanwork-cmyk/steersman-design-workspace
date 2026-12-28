"""Bottle mockup: wraps the 2 label PNGs onto the Figma-AI bottle photo (no neck label).
  py -3.12 -I mockup.py        (after build.py)      -> output/UJ-Geordie-Brown-Ale-Mockup.png        (options 1, 2)
  py -3.12 -I mockup.py 3 4    (after build_ref.py)  -> output/UJ-Geordie-Brown-Ale-Mockup-Option3-4.png
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont
from scipy.ndimage import map_coordinates, gaussian_filter

HERE = Path(__file__).parent
OUT = HERE / "output"
UP = 2                                   # work at 2x the 1536 px photo so small type stays readable
R_MM, LW, LH = 31.0, 68.0, 93.5          # bottle radius (62 mm dia, 330 ml long-neck), label size (= build.SIZE)
# measured on mockup-src/bottles.png (1x px): body edges at y 520-880, straight wall ~420-890
BOTTLES = [(558.0, 112.5), (975.8, 112.8)]
WALL_MID = 650

photo = Image.open(HERE / "mockup-src/bottles.png").convert("RGB")
photo = photo.resize((photo.width * UP, photo.height * UP), Image.LANCZOS)
P = np.asarray(photo).astype(float) / 255
lum = P.mean(axis=2)
hp = lum - gaussian_filter(lum, 5 * UP)                 # condensation droplets / glints from the photo

OPTS = [int(a) for a in sys.argv[1:]] or [1, 2]
LABEL = lambda i: next(OUT.glob(f"UJ-Geordie-Brown-Ale-Label-Option{i}-*{LW:g}x{LH:g}mm.png"))
for i, (cx, r) in zip(OPTS, BOTTLES):
    cx, r = cx * UP, r * UP
    lab = np.asarray(Image.open(LABEL(i)).convert("RGBA")).astype(float) / 255
    s = r / R_MM                                        # px per mm on the bottle
    tmax = (LW / 2) / R_MM
    x0, x1 = int(cx - r * np.sin(tmax)), int(cx + r * np.sin(tmax)) + 1
    h = LH * s
    y0 = int(WALL_MID * UP - h / 2); y1 = int(y0 + h) + 1
    ys, xs = np.mgrid[y0:y1, x0:x1].astype(float)
    th = np.arcsin(np.clip((xs - cx) / r, -1, 1))
    u = (LW / 2 + th * R_MM) / LW * (lab.shape[1] - 1)
    v = (ys - y0) / h * (lab.shape[0] - 1)
    warped = np.stack([map_coordinates(lab[..., c], [v, u], order=1, mode="constant") for c in range(4)], -1)
    a = warped[..., 3:4]
    rgb = warped[..., :3]
    shade = (0.58 + 0.42 * np.cos(th) ** 0.8) * (1 - 0.10 * np.sin(th))           # round + key light from left
    rgb = rgb * shade[..., None]
    gloss = 0.30 * np.exp(-((th + 0.62) / 0.10) ** 2) + 0.08 * np.exp(-((th - 0.75) / 0.12) ** 2)
    rgb = 1 - (1 - rgb) * (1 - gloss[..., None])                                    # screen soft gloss streaks
    rgb = np.clip(rgb + np.clip(hp[y0:y1, x0:x1], -0.04, 0.25)[..., None] * 0.9, 0, 1)  # droplets over the label
    P[y0:y1, x0:x1] = P[y0:y1, x0:x1] * (1 - a) + rgb * a

img = Image.fromarray((P * 255).round().astype(np.uint8))
d = ImageDraw.Draw(img)
f = ImageFont.truetype(str(HERE / "assets/Poppins-SemiBold.ttf"), 22 * UP)
for i, (cx, _) in zip(OPTS if len(OPTS) > 1 else [], BOTTLES):     # the chosen label needs no OPTION caption
    d.text((cx * UP, 985 * UP), f"OPTION {i}", font=f, fill=(70, 45, 25), anchor="mm")
if OPTS == [3]: img = img.crop((536, 0, 1696, 2048))     # single option: left bottle only
name = "UJ-Geordie-Brown-Ale-Mockup" + ("" if OPTS == [1, 2] else "-Option" + "-".join(map(str, OPTS))) + ".png"
img.save(OUT / name)
print(OUT / name, img.size)
