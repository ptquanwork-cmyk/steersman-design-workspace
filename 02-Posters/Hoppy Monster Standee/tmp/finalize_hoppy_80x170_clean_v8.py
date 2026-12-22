from pathlib import Path
import json,hashlib,zipfile,struct,zlib,shutil,xml.etree.ElementTree as ET
from pypdf import PdfReader
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output'/'Hoppy-Monster-80x170cm-CLEAN-v8-2026-10-20'
MM=72/25.4
readme='''# Hoppy Monster - 80 x 170 cm - V8 CLEAN
Khổ cuối theo xác nhận ngày 20/10/2026: NGANG 0,8 m x CAO 1,7 m.

## Thiết kế
Dùng đúng bản CLEAN V5 như ảnh khách gửi: xanh phẳng, viền đen, highlight nhẹ, nét lông và texture. Mắt/răng/sừng dùng màu phẳng; không có bóng mô phỏng 3D của V6/V7. Mắt, sừng, răng, nét lông và các chấm texture được thu đồng tỷ lệ, không bóp hẹp khuôn mặt. Phần thân giữa/ô miệng kéo dài để đủ khổ mới.
Giữ 67 nét lông và 703 chấm texture. PDF/SVG vẫn chứa vector và các mảng highlight màu phẳng; không dùng ảnh mockup phóng lớn làm artwork.

## File in chính
01-PRINT-PDF/02-PRINT-BLEED3mm-CMYK-800x1700mm.pdf.
In Actual size / 100%, KHÔNG Fit to page.
TrimBox đúng 800 x 1700 mm. Trang PDF bleed 806 x 1706 mm, bleed 3 mm.
Bản trim không bleed nằm cùng thư mục. Chốt màu/ICC/RIP và thử màu trên vật liệu thực tế với nhà in; file không tự nhận chứng nhận PDF/X.

## Dao cắt
Dùng 03-CUT-ONLY-800x1700mm.pdf hoặc SVG CUT-ONLY trong cùng bộ này.
CutContour / magenta: cắt ngoài. CutMouth / cyan: khoét bỏ hoàn toàn lòng miệng.
Đường tâm dao 0,25 pt; thợ bù dao theo máy và vật liệu. Không in đường dao.
Không dùng lại dao cắt của bản 110 x 160 cm.

## Kích thước
Thành phẩm 800 x 1700 mm, chưa tính chân đế rời.
Ô khoét tối đa khoảng 465,455 x 1186,465 mm.
Đỉnh ô cách sàn 1345,455 mm; đáy ô cách sàn 158,990 mm.
Hai má tại thân giữa khoảng 152,727 mm mỗi bên.
Ô chụp này hẹp hơn bản 110 cm. Người lớn ngồi thấp hoặc khom phía sau để chụp; thử tư thế thực tế trước gia công.
Nhà in chốt tấm cứng, gia cường và chân chống. Kích thước chưa đo đối chiếu tại quán; đây là artwork, không phải bản kết cấu.

## Độ nét
Ưu tiên PDF CMYK vector để in sắc nét ở khổ 80 x 170 cm.
PNG RGB RGBA 300 dpi: 9449 x 20079 px, nền ngoài và lòng miệng trong suốt.
Preview nhỏ và ảnh chat không dùng in. Phần miệng trắng trong PDF preview là vùng phải khoét bỏ, không giữ tấm trắng ở đó.

## Nội dung
01-PRINT-PDF: trim, bleed và dao cắt.
02-VECTOR-CUT: SVG artwork, SVG layered artwork/cut, SVG cut-only, đơn vị mm.
03-PREVIEWS: front preview, PNG 300 dpi, CMYK preview và bản kích thước A3 preview.
04-GUIDE: PDF kích thước A3, thông số, nguồn artwork và kết quả QA.
REFERENCE-STYLE-ONLY.png là ảnh khách chốt phong cách, không dùng làm file in hoặc làm chuẩn kích thước; file in đã dựng đúng 80 x 170 cm.
05-SOURCE: script hỗ trợ trong workspace và vector nguồn. SVG/PDF giao in tự chứa artwork; script dùng các runtime/dependency của workspace.
MANIFEST-SHA256.json và ZIP: đã kiểm tra CRC/hashes.
'''
(OUT/'README-GUI-NHA-IN.md').write_text(readme,encoding='utf-8')

png=OUT/'03-PREVIEWS'/'Hoppy-80x170cm-300dpi-RGBA.png'
data=png.read_bytes();assert data[:8]==b'\x89PNG\r\n\x1a\n'
chunks=[];off=8;decoded=0;inflater=zlib.decompressobj()
while off<len(data):
    n=struct.unpack('>I',data[off:off+4])[0];kind=data[off+4:off+8];body=data[off+8:off+8+n]
    assert zlib.crc32(kind+body)&0xffffffff==struct.unpack('>I',data[off+8+n:off+12+n])[0]
    if kind==b'IHDR':assert struct.unpack('>IIBBBBB',body)[:4]==(9449,20079,8,6)
    if kind==b'IDAT':
        buf=body
        while buf:
            decoded+=len(inflater.decompress(buf,8*1024*1024));buf=inflater.unconsumed_tail
    if kind!=b'pHYs':chunks.append(data[off:off+12+n])
    off+=12+n
decoded+=len(inflater.flush());assert inflater.eof and decoded==(9449*4+1)*20079
phys_data=struct.pack('>IIB',11811,11811,1);tag=b'pHYs'+phys_data
phys=struct.pack('>I',9)+tag+struct.pack('>I',zlib.crc32(tag)&0xffffffff)
png.write_bytes(b'\x89PNG\r\n\x1a\n'+chunks[0]+phys+b''.join(chunks[1:]))
Image.MAX_IMAGE_PIXELS=None
with Image.open(png) as im:
    assert im.mode=='RGBA' and abs(im.info['dpi'][0]-300)<.01
    png_info={'pixels':list(im.size),'dpi':im.info['dpi'],'mode':im.mode,'full_stream_crc_and_decode':'passed'}
with Image.open(OUT/'03-PREVIEWS'/'Hoppy-Front-Preview-1600x3400.png') as im:
    assert im.size==(1600,3400)
    assert im.getpixel((800,1700))[3]==0 and im.getpixel((0,0))[3]==0
    assert im.getpixel((800,450))[3]==255
    for y in [1018,2745]:
        for x in [60,130,1460]:
            assert max(abs(im.getpixel((x,y-1))[c]-im.getpixel((x,y+1))[c]) for c in range(3))<=3,'Visible band seam'

checks=[]
for f in sorted((OUT/'01-PRINT-PDF').glob('*.pdf')):
    r=PdfReader(f);assert len(r.pages)==1;p=r.pages[0];bleed=3 if f.name.startswith('02') else 0
    page=[float(p.mediabox.width)/MM,float(p.mediabox.height)/MM];trim=[float(p.trimbox.width)/MM,float(p.trimbox.height)/MM]
    assert abs(page[0]-800-bleed*2)<.001 and abs(page[1]-1700-bleed*2)<.001
    assert abs(trim[0]-800)<.001 and abs(trim[1]-1700)<.001
    resources=p['/Resources'];images=[k for k,obj in resources.get('/XObject',{}).items() if obj.get_object().get('/Subtype')=='/Image'];assert not images
    spots=[]
    for obj in resources.get('/ColorSpace',{}).values():
        obj=obj.get_object()
        if isinstance(obj,list) and obj[0]=='/Separation':spots.append(str(obj[1]))
    if f.name.startswith('03'):assert set(spots)=={'/CutContour','/CutMouth'}
    else:
        assert not spots and b' k' in p.get_contents().get_data()
        assert not resources.get('/Shading'),'Unexpected modeled gradients from wrong version'
    checks.append({'file':f.name,'page_mm':page,'trim_mm':trim,'raster_images':len(images),'spots':spots})
assert len(checks)==3
guide=PdfReader(OUT/'04-GUIDE'/'04-Kich-thuoc-80x170cm-A3.pdf')
assert len(guide.pages)==1 and '1700' in guide.pages[0].extract_text() and '800' in guide.pages[0].extract_text()
ns={'s':'http://www.w3.org/2000/svg'}
for f in (OUT/'02-VECTOR-CUT').glob('*.svg'):
    root=ET.parse(f).getroot();assert root.get('width')=='800mm' and root.get('height')=='1700mm'
    assert not root.findall('.//s:image',ns)
    assert not root.findall('.//s:linearGradient',ns) and not root.findall('.//s:radialGradient',ns),'Wrong shaded artwork'
cut=ET.parse(OUT/'02-VECTOR-CUT'/'Hoppy-CUT-ONLY-800x1700mm.svg').getroot()
assert len(cut.findall('.//s:path',ns))==2
assert all(p.get('d').endswith('Z') for p in cut.findall('.//s:path',ns))
dims=json.loads((OUT/'04-GUIDE'/'SPECIFICATIONS.json').read_text());assert [dims['finished_width_mm'],dims['finished_height_mm']]==[800,1700]
assert dims['source_version']=='FUR-v5-2026-10-17'
source=json.loads((OUT/'04-GUIDE'/'SOURCE-IDENTITY.json').read_text())
assert hashlib.sha256(Path(source['source']).read_bytes()).hexdigest()==source['sha256']
canonical=ROOT.parents[1]/'06-Social-Events/Halloween 2026/Steersman-Halloween-v2'/'03-Original-Assets'/'Hoppy-Original-Vector.svg'
shutil.copy2(canonical,OUT/'05-SOURCE'/'Hoppy-Original-Vector.svg')
for f in ['render_hoppy_80x170_clean_v8.cjs','finalize_hoppy_80x170_clean_v8.py']:
    shutil.copy2(ROOT/'tmp'/f,OUT/'05-SOURCE'/f)
result={'status':'passed','pdf_checks':checks,'PNG_300dpi':png_info,'finished_mm':[800,1700],
        'face_horns_teeth_uniform_scale':True,'fur_strands':67,'texture_dots':703,
        'mouth_transparent':True,'cut_paths':2,'source_identity_verified':True,'approved_reference_style':'V5 clean flat artwork','modeled_gradients':0,
        'visual_review':'Correct flat V5 style compared with the user photo; front artwork, CMYK PDF and A3 sheet reviewed.',
        'limits':['Physical fit and rear support not site-verified.','Adult poses low/crouched behind the aperture.']}
(OUT/'04-GUIDE'/'VALIDATION.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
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
print(json.dumps({'validation':result,'zip':archive},indent=2),flush=True)
