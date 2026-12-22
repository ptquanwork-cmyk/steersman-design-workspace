# Erase the AI-drawn "STEERSMAN BREWERY" wordmark and drop in the real vector logo.
import pathlib, numpy as np
from PIL import Image, ImageFilter
root = pathlib.Path(__file__).resolve().parent.parent
im = Image.open(root/'assets/hod-poster-src.jpg').convert('RGB')
a = np.asarray(im).astype(np.float32)
H, W, _ = a.shape
luma = a @ [0.299, 0.587, 0.114]
boxes = [(330, 45, 790, 165), (228, 62, 345, 108), (735, 62, 850, 108)]  # wordmark + side dashes
m = np.zeros((H, W), bool)
for x0, y0, x1, y1 in boxes:
    m[y0:y1, x0:x1] = luma[y0:y1, x0:x1] > 70
m[48:162, 345:778] = True  # whole wordmark block: old letters left a dark halo
mi = Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(3))
mk = np.asarray(mi).astype(np.float32)[..., None] / 255
# fill = random real background pixels from the logo band (keeps the grain)
ring = np.zeros((H, W), bool); ring[0:175, 320:790] = True
ring &= np.asarray(mi) == 0
ring &= (luma < 110) & (np.abs(a[...,0]-a[...,2]) < 35)  # skip palm/sun, keep speckles
pool = a[ring]
rng = np.random.default_rng(1)
fill = pool[rng.integers(0, len(pool), H*W)].reshape(H, W, 3)
fill = np.asarray(Image.fromarray(fill.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32)
out = a*(1-mk) + fill*mk
im = Image.fromarray(out.clip(0, 255).astype(np.uint8))
im.save(root/'work/poster-clean.png')
logo = Image.open(root/'work/steersman-vert-canvas.png')
lw = 420; lh = round(logo.height*lw/logo.width)
logo = logo.resize((lw, lh), Image.LANCZOS)
im = im.convert('RGBA'); im.alpha_composite(logo, ((W-lw)//2, 50))
im.convert('RGB').save(root/'out/HOD-tap-takeover-poster.jpg', quality=95)
im.convert('RGB').save(root/'work/poster-fixed.png')
print('logo', lw, lh)
