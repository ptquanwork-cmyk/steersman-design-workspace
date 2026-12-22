from pathlib import Path
import math, random, json
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from reportlab.graphics import renderPDF
from svglib.svglib import svg2rlg
import pypdfium2 as pdfium
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'output/combo-menu-hires'; OUT.mkdir(exist_ok=True)
AS=ROOT/'output/combo-assets-v2'
F=ROOT/'output/assets/fonts'
for n,f in [('Display','BricolageGrotesque-ExtraBold.ttf'),('Semi','BricolageGrotesque-SemiBold.ttf'),('Body','Commissioner-Regular.ttf'),('Bold','Commissioner-Bold.ttf')]:
    pdfmetrics.registerFont(TTFont(n,str(F/f)))
LOGO=svg2rlg(str(ROOT/'Package to understand Steerman/New Logo and Font/Logo/Logotype/Horizontal Version/SVG/3.Logotype_Horizontal_Anchor.svg'))
NAVY='#061F2D'; GOLD='#9C701A'; PAPER='#F6EBD4'
COMBOS=[
 ('SOLO COMBO','PERFECT FOR YOU','199K',['01 medium beer','Small Chicken Nuggets','Any 01 snack'],'combo-01-solo'),
 ('DOUBLE COMBO','MADE FOR TWO','315K',['02 medium beers','Medium Chicken Nuggets','Any 01 snack'],'combo-02-double'),
 ('PARTY COMBO','MADE FOR FRIENDS','585K',['04 medium beers','Large Chicken Nuggets','Any 02 snacks'],'combo-03-party'),
 ('ULTIMATE FEAST COMBO','FOR THE ULTIMATE EXPERIENCE','995K',['04 medium beers','Large Chicken Nuggets','Sausage platter + Any 02 snacks'],'combo-04-ultimate-feast')]
SNACKS=[('CARROTS &|CELERY','snack-01-carrots-celery'),('EDAMAME','snack-02-edamame'),('SMOKED STRING|CHEESE','snack-03-smoked-string-cheese'),('CURRY PUFFS','snack-04-curry-puffs'),('POTATO FRIES','snack-05-potato-fries'),('TATER TOTS','snack-06-tater-tots'),('FRIED CORN|RIBS','snack-07-fried-corn-ribs'),('KIMCHI','snack-08-kimchi')]

class Menu:
 def __init__(self,name,w,h):
    self.name=name; self.w=w; self.h=h
    self.c=canvas.Canvas(str(OUT/(name+'.pdf')),pagesize=(w*mm,h*mm),pageCompression=1)
    self.c.setTitle('Steersman Brewery - Combo Sets'); self.c.setAuthor('Steersman Brewery')
 def rect(self,x,y,w,h,col):
    c=self.c;c.setFillColor(HexColor(col));c.rect(x*mm,(self.h-y-h)*mm,w*mm,h*mm,stroke=0,fill=1)
 def line(self,x,y,w,col=GOLD):
    c=self.c;c.setStrokeColor(HexColor(col));c.setLineWidth(.22*mm);c.line(x*mm,(self.h-y)*mm,(x+w)*mm,(self.h-y)*mm)
 def text(self,t,x,y,s=8,font='Body',col=NAVY,align='left',maxw=None):
    if maxw:
      while pdfmetrics.stringWidth(t,font,s)>maxw*mm:s-=.1
    c=self.c;c.setFillColor(HexColor(col));c.setFont(font,s)
    method={'left':c.drawString,'center':c.drawCentredString,'right':c.drawRightString}[align]
    method(x*mm,(self.h-y)*mm-s*.8,t)
 def picture(self,n,x,y,w,h):
    p=AS/(n+'-white.png'); im=ImageReader(str(p));iw,ih=im.getSize(); z=min(w/iw,h/ih)
    dw,dh=iw*z,ih*z
    c=self.c;c.saveState();c.setBlendMode('Multiply')
    c.drawImage(im,(x+(w-dw)/2)*mm,(self.h-y-(h+dh)/2)*mm,dw*mm,dh*mm,mask='auto');c.restoreState()
 def paper(self):
    self.rect(0,0,self.w,self.h,PAPER)
    c=self.c;rng=random.Random(44)
    c.saveState();c.setFillColor(HexColor('#AF8B52'));c.setFillAlpha(.085)
    for _ in range(int(self.w*self.h*.16)):
      x=rng.uniform(0,self.w);y=rng.uniform(0,self.h);r=rng.uniform(.015,.065)
      c.circle(x*mm,y*mm,r*mm,stroke=0,fill=1)
    c.restoreState();c.setLineWidth(.28*mm);c.setStrokeColor(HexColor(GOLD))
    c.roundRect(4*mm,4*mm,(self.w-8)*mm,(self.h-8)*mm,2.2*mm,fill=0,stroke=1)
 def header(self,y=9):
    c=self.c;lw=self.w*.62;lh=lw*LOGO.height/LOGO.width
    c.saveState();c.translate((self.w-lw)/2*mm,(self.h-y-lh)*mm);c.scale(lw*mm/LOGO.width,lw*mm/LOGO.width);renderPDF.draw(LOGO,c,0,0);c.restoreState()
    self.text('COMBO SETS',self.w/2,y+lh+4,min(48,self.w*.31),'Display',align='center',maxw=self.w-20)
    self.text('GREAT BEER. GREAT BITES. BETTER TOGETHER.',self.w/2,y+lh+20,7.0 if self.w<160 else 9,'Bold',align='center',maxw=self.w-22)
 def combo(self,i,x,y,w,h,side=False):
    name,strap,price,ingredients,asset=COMBOS[i]
    if side:
      self.picture(asset,x,y,w*.53,h-1)
      tx=x+w*.55;tw=w*.45
      self.text(name,tx,y+3,13,'Display',maxw=tw)
      self.text(strap,tx,y+10,6.8,'Semi',maxw=tw)
      self.line(tx,y+16,tw)
      self.text(price,tx,y+19,29,'Display',GOLD)
      for j,t in enumerate(ingredients):self.text(t,tx,y+34+j*4.2,7.8,'Body',maxw=tw)
    else:
      ph=h-24
      self.picture(asset,x,y,w,ph)
      self.text(name,x+1,y+ph+1,12,'Display',maxw=w-2)
      self.text(strap,x+1,y+ph+6,6.3,'Semi',maxw=w-2)
      self.line(x+1,y+ph+10,w-2)
      self.text(price,x+1,y+ph+12,22,'Display',GOLD)
      tx=x+w*.41;tw=w*.58
      for j,t in enumerate(ingredients):self.text(t,tx,y+ph+12+j*3.3,7.0,'Body',maxw=tw)
 def snacks(self,y,rows=1,imgh=15):
    self.text('CHOOSE YOUR SNACK(S)',self.w/2,y,11,'Display',align='center')
    cols=8//rows;cw=(self.w-16)/cols
    for i,(label,n) in enumerate(SNACKS):
      row,col=divmod(i,cols);sx=8+col*cw;sy=y+6+row*(imgh+7)
      self.picture(n,sx,sy,cw,imgh)
      for j,t in enumerate(label.split('|')):self.text(t,sx+cw/2,sy+imgh+.6+j*2.5,5.8 if self.w<160 else 6.8,'Bold',align='center',maxw=cw-1)
 def happy(self,y):
    self.rect(7,y,self.w-14,9,NAVY)
    # Two deliberately separate lines keep the promotion readable at A5.
    self.text('DAILY HAPPY HOUR  |  6:00PM - 8:00PM',self.w/2,y+1.2,8,'Bold','#F6EBD4',align='center')
    self.text('15% OFF ALL MEDIUM OR LARGE BREWS',self.w/2,y+5,7.8,'Bold','#ECC463',align='center')
    self.text('NOT TO BE COMBINED WITH OTHER OFFERS OR PROMOTIONS.',self.w/2,y+11,5.4,'Body',align='center',maxw=self.w-18)
 def finish(self,pixelw):
    self.c.showPage();self.c.save()
    doc=pdfium.PdfDocument(str(OUT/(self.name+'.pdf')));page=doc[0]
    im=page.render(scale=pixelw/page.get_width()-1e-7).to_pil()
    dpi=pixelw/(self.w/25.4)
    im.save(OUT/(self.name+'.png'),dpi=(dpi,dpi))
    prev=page.render(scale=1100/page.get_width()).to_pil();prev.save(OUT/(self.name+'-preview.png'))
    text='\n'.join(p.extract_text() for p in PdfReader(OUT/(self.name+'.pdf')).pages)
    for term in ['199K','315K','585K','995K','Chicken Nuggets','EDAMAME','KIMCHI','15%']:
      assert term in text,term
    assert 'Karaage' not in text
    print(self.name, im.size, 'PDF mm',self.w,self.h,'text checks passed')

a=Menu('Steersman-Combo-A5-600dpi',148,210);a.paper();a.header(8)
for i in range(4):a.combo(i,8+(i%2)*68,40+(i//2)*62,64,61)
a.line(8,101,132);a.snacks(165,1,14);a.happy(192);a.finish(3496)

s=Menu('Steersman-Combo-Post-2160',210,210);s.paper();s.header(8)
for i in range(4):s.combo(i,8+(i%2)*100,47+(i//2)*57,94,55,True)
s.line(8,103,194);s.snacks(162,1,17);s.happy(192);s.finish(2160)

t=Menu('Steersman-Combo-Story-2160x3840',135,240);t.paper();t.header(9)
for i in range(4):t.combo(i,8+(i%2)*61,42+(i//2)*63,58,62)
t.line(8,104,119);t.snacks(170,2,16);t.happy(222);t.finish(2160)
