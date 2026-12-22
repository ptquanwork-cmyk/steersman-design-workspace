import json, re, hashlib, unicodedata
from pathlib import Path
from urllib.request import urlopen
from concurrent.futures import ThreadPoolExecutor
import fitz
from pypdf import PdfReader, PdfWriter
ROOT=Path(__file__).resolve().parent
TMP=ROOT/'tmp/original-a6-vi'
PUBLISHED='--published' in __import__('sys').argv
norm=lambda s: unicodedata.normalize('NFC',re.sub(r'-\s+','-',re.sub(r'\s+',' ',s))).strip()
snapshots=json.loads((ROOT/'tmp/a6-2026-10-04/original-site-hashes.json').read_text('utf-8'))
english=json.loads((ROOT/'output/pdf/A6_PUBLIC_LINKS.json').read_text('utf-8'))
results=[]
for site in snapshots:
 slug,url=site['slug'],site['url']
 dest=ROOT/f'output/pdf/STEERSMAN_{slug}_A6_VI.pdf'
 if not PUBLISHED:
  reader=PdfReader(TMP/f'{slug}-large.pdf'); writer=PdfWriter()
  for p in reader.pages:
   p.scale_to(105*72/25.4,148*72/25.4);writer.add_page(p)
  writer.add_metadata({'/Title':f'STEERSMAN {slug.title()} - Brochure A6 Tieng Viet','/Author':'STEERSMAN Brewery'})
  with dest.open('wb') as stream:writer.write(stream)
 else:
  with urlopen(f'{url}/pdf/{dest.name}',timeout=60) as response:
   assert response.status==200 and 'application/pdf' in response.headers.get('Content-Type','')
   assert response.read()==dest.read_bytes()
 doc=fitz.open(dest)
 assert len(doc)==10,(slug,len(doc))
 assert all(abs(p.rect.width-105*72/25.4)<.01 and abs(p.rect.height-148*72/25.4)<.01 for p in doc)
 data=json.loads((TMP/f'{slug}-content.json').read_text('utf-8'))
 for value in [data['story']['title'],*data['story']['body']]:assert norm(value['vi']) in norm(doc[0].get_text()),(slug,value)
 for value in [data['lineup']['title'],data['lineup']['intro']]:assert norm(value['vi']) in norm(doc[1].get_text()),(slug,value)
 for i,p in enumerate(data['products']):
  text=norm(doc[i+2].get_text())
  for value in [p['name'],p['style']['vi'],p['description']['vi'],p['abv']+'%',str(p['volumeMl'])+' ml',p['bottleCanPrice'],p['boxOf24Price'],p['kegPrice'],p['recommendedBottleCanPrice'],*[s['vi'] for s in p['sensory'].values()]]:
   assert norm(value) in text,(slug,i,value)
  if 'ingredients' in p:assert norm(p['ingredients']['vi']) in text,(slug,i,'ingredients')
  assert '\ufffd' not in text,(slug,i,'bad Unicode')
 def check(item):
  rel,expected=item
  with urlopen(url+'/'+rel,timeout=45) as response:assert hashlib.sha256(response.read()).hexdigest()==expected,(slug,rel)
 with ThreadPoolExecutor(max_workers=6) as pool:list(pool.map(check,site['files']))
 previous=next(p for p in english if p['region']==slug)
 with urlopen(previous['pdf'],timeout=60) as response:
  assert hashlib.sha256(response.read()).hexdigest()==previous['pdf_sha256'],(slug,'English PDF changed')
 assert hashlib.sha256((ROOT/f'output/pdf/STEERSMAN_{slug}_A6.pdf').read_bytes()).hexdigest()==previous['pdf_sha256']
 result={'region':slug,'pdf':f'{url}/pdf/{dest.name}','pages':10,'size_mm':[105,148],'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'original_web_files_unchanged':len(site['files']),'english_pdf_unchanged':True,'published':PUBLISHED}
 results.append(result); print(json.dumps(result),flush=True)
 for i,page in enumerate(doc):page.get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(TMP/f'{slug}-{i+1:02d}.png')
(ROOT/'output/pdf/A6_VI_PUBLIC_LINKS.json' if PUBLISHED else TMP/'validation.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
