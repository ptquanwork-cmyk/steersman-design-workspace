"""Verify current public sources, then add only the short-PDF download strip."""
import hashlib
import json
import shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from update_regional_origin_vat import fetch

ROOT = Path(__file__).resolve().parent
WORK = ROOT / 'tmp/regional-short-downloads-2026-10-23'
SITES = {
    'saigon': ('Saigon', 'https://steersman-brochure-sg.vercel.app'),
    'central': ('Central', 'https://brochure-central.vercel.app'),
    'northern': ('Northern', 'https://brochure-northern-prices.vercel.app'),
}
CSS = '''
.short-brochure-downloads {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  padding: 24px clamp(22px, 5vw, 88px);
  border-bottom: 1px solid rgba(5, 28, 44, .18);
  background: var(--paper);
  color: var(--anchor);
}
.short-brochure-downloads h2 { margin: 0; font: 700 1.35rem/1.2 var(--display); }
.short-brochure-downloads p { margin: 6px 0 0; font-size: .78rem; }
.short-brochure-actions { display: flex; flex-wrap: wrap; gap: 10px; }
.short-brochure-actions a {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 44px;
  padding: 11px 20px;
  border: 1px solid var(--anchor);
  background: var(--beacon);
  color: var(--anchor);
  font-size: .85rem;
  font-weight: 600;
  text-decoration: none;
}
.short-brochure-actions a:hover { background: var(--anchor); color: var(--paper); }
.short-brochure-actions a:active { transform: translateY(1px); }
@media (max-width: 600px) {
  .short-brochure-downloads { display: block; }
  .short-brochure-actions { margin-top: 16px; }
  .short-brochure-actions a { flex: 1; }
}
@media print { .short-brochure-downloads { display: none !important; } }
'''


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    assert not (WORK / 'baseline.json').exists(), 'Do not overwrite the pre-edit snapshot.'
    snapshots = []
    for slug, (label, url) in SITES.items():
        site = ROOT / f'steersman-brochure-{slug}-prices'
        files = [site / n for n in ('index.html', 'content.json', 'app.js', 'styles.css')]
        files += [p for directory in ('assets', 'pdf') for p in (site / directory).rglob('*')
                  if p.is_file() and not p.relative_to(site).as_posix().startswith(('assets/sources/', 'assets/products/masters/'))]
        key_files = [p for p in files if p.parent == site or p.suffix == '.pdf']

        def verify(p):
            rel = p.relative_to(site).as_posix()
            assert fetch(url + '/' + ('' if rel == 'index.html' else rel)) == p.read_bytes(), (slug, rel, 'live drift')

        with ThreadPoolExecutor(max_workers=6) as pool:
            list(pool.map(verify, key_files))
        hashes = {}
        for p in files:
            rel = p.relative_to(site)
            dest = WORK / 'before' / slug / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, dest)
            hashes[rel.as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
        snapshots.append({'slug': slug, 'label': label, 'url': url, 'files': hashes})
        print('BASELINE OK', slug, len(files), flush=True)
    (WORK / 'baseline.json').write_text(json.dumps(snapshots, indent=2), encoding='utf-8')

    for item in snapshots:
        site = ROOT / f"steersman-brochure-{item['slug']}-prices"
        data = json.loads((site / 'content.json').read_text('utf-8'))
        data['ui']['shortBrochure'] = {
            'title': {'en': 'Download the short brochure', 'vi': 'Tải brochure bản ngắn'},
            'format': {'en': 'PDF / 3 pages / A6', 'vi': 'PDF / 3 trang / A6'},
        }
        label = item['label']
        block = f'''    <section class="short-brochure-downloads" id="short-brochure" aria-labelledby="short-brochure-title">
      <div>
        <h2 id="short-brochure-title" data-i18n="ui.shortBrochure.title">Download the short brochure</h2>
        <p data-i18n="ui.shortBrochure.format">PDF / 3 pages / A6</p>
      </div>
      <div class="short-brochure-actions">
        <a href="pdf/STEERSMAN_{label}_Short_A6_VI.pdf" download="STEERSMAN_{label}_Short_A6_VI.pdf" lang="vi" hreflang="vi">Tiếng Việt</a>
        <a href="pdf/STEERSMAN_{label}_Short_A6_EN.pdf" download="STEERSMAN_{label}_Short_A6_EN.pdf" lang="en" hreflang="en">English</a>
      </div>
    </section>

'''
        original = (site / 'index.html').read_text('utf-8')
        anchor = '    <section class="lineup-section" id="lineup" data-nav-section>'
        assert original.count(anchor) == 1 and 'short-brochure-downloads' not in original
        updated = original.replace(anchor, block + anchor)
        assert updated.replace(block, '') == original
        (WORK / f"{item['slug']}-download-block.html").write_text(block, encoding='utf-8')
        (site / 'index.html').write_text(updated, encoding='utf-8', newline='\n')
        (site / 'content.json').write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        with (site / 'styles.css').open('a', encoding='utf-8', newline='\n') as out:
            out.write(CSS)
        print('DOWNLOAD STRIP ADDED', item['slug'], flush=True)


if __name__ == '__main__':
    main()
