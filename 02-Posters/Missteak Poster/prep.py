# Missteak logo (client JPG, white on green) -> white-on-transparent PNG. py -3.12 prep.py <logo.jpg>
import sys
from pathlib import Path
import numpy as np
from PIL import Image

src = Image.open(sys.argv[1]).convert("L")
a = np.asarray(src, np.float32)
alpha = np.clip((a - 60) / (200 - 60), 0, 1)  # bg ~35, ink ~245
ys, xs = np.nonzero(alpha > .5)
pad = 6
box = (xs.min() - pad, ys.min() - pad, xs.max() + pad, ys.max() + pad)
out = Image.new("RGBA", src.size, (255, 255, 255, 0))
out.putalpha(Image.fromarray((alpha * 255).astype(np.uint8)))
out.crop(box).save(Path(__file__).parent / "assets/missteak-logo-white.png")
print("crop", box)
