from pathlib import Path

from PIL import Image, ImageDraw


root = Path(__file__).resolve().parents[2]
source = Path(r"C:/Users/quanp/.codex/generated_images/019f6ec4-a8ad-7de3-a75d-39a4f5e2ceae/exec-292c86f3-ba3a-4c1d-8c32-0a29e03cdf1c.png")
output = root / "output/imagegen/steersman-a5-catalog-back-v2-bronco-short-cans.png"
label_dir = root / "tmp/imagegen/references"

catalog = Image.open(source).convert("RGBA")
placements = [
    ("soda-label-front-1.png", (77, 518, 202, 322)),
    ("soda-label-front-2.png", (554, 518, 202, 322)),
    ("soda-label-front-3.png", (76, 944, 202, 326)),
    ("soda-label-front-4.png", (553, 944, 202, 326)),
]

for filename, (x, y, width, height) in placements:
    label = Image.open(label_dir / filename).convert("RGBA")
    crop_width = round(label.width * 0.62)
    left = (label.width - crop_width) // 2
    label = label.crop((left, 0, left + crop_width, label.height)).resize(
        (width, height), Image.Resampling.LANCZOS
    )

    mask = Image.new("L", (width, height), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, width - 1, height - 1), radius=18, fill=255)

    shade = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    shade_pixels = shade.load()
    for px in range(width):
        edge = abs((px / (width - 1)) * 2 - 1)
        alpha = round(55 * edge**2)
        for py in range(height):
            shade_pixels[px, py] = (0, 0, 0, alpha)
    label.alpha_composite(shade)
    catalog.paste(label, (x, y), mask)

output.parent.mkdir(parents=True, exist_ok=True)
catalog.convert("RGB").save(output, quality=96)
