"""Cut AI fruit / beer ingredients (ai/fruit-*.png, magenta screen) into pieces -> assets/<set>-<n>.png.
Run once: py -3.12 prep.py
"""
import importlib.util
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).parent
A = HERE / "assets"; A.mkdir(exist_ok=True)
# ponytail: reuse Ma Beer's chroma key + region split instead of copying them
spec = importlib.util.spec_from_file_location("mb", HERE.parent / "../03-Menus/Ma Beer Menu/prep.py")
mb = importlib.util.module_from_spec(spec); spec.loader.exec_module(mb)

if __name__ == "__main__":
    for s in ("soda", "beer"):
        fg, a = mb.key(Image.open(HERE / f"ai/fruit-{s}.png"))
        if s == "beer":  # AI drew dark-magenta contact shadows the key keeps; nothing purple in this set, so drop them
            a = a * (1 - np.clip((fg[..., 2] - fg[..., 1] - 20) / 30, 0, 1))
        for n, comp in enumerate(mb.components(a)):
            im = Image.fromarray(np.dstack([fg, a * comp * 255]).astype(np.uint8), "RGBA")
            im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox())
            im.save(A / f"{s}-{n}.png"); print(s, n, im.size)
