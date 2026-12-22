#!/usr/bin/env python
# Chuan bi asset: crop art label soda (vector -> PNG), pirate die-cut, glass tint.
import glob, colorsys
from pathlib import Path
import fitz
from PIL import Image, ImageFilter
R = Path(__file__).resolve().parent.parent
D = R.parent / 'Dis poster'
OUT = R / 'assets'
ST = R.parent.parent / '05-Print-Packaging/Steersman-Fridge-Decal-2026-11-06/assets/stickers'

# 1) art soda: NHAN DAN MOI (Hard Soda_Sticker Label (1).pdf), chi lay o giua: wordmark + art + ten.
# Cat tren dong ABV (ABV lay tu lon moi nhat, ghi o cot thong tin).
import json
d = fitz.open(D / 'Package to understand Steerman/Hard Soda_Sticker Label (1).pdf')
BG = {}
for i, n in enumerate(['peach', 'tropical', 'mango', 'guava']):
    pm = d[i].get_pixmap(dpi=900, clip=fitz.Rect(182, 0, 401, 222))
    pm.save(OUT / f'soda_{n}.png')
    BG[n] = '#%02X%02X%02X' % d[i].get_pixmap(dpi=36, clip=fitz.Rect(285, 2, 295, 8)).pixel(1, 1)[:3]
    print(n, pm.width, pm.height, BG[n])

# Yuzu Lemon: art Figma AI tren nen magenta -> tach nen
y = Image.open(OUT / 'yuzu_raw.png').convert('RGB')
r, g, b = y.split()
# do "magenta": R va B cao hon G nhieu
key = Image.merge('RGB', (r, g, b)).point(lambda v: v)
px = y.load()
A = Image.new('L', y.size)
ap = A.load()
for yy in range(y.height):
    for xx in range(y.width):
        R_, G_, B_ = px[xx, yy]
        m = min(R_, B_) - G_          # ~170 tren nen, <=0 tren art
        ap[xx, yy] = 0 if m > 120 else 255 if m < 40 else int(255 * (120 - m) / 80)
        if 0 < ap[xx, yy] < 255 or m > 25:  # khu ven hong
            G2 = max(G_, min(R_, B_) - 25)
            px[xx, yy] = (min(R_, G2 + 60), G2, min(B_, G2 + 30))
A = A.filter(ImageFilter.GaussianBlur(.6))
y.putalpha(A)
y = y.crop(A.point(lambda v: 255 if v > 20 else 0).getbbox())
y.save(OUT / 'yuzu.png')
BG['yuzu'] = '#F6C945'
(OUT / 'soda_bg.json').write_text(json.dumps(BG))
print('yuzu', y.size)

# 2) Space Pirate: chi co ban 525px -> phong to 6x, lam net lai, them vien die-cut trang
im = Image.open(D / 'Package to understand Steerman/Misc. Icon Pack/Icon - Space Pirate.PNG').convert('RGBA')
im = im.crop(im.getbbox())
k = 6
pad = 22
big = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad))
big.paste(im, (pad, pad))
big = big.resize((big.width * k, big.height * k), Image.LANCZOS)
A0 = big.getchannel('A')
# ponytail: art phang nen tang contrast alpha la du; can net hon thi xin file vector goc
alpha = A0.point(lambda v: max(0, min(255, int((v - 127) * 6 + 127))))
halo = A0.point(lambda v: 255 if v > 90 else 0)
for _ in range(8):
    halo = halo.filter(ImageFilter.MaxFilter(13))
halo = halo.filter(ImageFilter.GaussianBlur(6)).point(lambda v: 255 if v > 127 else 0).filter(ImageFilter.GaussianBlur(1.2))
out = Image.new('RGBA', big.size, (255, 255, 255, 0))
out.putalpha(halo)
art = big.copy()
art.putalpha(alpha)
out = Image.alpha_composite(out, art)
out = out.crop(out.getbbox())
out.save(OUT / 'pirate.png')
print('pirate', out.size)

# 3) ly soda: doi hue phan bia cua glass_light
g = Image.open(ST / 'glass_light.png').convert('RGBA')
h, s, v = g.convert('RGB').convert('HSV').split()
A = g.getchannel('A')
m = s.point(lambda x: 255 if x > 40 else 0)
for name, hue, sat, val in [('guava', 340, .55, 1.0), ('tropical', 350, .34, 1.03), ('peach', 16, .85, 1.0)]:
    hh = Image.composite(Image.new('L', g.size, int(hue / 360 * 255)), h, m)
    ss = Image.composite(s.point(lambda x: int(x * sat)), s, m)
    vv = Image.composite(v.point(lambda x: min(255, int(x * val))), v, m)
    o = Image.merge('HSV', (hh, ss, vv)).convert('RGBA')
    o.putalpha(A)
    o.save(OUT / f'glass_{name}.png')

