"""rembg cut-outs of the two held boards -> work/raw-*.png (arms trimmed later in prep.py)."""
from pathlib import Path
from PIL import Image
from rembg import remove, new_session

SRC = Path(__file__).resolve().parents[2] / "../01-Elements/Wine and Dine"
OUT = Path(__file__).parent
s = new_session("isnet-general-use")
for name, f in {"coldcut": "2aoborgg28wdtr8qbrly6wionkgfl8phthqvrvca2.jpg",
                "cheese": "2aoborgg27kxw6jf4rllbhqsnmeovrfmoelp5zly5.jpg"}.items():
    remove(Image.open(SRC / f), session=s).save(OUT / f"raw-{name}.png")
    print(name)

# both boards as they really sat on the table (photo 6, ~40 deg down): one group keeps their real angle and spacing
TABLE = "2aoborgg28sojf8bzlbu3o2zsnaltofxc4rfwbre6.jpg"
if __name__ == "__main__":
    from PIL import ImageOps
    im = ImageOps.exif_transpose(Image.open(SRC / TABLE)).crop((150, 1120, 1708, 1960))
    im.save(OUT / "src-boards.png")
    remove(im, session=s, only_mask=True).save(OUT / "mask-boards.png")
