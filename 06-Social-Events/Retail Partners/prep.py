"""Assets for the Retail Partners posts. Run: py -3.12 prep.py
- fr-<n>.png       : AI fruit (ai/fruit-src.png, green screen) keyed into pieces
"""
import importlib.util
from pathlib import Path
from PIL import Image

HERE = Path(__file__).parent
A = HERE / "assets"; A.mkdir(exist_ok=True)
ROOT = HERE.parent
# ponytail: reuse Ma Beer's key/components instead of copying them
spec = importlib.util.spec_from_file_location("mb", ROOT / "../03-Menus/Ma Beer Menu/prep.py")
mb = importlib.util.module_from_spec(spec); spec.loader.exec_module(mb)

def fruit():
    import numpy as np
    fg, a = mb.key(Image.open(HERE / "ai/fruit-src.png"))
    for n, comp in enumerate(mb.components(a)):
        im = Image.fromarray(np.dstack([fg, a * comp * 255]).astype(np.uint8), "RGBA")
        im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox())
        im.save(A / f"fr-{n}.png"); print(n, im.size)


if __name__ == "__main__":
    fruit()
