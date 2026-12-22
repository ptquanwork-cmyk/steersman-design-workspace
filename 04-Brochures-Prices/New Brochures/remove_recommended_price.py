"""Remove the 'Recommended selling price / Giá bán lẻ đề xuất' cell from the full A6 PDFs (2026-11-23).
The websites already dropped it; the short PDFs never had it. Only that cell's text and its
vertical divider go; Type3 fonts, links and all other text stay as deployed.
Usage: python remove_recommended_price.py [--install]"""
import re
import shutil
import sys
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'output/pdf/NO-RRP-2026-11-23'
KEYS = ('recommended', 'đề xuất')


def is_rrp(text):
    return any(k in text.lower() for k in KEYS)


def t3(doc):
    # object numbers shift when garbage collection renumbers, so compare without them
    return [re.sub(r'\d+ 0 R', 'R', doc.xref_object(x, compressed=True)) for x in range(1, doc.xref_length())
            if doc.xref_get_key(x, 'Subtype')[1] == '/Type3']


def clean(src, dst):
    doc = fitz.open(src)
    before = [[b[4] for b in p.get_text('blocks') if not is_rrp(b[4])] for p in doc]
    links = [[l.get('uri') for l in p.get_links()] for p in doc]
    fonts = t3(doc)
    hits = 0
    for page in doc:
        for b in page.get_text('blocks'):
            if not is_rrp(b[4]):
                continue
            cell = fitz.Rect(b[:4])
            page.add_redact_annot(cell + (-1, -1, 1, 1))
            # the vertical divider next to the cell in the same row (left of the cell)
            for d in page.get_drawings():
                r = d['rect']
                if r.width < 2 and cell.x0 - 12 < r.x0 < cell.x0 and r.y0 < cell.y1 and r.y1 > cell.y0:
                    page.add_redact_annot(r + (-.6, -.6, .6, .6))
            hits += 1
        page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,
                              graphics=fitz.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED,
                              text=fitz.PDF_REDACT_TEXT_REMOVE)
    doc.save(dst, garbage=3, deflate=True)
    out = fitz.open(dst)
    assert hits == 8, (src.name, hits)
    assert not any(is_rrp(p.get_text()) for p in out)
    assert [[b[4] for b in p.get_text('blocks')] for p in out] == before, 'other text changed'
    assert [[l.get('uri') for l in p.get_links()] for p in out] == links
    assert t3(out) == fonts and all('/Resources' not in f for f in fonts), 'Type3 fonts changed'
    print(f'{dst.name}: removed {hits} cells, {src.stat().st_size // 1024} -> {dst.stat().st_size // 1024} KB')


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    for slug in ('saigon', 'central', 'northern'):
        site = ROOT / f'steersman-brochure-{slug}-prices/pdf'
        for name in (f'STEERSMAN_{slug}_A6.pdf', f'STEERSMAN_{slug}_A6_VI.pdf'):
            clean(site / name, OUT / name)
            if '--install' in sys.argv:
                shutil.copy2(OUT / name, site / name)
                print('installed', name)
