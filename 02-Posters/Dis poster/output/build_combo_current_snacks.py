from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED

ROOT=Path(__file__).resolve().parent.parent
code=(ROOT/'output/build_menu_october_2026.py').read_text().split("base(1,'COMBO SETS'")[0]
code=code.replace("ROOT/'output/menu-october-2026'","ROOT/'output/combo-current-snacks-a5'")
code=code.replace("'Steersman-October-2026-A5.pdf'","'Steersman-Combo-Current-Snacks-A5.pdf'")
exec(code)

rect(0,0,W,H,PAPER)
mark=svg2rlg(str(ROOT/'Package to understand Steerman/New Logo and Font/Logo/Logomark/SVG/3.Logomark_Anchor.svg'))
def faint(node):
 if hasattr(node,'fillOpacity'):node.fillOpacity=.05
 if hasattr(node,'strokeOpacity'):node.strokeOpacity=.05
 for ch in getattr(node,'contents',[]):faint(ch)
faint(mark)
mw=124;mh=mw*mark.height/mark.width
c.saveState();c.translate((W-mw)/2*mm,(H-109-mh/2)*mm);c.scale(mw*mm/mark.width,mw*mm/mark.width);renderPDF.draw(mark,c,0,0);c.restoreState()
c.setStrokeColor(HexColor(GOLD));c.setLineWidth(.25*mm);c.roundRect(4.5*mm,4.5*mm,139*mm,201*mm,2*mm,fill=0,stroke=1)
lw=105;lh=lw*LOGO.height/LOGO.width
c.saveState();c.translate((W-lw)/2*mm,(H-9-lh)*mm);c.scale(lw*mm/LOGO.width,lw*mm/LOGO.width);renderPDF.draw(LOGO,c,0,0);c.restoreState()
text('COMBO SETS',74,21,38,'Display',align='center',maxw=130)
text('GREAT BEER. GREAT BITES. BETTER TOGETHER.',74,36,7.2,'Bold',align='center')

combos=[
 ('SOLO COMBO','PERFECT FOR YOU','199K',['01 medium beer','Small Chicken Nuggets','Any 01 snack']),
 ('DOUBLE COMBO','MADE FOR TWO','315K',['02 medium beers','Medium Chicken Nuggets','Any 01 snack']),
 ('PARTY COMBO','MADE FOR FRIENDS','585K',['04 medium beers','Large Chicken Nuggets','Any 02 snacks']),
 ('ULTIMATE FEAST COMBO','FOR THE ULTIMATE EXPERIENCE','995K',['04 medium beers','Large Chicken Nuggets','Sausage platter + Any 02 snacks'])]
for i,(title,strap,price,items) in enumerate(combos):
 x=9+(i%2)*67;y=42+(i//2)*54
 if i==0:photo('Main - Fried Karaage - Teaser',x,y,63,29)
 elif i in [1,2]:photo('Main - Fried Karaage - Feaster',x,y,63,29)
 else:
  photo('Main - Fried Karaage - Feaster',x,y+1,29,28)
  photo('Main - Sausage Platter',x+29,y+1,34,28)
 text(title,x,y+30,11.6,'Display',maxw=63)
 text(strap,x,y+35.2,6.1,'Semi',maxw=63)
 line(x,y+39,63)
 text(price,x,y+41,22,'Display',GOLD)
 for j,t in enumerate(items):text(t,x+25,y+41+j*3.4,6.9,'Body',maxw=38)
line(9,94,130)
text('CHOOSE YOUR SNACK(S)',74,150,10.8,'Display',align='center')
snacks=['Edamame','Elote Corn Ribs','Hummus & Vegetables','Mozzarella Sticks','Potato Fries','Salsa & Chips','Smoked String Cheese','Tater Tots']
for i,name in enumerate(snacks):
 x=9+(i%4)*33.5;y=155+(i//4)*19
 photo('Snack - '+name,x,y,29.5,12)
 labels={'Hummus & Vegetables':['Hummus &','Vegetables'],'Smoked String Cheese':['Smoked String','Cheese'],'Mozzarella Sticks':['Mozzarella','Sticks']}.get(name,[name])
 for j,t in enumerate(labels):text(t,x+14.75,y+12.8+j*2.7,6.6,'Semi',align='center',maxw=30)
rect(7,193,134,8.5,NAVY)
text('DAILY HAPPY HOUR  |  6:00PM - 8:00PM',74,194,8,'Bold',PAPER,align='center')
text('15% OFF ALL MEDIUM OR LARGE BREWS',74,198,7.5,'Bold','#EAC66A',align='center')
text('NOT TO BE COMBINED WITH OTHER OFFERS OR PROMOTIONS.',74,203,5.8,'Body',align='center',maxw=131)
c.showPage();c.save()

r=PdfReader(PDF);assert len(r.pages)==1
copy=r.pages[0].extract_text();normalized=' '.join(copy.split())
for t in [x[0] for x in combos]+[x[2] for x in combos]+snacks+['Small Chicken Nuggets','Medium Chicken Nuggets','Large Chicken Nuggets','Sausage platter + Any 02 snacks','15% OFF']:assert t in normalized,t
for t in ['Smashed Taco','Kimchi','Curry Puffs','Carrots & Celery']:assert t not in copy,t
assert len(used)==11 and all('Smashed Taco' not in x for x in used)
(OUT/'verified-copy.txt').write_text(copy,encoding='utf-8')
(OUT/'photo-manifest.json').write_text(json.dumps(placements,indent=2),encoding='utf-8')
doc=pdfium.PdfDocument(str(PDF));p=doc[0]
p.render(scale=600/72).to_pil().save(OUT/'Steersman-Combo-Current-Snacks-A5-600dpi.png',dpi=(600,600))
p.render(scale=1400/p.get_width()).to_pil().save(OUT/'preview.png')
(OUT/'README.txt').write_text('Single A5 menu: only four combo sets and eight current snacks. Prices, ingredient copy, beer counts and promotion follow the supplied reference image. New real food photos come directly from the October folder. No old AI food or beer-glass imagery used. The new folder has no beer photograph; included beer counts are stated in the combo text. Teaser photo illustrates Solo, Feaster illustrates Double and Party and the chicken part of Ultimate; original source food quantity is not digitally changed. The supplied reference names Chicken Nuggets are retained verbatim. No standalone mains, invented prices, or retired snacks. Flat cream background, original vector logo and 5% watermark, embedded brand fonts. Exact A5 trim, no bleed. 600 dpi PNG.',encoding='utf-8')
print('Verified 1 A5 page, 4 exact combo prices, 8 current snacks, original real photos.',flush=True)
