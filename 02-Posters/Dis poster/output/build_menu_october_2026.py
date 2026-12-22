from pathlib import Path
import json, hashlib, math, io
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics import renderPDF
from svglib.svglib import svg2rlg
from pypdf import PdfReader
import pypdfium2 as pdfium

ROOT=Path(__file__).resolve().parent.parent
SRC=Path('C:/Users/quanp/Downloads/Menu - 2026 October/Menu - 2026 October')
OUT=ROOT/'output/menu-october-2026'; OUT.mkdir(exist_ok=True)
FONT=ROOT/'output/assets/fonts'
for name,file in [('Display','BricolageGrotesque-ExtraBold.ttf'),('Semi','BricolageGrotesque-SemiBold.ttf'),('Body','Commissioner-Regular.ttf'),('Bold','Commissioner-Bold.ttf')]:
 pdfmetrics.registerFont(TTFont(name,str(FONT/file)))
LOGO=svg2rlg(str(ROOT/'Package to understand Steerman/New Logo and Font/Logo/Logotype/Horizontal Version/SVG/3.Logotype_Horizontal_Anchor.svg'))
W,H=148,210; NAVY='#061F2D'; GOLD='#9C741F'; PAPER='#FBF7ED'; MUTED='#58656A'
PDF=OUT/'Steersman-October-2026-A5.pdf'
c=canvas.Canvas(str(PDF),pagesize=(W*mm,H*mm),pageCompression=1)
c.setTitle('Steersman Brewery | October 2026 | A5 Menu')
c.setAuthor('Steersman Brewery')
placements=[]; used=set(); cache={}

def rect(x,y,w,h,color):
 c.setFillColor(HexColor(color)); c.rect(x*mm,(H-y-h)*mm,w*mm,h*mm,stroke=0,fill=1)
def line(x,y,w,color=GOLD):
 c.setStrokeColor(HexColor(color));c.setLineWidth(.22*mm);c.line(x*mm,(H-y)*mm,(x+w)*mm,(H-y)*mm)
def text(t,x,y,size=8,font='Body',color=NAVY,align='left',maxw=None):
 if maxw:
  while pdfmetrics.stringWidth(t,font,size)>maxw*mm:size-=.1
 assert size>=5.8,(t,size)
 c.setFillColor(HexColor(color));c.setFont(font,size)
 {'left':c.drawString,'center':c.drawCentredString,'right':c.drawRightString}[align](x*mm,(H-y)*mm-size*.82,t)
def photo(stem,x,y,w,h):
 used.add(stem)
 if stem not in cache:
  im=Image.open(SRC/(stem+'.png')).convert('RGBA')
  box=im.getbbox();im=im.crop(box)
  # Remove transparent canvas margins only; all visible source pixels unchanged.
  cache[stem]=(ImageReader(im),im.size,box)
 reader,(iw,ih),box=cache[stem];s=min(w/iw,h/ih);dw,dh=iw*s,ih*s
 c.drawImage(reader,(x+(w-dw)/2)*mm,(H-y-(h+dh)/2)*mm,dw*mm,dh*mm,mask='auto')
 placements.append({'source':stem+'.png','visible_pixels':[iw,ih],'display_mm':[round(dw,3),round(dh,3)],'effective_ppi':round(iw/(dw/25.4),1),'source_alpha_bounds':box})
def base(page,title,kicker):
 rect(0,0,W,H,PAPER)
 c.setStrokeColor(HexColor(GOLD));c.setLineWidth(.25*mm);c.roundRect(4.5*mm,4.5*mm,139*mm,201*mm,2*mm,fill=0,stroke=1)
 lw=105;lh=lw*LOGO.height/LOGO.width
 c.saveState();c.translate((W-lw)/2*mm,(H-9-lh)*mm);c.scale(lw*mm/LOGO.width,lw*mm/LOGO.width);renderPDF.draw(LOGO,c,0,0);c.restoreState()
 text(title,W/2,22,31,'Display',align='center',maxw=128)
 text(kicker,W/2,36,7.3,'Semi',MUTED,align='center',maxw=129)
 line(9,42,130)
 text(f'OCTOBER 2026  /  {page:02}',W/2,201,6,'Semi',MUTED,align='center')

base(1,'COMBO SETS','GREAT BEER. GREAT BITES. BETTER TOGETHER.')
combos=[
 ('SOLO COMBO','PERFECT FOR YOU','199K',['01 medium beer','Small Fried Karaage + Any 01 snack'],['Main - Fried Karaage - Teaser']),
 ('DOUBLE COMBO','MADE FOR TWO','315K',['02 medium beers','Medium Fried Karaage + Any 01 snack'],['Main - Fried Karaage - Feaster']),
 ('PARTY COMBO','MADE FOR FRIENDS','585K',['04 medium beers','Large Fried Karaage + Any 02 snacks'],['Main - Fried Karaage - Feaster']),
 ('ULTIMATE FEAST COMBO','FOR THE ULTIMATE EXPERIENCE','995K',['04 medium beers + Large Fried Karaage','Sausage Platter + Any 02 snacks'],['Main - Fried Karaage - Feaster','Main - Sausage Platter'])]
for i,(name,strap,price,ingredients,photos) in enumerate(combos):
 x=9+(i%2)*67;y=46+(i//2)*48;cw=63
 if len(photos)==1:photo(photos[0],x,y,cw,25)
 else:
  photo(photos[0],x,y+1,29,24);photo(photos[1],x+29,y+1,34,24)
 text(name,x,y+26,10.3,'Display',maxw=cw)
 text(price,x+cw,y+31,15,'Display',GOLD,align='right')
 text(strap,x,y+31.5,5.9,'Semi',MUTED,maxw=43)
 text(ingredients[0],x,y+38,6.9,'Body',maxw=cw)
 text(ingredients[1],x,y+41.6,6.9,'Body',maxw=cw)
line(9,92,130)
text('CHOOSE YOUR SNACK(S)',74,142,11,'Display',align='center')
snacks=['Edamame','Elote Corn Ribs','Hummus & Vegetables','Mozzarella Sticks','Potato Fries','Salsa & Chips','Smoked String Cheese','Tater Tots']
for i,name in enumerate(snacks):
 x=9+(i%4)*33.5;y=149+(i//4)*19
 photo('Snack - '+name,x,y,29.5,12.6)
 labels={'Hummus & Vegetables':['Hummus &','Vegetables'],'Smoked String Cheese':['Smoked String','Cheese'],'Mozzarella Sticks':['Mozzarella','Sticks']}.get(name,[name])
 for j,t in enumerate(labels):text(t,x+14.75,y+13.3+j*2.6,6.2,'Semi',align='center',maxw=30)
rect(9,188.4,130,8.4,NAVY)
text('DAILY HAPPY HOUR  |  6:00PM - 8:00PM  |  15% OFF',74,189.4,7.8,'Bold',PAPER,align='center')
text('ALL MEDIUM OR LARGE BREWS',74,193.2,6.2,'Semi','#F1CE77',align='center')
text('Not to be combined with other offers or promotions.',74,197.5,5.8,'Body',MUTED,align='center')
c.showPage()

base(2,'FOOD MENU','MAINS  /  SMASHED TACOS  /  SAUSAGES')
mains=[
 ('Fried Karaage','Teaser','Main - Fried Karaage - Teaser'),
 ('Fried Karaage','Feaster','Main - Fried Karaage - Feaster'),
 ('Sausage Platter','','Main - Sausage Platter'),
 ('Traditional Sausage','','Main - Traditional Sausage'),
 ('Smoked Sausages','','Main - Smoked Sausages'),
 ('Spiced Sausages','','Main - Spiced Sausages'),
 ('Smashed Taco','Banh Mi','Main - Smashed Taco - Banh Mi'),
 ('Smashed Taco','Cheeseburger','Main - Smashed Taco - Cheeseburger'),
 ('Smashed Taco','Mexi-Cali Blend','Main - Smashed Taco - Mexi-Cali Blend'),
 ('Smashed Taco','Mozzarella Marinara','Main - Smashed Taco - Mozzarella Marinara')]
for i,(title,sub,stem) in enumerate(mains):
 x=9+(i%2)*67;y=46+(i//2)*30.5
 photo(stem,x,y,63,21)
 text(title,x+31.5,y+21.5,8.3,'Semi',align='center',maxw=62)
 if sub:text(sub,x+31.5,y+25.3,7,'Body',MUTED,align='center',maxw=62)
 if i%2==1 and i<8:line(9,y+29.4,130,'#DFD3B8')
c.showPage();c.save()

# Verify source coverage and extractable typeset copy before rendering.
expected={f.stem for f in SRC.glob('*.png')}
assert used==expected,{'missing':list(expected-used),'extra':list(used-expected)}
pdf=PdfReader(PDF);assert len(pdf.pages)==2
for page in pdf.pages:assert abs(float(page.mediabox.width)/mm-W)<.01 and abs(float(page.mediabox.height)/mm-H)<.01
copy='\n'.join(p.extract_text() for p in pdf.pages)
normalized=' '.join(copy.split())
for term in ['199K','315K','585K','995K']+snacks+[x[1] for x in mains if x[1]]:assert term in normalized,term
assert min(p['effective_ppi'] for p in placements)>=600
(OUT/'verified-copy.txt').write_text(copy,encoding='utf-8')
(OUT/'photo-manifest.json').write_text(json.dumps({'source_folder':str(SRC),'sources':[{'file':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'pixels':Image.open(f).size} for f in sorted(SRC.glob('*.png'))],'placements':placements,'source_count':len(used),'minimum_effective_ppi':min(p['effective_ppi'] for p in placements)},indent=2),encoding='utf-8')
doc=pdfium.PdfDocument(str(PDF))
for i,page in enumerate(doc):
 im=page.render(scale=600/72).to_pil()
 assert im.size==(3497,4961) or im.size==(3496,4961),im.size
 im.save(OUT/f'Steersman-October-A5-{i+1:02}-600dpi.png',dpi=(600,600))
 prev=page.render(scale=1100/page.get_width()).to_pil();prev.save(OUT/f'preview-{i+1:02}.png')
 print(f'Page {i+1}: {im.size}',flush=True)
print('All 18 photos used; original pixels retained; no added noise. Minimum photo ppi:',min(p['effective_ppi'] for p in placements),flush=True)
