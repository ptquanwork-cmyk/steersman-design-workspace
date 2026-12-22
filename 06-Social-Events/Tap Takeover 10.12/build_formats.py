# Tap Takeover HOD: fixed poster -> FB event cover, FB page cover, IG story.
# Poster sits untouched in the middle; AI-generated empty bg (assets/ai) extends the art around it.
import pathlib, numpy as np
from PIL import Image, ImageFilter
root = pathlib.Path(__file__).resolve().parent
poster = Image.open(root/'work/poster-fixed.png').convert('RGB')
rng = np.random.default_rng(7)

def cover(img, w, h, crop):  # crop = inner box of the AI image (drops its paper border)
    img = img.convert('RGB').crop(crop)
    s = max(w/img.width, h/img.height)
    img = img.resize((round(img.width*s), round(img.height*s)), Image.LANCZOS)
    x, y = (img.width-w)//2, (img.height-h)//2
    return img.crop((x, y, x+w, y+h))

def feather_mask(w, h, fx, fy):  # soft alpha on the poster's edges
    t = np.arange(h)/h  # TAP TAKEOVER arch spans the full poster width (rows ~0.10-0.24): keep those edges hard
    title = np.clip(np.minimum(t-0.085, 0.255-t)/0.03, 0, 1)
    fxr = (fx*(1-title) + 6*title)[:, None] if fx else np.full((h, 1), 1e-6)
    dx = np.minimum(np.arange(w), w-1-np.arange(w))[None, :]
    xs = np.clip(dx/fxr, 0, 1)
    ys = (np.clip(np.minimum(np.arange(h), h-1-np.arange(h))/fy, 0, 1) if fy else np.ones(h))[:, None]
    m = ys*xs; m = m*m*(3-2*m)
    return Image.fromarray((m*255).astype(np.uint8))

def build(name, W, H, bg, crop, ph, top, fx, fy, frame=0):
    canvas = cover(bg, W, H, crop)
    pw = round(poster.width*ph/poster.height)
    p = poster.resize((pw, ph), Image.LANCZOS)
    x = (W-pw)//2
    if frame:  # framed print: TAP TAKEOVER arch is cut by the poster edge, so show the edge on purpose
        canvas = Image.eval(canvas, lambda v: int(v*0.78))
        sh = Image.new('L', (W, H), 0); sh.paste(255, (x-frame+14, top-frame+18, x+pw+frame+14, top+ph+frame+18))
        canvas.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(22)).point(lambda v: v*0.8))
        canvas.paste((238, 220, 178), (x-frame, top-frame, x+pw+frame, top+ph+frame))
        canvas.paste(p, (x, top))
    else:
        canvas.paste(p, (x, top), feather_mask(pw, ph, fx, fy))
    a = np.asarray(canvas).astype(np.float32)
    a += rng.normal(0, 6, a.shape[:2])[..., None]  # shared grain so bg + poster read as one print
    Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(root/f'out/{name}.jpg', quality=95)
    print(name, W, H)

wide = Image.open(root/'assets/ai/bg-wide.png'); WC = (34, 32, 1342, 736)
tall = Image.open(root/'assets/ai/bg-tall.png'); TC = (0, 0, 768, 1376)
build('HOD-fb-event-cover-1920x1005', 1920, 1005, wide, WC, 893, 56, 0, 0, frame=8)
# page cover: desktop shows only the middle ~624px band (y 116..740), poster panel sits inside it
build('HOD-fb-page-cover-1640x856', 1640, 856, wide, WC, 600, 128, 0, 0, frame=6)
# story: keep logo below IG top bar (~250px)
build('HOD-ig-story-1080x1920', 1080, 1920, tall, TC, 1473, 240, 0, 110)
