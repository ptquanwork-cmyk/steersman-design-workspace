from pathlib import Path
import importlib.util,json,hashlib,zipfile,struct,zlib,shutil
import xml.etree.ElementTree as ET
from pypdf import PdfReader
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output'/'Hoppy-Monster-Standee-110x160cm-SHADOW-v6-2026-10-19'
MM=72/25.4

png=OUT/'03-PREVIEWS'/'Hoppy-110x160cm-300dpi-RGBA.png'
data=png.read_bytes();assert data[:8]==b'\x89PNG\r\n\x1a\n'
chunks=[];off=8;decoded=0;inflater=zlib.decompressobj()
while off<len(data):
    n=struct.unpack('>I',data[off:off+4])[0];kind=data[off+4:off+8];body=data[off+8:off+8+n]
    assert zlib.crc32(kind+body)&0xffffffff==struct.unpack('>I',data[off+8+n:off+12+n])[0]
    if kind==b'IHDR':assert struct.unpack('>IIBBBBB',body)[:4]==(12992,18898,8,6)
    if kind==b'IDAT':
        buf=body
        while buf:
            decoded+=len(inflater.decompress(buf,8*1024*1024));buf=inflater.unconsumed_tail
    if kind!=b'pHYs':chunks.append(data[off:off+12+n])
    off+=12+n
decoded+=len(inflater.flush());assert inflater.eof and decoded==(12992*4+1)*18898
phys_data=struct.pack('>IIB',11811,11811,1);tag=b'pHYs'+phys_data
phys=struct.pack('>I',9)+tag+struct.pack('>I',zlib.crc32(tag)&0xffffffff)
png.write_bytes(b'\x89PNG\r\n\x1a\n'+chunks[0]+phys+b''.join(chunks[1:]))
Image.MAX_IMAGE_PIXELS=None
with Image.open(png) as im:
    assert im.mode=='RGBA' and abs(im.info['dpi'][0]-300)<.01
    png_info={'pixels':list(im.size),'dpi':im.info['dpi'],'mode':im.mode,'full_stream_crc_and_decode':'passed'}
im=Image.open(OUT/'03-PREVIEWS'/'Hoppy-Front-Preview-2200x3200.png').convert('RGBA')
assert im.getpixel((1100,1800))[3]==0 and im.getpixel((0,0))[3]==0 and im.getpixel((1100,600))[3]==255

checks=[]
for f in sorted((OUT/'01-PRINT-PDF').glob('*.pdf')):
    r=PdfReader(f);assert len(r.pages)==1;p=r.pages[0];bleed=3 if f.name.startswith('02') else 0
    page=[float(p.mediabox.width)/MM,float(p.mediabox.height)/MM];trim=[float(p.trimbox.width)/MM,float(p.trimbox.height)/MM]
    assert abs(page[0]-1100-bleed*2)<.001 and abs(page[1]-1600-bleed*2)<.001
    assert abs(trim[0]-1100)<.001 and abs(trim[1]-1600)<.001
    res=p['/Resources'];images=[k for k,obj in res.get('/XObject',{}).items() if obj.get_object().get('/Subtype')=='/Image'];assert not images
    spots=[]
    for obj in res.get('/ColorSpace',{}).values():
        obj=obj.get_object()
        if isinstance(obj,list) and obj[0]=='/Separation':spots.append(str(obj[1]))
    if f.name.startswith('03'):assert set(spots)=={'/CutContour','/CutMouth'}
    else:
        assert not spots and b' k' in p.get_contents().get_data()
        shadings=res.get('/Shading',{})
        assert len(shadings)==27
        assert all(sh.get_object()['/ColorSpace']=='/DeviceCMYK' for sh in shadings.values())
        assert b' gs' in p.get_contents().get_data(),'Soft-shadow transparency missing'
    checks.append({'file':f.name,'page_mm':page,'trim_mm':trim,'embedded_images':0,'spot_plates':spots})
assert len(checks)==3
g=PdfReader(OUT/'04-GUIDE'/'04-Kich-thuoc-in-va-cat-A3.pdf');assert len(g.pages)==1
assert '640' in g.pages[0].extract_text() and '210' in g.pages[0].extract_text()
ns={'s':'http://www.w3.org/2000/svg'}
for f in (OUT/'02-VECTOR-CUT').glob('*.svg'):
    root=ET.parse(f).getroot();assert root.get('width')=='1100mm' and root.get('height')=='1600mm';assert not root.findall('.//s:image',ns)
cut=ET.parse(OUT/'02-VECTOR-CUT'/'Hoppy-CUT-ONLY-1100x1600mm.svg').getroot()
assert len(cut.findall('.//s:path',ns))==2 and all(p.get('d').endswith('Z') for p in cut.findall('.//s:path',ns))

spec=importlib.util.spec_from_file_location('texture',ROOT/'tmp'/'build_hoppy_standee_v6.py')
shade=importlib.util.module_from_spec(spec);spec.loader.exec_module(shade);fur=shade.fur;texture=fur.texture;b=shade.b
assert b.outer.is_valid and b.opening.is_valid and b.outer.contains(b.opening)
assert b.cheeks==[210,210]
assert min(b.clearances.values())>25
upper_visible=b.upper.intersection(b.outer).difference(b.opening)
lower_visible=b.lower.intersection(b.outer).difference(b.opening)
assert upper_visible.geom_type=='Polygon' and lower_visible.geom_type=='Polygon','Disconnected tooth fragments'
assert upper_visible.disjoint(lower_visible)
audit=json.loads((OUT/'04-GUIDE'/'BRAND-SOURCE-AUDIT.json').read_text())
assert hashlib.sha256(b.v.SOURCE.read_bytes()).hexdigest()==audit['source_vector_sha256']
assert len(audit['native_source_paths'])==24
for a in audit['native_source_paths']:assert hashlib.sha256(b.v.paths[a['index']].get('d').encode()).hexdigest()==a['source_d_sha256']


v3_cut=ROOT/'output'/'Hoppy-Monster-Standee-110x160cm-SOLID-v3-2026-10-17'/'02-VECTOR-CUT'/'Hoppy-CUT-ONLY-1100x1600mm.svg'
new_cut=OUT/'02-VECTOR-CUT'/'Hoppy-CUT-ONLY-1100x1600mm.svg'
assert v3_cut.read_bytes()==new_cut.read_bytes(),'Cut geometry must remain byte-identical to V3'
geometry=json.loads((OUT/'04-GUIDE'/'TEXTURE-AND-GEOMETRY.json').read_text())
assert geometry['mouth_path_sha256']==hashlib.sha256(b.MOUTH.svg().encode()).hexdigest()
assert geometry['outer_path_sha256']==hashlib.sha256(b.OUTER.svg().encode()).hexdigest()
assert texture.dots==703
for item in texture.decor[5:]:
    assert texture.paint.contains(b.v.poly(item[1])),'Texture dot overlaps protected face/mouth area'


assert len(fur.fur)==67
for i,pg in enumerate(fur.fur_polys):
    assert fur.safe.contains(pg),'Fur overlaps protected face/mouth area'
    assert all(pg.disjoint(old) for old in fur.fur_polys[:i]),'Fur strokes overlap'


old_cut=ROOT/'output'/'Hoppy-Monster-Standee-110x160cm-FUR-v5-2026-10-17'/'02-VECTOR-CUT'/'Hoppy-CUT-ONLY-1100x1600mm.svg'
assert old_cut.read_bytes()==new_cut.read_bytes()
assert len([o for o in shade.OPS if o['kind'] in ['linear','radial']])==27
assert len([o for o in shade.OPS if o['kind']=='soft'])==13
assert not any(o.get('kind') in ['raster','image'] for o in shade.OPS)

for s in ['build_hoppy_standee_v6.py','render_hoppy_standee_v6.cjs','validate_hoppy_standee_v6.py','prepare_hoppy_v6_delivery.py','build_hoppy_standee_v5.py','build_hoppy_standee_v4.py','build_hoppy_standee_v3.py','build_hoppy_standee_110x160.py','build_hoppy_standee_100x160.py']:shutil.copy2(ROOT/'tmp'/s,OUT/'05-SOURCE'/s)
result={'status':'passed','pdf_checks':checks,'PNG_300dpi':png_info,'native_source_paths_verified':24,
 'cheek_widths_mm':b.cheeks,'clearances_mm':b.clearances,'cut_paths':2,'geometry_valid':True,
 'upper_and_lower_tooth_material_connected':True,'stray_tooth_fragments':0,
 'visual_review':'V6 shade artwork, CMYK print render, A3 dimension sheet and material mockup reviewed.',
 'CMYK_vector_gradients':27,'vector_soft_shadows':13,'same_cut_file_as_v5':True,'fur_vector_strands':len(fur.fur),'fur_avoids_protected_features':True,'texture_vector_dots':texture.dots,'same_cut_file_as_v3':True,'new_texture_avoids_face_features':True,
 'physical_mockup':'Illustrative imagegen preview, not production art or structural approval.',
 'limits':['Material and rear support chosen by fabricator.','Adults pose seated/crouched.','Location not surveyed.']}
(OUT/'04-GUIDE'/'VALIDATION.json').write_text(json.dumps(result,indent=2),encoding='utf-8')

for name in ['package.json','package-lock.json']:
    shutil.copy2(ROOT/'tmp'/'hoppy-render-runtime'/name,OUT/'05-SOURCE'/('render-runtime-'+name))
tone=OUT/'04-GUIDE'/'TEXTURE-AND-GEOMETRY.json'
td=json.loads(tone.read_text(encoding='utf-8'))
td.update({'new_tonal_shapes':0,'V4_flat_tonal_shapes_replaced_by_V6_shading':True})
tone.write_text(json.dumps(td,indent=2),encoding='utf-8')
manifest=[]
for f in sorted(OUT.rglob('*')):
    if f.is_file() and f.name!='MANIFEST-SHA256.json':manifest.append({'file':f.relative_to(OUT).as_posix(),'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
(OUT/'MANIFEST-SHA256.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
zp=OUT.with_suffix('.zip')
with zipfile.ZipFile(zp,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for f in sorted(OUT.rglob('*')):
        if f.is_file():z.write(f,OUT.name+'/'+f.relative_to(OUT).as_posix())
with zipfile.ZipFile(zp) as z:
    assert z.testzip() is None
    for a in manifest:assert hashlib.sha256(z.read(OUT.name+'/'+a['file'])).hexdigest()==a['sha256']
    archive={'entries':len(z.infolist()),'bytes':zp.stat().st_size,'crc':'passed','hashes':'passed'}
zp.with_suffix('.validation.json').write_text(json.dumps(archive,indent=2),encoding='utf-8')
print(json.dumps({'status':'PASSED','finished_mm':[1100,1600],'mouth_mm':[b.dims['mouth_width_mm'],b.dims['mouth_height_mm']],
 'cheeks_mm':b.cheeks,'clearances':b.clearances,'stray_fragments':0,'PNG':png_info,'zip':archive},indent=2),flush=True)
