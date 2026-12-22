# DJ Night - Claszy B x Souto. Renders Post 1:1, Story 9:16, FB event cover.
# Hip-hop pass (client feedback 12/11): logo ALWAYS top-centre, date/time flanking it;
# Haettenschweiler title, Old English (blackletter) DJ names, grunge texture on yellow + black band,
# B&W tilted photo panels with hard shadows. Address stays Bricolage (needs Vietnamese glyphs).
# Run: python build.py   (needs Chrome; renders at 2x then Lanczos down for sharp type)
import os, subprocess, random
from PIL import Image, ImageOps, ImageEnhance, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE)
A = os.path.join(HERE, 'assets')
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
FONT = 'file:///C:/Users/quanp/Downloads/CODEX WORKSPACE/Steerman/02-Posters/Dis poster/output/fonts/Bricolage/Bricolage/variable/BricolageGrotesque[opsz,wdth,wght].ttf'
Y, K = '#FED141', '#101010'
DATE, TIME = 'SAT 14.11', '8PM - LATE'
BW = True       # ponytail: False = natural colour photos
GRIT = 1.0      # texture strength knob (0 = clean)

# name (blackletter), file, face-centre x, head-top y, deck y (native px) -> crop spans head to deck
DJS = [('Claszy B', 'claszy-14oct.png', 1440, 400, 2150),
       ('Souto',    'souto-4.jpg',      662,  110, 1800)]

def crop(src, cx, top, bottom, w, h, key):
    im = Image.open(os.path.join(A, src)).convert('RGB')
    a = w / h
    ch = (bottom - top) * 1.12; cw = ch * a
    if cw > im.width: cw = im.width; ch = cw / a          # ponytail: narrow source -> tighter crop
    x0 = min(max(cx - cw / 2, 0), im.width - cw)
    y0 = min(max(top - ch * .06, 0), im.height - ch)
    out = im.crop((round(x0), round(y0), round(x0 + cw), round(y0 + ch))).resize((w * 2, h * 2), Image.LANCZOS)
    if BW:
        out = ImageEnhance.Contrast(ImageOps.autocontrast(ImageOps.grayscale(out), cutoff=1)).enhance(1.3).convert('RGB')
    name = f'_{key}_{src.split(".")[0]}.jpg'; out.save(os.path.join(A, name), quality=96)
    return 'assets/' + name

def texture(W, H, key):
    """Mottled yellow paper (bg) + transparent grit overlay (dark + light specks) at 2x."""
    random.seed(7); w, h = W * 2, H * 2
    fine = Image.effect_noise((w // 6, h // 6), 64).resize((w, h), Image.BICUBIC)      # paper tooth
    broad = Image.effect_noise((w // 90 + 2, h // 90 + 2), 64).resize((w, h), Image.BICUBIC)  # uneven ink
    mott = ImageChops.add(fine.point(lambda v: int((v - 128) * .10 * GRIT + 128)),
                          broad.point(lambda v: int((v - 128) * .07 * GRIT + 128)), 1, -10)  # ~ -10 offset -> 246 mean
    bg = ImageChops.multiply(Image.new('RGB', (w, h), Y), Image.merge('RGB', [mott] * 3))
    bg.save(os.path.join(A, f'_{key}_bg.jpg'), quality=94)
    def specks(scale, thr, alpha):
        n = Image.effect_noise((w // scale, h // scale), 72).resize((w, h), Image.BILINEAR)
        return n.point(lambda v: int(alpha * GRIT) if v > thr else 0)
    dark = ImageChops.lighter(specks(3, 236, 150), specks(9, 246, 90))
    light = ImageChops.lighter(specks(2, 240, 120), specks(7, 248, 70))
    grit = Image.new('RGBA', (w, h), (16, 16, 16, 0)); grit.putalpha(dark)
    wl = Image.new('RGBA', (w, h), (255, 248, 225, 0)); wl.putalpha(light)
    Image.alpha_composite(grit, wl).save(os.path.join(A, f'_{key}_grit.png'))
    return f'assets/_{key}_bg.jpg', f'assets/_{key}_grit.png'

CSS = f'''<!doctype html><meta charset=utf-8><style>
@font-face{{font-family:B;src:url("{FONT}")}}
*{{margin:0;box-sizing:border-box}}
body{{background:{Y} center/100% 100%;color:{K};font-family:B;font-variation-settings:'wdth' 75,'opsz' 96;font-weight:800;overflow:hidden;position:relative}}
.cap{{text-box:trim-both cap alphabetic;line-height:1;white-space:nowrap}}
.hat{{font-family:Haettenschweiler;font-weight:400;font-variation-settings:normal;letter-spacing:.01em}}
.ole{{font-family:'Old English Text MT';font-weight:400;font-variation-settings:normal}}
.col{{position:absolute;display:flex;flex-direction:column;justify-content:space-between}}
.top{{display:grid;grid-template-columns:1fr auto 1fr;align-items:center}}
.h,.h2{{width:fit-content}}
.pans{{display:flex;justify-content:space-between}}
.pan{{position:relative}}
.pan img{{display:block;border:6px solid {K};box-shadow:14px 14px 0 {K}}}
.tag{{position:absolute;left:50%;background:{K};color:{Y};padding:.16em .3em .2em;white-space:nowrap;line-height:1}}
.tag span{{display:block;text-box:trim-both cap alphabetic}}
.band{{position:absolute;left:0;right:0;bottom:0;background:{K};color:{Y};display:flex;justify-content:space-between;align-items:center}}
.grit{{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}}
</style>'''

def fit(sel, width):   # scale font so element's rendered width == width
    return f"for(const e of document.querySelectorAll('{sel}')){{e.style.fontSize='100px';e.style.fontSize=(100*{width}/e.getBoundingClientRect().width)+'px'}}"

def panel(i, key, pan_w, pan_h, tag_px, tilt=2.2, style=''):
    n, f, cx, t, b = DJS[i]; s = crop(f, cx, t, b, pan_w, pan_h, key)
    r = -tilt if i == 0 else tilt
    return (f'<div class=pan style="transform:rotate({r}deg);{style}"><img src="{s}" width={pan_w} height={pan_h}>'
            f'<div class="tag ole" style="font-size:{tag_px}px;bottom:-{tag_px*.42}px;transform:translateX(-50%) rotate({-r*1.6}deg)"><span>{n}</span></div></div>')

def panels(key, pan_w, pan_h, tag_px):
    return panel(0, key, pan_w, pan_h, tag_px) + panel(1, key, pan_w, pan_h, tag_px)

ADDR = '84 PHẠM VIẾT CHÁNH, BÌNH THẠNH WARD, HO CHI MINH CITY'

def datebar(px, padx):
    return (f'<div style="background:{K};color:{Y};display:flex;justify-content:space-between;align-items:center;padding:{px*.32}px {padx}px">'
            f'<div class="cap hat" style="font-size:{px}px">{DATE}</div><div class="cap hat" style="font-size:{px*.6}px;opacity:.9">✕</div>'
            f'<div class="cap hat" style="font-size:{px}px">{TIME}</div></div>')

def story(W, H):
    # logo alone top-centre; DJ NIGHT; date/time bar; photos; compact band: venue + full one-line address
    # client 12/11: logo higher, DJ NIGHT is the hero (stretched 1.3x tall), venue line smaller
    pad, bh, stretch = 60, 214, 1.3
    body = f'''<div class=col style="left:{pad}px;right:{pad}px;top:140px;bottom:{bh+56}px">
 <img src="assets/logo.svg" width=200 height=200 style="align-self:center">
 <div class="cap hat h" style="align-self:center;transform-origin:50% 0">DJ NIGHT</div>
 {datebar(74, 34)}
 <div class=pans>{panels('story', 450, 640, 74)}</div>
</div>
<div class=band style="height:{bh}px;flex-direction:column;justify-content:flex-start;align-items:center;gap:24px;padding-top:50px">
 <div class="cap hat" style="font-size:76px">STEERSMAN BREWERY</div><div class=cap style="font-size:34px">{ADDR}</div></div>'''
    js = (fit('.h', 960) + f";const h=document.querySelector('.h'),r=h.getBoundingClientRect().height;"
          f"h.style.transform='scaleY({stretch})';h.style.marginBottom=(r*{stretch-1})+'px'")
    return shell(W, H, 'story', body, js)

def top(logo, side_px):
    return f'''<div class=top><div class="cap hat" style="font-size:{side_px}px">{DATE}</div>
  <img src="assets/logo.svg" width={logo} height={logo}>
  <div class="cap hat" style="font-size:{side_px}px;justify-self:end">{TIME}</div></div>'''

def band(h, padx, px, pad_bottom=0, two_line=True):
    addr = ('<div class=cap>84 PHẠM VIẾT CHÁNH</div><div class=cap>BÌNH THẠNH WARD</div>' if two_line
            else '<div class=cap>84 PHẠM VIẾT CHÁNH, BÌNH THẠNH WARD</div>')
    return f'''<div class=band style="height:{h}px;padding:0 {padx}px {pad_bottom}px;font-size:{px}px">
 <div class="cap hat" style="font-size:{px*1.9}px">STEERSMAN BREWERY</div>
 <div style="display:flex;flex-direction:column;align-items:flex-end;gap:{px*.5}px">{addr}</div></div>'''

def shell(W, H, key, body, script):
    bg, grit = texture(W, H, key)
    return CSS + f'''<body style="width:{W}px;height:{H}px;background-image:url({bg})">{body}
<img class=grit src="{grit}"><script>document.fonts.ready.then(()=>{{{script}}})</script>'''

def page(W, H, key, pad, top_y, col_bottom, logo, side_px, pan_w, pan_h, tag_px, title_w, band_args):
    body = f'''<div class=col style="left:{pad}px;right:{pad}px;top:{top_y}px;bottom:{col_bottom}px">
 {top(logo, side_px)}
 <div class="cap hat h" style="align-self:center">DJ NIGHT</div>
 <div class=pans>{panels(key, pan_w, pan_h, tag_px)}</div>
</div>{band(*band_args)}'''
    return shell(W, H, key, body, fit('.h', title_w))

def cover(W, H):
    # "1 bên Claszy B, 1 bên Souto": a photo on each side, centre column = logo / DJ / NIGHT / date bar
    m, bh, cw = 64, 116, 540; pan_w, pan_h = 520, 724; top_y = 52
    cx = (W - cw) // 2
    body = f'''{panel(0, 'cover', pan_w, pan_h, 70, style=f'position:absolute;left:{m+8}px;top:{top_y+12}px')}
{panel(1, 'cover', pan_w, pan_h, 70, style=f'position:absolute;right:{m+8}px;top:{top_y+12}px')}
<div class=col style="left:{cx}px;width:{cw}px;top:{top_y-14}px;bottom:{bh+40}px">
 <img src="assets/logo.svg" width=168 height=168 style="align-self:center">
 <div style="display:flex;flex-direction:column;align-items:center;gap:24px"><div class="cap hat h2">DJ</div><div class="cap hat h">NIGHT</div></div>
 {datebar(58, 26)}
</div>
<div class=band style="height:{bh}px;padding:0 {m}px">
 <div class="cap hat" style="font-size:58px">STEERSMAN BREWERY</div><div class=cap style="font-size:34px">{ADDR}</div></div>'''
    js = fit('.h', cw) + ";document.querySelector('.h2').style.fontSize=document.querySelector('.h').style.fontSize"
    return shell(W, H, 'cover', body, js)

JOBS = {
    #                                              key   pad top colBot logo side pan_w pan_h tag titleW  band(h,padx,px,padBottom)
    'Post-1080x1080':  (1080, 1080, lambda: page(1080, 1080, 'post', 46, 30, 162, 150, 64, 456, 372, 62, 1000, (116, 46, 28))),
    'Story-1080x1920': (1080, 1920, lambda: story(1080, 1920)),
    'Facebook-Event-Cover-1920x1005': (1920, 1005, lambda: cover(1920, 1005)),
}

for name, (W, H, fn) in JOBS.items():
    html = os.path.join(HERE, name + '.html')
    open(html, 'w', encoding='utf-8').write(fn())
    big = os.path.join(HERE, '_' + name + '@2x.png')
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files',
                    '--force-device-scale-factor=2', f'--window-size={W},{H}', '--virtual-time-budget=4000',
                    f'--screenshot={big}', 'file:///' + html.replace('\\', '/')], capture_output=True)
    im = Image.open(big).convert('RGB')
    assert im.size == (W * 2, H * 2), im.size
    im = im.resize((W, H), Image.LANCZOS)
    im.save(os.path.join(OUT, f'Steersman-DJ-Night-{name}.png'))
    im.save(os.path.join(OUT, f'Steersman-DJ-Night-{name}.jpg'), quality=95, subsampling=0)
    os.remove(big)
    print('ok', name)
