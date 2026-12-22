from math import asin, cos, exp, pi
from pathlib import Path

from PIL import Image, ImageChops, ImageFilter, ImageOps


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "sources" / "imagegen-v6-hard-soda"
LABELS = ROOT / "sources" / "hard-soda-labels"
MASTER = ROOT / "products" / "masters"
WEB = ROOT / "products" / "web"

ITEMS = {
    "hard-soda-peach": ("peach-alpha.png", "label-1.png", 0.52),
    "hard-soda-tropical-punch": ("tropical-punch-alpha.png", "label-2.png", 0.52),
    "hard-soda-mango": ("mango-alpha.png", "label-3.png", 0.52),
    "hard-soda-pink-guava": ("pink-guava-alpha.png", "label-4.png", 0.52),
}

MASTER_SIZE = (2048, 3072)
WEB_SIZE = (1024, 1536)
LABEL_CROP = (1409, 0, 3409, 2079)
TARGET_CAN_RATIO = 1.618


def apply_exact_label(can: Image.Image, label_path: Path, center_fraction: float) -> Image.Image:
    alpha = can.getchannel("A")
    bbox = alpha.point(lambda value: 255 if value > 24 else 0).getbbox()
    if not bbox:
        raise ValueError(f"No can silhouette found in {label_path.name}")

    left, top, right, bottom = bbox
    height = bottom - top
    body_width = right - left

    with Image.open(label_path) as label:
        source = label.convert("RGB").crop(LABEL_CROP)

    # The physical sticker is taller once wrapped onto the can than its flat
    # front crop. Stretch it slightly so the artwork fills the straight body.
    body_height = round(body_width * source.height / source.width * 1.12)
    body_center = round(top + height * center_fraction)
    body_top = max(top, body_center - body_height // 2)
    body_bottom = min(bottom, body_top + body_height)
    body_height = body_bottom - body_top

    # A printed wrap is uniform around the circumference. Map its angular positions
    # through asin() so the sides compress naturally instead of stretching a flat rectangle.
    exact = Image.new("RGB", (body_width, body_height))
    for column in range(body_width):
        normalized = column / max(body_width - 1, 1) * 2 - 1
        source_x = round((asin(normalized) / pi + 0.5) * (source.width - 1))
        source_column = source.crop((source_x, 0, source_x + 1, source.height)).resize(
            (1, body_height), Image.Resampling.LANCZOS
        )
        exact.paste(source_column, (column, 0))
    lighting_values = []
    for column in range(body_width):
        x = column / max(body_width - 1, 1) * 2 - 1
        light = 0.70 + 0.31 * cos(x * pi / 2) ** 1.15
        light += 0.075 * exp(-((x + 0.36) / 0.09) ** 2)
        light -= 0.045 * exp(-((x - 0.66) / 0.12) ** 2)
        lighting_values.append(max(0, min(255, round(light * 255))))
    lighting_line = Image.new("L", (body_width, 1))
    lighting_line.putdata(lighting_values)
    vertical_values = []
    for row in range(body_height):
        y = row / max(body_height - 1, 1)
        light = 0.98 + 0.04 * exp(-((y - 0.12) / 0.10) ** 2)
        light -= 0.06 * exp(-((y - 0.97) / 0.08) ** 2)
        vertical_values.append(max(0, min(255, round(light * 255))))
    vertical_line = Image.new("L", (1, body_height))
    vertical_line.putdata(vertical_values)
    lighting = ImageChops.multiply(
        lighting_line.resize((body_width, body_height)),
        vertical_line.resize((body_width, body_height)),
    )
    exact = ImageChops.multiply(exact, Image.merge("RGB", (lighting, lighting, lighting))).convert("RGBA")

    # Chroma removal can leave tiny transparent holes inside colorful artwork.
    # The can body is solid, so force the label interior opaque while retaining
    # the original anti-aliased silhouette at the two outer edges.
    source_mask = can.getchannel("A").crop((left, body_top, right, body_bottom))
    mask = Image.new("L", source_mask.size, 255)
    edge = min(16, body_width // 8)
    mask.paste(source_mask.crop((0, 0, edge, body_height)), (0, 0))
    mask.paste(source_mask.crop((body_width - edge, 0, body_width, body_height)), (body_width - edge, 0))
    feather = min(10, body_height // 8)
    vertical_values = [255] * body_height
    for row in range(feather):
        vertical_values[row] = round(row * 255 / max(feather - 1, 1))
        vertical_values[-row - 1] = vertical_values[row]
    feather_mask = Image.new("L", (1, body_height))
    feather_mask.putdata(vertical_values)
    feather_mask = feather_mask.resize((body_width, body_height))
    mask = ImageChops.multiply(mask, feather_mask)
    exact.putalpha(mask)

    # Remove the generated placeholder print before applying the one authoritative
    # PDF layer; otherwise text from both layers remains visible above and below it.
    fill_top = round(top + height * 0.17)
    fill_bottom = round(top + height * 0.925)
    fill_height = fill_bottom - fill_top
    fill = Image.new("RGB", (body_width, fill_height), source.getpixel((5, 5)))
    fill_lighting = lighting_line.resize((body_width, fill_height))
    fill = ImageChops.multiply(fill, Image.merge("RGB", (fill_lighting, fill_lighting, fill_lighting))).convert("RGBA")
    fill.putalpha(can.getchannel("A").crop((left, fill_top, right, fill_bottom)))

    result = can.copy()
    result.alpha_composite(fill, (left, fill_top))

    # The supplied sticker starts on the straight body, so keep the curved upper
    # shoulder as exposed aluminum instead of wrapping color up to the lid.
    metal_top = round(top + height * 0.035)
    metal_bottom = body_top
    shoulder = can.crop((left, metal_top, right, metal_bottom))
    gray = ImageOps.autocontrast(shoulder.convert("L"), cutoff=(1, 1))
    metal = ImageOps.colorize(gray, (68, 73, 77), (244, 246, 247), mid=(157, 163, 167)).convert("RGBA")
    metal.putalpha(shoulder.getchannel("A"))
    result.alpha_composite(metal, (left, metal_top))
    result.alpha_composite(exact, (left, body_top))
    return result


def place_on_canvas(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    bbox = image.getchannel("A").point(lambda value: 255 if value > 8 else 0).getbbox()
    if not bbox:
        raise ValueError("Generated image is fully transparent")
    subject = image.crop((max(0, bbox[0] - 6), max(0, bbox[1] - 6), min(image.width, bbox[2] + 6), min(image.height, bbox[3] + 6)))
    subject = subject.resize(
        (subject.width, round(subject.width * TARGET_CAN_RATIO)), Image.Resampling.LANCZOS
    )
    max_width, max_height = int(size[0] * 0.78), int(size[1] * 0.88)
    scale = min(max_width / subject.width, max_height / subject.height)
    subject = subject.resize((round(subject.width * scale), round(subject.height * scale)), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", size)
    canvas.alpha_composite(subject, ((size[0] - subject.width) // 2, (size[1] - subject.height) // 2))
    return canvas


def clean_key_fringe(image: Image.Image) -> Image.Image:
    cleaned = []
    pixels = image.get_flattened_data() if hasattr(image, "get_flattened_data") else image.getdata()
    for red, green, blue, alpha in pixels:
        if alpha == 0:
            cleaned.append((0, 0, 0, 0))
        elif alpha < 250 and green > 180 and green > red * 1.6 and green > blue * 1.6:
            cleaned.append((red, min(green, max(red, blue)), blue, alpha))
        elif alpha < 250 and red > 180 and blue > 180 and green < min(red, blue) * 0.55:
            cleaned.append((min(red, green), green, min(blue, green), alpha))
        else:
            cleaned.append((red, green, blue, alpha))
    result = Image.new("RGBA", image.size)
    result.putdata(cleaned)
    return result


def harden_subject_alpha(image: Image.Image) -> Image.Image:
    alpha = image.getchannel("A").filter(ImageFilter.MinFilter(5))
    core = alpha.point(lambda value: 255 if value > 24 else 0).filter(ImageFilter.MinFilter(5))
    image.putalpha(ImageChops.lighter(alpha, core))
    return image


def build() -> None:
    MASTER.mkdir(parents=True, exist_ok=True)
    WEB.mkdir(parents=True, exist_ok=True)
    for slug, (source_name, label_name, body_center) in ITEMS.items():
        with Image.open(SOURCE / source_name) as opened:
            can = clean_key_fringe(opened.convert("RGBA"))
        can = harden_subject_alpha(can)
        can = clean_key_fringe(can)
        master = place_on_canvas(can, MASTER_SIZE)
        master = apply_exact_label(master, LABELS / label_name, body_center)
        master = clean_key_fringe(master)
        master.save(MASTER / f"{slug}.png", optimize=True)
        web = clean_key_fringe(master.resize(WEB_SIZE, Image.Resampling.LANCZOS))
        web.save(WEB / f"{slug}.webp", "WEBP", quality=90, method=6, exact=True)


def validate() -> None:
    ratios = []
    for slug in ITEMS:
        for path, expected_size in (
            (MASTER / f"{slug}.png", MASTER_SIZE),
            (WEB / f"{slug}.webp", WEB_SIZE),
        ):
            with Image.open(path) as opened:
                image = opened.convert("RGBA")
            assert image.size == expected_size and opened.mode == "RGBA", path
            alpha = image.getchannel("A")
            bbox = alpha.point(lambda value: 255 if value > 8 else 0).getbbox()
            assert bbox, f"Empty alpha: {path}"
            assert all(alpha.getpixel(point) == 0 for point in ((0, 0), (image.width - 1, 0), (0, image.height - 1), (image.width - 1, image.height - 1))), f"Opaque corner: {path}"
            ratio = (bbox[3] - bbox[1]) / (bbox[2] - bbox[0])
            assert 1.60 < ratio < 1.64, f"Unnatural can aspect {ratio:.3f}: {path}"
            if expected_size == MASTER_SIZE:
                ratios.append(ratio)
                shoulder = image.getpixel((image.width // 2, round(bbox[1] + (bbox[3] - bbox[1]) * 0.11)))
                assert max(shoulder[:3]) - min(shoulder[:3]) < 12, f"Top shoulder is not bare metal: {path}"
                interior_alpha = alpha.crop((bbox[0] + 24, round(bbox[1] + (bbox[3] - bbox[1]) * 0.30), bbox[2] - 24, round(bbox[1] + (bbox[3] - bbox[1]) * 0.76)))
                assert interior_alpha.getextrema()[0] == 255, f"Transparent holes inside label: {path}"
            pixels = image.get_flattened_data() if hasattr(image, "get_flattened_data") else image.getdata()
            fringe = sum(
                1
                for red, green, blue, opacity in pixels
                if 0 < opacity < 250
                and ((green > 180 and green > red * 1.6 and green > blue * 1.6)
                     or (red > 180 and blue > 180 and green < min(red, blue) * 0.55))
            )
            limit = 0 if expected_size == MASTER_SIZE else 24
            assert fringe <= limit, f"Key-color fringe ({fringe} pixels): {path}"
    assert max(ratios) - min(ratios) < 0.025, f"Inconsistent silhouettes: {ratios}"


if __name__ == "__main__":
    build()
    validate()
