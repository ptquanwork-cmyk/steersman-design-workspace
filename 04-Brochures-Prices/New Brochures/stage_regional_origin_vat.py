import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WORK = ROOT / 'tmp/central-short-2026-10-23'
OUT = ROOT / 'output/pdf/STEERSMAN-Central-Short-2026-10-23'
manifest = json.loads((WORK / 'before-manifest.json').read_text('utf-8'))
assert all(not row['problems'] for row in json.loads((OUT / 'layout-qa.json').read_text('utf-8')))
assert len(json.loads((WORK / 'web-qa/results.json').read_text('utf-8'))) == 12
results = []
for item in manifest:
    slug = item['slug']
    site = ROOT / f'steersman-brochure-{slug}-prices'
    changes = []
    for rel, old_hash in item['files'].items():
        if hashlib.sha256((site / rel).read_bytes()).hexdigest() != old_hash:
            changes.append(rel)
    assert sorted(changes) == ['content.json', 'index.html', 'styles.css'], (slug, changes)
    stage = WORK / f'deploy-{slug}'
    assert not stage.exists(), 'Do not overwrite a prepared deployment.'
    for rel in item['files']:
        dest = stage / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(site / rel, dest)
    if slug == 'central':
        for lang in ('EN', 'VI'):
            name = f'STEERSMAN_Central_Short_A6_{lang}.pdf'
            shutil.copy2(OUT / name, stage / 'pdf' / name)
            shutil.copy2(OUT / name, site / 'pdf' / name)
    (stage / '.vercel').mkdir()
    shutil.copy2(site / '.vercel/project.json', stage / '.vercel/project.json')
    assert not list(stage.rglob('.env*'))
    results.append({'region': slug, 'url': item['url'], 'stage': str(stage),
                    'changed_files': changes, 'unchanged_files': len(item['files']) - len(changes)})
(OUT / 'SOURCE_VALIDATION.json').write_text(json.dumps(results, indent=2), encoding='utf-8')
print(json.dumps(results, indent=2))
