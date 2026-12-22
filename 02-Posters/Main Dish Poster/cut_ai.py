"""Cut the AI-generated flying elements (Figma / Gemini image, magenta backdrop) into separate pieces,
un-mix the magenta from the edges, tone-match them to the real graded tray, then TVC grade + 2x upscale.
Run: py -3.12 cut_ai.py   -> assets/ai/el-<source>-<n>.png  (+ a contact sheet in scratch)
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

A = Path(__file__).parent / "assets"
AI = A / "ai"
# source: (real reference box in assets/karaage.png or platter.png for tone match, match strength)
SOURCES = {
    "gen-karaage-lemonpepper-3": ("karaage.png", (2100, 500, 2600, 1000), .55),
    "gen-karaage-buffalo-2": ("karaage.png", (3100, 800, 3500, 1300), .45),
    "gen-karaage-fork": ("karaage.png", (2100, 500, 2600, 1000), .5),
    "gen-sausage-elements": ("platter.png", (3300, 600, 4200, 1500), .35),
}
MIN_AREA = 900  # px; smaller blobs are crumbs/droplets


def key(img):
    rgb = np.asarray(img.convert("RGB"), np.float32)
    border = np.concatenate([rgb[:8].reshape(-1, 3), rgb[-8:].reshape(-1, 3), rgb[:, :8].reshape(-1, 3), rgb[:, -8:].reshape(-1, 3)])
    K = np.median(border, 0)
    m = np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1]           # magenta-ness
    t1 = (min(K[0], K[2]) - K[1]) * .72
    a = np.clip((t1 - m) / (t1 - 25), 0, 1)
    fg = (rgb - (1 - a[..., None]) * K) / np.maximum(a[..., None], .05)  # un-mix the backdrop
    fg = np.clip(fg, 0, 255)
    fg[..., 2] = np.minimum(fg[..., 2], (fg[..., 0] + fg[..., 1]) / 2 + 12)  # kill leftover pink spill
    return fg, a


def components(a):
    # ponytail: label at 1/4 res after an opening (PIL floodfill is pure Python), masks scaled back up
    q = 4
    m = Image.fromarray(np.uint8((a > .5) * 255))
    small = m.resize((m.width // q, m.height // q), Image.BOX).point(lambda v: 255 if v > 127 else 0)
    small = small.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
    left = np.asarray(small) > 0
    out = []
    while left.any():
        ys, xs = np.nonzero(left)
        comp = np.zeros_like(left)
        comp[ys[0], xs[0]] = True
        while True:  # 8-connected region grow inside the mask (PIL floodfill left labels unchanged here)
            g = comp.copy()
            g[1:] |= comp[:-1]; g[:-1] |= comp[1:]
            g[:, 1:] |= g[:, :-1].copy(); g[:, :-1] |= g[:, 1:].copy()
            g &= left
            if (g == comp).all():
                break
            comp = g
        left &= ~comp
        if comp.sum() * q * q >= MIN_AREA:
            out.append(np.asarray(Image.fromarray(np.uint8(comp * 255)).resize(m.size, Image.NEAREST)) > 0)
    return out


def decontaminate(fg, a, r=4):
    """Edge pixels take the colour of the nearby solid interior, so no magenta tint survives in the fringe."""
    m = np.uint8((a > .97) * 255)
    blur = lambda x, mode: np.asarray(Image.fromarray(x, mode).filter(ImageFilter.GaussianBlur(r)), np.float32)
    num = blur(np.uint8(np.clip(fg * (m[..., None] / 255), 0, 255)), "RGB")
    den = blur(m, "L")[..., None] / 255
    bleed = num / np.maximum(den, 1e-3)
    w = np.clip((a - .8) / .17, 0, 1)[..., None]  # solid keeps its own colour, the fringe takes the bleed
    return np.where(den > .02, fg * w + bleed * (1 - w), fg)


def grade(fg, a, ref_mean, strength):
    sel = a > .9
    gain = 1 + strength * (ref_mean / fg[sel].mean(0) - 1)
    x = np.clip(fg * gain, 0, 255) / 255
    x = x + .14 * (x * x * (3 - 2 * x) - x)                    # TVC contrast
    mean = x.mean(-1, keepdims=True); sat = x.max(-1, keepdims=True) - x.min(-1, keepdims=True)
    x = mean + (x - mean) * (1 + .14 * (1 - sat))               # vibrance
    return np.clip(x * 255, 0, 255)


for stem, (ref_file, box, strength) in SOURCES.items():
    src = Image.open(AI / f"{stem}.png")
    fg, a = key(src)
    ref = np.asarray(Image.open(A / ref_file).convert("RGBA").crop(box), np.float32)
    ref_mean = ref[ref[..., 3] > 250][:, :3].mean(0)
    fg = grade(fg, a, ref_mean, strength)
    fg = decontaminate(fg, a)
    a = np.clip((a - .12) / .88, 0, 1)  # choke the outermost, most backdrop-mixed edge
    soft = np.asarray(Image.fromarray(np.uint8((a > .5) * 255)).filter(ImageFilter.MaxFilter(9)), np.float32) / 255
    for i, comp in enumerate(components(a)):
        # grow the hard component a little so its soft edge + nearby crumbs come along
        grow = np.asarray(Image.fromarray(np.uint8(comp * 255)).filter(ImageFilter.MaxFilter(15)), np.float32) / 255
        alpha = a * grow * soft
        ys, xs = np.nonzero(alpha > .02)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        rgba = np.dstack([fg[y0:y1, x0:x1], alpha[y0:y1, x0:x1] * 255]).astype(np.uint8)
        im = Image.fromarray(rgba, "RGBA")
        im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)  # 2x for print, then crisp up
        rgb, al = im.convert("RGB").filter(ImageFilter.UnsharpMask(2.2, 90, 2)), im.getchannel("A")
        # last despill on the edge band: none of this food has more blue than green, so any left is backdrop
        x = np.asarray(rgb).astype(np.int16); edge = np.asarray(al) < 250
        x[..., 2] = np.where(edge, np.minimum(x[..., 2], x[..., 1] + 2), x[..., 2])
        rgb = Image.fromarray(x.astype(np.uint8))
        rgb.putalpha(al)
        name = f"el-{stem[4:]}-{i}.png"
        rgb.save(AI / name)
        print(name, rgb.size)
