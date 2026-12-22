"""Sharp, light brochure PDFs (2026-11-18).

Short A6: rebuilt from the raw Chrome exports. The old rewrite_images() pass shrank the product
photos on pages 2-3 to 64x96 px because one image is shared across pages; here each photo is
resized once (1024x1536 -> 512x768, ~900 ppi at 14 mm wide).
Full A6: same pixels, PNG/Flate photos re-encoded as JPEG so the 16 MB files load fast in Edge/Chrome.
Only image streams change: text, links and Type3 fonts are asserted identical to the deployed files.
"""
import io
import shutil
import sys
import zlib
from pathlib import Path
import fitz
from PIL import Image

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'output/pdf/SHARP-2026-11-18'
QUALITY = 90
SHORT_SIZE = (512, 768)


def recode(doc, xref, size=None):
    """Replace image xref (with its /SMask) by a JPEG + Flate mask, optionally resized."""
    smask = doc.xref_get_key(xref, 'SMask')[1].split()[0]
    pix = fitz.Pixmap(doc, xref)
    mode = {1: 'L', 3: 'RGB', 4: 'CMYK'}[pix.n - pix.alpha]
    img = Image.frombytes(mode, (pix.width, pix.height), pix.samples)
    mask = None
    if smask.isdigit():
        m = fitz.Pixmap(doc, int(smask))
        mask = Image.frombytes('L', (m.width, m.height), m.samples)
    if size:
        img = img.resize(size, Image.LANCZOS)
        mask = mask.resize(size, Image.LANCZOS) if mask else None
    buf = io.BytesIO()
    img.save(buf, 'JPEG', quality=QUALITY, subsampling=0, optimize=True)
    doc.update_stream(xref, buf.getvalue(), compress=False)
    doc.xref_set_key(xref, 'Filter', '/DCTDecode')
    doc.xref_set_key(xref, 'DecodeParms', 'null')
    doc.xref_set_key(xref, 'Width', str(img.width))
    doc.xref_set_key(xref, 'Height', str(img.height))
    doc.xref_set_key(xref, 'BitsPerComponent', '8')
    if mask:
        x = int(smask)
        doc.update_stream(x, zlib.compress(mask.tobytes(), 9), compress=False)
        doc.xref_set_key(x, 'Filter', '/FlateDecode')
        doc.xref_set_key(x, 'DecodeParms', 'null')
        doc.xref_set_key(x, 'Width', str(mask.width))
        doc.xref_set_key(x, 'Height', str(mask.height))
        doc.xref_set_key(x, 'ColorSpace', '/DeviceGray')
        doc.xref_set_key(x, 'BitsPerComponent', '8')


def photos(doc, min_side):
    xs = {im[0] for p in doc for im in p.get_images(full=True) if max(im[2], im[3]) >= min_side and im[1]}
    return sorted(xs)


def fingerprint(doc):
    t3 = [doc.xref_object(x, compressed=True) for x in range(1, doc.xref_length())
          if doc.xref_get_key(x, 'Subtype')[1] == '/Type3']
    return ([p.get_text() for p in doc], [[l.get('uri') for l in p.get_links()] for p in doc],
            [(round(p.rect.width, 2), round(p.rect.height, 2)) for p in doc], t3)


def build(src, deployed, dst, size, min_side):
    doc = fitz.open(src)
    ref = fitz.open(deployed)
    assert fingerprint(doc)[:3] == fingerprint(ref)[:3], f'{src.name}: text/links/pages differ from deployed'
    xs = photos(doc, min_side)
    assert xs, src
    for x in xs:
        recode(doc, x, size)
    doc.save(dst, garbage=3, deflate=True)
    out = fitz.open(dst)
    assert fingerprint(out)[:3] == fingerprint(ref)[:3]
    assert all('/Resources' not in o for o in fingerprint(out)[3]), 'Type3 fonts must not carry /Resources'
    assert len(fingerprint(out)[3]) == len(fingerprint(ref)[3])
    sizes = sorted({(i['width'], i['height']) for p in out for i in p.get_image_info() if i['width'] > 200})
    print(f'{dst.name}: {src.stat().st_size // 1024} KB src, {ref.__len__()} pages, {len(xs)} photos -> '
          f'{dst.stat().st_size // 1024} KB, photo sizes {sizes}', flush=True)


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    for slug, label in (('saigon', 'Saigon'), ('central', 'Central'), ('northern', 'Northern')):
        site = ROOT / f'steersman-brochure-{slug}-prices/pdf'
        for lang in ('EN', 'VI'):
            name = f'STEERSMAN_{label}_Short_A6_{lang}.pdf'
            raw = (ROOT / f'tmp/central-short-2026-10-23/uncompressed-{name}' if slug == 'central'
                   else ROOT / f'tmp/regional-short-downloads-2026-10-23/{slug}/raw-{name}')
            build(raw, site / name, OUT / name, SHORT_SIZE, 1000)
        for name in (f'STEERSMAN_{slug}_A6.pdf', f'STEERSMAN_{slug}_A6_VI.pdf'):
            build(site / name, site / name, OUT / name, None, 500)
    if '--install' in sys.argv:
        for f in OUT.glob('*.pdf'):
            slug = 'saigon' if 'aigon' in f.name else 'central' if 'entral' in f.name else 'northern'
            shutil.copy2(f, ROOT / f'steersman-brochure-{slug}-prices/pdf' / f.name)
            print('installed', f.name)
