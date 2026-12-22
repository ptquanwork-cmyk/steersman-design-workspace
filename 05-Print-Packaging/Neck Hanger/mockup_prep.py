"""Prep for the Blender mockup: crop product photos, measure real-world scale + where the hanger rests.

Run with normal python (PIL); writes mockup_assets/scene.json for mockup_3d.py (run inside Blender).
"""
import json
from pathlib import Path

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent
PRODUCTS = ROOT.parent / "../01-Elements/Package to understand Steerman" / "Steersman-Marketing-Brand-Kit-2026-10-06" / "07-Products-Transparent-8"
ASSETS = ROOT / "mockup_assets"

ITEMS = [  # key, photo, kind
    ("peach", "01-Peach-Hard-Soda.png", "can"),
    ("tropical-punch", "02-Tropical-Punch-Hard-Soda.png", "can"),
    ("mango", "03-Mango-Hard-Soda.png", "can"),
    ("pink-guava", "04-Pink-Guava-Hard-Soda.png", "can"),
    ("flying-bees", "05-Flying-Bees-Craft-Beer.png", "bottle"),
    ("dark-horse", "06-Dark-Horse-Craft-Beer.png", "bottle"),
    ("hoppy-monster", "07-Hoppy-Monster-Craft-Beer.png", "bottle"),
    ("space-pirate", "08-Space-Pirate-Craft-Beer.png", "bottle"),
]
# real 330 ml sizes (mm): can 66 x 115, long-neck bottle ~60 x 230
REAL = {"can": (66.0, 115.0), "bottle": (60.0, 230.0)}
# the hanger rests where the product is as wide as its hole (minus a little play)
REST_W = {"can": 57.0, "bottle": 29.0}


def main():
    ASSETS.mkdir(exist_ok=True)
    out = []
    for key, fn, kind in ITEMS:
        im = Image.open(PRODUCTS / fn).convert("RGBA")
        a = im.getchannel("A").point(lambda v: 255 if v > 128 else 0)  # kit PNGs have faint alpha haze
        bb = a.getbbox()
        im, a = im.crop(bb), a.crop(bb)
        im.putalpha(Image.composite(im.getchannel("A"), Image.new("L", im.size, 0), a.filter(ImageFilter.MaxFilter(3))))
        im.save(ASSETS / f"{key}-photo.png")
        widths = []
        for y in range(im.height):
            bb = a.crop((0, y, im.width, y + 1)).getbbox()
            widths.append(bb[2] - bb[0] if bb else 0)
        rw, rh = REAL[kind]
        # ponytail: AI photos vary in aspect; average width+height scale so a line-up looks even
        s = (rw / max(widths) + rh / im.height) / 2  # mm per px
        skip = int(0.05 * im.height)  # ignore lid lip
        if kind == "bottle":  # start below the crown: narrowest point of the neck
            top = range(int(0.03 * im.height), int(0.25 * im.height))
            skip = min(top, key=lambda y: widths[y])
        rest = next(y for y in range(skip, im.height) if widths[y] * s >= REST_W[kind])
        # hanger art: back is mirrored because it is seen from behind in 3D
        Image.open(ROOT / "output" / f"{key}-front-preview.png").save(ASSETS / f"{key}-tag-front.png")
        Image.open(ROOT / "output" / f"{key}-back-preview.png").transpose(Image.FLIP_LEFT_RIGHT).save(
            ASSETS / f"{key}-tag-back.png")
        out.append(dict(key=key, kind=kind, w=im.width * s, h=im.height * s, rest_from_top=rest * s))
        print(key, round(im.width * s), round(im.height * s), "rest", round(rest * s, 1))
    (ASSETS / "scene.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
