from pathlib import Path
from PIL import Image, ImageChops
from pypdf import PdfReader
import json, math

root=Path(r'C:\Users\quanp\Downloads\CODEX WORKSPACE\Steerman\02-Posters\Dis poster')
old=root/'output/pdf/murphys-steersman-hard-soda-a5-glasses/Murphys-Steersman-Hard-Soda-Menu-A5-Glasses.pdf'
new=root/'output/pdf/murphys-steersman-hard-soda-a5-serving/Murphys-Steersman-Hard-Soda-Menu-A5-Serving.pdf'
tmp=root/'tmp/pdfs/murphys-steersman-hard-soda-a5-serving'
def text_geometry(path):
    reader=PdfReader(path)
    spans=[]
    def visit(text,cm,tm,font,size):
        if text.strip():
            spans.append([text,tuple(round(v,6) for v in cm),tuple(round(v,6) for v in tm),str(font.get('/BaseFont')),round(size,6)])
    reader.pages[0].extract_text(visitor_text=visit)
    return spans
assert text_geometry(old)==text_geometry(new),'Text or typography geometry changed'
before=Image.open(root/'tmp/pdfs/murphys-steersman-hard-soda-a5-glasses/after-300dpi.png').convert('RGB')
after=Image.open(tmp/'after-300dpi.png').convert('RGB')
assert before.size==after.size
diff=ImageChops.difference(before,after)
scale=300/25.4
left=math.floor(17*scale)-2
right=math.ceil(131*scale)+2
top=math.floor(73*scale)-2
bottom=math.ceil(133*scale)+2
regions={'header':(0,0,before.width,top),'descriptions_and_prices':(0,bottom,before.width,before.height),'left_frame':(0,top,left,bottom),'right_frame':(right,top,before.width,bottom)}
for label,box in regions.items():
    assert diff.crop(box).getbbox() is None, f'Unexpected visual change in {label}'
png=root/'output/pdf/murphys-steersman-hard-soda-a5-serving/Murphys-Steersman-Hard-Soda-Menu-A5-Serving-600dpi.png'
im=Image.open(png)
im.load()
assert im.size==(3497,4961)
assert abs(im.info['dpi'][0]-600)<.1
report={'text_and_font_positions':'identical','pixels_outside_product_hero':'identical at 300 dpi','hero_diff_bbox_px':diff.getbbox(),'600dpi_png':list(im.size),'two_glasses':'visually reviewed, each full tall glass beside its can, decor at outer corners'}
(tmp/'preservation-check.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report,indent=2))
