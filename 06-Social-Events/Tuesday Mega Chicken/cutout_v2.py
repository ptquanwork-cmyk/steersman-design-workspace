"""assets/gen-jipai-hand.png (Figma AI, chroma green) -> components/jipai-hand.png cutout.
Run: py -3.12 cutout_v2.py
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

H = Path(__file__).parent
rgb = np.asarray(Image.open(H / "assets/gen-jipai-hand.png").convert("RGB"), np.float32)
m = rgb[..., 1] - np.maximum(rgb[..., 0], rgb[..., 2])          # green-ness
K = np.median(rgb[:6, :6].reshape(-1, 3), 0)
t1 = (K[1] - max(K[0], K[2])) * .6
a = np.clip((t1 - m) / (t1 - 18), 0, 1)
rgb[..., 1] = np.minimum(rgb[..., 1], np.maximum(rgb[..., 0], rgb[..., 2]))  # despill: never greener than r/b
al = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.7))
im = Image.fromarray(rgb.astype(np.uint8)); im.putalpha(al)
im = im.crop(im.getbbox())
im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
out = im.convert("RGB").filter(ImageFilter.UnsharpMask(2, 70, 2)); out.putalpha(im.getchannel("A"))
(H / "components").mkdir(exist_ok=True)
out.save(H / "components/jipai-hand.png")
print(out.size)
assert out.getpixel((5, 5))[3] == 0  # corner is background
