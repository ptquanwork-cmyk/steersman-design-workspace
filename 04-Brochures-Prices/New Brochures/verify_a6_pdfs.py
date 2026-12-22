import json, re, hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen
import fitz
from pypdf import PdfReader, PdfWriter

ROOT = Path(__file__).resolve().parent
SITES = [('saigon','steersman-brochure-saigon-prices','https://steersman-brochure-sg.vercel.app'),('central','steersman-brochure-central-prices','https://brochure-central.vercel.app'),('northern','steersman-brochure-northern-prices','https://brochure-northern-prices.vercel.app')]
TMP = ROOT/'tmp/a6-2026-10-04'
norm = lambda s: re.sub(r'-\s+', '-', re.sub(r'\s+', ' ', s)).strip()
snapshots = []
for slug, directory, url in SITES:
    site = ROOT/directory
    file = ROOT/f'output/pdf/STEERSMAN_{slug}_A6.pdf'
    reader = PdfReader(file)
    writer = PdfWriter()
    for p in reader.pages:
        p.scale_to(105*72/25.4, 148*72/25.4)
        writer.add_page(p)
    writer.add_metadata({'/Title':f'STEERSMAN {slug.title()} - A6 Product Brochure', '/Author':'STEERSMAN Brewery'})
    with file.open('wb') as stream:
        writer.write(stream)
    doc = fitz.open(file)
    assert len(doc) == 10
    assert all(abs(p.rect.width-105*72/25.4) < .01 and abs(p.rect.height-148*72/25.4)<.01 for p in doc)
    data = json.loads((site/'content.json').read_text('utf-8'))
    assert norm(data['story']['title']['en']) in norm(doc[0].get_text())
    for i, product in enumerate(data['products']):
        text = norm(doc[i+2].get_text())
        assert norm(product['name']) in text
        for key in ['bottleCanPrice','boxOf24Price','kegPrice','recommendedBottleCanPrice']:
            assert norm(product[key]) in text, (slug,i,key)
        for value in product['sensory'].values():
            assert norm(value['en']) in text, (slug,i,value)
        if 'ingredients' in product:
            assert norm(product['ingredients']['en']) in text
    print(f'PDF OK: {slug}: 10 pages, exact 105 x 148 mm, all product specifications and regional prices preserved')
    # Compare all publicly deployed assets plus existing application files before publication.
    paths = [site/n for n in ['index.html','app.js','styles.css','content.json']]
    paths += [p for p in (site/'assets').rglob('*') if p.is_file() and not {'masters','sources'}.intersection(p.relative_to(site).parts)]
    def check(path):
        rel = path.relative_to(site).as_posix()
        with urlopen(url+'/'+rel, timeout=45) as response:
            live = response.read()
        assert live == path.read_bytes(), (slug,rel,'live file differs')
        return [rel,hashlib.sha256(live).hexdigest()]
    with ThreadPoolExecutor(max_workers=6) as pool:
        snapshots.append({'slug':slug,'url':url,'files':list(pool.map(check, paths))})
    print(f'EXISTING SITE OK: {slug}: {len(paths)} public files identical')
(TMP/'original-site-hashes.json').write_text(json.dumps(snapshots,indent=2),encoding='utf-8')
