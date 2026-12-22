import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WORK = ROOT / 'tmp/regional-short-downloads-2026-10-23'
OUT = ROOT / 'output/pdf/STEERSMAN-Regional-Short-2026-10-23'
qa = json.loads((WORK / 'web-qa/results.json').read_text('utf-8'))
assert len(qa) == 18 and all(not row['errors'] for row in qa)
assert len(json.loads((OUT / 'PDF_VALIDATION.json').read_text('utf-8'))) == 6
results = []
for item in json.loads((WORK / 'baseline.json').read_text('utf-8')):
    slug, label = item['slug'], item['label']
    site = ROOT / f'steersman-brochure-{slug}-prices'
    changed = [rel for rel, digest in item['files'].items() if hashlib.sha256((site / rel).read_bytes()).hexdigest() != digest]
    assert sorted(changed) == ['content.json', 'index.html', 'styles.css'], (slug, changed)
    stage = WORK / f'deploy-{slug}'
    assert not stage.exists(), 'Do not overwrite a prepared deployment.'
    files = set(item['files']) | {f'pdf/STEERSMAN_{label}_Short_A6_{lang}.pdf' for lang in ('EN', 'VI')}
    for rel in sorted(files):
        dest = stage / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(site / rel, dest)
    (stage / '.vercel').mkdir()
    shutil.copy2(site / '.vercel/project.json', stage / '.vercel/project.json')
    assert not list(stage.rglob('.env*'))
    results.append({'region': slug, 'url': item['url']+'/', 'stage': str(stage), 'public_files': len(files),
                    'changed_files': changed, 'other_existing_files_unchanged': len(item['files'])-3,
                    'central_short_pdfs_unchanged': slug == 'central'})
(OUT / 'SOURCE_VALIDATION.json').write_text(json.dumps(results, indent=2), encoding='utf-8')
print(json.dumps(results, indent=2))
