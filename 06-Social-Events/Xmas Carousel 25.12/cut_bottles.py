# Real bottle photos (white bg) -> new-bottles/*.png; Flying Bees is shot tilted, so it is straightened first.
# Mask = per-row left/right edge (a bottle is convex per row), so glass highlights never punch holes.
# Also copies the client's hard-soda mockup PNGs into new-cans/.
import shutil, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).parent
SRC = HERE / "new-bottles"
MOCK = Path(r"C:\Users\quanp\Downloads\Hard Soda Mockup_PNG\Hard Soda Mockup_PNG")
CANS = {"Peach": "peach", "Guava": "pink-guava", "Mango": "mango", "Tropical": "tropical-punch"}
T = 238

def mask_of(rgb):
    g = np.asarray(rgb.convert("L"))
    dark = g < T
    m = np.zeros(g.shape, np.uint8)
    for y in np.where(dark.sum(1) > 3)[0]:
        xs = np.where(dark[y])[0]
        m[y, xs[0]:xs[-1] + 1] = 255
    return Image.fromarray(m).filter(ImageFilter.MedianFilter(7))

def tilt_deg(m):
    ys, xs = np.nonzero(np.asarray(m))
    c = np.cov(np.vstack([xs - xs.mean(), ys - ys.mean()]))
    vx, vy = np.linalg.eigh(c)[1][:, -1]          # long axis
    return np.degrees(np.arctan2(vx, vy))          # 0 = vertical

def cut(src, out, straighten=False):
    im = Image.open(src).convert("RGB")
    if straighten:
        # mask is only a rough per-row fill when tilted; the long axis is still right
        g = np.asarray(im.convert("L")) < T
        ang = tilt_deg(Image.fromarray((g * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(7)))
        im = im.rotate(-ang, Image.BICUBIC, expand=True, fillcolor=(255, 255, 255))
        print(out.name, "rotated", round(-ang, 2))
    m = mask_of(im).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8))
    rgba = im.convert("RGBA"); rgba.putalpha(m)
    rgba = rgba.crop(m.point(lambda v: 255 if v > 128 else 0).getbbox())
    rgba.save(out)
    print(out.name, rgba.size)

if __name__ == "__main__":
    for f, n in (("flying-bees.jpg", True), ("dark-horse.jpg", False), ("hoppy-monster.jpg", False)):
        cut(SRC / f, SRC / f.replace(".jpg", ".png"), n)
    for k, v in CANS.items():
        shutil.copyfile(MOCK / f"{k}.png", HERE / "new-cans" / f"{v}.png")
    a = np.asarray(Image.open(SRC / "dark-horse.png"))[..., 3]
    assert a[0, 0] == 0 and a[a.shape[0] // 2, a.shape[1] // 2] == 255
    assert abs(tilt_deg(Image.open(SRC / "flying-bees.png").getchannel("A"))) < 1, "Flying Bees still tilted"
    print("ok")
