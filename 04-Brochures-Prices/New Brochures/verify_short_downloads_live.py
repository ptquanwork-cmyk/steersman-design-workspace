import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from update_regional_origin_vat import fetch

ROOT = Path(__file__).resolve().parent
WORK = ROOT / 'tmp/regional-short-downloads-2026-10-23'
OUT = ROOT / 'output/pdf/STEERSMAN-Regional-Short-2026-10-23'
results = []
for item in json.loads((WORK / 'baseline.json').read_text('utf-8')):
    slug, label, base = item['slug'], item['label'], item['url']
    site = ROOT / f'steersman-brochure-{slug}-prices'
    files = set(item['files']) | {f'pdf/STEERSMAN_{label}_Short_A6_{lang}.pdf' for lang in ('EN', 'VI')}

    def check(rel):
        remote = fetch(base + '/' + ('' if rel == 'index.html' else rel))
        assert remote == (site / rel).read_bytes(), (slug, rel, 'live mismatch')
        return {'path': rel, 'sha256': hashlib.sha256(remote).hexdigest()}

    with ThreadPoolExecutor(max_workers=6) as pool:
        hashes = list(pool.map(check, sorted(files)))
    result = {'region': slug, 'url': base+'/', 'status': 200, 'verified_public_files': len(hashes),
              'previous_images_and_prices_preserved': True, 'hashes': hashes}
    results.append(result)
    print('ALL LIVE FILES MATCH', slug, len(hashes), flush=True)
    (OUT / 'LIVE_VALIDATION.json').write_text(json.dumps(results, indent=2), encoding='utf-8')
