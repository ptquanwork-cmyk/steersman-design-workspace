"""Preserve regional prices/assets and replace retail recommendations with origin."""
import hashlib
import json
import re
import shutil
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
WORK = ROOT / 'tmp/central-short-2026-10-23'
SITES = {
    'saigon': 'https://steersman-brochure-sg.vercel.app',
    'central': 'https://brochure-central.vercel.app',
    'northern': 'https://brochure-northern-prices.vercel.app',
}


def fetch(url):
    for attempt in range(3):
        try:
            with urlopen(url, timeout=45) as response:
                assert response.status == 200
                return response.read()
        except Exception:
            if attempt == 2:
                raise
            time.sleep(1)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    manifest = []
    # Snapshot only public brochure files; credentials and editor state stay outside.
    for slug, url in SITES.items():
        site = ROOT / f'steersman-brochure-{slug}-prices'
        backup = WORK / 'before' / slug
        assert not backup.exists(), 'A snapshot already exists; do not overwrite it.'
        files = [site / name for name in ('index.html', 'content.json', 'app.js', 'styles.css')]
        files += [p for directory in ('assets', 'pdf') for p in (site / directory).rglob('*')
                  if p.is_file() and not p.relative_to(site).as_posix().startswith(('assets/sources/', 'assets/products/masters/'))]

        def check(p):
            rel = p.relative_to(site).as_posix()
            expected = p.read_bytes()
            try:
                live = fetch(url + '/' + rel)
            except Exception as error:
                raise RuntimeError(f'{slug}: {rel}: {error}') from error
            assert digest(live) == digest(expected), (slug, rel, 'live source drift')
            return rel, digest(expected)

        with ThreadPoolExecutor(max_workers=6) as pool:
            hashes = dict(pool.map(check, files))
        for p in files:
            target = backup / p.relative_to(site)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, target)
        manifest.append({'slug': slug, 'url': url, 'files': hashes})
        print('SOURCE VERIFIED', slug, len(hashes), flush=True)
    (WORK / 'before-manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')

    for slug in SITES:
        site = ROOT / f'steersman-brochure-{slug}-prices'
        html = (site / 'index.html').read_text('utf-8')
        data = json.loads((site / 'content.json').read_text('utf-8'))
        old = json.loads(json.dumps(data))
        pattern = r'<div><dt data-i18n="products\.(\d)\.recommendedUnitLabel">[^<]+</dt><dd data-i18n="products\.\1\.recommendedBottleCanPrice">[^<]+</dd></div>'
        origin = '<div><dt data-i18n="ui.productLabels.origin">Country of origin</dt><dd data-i18n="meta.origin">Vietnam</dd></div>'
        html, count = re.subn(pattern, origin, html)
        assert count == 8, (slug, count)
        pattern = r'(<dl class="product-specs product-prices">.*?</dl>)'
        note = '\n          <p class="pricing-note" data-i18n="ui.priceNote">Prices exclude 10% VAT.</p>'
        html, count = re.subn(pattern, lambda m: m[1] + note, html, flags=re.S)
        assert count == 8
        data['meta']['origin'] = {'en': 'Vietnam', 'vi': 'Việt Nam'}
        data['ui']['productLabels']['origin'] = {'en': 'Country of origin', 'vi': 'Xuất xứ'}
        data['ui']['priceNote'] = {'en': 'Prices exclude 10% VAT.', 'vi': 'Giá chưa bao gồm VAT 10%.'}
        for p in data['products']:
            del p['recommendedUnitLabel']
            del p['recommendedBottleCanPrice']
        # All original business data must remain identical except the removed retail fields.
        expected = json.loads(json.dumps(old))
        for p in expected['products']:
            del p['recommendedUnitLabel']
            del p['recommendedBottleCanPrice']
        restored = json.loads(json.dumps(data))
        del restored['meta']['origin']
        del restored['ui']['productLabels']['origin']
        del restored['ui']['priceNote']
        assert expected == restored
        assert 'recommended' not in html.lower()
        (site / 'index.html').write_text(html, encoding='utf-8', newline='\n')
        (site / 'content.json').write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        with (site / 'styles.css').open('a', encoding='utf-8', newline='\n') as out:
            out.write('\n.pricing-note { margin: 8px 0 0; font-size: .75rem; line-height: 1.4; }\n')
        print('UPDATED', slug, flush=True)


if __name__ == '__main__':
    main()
