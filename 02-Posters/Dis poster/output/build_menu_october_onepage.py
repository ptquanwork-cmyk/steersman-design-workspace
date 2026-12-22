from pathlib import Path
import json
from zipfile import ZipFile, ZIP_DEFLATED

ROOT=Path(__file__).resolve().parent.parent
source=(ROOT/'output/build_menu_october_2026.py').read_text()
prefix=source.split("base(1,'COMBO SETS'")[0]
prefix=prefix.replace("ROOT/'output/menu-october-2026'","ROOT/'output/menu-october-2026-onepage'")
prefix=prefix.replace("'Steersman-October-2026-A5.pdf'","'Steersman-October-2026-One-Page-A5.pdf'")
exec(prefix)

rect(0,0,W,H,PAPER)
c.setStrokeColor(HexColor(GOLD));c.setLineWidth(.25*mm)
c.roundRect(4.5*mm,4.5*mm,139*mm,201*mm,2*mm,fill=0,stroke=1)
lw=111;lh=lw*LOGO.height/LOGO.width
c.saveState();c.translate((W-lw)/2*mm,(H-9-lh)*mm);c.scale(lw*mm/LOGO.width,lw*mm/LOGO.width);renderPDF.draw(LOGO,c,0,0);c.restoreState()
text('FOOD MENU',74,20,22,'Display',align='center')

def section(label,y):
 width=pdfmetrics.stringWidth(label,'Display',9)/mm
 gap=3
 line(9,y+1.5,(130-width)/2-gap)
 line(74+width/2+gap,y+1.5,(130-width)/2-gap)
 text(label,74,y,9,'Display',align='center')

section('FRIED KARAAGE',32)
for i,variant in enumerate(['Teaser','Feaster']):
 x=9+i*67
 photo('Main - Fried Karaage - '+variant,x,37,63,24)
 text(variant,x+31.5,62,8.1,'Semi',align='center')

section('SAUSAGES',70)
sausages=[('Sausage|Platter','Main - Sausage Platter'),('Traditional|Sausage','Main - Traditional Sausage'),('Smoked|Sausages','Main - Smoked Sausages'),('Spiced|Sausages','Main - Spiced Sausages')]
for i,(label,stem) in enumerate(sausages):
 x=9+i*33.5
 photo(stem,x,75,29.5,18)
 for j,t in enumerate(label.split('|')):text(t,x+14.75,95+j*3,7.0,'Semi',align='center',maxw=30)

section('SMASHED TACOS',105)
for i,variant in enumerate(['Banh Mi','Cheeseburger','Mexi-Cali Blend','Mozzarella Marinara']):
 x=9+i*33.5
 photo('Main - Smashed Taco - '+variant,x,110,29.5,18)
 labels=variant.split(' ') if variant=='Mozzarella Marinara' else [variant]
 for j,t in enumerate(labels):text(t,x+14.75,130+j*3,7.0,'Semi',align='center',maxw=31)

section('SNACKS',141)
snacks=['Edamame','Elote Corn Ribs','Hummus & Vegetables','Mozzarella Sticks','Potato Fries','Salsa & Chips','Smoked String Cheese','Tater Tots']
for i,name in enumerate(snacks):
 x=9+(i%4)*33.5;y=146+(i//4)*28
 photo('Snack - '+name,x,y,29.5,17)
 labels={'Hummus & Vegetables':['Hummus &','Vegetables'],'Smoked String Cheese':['Smoked String','Cheese'],'Mozzarella Sticks':['Mozzarella','Sticks']}.get(name,[name])
 for j,t in enumerate(labels):text(t,x+14.75,y+18.4+j*3,7.0,'Semi',align='center',maxw=31)
text('STEERSMAN BREWERY  /  OCTOBER 2026',74,201,6,'Semi',MUTED,align='center')
c.showPage();c.save()

expected={f.stem for f in SRC.glob('*.png')}
assert used==expected and len(used)==18
assert len(placements)==18
r=PdfReader(PDF);assert len(r.pages)==1
page=r.pages[0]
assert abs(float(page.mediabox.width)/mm-148)<.01
assert abs(float(page.mediabox.height)/mm-210)<.01
copy=page.extract_text();normalized=' '.join(copy.split())
for term in snacks+['Teaser','Feaster','Platter','Traditional','Smoked','Spiced','Banh Mi','Cheeseburger','Mexi-Cali Blend','Mozzarella Marinara']:assert term in normalized,term
for term in ['199K','315K','585K','995K','SOLO COMBO','HAPPY HOUR']:assert term not in copy
assert min(x['effective_ppi'] for x in placements)>600
(OUT/'verified-copy.txt').write_text(copy,encoding='utf-8')
(OUT/'photo-manifest.json').write_text(json.dumps({'source_folder':str(SRC),'product_count':18,'page_count':1,'placements':placements},indent=2),encoding='utf-8')
doc=pdfium.PdfDocument(str(PDF));p=doc[0]
im=p.render(scale=600/72).to_pil();im.save(OUT/'Steersman-October-2026-One-Page-A5-600dpi.png',dpi=(600,600))
p.render(scale=1400/p.get_width()).to_pil().save(OUT/'preview.png')
(OUT/'README.txt').write_text('One A5 page, 148 x 210 mm. All 18 final products from the October folder used exactly once. Real supplied photos; no generated imagery or added grain. Original source pixels retained, trimming only transparent margins. Original vector logo and embedded brand fonts. No prices appear because the only prices previously supplied belong to four combo sets, not these individual products. No combo prices have been reassigned to individual foods. PNG rendered at 600 dpi; PDF retains vector text and logo. Trim size, no bleed.',encoding='utf-8')
print('Verified: 1 A5 page; 18/18 final products; PNG',im.size,'; minimum effective photo PPI',min(x['effective_ppi'] for x in placements),flush=True)
