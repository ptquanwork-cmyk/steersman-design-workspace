from pathlib import Path
import struct,zlib,json,hashlib,zipfile,shutil,importlib.util
import xml.etree.ElementTree as ET
from pypdf import PdfReader
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output'/'Hoppy-Monster-Standee-110x160cm-ORIGINAL-VECTOR-v2-2026-10-17'
MM=72/25.4
high=OUT/'03-PREVIEWS'/'Hoppy-110x160cm-300dpi-RGBA.png'
data=high.read_bytes();assert data[:8]==b'\x89PNG\r\n\x1a\n'
chunks=[];off=8;decoded=0;inflater=zlib.decompressobj()
while off<len(data):
    n=struct.unpack('>I',data[off:off+4])[0];kind=data[off+4:off+8];body=data[off+8:off+8+n]
    assert zlib.crc32(kind+body)&0xffffffff==struct.unpack('>I',data[off+8+n:off+12+n])[0]
    if kind==b'IHDR':assert struct.unpack('>IIBBBBB',body)[:4]==(12992,18898,8,6)
    if kind==b'IDAT':
        block=body
        while block:
            output=inflater.decompress(block,8*1024*1024);decoded+=len(output);block=inflater.unconsumed_tail
    if kind!=b'pHYs':chunks.append(data[off:off+12+n])
    off+=12+n
decoded+=len(inflater.flush());assert inflater.eof and decoded==(12992*4+1)*18898
payload=struct.pack('>IIB',11811,11811,1);tag=b'pHYs'+payload
phys=struct.pack('>I',9)+tag+struct.pack('>I',zlib.crc32(tag)&0xffffffff)
high.write_bytes(b'\x89PNG\r\n\x1a\n'+chunks[0]+phys+b''.join(chunks[1:]))
Image.MAX_IMAGE_PIXELS=None
with Image.open(high) as im:
    assert im.size==(12992,18898) and im.mode=='RGBA' and abs(im.info['dpi'][0]-300)<.01
    raster={'pixels':[im.width,im.height],'dpi':im.info['dpi'],'mode':im.mode,'crc_and_full_decode':'passed','decoded_bytes':decoded}
im=Image.open(OUT/'03-PREVIEWS'/'Hoppy-Front-Preview-2200x3200.png').convert('RGBA')
assert im.getpixel((1100,1800))[3]==0 and im.getpixel((0,0))[3]==0
assert im.getpixel((1100,500))[3]==255
raster['transparent_mouth_and_outside']='passed'
checks=[]
pdfs=sorted((OUT/'01-PRINT-PDF').glob('*.pdf'));assert len(pdfs)==3
for f in pdfs:
    r=PdfReader(f);assert len(r.pages)==1;p=r.pages[0]
    bleed=3 if f.name.startswith('02') else 0
    page=[float(p.mediabox.width)/MM,float(p.mediabox.height)/MM]
    trim=[float(p.trimbox.width)/MM,float(p.trimbox.height)/MM]
    assert abs(page[0]-(1100+bleed*2))<.001 and abs(page[1]-(1600+bleed*2))<.001
    assert abs(trim[0]-1100)<.001 and abs(trim[1]-1600)<.001
    resources=p['/Resources'];images=[]
    for name,obj in resources.get('/XObject',{}).items():
        if obj.get_object().get('/Subtype')=='/Image':images.append(name)
    assert not images
    spots=[]
    for obj in resources.get('/ColorSpace',{}).values():
        obj=obj.get_object()
        if isinstance(obj,list) and obj[0]=='/Separation':spots.append(str(obj[1]))
    if f.name.startswith('03'):assert set(spots)=={'/CutContour','/CutMouth'}
    else:assert not spots and b' k' in p.get_contents().get_data()
    checks.append({'file':f.name,'page_mm':page,'trim_mm':trim,'embedded_images':0,'spot_plates':spots})
guide=PdfReader(OUT/'04-GUIDE'/'04-Kich-thuoc-in-va-cat-A3.pdf');assert len(guide.pages)==1
assert '1100' in guide.pages[0].extract_text() and '1600' in guide.pages[0].extract_text()
ns={'s':'http://www.w3.org/2000/svg'}
for f in (OUT/'02-VECTOR-CUT').glob('*.svg'):
    r=ET.parse(f).getroot();assert r.get('width')=='1100mm' and r.get('height')=='1600mm'
    assert not r.findall('.//s:image',ns)
cut=ET.parse(OUT/'02-VECTOR-CUT'/'Hoppy-CUT-ONLY-1100x1600mm.svg').getroot()
assert len(cut.findall('.//s:path',ns))==2 and all(e.get('d').endswith('Z') for e in cut.findall('.//s:path',ns))

spec=importlib.util.spec_from_file_location('new_builder',ROOT/'tmp'/'build_hoppy_standee_110x160.py')
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
from shapely.geometry import LineString
outer=b.union.intersection(LineString([(-100,900),(1200,900)])).bounds
inner=b.opening.intersection(LineString([(-100,900),(1200,900)])).bounds
cheeks=[inner[0]-outer[0],outer[2]-inner[2]];assert all(abs(x-125)<.01 for x in cheeks),cheeks
assert b.union.is_valid and b.opening.is_valid and b.union.contains(b.opening)
source_audit=json.loads((OUT/'04-GUIDE'/'BRAND-SOURCE-AUDIT.json').read_text())
assert hashlib.sha256(b.SOURCE.read_bytes()).hexdigest()==source_audit['source_vector_sha256']
native_paths=sum(len(v) for v in source_audit['features'].values());assert native_paths==24
for group in source_audit['features'].values():
    for record in group:
        assert hashlib.sha256(b.paths[record['source_path_index']].get('d').encode()).hexdigest()==record['source_d_sha256']
for script in ['build_hoppy_standee_110x160.py','build_hoppy_standee_100x160.py','render_hoppy_standee_110.cjs','validate_hoppy_standee_110.py']:
    shutil.copy2(ROOT/'tmp'/script,OUT/'05-SOURCE'/script)
report={'status':'passed','pdf_checks':checks,'PNG_300dpi':raster,'closed_cut_paths':2,
 'middle_cheek_widths_mm':cheeks,'native_source_paths_verified':native_paths,'source_geometry_sha256_check':'passed',
 'outer_and_aperture_geometry_valid':True,'artwork_native_vector':True,
 'visual_QA':'RGB artwork, CMYK print and A3 cut/dimension guide reviewed.',
 'limitations':['Not an on-site survey.','Adults use a seated/crouched pose at 160 cm total height.','Printer sets physical substrate, supports and ICC/RIP.']}
(OUT/'04-GUIDE'/'VALIDATION.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
manifest=[]
for f in sorted(OUT.rglob('*')):
    if f.is_file() and f.name!='MANIFEST-SHA256.json':manifest.append({'file':f.relative_to(OUT).as_posix(),'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
(OUT/'MANIFEST-SHA256.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
zip_path=OUT.with_suffix('.zip')
with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for f in sorted(OUT.rglob('*')):
        if f.is_file():z.write(f,OUT.name+'/'+f.relative_to(OUT).as_posix())
with zipfile.ZipFile(zip_path) as z:
    assert z.testzip() is None
    for record in manifest:assert hashlib.sha256(z.read(OUT.name+'/'+record['file'])).hexdigest()==record['sha256']
    archive={'entries':len(z.infolist()),'bytes':zip_path.stat().st_size,'crc':'passed','content_hashes':'passed'}
zip_path.with_suffix('.validation.json').write_text(json.dumps(archive,indent=2),encoding='utf-8')
print(json.dumps({'status':'PASSED','finished_mm':[1100,1600],'cheeks_mm':cheeks,'native_paths':native_paths,'png':raster,'archive':archive},ensure_ascii=True,indent=2),flush=True)
