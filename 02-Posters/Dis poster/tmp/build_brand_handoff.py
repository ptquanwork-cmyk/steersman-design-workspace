from pathlib import Path
import shutil, json, hashlib, base64, html, io, subprocess, zipfile, re
from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from pypdf import PdfReader

ROOT=Path(r'C:\Users\quanp\Downloads\CODEX WORKSPACE\Steerman')
SRC=ROOT/'Dis poster'; ORIGINAL=ROOT/'Package to understand Steerman'
OUT=ORIGINAL/'Steersman-Marketing-Brand-Kit-2026-10-06'
TMP=SRC/'tmp'/'brand-kit-qa'; TMP.mkdir(parents=True,exist_ok=True)
if OUT.exists(): raise RuntimeError('Destination already exists; preserve it.')
OUT.mkdir()
dirs=['01-Brand-Color-Typography','02-Menu-A5-A6-No-Prices','03-Street-Signage','04-Branded-Glassware','05-Sales-Marketing','06-Brochures/English','06-Brochures/Tieng-Viet','07-Products-Transparent-8','08-Posters/Hard-Soda','08-Posters/Craft-Beer','09-Fonts-and-Logos/Fonts','09-Fonts-and-Logos/Logos']
for d in dirs: (OUT/d).mkdir(parents=True,exist_ok=True)
copied=[]
def copy(src,dst):
    dst=OUT/dst; dst.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(src,dst)
    copied.append({'file':str(dst.relative_to(OUT)).replace('\\','/'),'source':str(src),'sha256':hashlib.sha256(dst.read_bytes()).hexdigest()})
for lang,suffix in [('English',''),('Tieng-Viet','_VI')]:
    for region in ['saigon','central','northern']:
        p=ROOT/'New Brochures'/'output'/'pdf'/f'STEERSMAN_{region}_A6{suffix}.pdf'
        copy(p,f'06-Brochures/{lang}/{p.name}')
for lang,name in [('English','Steersman-HoReCa-English-5-Contacts.pdf'),('Tieng-Viet','Steersman-HoReCa-Tieng-Viet-5-Lien-He.pdf')]: copy(SRC/'output'/name,f'06-Brochures/{lang}/{name}')
products=sorted((SRC/'output'/'Products').glob('*.png'))
assert len(products)==8
for p in products: copy(p,'07-Products-Transparent-8/'+p.name)
for cat,folder in [('Hard-Soda','hard-soda-new-label-posters-2026-10-04'),('Craft-Beer','craft-beer-posters-2026-10-05')]:
    for ext in ['PNG','PDF']:
        files=list((SRC/'output'/'pdf'/folder/ext).glob('*'))
        assert len(files)==4
        for p in files: copy(p,f'08-Posters/{cat}/{ext}/{p.name}')
    preview='Preview-4-Posters.png' if cat=='Hard-Soda' else 'Preview-4-Craft-Beers.png'
    copy(SRC/'output'/'pdf'/folder/preview,f'08-Posters/{cat}/{preview}')
logo=ORIGINAL/'New Logo and Font'/'Logo'
for p in logo.rglob('*'):
    if p.is_file(): copy(p,'09-Fonts-and-Logos/Logos/'+str(p.relative_to(logo)))
fonts=SRC/'output'/'assets'/'fonts'
for p in fonts.glob('*.ttf'):
    if p.name.startswith(('Bricolage','Commissioner')): copy(p,'09-Fonts-and-Logos/Fonts/Core/'+p.name)
copy(ORIGINAL/'Bronco.ttf','09-Fonts-and-Logos/Fonts/Legacy/Bronco.ttf')
for p in (ORIGINAL/'New Logo and Font'/'Typeface').glob('*.zip'): copy(p,'09-Fonts-and-Logos/Fonts/Original-Archives/'+p.name)
copy(SRC/'output'/'fonts'/'Commissioner'/'Commissioner.012'/'OFL.txt','09-Fonts-and-Logos/Fonts/Core/Commissioner-OFL.txt')
copy(Path(r'C:\Users\quanp\.codex\generated_images\01a11016-b7da-7063-9730-6cb65f21a49a\exec-6f6cf0bf-7d6c-48e3-81d2-3e89aaf60be8.png'),'04-Branded-Glassware/Steersman-Glassware-Mockup.png')
copy(Path(r'C:\Users\quanp\.codex\generated_images\01a11016-b7da-7063-9730-6cb65f21a49a\exec-27d88bc7-794c-4ef1-af3b-999b273ba818.png'),'03-Street-Signage/Steersman-Street-Signage-Mockup.png')

for name,file in [('Display','BricolageGrotesque-ExtraBold.ttf'),('DisplayMedium','BricolageGrotesque-SemiBold.ttf'),('Body','Commissioner-Regular.ttf'),('BodyBold','Commissioner-SemiBold.ttf')]: pdfmetrics.registerFont(TTFont(name,str(fonts/file)))
fontfiles={'Display':'BricolageGrotesque-ExtraBold.ttf','DisplayMedium':'BricolageGrotesque-SemiBold.ttf','Body':'Commissioner-Regular.ttf','BodyBold':'Commissioner-SemiBold.ttf'}
A='#051C2C'; B='#FED141'; H='#003C71'; C='#F5E1A4'; P='#FFFDF6'
def color(c): return tuple(int(c[i:i+2],16)/255 for i in (1,3,5))
def png_data(p): return 'data:image/png;base64,'+base64.b64encode(Path(p).read_bytes()).decode()
logo_paths={}
for kind,sub in [('horizontal','Logotype/Horizontal Version'),('vertical','Logotype/Vertical Version'),('mark','Logomark')]:
    for variant,num in [('Anchor','3'),('White','2'),('Beacon','4')]:
        stem='Logomark' if kind=='mark' else 'Logotype_'+kind.title()
        logo_paths[(kind,variant)]=logo/sub/'PNG'/f'{num}.{stem}_{variant}{"png" if kind=="mark" and variant=="White" else ""}.png'

class Art:
    def __init__(self,w,h,cv): self.w=w; self.h=h; self.cv=cv; self.svg=[]
    def rect(self,x,y,w,h,c):
        self.cv.setFillColorRGB(*color(c)); self.cv.rect(x,self.h-y-h,w,h,stroke=0,fill=1)
        self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
    def circle(self,x,y,r,c):
        self.cv.setFillColorRGB(*color(c)); self.cv.circle(x,self.h-y,r,stroke=0,fill=1)
        self.svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')
    def line(self,x,y,x2,y2,c=A,width=1):
        self.cv.setStrokeColorRGB(*color(c)); self.cv.setLineWidth(width); self.cv.line(x,self.h-y,x2,self.h-y2)
        self.svg.append(f'<line x1="{x}" y1="{y}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{width}"/>')
    def text(self,x,y,text,size=12,font='Body',c=A,anchor='start'):
        self.cv.setFillColorRGB(*color(c)); self.cv.setFont(font,size)
        {'start':self.cv.drawString,'middle':self.cv.drawCentredString,'end':self.cv.drawRightString}[anchor](x,self.h-y,text)
        self.svg.append(f'<text x="{x}" y="{y}" fill="{c}" font-family="{font}" font-size="{size}" text-anchor="{anchor}">{html.escape(text)}</text>')
    def image(self,p,x,y,w,h,crop=True):
        im=Image.open(p).convert('RGBA')
        if crop: im=im.crop(im.getbbox())
        iw,ih=im.size; f=min(w/iw,h/ih); ww,hh=iw*f,ih*f; xx,yy=x+(w-ww)/2,y+(h-hh)/2
        self.cv.drawImage(ImageReader(im),xx,self.h-yy-hh,ww,hh,mask='auto')
        buf=io.BytesIO(); im.save(buf,format='PNG'); uri='data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode()
        self.svg.append(f'<image x="{xx}" y="{yy}" width="{ww}" height="{hh}" href="{uri}"/>')
    def logo(self,kind,variant,x,y,w,h):
        self.image(logo_paths[(kind,variant)],x,y,w,h)
        self.svg.pop()
        p=logo_paths[(kind,variant)]; svgfile=p.parent.parent/'SVG'/p.name.replace('.png','.svg').replace('Whitepng','White')
        s=svgfile.read_text(encoding='utf-8'); v=re.search(r'viewBox="([^"]+)"',s).group(1); vx,vy,vw,vh=map(float,v.split()); f=min(w/vw,h/vh)
        body=s[s.index('>',s.index('<svg'))+1:s.rfind('</svg>')]
        self.svg.append(f'<svg x="{x+(w-vw*f)/2}" y="{y+(h-vh*f)/2}" width="{vw*f}" height="{vh*f}" viewBox="{v}">{body}</svg>')
    def save_svg(self,path,physical=None):
        style=''.join(f'@font-face{{font-family:{n};src:url(data:font/ttf;base64,{base64.b64encode((fonts/f).read_bytes()).decode()})}}' for n,f in fontfiles.items())
        size=f'width="{physical[0]}mm" height="{physical[1]}mm"' if physical else f'width="{self.w}" height="{self.h}"'
        Path(path).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" {size} viewBox="0 0 {self.w} {self.h}"><defs><style>{style}</style></defs>'+''.join(self.svg)+'</svg>',encoding='utf-8')

POP=Path(r'C:\Users\quanp\.cache\codex-runtimes\codex-primary-runtime\dependencies\native\poppler\Library\bin\pdftoppm.exe')
def render(pdf,prefix,dpi=180):
    subprocess.run([str(POP),'-r',str(dpi),'-png',str(pdf),str(prefix)],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)

def standalone(name,folder,w,h,draw):
    pdf=TMP/(name+'.pdf'); cv=canvas.Canvas(str(pdf),pagesize=(w,h)); art=Art(w,h,cv); draw(art); cv.save()
    art.save_svg(OUT/folder/(name+'.svg')); render(pdf,TMP/name,144)
    shutil.copy2(TMP/(name+'-1.png'),OUT/folder/(name+'.png'))

def palette(a):
    a.rect(0,0,1200,800,P); a.logo('horizontal','Anchor',60,44,400,35); a.text(1140,66,'BRAND COLOR / 01',14,'BodyBold',anchor='end')
    a.text(60,166,'Four colors. One direction.',49,'Display')
    entries=[('ANCHOR',A,'Primary ink / dark surfaces'),('BEACON',B,'Highlights / street visibility'),('HORIZON',H,'Secondary blue / supporting fields'),('CANVAS',C,'Warm foundation / backgrounds')]
    for i,(n,c,role) in enumerate(entries):
        x=60+276*i; a.rect(x,215,252,300,c); a.text(x,555,n,23,'Display'); a.text(x,590,c,20,'BodyBold')
        rgb=tuple(round(v*255) for v in color(c)); a.text(x,620,'RGB '+' / '.join(map(str,rgb)),14)
        # Two short lines avoid squeezing the explanatory labels.
        left,right=role.split(' / '); a.text(x,653,left,14); a.text(x,674,right,14)
    a.line(60,710,1140,710,H,.8); a.text(60,744,'Source: supplied logo SVG colors. Use Anchor on Beacon/Canvas; white on Anchor/Horizon.',16)
    a.text(60,774,'Print: HEX/RGB are reference values; confirm CMYK and a physical proof with your printer.',12)
standalone('Steersman-Brand-Color','01-Brand-Color-Typography',1200,800,palette)

def typography(a):
    a.rect(0,0,1200,850,P); a.logo('horizontal','Anchor',60,44,400,35); a.text(1140,66,'BRAND TYPOGRAPHY / 02',14,'BodyBold',anchor='end')
    a.text(60,160,'A clear voice for every touchpoint.',42,'Display')
    a.line(60,204,1140,204,H,.8)
    a.text(60,253,'01 / HEADLINES',14,'BodyBold'); a.text(60,319,'Bricolage Grotesque',52,'Display')
    a.text(60,364,'ExtraBold for hero headlines. SemiBold for product names and section titles.',18)
    a.text(60,414,'STEER YOUR OWN LIFE',36,'Display'); a.text(60,460,'Bia thủ công. Hương vị trái cây.',28,'DisplayMedium')
    a.line(60,494,1140,494,H,.8)
    a.text(60,540,'02 / BODY & INFORMATION',14,'BodyBold'); a.text(60,592,'Commissioner',38,'BodyBold')
    a.text(60,640,'Regular for descriptions. SemiBold for labels, formats and useful details.',18)
    a.text(60,683,'Đào / Ổi hồng / Xoài / Trái cây nhiệt đới',25)
    a.text(60,724,'Aa Bb Cc · 0123456789 · 330 ml · 4.9% ABV',23)
    a.line(60,764,1140,764,H,.8); a.text(60,802,'Logo: always use supplied artwork. Bronco is included separately for legacy packaging.',16)
standalone('Steersman-Brand-Typography','01-Brand-Color-Typography',1200,850,typography)

SODAS=[('Peach','Đào','5.5% ABV','01-Peach-Hard-Soda.png'),('Tropical Punch','Trái cây nhiệt đới','6.9% ABV','02-Tropical-Punch-Hard-Soda.png'),('Mango','Xoài','4.9% ABV','03-Mango-Hard-Soda.png'),('Pink Guava','Ổi hồng','4.9% ABV','04-Pink-Guava-Hard-Soda.png')]
BEERS=[('Flying Bees','Honey Ale','Bia mật ong','05-Flying-Bees-Craft-Beer.png'),('Dark Horse','Brown Ale','Bia nâu','06-Dark-Horse-Craft-Beer.png'),('Hoppy Monster','Session Ale','Session Ale','07-Hoppy-Monster-Craft-Beer.png'),('Space Pirate','Galaxy Hopped Lager','Lager hoa bia Galaxy','08-Space-Pirate-Craft-Beer.png')]
def menu(a,cat,lang):
    a.rect(0,0,420,596,P); a.rect(0,0,420,151,A); a.rect(0,151,420,5,B)
    a.logo('horizontal','White',29,27,362,26)
    title='HARD SODA' if cat=='soda' else ('CRAFT BEER' if lang=='EN' else 'BIA THỦ CÔNG')
    a.text(29,103,title,34 if len(title)<12 else 30,'Display',C)
    a.text(30,131,'STEER YOUR OWN LIFE',10,'BodyBold',B)
    for i,item in enumerate(SODAS if cat=='soda' else BEERS):
        y=175+i*85
        a.image(OUT/'07-Products-Transparent-8'/item[-1],30,y,51,74)
        a.text(103,y+23,item[0],22 if len(item[0])<13 else 20,'DisplayMedium')
        if cat=='soda':
            a.text(103,y+44,item[1] if lang=='VI' else 'Fruit Hard Soda',13)
            a.text(103,y+64,item[2]+'  /  330 ml',11,'BodyBold',H)
        else:
            a.text(103,y+45,item[1],13)
            a.text(103,y+65,'Chai 330 ml' if lang=='VI' else '330 ml bottle',11,'BodyBold',H)
        if i<3: a.line(103,y+80,389,y+80,'#C7D0D5',.5)
    a.line(29,538,391,538,H,.6)
    a.text(29,560,'THỰC ĐƠN' if lang=='VI' else 'DRINKS MENU',10,'BodyBold')
    a.text(391,560,'STEERSMAN BREWERY',10,'BodyBold',anchor='end')
    a.rect(0,584,420,12,B)

menu_folder=OUT/'02-Menu-A5-A6-No-Prices'
for size,(wm,hm) in {'A5':(148,210),'A6':(105,148)}.items():
    for bleed in [0,3]:
        name=f'Steersman-Menu-{size}-EN-VI'+('-3mm-Bleed' if bleed else '')
        cv=canvas.Canvas(str(menu_folder/(name+'.pdf')),pagesize=((wm+2*bleed)*72/25.4,(hm+2*bleed)*72/25.4))
        cv.setTitle(f'Steersman {size} menu - no prices - EN and VI')
        for cat,lang in [('soda','EN'),('beer','EN'),('soda','VI'),('beer','VI')]:
            # Full bleed navy top, cream body, yellow footer; content translated into trim area.
            pw,ph=(wm+2*bleed)*72/25.4,(hm+2*bleed)*72/25.4
            cv.setFillColorRGB(*color(P)); cv.rect(0,0,pw,ph,stroke=0,fill=1)
            cv.setFillColorRGB(*color(A)); cv.rect(0,ph-(hm*151/596+bleed)*72/25.4,pw,(hm*151/596+bleed)*72/25.4,stroke=0,fill=1)
            cv.setFillColorRGB(*color(B)); cv.rect(0,0,pw,(hm*12/596+bleed)*72/25.4,stroke=0,fill=1)
            cv.saveState(); cv.translate(bleed*72/25.4,bleed*72/25.4); cv.scale(wm*72/25.4/420,hm*72/25.4/596)
            art=Art(420,596,cv); menu(art,cat,lang); cv.restoreState()
            if not bleed: art.save_svg(menu_folder/f'Steersman-Menu-{size}-{cat.upper()}-{lang}.svg',(wm,hm))
            else:
                cv.setTrimBox((bleed*72/25.4,bleed*72/25.4,(wm+bleed)*72/25.4,(hm+bleed)*72/25.4)); cv.setBleedBox((0,0,pw,ph))
            cv.showPage()
        cv.save()
        if not bleed: render(menu_folder/(name+'.pdf'),menu_folder/f'Steersman-Menu-{size}-Preview',300)

def lightbox(a):
    a.rect(0,0,700,700,P); a.circle(350,350,325,B); a.logo('mark','Anchor',130,130,440,440)
standalone('Lightbox-Concept-700x700','03-Street-Signage',700,700,lightbox)
def banner(a):
    a.rect(0,0,600,1800,B); a.logo('vertical','Anchor',60,155,480,240); a.logo('mark','Anchor',140,610,320,320)
    a.text(300,1180,'CRAFT BEER',57,'Display',anchor='middle'); a.text(300,1258,'HARD SODA',57,'Display',anchor='middle')
    a.line(120,1420,480,1420,A,3); a.text(300,1520,'STEER YOUR',31,'BodyBold',anchor='middle'); a.text(300,1570,'OWN LIFE',31,'BodyBold',anchor='middle')
standalone('Street-Banner-Concept-600x1800','03-Street-Signage',600,1800,banner)
def aframe(a):
    a.rect(0,0,600,900,A); a.logo('vertical','White',75,77,450,190); a.rect(65,350,470,4,B)
    a.text(300,492,'CRAFT BEER',53,'Display',B,'middle'); a.text(300,570,'HARD SODA',53,'Display',B,'middle')
    a.text(300,740,'STEER YOUR OWN LIFE',23,'BodyBold',C,'middle'); a.rect(0,879,600,21,B)
standalone('A-Frame-Face-Concept-600x900','03-Street-Signage',600,900,aframe)
def decal(a):
    a.logo('horizontal','White',25,45,730,85); a.logo('mark','White',810,8,184,184)
standalone('Window-Decal-White-Transparent','03-Street-Signage',1020,210,decal)
# Create an alpha PNG from the transparent vector decal PDF rendering: PDF cannot preserve a transparent page.
# Raster logo source is copied intact as a supplier-safe alternative; exact cut paths remain in SVG.
im=Image.new('RGBA',(3060,630)); mark=Image.open(logo_paths[('mark','White')]).convert('RGBA'); mark=mark.crop(mark.getbbox()); mark.thumbnail((552,552)); im.alpha_composite(mark,(2430,24))
word=Image.open(logo_paths[('horizontal','White')]).convert('RGBA'); word=word.crop(word.getbbox()); word.thumbnail((2190,255)); im.alpha_composite(word,(75,135)); im.save(OUT/'03-Street-Signage'/'Window-Decal-White-Transparent.png')

def specs(a):
    a.rect(0,0,1200,760,P); a.logo('horizontal','Anchor',60,42,400,35); a.text(1140,67,'GLASSWARE / PRINT PLACEMENT',14,'BodyBold',anchor='end')
    a.text(60,158,'Small marks. Clear presence.',47,'Display')
    for i,(label,wlogo,diam) in enumerate([('PINT / 473 ml',42,False),('HIGHBALL / 350 ml',52,True),('TASTER / 150 ml',26,False)]):
        x=60+i*370; a.text(x,220,label,23,'DisplayMedium'); a.line(x,246,x+320,246,H)
        a.rect(x+55,280,210,245,'#F0E9D5'); a.line(x+55,280,x+265,280,H,2); a.line(x+70,525,x+250,525,H,2)
        a.logo('horizontal' if diam else 'mark','Anchor',x+90,346,140,92)
        a.text(x,570,f'Front logo width: {wlogo} mm',19,'BodyBold')
        a.text(x,600,'Centered on front; one navy ink.',16)
        a.text(x,628,'Keep clear of rim and heel.',16)
        a.text(x,656,'Reverse: STEER YOUR OWN LIFE',15)
    a.line(60,686,1140,686,H,.8); a.text(60,724,'Proposed sizes; supplier must confirm glass shape, print area and firing/ink process.',15)
standalone('Glassware-Placement-Guide','04-Branded-Glassware',1200,760,specs)
for kind,variant in [('mark','Anchor'),('horizontal','Anchor')]:
    p=logo_paths[(kind,variant)]; sp=p.parent.parent/'SVG'/p.name.replace('.png','.svg'); copy(sp,'04-Branded-Glassware/Print-Artwork/'+sp.name)

def coaster(a):
    a.circle(150,150,146,B); a.logo('mark','Anchor',48,48,204,204)
standalone('Coaster-Front-Concept','05-Sales-Marketing',300,300,coaster)
def shelf(a):
    a.rect(0,0,850,300,A); a.logo('horizontal','White',40,30,470,50); a.text(40,155,'CRAFT BEER / HARD SODA',36,'Display',B); a.text(40,231,'STEER YOUR OWN LIFE',22,'BodyBold',C); a.logo('mark','Beacon',620,55,185,185)
standalone('Shelf-Talker-Concept','05-Sales-Marketing',850,300,shelf)
def social(a):
    a.rect(0,0,1080,1350,P); a.rect(0,0,1080,362,A); a.logo('horizontal','White',66,60,948,72)
    a.text(66,236,'STEER YOUR',76,'Display',C); a.text(66,321,'OWN LIFE',76,'Display',B)
    a.text(66,430,'HARD SODA / CRAFT BEER',29,'BodyBold')
    for i,p in enumerate(products): a.image(p,65+(i%4)*248,485+(i//4)*325,202,282)
    a.rect(0,1170,1080,180,B); a.text(66,1261,'EIGHT WAYS TO EXPLORE.',48,'Display'); a.text(66,1310,'STEERSMAN BREWERY',21,'BodyBold')
standalone('Steersman-Social-1080x1350','05-Sales-Marketing',1080,1350,social)
# Standalone renders are 2x points; social requested pixels are exported at 1080x1350.
p=OUT/'05-Sales-Marketing'/'Steersman-Social-1080x1350.png'; Image.open(p).resize((1080,1350),Image.Resampling.LANCZOS).save(p)

(OUT/'01-Brand-Color-Typography'/'brand-tokens.json').write_text(json.dumps({'colors':{'Anchor':A,'Beacon':B,'Horizon':H,'Canvas':C},'fonts':{'headings':'Bricolage Grotesque','body':'Commissioner'},'source':'Supplied New Logo and Font SVG assets; existing regional brochure stylesheet'},indent=2),encoding='utf-8')
(OUT/'SOURCE-MANIFEST.json').write_text(json.dumps(copied,ensure_ascii=False,indent=2),encoding='utf-8')
checks={'copied_files_hash_match':all(hashlib.sha256(Path(x['source']).read_bytes()).hexdigest()==x['sha256'] for x in copied),'products':[],'brochures':[],'menus':[],'posters':[]}
for p in (OUT/'07-Products-Transparent-8').glob('*.png'):
    im=Image.open(p); alpha=im.getchannel('A'); bounds=alpha.getbbox(); extrema=alpha.getextrema(); assert extrema==(0,255); assert bounds[0]>0 and bounds[1]>0 and bounds[2]<im.width and bounds[3]<im.height
    checks['products'].append({'file':p.name,'size':im.size,'mode':im.mode,'alpha':extrema,'bounds':bounds})
for p in (OUT/'06-Brochures').rglob('*.pdf'):
    doc=PdfReader(p); checks['brochures'].append({'file':str(p.relative_to(OUT)),'pages':len(doc.pages)})
for p in menu_folder.glob('*.pdf'):
    doc=PdfReader(p); assert len(doc.pages)==4; text=''.join(page.extract_text() for page in doc.pages); assert not re.search(r'₫|VND|125.?000|80.?000',text)
    checks['menus'].append({'file':p.name,'pages':4,'width_mm':round(float(doc.pages[0].mediabox.width)*25.4/72,3),'height_mm':round(float(doc.pages[0].mediabox.height)*25.4/72,3),'no_prices':True})
for p in (OUT/'08-Posters').rglob('PNG/*.png'):
    im=Image.open(p); assert im.size==(2400,3000); checks['posters'].append({'file':p.name,'size':im.size})
assert len(checks['posters'])==8
(OUT/'VALIDATION.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
readme='''# STEERSMAN MARKETING & BRAND KIT\nNgày đóng gói: 06/10/2026\n\n01-Brand-Color-Typography: ảnh PNG và SVG bảng màu, typography; mã màu trong brand-tokens.json.\n02-Menu-A5-A6-No-Prices: menu không giá A5 (148 x 210 mm) / A6 (105 x 148 mm). Mỗi PDF gồm 4 trang: Hard Soda EN, Craft Beer EN, Hard Soda VI, Craft Beer VI. File SVG riêng từng trang có chữ và logo chỉnh sửa được; font nhúng trong SVG và kèm file font gốc. Mở bằng Illustrator/Inkscape; cài font trước khi sửa. Preview PNG ở 300 dpi.\n03-Street-Signage: mockup 4 ứng dụng; artwork SVG/PNG cho lightbox, street banner, A-frame và decal. Bản decal có nền trong suốt.\n04-Branded-Glassware: mockup 3 kiểu ly, sơ đồ vị trí in và SVG logo gốc.\n05-Sales-Marketing: coaster, shelf talker, post 1080 x 1350; có SVG chỉnh sửa được.\n06-Brochures: 8 PDF hiện có: brochure HoReCa Việt/Anh và A6 Saigon/Central/Northern Việt/Anh. Các file giữ nguyên nội dung, giá và liên hệ từ nguồn.\n07-Products-Transparent-8: đúng 8 PNG RGBA bản mới nhất tìm thấy trong output/Products; tên sản phẩm ghi rõ trên từng file.\n08-Posters: Hard Soda và Craft Beer riêng, mỗi loại 4 PNG 2400 x 3000 và 4 PDF gốc.\n09-Fonts-and-Logos: toàn bộ logo gốc PNG/SVG/AI; font core Bricolage Grotesque + Commissioner, archive font gốc, Bronco cho nhận diện cũ.\n\nIN MENU: dùng bản -3mm-Bleed khi nhà in yêu cầu bleed; TrimBox đã đặt đúng khổ thành phẩm. In Actual size / 100%, không Fit to page. PDF standard dùng khi không cần bleed. Chọn đúng ngôn ngữ và trang sản phẩm. Màu HEX/RGB lấy từ logo gốc; cần proof vật lý và chuyển CMYK theo profile của nhà in.\n\nBẢNG HIỆU / LY: mockup là concept hình ảnh, có thể có sai khác nhỏ ở logo do AI. File SVG logo gốc và artwork phẳng là nguồn đối chiếu. Kích thước thiết kế bảng hiệu là tỉ lệ concept, cần xác nhận kích thước thực tế, vật liệu, gia công và lề an toàn với nhà cung cấp. Kích thước ly 473/350/150 ml và độ rộng logo 42/52/26 mm là đề xuất, cần kiểm tra theo phôi ly thực tế.\n\nTHÔNG SỐ SẢN PHẨM: menu mới bỏ ABV/IBU craft beer vì brochure và nhãn chai hiện có khác nhau; tên dòng bia theo nhãn chai trong bộ ảnh. ABV hard soda theo nhãn mới.\n\nKIỂM TRA: VALIDATION.json ghi kích thước, alpha ảnh tách nền, số trang và kiểm tra không giá. SOURCE-MANIFEST.json ghi đường dẫn nguồn + SHA256 của các file gom lại. Không thay đổi hoặc xóa file nguồn.\n'''
(OUT/'README-VI.txt').write_text(readme,encoding='utf-8')
print(json.dumps({'folder':str(OUT),'files':sum(p.is_file() for p in OUT.rglob('*')),'checks':checks},ensure_ascii=True,indent=2))
