# Xmas IG carousel: AI backgrounds (bg/) + brand-kit product cutouts -> out/*.png (1080x1350)
# Products keep their artwork; only light/colour is matched to each scene so it reads as one photo.
# py -3.12 build.py [slide ...]
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).parent
KIT = HERE.parent / "../01-Elements/Package to understand Steerman/Steersman-Marketing-Brand-Kit-2026-10-06/07-Products-Transparent-8"
W, H = 1080, 1350
OUT = HERE / "out"; OUT.mkdir(exist_ok=True)
RNG = np.random.default_rng(7)

def arr(im): return np.asarray(im, np.float32) / 255
def img(a, mode="RGB"): return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), mode)
def blur(a, r): return arr(img(a, "L").filter(ImageFilter.GaussianBlur(r))) if r > 0 else a

NEW_CANS = HERE / "new-cans"  # 2026-11-26 labels (Peach 5.0%, Tropical 6.5%) beat kit 07; see cut_cans.py

LOGOS = HERE.parent / "../01-Elements/Package to understand Steerman/Steersman-Marketing-Brand-Kit-2026-10-06/09-Fonts-and-Logos/Logos/Logotype/Horizontal Version/PNG"
REAL_BOTTLES = HERE / "new-bottles"  # client's real bottle photos (cut_bottles.py); Space Pirate has none yet

def source(name):
    for d in (NEW_CANS, REAL_BOTTLES):
        if (d / f"{name.lower()}.png").exists():
            return d / f"{name.lower()}.png"
    return next(KIT.glob(f"*{name}*.png"))

def product(name, h):
    im = Image.open(source(name)).convert("RGBA")
    im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox())
    im = im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
    a = arr(im)
    a[..., 3] = np.where(a[..., 3] <= 40 / 255, 0, a[..., 3])
    return a

def bg(file):
    im = Image.open(HERE / "bg" / file).convert("RGB")
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    return arr(im.crop((x, y, x + W, y + H)))

def place(c, look, name, cx, base, h, on_ground=True):
    p = product(name, h)
    ph, pw = p.shape[:2]
    x0, y0 = round(cx - pw / 2), base - ph
    rgb, a = p[..., :3].copy(), p[..., 3]
    region = c[y0:base, x0:x0 + pw]
    amb = region.reshape(-1, 3).mean(0)                     # scene colour around the product
    bgsoft = np.stack([blur(region[..., i], pw * .08) for i in range(3)], -1)

    if source(name).parent == REAL_BOTTLES:
        # already a real photo: only a light touch of the scene grade
        look = dict(look, lift=look["lift"] * .4, desat=look["desat"] * .4, contrast=1 - (1 - look["contrast"]) * .4)
    elif source(name).parent == NEW_CANS:
        # new can renders already have a soft photo finish; undo it so they match the bottles after grading
        rgb = np.clip(.5 + (rgb - .5) * 1.14, 0, 1)
        l0 = rgb @ [.299, .587, .114]
        rgb = np.clip(l0[..., None] + (rgb - l0[..., None]) * 1.12, 0, 1)
        look = dict(look, lift=look["lift"] * .4, desat=look["desat"] * .5)
    # 1. exposure + slightly lower saturation/contrast so the render stops looking "printed"
    lum = rgb @ [.299, .587, .114]
    rgb = lum[..., None] + (rgb - lum[..., None]) * (1 - look["desat"])
    rgb = .5 + (rgb - .5) * look["contrast"]
    rgb = rgb * look["exposure"]
    # 2. ambient colour cast + lifted blacks (haze of the room's colour)
    rgb = rgb * (1 - look["cast"] + look["cast"] * amb / amb.mean())
    rgb = rgb + (amb - rgb) * look["lift"] * (1 - lum[..., None])
    # 3. key light falloff across the cylinder + darker toward the ground
    xs = np.linspace(-1, 1, pw)[None, :, None]
    ys = np.linspace(0, 1, ph)[:, None, None]
    rgb = rgb * (1 + look["side"] * -xs * look["dir"])
    rgb = rgb * (1 - look["ground"] * np.clip((ys - .82) / .18, 0, 1) ** 1.5)
    # 4. edge band: light wrap from what's behind + optional coloured rim light
    inner = blur(arr(img(a, "L").filter(ImageFilter.MinFilter(5))), 2.5)
    band = np.clip(a - inner, 0, 1)[..., None] * 2.2
    band = np.clip(band, 0, 1)
    rgb = rgb * (1 - band * look["wrap"]) + bgsoft * band * look["wrap"]
    if look["rim"]:
        top = np.clip(1.15 - ys * 1.1, 0, 1)
        rgb = rgb + band * top * np.array(look["rim"]) * look["rim_k"]
    # 5. soften the razor cutout edge a touch, like a lens would
    a = np.maximum(blur(p[..., 3], .7), p[..., 3] * (p[..., 3] > .98))

    shadows(c, look, a, x0, y0, pw, ph, cx, base, name, on_ground)
    out = c[y0:base, x0:x0 + pw]
    out[:] = out * (1 - a[..., None]) + np.clip(rgb, 0, 1) * a[..., None]
    if look.get("snow") and on_ground:
        snow_embed(c, look["bg0"], cx, base, pw, ph)

def shadows(c, look, a, x0, y0, pw, ph, cx, base, name, on_ground=True):
    sil = img(a, "L")
    sh = np.zeros((H, W), np.float32)
    if not on_ground:  # stacked can: only a thin dark seam where it rests on the lids
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        e = ((xx - cx) / (pw * .47)) ** 2 + ((yy - base + 3) / (pw * .03)) ** 2 < 1
        c[:] = c * (1 - blur(e.astype(np.float32), 3)[..., None] * .55)
        return
    # cast shadow: silhouette flattened onto the floor, pointing away from the light
    fl = sil.resize((pw, max(2, round(ph * look["cast_len"]))), Image.LANCZOS)
    if look["cast_dir"] == "back":
        fl = fl.transpose(Image.FLIP_TOP_BOTTOM)
    m = Image.new("L", (W, H), 0)
    oy = base - fl.height if look["cast_dir"] == "back" else base
    m.paste(fl, (x0, oy))
    shear = look["cast_shear"]
    m = m.transform((W, H), Image.AFFINE, (1, shear, -shear * base, 0, 1, 0), Image.BILINEAR)
    sh = np.maximum(sh, blur(arr(m), pw * .06) * look["cast_op"])
    # contact shadow: tight dark line where the base touches the surface
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    for rx, ry, op, r in ((.62, .10, look["contact"], .09), (.46, .035, min(1, look["contact"] + .3), .025)):
        e = ((xx - cx) / (pw * rx)) ** 2 + ((yy - base + pw * .01) / (pw * ry)) ** 2 < 1
        sh = np.maximum(sh, blur(e.astype(np.float32), pw * r) * op)
    tint = np.array(look["shadow_tint"])
    if name in ("Dark-Horse", "Flying-Bees", "Hoppy-Monster", "Space-Pirate"):
        tint = tint * .5 + np.array([.55, .32, .12]) * .5  # amber glass lets warm light into its shadow
    c[:] = c * (1 - sh[..., None] * (1 - tint))

def snow_embed(c, bg0, cx, base, pw, ph):
    """Put real snow from the background back in front of the base so the product sits *in* the snow."""
    xs = np.arange(W)
    rough = np.interp(xs, np.arange(0, W + 40, 40), RNG.uniform(.5, 1, len(range(0, W + 40, 40))))
    depth = ph * .045 * rough
    yy = np.arange(H)[:, None]
    m = ((yy > base - depth[None, :]) & (np.abs(xs - cx)[None, :] < pw * .62)).astype(np.float32)
    m = blur(m, 2.5)[..., None]
    shift = int(ph * .06)  # sample snow from slightly below so texture continues naturally
    src = bg0[np.clip(np.arange(H) + shift, 0, H - 1)]
    c[:] = c * (1 - m) + src * m

def finish(c, look):
    # one grain + vignette over the whole frame so product and set share the same "camera"
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = ((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2
    c *= (1 - look["vignette"] * np.clip(v * 2.2, 0, 1))[..., None]
    g = blur(RNG.normal(.5, .5, (H, W)).astype(np.float32).clip(0, 1), .55) - .5
    c += g[..., None] * look["grain"]
    return np.clip(c, 0, 1)

SINGLE = dict(desat=.04, contrast=.97, exposure=1.0, cast=.08, lift=.05, side=.12, dir=1, ground=.16,
              wrap=.25, rim=None, rim_k=0, cast_dir="back", cast_len=.38, cast_shear=1.1, cast_op=.42,
              contact=.55, shadow_tint=[.30, .24, .22], vignette=.10, grain=.035)
COVER = dict(SINGLE, desat=.10, contrast=.92, exposure=.80, cast=.14, lift=.10, side=.06, ground=.10,
             wrap=.40, rim=[1.0, .78, .45], rim_k=.30, cast_dir="front", cast_len=.16, cast_shear=0,
             cast_op=.38, contact=.6, shadow_tint=[.18, .22, .32], vignette=.16, grain=.04, snow=True)

SLIDES = {
    # (name, cx, base_y, height) back -> front
    "1-cover": ("1-cover.png", COVER, [
        # eye-level lineup on one snow line, real scale (can = 1/2 bottle);
        # Dark Horse one step closer to camera; cans stacked as a small pyramid on the right
        ("Tropical-Punch", 131, 1150, 238),
        ("Flying-Bees", 267, 1150, 475),
        ("Space-Pirate", 408, 1150, 475),
        ("Hoppy-Monster", 681, 1150, 475),
        ("Peach", 817, 1150, 238),
        ("Mango", 945, 1150, 238),
        ("Pink-Guava", 881, 918, 238, False),   # sits on the two lids: no snow at its base
        ("Dark-Horse", 544, 1192, 506),
    ]),
    # IG story 1080x1920: same lineup as the cover, dropped onto the taller snow bank
    "5-story": ("5-story.png", COVER, [
        ("Tropical-Punch", 131, 1500, 238),
        ("Flying-Bees", 267, 1500, 475),
        ("Space-Pirate", 408, 1500, 475),
        ("Hoppy-Monster", 681, 1500, 475),
        ("Peach", 817, 1500, 238),
        ("Mango", 945, 1500, 238),
        ("Pink-Guava", 881, 1268, 238, False),
        ("Dark-Horse", 544, 1542, 506),
    ]),
    "2-dark-horse": ("2-caramel.png", SINGLE, [("Dark-Horse", 540, 1060, 640)]),
    "3-peach": ("3-red.png", SINGLE, [("Peach", 540, 1090, 470)]),
    "4-mango": ("4-green.png", SINGLE, [("Mango", 540, 1100, 470)]),
    # pink set is lit from the upper right: flip shading + cast shadow
    "6-pink-guava": ("6-pink.png", dict(SINGLE, dir=-1, cast_shear=-1.1), [("Pink-Guava", 540, 1140, 470)]),
    "7-tropical-punch": ("7-blue.png", SINGLE, [("Tropical-Punch", 540, 1120, 470)]),
    # story-size hard soda singles (1080x1920); 11-story-blue = 8-story-red recoloured (Figma credits ran out)
    "story-peach": ("8-story-red.png", SINGLE, [("Peach", 540, 1490, 560)]),
    "story-mango": ("9-story-green.png", SINGLE, [("Mango", 540, 1497, 560)]),
    "story-pink-guava": ("10-story-pink.png", SINGLE, [("Pink-Guava", 540, 1436, 560)]),
    "story-tropical-punch": ("11-story-blue.png", SINGLE, [("Tropical-Punch", 540, 1490, 560)]),
}

if __name__ == "__main__":
    import sys
    for key, (file, look, items) in SLIDES.items():
        if len(sys.argv) > 1 and key not in sys.argv[1:]:
            continue
        H = 1920 if "story" in key else 1350  # module global, read by every helper
        c = bg(file)
        look = dict(look, bg0=c.copy())
        for it in items:
            place(c, look, *it)
        out = img(finish(c, look))
        # wordmark top-center (client rule), crisp on top of the grain; story clears IG's top bar
        logo = Image.open(LOGOS / ("3.Logotype_Horizontal_Anchor.png" if key in ("2-dark-horse", "6-pink-guava", "story-pink-guava") else "6.Logotype_Horizontal_Canvas.png"))
        lw = 520
        logo = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)
        out.paste(logo, ((W - lw) // 2, 270 if "story" in key else 92), logo)
        out.save(OUT / f"{key}.png")
        print("wrote", key)
