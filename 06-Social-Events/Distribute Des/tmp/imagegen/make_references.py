from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


root = Path(__file__).resolve().parents[2]
out = root / "tmp/imagegen/references"
out.mkdir(parents=True, exist_ok=True)
font_path = root / "Package to understand Steerman/Bronco.ttf"


def fit_font(text: str, max_width: int, start: int) -> ImageFont.FreeTypeFont:
    size = start
    while size > 24:
        font = ImageFont.truetype(font_path, size)
        if font.getbbox(text)[2] <= max_width:
            return font
        size -= 2
    return ImageFont.truetype(font_path, size)


canvas = Image.new("RGB", (1800, 1200), "white")
draw = ImageDraw.Draw(canvas)
lines = [
    "STEERSMAN CRAFT BEER",
    "STEER YOUR OWN LIFE",
    "STEERSMAN HARD SODA",
    "100% REAL JUICE",
    "FLYING BEES  DARK HORSE",
    "HOPPY MONSTER  SPACE PIRATE",
    "TROPICAL PUNCH  PINK GUAVA",
    "MANGO  PEACH",
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "0123456789  ABV  IBU",
]
y = 45
for index, line in enumerate(lines):
    font = fit_font(line, 1700, 126 if index < 4 else 92)
    draw.text((50, y), line, font=font, fill="black")
    y += font.getbbox(line)[3] + 34
canvas.save(out / "bronco-font-reference.png")

label_dir = root / "tmp/pdfs/soda-labels"
for index in range(1, 5):
    with Image.open(label_dir / f"label-{index}.png") as label:
        label.convert("RGB").crop((0, 0, round(label.width * 0.755), label.height)).save(
            out / f"soda-label-front-{index}.png"
        )

labels = [Image.open(out / f"soda-label-front-{index}.png").convert("RGB") for index in range(1, 5)]
contact = Image.new("RGB", (1900, 1200), "white")
for index, label in enumerate(labels):
    label.thumbnail((900, 520))
    x = 25 + (index % 2) * 950
    y = 25 + (index // 2) * 575
    contact.paste(label, (x, y))
contact.save(out / "soda-labels-june-2026-contact-sheet.png")
