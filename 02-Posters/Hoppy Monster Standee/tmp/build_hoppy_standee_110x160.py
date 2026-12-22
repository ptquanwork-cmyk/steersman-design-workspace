from pathlib import Path
import importlib.util,sys,re,json,hashlib,math,shutil
import xml.etree.ElementTree as ET

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT/'tmp'/'hoppy-vector-deps'))
from shapely.geometry import Polygon
from shapely.ops import unary_union
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor,CMYKColor,CMYKColorSep
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader,PdfWriter
from pypdf.generic import RectangleObject

spec=importlib.util.spec_from_file_location('base',HERE/'build_hoppy_standee_100x160.py')
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
P=b.P;MM=b.MM;W=1100;H=1600
OUT=ROOT/'output'/'Hoppy-Monster-Standee-110x160cm-ORIGINAL-VECTOR-v2-2026-10-17'
for d in ['01-PRINT-PDF','02-VECTOR-CUT','03-PREVIEWS','04-GUIDE','05-SOURCE']:(OUT/d).mkdir(parents=True,exist_ok=True)
SOURCE=ROOT.parents[1]/'06-Social-Events/Halloween 2026/Steersman-Halloween-v2'/'03-Original-Assets'/'Hoppy-Original-Vector.svg'
source_root=ET.parse(SOURCE).getroot()
paths=[e for e in list(source_root)[1].iter() if e.tag.endswith('path')]
NUM=r'[-+]?(?:\d*\.\d+|\d+)(?:[Ee][-+]?\d+)?'

def parse_native(e):
    tokens=re.findall(r'[MLCHVZmlchvz]|'+NUM,e.get('d'));i=0;cmd='';cur=(0,0);start=(0,0);p=P()
    while i<len(tokens):
        if tokens[i].isalpha():cmd=tokens[i];i+=1
        assert cmd in ['M','L','C','H','V','Z'],f'Unsupported native SVG command {cmd}'
        if cmd=='Z':p.Z();cur=start;cmd='';continue
        n={'M':2,'L':2,'C':6,'H':1,'V':1}[cmd];v=list(map(float,tokens[i:i+n]));i+=n
        if cmd=='M':p.M(*v);cur=start=v;cmd='L'
        elif cmd=='L':p.L(*v);cur=v
        elif cmd=='C':p.C(*v);cur=v[-2:]
        elif cmd=='H':p.L(v[0],cur[1]);cur=(v[0],cur[1])
        else:p.L(cur[0],v[0]);cur=(cur[0],v[0])
    if p.cmd[-1][0]!='Z':p.Z()
    a,c1,c2,d,tx,ty=map(float,re.findall(NUM,e.get('transform')))
    return transformed(p,(a,c1,c2,d,tx,ty))

def transformed(p,m):
    a,bb,c,d,tx,ty=m;q=P()
    for t in p.cmd:
        v=[]
        for x,y in zip(t[1::2],t[2::2]):v.extend([a*x+c*y+tx,bb*x+d*y+ty])
        q.cmd.append(tuple([t[0]]+v))
    return q

def bounds(group):
    pts=[xy for p,f,i in group for xy in p.sample(100)]
    return min(x for x,y in pts),min(y for x,y in pts),max(x for x,y in pts),max(y for x,y in pts)

FEATURES={
 'horns':[3983,3984,3985,3986,3987,3988,3989,4010,4011,4012,4013],
 'left_eye':[4000,4001,4002,4003,4017],
 'right_eye':[4004,4005,4006,4007,4018],
 'nostrils':[4008,4009],
 'body_mark':[3995],
}
canonical={name:[(parse_native(paths[i]),paths[i].get('fill'),i) for i in ids] for name,ids in FEATURES.items()}

def native_group(name,scale,left,top):
    g=canonical[name];x0,y0,x1,y1=bounds(g)
    matrix=(scale,0,0,scale,left-x0*scale,top-y0*scale)
    return [(transformed(p,matrix),f,i) for p,f,i in g]

horn_bb=bounds(canonical['horns']);horn_width=(horn_bb[2]-horn_bb[0])*12
horns=native_group('horns',12,(W-horn_width)/2,0)
left_eye=native_group('left_eye',13,24,353)
eye_width=(bounds(canonical['right_eye'])[2]-bounds(canonical['right_eye'])[0])*13
right_eye=native_group('right_eye',13,W-24-eye_width,275)
nostrils=native_group('nostrils',13,484,310)
mark=native_group('body_mark',10,444,1447)

def ellipse(x,y,rx,ry):
    k=.5522847498307936
    return (P().M(x+rx,y).C(x+rx,y+k*ry,x+k*rx,y+ry,x,y+ry)
       .C(x-k*rx,y+ry,x-rx,y+k*ry,x-rx,y)
       .C(x-rx,y-k*ry,x-k*rx,y-ry,x,y-ry)
       .C(x+k*rx,y-ry,x+rx,y-k*ry,x+rx,y).Z())

BODY=(P().M(125,1600).L(975,1600).Q(1025,1600,1025,1550).L(1025,600)
      .C(1025,550,1020,490,1010,448).C(968,378,923,350,859,350)
      .C(810,245,727,164,630,147).C(525,126,405,176,341,282)
      .C(300,350,265,388,197,417).C(115,452,75,514,75,600)
      .L(75,1550).Q(75,1600,125,1600).Z())
LEFTRING=ellipse(130,453,130,129)
RIGHTRING=ellipse(970,375,130,129)

def split_subpaths(p):
    result=[];cur=None
    for cmd in p.cmd:
        if cmd[0]=='M':
            if cur and len(cur.cmd)>2:result.append(cur)
            cur=P()
        cur.cmd.append(cmd)
        if cmd[0]=='Z':
            if len(cur.cmd)>2:result.append(cur)
            cur=None
    if cur and len(cur.cmd)>2:result.append(cur)
    return result

def poly(p):
    return Polygon(p.sample(100)).buffer(0)

# Boolean union creates one real cutter contour around the authentic horn/eye shapes.
parts=[poly(BODY),poly(LEFTRING),poly(RIGHTRING)]
for path,fill,i in horns:
    for sub in split_subpaths(path):
        pg=poly(sub)
        if pg.area>1:parts.append(pg)
union=unary_union(parts).buffer(0)
assert union.geom_type=='Polygon','Outer silhouette is disconnected'
outer_simplified=union.simplify(.025,preserve_topology=True)
assert union.hausdorff_distance(outer_simplified)<=.026
OUTER=P()
for i,(x,y) in enumerate(outer_simplified.exterior.coords):
    (OUTER.M if i==0 else OUTER.L)(x,y)
OUTER.Z()

# Existing 70 cm aperture is retained; only the cheeks become wider.
MOUTH=transformed(b.MOUTH,(1,0,0,1,50,0))
RING=P();RING.cmd=OUTER.cmd+MOUTH.cmd
opening=poly(MOUTH)
assert union.contains(opening),'Aperture extends outside the new frame'
assert opening.is_valid

PALETTE={
 'black':('#030505',(0,0,0,1)),
 'green':('#54b848',(.65,0,.89,0)),
 'yellow':('#fbe221',(0,.04,.94,0)),
 'purple':('#3c50a2',(.76,.68,0,0)),
 'red':('#d02645',(0,.91,.67,0)),
 'white':('#ffffff',(0,0,0,0)),
 'mark':('#bbddaa',(.22,0,.29,0)),
}
lookup={v[0]:k for k,v in PALETTE.items()}
lookup.update({'#030404':'black','#231f20':'black'})
ITEMS=[]
def add(p,fill,stroke=None,sw=0):ITEMS.append(('path',p,fill,stroke,sw))
def natives(group):
    for p,f,i in group:add(p,lookup[f.lower()])

natives(horns)
add(BODY,'green')
add(LEFTRING,'green','black',12)
add(RIGHTRING,'green','black',12)
# Reuse the mouth surround and four fangs, with original Hoppy white rather than yellow cream.
mouth_start=next(i for i,item in enumerate(b.ITEMS) if item[0]=='path' and item[1].cmd[0]==('M',189,548))
for kind,p,fill,stroke,sw in b.ITEMS[mouth_start:mouth_start+3]:
    add(transformed(p,(1,0,0,1,50,0)),'white' if fill=='cream' else fill,stroke,sw)
# Round-tooth openings are retained for safer photo use; mouth is necessarily an adaptation.
for kind,p,fill,stroke,sw in b.ITEMS[mouth_start+3:mouth_start+18]:
    if fill is None:add(transformed(p,(1,0,0,1,50,0)),None,stroke,sw)
natives(left_eye);natives(right_eye);natives(nostrils);natives(mark)

def cmyk(c,key,stroke=False):
    col=CMYKColor(*PALETTE[key][1]);(c.setStrokeColor if stroke else c.setFillColor)(col)

def art_pdf(c):
    c.saveState();c.setLineJoin(1);c.setLineCap(1)
    cmyk(c,'black');cmyk(c,'black',True);c.setLineWidth(6)
    c.drawPath(RING.pdf(c),fill=1,stroke=1,fillMode=0)
    c.clipPath(RING.pdf(c),fill=0,stroke=0,fillMode=0)
    for kind,p,fill,stroke,sw in ITEMS:
        if fill:cmyk(c,fill)
        if stroke:cmyk(c,stroke,True);c.setLineWidth(sw)
        c.drawPath(p.pdf(c),fill=bool(fill),stroke=bool(stroke),fillMode=1)
    cmyk(c,'black',True);c.setLineWidth(12)
    c.drawPath(OUTER.pdf(c),fill=0,stroke=1);c.drawPath(MOUTH.pdf(c),fill=0,stroke=1)
    c.restoreState()

def cuts(c):
    c.saveState();c.setLineWidth(.25/MM);c.setStrokeOverprint(True)
    for p,name,alt in [(OUTER,'CutContour',(0,1,0,0)),(MOUTH,'CutMouth',(1,0,0,0))]:
        c.setStrokeColor(CMYKColorSep(*alt,spotName=name));c.drawPath(p.pdf(c),fill=0,stroke=1)
    c.restoreState()

def print_pdf(name,bleed=0,art=True,cut=False):
    f=OUT/'01-PRINT-PDF'/name
    c=canvas.Canvas(str(f),pagesize=((W+bleed*2)*MM,(H+bleed*2)*MM),pageCompression=1,pdfVersion=(1,4))
    c.setTitle('Hoppy Monster original features - 1100 x 1600 mm - 1:1')
    c.setAuthor('Steersman print artwork')
    c.saveState();c.translate(bleed*MM,(H+bleed)*MM);c.scale(MM,-MM)
    if art:art_pdf(c)
    if cut:cuts(c)
    c.restoreState();c.showPage();c.save()
    r=PdfReader(f);w=PdfWriter();w.clone_document_from_reader(r);pg=w.pages[0]
    pg.trimbox=RectangleObject([bleed*MM,bleed*MM,(W+bleed)*MM,(H+bleed)*MM]);pg.bleedbox=pg.mediabox
    w.add_metadata({'/Title':'Hoppy Monster - 110 x 160 cm - 1:1','/Subject':'Original vector eye/horn/nose shapes; wider cheeks; aperture cut-out. Print Actual size 100%.'})
    with f.open('wb') as fp:w.write(fp)

def art_svg():
    s=[f'<defs><clipPath id="board-ring"><path d="{RING.svg()}" clip-rule="evenodd"/></clipPath></defs>',
       f'<path d="{RING.svg()}" fill="#030505" stroke="#030505" stroke-width="6" fill-rule="evenodd" stroke-linejoin="round"/>',
       '<g clip-path="url(#board-ring)" stroke-linecap="round" stroke-linejoin="round">']
    for kind,p,fill,stroke,sw in ITEMS:
        attr=f'fill="{PALETTE[fill][0] if fill else "none"}" fill-rule="nonzero"'
        if stroke:attr+=f' stroke="{PALETTE[stroke][0]}" stroke-width="{sw}"'
        s.append(f'<path d="{p.svg()}" {attr}/>')
    for p in [OUTER,MOUTH]:s.append(f'<path d="{p.svg()}" fill="none" stroke="#030505" stroke-width="12"/>')
    s.append('</g>');return '\n'.join(s)

def svg(name,mode):
    s=f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" width="1100mm" height="1600mm" viewBox="0 0 1100 1600">\n'
    if mode!='cut':s+='<g id="ARTWORK" inkscape:groupmode="layer" inkscape:label="ARTWORK_RGB_REFERENCE">'+art_svg()+'</g>'
    if mode in ['cut','layered']:
        for p,layer,col in [(OUTER,'CUT_OUTER','#ff00ff'),(MOUTH,'CUT_MOUTH_REMOVE','#00b9e5')]:
            hidden=' style="display:none"' if mode=='layered' else ''
            s+=f'<g id="{layer}" inkscape:groupmode="layer" inkscape:label="{layer}"{hidden}><path d="{p.svg()}" fill="none" stroke="{col}" stroke-width="0.088194"/></g>'
    (OUT/'02-VECTOR-CUT'/name).write_text(s+'\n</svg>',encoding='utf-8')

def guide():
    pdfmetrics.registerFont(TTFont('Regular',r'C:/Windows/Fonts/LiberationSans-Regular.ttf'))
    pdfmetrics.registerFont(TTFont('Bold',r'C:/Windows/Fonts/LiberationSans-Bold.ttf'))
    c=canvas.Canvas(str(OUT/'04-GUIDE'/'04-Kich-thuoc-in-va-cat-A3.pdf'),pagesize=(420*MM,297*MM))
    c.setTitle('Hoppy Monster - 110 x 160 cm - print and cut specification')
    c.setFillColor(HexColor('#f6f7f1'));c.rect(0,0,420*MM,297*MM,fill=1,stroke=0)
    t=b.text;line=b.line;arrow=b.arrow
    t(c,16,277,'HOPPY MONSTER / ORIGINAL VECTOR FEATURES',17,'Bold')
    t(c,16,266,'RỘNG 110 × CAO 160 cm  |  PHẦN MIỆNG KHOÉT RỖNG  |  FILE IN TỶ LỆ 1:1',9,'Bold')
    t(c,16,255,'Mắt, sừng, mũi lấy từ vector Hoppy gốc. Miệng được thích ứng cho ô chụp.',8)
    sx,sy,sc=34,32,.126
    c.saveState();c.translate(sx*MM,(sy+H*sc)*MM);c.scale(sc*MM,-sc*MM);art_pdf(c)
    c.setLineWidth(2.6)
    for p,col in [(OUTER,'#ed008c'),(MOUTH,'#009fca')]:
        c.setStrokeColor(HexColor(col));c.drawPath(p.pdf(c),fill=0,stroke=1)
    c.restoreState()
    c.saveState();c.translate(sx*MM,(sy+H*sc)*MM);c.scale(sc*MM,-sc*MM)
    c.clipPath(MOUTH.pdf(c),stroke=0,fill=0);c.setLineWidth(1.5);c.setStrokeColor(HexColor('#d7dfd8'))
    for z in range(-1500,2000,50):c.line(z,1500,z+1600,-100)
    c.restoreState()
    t(c,sx+42,sy+97,'KHOÉT BỎ',10,'Bold','#008aad');t(c,sx+28,sy+89,'KHÔNG IN / KHÔNG GIỮ TẤM Ở ĐÂY',6.5,'Bold','#008aad')
    arrow(c,sx,sy-9,sx+W*sc,sy-9);t(c,sx+48,sy-15,'1100 mm / 110 cm',9,'Bold')
    arrow(c,sx-10,sy,sx-10,sy+H*sc);c.saveState();c.translate((sx-16)*MM,(sy+66)*MM);c.rotate(90);t(c,0,0,'1600 mm / 160 cm',9,'Bold');c.restoreState()
    tx=197
    t(c,tx,233,'01  KÍCH THƯỚC THÀNH PHẨM',12,'Bold')
    rows=['Ngang 1100 mm × cao 1600 mm, không tính chân đế rời.',
          'Má hai bên dày 125 mm tại thân giữa (bản cũ 75 mm).',
          'Ô miệng tối đa: rộng 700 mm × cao 935 mm.',
          'Đỉnh ô cách sàn 1184 mm; đáy ô cách sàn 249 mm.',
          'Người lớn ngồi thấp hoặc khom người để chụp.']
    for i,row in enumerate(rows):t(c,tx,220-i*10,row,8.6)
    t(c,tx,160,'02  ĐƯỜNG DAO',12,'Bold')
    line(c,tx,150,tx+10,150,'#ed008c',.6);t(c,tx+15,148,'Magenta / CutContour: cắt ngoài.',8.8)
    line(c,tx,139,tx+10,139,'#009fca',.6);t(c,tx+15,137,'Cyan / CutMouth: khoét miệng.',8.8)
    t(c,tx,126,'Đường tâm dao; nhà in bù dao theo vật liệu.',8)
    t(c,tx,111,'03  IN ĐỂ GIỮ NÉT',12,'Bold')
    rows=['Ưu tiên PDF vector CMYK: không phụ thuộc pixel.',
          'In đúng Actual size / 100%; không Fit to page.',
          'Khổ PDF bleed: 1106 × 1606 mm; bleed 3 mm.',
          'TrimBox: 1100 × 1600 mm, trùng file cắt vector.',
          'PNG 300 dpi: 12.992 × 18.898 px, RGB tham chiếu.',
          'Không in đường dao; không dùng ảnh preview nhỏ.',
          'Nhà in chốt vật liệu, khung gia cường và chân chống.']
    for i,row in enumerate(rows):t(c,tx,99-i*10,row,8.5)
    t(c,16,10,'17/10/2026 | Bản rộng hơn: 110 × 160 cm. Chưa đo vị trí tại quán; nhà in kiểm tra ICC/RIP và chân đế.',7.5)
    c.showPage();c.save()

def main():
    bbox=union.bounds;mb=opening.bounds
    assert abs(bbox[0])<.05 and abs(bbox[2]-1100)<.05 and abs(bbox[3]-1600)<.05,bbox
    assert all(opening.contains(Polygon([(x-1,y-1),(x+1,y-1),(x+1,y+1),(x-1,y+1)])) for x in [270,550,830] for y in [700,850,1000])
    print_pdf('01-PRINT-TRIM-CMYK-1100x1600mm.pdf')
    print_pdf('02-PRINT-BLEED3mm-CMYK-1100x1600mm.pdf',3)
    print_pdf('03-CUT-ONLY-1100x1600mm.pdf',art=False,cut=True)
    svg('Hoppy-ARTWORK-1100x1600mm.svg','art');svg('Hoppy-LAYERED-ART-AND-CUT-1100x1600mm.svg','layered');svg('Hoppy-CUT-ONLY-1100x1600mm.svg','cut')
    guide()
    audit={'source_vector_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
      'source':'Hoppy-Original-Vector.svg, official supplied sticker vector',
      'features':{},'method':'Original native path commands converted with affine transformations only; eyes, horns, nostrils not redrawn. Mouth/cheeks adapted for photo cut-out.'}
    for name,group in canonical.items():
        audit['features'][name]=[{'source_path_index':i,'fill':f,'source_d_sha256':hashlib.sha256(paths[i].get('d').encode()).hexdigest()} for p,f,i in group]
    (OUT/'04-GUIDE'/'BRAND-SOURCE-AUDIT.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
    dims={'finished_width_mm':1100,'finished_height_mm':1600,'outer_bbox_mm':list(bbox),
      'mouth_width_mm':700,'mouth_height_mm':935,'mouth_top_above_floor_mm':1184,'mouth_bottom_above_floor_mm':249,
      'cheek_width_at_midbody_mm':125,'previous_cheek_width_at_midbody_mm':75,'bleed_mm':3,
      'aperture_clear_box_mm':{'x':270,'y':700,'width':560,'height':300},'max_cut_curve_approximation_error_mm':.026,
      'native_art_vector':True,'source_features_preserved':['eyes','horns','nostrils'],
      'usage':'Adult seated/crouched behind opening, not upright walk-through.'}
    (OUT/'04-GUIDE'/'SPECIFICATIONS.json').write_text(json.dumps(dims,indent=2),encoding='utf-8')
    shutil.copy2(SOURCE,OUT/'05-SOURCE'/'Hoppy-Original-Vector.svg')
    for script in [Path(__file__),HERE/'build_hoppy_standee_100x160.py']:
        shutil.copy2(script,OUT/'05-SOURCE'/script.name)
    print(json.dumps(dims,indent=2),flush=True)

if __name__=='__main__':main()
