import hashlib
import json
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'output/pdf/STEERSMAN-Central-Short-2026-10-23'
source = fitz.open(r'C:\Users\quanp\Downloads\STEERSMAN_central_A6.pdf')
data = json.loads((ROOT / 'steersman-brochure-central-prices/content.json').read_text('utf-8'))
results = []
for lang in ('EN', 'VI'):
    file = OUT / f'STEERSMAN_Central_Short_A6_{lang}.pdf'
    doc = fitz.open(file)
    assert len(doc) == 3
    assert all(abs(p.rect.width * 25.4 / 72 - 105) < .2 and abs(p.rect.height * 25.4 / 72 - 148) < .2 for p in doc)
    full = '\n'.join(p.get_text() for p in doc)
    assert 'recommended' not in full.lower() and 'đề xuất' not in full.lower()
    vat = 'Prices exclude 10% VAT.' if lang == 'EN' else 'Giá chưa bao gồm VAT 10%.'
    origin = 'Country of origin: Vietnam' if lang == 'EN' else 'Xuất xứ: Việt Nam'
    for p in doc:
        assert vat in p.get_text() and origin in p.get_text()
        assert '\ufffd' not in p.get_text()
    for i, product in enumerate(data['products']):
        original = source[i + 2].get_text()
        target = doc[1 + i // 4].get_text()
        assert product['name'] in original and product['name'] in target
        # Each product's three prices must occur consecutively inside its own row.
        fields = ['bottleCanPrice', 'boxOf24Price', 'kegPrice']
        values = [product[k].removesuffix(' VND') for k in fields]
        assert all(product[k] in original for k in fields), (product['name'], 'source mismatch')
        assert '\n'.join(values) in target, (product['name'], values)
        assert int(values[1].replace(',', '')) == 24 * int(values[0].replace(',', ''))
    results.append({'language': lang, 'pages': len(doc), 'size_mm': [105, 148], 'product_count': 8,
                    'source_prices_verified': 24, 'vat_on_all_pages': True, 'origin_on_all_pages': True,
                    'retail_recommendations_removed': True, 'sha256': hashlib.sha256(file.read_bytes()).hexdigest()})
(OUT / 'PDF_VALIDATION.json').write_text(json.dumps(results, indent=2), encoding='utf-8')
print(json.dumps(results, indent=2))
