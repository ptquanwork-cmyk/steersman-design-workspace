"""Same can swap as swap_new_cans.py, inside the 12 downloadable brochure PDFs (2026-12-15).
Only the hard-soda image streams change (JPEG + Flate mask, same pixel size), so text, links and Type3 fonts stay
identical (asserted, like sharpen_pdfs.py). Each PDF image is a Chrome raster of the old web PNG: scale + offset
(found from the opaque can box), plus on the full A6 a CSS drop-shadow (fitted, then checked by rebuilding the old image).
Run after update_2027_prices.py if that is ever rerun: it starts from tmp/before-2027 and would bring the old cans back.
Usage: py -3.12 swap_new_cans_pdf.py   (reads tmp/before-cans/pdf/<slug>/ snapshot, writes the site pdf/ folders)"""
import io
import shutil
import zlib
from pathlib import Path

import fitz
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parent
SNAP = ROOT / "tmp/before-cans"
CANS = ["mango", "pink-guava", "peach", "tropical-punch"]
OLD = {k: Image.open(SNAP / f"hard-soda-{k}.png").convert("RGBA") for k in CANS}
NEW = {k: Image.open(ROOT / f"steersman-brochure-saigon-prices/assets/products/web/hard-soda-{k}.png").convert("RGBA") for k in CANS}
SHADOW_RGB = np.array([5, 28, 44], float)  # styles.css drop-shadow colour
SHADOWS = [(20, 8, .16), (28, 12, .22)]  # CSS (dy px, sigma = blur/2, opacity): lineup card, product stage


def opaque_box(a):
    ys, xs = np.nonzero(a > 250)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def place(png, s, ox, oy, size):
    im = png.resize((round(png.width * s), round(png.height * s)), Image.LANCZOS)
    c = Image.new("RGBA", size, (0, 0, 0, 0))
    c.paste(im, (round(ox), round(oy)))
    return np.asarray(c, float) / 255


def shade(a, dy, sigma, op):
    return op * ndimage.gaussian_filter(ndimage.shift(a, (dy, 0), order=1), sigma)


def compose(can, shadow):
    a = can[..., 3]
    out_a = a + (1 - a) * shadow
    rgb = (can[..., :3] * a[..., None] + SHADOW_RGB / 255 * ((1 - a) * shadow)[..., None]) / np.maximum(out_a, 1e-6)[..., None]
    return rgb, out_a


def fit(rgba):
    """-> (can, scale, ox, oy) of the old PNG that this image shows, or None (beer, logo, photo)."""
    a = rgba[..., 3] * 255
    if (a > 250).sum() < 500:
        return None
    X0, Y0, X1, Y1 = opaque_box(a)
    best = None
    for k in CANS:
        x0, y0, x1, y1 = opaque_box(np.asarray(OLD[k])[..., 3])
        s = (Y1 - Y0) / (y1 - y0)
        if abs((X1 - X0) / (x1 - x0) - s) > .04 * s:
            continue
        ox, oy = X0 - s * x0, Y0 - s * y0
        p = place(OLD[k], s, ox, oy, (rgba.shape[1], rgba.shape[0]))
        m = (a > 250) & (p[..., 3] > .98)
        err = np.abs(rgba[..., :3][m] - p[..., :3][m]).mean() * 255
        if best is None or err < best[0]:
            best = (err, k, s, ox, oy)
    return best[1:] if best and best[0] < 18 else None


def fit_shadow(rgba, can):
    """Best CSS drop-shadow for this raster (k = image px per CSS px); 0 opacity when there is none.
    ponytail: fitted on a ~300 px wide copy (big rasters take minutes otherwise), cached per can + raster size."""
    key = (rgba.shape, round(float(can[..., 3].sum())))
    if key not in FITS:
        r = max(1, rgba.shape[1] // 300)
        h, w = rgba.shape[0] // r * r, rgba.shape[1] // r * r
        a = can[:h, :w, 3].reshape(h // r, r, w // r, r).mean((1, 3))
        t = rgba[:h, :w, 3].reshape(h // r, r, w // r, r).mean((1, 3))
        out = a < .02
        best = (np.abs(t[out]).mean(), (0, 1, 0))
        for dy, sg, op in SHADOWS:
            for k in np.linspace(.4, 5, 93):
                e = np.abs(shade(a, dy * k / r, sg * k / r, op)[out] - t[out]).mean()
                if e < best[0]:
                    best = (e, (dy * k, sg * k, op))
        FITS[key] = best[1]
    return FITS[key]


FITS = {}


def write(doc, xref, rgb, alpha):
    buf = io.BytesIO()
    Image.fromarray(np.clip(rgb * 255 + .5, 0, 255).astype(np.uint8)).save(buf, "JPEG", quality=92, subsampling=0, optimize=True)
    doc.update_stream(xref, buf.getvalue(), compress=False)
    for key, v in (("Filter", "/DCTDecode"), ("DecodeParms", "null"), ("ColorSpace", "/DeviceRGB"), ("BitsPerComponent", "8")):
        doc.xref_set_key(xref, key, v)
    sm = int(doc.xref_get_key(xref, "SMask")[1].split()[0])
    doc.update_stream(sm, zlib.compress(np.clip(alpha * 255 + .5, 0, 255).astype(np.uint8).tobytes(), 9), compress=False)
    for key, v in (("Filter", "/FlateDecode"), ("DecodeParms", "null"), ("ColorSpace", "/DeviceGray"), ("BitsPerComponent", "8")):
        doc.xref_set_key(sm, key, v)


def fingerprint(doc):
    t3 = [doc.xref_object(x, compressed=True) for x in range(1, doc.xref_length()) if doc.xref_get_key(x, "Subtype")[1] == "/Type3"]
    return [p.get_text() for p in doc], [[l.get("uri") for l in p.get_links()] for p in doc], [tuple(p.rect) for p in doc], t3


def swap(src, dst):
    doc = fitz.open(src)
    before = fingerprint(doc)
    done = []
    for x, smask in sorted({im[0]: im[1] for p in doc for im in p.get_images(full=True) if im[1]}.items()):
        pix, m = fitz.Pixmap(doc, x), fitz.Pixmap(doc, smask)
        if pix.n - pix.alpha != 3 or (m.width, m.height) != (pix.width, pix.height):
            continue
        rgba = np.dstack([np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, 3),
                          np.frombuffer(m.samples, np.uint8).reshape(m.height, m.width)]).astype(float) / 255
        f = fit(rgba)
        if not f:
            continue
        k, s, ox, oy = f
        size = (pix.width, pix.height)
        sh = fit_shadow(rgba, place(OLD[k], s, ox, oy, size))
        old_rgb, old_a = compose(place(OLD[k], s, ox, oy, size), shade(place(OLD[k], s, ox, oy, size)[..., 3], *sh))
        rebuild = np.abs(old_a - rgba[..., 3]).mean() * 255
        assert rebuild < 2.5, (src.name, x, k, rebuild)  # old image rebuilt from old PNG = mapping + shadow are right
        new = place(NEW[k], s, ox, oy, size)
        write(doc, x, *compose(new, shade(new[..., 3], *sh)))
        done.append(f"{k}:{x}:{size[0]}x{size[1]}:shadow{tuple(round(v, 2) for v in sh)}:rebuild{rebuild:.2f}")
    doc.save(dst, garbage=3, deflate=True)
    after = fingerprint(fitz.open(dst))
    assert after[:3] == before[:3] and after[3] == before[3], f"{src.name}: text/links/pages/Type3 changed"
    assert {d.split(":")[0] for d in done} == set(CANS), (src.name, done)
    print(dst.name, len(done), "images", *done, sep="\n  ")


if __name__ == "__main__":
    for slug in ("saigon", "central", "northern"):
        site = ROOT / f"steersman-brochure-{slug}-prices/pdf"
        snap = SNAP / "pdf" / slug
        snap.mkdir(parents=True, exist_ok=True)
        for f in sorted(site.glob("*.pdf")):
            if not (snap / f.name).exists():
                shutil.copy2(f, snap / f.name)
            tmp = ROOT / "tmp/before-cans/out.pdf"
            swap(snap / f.name, tmp)
            shutil.move(tmp, f)
