from pathlib import Path
import math, json, hashlib, zipfile, shutil, re, os
from xml.sax.saxutils import escape
from reportlab.pdfgen import canvas
from reportlab.lib.colors import CMYKColor, CMYKColorSep, HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output' / 'Hoppy-Monster-Standee-100x160cm-PRINT-2026-10-16'
for sub in ['01-PRINT-PDF', '02-VECTOR-CUT', '03-PREVIEWS', '04-GUIDE', '05-SOURCE']:
    (OUT/sub).mkdir(parents=True, exist_ok=True)
MM = 72/25.4
W,H = 1000,1600
PALETTE = {
    'black': ('#101312', (0,0,0,1)),
    'green': ('#58B440', (.65,0,.95,0)),
    'light': ('#78C654', (.49,0,.81,0)),
    'dark': ('#32933B', (.78,.06,.93,.10)),
    'yellow': ('#FFE22D', (0,.07,.96,0)),
    'purple': ('#4653A1', (.75,.68,0,0)),
    'red': ('#D92352', (0,.96,.61,0)),
    'cream': ('#FFF0C7', (.02,.04,.23,0)),
    'white': ('#FFF9EB', (0,.01,.07,0)),
}

class P:
    def __init__(self): self.cmd=[]
    def M(self,x,y): self.cmd.append(('M',x,y)); return self
    def L(self,x,y): self.cmd.append(('L',x,y)); return self
    def C(self,*v): self.cmd.append(('C',*v)); return self
    def Q(self,*v): self.cmd.append(('Q',*v)); return self
    def Z(self): self.cmd.append(('Z',)); return self
    def svg(self): return ' '.join(c[0]+(' '.join(f'{n:g}' for n in c[1:])) for c in self.cmd)
    def pdf(self,c, p=None):
        p=p or c.beginPath(); cur=(0,0); start=(0,0)
        for a in self.cmd:
            if a[0]=='M': p.moveTo(*a[1:]); cur=start=a[1:]
            elif a[0]=='L': p.lineTo(*a[1:]); cur=a[1:]
            elif a[0]=='C': p.curveTo(*a[1:]); cur=a[-2:]
            elif a[0]=='Q':
                qx,qy,x,y=a[1:]; x0,y0=cur
                p.curveTo(x0+2*(qx-x0)/3,y0+2*(qy-y0)/3,x+2*(qx-x)/3,y+2*(qy-y)/3,x,y);cur=(x,y)
            else: p.close();cur=start
        return p
    def sample(self,steps=40):
        points=[];cur=(0,0);start=(0,0)
        for a in self.cmd:
            if a[0]=='M': cur=start=a[1:];points.append(cur)
            elif a[0]=='L':cur=a[1:];points.append(cur)
            elif a[0] in ['C','Q']:
                x0,y0=cur
                for i in range(1,steps+1):
                    t=i/steps;u=1-t
                    if a[0]=='C':
                        x1,y1,x2,y2,x3,y3=a[1:];pt=(u**3*x0+3*u*u*t*x1+3*u*t*t*x2+t**3*x3,u**3*y0+3*u*u*t*y1+3*u*t*t*y2+t**3*y3)
                    else:
                        x1,y1,x2,y2=a[1:];pt=(u*u*x0+2*u*t*x1+t*t*x2,u*u*y0+2*u*t*y1+t*t*y2)
                    points.append(pt)
                cur=pt
            else:points.append(start);cur=start
        return points

OUTER=(P().M(100,1600).L(900,1600).Q(925,1600,925,1575).L(925,560)
    .Q(925,530,950,510).C(995,495,1000,470,1000,435).C(1000,390,975,360,945,350)
    .C(935,290,930,230,915,180).L(900,25).Q(898,0,885,0)
    .C(875,100,830,135,780,150).Q(750,160,735,185)
    .C(680,155,620,145,565,145).L(545,95).Q(500,30,455,95).L(435,145)
    .C(380,145,320,155,265,185).Q(250,160,220,150)
    .C(170,135,125,100,115,0).Q(102,0,100,25).L(85,180)
    .C(70,230,65,290,55,350).C(25,360,0,390,0,435).C(0,470,5,495,50,510)
    .Q(75,530,75,560).L(75,1575).Q(75,1600,100,1600).Z())

# Rounded cut transitions keep all four teeth tips part of the solid perimeter.
MOUTH=(P().M(300,445).C(306,430,330,422,352,420).Q(365,420,368,438)
    .L(370,451).Q(372,464,388,464).L(416,464).Q(430,464,432,450)
    .L(434,429).Q(436,416,450,416).L(480,416).Q(493,416,494,432)
    .L(495,451).Q(496,466,512,466).L(538,466).Q(553,466,554,450)
    .L(555,431).Q(556,416,570,418).L(600,421).Q(614,423,614,439)
    .L(614,458).Q(614,474,630,476).L(660,480).Q(677,484,681,466).L(685,450)
    .Q(712,458,735,480).C(755,500,750,540,735,595).L(721,638)
    .Q(717,650,727,644).C(765,613,795,572,803,520)
    .C(840,610,850,740,850,880).L(850,1055)
    .C(850,1135,820,1200,800,1240).C(790,1265,780,1276,765,1283)
    .Q(760,1260,754,1234).L(736,1180).Q(732,1169,723,1175)
    .L(695,1235).Q(690,1245,690,1263).L(687,1305).Q(685,1320,669,1324)
    .L(642,1330).Q(625,1333,625,1312).L(624,1295).Q(623,1280,610,1283)
    .L(585,1288).Q(574,1290,574,1305).L(574,1335).Q(573,1350,556,1350)
    .L(525,1351).Q(509,1351,509,1335).L(509,1310).Q(509,1296,494,1296)
    .L(468,1296).Q(453,1296,453,1312).L(453,1337).Q(453,1350,435,1347)
    .L(405,1341).Q(390,1339,390,1323).L(391,1305).Q(392,1289,377,1285)
    .L(352,1279).Q(337,1276,337,1293).L(337,1306).Q(336,1320,319,1314)
    .L(300,1306).Q(285,1298,285,1280).L(284,1255).Q(283,1240,275,1231)
    .L(250,1179).Q(243,1163,236,1180).L(219,1238).Q(214,1252,208,1265)
    .C(190,1240,176,1197,165,1150).C(150,1088,150,1010,150,920).L(150,820)
    .C(150,700,160,595,197,520).C(205,572,235,613,273,644)
    .Q(283,650,279,638).L(265,595).C(250,540,245,500,265,475)
    .Q(280,455,300,445).Z())

RING=P();RING.cmd=OUTER.cmd+MOUTH.cmd
ITEMS=[]
def path(p,fill,stroke=None,sw=0): ITEMS.append(('path',p,fill,stroke,sw))
def oval(x,y,rx,ry,fill,stroke=None,sw=0): ITEMS.append(('oval',(x,y,rx,ry),fill,stroke,sw))

# Main face and horn artwork, all physical units in millimetres.
path(OUTER,'green')
path(P().M(435,160).L(460,99).Q(500,50,540,99).L(565,160).Z(),'purple','black',12)
left_horn=(P().M(69,356).C(76,286,76,241,91,185).L(107,30)
    .C(122,105,164,145,223,165).Q(254,174,275,202)
    .C(220,228,158,286,133,358).Z())
horn_back=(P().M(55,350).C(65,250,70,150,100,25).Q(102,0,115,0)
    .C(125,100,170,135,220,150).Q(250,160,265,185).C(220,215,158,285,133,358).Z())
path(horn_back,'black')
horn_back_right=P();horn_back_right.cmd=[tuple([a[0]]+[1000-v if i%2==0 else v for i,v in enumerate(a[1:])]) if a[0]!='Z' else a for a in horn_back.cmd]
path(horn_back_right,'black')
path(left_horn,'yellow','black',13)
right_horn=P();right_horn.cmd=[tuple([a[0]]+[1000-v if i%2==0 else v for i,v in enumerate(a[1:])]) if a[0]!='Z' else a for a in left_horn.cmd]
path(right_horn,'yellow','black',13)
for x,y,r in [(129,180,26),(158,249,28),(871,180,26),(842,249,28)]:oval(x,y,r,r,'purple')
path(P().M(315,224).C(390,181,596,180,683,224).C(590,206,412,207,315,224).Z(),'light')

# Eye rings and pupils are smooth native vector ellipses.
for x in [122,878]:
    oval(x,421,109,117,'green','black',13)
    oval(x,417,89,95,'cream','black',11)
    iris=x+25 if x<500 else x-25
    oval(iris,409,49,63,'red')
    oval(iris+8 if x<500 else iris-8,406,29,39,'black')
for x in [461,539]:oval(x,349,18,23,'black')

# Black mouth surround and solid cream teeth, clipped to the solid board.
path(P().M(189,548).C(115,452,255,372,500,372).C(745,372,885,452,811,548)
    .C(855,690,892,1008,848,1206).C(816,1367,696,1449,500,1450)
    .C(304,1449,184,1367,152,1206).C(108,1008,145,690,189,548).Z(),'black')
path(P().M(188,525).C(175,420,315,386,500,386).C(685,386,825,420,812,525)
    .L(733,668).Q(710,680,709,651).L(744,475)
    .C(650,520,350,520,256,475).L(291,651).Q(290,680,267,668).Z(),'cream','black',10)
path(P().M(175,1170).C(172,1147,205,1155,217,1185).L(252,1230)
    .C(340,1220,660,1220,748,1230).L(783,1185).C(795,1155,828,1147,825,1170)
    .C(849,1280,767,1403,500,1405).C(233,1403,151,1280,175,1170).Z(),'cream','black',11)
for x,y,dx in [(297,404,-12),(364,394,4),(432,389,2),(494,386,1),(556,391,-1),(619,399,-4),(684,416,1)]:
    path(P().M(x,y).Q(x+dx,y+26,x+dx,y+79),None,'black',9)
for x,y,dx in [(288,1299,-30),(337,1321,-11),(390,1343,-3),(454,1357,-1),(509,1358,0),(574,1350,2),(625,1336,9),(691,1309,22)]:
    path(P().M(x,y).Q(x+dx,y+33,x+dx,y+63),None,'black',9)

# Graphic fur: deliberate large vector marks remain crisp at exhibition size.
left_marks=[
 P().M(100,571).L(130,536).L(117,599).L(145,568).L(120,651).L(125,611).L(100,645).Z(),
 P().M(100,720).L(128,669).L(111,751).L(140,717).L(115,812).L(118,765).L(101,801).Z(),
 P().M(100,897).L(128,834).L(113,927).L(135,898).L(111,994).L(116,946).L(99,977).Z(),
 P().M(99,1064).L(125,1008).L(115,1090).L(140,1061).L(126,1152).L(121,1115).L(104,1148).Z(),
 P().M(101,1246).L(119,1197).L(143,1266).L(135,1236).L(170,1294).L(144,1277).L(153,1320).Z(),
 P().M(111,1398).L(125,1346).L(160,1418).L(148,1379).L(192,1451).L(161,1426).L(177,1469).Z(),
]
for p in left_marks:
    path(p,'black')
    right=P();right.cmd=[tuple([a[0]]+[1000-v if i%2==0 else v for i,v in enumerate(a[1:])]) if a[0]!='Z' else a for a in p.cmd]
    path(right,'black')
path(P().M(236,1480).C(385,1540,614,1540,764,1480).C(687,1549,314,1549,236,1480).Z(),'dark')
for x,y in [(240,1491),(315,1516),(390,1537),(565,1537),(640,1516),(715,1491)]:
    path(P().M(x,y).L(x+30,y+32).L(x+11,y-8).L(x+54,y+24).L(x+32,y-20).Z(),'black')

def color_pdf(c,key,stroke=False):
    col=CMYKColor(*PALETTE[key][1]); (c.setStrokeColor if stroke else c.setFillColor)(col)

def art_pdf(c):
    c.saveState();c.setLineJoin(1);c.setLineCap(1)
    color_pdf(c,'black');color_pdf(c,'black',True);c.setLineWidth(6)
    c.drawPath(RING.pdf(c),fill=1,stroke=1,fillMode=0) # 3 mm bleed at both cut edges.
    c.clipPath(RING.pdf(c),stroke=0,fill=0,fillMode=0)
    for kind,geom,fill,stroke,sw in ITEMS:
        if fill:color_pdf(c,fill)
        if stroke:color_pdf(c,stroke,True);c.setLineWidth(sw)
        if kind=='path':c.drawPath(geom.pdf(c),fill=bool(fill),stroke=bool(stroke),fillMode=0)
        else:
            x,y,rx,ry=geom;c.ellipse(x-rx,y-ry,x+rx,y+ry,fill=bool(fill),stroke=bool(stroke))
    color_pdf(c,'black',True);c.setLineWidth(14)
    c.drawPath(OUTER.pdf(c),fill=0,stroke=1);c.drawPath(MOUTH.pdf(c),fill=0,stroke=1)
    c.restoreState()

def spot_cuts_pdf(c):
    c.saveState();c.setLineWidth(.25/MM);c.setLineJoin(1);c.setStrokeOverprint(True)
    for p,name,alt in [(OUTER,'CutContour',(0,1,0,0)),(MOUTH,'CutMouth',(1,0,0,0))]:
        c.setStrokeColor(CMYKColorSep(*alt,spotName=name));c.drawPath(p.pdf(c),stroke=1,fill=0)
    c.restoreState()

def write_pdf(name,bleed=0,art=True,cuts=False):
    f=OUT/'01-PRINT-PDF'/name
    c=canvas.Canvas(str(f),pagesize=((W+bleed*2)*MM,(H+bleed*2)*MM),pageCompression=1,pdfVersion=(1,4))
    c.setTitle('Steersman Hoppy Monster | 1000 x 1600 mm | 1:1')
    c.setAuthor('Steersman | production artwork')
    c.setSubject('Native CMYK vector artwork; cut mouth; dimensions in millimetres. Print at 100%.')
    c.saveState();c.translate(bleed*MM,(H+bleed)*MM);c.scale(MM,-MM)
    if art:art_pdf(c)
    if cuts:spot_cuts_pdf(c)
    c.restoreState();c.showPage();c.save()
    reader=PdfReader(f);writer=PdfWriter();writer.clone_document_from_reader(reader)
    pg=writer.pages[0];pg.trimbox=RectangleObject([bleed*MM,bleed*MM,(W+bleed)*MM,(H+bleed)*MM])
    pg.bleedbox=RectangleObject([0,0,(W+2*bleed)*MM,(H+2*bleed)*MM]);pg.artbox=pg.trimbox
    writer.add_metadata({'/Title':'Hoppy Monster - 1000 x 1600 mm - 1:1','/Subject':'100% actual size. Cyan CutMouth is a removable interior. Magenta CutContour is outer cut. No raster art.'})
    with open(f,'wb') as fp:writer.write(fp)
    return f

def art_svg():
    s=[f'<defs><clipPath id="board-ring"><path d="{RING.svg()}" clip-rule="evenodd"/></clipPath></defs>',
       f'<path d="{RING.svg()}" fill="#101312" stroke="#101312" stroke-width="6" fill-rule="evenodd" stroke-linejoin="round"/>',
       '<g clip-path="url(#board-ring)" stroke-linejoin="round" stroke-linecap="round">']
    for kind,g,fill,stroke,sw in ITEMS:
        attrs=f'fill="{PALETTE[fill][0] if fill else "none"}"'
        if stroke:attrs+=f' stroke="{PALETTE[stroke][0]}" stroke-width="{sw:g}"'
        if kind=='path':s.append(f'<path d="{g.svg()}" {attrs}/>')
        else:
            x,y,rx,ry=g;s.append(f'<ellipse cx="{x:g}" cy="{y:g}" rx="{rx:g}" ry="{ry:g}" {attrs}/>')
    for p in [OUTER,MOUTH]:s.append(f'<path d="{p.svg()}" fill="none" stroke="#101312" stroke-width="14"/>')
    s.append('</g>');return '\n'.join(s)

def write_svg(name,mode):
    prefix=f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" width="1000mm" height="1600mm" viewBox="0 0 1000 1600">'
    body=art_svg() if mode!='cut' else ''
    if mode in ['layered','cut']:
        body='<g id="ARTWORK" inkscape:groupmode="layer" inkscape:label="ARTWORK_CMYK_REFERENCE">'+body+'</g>'
        for p,layer_name,color in [(OUTER,'CUT_OUTER','#ff00ff'),(MOUTH,'CUT_MOUTH_REMOVE','#00b9e5')]:
            hidden=' style="display:none"' if mode=='layered' else ''
            body+=f'<g id="{layer_name}" inkscape:groupmode="layer" inkscape:label="{layer_name}"{hidden}><path d="{p.svg()}" fill="none" stroke="{color}" stroke-width="0.088194"/></g>'
    target=OUT/'02-VECTOR-CUT'/name;target.write_text(prefix+'\n<title>Hoppy Monster - 1000 x 1600 mm</title>\n'+body+'\n</svg>',encoding='utf-8')
    return target

def inside(pt,poly):
    x,y=pt;hit=False
    for (x1,y1),(x2,y2) in zip(poly,poly[1:]+poly[:1]):
        if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1:hit=not hit
    return hit

def specs():
    op=OUTER.sample(100);mp=MOUTH.sample(100)
    bb=lambda p:[min(x for x,y in p),min(y for x,y in p),max(x for x,y in p),max(y for x,y in p)]
    ob,mb=bb(op),bb(mp)
    assert all(abs(v-e)<.01 for v,e in zip(ob,[0,0,1000,1600])),ob
    assert all(inside(p,op) for p in mp),'Mouth cut crosses outer silhouette'
    assert all(inside((x,y),mp) for x in [220,350,500,650,780] for y in [700,850,1000]),'Shoulder clearance failed'
    return {'finished_width_mm':W,'finished_height_mm':H,'outer_bounds_mm':ob,'mouth_bounds_mm':mb,
            'mouth_max_width_mm':round(mb[2]-mb[0],2),'mouth_max_height_mm':round(mb[3]-mb[1],2),
            'mouth_top_above_floor_mm':round(H-mb[1],2),'mouth_bottom_above_floor_mm':round(H-mb[3],2),
            'clear_shoulder_box_mm':{'width':560,'height':300,'x':220,'y_from_top':700},
            'print_bleed_mm':3,'cut_line_pt':.25,'user_dimension_source':'User specified approx 160 cm high and 100 cm wide; no site ruler photo supplied.',
            'usage':'Seated on a low stool / crouching behind frame. Not an upright walk-through doorway.',
            'artwork':'Native vector adaptation of approved open-mouth Hoppy concept; not a raster enlargement or an unmodified original mascot.'}

def text(c,x,y,t,size=9,font='Regular',color='#17251d'):
    c.setFillColor(HexColor(color));c.setFont(font,size);c.drawString(x*MM,y*MM,t)

def line(c,x1,y1,x2,y2,col='#748078',width=.25):
    c.setStrokeColor(HexColor(col));c.setLineWidth(width*MM);c.line(x1*MM,y1*MM,x2*MM,y2*MM)

def arrow(c,x1,y1,x2,y2,col='#54675d'):
    line(c,x1,y1,x2,y2,col,.3)
    dx,dy=x2-x1,y2-y1;theta=math.atan2(dy,dx)
    for x,y,a in [(x1,y1,theta),(x2,y2,theta+math.pi)]:
        for s in [-1,1]:line(c,x,y,x+2.4*math.cos(a+s*.45),y+2.4*math.sin(a+s*.45),col,.3)

def guide(spec):
    pdfmetrics.registerFont(TTFont('Regular',r'C:/Windows/Fonts/LiberationSans-Regular.ttf'))
    pdfmetrics.registerFont(TTFont('Bold',r'C:/Windows/Fonts/LiberationSans-Bold.ttf'))
    f=OUT/'04-GUIDE'/'05-Kich-thuoc-va-huong-dan-A3.pdf'
    c=canvas.Canvas(str(f),pagesize=(420*MM,297*MM),pageCompression=1)
    c.setTitle('Hoppy Monster - bản kích thước và cắt - 100 x 160 cm')
    c.setFillColor(HexColor('#f5f6f0'));c.rect(0,0,420*MM,297*MM,fill=1,stroke=0)
    text(c,16,277,'HOPPY MONSTER / PHOTO CUT-OUT',18,'Bold')
    text(c,16,266,'KHỔ THÀNH PHẨM 100 × 160 cm  |  ARTWORK VECTOR  |  TỶ LỆ FILE IN 1:1',9,'Bold')
    text(c,16,255,'Bản này để xem kích thước, KHÔNG dùng thay file in. Đơn vị trên hình: mm.',8)
    sx,sy,sc=39,33,.126
    c.saveState();c.translate(sx*MM,(sy+H*sc)*MM);c.scale(sc*MM,-sc*MM);art_pdf(c)
    c.setLineWidth(2.5)
    for p,col in [(OUTER,'#ed008c'),(MOUTH,'#009fca')]:
        c.setStrokeColor(HexColor(col));c.drawPath(p.pdf(c),fill=0,stroke=1)
    c.restoreState()
    # Grey hatch inside the waste area in guide only.
    c.saveState();c.translate(sx*MM,(sy+H*sc)*MM);c.scale(sc*MM,-sc*MM)
    c.clipPath(MOUTH.pdf(c),stroke=0,fill=0);c.setStrokeColor(HexColor('#d7dfd8'));c.setLineWidth(1.4)
    for z in range(-1500,2000,50):c.line(z,1500,z+1600,-100)
    c.restoreState()
    arrow(c,sx,sy-9,sx+W*sc,sy-9);text(c,sx+43,sy-15,'1000 mm / 100 cm',9,'Bold')
    arrow(c,sx-10,sy,sx-10,sy+H*sc);c.saveState();c.translate((sx-16)*MM,(sy+66)*MM);c.rotate(90);text(c,0,0,'1600 mm / 160 cm',9,'Bold');c.restoreState()
    text(c,sx+32,sy+98,'KHOÉT RỖNG',10,'Bold','#008aad')
    text(c,sx+27,sy+90,'BỎ TOÀN BỘ PHẦN NÀY',6.6,'Bold','#008aad')
    tx=192
    text(c,tx,235,'01  ĐƯỜNG CẮT',12,'Bold')
    line(c,tx,226,tx+12,226,'#ed008c',.6);text(c,tx+17,224,'Magenta / CutContour: cắt viền ngoài.',9)
    line(c,tx,214,tx+12,214,'#009fca',.6);text(c,tx+17,212,'Cyan / CutMouth: khoét và bỏ phần miệng.',9)
    text(c,tx,199,'Đường cắt là tâm dao. Nhà in bù dao theo vật liệu.',8)
    text(c,tx,186,'02  Ô MIỆNG THỰC TẾ',12,'Bold')
    text(c,tx,174,f'Rộng tối đa {spec["mouth_max_width_mm"]/10:.1f} cm × cao {spec["mouth_max_height_mm"]/10:.1f} cm.',9)
    text(c,tx,163,f'Đỉnh ô cách sàn {spec["mouth_top_above_floor_mm"]/10:.1f} cm; đáy ô {spec["mouth_bottom_above_floor_mm"]/10:.1f} cm.',9)
    text(c,tx,152,'Vùng vai kiểm tra được: rộng 56 cm × cao 30 cm.',9)
    text(c,tx,141,'Người lớn ngồi ghế thấp hoặc khom/ngồi xổm phía sau.',8.7,'Bold')
    text(c,tx,131,'Khổ 160 cm không phải khung để đứng thẳng bước xuyên.',8)
    text(c,tx,116,'03  GỬI NHÀ IN',12,'Bold')
    rows=[
      'In mặt trước từ PDF CMYK, chọn Actual size / 100%.',
      'PDF bleed có khổ giấy 1006 × 1606 mm, bleed 3 mm.',
      'TrimBox đúng 1000 × 1600 mm; không Fit to page.',
      'Có bleed đen 3 mm cả ngoài viền và vào vùng khoét.',
      'Spot CutContour / CutMouth chỉ dùng cho dao, không in.',
      'SVG layered có 2 layer cắt riêng, mặc định ẩn.',
      'Nhà in chốt tấm cứng, gia cường, chân chống/đế rời.',
      'Không cộng chiều cao chân đế vào khổ artwork 160 cm.',
      'ICC máy/RIP và độ bền chân đế do nhà in kiểm tra.',
    ]
    for i,t in enumerate(rows):text(c,tx,104-i*9,t,8)
    text(c,16,11,'16/10/2026  |  Kích thước theo yêu cầu khách; chưa đo vị trí thật tại quán. Không có chữ/khay vé trên artwork.',7.5)
    c.showPage();c.save();return f

def calibration():
    f=OUT/'04-GUIDE'/'06-Thuoc-kiem-tra-100mm-A4.pdf'
    c=canvas.Canvas(str(f),pagesize=(210*MM,297*MM));c.setTitle('Actual-size 100 mm calibration')
    text(c,20,270,'THƯỚC KIỂM TRA TỶ LỆ IN',16,'Bold')
    text(c,20,256,'In trang A4 này với Actual size / 100%.',10)
    text(c,20,246,'Đo đoạn dưới bằng thước thật: phải đúng 100 mm.',10)
    line(c,30,205,130,205,'#17251d',.35)
    for i in range(101):
        h=8 if i%10==0 else 5 if i%5==0 else 2.5;line(c,30+i,205,30+i,205-h,'#17251d',.2)
        if i%10==0:text(c,28+i,190,str(i),8)
    text(c,30,218,'100 mm / 10 cm',12,'Bold')
    text(c,20,166,'Khổ standee: rộng 1000 mm × cao 1600 mm.',10)
    text(c,20,155,'Đường cắt không bao gồm chân đế rời.',10)
    text(c,20,138,'Trang này không thay thế đo vị trí đặt tại quán.',9)
    c.showPage();c.save();return f

def main():
    spec=specs();(OUT/'04-GUIDE'/'SPECIFICATIONS.json').write_text(json.dumps(spec,ensure_ascii=False,indent=2),encoding='utf-8')
    write_pdf('01-PRINT-TRIM-CMYK-1000x1600mm.pdf')
    write_pdf('02-PRINT-BLEED3mm-CMYK-1000x1600mm.pdf',3)
    write_pdf('03-PRINT-WITH-SPOT-CUT-BLEED3mm.pdf',3,cuts=True)
    write_pdf('04-CUT-ONLY-1000x1600mm.pdf',art=False,cuts=True)
    write_svg('Hoppy-ARTWORK-1000x1600mm.svg','art')
    write_svg('Hoppy-LAYERED-ART-AND-CUT-1000x1600mm.svg','layered')
    write_svg('Hoppy-CUT-ONLY-1000x1600mm.svg','cut')
    guide(spec);calibration()
    (OUT/'05-SOURCE'/'build_hoppy_standee_100x160.py').write_text(Path(__file__).read_text(encoding='utf-8'),encoding='utf-8')
    print(json.dumps(spec,ensure_ascii=True,indent=2),flush=True)

if __name__=='__main__':main()
