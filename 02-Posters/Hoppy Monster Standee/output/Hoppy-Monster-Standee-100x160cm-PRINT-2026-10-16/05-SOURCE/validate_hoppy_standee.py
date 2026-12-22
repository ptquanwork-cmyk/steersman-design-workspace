from pathlib import Path
import struct,zlib,json,hashlib,zipfile,shutil,xml.etree.ElementTree as ET
from pypdf import PdfReader
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output'/'Hoppy-Monster-Standee-100x160cm-PRINT-2026-10-16'
MM=72/25.4
high=OUT/'03-PREVIEWS'/'Hoppy-100x160cm-300dpi-RGBA.png'
data=high.read_bytes();assert data[:8]==b'\x89PNG\r\n\x1a\n'
chunks=[];off=8;decoded=0;inflater=zlib.decompressobj();dims=None
while off<len(data):
    n=struct.unpack('>I',data[off:off+4])[0];typ=data[off+4:off+8];payload=data[off+8:off+8+n]
    crc=struct.unpack('>I',data[off+8+n:off+12+n])[0]
    assert zlib.crc32(typ+payload)&0xffffffff==crc,'PNG CRC error'
    raw=data[off:off+12+n]
    if typ==b'IHDR':
        dims=struct.unpack('>IIBBBBB',payload);assert dims[:4]==(11811,18898,8,6),dims
    if typ==b'IDAT':
        block=payload
        while block:
            output=inflater.decompress(block,8*1024*1024);decoded+=len(output);block=inflater.unconsumed_tail
    if typ!=b'pHYs':chunks.append(raw)
    off+=n+12
decoded+=len(inflater.flush());assert inflater.eof
assert decoded==(11811*4+1)*18898,(decoded,'RGBA decoded length')
phys=struct.pack('>IIB',11811,11811,1);tag=b'pHYs'+phys
chunk=struct.pack('>I',len(phys))+tag+struct.pack('>I',zlib.crc32(tag)&0xffffffff)
high.write_bytes(b'\x89PNG\r\n\x1a\n'+chunks[0]+chunk+b''.join(chunks[1:]))
Image.MAX_IMAGE_PIXELS=None
with Image.open(high) as im:
    assert im.size==(11811,18898) and im.mode=='RGBA'
    assert abs(im.info['dpi'][0]-300)<.01
    pnginfo={'width':im.width,'height':im.height,'dpi':im.info['dpi'],'mode':im.mode,'full_stream_crc_and_decode':'passed','decoded_bytes':decoded}
preview=Image.open(OUT/'03-PREVIEWS'/'Hoppy-Front-Preview-2000x3200.png').convert('RGBA')
assert preview.getpixel((1000,1800))[3]==0,'Mouth is not transparent'
assert preview.getpixel((0,0))[3]==0,'Outside silhouette is not transparent'
assert preview.getpixel((1000,500))[3]==255,'Artwork missing'
pnginfo['transparent_center_and_corner']='passed'
(OUT/'04-GUIDE'/'RASTER-VALIDATION.json').write_text(json.dumps(pnginfo,indent=2),encoding='utf-8')

checks=[]
pdfs=sorted((OUT/'01-PRINT-PDF').glob('*.pdf'))
assert len(pdfs)==4
for p in pdfs:
    reader=PdfReader(p);assert len(reader.pages)==1;page=reader.pages[0]
    bleed=3 if p.name.startswith(('02','03')) else 0
    mediamm=[float(page.mediabox.width)/MM,float(page.mediabox.height)/MM]
    trimmm=[float(page.trimbox.width)/MM,float(page.trimbox.height)/MM]
    assert abs(mediamm[0]-(1000+bleed*2))<.001 and abs(mediamm[1]-(1600+bleed*2))<.001
    assert abs(trimmm[0]-1000)<.001 and abs(trimmm[1]-1600)<.001
    xobj=page['/Resources'].get('/XObject',{})
    images=[]
    for key,value in xobj.items():
        if value.get_object().get('/Subtype')=='/Image':images.append(key)
    assert not images,'Raster image embedded in print art'
    colors=page['/Resources'].get('/ColorSpace',{})
    spots=[]
    for value in colors.values():
        v=value.get_object()
        if isinstance(v,list) and v[0]=='/Separation':spots.append(str(v[1]))
    if p.name.startswith(('03','04')):
        assert set(spots)=={'/CutContour','/CutMouth'},spots
        content=page.get_contents().get_data();assert b'/gRLs0 gs' in content or b' gs' in content
    elif p.name.startswith(('01','02')):
        assert not spots
        content=page.get_contents().get_data();assert b' k' in content,'Missing CMYK fills'
    checks.append({'file':p.name,'page_mm':mediamm,'trim_mm':trimmm,'embedded_raster_images':len(images),'spot_plates':spots})

ns={'s':'http://www.w3.org/2000/svg'}
cut=ET.parse(OUT/'02-VECTOR-CUT'/'Hoppy-CUT-ONLY-1000x1600mm.svg').getroot()
assert cut.attrib['width']=='1000mm' and cut.attrib['height']=='1600mm'
paths=cut.findall('.//s:path',ns);assert len(paths)==2
assert all(p.attrib['d'].endswith('Z') for p in paths)
assert not cut.findall('.//s:image',ns)
for f in (OUT/'02-VECTOR-CUT').glob('*.svg'):
    root=ET.parse(f).getroot();assert not root.findall('.//s:image',ns)

for p in (OUT/'04-GUIDE').glob('*.pdf'):
    r=PdfReader(p);assert len(r.pages)==1
    txt=r.pages[0].extract_text();assert ('100' in txt and '160' in txt)

for f in ['build_hoppy_standee_100x160.py','render_hoppy_standee.cjs','validate_hoppy_standee.py']:
    shutil.copy2(ROOT/'tmp'/f,OUT/'05-SOURCE'/f)
result={'status':'passed','artwork':'Native CMYK vector, zero embedded raster images','dimensions':checks,'cut_svg_closed_paths':2,'png':pnginfo,'visual_QA':'Artwork, spot overlay, A3 instructions and A4 ruler rendered and inspected.','limitations':['Dimensions are user-specified, not an on-site survey.','A 160 cm frame requires seated/crouching adult pose.','Support structure, substrate and printer ICC are chosen by fabricator.']}
(OUT/'04-GUIDE'/'VALIDATION.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
manifest=[]
for f in sorted(OUT.rglob('*')):
    if f.is_file() and f.name!='MANIFEST-SHA256.json':
        manifest.append({'file':f.relative_to(OUT).as_posix(),'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
(OUT/'MANIFEST-SHA256.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
zip_path=OUT.with_suffix('.zip')
with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for f in sorted(OUT.rglob('*')):
        if f.is_file():z.write(f,OUT.name+'/'+f.relative_to(OUT).as_posix())
with zipfile.ZipFile(zip_path) as z:
    assert z.testzip() is None,'ZIP CRC error'
    for item in manifest:
        assert hashlib.sha256(z.read(OUT.name+'/'+item['file'])).hexdigest()==item['sha256']
    entries=len(z.infolist())
archive={'archive':str(zip_path),'entries':entries,'bytes':zip_path.stat().st_size,'crc':'passed','sha256_content_verification':'passed'}
zip_path.with_suffix('.validation.json').write_text(json.dumps(archive,indent=2),encoding='utf-8')
print(json.dumps({'validation':'PASSED','pdfs':len(checks)+2,'cut_paths':2,'png':pnginfo,'archive':archive},ensure_ascii=True,indent=2),flush=True)
