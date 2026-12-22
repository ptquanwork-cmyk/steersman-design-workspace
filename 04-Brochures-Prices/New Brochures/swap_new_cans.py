"""Put the real current cans (Xmas Carousel 25.12/new-cans/graded, label ABV 4.9/4.9/5.0/6.5) on the 3 brochure sites (2026-12-15).
The old web PNGs were the kit renders with old label ABV (Peach 5.5, Tropical 6.9) next to page text 5.0 / 6.5.
Each new can lands in the old can's box (same height, bottom, centre) on the same 1024x1536 canvas, so layout is unchanged.
Originals are snapshotted once to tmp/before-cans/ and every run starts from them.
Usage: py -3.12 swap_new_cans.py"""
import shutil
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
NEW = ROOT.parent / "../06-Social-Events/Xmas Carousel 25.12/new-cans/graded"
SNAP = ROOT / "tmp/before-cans"
SITES = [ROOT / f"steersman-brochure-{r}-prices/assets/products/web" for r in ("saigon", "central", "northern")]
CANS = ["mango", "pink-guava", "peach", "tropical-punch"]

SNAP.mkdir(parents=True, exist_ok=True)
for k in CANS:
    snap = SNAP / f"hard-soda-{k}.png"
    if not snap.exists():
        shutil.copy2(SITES[0] / snap.name, snap)
    old = Image.open(snap)
    x0, y0, x1, y1 = old.getchannel("A").point(lambda v: 255 if v > 128 else 0).getbbox()
    can = Image.open(NEW / f"{k}.png").convert("RGBA")
    can = can.crop(can.getchannel("A").getbbox())
    h = y1 - y0
    can = can.resize((round(can.width * h / can.height), h), Image.LANCZOS)
    out = Image.new("RGBA", old.size, (0, 0, 0, 0))
    out.alpha_composite(can, ((x0 + x1 - can.width) // 2, y0))
    for site in SITES:
        out.save(site / snap.name, optimize=True)
    print(k, old.size, "box", (x0, y0, x1, y1), "->", can.size)
