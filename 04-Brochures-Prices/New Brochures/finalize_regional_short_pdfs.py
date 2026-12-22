"""Optimize and validate new regional PDFs; preserve the approved Central PDFs."""
import hashlib
import json
import shutil
import subprocess
from pathlib import Path
import fitz
from PIL import Image

ROOT = Path(__file__).resolve().parent
WORK = ROOT / 'tmp/regional-short-downloads-2026-10-23'
OUT = ROOT / 'output/pdf/STEERSMAN-Regional-Short-2026-10-23'
REGIONS = {
    'saigon': ('Saigon', 'SAIGON', 'SÀI GÒN', 'steersman-brochure-sg.vercel.app'),
    'central': ('Central', 'CENTRAL VIETNAM', 'MIỀN TRUNG', 'brochure-central.vercel.app'),
    'northern': ('Northern', 'NORTHERN VIETNAM', 'MIỀN BẮC', 'brochure-northern-prices.vercel.app'),
}
results = []
for slug, (label, en, vi, domain) in REGIONS.items():
    site = ROOT / f'steersman-brochure-{slug}-prices'
    data = json.loads((site / 'content.json').read_text('utf-8'))
    dest_dir = OUT / label
    dest_dir.mkdir(parents=True, exist_ok=True)
    for lang in ('EN', 'VI'):
        name = f'STEERSMAN_{label}_Short_A6_{lang}.pdf'
        target = dest_dir / name
        if slug == 'central':
            shutil.copy2(site / 'pdf' / name, target)
        else:
            raw = WORK / slug / ('raw-' + name)
            assert not raw.exists(), 'Keep the first uncompressed source.'
            shutil.copy2(target, raw)
            doc = fitz.open(raw)
            text = [p.get_text() for p in doc]
            links = [[l.get('uri') for l in p.get_links()] for p in doc]
            doc.rewrite_images(dpi_threshold=450, dpi_target=300, quality=95)
            optimized = WORK / slug / ('optimized-' + name)
            doc.save(optimized, garbage=4, deflate=True)
            check = fitz.open(optimized)
            assert [p.get_text() for p in check] == text
            assert [[l.get('uri') for l in p.get_links()] for p in check] == links
            check.close()
            shutil.copy2(optimized, target)
            shutil.copy2(target, site / 'pdf' / name)
        pdf = fitz.open(target)
        assert len(pdf) == 3
        assert all(abs(p.rect.width * 25.4 / 72 - 105) < .2 and abs(p.rect.height * 25.4 / 72 - 148) < .2 for p in pdf)
        text = '\n'.join(p.get_text() for p in pdf)
        assert 'recommended' not in text.lower() and 'đề xuất' not in text.lower()
        vat = 'Prices exclude 10% VAT.' if lang == 'EN' else 'Giá chưa bao gồm VAT 10%.'
        origin = 'Country of origin: Vietnam' if lang == 'EN' else 'Xuất xứ: Việt Nam'
        for page in pdf:
            assert vat in page.get_text() and origin in page.get_text()
            assert (en if lang == 'EN' else vi) in page.get_text()
            assert '\ufffd' not in page.get_text()
            assert all(l.get('uri', '').startswith('https://' + domain) for l in page.get_links())
        for i, p in enumerate(data['products']):
            page_text = pdf[1 + i // 4].get_text()
            row = page_text.split(p['name'], 1)[1]
            if i % 4 < 3:
                row = row.split(data['products'][i+1]['name'], 1)[0]
            values = [p[k].removesuffix(' VND') for k in ('bottleCanPrice', 'boxOf24Price', 'kegPrice')]
            assert '\n'.join(values) in row, (slug, p['name'], values)
            assert p['abv'] + '%' in row and str(p['volumeMl']) + ' ml' in row
            assert int(values[1].replace(',', '')) == int(values[0].replace(',', '')) * 24
        if slug != 'central':
            previews = dest_dir / 'previews'
            previews.mkdir(exist_ok=True)
            prefix = previews / target.stem
            subprocess.run(['pdftoppm', '-png', '-scale-to', '1000', str(target), str(prefix)], check=True)
            pages = [Image.open(previews / (target.stem + f'-{i+1}.png')).convert('RGB') for i in range(3)]
            sheet = Image.new('RGB', (sum(p.width for p in pages) + 24, max(p.height for p in pages)), '#d8d8d8')
            x = 0
            for p in pages:
                sheet.paste(p, (x, 0))
                x += p.width + 12
            sheet.save(previews / (target.stem + '-contact.png'))
        results.append({'region': slug, 'language': lang, 'pages': 3, 'size_mm': [105, 148],
                        'regional_prices_verified': 24, 'bytes': target.stat().st_size,
                        'origin_and_vat_each_page': True, 'sha256': hashlib.sha256(target.read_bytes()).hexdigest(),
                        'url': 'https://' + domain + '/pdf/' + name})
        print('PDF VERIFIED', slug, lang, target.stat().st_size, flush=True)
(OUT / 'PDF_VALIDATION.json').write_text(json.dumps(results, indent=2), encoding='utf-8')
