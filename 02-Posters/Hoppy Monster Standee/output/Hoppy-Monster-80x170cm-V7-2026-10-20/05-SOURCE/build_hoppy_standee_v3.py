from pathlib import Path
import importlib.util,json,hashlib,shutil
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
spec=importlib.util.spec_from_file_location('v2',HERE/'build_hoppy_standee_110x160.py')
v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
from shapely.ops import unary_union
from shapely.geometry import LineString,Polygon
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
P=v.P;MM=v.MM
OUT=ROOT/'output'/'Hoppy-Monster-Standee-110x160cm-SOLID-v3-2026-10-17'
GUIDE_TITLE='HOPPY MONSTER / SOLID FRAME V3'
GUIDE_FOOTER='17/10/2026 | V3 thay V2. Thay đổi ô khoét và đường dao; không dùng lại file cắt V2.'
for sub in ['01-PRINT-PDF','02-VECTOR-CUT','03-PREVIEWS','04-GUIDE','05-SOURCE']:(OUT/sub).mkdir(parents=True,exist_ok=True)
v.OUT=OUT

def group(ids):return [(v.parse_native(v.paths[i]),v.paths[i].get('fill'),i) for i in ids]
v.canonical['left_horn']=group([3983,3984,3985,4010,4013])
v.canonical['right_horn']=group([3986,3987,4011,4012])
v.canonical['center_horn']=group([3988,3989])
horns=(v.native_group('left_horn',9.5,205,40)+v.native_group('right_horn',9.5,755,0)+v.native_group('center_horn',9.5,485,35))
left_eye=v.native_group('left_eye',12,54,315)
rw=(v.bounds(v.canonical['right_eye'])[2]-v.bounds(v.canonical['right_eye'])[0])*12
right_eye=v.native_group('right_eye',12,1100-54-rw,315)
nostrils=v.native_group('nostrils',12,488,322)
mark=v.native_group('body_mark',7,483,1500)

# A single broad green body replaces separate overlapping eye sockets and cheek strips.
BODY=(P().M(110,1600).L(990,1600).Q(1080,1600,1080,1510).L(1080,640)
      .C(1080,590,1100,545,1100,445).C(1100,345,1010,310,940,320)
      .C(875,260,815,205,735,175).C(660,145,550,140,470,155)
      .C(360,170,280,235,230,310).C(150,285,55,315,20,410)
      .C(0,425,0,435,0,445).C(0,545,15,590,20,640)
      .L(20,1510).Q(20,1600,110,1600).Z())
HEAD_TOP=(P().M(230,310).C(280,235,360,170,470,155)
          .C(550,140,660,145,735,175).C(815,205,875,260,940,320))

# The real opening and all tooth silhouettes share one contour; no stray divider strokes.
MOUTH=(P().M(340,530).C(360,505,395,492,420,489)
 .L(435,545).Q(440,560,452,545).L(485,490).Q(500,485,512,490)
 .L(535,548).Q(542,562,552,548).L(580,492).Q(595,490,610,495)
 .L(640,550).Q(648,565,660,550).L(685,515)
 .C(720,525,738,548,750,578).L(775,660).Q(778,673,788,665)
 .C(808,647,824,612,833,575).C(855,650,870,760,870,880).L(870,1120)
 .C(870,1220,845,1310,815,1348).Q(800,1365,788,1355)
 .L(765,1270).Q(757,1258,751,1272).L(730,1360).Q(727,1375,710,1377)
 .L(655,1380).Q(640,1380,628,1366).L(600,1315).Q(592,1303,584,1317)
 .L(560,1372).Q(554,1385,540,1380).L(485,1375).Q(473,1372,473,1359)
 .L(448,1310).Q(440,1298,432,1312).L(409,1357).Q(402,1370,390,1366)
 .L(355,1358).Q(342,1355,342,1340).L(323,1270).Q(317,1255,310,1270)
 .L(290,1345).Q(287,1360,275,1352).C(245,1320,230,1240,230,1130).L(230,875)
 .C(230,750,245,650,267,575).C(275,612,292,647,312,665)
 .Q(322,673,325,660).L(350,578).C(362,550,350,537,340,530).Z())
BLACK_MOUTH=(P().M(220,650).C(210,500,365,435,550,435)
 .C(735,435,890,500,880,650).C(930,820,948,1110,912,1280)
 .C(880,1422,738,1475,550,1475).C(362,1475,220,1422,188,1280)
 .C(152,1110,170,820,220,650).Z())
UPPER_WHITE=(P().M(275,570).C(265,485,380,450,550,450)
 .C(720,450,835,485,825,570).L(785,680).L(748,610).L(352,610).L(315,680).Z())
LOWER_WHITE=(P().M(240,1240).Q(250,1220,300,1240).L(340,1195).L(380,1260)
 .L(720,1260).L(760,1195).L(800,1240).Q(850,1220,860,1240)
 .C(875,1395,750,1450,550,1450).C(350,1450,225,1395,240,1240).Z())

def feature_poly(g):
    return unary_union([v.poly(s) for p,f,i in g for s in v.split_subpaths(p) if v.poly(s).area>1])
parts=[v.poly(BODY)]+[v.poly(s) for p,f,i in horns for s in v.split_subpaths(p) if v.poly(s).area>1]
outer=unary_union(parts).buffer(0)
assert outer.is_valid and outer.geom_type=='Polygon'
outer_simple=outer.simplify(.025,preserve_topology=True)
assert outer.hausdorff_distance(outer_simple)<=.026

def polygon_path(pg):
    if pg.geom_type=='MultiPolygon':
        p=P()
        for g in pg.geoms:p.cmd+=polygon_path(g).cmd
        return p
    p=P()
    for ring in [pg.exterior,*pg.interiors]:
        for i,(x,y) in enumerate(ring.coords):(p.M if i==0 else p.L)(x,y)
        p.Z()
    return p

OUTER=polygon_path(outer_simple)
opening=v.poly(MOUTH);mouth_black=v.poly(BLACK_MOUTH)
assert opening.is_valid and outer.contains(opening)
upper=v.poly(UPPER_WHITE).intersection(mouth_black.buffer(-10))
lower=v.poly(LOWER_WHITE).intersection(mouth_black.buffer(-10))
assert upper.disjoint(lower)

eye_l=feature_poly(left_eye);eye_r=feature_poly(right_eye);nose=feature_poly(nostrils)
clearances={'left_eye_to_mouth_mm':eye_l.distance(mouth_black),
            'right_eye_to_mouth_mm':eye_r.distance(mouth_black),
            'nose_to_mouth_mm':nose.distance(mouth_black),
            'left_horn_to_eye_mm':feature_poly(horns[:5]).distance(eye_l),
            'right_horn_to_eye_mm':feature_poly(horns[5:9]).distance(eye_r)}
assert clearances['left_eye_to_mouth_mm']>12,clearances
assert clearances['right_eye_to_mouth_mm']>12,clearances
assert clearances['nose_to_mouth_mm']>25,clearances
assert clearances['left_horn_to_eye_mm']>15,clearances
assert clearances['right_horn_to_eye_mm']>15,clearances
assert feature_poly(mark).distance(mouth_black)>15,'Body mark touches the mouth border'
v.OUTER=OUTER;v.MOUTH=MOUTH;v.union=outer;v.opening=opening
v.RING=P();v.RING.cmd=OUTER.cmd+MOUTH.cmd
v.ITEMS=[]
def add(p,fill,stroke=None,sw=0):v.ITEMS.append(('path',p,fill,stroke,sw))
def native(g):
    for p,f,i in g:add(p,v.lookup[f.lower()])
native(horns);add(BODY,'green');add(HEAD_TOP,None,'black',10)
add(BLACK_MOUTH,'black');add(polygon_path(upper),'white');add(polygon_path(lower),'white')
native(left_eye);native(right_eye);native(nostrils);native(mark)

outer_cross=outer.intersection(LineString([(-100,900),(1200,900)])).bounds
inner_cross=opening.intersection(LineString([(-100,900),(1200,900)])).bounds
cheeks=[inner_cross[0]-outer_cross[0],outer_cross[2]-inner_cross[2]]
assert cheeks==[210,210],cheeks
ob=outer.bounds;mb=opening.bounds
assert abs(ob[0])<.05 and abs(ob[2]-1100)<.05 and abs(ob[1])<.05 and abs(ob[3]-1600)<.05
assert all(opening.contains(Polygon([(x-1,y-1),(x+1,y-1),(x+1,y+1),(x-1,y+1)])) for x in [280,550,820] for y in [750,900,1050])
dims={'finished_width_mm':1100,'finished_height_mm':1600,'outer_bbox_mm':list(ob),
      'mouth_width_mm':round(mb[2]-mb[0],3),'mouth_height_mm':round(mb[3]-mb[1],3),
      'mouth_top_above_floor_mm':round(1600-mb[1],3),'mouth_bottom_above_floor_mm':round(1600-mb[3],3),
      'cheek_widths_at_midbody_mm':cheeks,'previous_cheek_widths_mm':[125,125],
      'bleed_mm':3,'clearances_mm':clearances,'native_source_feature_paths':24,
      'usage':'Adult seated/crouched behind opening. Physical support/substrate by fabricator.'}

def guide():
    pdfmetrics.registerFont(TTFont('Regular',r'C:/Windows/Fonts/LiberationSans-Regular.ttf'))
    pdfmetrics.registerFont(TTFont('Bold',r'C:/Windows/Fonts/LiberationSans-Bold.ttf'))
    c=canvas.Canvas(str(OUT/'04-GUIDE'/'04-Kich-thuoc-in-va-cat-A3.pdf'),pagesize=(420*MM,297*MM))
    c.setTitle(GUIDE_TITLE+' - 110 x 160 cm')
    c.setFillColor(HexColor('#f6f7f1'));c.rect(0,0,420*MM,297*MM,fill=1,stroke=0)
    t=v.b.text;line=v.b.line;arrow=v.b.arrow
    t(c,16,277,GUIDE_TITLE,18,'Bold')
    t(c,16,266,'KHỔ 110 × 160 cm | HAI MÁ 21 cm | RĂNG VÀ MIỆNG ĐỒNG BỘ MỘT ĐƯỜNG KHOÉT',8.5,'Bold')
    t(c,16,255,globals().get('GUIDE_SUBTITLE','Mắt, sừng, mũi giữ đường vector gốc. Bản in không có hiệu ứng vật liệu/bóng đổ của mockup.'),8)
    sx,sy,sc=34,32,.126
    c.saveState();c.translate(sx*MM,(sy+1600*sc)*MM);c.scale(sc*MM,-sc*MM);v.art_pdf(c)
    c.setLineWidth(2.8)
    for p,col in [(OUTER,'#ed008c'),(MOUTH,'#009fca')]:
        c.setStrokeColor(HexColor(col));c.drawPath(p.pdf(c),fill=0,stroke=1)
    c.restoreState()
    c.saveState();c.translate(sx*MM,(sy+1600*sc)*MM);c.scale(sc*MM,-sc*MM)
    c.clipPath(MOUTH.pdf(c),stroke=0,fill=0);c.setLineWidth(1.5);c.setStrokeColor(HexColor('#d7dfd8'))
    for z in range(-1500,2000,50):c.line(z,1500,z+1600,-100)
    c.restoreState()
    t(c,sx+43,sy+96,'KHOÉT BỎ',10,'Bold','#008aad');t(c,sx+32,sy+87,'KHÔNG GIỮ TẤM NỀN TRONG MIỆNG',6.2,'Bold','#008aad')
    arrow(c,sx,sy-9,sx+1100*sc,sy-9);t(c,sx+48,sy-15,'1100 mm / 110 cm',9,'Bold')
    arrow(c,sx-10,sy,sx-10,sy+1600*sc);c.saveState();c.translate((sx-16)*MM,(sy+66)*MM);c.rotate(90);t(c,0,0,'1600 mm / 160 cm',9,'Bold');c.restoreState()
    tx=197;t(c,tx,234,'01  SỐ ĐO CHO NHÀ IN',12,'Bold')
    rows=['Thành phẩm: ngang 1100 × cao 1600 mm.',
       'Phần bìa hai má tại thân giữa: 210 mm mỗi bên.',
       f'Ô khoét tối đa: 640 × {dims["mouth_height_mm"]:.1f} mm.',
       f'Đỉnh ô cách sàn {dims["mouth_top_above_floor_mm"]:.1f} mm.',
       f'Đáy ô cách sàn {dims["mouth_bottom_above_floor_mm"]:.1f} mm.',
       'Người lớn ngồi thấp hoặc khom người để chụp.']
    for i,row in enumerate(rows):t(c,tx,221-i*10,row,8.7)
    t(c,tx,150,'02  DAO CẮT VÀ VẬT LIỆU',12,'Bold')
    line(c,tx,139,tx+10,139,'#ed008c',.6);t(c,tx+15,137,'CutContour: cắt viền ngoài.',8.7)
    line(c,tx,128,tx+10,128,'#009fca',.6);t(c,tx+15,126,'CutMouth: cắt bỏ lòng miệng.',8.7)
    t(c,tx,115,'Nhà in chốt tấm cứng/bồi, gia cường và chân chống.',8.2)
    t(c,tx,105,'Đây là artwork 2D; độ bền phải xét cùng vật liệu.',8.2)
    t(c,tx,89,'03  GIỮ NÉT KHI IN',12,'Bold')
    rows=['PDF CMYK vector, in Actual size / 100%.',
       'PDF bleed: 1106 × 1606 mm; bleed 3 mm.',
       'PNG RGB 300 dpi: 12.992 × 18.898 px.',
       'Không in đường dao. Không in từ ảnh mockup.',
       'Chân đế rời không tính vào khổ artwork 160 cm.']
    for i,row in enumerate(rows):t(c,tx,77-i*10,row,8.7)
    t(c,16,10,GUIDE_FOOTER,7.5)
    c.showPage();c.save()

def main():
    v.print_pdf('01-PRINT-TRIM-CMYK-1100x1600mm.pdf')
    v.print_pdf('02-PRINT-BLEED3mm-CMYK-1100x1600mm.pdf',3)
    v.print_pdf('03-CUT-ONLY-1100x1600mm.pdf',art=False,cut=True)
    for name,mode in [('Hoppy-ARTWORK-1100x1600mm.svg','art'),('Hoppy-LAYERED-ART-AND-CUT-1100x1600mm.svg','layered'),('Hoppy-CUT-ONLY-1100x1600mm.svg','cut')]:v.svg(name,mode)
    guide()
    (OUT/'04-GUIDE'/'SPECIFICATIONS.json').write_text(json.dumps(dims,indent=2),encoding='utf-8')
    audit={'source_vector_sha256':hashlib.sha256(v.SOURCE.read_bytes()).hexdigest(),'native_source_paths':[]}
    for name in ['horns','left_eye','right_eye','nostrils','body_mark']:
        for p,f,i in v.canonical[name]:audit['native_source_paths'].append({'index':i,'source_d_sha256':hashlib.sha256(v.paths[i].get('d').encode()).hexdigest()})
    (OUT/'04-GUIDE'/'BRAND-SOURCE-AUDIT.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
    for script in [Path(__file__),HERE/'build_hoppy_standee_110x160.py',HERE/'build_hoppy_standee_100x160.py']:shutil.copy2(script,OUT/'05-SOURCE'/script.name)
    print(json.dumps(dims,indent=2),flush=True)

if __name__=='__main__':main()
