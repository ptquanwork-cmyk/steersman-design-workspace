from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
import pypdfium2 as pdfium
from pypdf import PdfReader
from html import unescape
import re

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'output'
AS=ROOT/'Package to understand Steerman'
pdfmetrics.registerFont(TTFont('Bricolage',str(OUT/'fonts/Bricolage/Bricolage/ttf/BricolageGrotesque-Bold.ttf')))
# Canva misreads the embedded Commissioner metrics on PDF import. Keep the
# new brand family throughout the Canva-safe edition: Bricolage Regular for
# body copy and Bricolage Bold for emphasis/headings.
pdfmetrics.registerFont(TTFont('CommissionerRegular',str(OUT/'fonts/Bricolage/Bricolage/ttf/BricolageGrotesque-Regular.ttf')))
pdfmetrics.registerFont(TTFont('CommissionerBold',str(OUT/'fonts/Bricolage/Bricolage/ttf/BricolageGrotesque-Bold.ttf')))
NAVY='#061F2D'; CREAM='#F7F2E5'; GOLD='#F3C448'; WHITE='#FFFFFF'
W,H=297*mm,210*mm
c=canvas.Canvas(str(OUT/'Steersman-HoReCa-English-5-Contacts.pdf'),pagesize=(W,H))
c.setTitle('Steersman Brewery - HoReCa Draft Beer Solution')
def box(x,y,w,h,color):
    c.setFillColor(HexColor(color));c.rect(x*mm,H-(y+h)*mm,w*mm,h*mm,stroke=0,fill=1)
def para(text,x,y,w,size=9.2,font='CommissionerRegular',color=NAVY,leading=None):
    # Canva can collapse the PDF text-leading operator used by ReportLab
    # Paragraphs. Place every line at an absolute coordinate instead so each
    # line remains editable/movable without overlapping after import.
    clean=unescape(text).replace('<br/>','\n').replace('<br>','\n')
    clean=re.sub(r'<[^>]+>','',clean)
    max_width=w*mm
    lines=[]
    for raw in clean.split('\n'):
        words=raw.split()
        if not words:
            lines.append('');continue
        line=words[0]
        for word in words[1:]:
            trial=line+' '+word
            if pdfmetrics.stringWidth(trial,font,size)<=max_width:
                line=trial
            else:
                lines.append(line);line=word
        lines.append(line)
    line_step=leading or size*1.32
    c.saveState();c.setFillColor(HexColor(color));c.setFont(font,size)
    baseline=H-y*mm-size*.82
    for i,line in enumerate(lines):
        if line:
            c.drawString(x*mm,baseline-i*line_step,line)
    c.restoreState()
    return y+(len(lines)*line_step)/mm
def head(text,x,y,w,size=20,color=NAVY): return para(text,x,y,w,size,'Bricolage',color)
def rule(x,y,w,color=GOLD):box(x,y,w,.5,color)
def logo(x,y,w,white=False):
    p=AS/('New Logo and Font/Logo/Logotype/Horizontal Version/PNG/'+('2.Logotype_Horizontal_White.png' if white else '3.Logotype_Horizontal_Anchor.png'))
    im=ImageReader(str(p));iw,ih=im.getSize();c.drawImage(im,x*mm,H-y*mm-w*mm*ih/iw,width=w*mm,height=w*mm*ih/iw,mask='auto')
def imagefit(path,x,y,w,h):
    im=ImageReader(str(path));iw,ih=im.getSize();s=min(w*mm/iw,h*mm/ih)
    c.drawImage(im,x*mm+(w*mm-iw*s)/2,H-y*mm-ih*s,width=iw*s,height=ih*s,mask='auto')
def product_photo(path,bounds,x,y,w,h):
    # Independent PDF image placement, clipped to an individual product.
    # Coordinates are normalized from the source's original square composition.
    im=ImageReader(str(path));iw,ih=im.getSize()
    left,top,right,bottom=bounds
    sx,sy,sw,sh=left*iw,top*ih,(right-left)*iw,(bottom-top)*ih
    scale=min(w*mm/sw,h*mm/sh)
    dw,dh=sw*scale,sh*scale
    dx=x*mm+(w*mm-dw)/2;dy=H-y*mm
    c.saveState();p=c.beginPath()
    if 'Can' in path.name:
        # A native PDF clipping outline keeps the original can artwork intact.
        # Follow the rim, shoulders, straight body and rounded bottom.
        def pt(u,v):return dx+u*dw,dy-v*dh
        def curve(a,b,d):p.curveTo(*pt(*a),*pt(*b),*pt(*d))
        p.moveTo(*pt(.095,.019))
        curve((.18,.004),(.80,.004),(.905,.019))
        curve((.918,.024),(.918,.039),(.909,.046))
        curve((.92,.071),(.975,.125),(.984,.17))
        p.lineTo(*pt(.984,.901))
        curve((.982,.941),(.930,.966),(.887,.985))
        curve((.74,.995),(.25,.995),(.105,.985))
        curve((.058,.968),(.012,.946),(.012,.901))
        p.lineTo(*pt(.012,.17))
        curve((.014,.126),(.077,.067),(.089,.046))
        curve((.083,.035),(.083,.024),(.095,.019))
        p.close()
    else:
        p.rect(dx,dy-dh,dw,dh)
    c.clipPath(p,stroke=0)
    c.drawImage(im,dx-sx*scale,dy+(sy-ih)*scale,width=iw*scale,height=ih*scale,mask='auto')
    c.restoreState()
def clip_photo():
    # Use the generated photographic region as a clipped PDF image, leaving source intact.
    im=ImageReader(str(OUT/'steersman-outside.png'));iw,ih=im.getSize()
    sx,sy,sw,sh=995,506,339,530
    x,y,w,h=204,99,86,94
    scale=max(w*mm/sw,h*mm/sh)
    c.saveState();p=c.beginPath();p.rect(x*mm,H-(y+h)*mm,w*mm,h*mm);c.clipPath(p,stroke=0)
    c.drawImage(im,x*mm-sx*scale,H-y*mm+(sy-ih)*scale,width=iw*scale,height=ih*scale)
    c.restoreState()

# Outside: fold-in flap / back cover / front cover. Fold positions 97 and 197 mm.
box(0,0,297,210,CREAM);box(97,0,100,210,NAVY)
x=7;w=83;y=8
y=head('The Premium Draft<br/>Experience for Your Venue',x,y,w,18)+3
y=para('Steersman Brewery delivers craft beer and natural fruit hard sodas to more than 150 bars, restaurants, hotels, and hospitality venues across Vietnam.',x,y,w,8.5)+3
y=para('Our dedicated HoReCa draft program is designed to help hospitality partners build a high-quality draft beverage offering with minimal operational complexity. From professional dispensing equipment and reliable keg supply to technical support and a diverse beverage portfolio, Steersman provides a complete draft solution with no upfront equipment investment required.',x,y,w,8.5)+5
rule(x,y,w);y+=4
y=head('Nationwide<br/>Distribution Network',x,y,w,17)+3
y=para('Our dedicated regional supply hubs ensure reliable cold-chain logistics, rapid keg delivery, and responsive technical support for hospitality partners across Vietnam.',x,y,w,8.5)+4
for title,body in [('Hanoi Distribution Hub','Serving restaurants, hotels, bars, and nightlife venues throughout Northern Vietnam.'),('Hoi An Distribution Hub','Supporting resorts, beach clubs, restaurants, hotels, and hospitality venues across Da Nang, Hoi An, and the Central Coast.'),('Ho Chi Minh City Distribution Hub','Our core Southern distribution and brewery service hub, providing consistent keg supply and technical support throughout Southern Vietnam.')]:
    y=head(title,x,y,w,10.4)+1;y=para(body,x,y,w,8.3)+3
y=para('With strategically located regional hubs, Steersman helps ensure stable product availability, timely deliveries, and dependable equipment service for HoReCa partners nationwide.',x,y,w,8.3)
print('outside flap ends',y)
x=104;w=86;y=9
y=head('Draft Solutions<br/>for Your Venue',x,y,w,23,WHITE)+4
rule(x,y,25);y+=5
y=para('Bring Steersman draft beverages directly to your hotel, resort, restaurant, bar, beach club, or hospitality venue with professional equipment support and dependable keg supply.',x,y,w,9,color=WHITE)+4
y=head('Our team can arrange:',x,y,w,12,GOLD)+3
for t in ['Complimentary 2-Tap Kegerator installation','Draft product tasting','Regular keg delivery','Equipment setup and technical support','Ongoing beverage supply for hospitality partners']:
    y=para('• '+t,x,y,w,9,color=WHITE)+2.3
y+=2;rule(x,y,w);y+=4
y=para('Contact our sales representatives to arrange a draft tasting and discuss the most suitable setup for your venue.',x,y,w,9,color=WHITE)+5
for name,phone,email in [('Wayne Su','0903 409 590','wayne.su@steersman-brewery.com'),('Ben Nguyen','0989 840 071','ben@steersman-brewery.com'),('Ma Phuc','0348 952 025','phuc@steersman-brewery.com'),('Manuel Alvarado','0357 490 265','manny@steersman-brewery.com'),('Phuc Hung','0934 824 285','hung@steersman-brewery.com')]:
    y=head(name,x,y,w,10.5,GOLD)+.5
    y=para(phone+'<br/>'+email,x,y,w,8,color=WHITE,leading=8.8)+2
logo(x,197,w,True);print('contact ends',y)
x=204;w=86
logo(x,10,w);rule(x,24,22)
head('HoReCa',x,30,w,20)
head('DRAFT BEER<br/>SOLUTION',x,41,w,29)
para('Elevate Your Beverage Program<br/>with Compact Draft Solutions',x,68,w,12,'Bricolage')
para('Craft beer &amp; natural fruit hard sodas',x,82,w,9.4)
box(x,90,w,7,GOLD);para('150+ hospitality venues across Vietnam',x+2,91.3,w-4,9,'CommissionerBold')
clip_photo()
box(x,178,w,15,GOLD);head('NO UPFRONT<br/>EQUIPMENT INVESTMENT*',x+3,180,w-6,13)
para('*For qualifying partner venues under a continuous keg supply agreement.',x,197,w,7.5)
c.showPage()

# Inside: equipment / craft beers / hard sodas. Fold positions 100 and 200 mm.
box(0,0,297,210,CREAM);box(0,0,100,210,NAVY)
x=7;w=86;y=9
logo(x,y,w,True);y=23
y=head('Complimentary<br/>2-Tap Kegerator<br/>Program',x,y,w,24,WHITE)+5
y=para('Our compact 2-tap kegerator system is designed specifically for hospitality venues that want professional draft service without taking up valuable bar space.',x,y,w,9,color=WHITE)+6
items=[('Zero Equipment Investment','High-performance 2-tap kegerators are provided complimentary to qualifying partner venues under a continuous keg supply agreement.'),('Compact, Space-Saving Design','Ideal for hotel bars, restaurants, cafés, beach clubs, poolside outlets, and other venues where counter and service space are limited.'),('Dual-Tap Flexibility','Accommodates and chills two slim 20L kegs simultaneously, allowing venues to offer two different beverages at the same time—for example, a craft beer alongside a refreshing fruit hard soda.'),('Reliable Draft Performance','The temperature-controlled dispensing system helps maintain consistent serving quality, stable foam retention, and efficient draft operation with minimal product loss.')]
for title,body in items:
    y=head(title,x,y,w,11.8,GOLD)+2;y=para(body,x,y,w,9,color=WHITE)+5
rule(x,188,w);head('2 TAPS  /  2 × 20L SLIM KEGS',x,193,w,12,GOLD)
print('equipment ends',y)
x=107;w=86
head('Craft Beers',x,9,w,24)
para('DRAFT PORTFOLIO / PRICE PER 20L KEG*',x,21,w,7.6,'CommissionerBold')
para('All Steersman draft products come in compact 20-liter slim kegs, designed to fit the complimentary 2-tap kegerator system.',x,27,w,8,leading=9.5)
beers=[('Flying Bees Honey Ale','4.9','Light golden ale with gentle malt sweetness and a smooth honey finish.','1,800,000'),('Dark Horse Brown Ale','5.5','Rich dark-brown ale with balanced caramel, coffee, and medium-bodied malt notes.','1,800,000'),('Space Pirate Lager','4.2','Smooth pale-gold lager with tropical Galaxy hop character and subtle peach aromas.','2,000,000'),('Hoppy Monster Session IPA','6.0','Vibrant citrus, floral, and tropical hop notes with a clean and dry finish.','2,000,000')]
for i,(name,abv,body,price) in enumerate(beers):
    row_y=43+i*36.5;rule(x,row_y,w)
    # Beer.png: Flying Bees / Hoppy Monster / Dark Horse / Space Pirate.
    src_index=[0,2,3,1][i]
    bounds=[(.015,.091,.232,.960),(.258,.091,.472,.960),(.509,.091,.724,.960),(.753,.091,.966,.960)][src_index]
    product_photo(OUT/'Beer-transparent.png',bounds,x,row_y+2.5,22,32)
    tx=x+26;tw=w-26
    yy=head(name,tx,row_y+2.5,tw,11,)+1
    yy=para(abv+'% ABV',tx,yy,tw,8,'CommissionerBold',leading=9.2)+1.2
    yy=para(body,tx,yy,tw,8,leading=9.5)
    assert yy<row_y+30.5,(name,yy,row_y)
    para(price+' VND',tx,row_y+30.5,tw,10.8,'CommissionerBold')
x=207;w=83
head('Craft Hard Sodas',x,9,w,22)
para('PRICE PER 20L KEG*',x,21,w,7.6,'CommissionerBold')
para('Natural fruit hard sodas.<br/>Aroma, flavor &amp; mouthfeel.',x,27,w,8,leading=9.5)
sodas=[('Mango','4.9','Aroma: Fresh mango with a hint of sourness.\nFlavor: Ripe mango with slight lime tartness.\nMouthfeel: Juicy and fizzy, with a medium-sweet aftertaste.','1,500,000'),('Pink Guava','5.0','Aroma: Fresh pink guava with bubble gum sweetness.\nFlavor: Gentle sweetness of pink guava.\nMouthfeel: Slightly bodied and well carbonated.','1,650,000'),('Peach','5.5','Aroma: Peach blended with citrus.\nFlavor: Gentle sweetness of peach.\nMouthfeel: Slightly bodied and well carbonated.','1,650,000'),('Tropical Punch','6.9','Aroma: Fresh lychee with a hint of tropical fruit sweetness.\nFlavor: Gentle lychee sweetness with subtle tartness.\nMouthfeel: Refreshing and light bodied.','1,700,000')]
for i,(name,abv,body,price) in enumerate(sodas):
    row_y=43+i*36.5;rule(x,row_y,w)
    # Can.png: Tropical Punch / Pink Guava / Mango / Peach. Original old labels.
    src_index=[2,1,3,0][i]
    bounds=[(.008,.364,.250,.775),(.253,.364,.495,.775),(.498,.364,.740,.775),(.743,.364,.985,.775)][src_index]
    source=OUT/'Can-mango-yellow.png' if name=='Mango' else AS/'Can.png'
    product_photo(source,bounds,x,row_y+3,24,31)
    tx=x+27;tw=w-27;yy=head(name,tx,row_y+2.5,tw,11)+1
    yy=para(abv+'% ABV  /  0 IBU',tx,yy,tw,7.8,'CommissionerBold',leading=9)+1
    yy=para(body,tx,yy,tw,7.5,leading=8.5)
    assert yy<row_y+30.5,(name,yy,row_y)
    para(price+' VND',tx,row_y+30.5,tw,10.5,'CommissionerBold')
rule(107,190,183)
para('*Prices exclude VAT. Complimentary 2-Tap Kegerator is available for qualifying partner venues under a continuous keg supply agreement.',107,194,183,8)
c.save()
final_pdf=OUT/'Steersman-HoReCa-English-5-Contacts.pdf'
pdf=pdfium.PdfDocument(str(final_pdf))
for i,p in enumerate(pdf):
    p.render(scale=2).to_pil().save(OUT/f'brochure-english-5contacts-preview-{i+1}.png')
    side=['Outside','Inside'][i]
    p.render(scale=600/72).to_pil().save(OUT/f'Steersman-{side}-English-5-Contacts-600dpi.png',dpi=(600,600),compress_level=6)
text='\n'.join(p.extract_text() for p in PdfReader(str(final_pdf)).pages)
(OUT/'verified-copy-english-5contacts.txt').write_text(text,encoding='utf-8')
for s in ['0903 409 590','0989 840 071','0348 952 025','0357 490 265','0934 824 285','hung@steersman-brewery.com','1,700,000 VND','6.9% ABV','6.0% ABV','wayne.su@steersman-brewery.com']:
    assert s in text,s
print('2 pages, exact A4 landscape, text checks passed')
