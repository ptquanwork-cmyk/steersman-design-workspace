"""rembg cut-outs of the two real bottle photos (TheWineBox restaurant shoot) -> work/raw-bottle-*.png"""
from pathlib import Path
from PIL import Image
from rembg import remove, new_session

HERE = Path(__file__).parent
REAL = HERE.parent / "web" / "real"
CROPS = {"tempranillo": ("up-tempranillo.jpg", (1000, 1000, 1800, 3720)),
         "verdejo": ("up-verdejo.jpg", (780, 560, 1700, 3780))}
s = new_session("isnet-general-use")
for name, (f, box) in CROPS.items():
    im = Image.open(REAL / f).crop(box)
    remove(im, session=s).save(HERE / f"raw-bottle-{name}.png")
    print(name, im.size)
