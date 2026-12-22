from pathlib import Path
from io import BytesIO
import json, hashlib, shutil, subprocess, zipfile
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.graphics import renderPDF
from svglib.svglib import svg2rlg
from pypdf import PdfReader, PdfWriter, Transformation
from pypdf.generic import RectangleObject, ContentStream, NameObject
from PIL import Image

ROOT = Path(__file__).resolve().parent
WORK = ROOT.parents[2]
SOURCE = WORK/'output/pdf/hard-soda-new-label-posters-2026-10-04/PDF/Steersman-Tropical-Punch-Hard-Soda.pdf'
LOGO = WORK/'output/pdf/weavers-tropical-punch-a5-75k/assets/Weavers-original.png'
ART = WORK/'output/pdf/hard-soda-new-label-posters-2026-10-04/artwork/Tropical-Punch.png'
BRAND = WORK/'Package to understand Steerman/New Logo and Font/Logo/Logotype/Vertical Version/SVG/1.Logotype_Vertical_Black.svg'
ASSETS = ROOT/'assets'
ASSETS.mkdir(exist_ok=True)
shutil.copy2(LOGO, ASSETS/'Weavers-original.png')
shutil.copy2(BRAND, ASSETS/'Steersman-original.svg')
FONT = WORK/'output/fonts/Bricolage/Bricolage/ttf/BricolageGrotesque-ExtraBold.ttf'
pdfmetrics.registerFont(TTFont('Bricolage', str(FONT)))
POPPLER = Path('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/poppler/Library/bin/pdftoppm.exe')
STEM = 'Weavers-Tropical-Punch-75k-A5-v4'
NAVY = '#052047'

def layer(bleed):
    stream = BytesIO()
    c = canvas.Canvas(stream, pagesize=((148+2*bleed)*mm,(210+2*bleed)*mm))
    c.translate(bleed*mm,bleed*mm)
    # Keep the original poster intact below; repeat only the text-free water
    # texture above it to fill the taller A5 page without a bottom band.
    c.saveState()
    clip=c.beginPath()
    clip.rect(-bleed*mm,185*mm,(148+2*bleed)*mm,(25+bleed)*mm)
    c.clipPath(clip,stroke=0,fill=0)
    c.setFillColor(HexColor('#9BEBF1'))
    c.rect(-bleed*mm,185*mm,(148+2*bleed)*mm,(25+bleed)*mm,stroke=0,fill=1)
    # Reflect the text-free top edge so the water texture meets exactly at y=185.
    c.translate(0,370*mm)
    c.scale(1,-1)
    c.drawImage(str(ART),0,0,width=148*mm,height=185*mm)
    c.restoreState()
    c.drawImage(str(ASSETS/'Weavers-original.png'),7.7*mm,(207.75-42*699/1015)*mm,width=42*mm,height=42*699/1015*mm)
    brand=svg2rlg(str(ASSETS/'Steersman-original.svg'))
    size=76*mm/brand.width
    brand.scale(size,size)
    # Align the optical centers of both brands on the same top row.
    renderPDF.draw(brand,c,64.3*mm,(198-76*142.21/554.36/2)*mm)
    c.setFillColor(HexColor(NAVY))
    c.setStrokeColor(HexColor('#BD9B52'))
    c.setLineWidth(0.4*mm)
    c.roundRect(109.3*mm,140.8*mm,31*mm,15*mm,2*mm,fill=1,stroke=1)
    c.setFillColor(HexColor('#FFFFFF'))
    c.setFont('Bricolage',28)
    c.drawCentredString(124.8*mm,145.1*mm,'75k')
    c.showPage(); c.save()
    stream.seek(0)
    return PdfReader(stream).pages[0]

outputs=[]
def original_without_small_header():
    reader=PdfReader(SOURCE)
    page=reader.pages[0]
    content=ContentStream(page.get_contents(),reader)
    removed=0
    ops=[]
    for operands,operator in content.operations:
        if operator==b'Tj' and str(operands[0])=='STEERSMAN BREWERY':
            removed+=1
            continue
        ops.append((operands,operator))
    assert removed==1,removed
    content.operations=ops
    page[NameObject('/Contents')]=content
    return page

for bleed in [0,3]:
    writer=PdfWriter()
    page=writer.add_blank_page((148+2*bleed)*mm,(210+2*bleed)*mm)
    if bleed:
        # A larger copy behind the trim supplies continuous full artwork to the outer bleed.
        back=original_without_small_header()
        s=(148+2*bleed)/128
        page.merge_transformed_page(back,Transformation().scale(s).translate(0,-bleed*mm))
    original=original_without_small_header()
    page.merge_transformed_page(original,Transformation().scale(148/128).translate(bleed*mm,bleed*mm))
    page.merge_page(layer(bleed))
    page.trimbox=RectangleObject([bleed*mm,bleed*mm,(148+bleed)*mm,(210+bleed)*mm])
    page.bleedbox=RectangleObject([0,0,(148+2*bleed)*mm,(210+2*bleed)*mm])
    writer.add_metadata({'/Title':'Weavers - Tropical Punch - 75k - A5 v4','/Author':'Steersman Brewery','/Subject':'Large official Steersman vector logo aligned with full-resolution Weavers logo on top; boxed 75k price beside the headline.'})
    name=STEM+('-3mm-Bleed' if bleed else '')+'.pdf'
    dest=ROOT/name
    writer.write(dest)
    reader=PdfReader(dest)
    assert len(reader.pages)==1
    checked=reader.pages[0]
    text=checked.extract_text()
    for value in ['TROPICAL','PUNCH','HARD SODA','6.9% ABV / 330 ML','BEST SERVED CHILLED','BOLD, FRUITY & TROPICAL.','75k']:
        assert value in text,value
    assert 'STEERSMAN BREWERY' not in text, 'Duplicate small header remains'
    assert abs(float(checked.trimbox.width)/mm-148)<0.001
    assert abs(float(checked.trimbox.height)/mm-210)<0.001
    outputs.append({'file':name,'media_mm':[round(float(checked.mediabox.width)/mm,4),round(float(checked.mediabox.height)/mm,4)],'trim_mm':[148,210],'bleed_mm':bleed,'text_verified':True})

pdf=ROOT/(STEM+'.pdf')
subprocess.run([str(POPPLER),'-singlefile','-png','-scale-to-x','986','-scale-to-y','1400',str(pdf),str(ROOT/'Preview')],check=True,capture_output=True)
subprocess.run([str(POPPLER),'-singlefile','-png','-r','600',str(pdf),str(ROOT/(STEM+'-600dpi'))],check=True,capture_output=True)
subprocess.run([str(POPPLER),'-singlefile','-png','-r','150',str(ROOT/(STEM+'-3mm-Bleed.pdf')),str(ASSETS/'Bleed-check')],check=True,capture_output=True)
png=ROOT/(STEM+'-600dpi.png')
im=Image.open(png)
assert im.size==(3497,4961),im.size
im.save(png,dpi=(600,600))

def image_hashes(pdf_path):
    p=PdfReader(pdf_path).pages[0]
    return [hashlib.sha256(v.get_object().get_data()).hexdigest() for v in p['/Resources']['/XObject'].values() if v.get_object().get('/Subtype')=='/Image']
assert set(image_hashes(SOURCE)).issubset(set(image_hashes(pdf))), 'Original image data changed'
assert hashlib.sha256(LOGO.read_bytes()).hexdigest()==hashlib.sha256((ASSETS/'Weavers-original.png').read_bytes()).hexdigest()
validation={'outputs':outputs,'png_px':list(im.size),'png_dpi':[600,600],'source_pdf':str(SOURCE),'source_image_streams_preserved':True,'logo_bytes_preserved':True,'steersman_svg_vector':True,'small_steersman_header_moved':True,'steersman_center_y_mm':198,'weavers_top_y_mm':207.75,'weavers_scale_increase_percent':44.8,'weavers_placed_width_mm':42,'weavers_source_px':[1015,699],'weavers_effective_ppi':round(1015/(42/25.4),1),'layout':'Large official Steersman vector logo on the top row beside the full-resolution Weavers logo, Weavers enlarged to 42 mm wide and top-aligned with Steersman. Original small STEERSMAN BREWERY header removed. 75k inside the existing navy box next to PUNCH. All other original text, can and fruit retained.','image_quality_note':'Original raster artwork is 1122 x 1402 px, about 193 ppi at the preserved A5 placement. Exporting at 600 dpi preserves sharp vector typography but does not invent raster detail. Weavers logo uses the supplied 1015 x 699 px source unchanged at about 614 ppi. No higher-quality Weavers source found in the supplied folders; existing source softness cannot be recovered by pixel enlargement.'}
(ROOT/'VALIDATION.json').write_text(json.dumps(validation,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'PRINT-NOTES.txt').write_text('TROPICAL PUNCH / WEAVERS / 75k\nFinished size: A5, 148 x 210 mm, portrait.\nPrint the standard PDF at Actual size / 100%.\nCommercial printer: use the 3 mm bleed PDF, media 154 x 216 mm, trim 148 x 210 mm.\nOfficial Steersman SVG rendered as vector paths, 76 mm wide, aligned beside the full-resolution Weavers logo. Original small STEERSMAN BREWERY header moved to this top-row logo.\nSupplied Weavers logo retained unchanged: 1015 x 699 px at 42 mm wide, about 614 ppi, no downsampling or JPEG recompression. No sharper original was found in supplied folders.\nOriginal can, fruit, other copy and vector fonts preserved. Price 75k is vector text.\nPNG: 3497 x 4961 pixels, 600 dpi. Native raster detail remains limited by the original source.\nColors: RGB. Ask the printer to convert through their chosen print profile.\n',encoding='utf-8')
(ROOT/'EDIT-NOTES.txt').write_text('Final edit specification: enlarge Weavers from 29 mm to 42 mm wide, keeping its top aligned with Steersman; use the official Steersman vector logo and full-resolution supplied Weavers source. Keep the existing boxed 75k price and A5 148 x 210 mm layout.\nMethod: native PDF composition with official SVG vector paths and Poppler render.\n',encoding='utf-8')
files=[pdf,ROOT/(STEM+'-3mm-Bleed.pdf'),png,ROOT/'Preview.png',ROOT/'PRINT-NOTES.txt',ROOT/'EDIT-NOTES.txt',ROOT/'VALIDATION.json']
hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
(ROOT/'SHA256.json').write_text(json.dumps(hashes,indent=2),encoding='utf-8')
files.append(ROOT/'SHA256.json')
archive=ROOT/(STEM+'-Pack.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for f in files:z.write(f,f.name)
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert len(z.namelist())==8
print(json.dumps({'pdf':str(pdf),'png':str(png),'preview':str(ROOT/'Preview.png'),'zip':str(archive),'checks':validation},ensure_ascii=True,indent=2))
