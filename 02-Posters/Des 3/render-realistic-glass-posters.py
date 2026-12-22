from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps

ROOT = Path(__file__).parent
IPA_BASE = Path(r"C:\Users\quanp\AppData\Local\Temp\codex-clipboard-8170b678-b8c5-45ab-a94d-06595a4a4bb3.png")
BROWN_BASE = Path(r"C:\Users\quanp\AppData\Local\Temp\codex-clipboard-162e9185-3b4e-4ca9-b600-fff5b02911fa.png")
GLASS_PHOTO = Path(r"C:\Users\quanp\Downloads\CODEX WORKSPACE\Steerman\06-Social-Events\4 July\Ly bia.jpg")


def tinted(base, top, bottom):
    w, h = base.size
    out = Image.new("RGBA", base.size)
    px = out.load()
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        for x in range(w):
            px[x, y] = (*c, base.getpixel((x, y)))
    return out


def extract_graphic():
    src = Image.open(GLASS_PHOTO).convert("RGB")
    crop = src.crop((305, 210, 840, 635))
    gray = ImageOps.grayscale(crop)
    mask = gray.point(lambda p: 230 if p < 92 else 0).filter(ImageFilter.GaussianBlur(0.35))
    black = Image.new("RGBA", crop.size, (20, 14, 10, 0))
    black.putalpha(mask)
    return black


def make_glass(color_name, size=(245, 405)):
    src = Image.open(GLASS_PHOTO).convert("RGBA")
    photo = src.crop((255, 72, 875, 1048)).resize(size, Image.Resampling.LANCZOS)
    photo = ImageEnhance.Contrast(photo).enhance(1.18)
    photo = ImageEnhance.Sharpness(photo).enhance(1.35)

    w, h = size
    s = w / 245
    c = lambda v: int(round(v * s))
    mask = Image.new("L", size, 0)
    d = ImageDraw.Draw(mask)
    d.polygon([(c(5), c(9)), (w - c(7), c(9)), (w - c(27), h - c(17)), (c(27), h - c(17))], fill=250)
    d.ellipse((c(5), 0, w - c(7), c(31)), fill=255)
    d.rounded_rectangle((c(12), c(8), w - c(14), h - c(18)), radius=c(23), outline=255, width=max(1, c(4)))
    mask = mask.filter(ImageFilter.GaussianBlur(max(0.7, c(0.7))))

    luma = ImageOps.grayscale(photo)
    if color_name == "ipa":
        tint = ImageOps.colorize(luma, (115, 57, 5), (255, 211, 70)).convert("RGBA")
        photo = Image.blend(photo, tint, 0.54)
        photo = ImageEnhance.Brightness(photo).enhance(1.08)
    else:
        tint = ImageOps.colorize(luma, (30, 5, 2), (138, 43, 18)).convert("RGBA")
        photo = Image.blend(photo, tint, 0.68)
        photo = ImageEnhance.Brightness(photo).enhance(0.82)

    foam = Image.new("L", size, 0)
    fd = ImageDraw.Draw(foam)
    fd.rounded_rectangle((c(12), c(7), w - c(13), c(55)), radius=c(18), fill=235)
    foam = ImageChops.multiply(foam, luma.point(lambda p: 255 if p > 118 else 0))
    foam_layer = Image.new("RGBA", size, (255, 246, 222, 0))
    foam_layer.putalpha(foam.filter(ImageFilter.GaussianBlur(max(1.0, c(1.0)))))
    photo.alpha_composite(foam_layer)

    photo.putalpha(mask)
    draw = ImageDraw.Draw(photo)
    draw.ellipse((c(7), 0, w - c(8), c(30)), outline=(255, 255, 245, 180), width=max(1, c(2)))
    draw.ellipse((c(31), h - c(53), w - c(31), h - c(6)), outline=(255, 235, 190, 128), width=max(1, c(2)))
    draw.rounded_rectangle((c(13), c(8), w - c(14), h - c(18)), radius=c(24), outline=(255, 255, 255, 86), width=max(1, c(2)))
    for x, a in [(36, 42), (54, 22), (w - 42, 36), (w - 24, 20)]:
        if x < w:
            draw.rounded_rectangle((c(x) if x < 100 else x, c(66), (c(x) if x < 100 else x) + c(4), h - c(78)), radius=c(3), fill=(255, 246, 220, a))
    return photo


def paste_shadow(base, glass, xy):
    shadow = Image.new("RGBA", glass.size, (0, 0, 0, 0))
    alpha = glass.getchannel("A").filter(ImageFilter.GaussianBlur(8))
    shadow.putalpha(alpha.point(lambda p: int(p * 0.38)))
    base.alpha_composite(shadow, (xy[0] + 8, xy[1] + 13))
    base.alpha_composite(glass, xy)


def render(base_path, color, xy, out_name):
    base = Image.open(base_path).convert("RGBA")
    base = base.resize((base.width * 2, base.height * 2), Image.Resampling.LANCZOS)
    glass = make_glass(color, (490, 810))
    paste_shadow(base, glass, (xy[0] * 2, xy[1] * 2))
    base.save(ROOT / out_name)


render(IPA_BASE, "ipa", (315, 185), "Me-In-IPA-realistic-glass.png")
render(BROWN_BASE, "brown", (315, 190), "Me-In-Brown-Ale-realistic-glass.png")
