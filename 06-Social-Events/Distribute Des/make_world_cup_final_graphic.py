from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


ROOT = Path(__file__).parent
ASSETS = ROOT / "Package to understand Steerman"
OUT = ROOT / "output"
BG = Path(r"C:\Users\quanp\.codex\generated_images\019f6ec5-8b2d-7e13-836d-1edcf06eb434\exec-7cc21fe6-f9f7-4d45-896f-e63278396d30.png")
FONT = ASSETS / "Bronco.ttf"
LOGO = ASSETS / "New Logomark" / "PNG" / "6.Logomark_Canvas.png"

W, H = 1080, 1350
CREAM = "#F8E3A0"
WHITE = "#FFFDF5"
NAVY = "#051B47"


def font(size):
    return ImageFont.truetype(FONT, size)


def centered(draw, xy, text, face, fill, spacing=4):
    draw.multiline_text(xy, text, font=face, fill=fill, anchor="mm", align="center", spacing=spacing)


def rounded_flag(draw, box, stripes, vertical=False):
    x0, y0, x1, y1 = box
    mask = Image.new("L", (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, x1 - x0 - 1, y1 - y0 - 1), radius=16, fill=255)
    flag = Image.new("RGB", mask.size)
    fd = ImageDraw.Draw(flag)
    lengths = [weight for _, weight in stripes]
    total = sum(lengths)
    cursor = 0
    for color, weight in stripes:
        nxt = round((cursor + weight) / total * (flag.width if vertical else flag.height))
        if vertical:
            fd.rectangle((round(cursor / total * flag.width), 0, nxt, flag.height), fill=color)
        else:
            fd.rectangle((0, round(cursor / total * flag.height), flag.width, nxt), fill=color)
        cursor += weight
    image.paste(flag, (x0, y0), mask)


OUT.mkdir(exist_ok=True)
image = ImageOps.fit(Image.open(BG).convert("RGB"), (W, H), method=Image.Resampling.LANCZOS)
draw = ImageDraw.Draw(image, "RGBA")

# Calm the center so the information reads instantly.
draw.rounded_rectangle((92, 185, 988, 1115), radius=52, fill=(2, 17, 52, 205), outline=(248, 227, 160, 150), width=2)

logo = Image.open(LOGO).convert("RGBA")
logo.thumbnail((190, 190), Image.Resampling.LANCZOS)
image.alpha_composite(logo, ((W - logo.width) // 2, 30)) if image.mode == "RGBA" else image.paste(logo, ((W - logo.width) // 2, 30), logo)

centered(draw, (W / 2, 235), "WE'RE SHOWING THE", font(34), CREAM)
centered(draw, (W / 2, 350), "WORLD CUP", font(105), WHITE)
centered(draw, (W / 2, 455), "FINAL", font(132), "#FFC52F")

# Match-up card with deliberately simple, recognizable national flags.
draw.rounded_rectangle((155, 548, 925, 835), radius=34, fill=(255, 255, 255, 235))
rounded_flag(draw, (220, 595, 440, 735), [("#AA151B", 1), ("#F1BF00", 2), ("#AA151B", 1)])
rounded_flag(draw, (640, 595, 860, 735), [("#74ACDF", 1), ("#FFFFFF", 1), ("#74ACDF", 1)])
draw.ellipse((741, 652, 759, 670), fill="#F6B40E")
centered(draw, (330, 782), "SPAIN", font(44), NAVY)
centered(draw, (750, 782), "ARGENTINA", font(38), NAVY)
centered(draw, (W / 2, 665), "VS", font(55), NAVY)

centered(draw, (W / 2, 905), "MONDAY 20 JULY", font(48), WHITE)
centered(draw, (W / 2, 1005), "2:00 AM", font(102), "#FFC52F")
centered(draw, (W / 2, 1075), "ICT / LIVE AT STEERSMAN", font(31), CREAM)

centered(draw, (W / 2, 1267), "COME EARLY / STAY FOR THE FINAL WHISTLE", font(25), WHITE)

path = OUT / "steersman-world-cup-final-2026.png"
image.save(path, quality=95)
print(path.resolve())
