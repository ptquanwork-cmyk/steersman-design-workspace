import json, hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen
import fitz

ROOT = Path(__file__).resolve().parent
TMP = ROOT/'tmp/a6-2026-10-04'
snapshots=json.loads((TMP/'original-site-hashes.json').read_text('utf-8'))
results=[]
for site in snapshots:
    slug,url=site['slug'],site['url']
    link=f'{url}/pdf/STEERSMAN_{slug}_A6.pdf'
    with urlopen(link,timeout=60) as response:
        assert response.status==200
        assert 'application/pdf' in response.headers.get('Content-Type','')
        pdf=response.read()
    assert pdf.startswith(b'%PDF-')
    assert pdf==(ROOT/f'output/pdf/STEERSMAN_{slug}_A6.pdf').read_bytes()
    document=fitz.open(stream=pdf,filetype='pdf')
    assert len(document)==10
    assert all(abs(p.rect.width-105*72/25.4)<.01 and abs(p.rect.height-148*72/25.4)<.01 for p in document)
    def compare(item):
        rel,expected=item
        with urlopen(url+'/'+rel,timeout=45) as response:
            assert response.status==200
            assert hashlib.sha256(response.read()).hexdigest()==expected,(slug,rel)
    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(compare,site['files']))
    result={'region':slug,'pdf':link,'status':200,'pages':10,'width_mm':105,'height_mm':148,'pdf_sha256':hashlib.sha256(pdf).hexdigest(),'unchanged_existing_files':len(site['files'])}
    results.append(result)
    print(json.dumps(result),flush=True)
(ROOT/'output/pdf/A6_PUBLIC_LINKS.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
