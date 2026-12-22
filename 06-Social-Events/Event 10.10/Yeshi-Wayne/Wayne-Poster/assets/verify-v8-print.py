from pathlib import Path
import hashlib, json
from PIL import Image
from pypdf import PdfReader
import pypdf.filters

# Trusted, locally generated 300-dpi poster image has 155 MB of decoded RGB.
pypdf.filters.ZLIB_MAX_OUTPUT_LENGTH = 200_000_000

root = Path(__file__).resolve().parent.parent
out = root / 'V8-Print-54.5x74.5cm'
spec = json.loads((out/'print-specification.json').read_text(encoding='utf-8'))
source = Path(spec['approvedSource'])
assert hashlib.sha256(source.read_bytes()).hexdigest() == spec['approvedSourceSHA256']
art = Image.open(out/'assets/V8-Approved-Art-300dpi.png').convert('RGB')
art_bytes = art.tobytes()
art_hash = hashlib.sha256(art_bytes).hexdigest()
trim = Image.open(out/'Wayne-V8-PRINT-54.5x74.5cm-300dpi.png')
assert list(trim.size) == spec['rasterSize']
assert abs(trim.info['dpi'][0]-300) < .1
top = spec['rasterPadding'][0]
assert hashlib.sha256(trim.crop((0, top, art.width, top+art.height)).convert('RGB').tobytes()).hexdigest() == art_hash
assert trim.getpixel((trim.width//2, 0))[:3] == (255,246,220)
assert trim.getpixel((trim.width//2, trim.height-1))[:3] == (255,246,220)

results = []
pt_to_mm = 25.4/72
for bleed in (False,True):
    name = 'Wayne-V8-PRINT-54.5x74.5cm' + ('-BLEED-3mm' if bleed else '') + '.pdf'
    reader = PdfReader(out/name)
    assert len(reader.pages) == 1
    page = reader.pages[0]
    media = [float(v)*pt_to_mm for v in page.mediabox]
    tbox = [float(v)*pt_to_mm for v in page.trimbox]
    size = [media[2]-media[0],media[3]-media[1]]
    expected = [551,751] if bleed else [545,745]
    assert all(abs(a-b)<.001 for a,b in zip(size,expected))
    assert abs((tbox[2]-tbox[0])-545)<.001
    assert abs((tbox[3]-tbox[1])-745)<.001
    if bleed:
        assert abs(tbox[0]-3)<.001 and abs(tbox[1]-3)<.001
    matches = 0
    for _, item in page['/Resources']['/XObject'].items():
        obj=item.get_object()
        if obj.get('/Subtype')=='/Image' and obj.get('/Width')==art.width and obj.get('/Height')==art.height:
            assert hashlib.sha256(obj.get_data()).hexdigest() == art_hash
            matches+=1
    assert matches == 1
    results.append({'file':name,'mediaSizeMM':size,'trimBoxMM':tbox,'embeddedApprovedImagePixelsUnchanged':True})
report={'approvedSourceUnchanged':True,'rasterDPI':trim.info['dpi'],'rasterSize':list(trim.size),'approvedImageFullyContained':True,'crop':False,'retouch':False,'artworkPlacementMM':{'x':0,'y':31.875,'width':545,'height':681.25},'pdfChecks':results}
(out/'verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report,indent=2))
