"""Product cutouts for the 3 Xmas pages -> el/prod-*.png (plain, trimmed) and el/sticker-*.png (white die-cut border).
New-label sources only: graded cans + real bottle cutouts from Xmas Carousel 25.12, Space Pirate from kit 07.
Run: py -3.12 prep.py"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

H = Path(__file__).parent; S = H.parent
X = S / "Xmas Carousel 25.12"
SRC = {
    "peach": X / "new-cans/graded/peach.png", "tropical-punch": X / "new-cans/graded/tropical-punch.png",
    "mango": X / "new-cans/graded/mango.png", "pink-guava": X / "new-cans/graded/pink-guava.png",
    "dark-horse": X / "new-bottles/dark-horse.png", "flying-bees": X / "new-bottles/flying-bees.png",
    "hoppy-monster": X / "new-bottles/hoppy-monster.png",
    "space-pirate": S / "../01-Elements/Package to understand Steerman/Steersman-Marketing-Brand-Kit-2026-10-06/07-Products-Transparent-8/08-Space-Pirate-Craft-Beer.png",
}
BORDER = 0.075  # sticker border as share of product width

for name, src in SRC.items():
    im = Image.open(src).convert("RGBA"); im = im.crop(im.getbbox())
    im.save(H / "el" / f"prod-{name}.png")
    b = max(8, round(im.width * BORDER))
    a = np.array(im.split()[3]) > 40
    pad = Image.new("L", (im.width + 2 * b, im.height + 2 * b)); pad.paste(Image.fromarray((a * 255).astype(np.uint8)), (b, b))
    edge = pad.filter(ImageFilter.MaxFilter(2 * (b // 2) + 1)).filter(ImageFilter.MaxFilter(2 * (b // 2) + 1))  # ~b px dilation
    edge = edge.filter(ImageFilter.GaussianBlur(1.2)).point(lambda v: 255 if v > 110 else round(v * 255 / 110))
    st = Image.new("RGBA", pad.size, (255, 255, 255, 0)); st.putalpha(edge)
    st.alpha_composite(im, (b, b))
    st.save(H / "el" / f"sticker-{name}.png"); print(name, im.size, st.size)

# ---- page 3 assets ----
wood = Image.open(H / "ai/wood.png").convert("L")
wood = wood.resize((1080, round(1080 * wood.height / wood.width)), Image.LANCZOS).crop((0, 0, 1080, 1350))
L = np.array(wood, np.float32); L = (L - L.mean()) / (L.std() + 1e-6)         # grain only, mean 0
base = np.array([0x00, 0x3C, 0x71], np.float32)                                # Horizon
rgb = np.clip(base[None, None] * (1 + 0.16 * L[..., None]), 0, 255).astype(np.uint8)
Image.fromarray(rgb).save(H / "el/wood-horizon.png"); print("wood", rgb.reshape(-1, 3).mean(0).round())
# lid: keep the gold ribbon/bow/star, drop the navy wood (alpha from R-B)
lid = np.array(Image.open(H / "el/box-lid.png").convert("RGBA")).astype(np.float32)
gold = np.clip((lid[..., 0] - lid[..., 2] - 20) / 60, 0, 1) * (lid[..., 3] / 255)
out = lid.copy(); out[..., 3] = gold * 255
g = Image.fromarray(out.astype(np.uint8), "RGBA"); g.crop(g.getbbox()).save(H / "el/lid-gold.png"); print("lid-gold", g.getbbox())
# tall open box (ref box is ~0.74 w/h)
Image.open(H / "el/box-open.png").resize((780, 1056), Image.LANCZOS).save(H / "el/box-open-tall.png")
