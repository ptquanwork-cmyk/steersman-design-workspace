from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
code=(ROOT/'output/build_combo_current_snacks.py').read_text()
code=code.replace("output/combo-current-snacks-a5", "output/combo-current-snacks-real-beers")
code=code.replace('Steersman-Combo-Current-Snacks-A5','Steersman-Combo-Current-Snacks-Real-Beers-A5')
insert="""
# Real source photo crops, clipped with vector Bezier outlines in the PDF.
# No AI redrawing, color conversion, retouching, mirroring or invented logo details.
beer_readers={}
beer_placements=[]
def beer(kind,x,y,h):
 if kind not in beer_readers:
  f=ROOT/'output/beer-glass-reference'/('peach-detail.png' if kind=='peach' else 'left-glass-inspect.png')
  im=Image.open(f);beer_readers[kind]=(ImageReader(im),im.size)
 reader,(iw,ih)=beer_readers[kind];w=h*iw/ih
 c.saveState();c.translate(x*mm,(H-y-h)*mm);c.scale(w*mm/iw,h*mm/ih)
 path=c.beginPath()
 def M(xp,yp):path.moveTo(xp,ih-yp)
 def L(xp,yp):path.lineTo(xp,ih-yp)
 def B(a,b,d,e,f,g):path.curveTo(a,ih-b,d,ih-e,f,ih-g)
 if kind=='peach':
  M(133,100)
  B(150,29,415,21,654,76)
  B(799,111,846,155,805,210)
  B(786,369,765,670,758,950)
  B(760,1123,717,1300,681,1382)
  B(655,1458,498,1469,341,1448)
  B(195,1427,124,1394,99,1333)
  B(49,1218,36,1105,43,977)
  B(60,730,76,550,95,371)
  B(107,264,119,166,133,100)
 else:
  M(82,369)
  B(82,260,449,126,725,145)
  B(899,152,1014,202,1019,266)
  B(1030,307,1010,330,1000,350)
  B(1040,551,1106,831,1181,1072)
  B(1225,1195,1284,1339,1270,1458)
  B(1267,1582,1253,1638,1200,1694)
  B(1114,1779,890,1835,718,1814)
  B(579,1795,510,1752,473,1681)
  B(437,1633,404,1554,385,1477)
  B(310,1326,264,1141,226,978)
  B(171,745,125,555,99,453)
  B(85,422,82,394,82,369)
 path.close();c.clipPath(path,stroke=0,fill=0)
 c.drawImage(reader,0,0,iw,ih)
 c.restoreState()
 beer_placements.append({'kind':kind,'x':x,'y':y,'height_mm':h,'effective_ppi':round(ih/(h/25.4))})

def combo_photo(i,x,y):
 # All alterations stay inside the pre-existing 63 x 29 mm combo photo area.
 if i==0:
  beer('peach',x+39,y,27)
  photo('Main - Fried Karaage - Teaser',x,y+7,45,22)
 elif i==1:
  beer('pale',x+37,y,18)
  beer('peach',x+50,y,18)
  photo('Main - Fried Karaage - Feaster',x,y+7,47,22)
 else:
  for j,kind in enumerate(['pale','peach','pale','peach']):beer(kind,x+2+j*15.5,y,17 if i==2 else 20)
  if i==2:photo('Main - Fried Karaage - Feaster',x+2,y+10,59,19)
  else:
   photo('Main - Fried Karaage - Feaster',x,y+16,29,13)
   photo('Main - Sausage Platter',x+29,y+16,34,13)
"""
code=code.replace("combos=[",insert+"\ncombos=[",1)
start=code.index(" if i==0:photo(")
end=code.index(" text(title,x,y+30",start)
code=code[:start]+" combo_photo(i,x,y)\n"+code[end:]
code=code.replace("print('Verified 1 A5 page, 4 exact combo prices, 8 current snacks, original real photos.',flush=True)","print('Rendered real glasses menu',flush=True)")
exec(compile(code,str(__file__),'exec'))

assert len(beer_placements)==11
assert [sum(p['y']==42 for p in beer_placements if p['x']<76),sum(p['y']==42 for p in beer_placements if p['x']>=76),sum(p['y']==96 for p in beer_placements if p['x']<76),sum(p['y']==96 for p in beer_placements if p['x']>=76)]==[1,2,4,4]
assert copy==(ROOT/'output/combo-current-snacks-a5/verified-copy.txt').read_text(encoding='utf-8')
old=json.loads((ROOT/'output/combo-current-snacks-a5/photo-manifest.json').read_text())
assert json.dumps([p for p in placements if p['source'].startswith('Snack - ')],sort_keys=True)==json.dumps([p for p in old if p['source'].startswith('Snack - ')],sort_keys=True)
(OUT/'beer-placements.json').write_text(json.dumps(beer_placements,indent=2),encoding='utf-8')
(OUT/'README.txt').write_text('Same A5 combo menu, prices, text, 8 October snack photos, fonts, frame and 5% watermark. Added 11 glasses (1/2/4/4) as vector-clipped real source photographs: peach glass from Menu/Double Combo.JPG and pale glass from the embedded JPEG preview of Menu/Party Combo.CR3. No illustration, AI redrawing, font reconstruction or generative changes to the glass graphics. Each crop is reused at small menu size. New food photos are fitted within the original combo-photo areas to accommodate drinks. Original scene color/reflection inside the glasses is retained; fine detail is limited by the original camera focus. Minimum glass placement effective resolution: '+str(min(x['effective_ppi'] for x in beer_placements))+' ppi. 600 dpi PNG; vector-text PDF; exact A5 trim, no bleed.',encoding='utf-8')
with ZipFile(OUT/'Steersman-Combo-Real-Beers-A5-Package.zip','w',ZIP_DEFLATED) as z:
 for p in [PDF,OUT/'Steersman-Combo-Current-Snacks-Real-Beers-A5-600dpi.png',OUT/'README.txt']:z.write(p,p.name)
print('Verified exact original copy and snack placements; 11 real glasses (1/2/4/4). Minimum glass PPI:',min(x['effective_ppi'] for x in beer_placements),flush=True)
