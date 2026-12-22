"""new-cans/*.png (newest labels, a bit dark) -> new-cans/graded/*.png: colour-graded to the brand-kit 07 look.
Use the graded set for any design that wants the bright kit look. Run: py -3.12 grade_cans.py
Grade = Ma Beer Menu/prep.py grade() (slope-capped since 2026-12-09, no more orange streak on Mango).
"""
import importlib.util
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).parent
SRC, OUT = HERE / "new-cans", HERE / "new-cans/graded"
spec = importlib.util.spec_from_file_location("mb", HERE.parent / "../03-Menus/Ma Beer Menu/prep.py")
mb = importlib.util.module_from_spec(spec); spec.loader.exec_module(mb)
KIT = {"mango": "03", "tropical-punch": "02", "pink-guava": "04", "peach": "01"}

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, k in KIT.items():
        i = Image.open(SRC / f"{name}.png")
        i = i.crop(i.getchannel("A").getbbox())
        i.thumbnail((2000, 1600), Image.LANCZOS)
        ref = Image.open(next(mb.KIT.glob(f"{k}*.png"))).convert("RGBA")
        mb.grade(i.convert("RGBA"), ref.crop(ref.getchannel("A").getbbox())).save(OUT / f"{name}.png")
        print(name, i.size)
    # self-check: the Mango label's highlight strip (x ~27%) stays green, not orange
    g = np.asarray(Image.open(OUT / "mango.png").convert("RGB"), np.int32)
    for fy in (.33, .85):
        r, gg, _ = g[int(g.shape[0] * fy), int(g.shape[1] * .27)]
        assert gg > r, (fy, r, gg)
    print("ok")
