# Xmas product-swap clip (ref: Pinterest wine-shop "bottle swap", cut every 4 frames @30fps).
# 17 hand-held photos -> each product made upright, same size + same spot, hands brightened,
# labels sharpened -> 1080x1920 MP4 with a synthesized Jingle Bells (public-domain tune) bed.
# py -3.12 build.py            -> out/steersman_xmas_swap.mp4 + out/stills/*.jpg + out/check.jpg
import glob, subprocess, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.signal import fftconvolve
from scipy import ndimage as ndi
from scipy.io import wavfile

HERE = Path(__file__).parent
OUT = HERE / "out"; (OUT / "stills").mkdir(parents=True, exist_ok=True)
KIT = HERE.parent / "../01-Elements/Package to understand Steerman/Steersman-Marketing-Brand-Kit-2026-10-06/09-Fonts-and-Logos/Logos"
W, H, FPS = 1080, 1920, 30
HORIZON = (0, 60, 113)  # #003C71 flat, see memory steersman-exact-brand-bg
BEACON = (254, 209, 65)  # #FED141 Steersman yellow
FONTS = KIT.parent / "Fonts"  # Bronco = Steersman display font (no Vietnamese, no '&'); Core/ has both
# client: "Giáng sinh chưa biết mua gì thì hãy ghé mua sản phẩm chúng tôi", in English
HEADLINE = ("NO IDEA WHAT TO GET", "FOR CHRISTMAS?")
SUBLINE = ("Swing by and grab our beers & hard sodas!",)

def num(p):
    s = Path(p).stem
    return next(n for n in range(22, 4, -1) if s.endswith(str(n)))
FILES = {num(f): f for f in glob.glob(str(HERE / "*.jpg"))}

# photo -> product; #14 is a close-up in another framing, left out
PRODUCTS = [("dark-horse", [5, 6]), ("flying-bees", [7, 8]), ("hoppy-monster", [9, 10]),
            ("space-pirate", [11, 12, 13]), ("peach", [15, 16]), ("tropical-punch", [17, 18]),
            ("pink-guava", [19, 20]), ("mango", [21, 22])]
# rough label box per photo read off a contact sheet: centre x, half width, label rows y0..y1 (orig px)
ROUGH = {5:(912,204,1200,1900),6:(900,210,1200,1900),7:(936,190,1260,1900),8:(936,190,1280,1900),
         9:(966,200,1320,2000),10:(950,215,1320,2000),11:(966,205,1360,2000),12:(990,210,1450,2100),
         13:(990,210,1450,2100),15:(960,270,1080,1620),16:(978,270,1080,1620),17:(930,300,1100,1680),
         18:(942,300,1090,1680),19:(960,290,1110,1680),20:(972,290,1110,1680),21:(978,290,1100,1720),22:(966,295,1110,1720)}
# where every product lands in the 1080x1920 frame: body width + label-top y (bottles / cans)
TARGET = {False: (330, 960), True: (460, 780)}

def geometry(n, a):
    """Body axis (x = cx + slope*(y-ym)), body width, label-top y. Edges fitted on per-row gradients."""
    cx, hw, y0, y1 = ROUGH[n]; can = n >= 15
    lum = np.asarray(Image.fromarray(a).filter(ImageFilter.GaussianBlur(2)), np.float32).mean(2)
    gx = np.zeros_like(lum); gx[:, 1:-1] = lum[:, 2:] - lum[:, :-2]
    pts, w = [], 70
    for y in range(y0, y1, 6):
        L, R = gx[y, cx-hw-w:cx-hw+w], -gx[y, cx+hw-w:cx+hw+w]
        if L.max() > 15 and R.max() > 15: pts.append((y, cx-hw-w+L.argmax(), cx+hw-w+R.argmax()))
    p = np.array(pts, float)
    def fit(ys, xs):  # line fit with outlier rejection (fingers, label art)
        keep = np.ones(len(ys), bool)
        for _ in range(4):
            c = np.polyfit(ys[keep], xs[keep], 1); r = np.abs(np.polyval(c, ys) - xs)
            keep = r < max(4, 2.5*np.median(r[keep]))
        return c
    cl, cr = fit(p[:, 0], p[:, 1]), fit(p[:, 0], p[:, 2]); ym = (y0+y1)/2
    g = dict(slope=(cl[0]+cr[0])/2, cx=(np.polyval(cl, ym)+np.polyval(cr, ym))/2, ym=ym,
             width=np.polyval(cr, ym)-np.polyval(cl, ym), can=can)
    # label top: dark glass -> bright label (bottles), silver shoulder -> darker label (cans)
    lum3 = np.asarray(Image.fromarray(a).filter(ImageFilter.GaussianBlur(3)), np.float32).mean(2)
    ys = np.arange(700, 2300); u = int(g['width']*.28)
    prof = np.array([lum3[y, int(axis(g, y)-u):int(axis(g, y)+u)].mean() for y in ys])
    d = np.zeros_like(prof); d[8:-8] = prof[16:] - prof[:-16]
    lo, hi = (ym-g['width']*1.1, ym-g['width']*.25) if can else (ym-g['width']*1.3, ym-g['width']*.6)
    m = (ys > lo) & (ys < hi)
    g['top'] = float(ys[m][np.argmin(d[m]) if can else np.argmax(d[m])])
    return g

def axis(g, y): return g['cx'] + g['slope']*(y - g['ym'])

def product_mask(g, shape, core=False):
    """Polygon of the bottle/can (core=True: just the label interior, never covered by fingers)."""
    w, t, s = g['width'], g['top'], g['slope']
    if core: prof = [(.03, .40), (1.05 if g['can'] else 1.7, .40)]
    elif g['can']: prof = [(-.22, .50), (1.25, .52)]
    else: prof = [(-2.15, .19), (-1.9, .19), (-1.2, .22), (-.35, .52), (1.85, .53)]
    left = [(axis(g, t+dy*w) - hw*w, t+dy*w) for dy, hw in prof]
    right = [(axis(g, t+dy*w) + hw*w, t+dy*w) for dy, hw in prof][::-1]
    m = Image.new('L', (shape[1], shape[0]), 0); ImageDraw.Draw(m).polygon(left + right, fill=255)
    return np.asarray(m.filter(ImageFilter.GaussianBlur(6)), np.float32) / 255

def blur(x, r): return np.asarray(Image.fromarray((np.clip(x, 0, 1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32)/255
def blur3(a, r): return np.asarray(Image.fromarray((np.clip(a, 0, 1)*255+.5).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32)/255
def sat(a, k):
    y = (a @ np.float32([.299, .587, .114]))[..., None]
    return y + (a - y)*k

def enhance(a8, g):
    a = a8.astype(np.float32)/255
    # 1) hands: skin pixels (YCrCb box) outside the product, lifted + a touch less red
    r, gg, b = a[..., 0], a[..., 1], a[..., 2]
    Y = .299*r + .587*gg + .114*b; Cr = .713*(r-Y) + .5; Cb = .564*(b-Y) + .5
    # shirt sits at Cr~123 Cb~133, so warm + not-blue + not-black is hand; pale highlights need Cr>130
    skin = (Cr > 130/255) & (Cr < 180/255) & (Cb > 84/255) & (Cb < 128/255) & (Y > .15)
    keepout = product_mask(g, a.shape[:2]) if not g['can'] else product_mask(g, a.shape[:2], core=True)
    sm = skin[::4, ::4] & (keepout[::4, ::4] < .5)  # quarter res for the morphology
    sm = ndi.binary_fill_holes(ndi.binary_closing(ndi.binary_opening(sm, iterations=1), iterations=4))
    lab_, nlab = ndi.label(sm); sizes = ndi.sum(sm, lab_, range(1, nlab+1))
    sm = np.isin(lab_, 1 + np.flatnonzero(sizes > 4000))  # hands/arms only, no specks
    skin = np.asarray(Image.fromarray(sm.astype(np.uint8)*255).resize(a.shape[1::-1], Image.BILINEAR), np.float32)/255
    skin = blur(skin * (1 - keepout), 4)
    lifted = sat(1 - (1 - a)**1.4, .88) * np.float32([1.0, 1.01, 1.02])
    a = a + (lifted - a) * (skin[..., None] * .9)
    # 2) labels: clarity (big-radius unsharp) + crisp detail + a little more colour, product only
    pm = product_mask(g, a.shape[:2])[..., None]
    lab = a + .35*(a - blur3(a, 28))
    lab = lab + .9*(lab - blur3(lab, 1.6))
    lab = sat(lab, 1.15)
    a = a + (lab - a)*pm
    # 3) whole frame: gentle S-curve + vibrance
    a = np.clip(a, 0, 1); a = a + .12*(a - .5)*(1 - np.abs(2*a - 1)); a = sat(a, 1.06)
    return (np.clip(a, 0, 1)*255 + .5).astype(np.uint8)

def place(a8, g):
    """Rotate upright, scale to target width, move label-top to the target spot; 2x supersampled."""
    bw, ty = TARGET[g['can']]
    S = 2; pad = 500
    src = Image.fromarray(np.pad(a8, ((pad, pad), (pad, pad), (0, 0)), mode='reflect'))
    s = bw / g['width'] * S
    phi = np.arctan(g['slope']); c, sn = np.cos(phi), np.sin(phi)
    Px, Py = axis(g, g['top']) + pad, g['top'] + pad
    Tx, Ty = W/2*S, ty*S
    A, B, D, E = c/s, sn/s, -sn/s, c/s
    big = src.transform((W*S, H*S), Image.AFFINE, (A, B, Px - A*Tx - B*Ty, D, E, Py - D*Tx - E*Ty), Image.BICUBIC)
    im = big.resize((W, H), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(1.0, 50, 2))

def text_layer(lines, font, size, max_w, leading=1.08):
    """Centred Horizon text, shrunk until the widest line fits max_w; padded for Vietnamese marks."""
    while True:
        f = ImageFont.truetype(str(FONTS / font), size)
        if max(f.getlength(l) for l in lines) <= max_w: break
        size -= 2
    lh, pad = int(size*leading), int(size*.35)
    im = Image.new('RGBA', (W, lh*(len(lines) - 1) + size + 2*pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines): d.text((W/2, pad + i*lh), l, font=f, fill=HORIZON, anchor='ma')
    return im

CARD = {}
def end_card(k):
    """Beacon card: logo stays put; headline rises in, the sub line follows one beat (16 frames) later."""
    if not CARD:
        logo = Image.open(KIT / "Logotype/Vertical Version/PNG/5.Logotype_Vertical_Horizon.png").convert('RGBA')
        logo = logo.resize((520, int(logo.height*520/logo.width)), Image.LANCZOS)
        head = text_layer(HEADLINE, "Legacy/Bronco.ttf", 150, 940, 1.0)
        sub = text_layer(SUBLINE, "Core/Commissioner-SemiBold.ttf", 54, 900)
        top = (H - (logo.height + 70 + head.height + 10 + sub.height))//2 - 60  # optical centre, above Reels UI
        bg = Image.new('RGB', (W, H), BEACON); bg.paste(logo, ((W - logo.width)//2, top), logo)
        CARD.update(bg=bg, layers=[(head, top + logo.height + 70, 0), (sub, top + logo.height + 70 + head.height + 10, 16)])
    im = CARD['bg'].copy()
    for layer, y, start in CARD['layers']:
        e = 1 - (1 - min(1, max(0, (k - start)/9)))**3  # ease-out over 9 frames
        if e <= 0: continue
        a = layer.copy(); a.putalpha(a.getchannel('A').point(lambda v: int(v*e)))
        im.paste(a, (0, int(y + 36*(1 - e))), a)
    return im

# ---------------------------------------------------------------- music: Jingle Bells, C major
SR, BPM = 44100, 112.5
BEAT = 60/BPM  # 16 frames at 30 fps -> a 16th note = 4 frames = one swap, like the ref
def mtof(m): return 440*2**((m-69)/12)
def env(n, a, d): t = np.arange(n)/SR; return np.minimum(t/a, 1)*np.exp(-t/d)
def glock(f, dur):
    n = int((dur+1.6)*SR); t = np.arange(n)/SR; x = np.zeros(n)
    for ratio, amp, dec in ((1, 1, 1.1), (2.756, .45, .45), (5.404, .22, .2), (8.933, .1, .1)):
        x += amp*np.sin(2*np.pi*f*ratio*t)*env(n, .002, dec)
    x += .35*np.sin(2*np.pi*f/2*t)*env(n, .02, .6)  # soft body an octave down
    return x
def epiano(f, dur):
    n = int((dur+.8)*SR); t = np.arange(n)/SR
    return (np.sin(2*np.pi*f*t) + .25*np.sin(4*np.pi*f*t) + .15*np.sin(2*np.pi*7*f*t)*env(n, .001, .03)) * env(n, .004, .35)
def bass(f, dur):
    n = int((dur+.3)*SR); t = np.arange(n)/SR
    return (np.sin(2*np.pi*f*t) + .3*np.sin(4*np.pi*f*t)) * env(n, .006, .45)
def kick():
    n = int(.25*SR); t = np.arange(n)/SR
    return np.sin(2*np.pi*(50*t + 70*(1 - np.exp(-35*t))/35)) * env(n, .002, .09)
def jingle(rng, length=.12, k=28):
    n = int((length+.05)*SR); x = np.zeros(n)
    for _ in range(k):
        o = rng.integers(0, int(.018*SR)); f = rng.uniform(4200, 11000)
        t = np.arange(n-o)/SR; x[o:] += np.sin(2*np.pi*f*t + rng.uniform(0, 6.3))*np.exp(-t/rng.uniform(.02, length))
    return x/k*4

def music():
    total = 24*BEAT
    L = np.zeros(int((total+2)*SR)); R = L.copy()
    def add(x, t, gl, gr):
        i = max(0, int(t*SR)); j = min(len(L), i+len(x)); L[i:j] += gl*x[:j-i]; R[i:j] += gr*x[:j-i]
    # melody (beats): "Jingle bells, jingle bells, jingle all the way ... open sleigh!"
    mel = [(76,1),(76,1),(76,2), (76,1),(76,1),(76,2), (76,1),(79,1),(72,1.5),(74,.5), (76,4),
           (79,1),(79,1),(77,1),(74,1), (72,4)]
    t = 0
    for m, d in mel:
        add(glock(mtof(m), d*BEAT), t*BEAT, .30, .26); t += d
    add(glock(mtof(84), 4*BEAT), 20*BEAT + .02, .14, .18)  # octave ring on the last C
    # harmony per beat: C C C G7 for bar 3, G7 bar 5, C elsewhere
    C, G7 = ([48, 43], [60, 64, 67]), ([43, 38], [55, 59, 62, 65])
    chords = [C]*11 + [G7] + [C]*4 + [G7]*4
    for b, (bs, ch) in enumerate(chords):
        if b % 2 == 0: add(bass(mtof(bs[0] if b % 4 == 0 else bs[1]), BEAT), b*BEAT, .42, .42)
        else:
            for k, m in enumerate(ch): add(epiano(mtof(m), BEAT*.6), b*BEAT + .004*k, .07, .09)
        if b % 2 == 0: add(kick(), b*BEAT, .22, .22)
    # final bar: held C chord + low C
    for m in (36, 48): add(bass(mtof(m), 3*BEAT)*1.0, 20*BEAT, .35, .35)
    for k, m in enumerate((60, 64, 67, 72)): add(epiano(mtof(m), 3*BEAT), 20*BEAT + .01*k, .09, .09)
    # sleigh bells: 8ths, accent on the off-beats, a long shake on the last bar
    rng = np.random.default_rng(3)
    for e in range(40):
        acc = .9 if e % 2 else .45
        add(jingle(rng), e*BEAT/2 + rng.normal(0, .004), acc*.55, acc*.75)
    for e in range(16):
        add(jingle(rng, .09, 20), 20*BEAT + e*BEAT/6, .5*np.exp(-e/6), .6*np.exp(-e/6))
    # room: exponential-noise reverb
    ir_n = int(1.3*SR); tt = np.arange(ir_n)/SR; rng2 = np.random.default_rng(9)
    ir = [rng2.normal(size=ir_n)*np.exp(-tt/.32) for _ in range(2)]
    wetL, wetR = fftconvolve(L, ir[0])[:len(L)], fftconvolve(R, ir[1])[:len(R)]
    wetL *= .22*np.abs(L).max()/np.abs(wetL).max(); wetR *= .22*np.abs(R).max()/np.abs(wetR).max()
    out = np.stack([L + wetL, R + wetR], 1)[:int(total*SR)]
    fade = int(1.4*SR); out[-fade:] *= np.linspace(1, 0, fade)[:, None]**1.5
    out = np.tanh(out/np.abs(out).max()*1.3)/np.tanh(1.3)*.89
    wavfile.write(OUT / "music.wav", SR, (out*32767).astype(np.int16))

# ---------------------------------------------------------------- build
def main():
    stills, check = {}, []
    for name, ns in PRODUCTS:
        stills[name] = []
        for i, n in enumerate(ns):
            a8 = np.asarray(Image.open(FILES[n]).convert('RGB'))
            g = geometry(n, a8)
            im = place(enhance(a8, g), g)
            im.save(OUT / "stills" / f"{len(stills)}{'abc'[i]}_{name}.jpg", quality=95)
            stills[name].append(np.asarray(im))
            check.append(im.resize((270, 480)))
            print(n, name, f"tilt {np.degrees(np.arctan(g['slope'])):+.1f}°  width {g['width']:.0f}  top {g['top']:.0f}")
    sheet = Image.new('RGB', (270*9, 960), 'white')
    for k, t in enumerate(check):
        d = ImageDraw.Draw(t); d.line([(135, 0), (135, 480)], fill=(255, 0, 255))
        for y in (TARGET[False][1], TARGET[True][1]): d.line([(0, y/4), (270, y/4)], fill=(0, 255, 255))
        sheet.paste(t, ((k % 9)*270, (k//9)*480))
    sheet.save(OUT / "check.jpg", quality=88)

    music()
    names = [p[0] for p in PRODUCTS]
    frames = []  # (array or callable) per frame
    for cyc in range(6):  # bars 1-3: a swap every 16th note (4 frames), 6 rounds of 8 products
        for name in names: frames += [stills[name][cyc % len(stills[name])]]*4
    for name in names: frames += [stills[name][0]]*8  # bar 4 ("way"): slows to 8ths
    endn = 128  # bars 5-6 ("open sleigh" + final C): end card, long enough to read the slogan
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", str(OUT / "music.wav"), "-c:v", "libx264", "-preset", "slow", "-crf", "16",
           "-pix_fmt", "yuv420p", "-profile:v", "high", "-c:a", "aac", "-b:a", "192k",
           "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "44100", "-shortest", "-movflags", "+faststart",
           str(OUT / "steersman_xmas_swap.mp4")]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in frames: p.stdin.write(np.ascontiguousarray(f).tobytes())
    for k in range(endn): p.stdin.write(np.asarray(end_card(k)).tobytes())
    p.stdin.close(); assert p.wait() == 0
    print("frames", len(frames) + endn, "->", OUT / "steersman_xmas_swap.mp4")

if __name__ == "__main__":
    main()
