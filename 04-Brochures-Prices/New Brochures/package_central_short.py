import hashlib
import json
import shutil
import zipfile
from pathlib import Path
from update_regional_origin_vat import fetch

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'output/pdf/STEERSMAN-Central-Short-2026-10-23'
WORK = ROOT / 'tmp/central-short-2026-10-23'
live = json.loads((OUT / 'LIVE_VALIDATION.json').read_text('utf-8'))
assert len(live) == 3
for item in live:
    site = ROOT / f"steersman-brochure-{item['region']}-prices"
    assert fetch(item['url']) == (site / 'index.html').read_bytes(), item['url']
pdf_live = []
for lang in ('EN', 'VI'):
    name = f'STEERSMAN_Central_Short_A6_{lang}.pdf'
    url = 'https://brochure-central.vercel.app/pdf/' + name
    remote = fetch(url)
    assert remote == (OUT / name).read_bytes(), url
    pdf_live.append({'language': lang, 'url': url, 'bytes': len(remote), 'sha256': hashlib.sha256(remote).hexdigest(), 'status': 200})
    print('PDF LIVE OK', lang, len(remote), flush=True)
live[1]['short_pdf_verification'] = pdf_live
(OUT / 'LIVE_VALIDATION.json').write_text(json.dumps(live, indent=2), encoding='utf-8')

previews = OUT / 'previews'
qa = OUT / 'QA'
previews.mkdir(exist_ok=True)
qa.mkdir(exist_ok=True)
for image in OUT.glob('*.png'):
    shutil.move(str(image), previews / image.name)
for report in OUT.glob('*.json'):
    shutil.move(str(report), qa / report.name)
shutil.copy2(WORK / 'web-qa/results.json', qa / 'BROWSER_VALIDATION.json')
readme = '''STEERSMAN Central - Short Brochure
Updated: 23 October 2026

Contents
- English and Vietnamese PDFs: 3 pages each, A6 portrait (105 x 148 mm).
- Eight products with original images, basic specifications and tasting notes.
- Central prices preserved for each bottle/can, case of 24 and 20-liter keg.
- Recommended retail prices removed. Country of origin: Vietnam.
- Prices exclude 10% VAT.
- previews/: page previews. QA/: layout, source-price, browser and live checks.

PDF downloads
English: https://brochure-central.vercel.app/pdf/STEERSMAN_Central_Short_A6_EN.pdf
Vietnamese: https://brochure-central.vercel.app/pdf/STEERSMAN_Central_Short_A6_VI.pdf

Existing web links (preserved)
Saigon: https://steersman-brochure-sg.vercel.app/
Central: https://brochure-central.vercel.app/
North: https://brochure-northern-prices.vercel.app/

All three bilingual web brochures now show Vietnam as the country of origin,
state that prices exclude 10% VAT, and omit recommended retail prices.
All other original content, assets and prices are preserved.

For A6 printing, select Actual size / 100%.
'''
(OUT / 'README.txt').write_text(readme, encoding='utf-8')
archive = OUT.with_suffix('.zip')
with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as z:
    for p in sorted(OUT.rglob('*')):
        if p.is_file():
            z.write(p, p.relative_to(OUT.parent).as_posix())
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    for p in OUT.glob('*.pdf'):
        assert z.read(OUT.name + '/' + p.name) == p.read_bytes()
print('ARCHIVE VERIFIED', archive, archive.stat().st_size)
