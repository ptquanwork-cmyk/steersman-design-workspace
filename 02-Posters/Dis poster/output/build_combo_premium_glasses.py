from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
code=(ROOT/'output/build_combo_current_snacks.py').read_text()
code=code.replace('output/combo-current-snacks-a5','output/combo-premium-glasses-a5')
code=code.replace('Steersman-Combo-Current-Snacks-A5','Steersman-Combo-Premium-Glasses-A5')
insert="""
glass_cache={}
glass_placements=[]
def glass(kind,x,y,h,combo):
 if kind not in glass_cache:
  p=ROOT/'output/premium-beer-assets'/('Steersman-Golden-Beer.png' if kind=='gold' else 'Steersman-Peach-Beer.png')
  im=Image.open(p).convert('RGBA')
  assert im.getextrema()[3][0]==0
  # Trim empty transparent padding only; preserve the generated alpha and all detail.
  im=im.crop(im.getbbox())
  glass_cache[kind]=(ImageReader(im),im.size)
 reader,(iw,ih)=glass_cache[kind];w=h*iw/ih
 c.drawImage(reader,x*mm,(H-y-h)*mm,w*mm,h*mm,mask='auto')
 glass_placements.append({'combo':combo,'kind':kind,'position_mm':[x,y],'height_mm':h,'width_mm':w,'effective_ppi':ih/(h/25.4)})

def combo_photo(i,x,y):
 if i==0:
  glass('gold',x+42,y,28,i)
  photo('Main - Fried Karaage - Teaser',x,y+5,47,24)
 elif i==1:
  glass('gold',x+32,y,26,i)
  glass('peach',x+47.5,y,26,i)
  photo('Main - Fried Karaage - Feaster',x,y+9,43,20)
 elif i==2:
  for j,kind in enumerate(['gold','peach','gold','peach']):glass(kind,x+1+j*15.2,y,25,i)
  photo('Main - Fried Karaage - Feaster',x+1,y+11,61,18)
 else:
  for j,kind in enumerate(['gold','peach','gold','peach']):glass(kind,x+1+j*15.2,y,25,i)
  photo('Main - Fried Karaage - Feaster',x,y+13,29,16)
  photo('Main - Sausage Platter',x+29,y+13,34,16)
"""
code=code.replace('combos=[',insert+'\ncombos=[',1)
start=code.index(' if i==0:photo(');end=code.index(' text(title,x,y+30',start)
code=code[:start]+' combo_photo(i,x,y)\n'+code[end:]
exec(compile(code,str(__file__),'exec'))

assert [sum(p['combo']==i for p in glass_placements) for i in range(4)]==[1,2,4,4]
prior=ROOT/'output/combo-current-snacks-a5'
assert copy==(prior/'verified-copy.txt').read_text(encoding='utf-8')
old=json.loads((prior/'photo-manifest.json').read_text())
assert json.dumps([p for p in placements if p['source'].startswith('Snack - ')],sort_keys=True)==json.dumps([p for p in old if p['source'].startswith('Snack - ')],sort_keys=True)
(OUT/'glass-placements.json').write_text(json.dumps(glass_placements,indent=2),encoding='utf-8')
(OUT/'README.txt').write_text('A5 combo menu with ImageGen-enhanced golden and peach beer glasses, generated from original glass photographs. Actual transparent PNG assets, upright silhouettes, matching neutral studio lighting, clean rim and base, no old room background. Counts 1/2/4/4. AI may change small illustration details and is not certified as an exact vector artwork reproduction. All food/snack photos remain from the supplied October photoshoot. No regeneration of food or menu copy. Menu text, four prices, snack placements, vector logo, frame and 5% watermark are checked unchanged against the approved combo-only version. Food and glass composition is fitted within the existing photo areas. 600 dpi PNG and vector-text A5 PDF, trim size without bleed. Image assets and prompts are supplied in the package. Built-in ImageGen was used; there is no selectable GPT 2.5 Sunburst parameter in the available tool.',encoding='utf-8')
print('Premium glasses complete; exact menu copy and snack placements preserved; glass counts 1/2/4/4.',flush=True)
