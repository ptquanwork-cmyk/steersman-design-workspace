"""Assets for the flying-food versions (layouts.html ?v=7 / ?v=8). Run after prep_photos.py + cut_ai.py.
- assets/{karaage,platter}-tvc.png : brighter, punchier TVC grade of the real trays
- assets/ai/fx-<name>.png          : the cut AI elements under short names
- assets/ai/fx-<name>-far.png      : half-size, defocused copy for depth (far pieces)
- assets/ai/fx-<name>-ds.png       : copy with a soft navy drop shadow (for the yellow background)
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

A = Path(__file__).parent / "assets"
AI = A / "ai"
ANCHOR = (5, 28, 44)
NAMES = {
    "bf0": "el-karaage-buffalo-2-0", "bf1": "el-karaage-buffalo-2-1",
    "lp0": "el-karaage-lemonpepper-3-0", "lp1": "el-karaage-lemonpepper-3-1", "lp2": "el-karaage-lemonpepper-3-2",
    "fork": "el-karaage-fork-0", "drop0": "el-karaage-buffalo-2-2", "drop1": "el-karaage-buffalo-2-3",
    "sausage": "el-sausage-elements-0", "pickle0": "el-sausage-elements-1", "pickle1": "el-sausage-elements-2",
    "slices": "el-sausage-elements-3",
}


def tvc(im, lift=.09, s=.13, vib=.22, warm=(1.03, 1.0, .95)):
    rgb = np.asarray(im.convert("RGB"), np.float32) / 255
    x = np.clip(rgb * warm, 0, 1) ** (1 - lift)               # warm + open the mids up
    x = x + s * (x * x * (3 - 2 * x) - x)                    # contrast
    mean = x.mean(-1, keepdims=True); sat = x.max(-1, keepdims=True) - x.min(-1, keepdims=True)
    x = mean + (x - mean) * (1 + vib * (1 - sat))            # vibrance
    out = Image.fromarray(np.uint8(np.clip(x, 0, 1) * 255)).filter(ImageFilter.UnsharpMask(30, 12, 0))
    out.putalpha(im.getchannel("A"))
    return out


def shadowed(im, blur=.03, off=(.015, .04), opacity=.42):
    """Soft navy drop shadow baked in; returns (image, pad px on every side). Shadow is built at <=800 px."""
    w, h = im.size
    pad = int(max(w, h) * (blur * 3 + max(off)))
    W, H = w + 2 * pad, h + 2 * pad
    q = max(1, max(W, H) // 800)
    a = Image.new("L", (W, H))
    a.paste(im.getchannel("A").point(lambda v: int(v * opacity)), (pad + int(w * off[0]), pad + int(h * off[1])))
    a = a.resize((W // q, H // q), Image.BOX).filter(ImageFilter.GaussianBlur(max(w, h) * blur / q)).resize((W, H), Image.BICUBIC)
    can = Image.new("RGBA", (W, H), ANCHOR + (255,))
    can.putalpha(a)
    can.alpha_composite(im, (pad, pad))
    return can, pad


if __name__ == "__main__":
    pads = {}  # pad / width, pasted into layouts.html (PAD) so -ds images line up with the plain ones
    for n in ("karaage", "platter"):
        im = tvc(Image.open(A / f"{n}.png"))
        im.save(A / f"{n}-tvc.png")
        ds, pad = shadowed(im, blur=.018, off=(0, .03), opacity=.5)
        ds.save(A / f"{n}-tvc-ds.png")
        pads[n] = round(pad / im.width, 4)
    for short, src in NAMES.items():
        im = Image.open(AI / f"{src}.png").convert("RGBA")
        im.save(AI / f"fx-{short}.png")
        far = im.resize((im.width // 2, im.height // 2), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3))
        far.save(AI / f"fx-{short}-far.png")
        ds, pad = shadowed(im)
        ds.save(AI / f"fx-{short}-ds.png")
        pads[short] = round(pad / im.width, 4)
    print(pads)
