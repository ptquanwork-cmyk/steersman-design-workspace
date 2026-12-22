# Tao asset phu: wheel supergraphic (cat tu logomark goc), vien sticker cho lon.
from pathlib import Path
from PIL import Image, ImageFilter
import re

L = Path('assets/logos')
src = (L / '3.Logomark_Anchor.svg').read_text()
paths = ''.join(re.findall(r'<path[^>]*/>', src))
for name, col in [('anchor', '#051C2C'), ('beacon', '#FED141'), ('horizon', '#003C71')]:
    # ponytail: chi cat phan banh lai trong vong tron goc, khong ve lai logo
    body = paths.replace('class="cls-1" ', '')
    (L / f'wheel_{name}.svg').write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="60.6 60.6 150 150">'
        '<defs><clipPath id="c"><circle cx="135.6" cy="135.6" r="75"/></clipPath></defs>'
        f'<g clip-path="url(#c)" fill="{col}">{body}</g></svg>')

P = Path('assets/products')
O = Path('assets/stickers')
for f in sorted(P.glob('*.png')):
    im = Image.open(f).convert('RGBA')
    im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())
    im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS).filter(ImageFilter.UnsharpMask(3, 70, 2))
    pad = 70
    W = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    W.paste(im, (pad, pad), im)
    a = (W.getchannel('A').point(lambda v: 255 if v > 60 else 0)
         .filter(ImageFilter.GaussianBlur(26))
         .point(lambda v: 0 if v < 14 else min(255, (v - 14) * 22)))
    S = Image.new('RGBA', W.size, (255, 255, 255, 0))
    S.putalpha(a)
    S.alpha_composite(W)
    S.save(O / ('p_' + f.stem.split('-', 1)[1].lower().replace('-', '_') + '.png'))
    print(f.stem, S.size)
