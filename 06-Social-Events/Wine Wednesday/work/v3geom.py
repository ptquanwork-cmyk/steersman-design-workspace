# Silhouettes of the bottles/glasses in ai/wine-v3.png (1024x1280). Profiles = (y, half_width) about an axis.
import numpy as np
from PIL import Image, ImageDraw

BOTTLE = [(0, 26), (6, 31), (121, 31), (126, 33), (157, 34), (185, 52), (220, 70), (250, 75), (270, 76),
          (625, 76), (632, 74), (637, 66)]          # y relative to the top of the capsule
OBJ = {  # name: (axis x, top y, profile, scale-x)
    "tempranillo": (226, 305, BOTTLE, 1.0),
    "verdejo": (596, 315, BOTTLE, 1.01),
    # glass bowl profiles, absolute y
    "red_glass": (381, None, [(530, 60), (536, 66), (580, 74), (620, 80), (660, 82), (700, 81), (730, 77),
                              (760, 66), (775, 50), (785, 25), (791, 11), (950, 10), (962, 22), (968, 40)], 1.0),
    "white_glass": (769, None, [(542, 59), (548, 65), (590, 74), (640, 81), (695, 83), (730, 80), (760, 70),
                                (780, 54), (792, 30), (800, 11), (965, 9), (976, 22), (982, 40)], 1.0),
}
FEET = {"red_glass": (381, 983, 80, 20), "white_glass": (763, 994, 79, 21)}


def poly(name):
    ax, top, prof, sx = OBJ[name]
    pts = [(y + (top or 0), w * sx) for y, w in prof]
    return [(ax - w, y) for y, w in pts] + [(ax + w, y) for y, w in reversed(pts)]


def mask(names, size=(1024, 1280), blur=0):
    from PIL import ImageFilter
    m = Image.new("L", size, 0)
    d = ImageDraw.Draw(m)
    for n in names:
        d.polygon(poly(n), fill=255)
        if n in FEET:
            cx, cy, a, b = FEET[n]
            d.ellipse([cx - a, cy - b, cx + a, cy + b], fill=255)
    return m.filter(ImageFilter.GaussianBlur(blur)) if blur else m
