"""Keep vector text/logos and retain 300 dpi product images for portable A6 PDFs."""
import json
import shutil
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'output/pdf/STEERSMAN-Central-Short-2026-10-23'
WORK = ROOT / 'tmp/central-short-2026-10-23'
results = []
for lang in ('EN', 'VI'):
    name = f'STEERSMAN_Central_Short_A6_{lang}.pdf'
    target = OUT / name
    backup = WORK / ('uncompressed-' + name)
    assert not backup.exists()
    shutil.copy2(target, backup)
    doc = fitz.open(backup)
    before_text = [p.get_text() for p in doc]
    before_links = [p.get_links() for p in doc]
    doc.rewrite_images(dpi_threshold=450, dpi_target=300, quality=95)
    optimized = WORK / ('optimized-' + name)
    doc.save(optimized, garbage=4, deflate=True)
    check = fitz.open(optimized)
    assert [p.get_text() for p in check] == before_text
    assert [[l.get('uri') for l in p.get_links()] for p in check] == [[l.get('uri') for l in links] for links in before_links]
    for i, page in enumerate(check):
        page.get_pixmap(matrix=fitz.Matrix(2, 2)).save(str(OUT / (target.stem + f'-{i+1}.png')))
    check.close()
    shutil.copy2(optimized, target)
    for dest in (ROOT / 'steersman-brochure-central-prices/pdf', WORK / 'deploy-central/pdf'):
        shutil.copy2(target, dest / name)
    results.append({'language': lang, 'bytes': target.stat().st_size, 'product_image_target_dpi': 300,
                    'vector_text_and_logos_preserved': True, 'text_and_links_verified': True})
(OUT / 'PDF_OPTIMIZATION.json').write_text(json.dumps(results, indent=2), encoding='utf-8')
print(json.dumps(results, indent=2))
