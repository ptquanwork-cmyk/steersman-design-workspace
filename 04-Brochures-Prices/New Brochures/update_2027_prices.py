"""Put the 2027 prices on the 3 regional brochure sites and their 4 PDFs each (2026-12-08).
Prices come from Price List 2027/build.py (PRICES; box of 24 = 24 x unit, same as before).
Also Peach 5.0% / Tropical Punch 6.5% ABV (newest cans). Dark Horse ABV stays until the client confirms it.
Originals are snapshotted once to tmp/before-2027/<slug>/ and every run starts again from that snapshot.
PDFs are edited in place: only the changed text is redacted (no fill, no line art or images touched) and
re-set in the same font (Bricolage 700 instance / Commissioner SemiBold), size, colour and baseline.
Usage: py -3.12 update_2027_prices.py"""
import importlib.util
import io
import json
import re
import shutil
import zipfile
from pathlib import Path

import fitz
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent
WS = ROOT.parent
spec = importlib.util.spec_from_file_location('pl2027', WS / 'Price List 2027/build.py')
pl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pl)
NAMES = [r[0] for r in pl.BEER + pl.SODA]  # client row order of PRICES
PRICES = {k[0].lower(): v for k, v in pl.PRICES.items()}
ABV_FIX = {'Peach': '5.0', 'Tropical Punch': '6.5'}
SNAP = ROOT / 'tmp/before-2027'


def bricolage(opsz):
    z = zipfile.ZipFile(WS / '../01-Elements/Package to understand Steerman/New Logo and Font/Typeface/Bricolage.zip')
    f = TTFont(io.BytesIO(z.read('Bricolage/variable/BricolageGrotesque[opsz,wdth,wght].ttf')))
    b = io.BytesIO()
    instantiateVariableFont(f, {'wght': 700, 'opsz': opsz, 'wdth': 100}).save(b)
    return b.getvalue()


# opsz fitted to the measured widths of the existing Type3 price text
FONTS = {'full': bricolage(24), 'short': bricolage(16),
         'body': (WS / '../02-Posters/Dis poster/output/assets/fonts/Commissioner-SemiBold.ttf').read_bytes()}


def m(v):
    return f'{v:,}'


def txt(spans):
    return ''.join(c['c'] for s in spans for c in s['chars']).strip()


def lines(page):
    return [(txt(l['spans']), l['spans']) for b in page.get_text('rawdict')['blocks'] for l in b.get('lines', [])]


def edit_page(page, swaps):
    """swaps: [(spans, new_text, font_key)] -> redact the old text, set the new one on the same baseline."""
    todo = []
    for spans, new, key in swaps:
        c = spans[0]['color']
        rgb = (c >> 16 & 255, c >> 8 & 255, c & 255)
        if key == 'tracked':  # letter-spaced line: swap only the changed glyphs, keep the rest as is
            chars = [ch for s in spans for ch in s['chars']][:len(new)]
            diff = [(ch, n) for ch, n in zip(chars, new) if ch['c'] != n]
            assert len(chars) == len(new) and 0 < len(diff) <= 2, (new, diff)
            for ch, n in diff:
                b = fitz.Rect(ch['bbox'])
                page.add_redact_annot(fitz.Rect(b.x0 + .3, b.y0 + .8, b.x1 - .3, b.y1 - .8), fill=False)
                todo.append((ch['origin'], n, spans[0]['size'], rgb, 'body'))
            continue
        r = fitz.Rect(spans[0]['bbox'])
        for s in spans[1:]:
            r |= s['bbox']
        page.add_redact_annot(fitz.Rect(r.x0, r.y0 + .8, r.x1, r.y1 - .8), fill=False)
        todo.append((spans[0]['origin'], new, spans[0]['size'], rgb, key))
    doc = page.parent
    saved = [doc.xref_object(l['xref'], compressed=True) for l in page.get_links()]
    page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_NONE,
                          text=fitz.PDF_REDACT_TEXT_REMOVE)
    # redaction drops link annots it overlaps (the overview tiles); put the exact objects back
    have = [doc.xref_object(l['xref'], compressed=True) for l in page.get_links()]
    for src in saved:
        if src in have:
            have.remove(src)
            continue
        x = doc.get_new_xref()
        doc.update_object(x, src)
        kind, val = doc.xref_get_key(page.xref, 'Annots')
        assert kind in ('array', 'null'), kind
        doc.xref_set_key(page.xref, 'Annots', (val[:-1] if kind == 'array' else '[') + f' {x} 0 R]')
    for origin, new, size, rgb, key in todo:
        page.insert_font(fontname=f'S27{key}', fontbuffer=FONTS[key])
        page.insert_text(origin, new, fontsize=size, fontname=f'S27{key}', color=[v / 255 for v in rgb])


def one(page, text):
    hits = [s for t, s in lines(page) if t == text]
    assert len(hits) == 1, (page.number, text, len(hits))
    return hits[0]


def t3(doc):
    return [re.sub(r'\d+ 0 R', 'R', doc.xref_object(x, compressed=True)) for x in range(1, doc.xref_length())
            if doc.xref_get_key(x, 'Subtype')[1] == '/Type3']


def edit_pdf(src, dst, plan):
    """plan: {page_no: [(old_line_text, new_line_text, font_key)]}; short-PDF price cells are passed as spans."""
    doc = fitz.open(src)
    before = {i: sorted(t for t, _ in lines(p)) for i, p in enumerate(doc)}
    link_ids = lambda d: [sorted(str((l['kind'], l.get('uri'), l.get('nameddest'), l.get('page'), fitz.Rect(l['from']).round()))
                                 for l in p.get_links()) for p in d]
    links = link_ids(doc)
    fonts = t3(doc)
    for no, items in plan.items():
        page = doc[no]
        edit_page(page, [(old if isinstance(old, list) else one(page, old), new, key) for old, new, key in items])
    doc.save(dst, garbage=3, deflate=True)
    out = fitz.open(dst)
    for i, p in enumerate(out):
        want = list(before[i])
        for old, new, key in plan.get(i, []):
            old = txt(old) if isinstance(old, list) else old
            want.remove(old)
            if key == 'tracked':  # extraction splits it: line with gaps + the new glyphs on their own
                want.append(''.join(' ' if a != b else a for a, b in zip(old, new)))
                want += [b for a, b in zip(old, new) if a != b]
            else:
                want.append(new)
        assert sorted(t for t, _ in lines(p)) == sorted(want), (dst.name, i)
    assert link_ids(out) == links, 'links changed'
    assert t3(out) == fonts, 'Type3 fonts changed'
    print(f'  {dst.name}: {sum(map(len, plan.values()))} edits, {src.stat().st_size // 1024} -> {dst.stat().st_size // 1024} KB')


def full_plan(doc_path, olds, news, unit_words):
    doc = fitz.open(doc_path)
    plan = {1: []}
    for i, (o, n) in enumerate(zip(olds, news)):
        items = [(f'{m(o["u"])} VND', f'{m(n["u"])} VND', 'full'), (f'{m(o["c"])} VND', f'{m(n["c"])} VND', 'full'),
                 (f'{m(o["k"])} VND', f'{m(n["k"])} VND', 'full'),
                 (f'({m(o["u"])} VND / {unit_words[i]})', f'({m(n["u"])} VND / {unit_words[i]})', 'body')]
        if o['abv'] != n['abv']:
            items.append((f'{o["abv"]}%', f'{n["abv"]}%', 'full'))
            plan[1].append((f'{o["abv"]}% ABV · 330 ML', f'{n["abv"]}% ABV · 330 ML', 'tracked'))
        plan[i + 2] = items
    assert len(doc) == 10
    return plan


def short_plan(doc_path, olds, news):
    doc = fitz.open(doc_path)
    plan = {1: [], 2: []}
    for no in (1, 2):
        page = doc[no]
        cells = sorted((s for t, s in lines(page) if re.fullmatch(r'[\d,]+', t) and 'Type3' in s[0]['font']),
                       key=lambda s: (round(s[0]['origin'][1]), s[0]['origin'][0]))
        assert len(cells) == 12, (doc_path.name, no, len(cells))
        for k in range(4):
            i = (no - 1) * 4 + k
            o, n = olds[i], news[i]
            row = cells[k * 3:k * 3 + 3]
            assert [txt(s) for s in row] == [m(o['u']), m(o['c']), m(o['k'])], (doc_path.name, i)
            plan[no] += [(s, m(v), 'short') for s, v in zip(row, (n['u'], n['c'], n['k']))]
            if o['abv'] != n['abv']:
                spec_line = [t for t, _ in lines(page) if f': {o["abv"]}% /' in t]
                assert len(spec_line) == 1, (doc_path.name, i, spec_line)
                plan[no].append((spec_line[0], spec_line[0].replace(f'{o["abv"]}%', f'{n["abv"]}%'), 'body'))
    return plan


def main():
    for slug in PRICES:
        site = ROOT / f'steersman-brochure-{slug}-prices'
        snap = SNAP / slug
        files = ['content.json', 'index.html'] + [f'pdf/{p.name}' for p in (site / 'pdf').glob('*.pdf')]
        if not snap.exists():
            for f in files:
                (snap / f).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(site / f, snap / f)
        data = json.loads((snap / 'content.json').read_text('utf-8'))
        html = (snap / 'index.html').read_text('utf-8')
        num = lambda s: int(s.split()[0].replace(',', ''))
        olds, news = [], []
        for i, p in enumerate(data['products']):
            u, k = PRICES[slug][NAMES.index(p['name'])]
            o = {'u': num(p['bottleCanPrice']), 'c': num(p['boxOf24Price']), 'k': num(p['kegPrice']), 'abv': p['abv']}
            assert o['c'] == 24 * o['u'], (slug, p['name'])
            n = {'u': u, 'c': 24 * u, 'k': k, 'abv': ABV_FIX.get(p['name'], p['abv'])}
            olds.append(o)
            news.append(n)
            p['bottleCanPrice'], p['boxOf24Price'], p['kegPrice'] = f'{m(u)} VND', f'{m(24 * u)} VND', f'{m(k)} VND'
            for lang in ('en', 'vi'):
                p['unitPrice'][lang] = re.sub(r'^[\d,]+', m(u), p['unitPrice'][lang])
            for field in ('bottleCanPrice', 'boxOf24Price', 'kegPrice'):
                html, c = re.subn(rf'(data-i18n="products\.{i}\.{field}">)[^<]*<', rf'\g<1>{p[field]}<', html)
                assert c == 1, (slug, i, field)
            html, c = re.subn(rf'(data-i18n="products\.{i}\.unitPrice">)[\d,]+', rf'\g<1>{m(u)}', html)
            assert c == 1, (slug, i, 'unitPrice')
            if n['abv'] != o['abv']:
                p['abv'] = n['abv']
                a = re.escape(o['abv'])
                html, c1 = re.subn(rf'(href="#{p["slug"]}".*?<span class="lineup-spec">){a}%', rf'\g<1>{n["abv"]}%', html, 1, re.S)
                html, c2 = re.subn(rf'(data-i18n="products\.{i}\.description".*?<dd>){a}%', rf'\g<1>{n["abv"]}%', html, 1, re.S)
                assert c1 == c2 == 1, (slug, p['name'], 'abv')
        (site / 'content.json').write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', 'utf-8')
        (site / 'index.html').write_text(html, 'utf-8')
        print(slug, 'content.json + index.html updated')

        words = {'en': [p['salesUnitLabel']['en'].lower() for p in data['products']],
                 'vi': [p['salesUnitLabel']['vi'].lower() for p in data['products']]}
        cap = slug.capitalize()
        for name, lang in ((f'STEERSMAN_{slug}_A6.pdf', 'en'), (f'STEERSMAN_{slug}_A6_VI.pdf', 'vi')):
            src = snap / 'pdf' / name
            edit_pdf(src, site / 'pdf' / name, full_plan(src, olds, news, words[lang]))
        for name in (f'STEERSMAN_{cap}_Short_A6_EN.pdf', f'STEERSMAN_{cap}_Short_A6_VI.pdf'):
            src = snap / 'pdf' / name
            edit_pdf(src, site / 'pdf' / name, short_plan(src, olds, news))


if __name__ == '__main__':
    main()
