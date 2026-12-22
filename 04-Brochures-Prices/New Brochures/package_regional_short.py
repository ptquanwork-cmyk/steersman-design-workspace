import json
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WORK = ROOT / 'tmp/regional-short-downloads-2026-10-23'
OUT = ROOT / 'output/pdf/STEERSMAN-Regional-Short-2026-10-23'
assert len(json.loads((OUT / 'LIVE_VALIDATION.json').read_text('utf-8'))) == 3
assert len(json.loads((WORK / 'web-qa/live-results.json').read_text('utf-8'))) == 6
qa = OUT / 'QA'
qa.mkdir(exist_ok=True)
for label in ('Saigon', 'Northern'):
    shutil.move(str(OUT / label / 'layout-qa.json'), qa / (label + '-layout.json'))
for report in OUT.glob('*.json'):
    shutil.move(str(report), qa / report.name)
for source, dest in [('results.json', 'BROWSER_VALIDATION.json'), ('live-results.json', 'LIVE_BROWSER_DOWNLOADS.json')]:
    shutil.copy2(WORK / 'web-qa' / source, qa / dest)
central_previews = ROOT / 'output/pdf/STEERSMAN-Central-Short-2026-10-23/previews'
shutil.copytree(central_previews, OUT / 'Central/previews')
shutil.copy2(ROOT / 'output/pdf/STEERSMAN-Central-Short-2026-10-23/QA/layout-qa.json', qa / 'Central-layout.json')
(OUT / 'README.txt').write_text('''STEERSMAN - Regional Short Brochures
Updated: 23 October 2026

Contents
- Saigon/: English and Vietnamese short PDFs using Saigon prices.
- Central/: approved English and Vietnamese short PDFs, preserved unchanged.
- Northern/: English and Vietnamese short PDFs using Northern prices.
- previews/: visual previews within each regional folder.
- QA/: PDF, preservation, desktop/tablet/mobile and live download verification.

Each PDF contains 3 A6 portrait pages (105 x 148 mm), eight original product
images, basic product specifications, tasting notes and regional prices for
bottles/cans, cases of 24 and 20-liter kegs. Prices exclude 10% VAT.
Country of origin: Vietnam. Recommended retail prices are omitted.

Existing web links, now with Vietnamese and English short-PDF download buttons:
Saigon: https://steersman-brochure-sg.vercel.app/#short-brochure
Central: https://brochure-central.vercel.app/#short-brochure
North: https://brochure-northern-prices.vercel.app/#short-brochure

All other existing web content, prices, product images and older PDF files
remain unchanged. The original web PDF/print button is preserved.

For A6 printing, select Actual size / 100%.
''', encoding='utf-8')
archive = OUT.with_suffix('.zip')
with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as z:
    for p in sorted(OUT.rglob('*')):
        if p.is_file():
            z.write(p, p.relative_to(OUT.parent).as_posix())
pdfs = list(OUT.glob('*/*.pdf'))
assert len(pdfs) == 6
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    for p in pdfs:
        assert z.read(p.relative_to(OUT.parent).as_posix()) == p.read_bytes()
print('PACKAGE VERIFIED', len(pdfs), 'PDFs', archive, archive.stat().st_size)
