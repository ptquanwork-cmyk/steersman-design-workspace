from pathlib import Path
import json, subprocess
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from PIL import Image
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parent
FONT=ROOT.parents[2]/'output/fonts'
pdfmetrics.registerFont(TTFont('Bricolage',str(FONT/'Bricolage/Bricolage/ttf/BricolageGrotesque-ExtraBold.ttf')))
pdfmetrics.registerFont(TTFont('Commissioner',str(FONT/'Commissioner/Commissioner.012/fonts/static/ttfs/Commissioner-Bold.ttf')))
POPPLER=Path(r'C:\Users\quanp\.cache\codex-runtimes\codex-primary-runtime\dependencies\native\poppler\Library\bin\pdftoppm.exe')
ITEMS=json.loads((ROOT/'PROMPTS.json').read_text(encoding='utf-8'))['jobs']

def fitted(c,value,x,y,width,max_size,font='Bricolage'):
    size=min(max_size,width/pdfmetrics.stringWidth(value,font,1))
    c.setFont(font,size)
    c.drawString(x,y,value)
    return size

results=[]
for j in ITEMS:
    slug=j['slug']
    art=ROOT/'artwork'/f'{slug}.png'
    pdf=ROOT/'PDF'/f'Steersman-{slug}-Craft-Beer.pdf'
    c=canvas.Canvas(str(pdf),pagesize=(128*mm,160*mm),pageCompression=1)
    c.setTitle(f'Steersman {slug.replace("-"," ")} Craft Beer')
    c.setAuthor('Steersman')
    c.saveState()
    c.scale(128*mm/1000,160*mm/1250)
    c.drawImage(str(art),0,0,1000,1250)
    c.setFillColor(HexColor('#111111'))
    c.setFont('Commissioner',18)
    c.drawString(52,1203,'STEERSMAN BREWERY')
    c.drawRightString(948,1203,'CRAFT BEER / 330 ML')
    fitted(c,j['title'][0],48,1070,510,149)
    fitted(c,j['title'][1],48,945,510,149)
    c.setFont('Commissioner',24)
    c.drawString(52,900,j['style'])
    c.saveState()
    c.translate(125,590)
    c.rotate(90)
    fitted(c,'CRAFT BEER',0,0,270,85)
    c.restoreState()
    c.saveState()
    c.setFillColor(HexColor('#FFFDF6'))
    c.setFillAlpha(0.82)
    c.rect(0,0,1000,130,stroke=0,fill=1)
    c.restoreState()
    c.setLineWidth(1.6)
    c.line(52,130,948,130)
    c.setFont('Commissioner',31)
    c.drawString(52,82,f"{j['abv']} ABV / 330 ML")
    c.setFont('Commissioner',23)
    c.drawRightString(948,86,'BEST SERVED CHILLED')
    c.setFont('Commissioner',18)
    c.drawString(52,43,j['tasting'])
    c.restoreState()
    c.showPage();c.save()
    png=ROOT/'PNG'/f'Steersman-{slug}-2400x3000'
    subprocess.run([str(POPPLER),'-singlefile','-png','-scale-to-x','2400','-scale-to-y','3000',str(pdf),str(png)],check=True,capture_output=True)
    subprocess.run([str(POPPLER),'-singlefile','-png','-scale-to-x','800','-scale-to-y','1000',str(pdf),str(ROOT/'preview'/slug)],check=True,capture_output=True)
    reader=PdfReader(str(pdf));page=reader.pages[0];text=page.extract_text()
    assert len(reader.pages)==1 and j['abv'] in text and '330 ML' in text and 'CRAFT BEER' in text
    assert j['style'] in text and all(t in text for t in j['title'])
    assert abs(float(page.mediabox.width)/(128*mm)-1)<0.001
    assert Image.open(png.with_suffix('.png')).size==(2400,3000)
    fonts=[]
    for value in page['/Resources']['/Font'].values():
        font=value.get_object();name=str(font.get('/BaseFont'))
        if 'Bricolage' in name or 'Commissioner' in name:
            desc=font['/FontDescriptor'].get_object()
            assert '/FontFile2' in desc
            fonts.append(name)
    assert len(fonts)==2
    source_size=Image.open(art).size
    results.append({'product':slug,'abv':j['abv'],'ml':330,'style':j['style'],'source_artwork_px':source_size,'png_export_px':[2400,3000],'pdf_size_mm':[128,160],'image_ppi_at_pdf_size':round(source_size[0]/(128/25.4),1),'embedded_fonts':fonts,'pdf_text':text})

review=ROOT/'preview'/'review-sheet.pdf'
c=canvas.Canvas(str(review),pagesize=(800,1000))
for i,j in enumerate(ITEMS):
    c.drawImage(str(ROOT/'preview'/f"{j['slug']}.png"),(i%2)*400,(1-i//2)*500,400,500)
c.showPage();c.save()
subprocess.run([str(POPPLER),'-singlefile','-png','-scale-to-x','1600','-scale-to-y','2000',str(review),str(ROOT/'Preview-4-Craft-Beers')],check=True,capture_output=True)
(ROOT/'VALIDATION.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(results,ensure_ascii=False,indent=2))
