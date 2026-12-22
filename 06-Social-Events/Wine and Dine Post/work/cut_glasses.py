"""rembg silhouettes of the matched glass pair (Pexels 7282903 red, 7282899 white - same glasses, same shoot)
-> work/raw-glass-{red,white}.png (crop, full res) + work/mask-glass-*.png"""
from pathlib import Path
from PIL import Image
from rembg import remove, new_session

HERE = Path(__file__).parent
SRC = HERE.parent / "web" / "pex2"
GL = {"red": ("full-7282903.jpg", (100, 1420, 1150, 4100)),
      "white": ("full-7282899.jpg", (2160, 1780, 2990, 3800))}
s = new_session("isnet-general-use")
for k, (f, box) in GL.items():
    im = Image.open(SRC / f).convert("RGB").crop(box)
    im.save(HERE / f"raw-glass-{k}.png")
    remove(im, session=s, only_mask=True).save(HERE / f"mask-glass-{k}.png")
    print(k, im.size)
