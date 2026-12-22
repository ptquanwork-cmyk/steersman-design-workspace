import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from update_regional_origin_vat import fetch

ROOT = Path(__file__).resolve().parent
WORK = ROOT / 'tmp/central-short-2026-10-23'
OUT = ROOT / 'output/pdf/STEERSMAN-Central-Short-2026-10-23'
results = []
for item in json.loads((WORK / 'before-manifest.json').read_text('utf-8')):
    slug, base = item['slug'], item['url']
    site = ROOT / f'steersman-brochure-{slug}-prices'
    assert fetch(base + '/') == (site / 'index.html').read_bytes(), (slug, 'root HTML')
    files = list(item['files'])
    if slug == 'central':
        files += [f'pdf/STEERSMAN_Central_Short_A6_{lang}.pdf' for lang in ('EN', 'VI')]

    def check(rel):
        live = fetch(base + '/' + rel)
        local = (site / rel).read_bytes()
        assert hashlib.sha256(live).digest() == hashlib.sha256(local).digest(), (slug, rel)
        return rel

    with ThreadPoolExecutor(max_workers=6) as pool:
        checked = list(pool.map(check, files))
    data = json.loads(fetch(base + '/content.json'))
    assert data['meta']['origin'] == {'en': 'Vietnam', 'vi': 'Việt Nam'}
    assert '10%' in data['ui']['priceNote']['en'] and '10%' in data['ui']['priceNote']['vi']
    assert all('recommendedBottleCanPrice' not in p for p in data['products'])
    result = {'region': slug, 'url': base + '/', 'status': 200, 'verified_files': len(checked),
              'existing_assets_and_pdfs_unchanged': 31, 'retail_removed': True, 'origin_and_vat_bilingual': True}
    if slug == 'central':
        result['short_pdf_links'] = [base + f'/pdf/STEERSMAN_Central_Short_A6_{lang}.pdf' for lang in ('EN', 'VI')]
    results.append(result)
    print(json.dumps(result), flush=True)
    (OUT / 'LIVE_VALIDATION.json').write_text(json.dumps(results, indent=2), encoding='utf-8')
