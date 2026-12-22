from pathlib import Path

from collections import deque

from PIL import Image, ImageChops, ImageDraw


ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path(__file__).resolve().parent / "imagegen-v3-beer"
LABEL_REFERENCE = Path(__file__).resolve().parent / "imagegen-v2" / "label-reference"
MASTER = ROOT / "products" / "masters"
WEB = ROOT / "products" / "web"
BLACK = ROOT.parents[1] / "../01-Elements/Package to understand Steerman" / "New Logo and Font" / "Logo" / "Logomark" / "PNG" / "1.Logomark_Black.png"
SLUGS = ("flying-bees", "dark-horse", "hoppy-monster", "space-pirate")
LABEL_BANDS = {
    "flying-bees": (650, 1390, 1398, 2705),
    "dark-horse": (640, 1140, 1408, 2690),
    "hoppy-monster": (640, 1395, 1408, 2715),
    "space-pirate": (640, 1380, 1410, 2730),
}


def restore_label(image: Image.Image, slug: str) -> None:
    """Composite the exact approved label and new Logomark over the generated glass."""
    with Image.open(LABEL_REFERENCE / f"{slug}.png") as source:
        reference = source.convert("RGBA")
    box = LABEL_BANDS[slug]
    label = reference.crop(box)
    if slug == "dark-horse":
        label = label.resize((round(label.width * 0.959), label.height), Image.Resampling.LANCZOS)
    alpha = label.getchannel("A")
    feather = Image.new("L", label.size, 255)
    pixels = feather.load()
    top_fade, bottom_fade = (260, 24) if slug == "dark-horse" else (24, 24)
    for y in range(top_fade):
        opacity = round(255 * y / top_fade)
        for x in range(label.width):
            pixels[x, y] = opacity
    for y in range(bottom_fade):
        opacity = round(255 * y / bottom_fade)
        for x in range(label.width):
            pixels[x, label.height - 1 - y] = opacity
    label.putalpha(ImageChops.multiply(alpha, feather))
    image.alpha_composite(label, ((2048 - label.width) // 2, box[1]))


def replace_badge(image: Image.Image) -> None:
    """Replace only the legacy badge with the supplied black mark on yellow."""
    pixels = image.load()
    left, top, right, bottom = 760, 1250, 1288, 1820
    seen: set[tuple[int, int]] = set()
    components: list[tuple[int, tuple[int, int, int, int]]] = []

    def is_badge_white(x: int, y: int) -> bool:
        red, green, blue, alpha = pixels[x, y]
        return alpha > 220 and min(red, green, blue) > 205 and max(red, green, blue) - min(red, green, blue) < 32

    for y in range(top, bottom):
        for x in range(left, right):
            if (x, y) in seen or not is_badge_white(x, y):
                continue
            queue = deque([(x, y)])
            seen.add((x, y))
            points = []
            while queue:
                current_x, current_y = queue.popleft()
                points.append((current_x, current_y))
                for next_x, next_y in (
                    (current_x + 1, current_y),
                    (current_x - 1, current_y),
                    (current_x, current_y + 1),
                    (current_x, current_y - 1),
                ):
                    if (
                        left <= next_x < right
                        and top <= next_y < bottom
                        and (next_x, next_y) not in seen
                        and is_badge_white(next_x, next_y)
                    ):
                        seen.add((next_x, next_y))
                        queue.append((next_x, next_y))
            xs = [point[0] for point in points]
            ys = [point[1] for point in points]
            box = (min(xs), min(ys), max(xs) + 1, max(ys) + 1)
            width, height = box[2] - box[0], box[3] - box[1]
            if len(points) > 1000 and 100 <= width <= 330 and 0.75 <= width / height <= 1.25:
                components.append((len(points), box))

    if not components:
        raise ValueError("Legacy beer badge not found")
    _, main = max(components)
    center_x = (main[0] + main[2]) / 2
    center_y = (main[1] + main[3]) / 2
    nearby = [
        box for _, box in components
        if abs((box[0] + box[2]) / 2 - center_x) < 40
        and abs((box[1] + box[3]) / 2 - center_y) < 40
    ]
    legacy_badge = (
        min(box[0] for box in nearby) - 16,
        min(box[1] for box in nearby) - 16,
        max(box[2] for box in nearby) + 16,
        max(box[3] for box in nearby) + 16,
    )
    legacy_center_x = (legacy_badge[0] + legacy_badge[2]) / 2
    badge_center_x = image.width / 2
    badge_center_y = (legacy_badge[1] + legacy_badge[3]) / 2
    diameter = round(
        max(legacy_badge[2] - legacy_badge[0], legacy_badge[3] - legacy_badge[1])
        + 2 * abs(badge_center_x - legacy_center_x)
        + 8
    )
    badge = (
        round(badge_center_x - diameter / 2),
        round(badge_center_y - diameter / 2),
        round(badge_center_x + diameter / 2),
        round(badge_center_y + diameter / 2),
    )

    backing = Image.new("RGBA", (diameter, diameter))
    ImageDraw.Draw(backing).ellipse((0, 0, backing.width - 1, backing.height - 1), fill=(254, 209, 65, 255))
    image.alpha_composite(backing, badge[:2])

    with Image.open(BLACK) as opened:
        mark = opened.convert("RGBA")
    mark = mark.crop(mark.getchannel("A").getbbox())
    mark.thumbnail(backing.size, Image.Resampling.LANCZOS)
    image.alpha_composite(
        mark,
        (round(badge_center_x - mark.width / 2), round(badge_center_y - mark.height / 2)),
    )


def darken_amber(image: Image.Image) -> None:
    r, g, b, alpha = image.split()
    image.paste(
        Image.merge(
            "RGBA",
            (
                r.point(lambda value: min(255, round(value * 0.86 + 4))),
                g.point(lambda value: round(value * 0.68)),
                b.point(lambda value: round(value * 0.64)),
                alpha,
            ),
        )
    )


def despill_edges(image: Image.Image) -> None:
    pixels = image.load()
    for y in range(image.height):
        for x in range(image.width):
            r, g, b, alpha = pixels[x, y]
            if 0 < alpha < 128 and g > 150 and g > max(r, b) * 1.6:
                pixels[x, y] = (r, max(r, b), b, alpha)


def build() -> None:
    MASTER.mkdir(parents=True, exist_ok=True)
    WEB.mkdir(parents=True, exist_ok=True)
    for slug in SLUGS:
        with Image.open(SOURCE / f"{slug}-alpha.png") as source:
            image = source.convert("RGBA")
        if slug == "dark-horse":
            darken_amber(image)
        image = image.crop(image.getchannel("A").getbbox())
        scale = min(1740 / image.width, 2860 / image.height)
        image = image.resize(
            (round(image.width * scale), round(image.height * scale)), Image.Resampling.LANCZOS
        )
        canvas = Image.new("RGBA", (2048, 3072), (0, 0, 0, 0))
        canvas.alpha_composite(image, ((2048 - image.width) // 2, (3072 - image.height) // 2))
        restore_label(canvas, slug)
        replace_badge(canvas)
        despill_edges(canvas)
        canvas.save(MASTER / f"{slug}.png", optimize=True)
        canvas.resize((1024, 1536), Image.Resampling.LANCZOS).save(
            WEB / f"{slug}.webp", "WEBP", quality=90, method=6
        )


def validate() -> None:
    for slug in SLUGS:
        with Image.open(MASTER / f"{slug}.png") as image:
            assert image.size == (2048, 3072) and image.mode == "RGBA"
            assert image.getpixel((0, 0))[3] == 0 and image.getbbox()
            alpha = image.getchannel("A")
            assert alpha.getextrema() == (0, 255)
            assert alpha.getbbox()[1::2] == (106, 2966)
            assert not any(
                0 < a < 96 and g > 150 and g > max(r, b) * 1.6
                for r, g, b, a in image.get_flattened_data()
            )
        with Image.open(WEB / f"{slug}.webp") as image:
            assert image.size == (1024, 1536) and image.mode == "RGBA"


if __name__ == "__main__":
    build()
    validate()
