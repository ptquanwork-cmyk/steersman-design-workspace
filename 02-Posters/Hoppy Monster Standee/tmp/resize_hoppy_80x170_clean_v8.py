"""Resize approved vector artwork; extend only the middle of the frame."""
from pathlib import Path
import importlib.util, math, json, shutil, hashlib
import numpy as np
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor,CMYKColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader,PdfWriter
from pypdf.generic import RectangleObject

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('shade',ROOT/'tmp'/'build_hoppy_standee_v5.py')
src=importlib.util.module_from_spec(spec);spec.loader.exec_module(src)
v=src.v;b=src.b;P=b.P;MM=v.MM
OUT=ROOT/'output'/'Hoppy-Monster-80x170cm-CLEAN-v8-2026-10-20'
for f in ['01-PRINT-PDF','02-VECTOR-CUT','03-PREVIEWS','04-GUIDE','05-SOURCE']:(OUT/f).mkdir(parents=True,exist_ok=True)
W,H=800,1700
S=W/1100;EXTRA=H-1600*S;A,B=700,1150
K=S+EXTRA/(B-A)
def yf(y):return S*y+EXTRA*min(1,max(0,(y-A)/(B-A)))
def matrix(y):
    return (S,0) if y<A else ((S,EXTRA) if y>B else (K,-EXTRA*A/(B-A)))
def lerp(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
def split(points,t):
    rows=[points]
    while len(rows[-1])>1:rows.append([lerp(a,b,t) for a,b in zip(rows[-1],rows[-1][1:])])
    return [r[0] for r in rows],[r[-1] for r in rows[::-1]]
def cut_roots(points):
    yy=[q[1] for q in points]
    if len(yy)==2:coeff=[yy[1]-yy[0],yy[0]]
    else:coeff=[-yy[0]+3*yy[1]-3*yy[2]+yy[3],3*yy[0]-6*yy[1]+3*yy[2],-3*yy[0]+3*yy[1],yy[0]]
    result=[]
    for edge in [A,B]:
        c=coeff[:];c[-1]-=edge
        for t in np.roots(np.trim_zeros(c,'f')):
            if abs(t.imag)<1e-8 and 1e-9<t.real<1-1e-9:result.append(float(t.real))
    return sorted(set(round(t,12) for t in result))
def warp(p):
    q=P();cur=start=None
    def segment(points):
        remaining=points;last=0
        for root in cut_roots(points)+[1.0]:
            part,remaining=split(remaining,(root-last)/(1-last));last=root
            mid=part
            while len(mid)>1:mid=[lerp(a,b,.5) for a,b in zip(mid,mid[1:])]
            k,t=matrix(mid[0][1]);mapped=[(x*S,y*k+t) for x,y in part]
            if len(mapped)==2:q.L(*mapped[-1])
            else:q.C(*[z for xy in mapped[1:] for z in xy])
    for cmd in p.cmd:
        if cmd[0]=='M':cur=start=cmd[1:];q.M(cur[0]*S,yf(cur[1]))
        elif cmd[0]=='L':segment([cur,cmd[1:]]);cur=cmd[1:]
        elif cmd[0]=='C':
            points=[cur,cmd[1:3],cmd[3:5],cmd[5:7]];segment(points);cur=cmd[-2:]
        elif cmd[0]=='Q':
            control,end=cmd[1:3],cmd[3:5]
            segment([cur,lerp(cur,control,2/3),lerp(end,control,2/3),end]);cur=end
        else:
            segment([cur,start]);q.Z();cur=start
    return q
OUTER=warp(b.OUTER);MOUTH=warp(b.MOUTH);RING=P();RING.cmd=OUTER.cmd+MOUTH.cmd
outer=v.poly(OUTER);opening=v.poly(MOUTH)
assert outer.is_valid and opening.is_valid and outer.contains(opening)
assert np.allclose(outer.bounds,[0,0,W,H],atol=.02)

# Preserve the selected V5 flat artwork and the shape of each fur/texture mark.
ids={id(item[1]) for item in src.fur+src.texture.decor[5:]}
details=[item for item in v.ITEMS if id(item[1]) in ids]
v.ITEMS=[item for item in v.ITEMS if id(item[1]) not in ids]
new_details=[]
for kind,old,fill,stroke,sw in details:
    points=old.sample(100);cy=(min(y for x,y in points)+max(y for x,y in points))/2
    p=v.transformed(old,(S,0,0,S,0,yf(cy)-S*cy))
    assert outer.contains(v.poly(p)) and opening.disjoint(v.poly(p))
    new_details.append({'p':p,'color':v.PALETTE[fill][0],'cmyk':v.PALETTE[fill][1],'alpha':1})
assert len(new_details)==770
BANDS=[(-8,yf(A),S,0),(yf(A),yf(B),K,-EXTRA*A/(B-A)),(yf(B),H+8,S,EXTRA)]

def art(c):
    c.saveState();c.setFillColor(CMYKColor(0,0,0,1));c.setStrokeColor(CMYKColor(0,0,0,1));c.setLineWidth(6)
    c.drawPath(RING.pdf(c),fill=1,stroke=1,fillMode=0)
    for top,bottom,k,t in BANDS:
        c.saveState();rect=c.beginPath();rect.rect(-8,top-.5,W+16,bottom-top+1)
        c.clipPath(rect,stroke=0,fill=0);c.transform(S,0,0,k,0,t);v.art_pdf(c);c.restoreState()
    c.saveState();c.clipPath(RING.pdf(c),stroke=0,fill=0,fillMode=0)
    for op in new_details:
        c.setFillColor(CMYKColor(*op['cmyk']));c.setFillAlpha(op['alpha'])
        c.drawPath(op['p'].pdf(c),fill=1,stroke=0)
    c.restoreState();c.restoreState()

def pdf(name,bleed=0,cut=False):
    f=OUT/'01-PRINT-PDF'/name
    c=canvas.Canvas(str(f),pagesize=((W+2*bleed)*MM,(H+2*bleed)*MM),pageCompression=1,pdfVersion=(1,4))
    c.setTitle('Hoppy Monster - 80 x 170 cm - 1:1')
    c.translate(bleed*MM,(H+bleed)*MM);c.scale(MM,-MM)
    if cut:
        from reportlab.lib.colors import CMYKColorSep
        c.setLineWidth(.25/MM);c.setStrokeOverprint(True)
        for p,n,col in [(OUTER,'CutContour',(0,1,0,0)),(MOUTH,'CutMouth',(1,0,0,0))]:
            c.setStrokeColor(CMYKColorSep(*col,spotName=n));c.drawPath(p.pdf(c),stroke=1,fill=0)
    else:art(c)
    c.showPage();c.save()
    r=PdfReader(f);w=PdfWriter();w.clone_document_from_reader(r);pg=w.pages[0]
    pg.trimbox=RectangleObject([bleed*MM,bleed*MM,(W+bleed)*MM,(H+bleed)*MM]);pg.bleedbox=pg.mediabox
    w.add_metadata({'/Title':'Hoppy Monster - 80 x 170 cm - Actual size 100%'})
    with f.open('wb') as stream:w.write(stream)

def svg(mode):
    head='<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="800mm" height="1700mm" viewBox="0 0 800 1700">'
    body=''
    if mode!='cut':
        defs=[f'<g id="source-art">{v.art_svg()}</g>',f'<clipPath id="new-ring"><path d="{RING.svg()}" clip-rule="evenodd"/></clipPath>']
        uses=[]
        for i,(top,bottom,k,t) in enumerate(BANDS):
            defs.append(f'<clipPath id="band{i}"><rect x="-8" y="{top-.5}" width="816" height="{bottom-top+1}"/></clipPath>')
            uses.append(f'<g clip-path="url(#band{i})"><use xlink:href="#source-art" transform="matrix({S} 0 0 {k} 0 {t})"/></g>')
        body='<defs>'+''.join(defs)+'</defs><g id="ARTWORK">'
        body+=f'<path d="{RING.svg()}" fill="#030505" fill-rule="evenodd" stroke="#030505" stroke-width="6"/>'
        body+=''.join(uses)+'<g clip-path="url(#new-ring)">'
        for op in new_details:body+=f'<path d="{op["p"].svg()}" fill="{op["color"]}" opacity="{op["alpha"]}"/>'
        body+='</g></g>'
    if mode!='art':
        for p,name,color in [(OUTER,'CUT_OUTER','#ff00ff'),(MOUTH,'CUT_MOUTH_REMOVE','#00b9e5')]:
            hide=' style="display:none"' if mode=='layered' else ''
            body+=f'<g id="{name}"{hide}><path d="{p.svg()}" fill="none" stroke="{color}" stroke-width="0.088194"/></g>'
    return head+body+'</svg>'

mb=opening.bounds
dims={'finished_width_mm':W,'finished_height_mm':H,'bleed_mm':3,
      'mouth_width_mm':round(mb[2]-mb[0],3),'mouth_height_mm':round(mb[3]-mb[1],3),
      'mouth_top_above_floor_mm':round(H-mb[1],3),'mouth_bottom_above_floor_mm':round(H-mb[3],3),
      'cheek_width_at_midbody_mm':round(210*S,3),'fur_strands':67,'texture_dots':703,
      'PNG_300dpi_pixels':[9449,20079],'source_version':'FUR-v5-2026-10-17','style':'approved flat green with light highlights, hand-drawn fur and stipple; no modeled shading',
      'method':'Uniform scaling of face, horns, teeth, fur and dots; vector middle section extended.',
      'source_width_mm':1100,'source_height_mm':1600,'uniform_feature_scale':S,
      'middle_extension_mm':EXTRA,'source_middle_band_mm':[A,B]}

def guide():
    pdfmetrics.registerFont(TTFont('Regular','C:/Windows/Fonts/LiberationSans-Regular.ttf'))
    pdfmetrics.registerFont(TTFont('Bold','C:/Windows/Fonts/LiberationSans-Bold.ttf'))
    c=canvas.Canvas(str(OUT/'04-GUIDE'/'04-Kich-thuoc-80x170cm-A3.pdf'),pagesize=(420*MM,297*MM))
    t=v.b.text;line=v.b.line;arrow=v.b.arrow
    c.setFillColor(HexColor('#f6f7f1'));c.rect(0,0,420*MM,297*MM,fill=1,stroke=0)
    t(c,16,277,'HOPPY MONSTER / 80 x 170 cm',19,'Bold')
    t(c,16,265,'KHỔ CHỐT: NGANG 800 mm x CAO 1700 mm | VECTOR / TỶ LỆ 1:1',10,'Bold')
    sc=.125;sx,sy=48,30
    c.saveState();c.translate(sx*MM,(sy+H*sc)*MM);c.scale(sc*MM,-sc*MM);art(c)
    for p,col in [(OUTER,'#ed008c'),(MOUTH,'#009fca')]:
        c.setStrokeColor(HexColor(col));c.setLineWidth(2.5);c.drawPath(p.pdf(c),stroke=1,fill=0)
    c.restoreState()
    t(c,sx+30,sy+H*sc*.50,'KHOÉT BỎ',10,'Bold','#008aad')
    arrow(c,sx,sy-8,sx+W*sc,sy-8);t(c,sx+28,sy-15,'800 mm / 80 cm',9,'Bold')
    arrow(c,sx-9,sy,sx-9,sy+H*sc)
    c.saveState();c.translate((sx-16)*MM,(sy+H*sc*.35)*MM);c.rotate(90);t(c,0,0,'1700 mm / 170 cm',9,'Bold');c.restoreState()
    tx=185
    t(c,tx,233,'01  THÔNG SỐ IN',12,'Bold')
    rows=['Thành phẩm: ngang 800 x cao 1700 mm.',
          'PDF bleed: 806 x 1706 mm; bleed 3 mm.',
          'In Actual size / 100%, không Fit to page.',
          'PNG RGBA 300 dpi: 9449 x 20079 px.',
          'Mắt, sừng, răng và nét lông giữ đúng tỷ lệ.',
          'Phần thân giữa được kéo dài để vừa khổ mới.']
    for i,row in enumerate(rows):t(c,tx,219-i*10,row,8.8)
    t(c,tx,148,'02  KHOÉT MIỆNG / CẮT VIỀN',12,'Bold')
    rows=[f'Ô khoét tối đa: {dims["mouth_width_mm"]:.1f} x {dims["mouth_height_mm"]:.1f} mm.',
          f'Đỉnh ô cách sàn {dims["mouth_top_above_floor_mm"]:.1f} mm.',
          f'Đáy ô cách sàn {dims["mouth_bottom_above_floor_mm"]:.1f} mm.',
          f'Má tại thân giữa: {dims["cheek_width_at_midbody_mm"]:.1f} mm mỗi bên.',
          'CutContour / magenta: cắt silhouette ngoài.',
          'CutMouth / cyan: khoét bỏ lòng miệng.',
          'Không in đường dao lên thành phẩm.']
    for i,row in enumerate(rows):t(c,tx,135-i*10,row,8.8)
    t(c,tx,54,'03  GIA CÔNG',12,'Bold')
    t(c,tx,41,'Nhà in chốt tấm cứng, gia cường và chân chống.',8.5)
    t(c,tx,31,'Người lớn ngồi thấp/khom phía sau; kiểm tra tư thế thực tế.',8.5)
    t(c,16,10,'20/10/2026 | V8 CLEAN - 80 x 170 cm. Không dùng lại đường dao 110 x 160 cm.',7.5)
    c.showPage();c.save()

def main():
    pdf('01-PRINT-TRIM-CMYK-800x1700mm.pdf')
    pdf('02-PRINT-BLEED3mm-CMYK-800x1700mm.pdf',3)
    pdf('03-CUT-ONLY-800x1700mm.pdf',cut=True)
    for name,mode in [('Hoppy-ARTWORK-800x1700mm.svg','art'),('Hoppy-LAYERED-ART-AND-CUT-800x1700mm.svg','layered'),('Hoppy-CUT-ONLY-800x1700mm.svg','cut')]:
        (OUT/'02-VECTOR-CUT'/name).write_text(svg(mode),encoding='utf-8')
    guide()
    (OUT/'04-GUIDE'/'SPECIFICATIONS.json').write_text(json.dumps(dims,indent=2),encoding='utf-8')
    canonical=ROOT/'output'/'Hoppy-Monster-Standee-110x160cm-FUR-v5-2026-10-17'
    shutil.copy2(canonical/'04-GUIDE'/'BRAND-SOURCE-AUDIT.json',OUT/'04-GUIDE'/'BRAND-SOURCE-AUDIT.json')
    source=canonical/'02-VECTOR-CUT'/'Hoppy-ARTWORK-1100x1600mm.svg'
    (OUT/'04-GUIDE'/'SOURCE-IDENTITY.json').write_text(json.dumps({'source':str(source),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'features_uniformly_scaled':True,'fur_and_texture_preserved':True},indent=2),encoding='utf-8')
    for f in ['prepare_hoppy_clean_v8.py','resize_hoppy_80x170_clean_v8.py','build_hoppy_standee_v5.py','build_hoppy_standee_v4.py','build_hoppy_standee_v3.py','build_hoppy_standee_110x160.py','build_hoppy_standee_100x160.py']:
        shutil.copy2(ROOT/'tmp'/f,OUT/'05-SOURCE'/f)
    print(json.dumps(dims,indent=2),flush=True)

if __name__=='__main__':main()
