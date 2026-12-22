"""Dehaze + cinematic grade + sharpen.
py -3.12 enhance.py [source.jpg] [out.jpg]"""
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, minimum_filter, uniform_filter

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
SRC = ARGS[0] if ARGS else "source.jpg"
FILM = "--film" in sys.argv                                    # stronger teal/orange grade + grain
OUT = ARGS[1] if len(ARGS) > 1 else ("enhanced_film.jpg" if FILM else "enhanced.jpg")


def box(x, r):
    return uniform_filter(x, 2 * r + 1, mode="reflect")


def guided(I, p, r, eps):
    mI, mp = box(I, r), box(p, r)
    a = (box(I * p, r) - mI * mp) / (box(I * I, r) - mI * mI + eps)
    b = mp - a * mI
    return box(a, r) * I + box(b, r)


def blur(x, sigma):
    return gaussian_filter(x, sigma, mode="reflect")


def lum(x):
    return x @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)


def fit(x):
    """Into [0,1] by shrinking chroma at fixed luma, not per-channel clip (clip turns blue sky cyan)."""
    Y = np.clip(lum(x), 0, 1)[..., None]
    c = x - lum(x)[..., None]
    with np.errstate(divide="ignore", invalid="ignore"):
        k = np.minimum(np.where(c > 1e-6, (1 - Y) / c, np.inf), np.where(c < -1e-6, -Y / c, np.inf))
    return np.clip(Y + np.minimum(1, k.min(2, keepdims=True)) * c, 0, 1)


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


img = np.asarray(Image.open(SRC).convert("RGB"), dtype=np.float32) / 255
H, W, _ = img.shape

# ---- 1. dehaze (dark channel prior, He et al.), hue-preserving ---------------
src = img
dark = minimum_filter(img.min(2), 15)
idx = np.argsort(dark.ravel())[-max(1, H * W // 1000):]          # brightest 0.1% of haze
A = img.reshape(-1, 3)[idx].mean(0)
t = 1 - 0.65 * minimum_filter(np.clip((img / A).min(2), 0, 1), 15)
t = guided(lum(img), t, 32, 1e-4)
t = np.clip(t, 0.6, 1)[..., None]                                # floor = max 1.7x gain, keeps sky clean
J = (img - A) / t + A
w = smoothstep(0.22, 0.48, blur(lum(src), 4))[..., None]           # full dehaze on sky/sea/hills, little on the person
J = fit(src + w * (J - src))
# keep the ORIGINAL hue (raw DCP turns the sky cyan): J's luma + chroma size, src's chroma direction
Ys, Yj = lum(src)[..., None], lum(J)[..., None]
cs, cj = src - Ys, J - Yj
ns, nj = np.linalg.norm(cs, axis=2, keepdims=True), np.linalg.norm(cj, axis=2, keepdims=True)
img = fit(Yj + cs * (nj / np.maximum(ns, 1e-4)))

# ---- 2. tone: levels + gentle filmic S-curve on luma ---------------------------
Y = lum(img)
lo, hi = np.percentile(Y, 0.05), np.percentile(Y, 99.95)
img = fit((img - lo) / (hi - lo))


def s_curve(x, k=3.4, pivot=0.45):
    f = lambda v: 1 / (1 + np.exp(-k * (v - pivot)))
    return (f(x) - f(0)) / (f(1) - f(0))


Y = lum(img)
img = fit(img * (s_curve(Y) / np.maximum(Y, 1e-4))[..., None])
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
img = img * (1 - (0.16 if FILM else 0.10) * smoothstep(0.55, 0.0, yy / H))[..., None]  # graduated ND: richer sky up top

# ---- 3. colour: vibrance + subtle cinematic split ------------------------------
Y = lum(img)[..., None]
mx, mn = img.max(2, keepdims=True), img.min(2, keepdims=True)
sat = (mx - mn) / np.maximum(mx, 1e-4)
img = fit(Y + (img - Y) * (1 + 0.22 * (1 - sat)))        # vibrance: lift dull colours most

Y = lum(img)[..., None]
shadow = 1 - smoothstep(0.05, 0.4, Y)
high = smoothstep(0.6, 0.95, Y)
img = img + shadow * np.array([-0.030, 0.010, 0.022] if FILM else [-0.010, 0.003, 0.014])              # cool shadows (sea, mountains)
img = fit(img + high * np.array([0.022, 0.010, -0.014] if FILM else [0.010, 0.005, -0.006]))          # faint warm highlights (clouds)
# skin guard: orange hues (R>G>=B) got too hot from dehaze+vibrance -> pull chroma back
R, G, B = src[..., 0], src[..., 1], src[..., 2]
skin = blur(np.clip((R - B) * 8, 0, 1) * np.clip((G - B) * 8 + 0.5, 0, 1) * (R > G), 2)[..., None]
Y = lum(img)[..., None]
img = fit(Y + (img - Y) * (1 - 0.35 * skin) + skin * np.array([0.0, 0.008, 0.010]))

# ---- 4. sharpen: clarity + edge-masked detail ---------------------------------
Y = lum(img)
clar = np.clip(Y - blur(Y, 10), -0.04, 0.04)                                 # clamp = no halo at sky/body edge
img = img + (0.16 * clar * (1 - np.abs(2 * Y - 1)))[..., None]              # local contrast, midtones
Y = lum(np.clip(img, 0, 1))
detail = np.clip(Y - blur(Y, 1.0), -0.012, 0.012)                            # texture yes, edge halos no
mask = smoothstep(0.003, 0.015, np.abs(blur(Y, 0.8) - blur(Y, 2.5)))           # skip flat sky: no JPEG noise
img = fit(img + (1.3 * detail * mask)[..., None])

# ---- 5. soft vignette ----------------------------------------------------------
d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H * 0.55) / (H / 2)) ** 2)
img = img * (1 - (0.20 if FILM else 0.12) * smoothstep(0.75, 1.5, d))[..., None]
if FILM:                                                            # fine luma grain, fixed seed
    img = img + blur(np.random.default_rng(7).normal(0, 0.016, (H, W)), 0.6)[..., None]

Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)).save(OUT, quality=97, subsampling=0)
print("A =", A.round(3), "->", OUT)

if "--compare" in sys.argv:
    a, b = Image.open(SRC).convert("RGB"), Image.open(OUT)
    c = Image.new("RGB", (a.width * 2 + 20, a.height), "white")
    c.paste(a, (0, 0)); c.paste(b, (a.width + 20, 0))
    c.resize((c.width // 2, c.height // 2), Image.LANCZOS).save(OUT.replace(".jpg", "_compare.jpg"), quality=90)
