from pathlib import Path
import re,json,hashlib,shutil,zipfile,io,subprocess
from PIL import Image,ImageDraw,ImageFont
from pypdf import PdfReader
SRC=Path(r'C:\Users\quanp\Downloads\CODEX WORKSPACE\Steerman\02-Posters\Dis poster')
OUT=SRC.parent/'Package to understand Steerman'/'Steersman-Marketing-Brand-Kit-2026-10-06'
TMP=SRC/'tmp'/'brand-kit-qa'
menu_folder=OUT/'02-Menu-A5-A6-No-Prices'
copied=json.loads((OUT/'SOURCE-MANIFEST.json').read_text(encoding='utf-8'))
shutil.copy2(Path(r'C:\Users\quanp\.codex\generated_images\01a11016-b7da-7063-9730-6cb65f21a49a\exec-3a1600a5-b67a-49c7-add3-b45bf7901019.png'),menu_folder/'Steersman-Menu-Mockup.png')
# Isolate original SVG class names inside each embedded logo to retain different ink colors.
for p in OUT.rglob('*.svg'):
    if '09-Fonts' in str(p) or 'Print-Artwork' in str(p): continue
    s=p.read_text(encoding='utf-8'); counter=[0]
    def scope(m):
        counter[0]+=1
        return re.sub(r'\bcls-\d+\b',lambda x:f'logo{counter[0]}-'+x.group(0),m.group(0))
    s=re.sub(r'<svg x=".*?</svg>',scope,s,flags=re.S)
    p.write_text(s,encoding='utf-8')
checks={'copied_files_hash_match':all(hashlib.sha256(Path(x['source']).read_bytes()).hexdigest()==hashlib.sha256((OUT/x['file']).read_bytes()).hexdigest() for x in copied),'products':[],'brochures':[],'menus':[],'posters':[]}
for p in (OUT/'07-Products-Transparent-8').glob('*.png'):
    im=Image.open(p); alpha=im.getchannel('A'); bounds=alpha.getbbox(); extrema=alpha.getextrema(); visible=alpha.point(lambda v:255 if v>=128 else 0).getbbox()
    assert extrema[0]==0 and extrema[1]>=254
    assert visible[0]>0 and visible[1]>0 and visible[2]<im.width and visible[3]<im.height
    checks['products'].append({'file':p.name,'size':im.size,'mode':im.mode,'alpha':extrema,'all_alpha_bounds':bounds,'visible_product_bounds_alpha128':visible,'note':'Original source preserved, including faint edge alpha.'})
for p in (OUT/'06-Brochures').rglob('*.pdf'):
    doc=PdfReader(p); checks['brochures'].append({'file':str(p.relative_to(OUT)),'pages':len(doc.pages)})
for p in menu_folder.glob('*.pdf'):
    doc=PdfReader(p); assert len(doc.pages)==4; text=''.join(page.extract_text() for page in doc.pages); assert not re.search(r'₫|VND|125.?000|80.?000',text)
    w,h=round(float(doc.pages[0].mediabox.width)*25.4/72,3),round(float(doc.pages[0].mediabox.height)*25.4/72,3)
    expected=(154,216) if 'A5' in p.name and 'Bleed' in p.name else ((148,210) if 'A5' in p.name else ((111,154) if 'Bleed' in p.name else (105,148)))
    assert abs(w-expected[0])<.002 and abs(h-expected[1])<.002
    trim=doc.pages[0].trimbox
    checks['menus'].append({'file':p.name,'pages':4,'width_mm':w,'height_mm':h,'trim_width_mm':round(float(trim.width)*25.4/72,3),'trim_height_mm':round(float(trim.height)*25.4/72,3),'no_prices':True})
for p in (OUT/'08-Posters').rglob('*.png'):
    if p.parent.name!='PNG': continue
    im=Image.open(p); assert im.size==(2400,3000); checks['posters'].append({'file':p.name,'size':im.size})
assert len(checks['posters'])==8 and len(checks['brochures'])==8
checks['visual_qa']='Rendered PNGs reviewed: typography, palette, menus A5/A6, signage, glass placement, social asset.'
(OUT/'VALIDATION.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
# Reuse the completed handoff documentation from the builder without regenerating existing assets.
code=(SRC/'tmp'/'build_brand_handoff.py').read_text(encoding='utf-8')
readme_code=code[code.index("readme='''"):code.index("print(json.dumps",code.index("readme='''"))]
exec(readme_code)
with (OUT/'README-VI.txt').open('a',encoding='utf-8') as f:
    f.write('\nMockup menu là concept; dùng PDF/SVG phẳng để in. OVERVIEW.jpg là bảng xem nhanh toàn bộ hướng thiết kế. Ảnh sản phẩm đã gom nguyên bản; một số file có alpha rất nhẹ ngoài viền, vùng sản phẩm nhìn thấy đầy đủ và nền trong suốt.\n')
tiles=[('MENU A5 / A6',menu_folder/'Steersman-Menu-Mockup.png'),('STREET SIGNAGE',OUT/'03-Street-Signage'/'Steersman-Street-Signage-Mockup.png'),('BRANDED GLASSWARE',OUT/'04-Branded-Glassware'/'Steersman-Glassware-Mockup.png'),('BRAND COLOR',OUT/'01-Brand-Color-Typography'/'Steersman-Brand-Color.png'),('BRAND TYPOGRAPHY',OUT/'01-Brand-Color-Typography'/'Steersman-Brand-Typography.png'),('SALES / MARKETING',OUT/'05-Sales-Marketing'/'Steersman-Social-1080x1350.png')]
sheet=Image.new('RGB',(2000,1700),'#fffdf6'); dr=ImageDraw.Draw(sheet); font=ImageFont.truetype(str(SRC/'output'/'assets'/'fonts'/'Commissioner-SemiBold.ttf'),29); title=ImageFont.truetype(str(SRC/'output'/'assets'/'fonts'/'BricolageGrotesque-ExtraBold.ttf'),55)
dr.text((50,25),'STEERSMAN / MARKETING & BRAND KIT',font=title,fill='#051c2c')
for i,(label,p) in enumerate(tiles):
    x=50+(i%2)*980; y=125+(i//2)*510; im=Image.open(p).convert('RGB'); im.thumbnail((920,440)); sheet.paste(im,(x+(920-im.width)//2,y+(440-im.height)//2)); dr.text((x,y+454),label,font=font,fill='#051c2c')
sheet.save(OUT/'OVERVIEW.jpg',quality=94)
files=sorted(p for p in OUT.rglob('*') if p.is_file())
hashes={str(p.relative_to(OUT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
(OUT/'SHA256.json').write_text(json.dumps(hashes,indent=2),encoding='utf-8')
zpath=OUT/'Steersman-Marketing-Brand-Kit-2026-10-06.zip'
with zipfile.ZipFile(zpath,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
    for p in sorted(OUT.rglob('*')):
        if p.is_file() and p!=zpath: z.write(p,str(p.relative_to(OUT)))
with zipfile.ZipFile(zpath) as z:
    assert z.testzip() is None
    for n,h in hashes.items(): assert hashlib.sha256(z.read(n)).hexdigest()==h
    entries=len(z.infolist())
print(json.dumps({'folder':str(OUT),'archive':str(zpath),'archive_mb':round(zpath.stat().st_size/1024**2,1),'entries':entries,'crc_and_hashes':'passed','checks':checks},ensure_ascii=True,indent=2))
