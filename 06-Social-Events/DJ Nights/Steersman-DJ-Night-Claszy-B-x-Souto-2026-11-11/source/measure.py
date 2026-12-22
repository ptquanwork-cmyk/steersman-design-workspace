# Prints vertical content bands (rows with non-background pixels) and the gaps between them.
import sys
from PIL import Image, ImageChops
for p in sys.argv[1:]:
    im = Image.open(p).convert('RGB')
    diff = ImageChops.difference(im, Image.new('RGB', im.size, (254, 209, 65))).convert('L').point(lambda v: 255 if v > 30 else 0)
    W, H = im.size; px = diff.load()
    ink = [any(px[x, y] for x in range(0, W, 2)) for y in range(H)]
    bands, s = [], None
    for y, v in enumerate(ink + [False]):
        if v and s is None: s = y
        if not v and s is not None: bands.append((s, y)); s = None
    print(p.split('-')[-1], 'bands', bands)
    print('   gaps', [b[0] - a[1] for a, b in zip(bands, bands[1:])], 'top', bands[0][0], 'bottom', H - bands[-1][1])
