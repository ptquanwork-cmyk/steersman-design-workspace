from pathlib import Path
import importlib.util, math, random, json, hashlib, shutil

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
spec=importlib.util.spec_from_file_location('texture_v4',HERE/'build_hoppy_standee_v4.py')
texture=importlib.util.module_from_spec(spec);spec.loader.exec_module(texture)
b=texture.b;v=b.v;P=b.P
OUT=ROOT/'output'/'Hoppy-Monster-Standee-110x160cm-FUR-v5-2026-10-17'
for folder in ['01-PRINT-PDF','02-VECTOR-CUT','03-PREVIEWS','04-GUIDE','05-SOURCE']:
    (OUT/folder).mkdir(parents=True,exist_ok=True)
texture.OUT=OUT;b.OUT=OUT;v.OUT=OUT
b.GUIDE_TITLE='HOPPY MONSTER / FUR DETAILS V5'
b.GUIDE_FOOTER='17/10/2026 | V5: nét lông vẽ tay + texture vector. Kích thước và đường dao giữ nguyên V3/V4.'
v.PALETTE.update({'fur_ink':('#173d26',(.82,.40,.83,.40)),
                  'fur_soft':('#287c39',(.81,.17,.94,.12))})

# Closed tapered brush marks: every strand remains a scalable filled vector.
safe=v.poly(b.BODY).buffer(-18).difference(b.mouth_black.buffer(18))
for feature in [b.left_eye,b.right_eye,b.nostrils,b.mark]:
    safe=safe.difference(b.feature_poly(feature).buffer(18))
fur=[];fur_polys=[]
def strand(x,y,dx,dy,width,bend=2,color='fur_ink'):
    length=math.hypot(dx,dy);nx=-dy/length;ny=dx/length
    def point(t,offset):return (x+dx*t+nx*offset,y+dy*t+ny*offset)
    p=P().M(x,y).C(*point(.28,bend+width),*point(.70,bend+width),x+dx,y+dy)
    p.C(*point(.70,bend-width*.55),*point(.28,bend-width*.85),x,y).Z()
    pg=v.poly(p)
    if safe.contains(pg) and all(pg.disjoint(old) for old in fur_polys):
        fur.append(('path',p,color,None,0));fur_polys.append(pg)

rng=random.Random(171020265)
for mirror in [False,True]:
    for row,y in enumerate([572,774,979,1192,1370]):
        shift=[1,9,-2,8,-1][row]
        for j,(dx,dy,width) in enumerate([(13,43,2.8),(20,67,3.8),(15,49,2.7)]):
            x=48+j*29+shift;yy=y+[-6,10,4][j]
            if mirror:strand(1100-x,yy,-dx,dy,width,-2.3)
            else:strand(x,yy,dx,dy,width,2.3)
        for j in range(2):
            x=61+j*49+shift;yy=y+84+j*8
            dx=rng.uniform(7,12);dy=rng.uniform(22,33)
            if mirror:strand(1100-x,yy,-dx,dy,1.4,-1.5,'fur_soft')
            else:strand(x,yy,dx,dy,1.4,1.5,'fur_soft')

# Short expressive tufts on the brow, kept away from eyes and nostrils.
for x,y,dx,dy,w in [
    (306,309,25,-34,2.9),(334,326,28,-40,3.5),(367,327,21,-30,2.4),
    (394,293,12,-23,1.5),(423,293,10,-22,1.5),
    (713,300,-12,-29,2.5),(742,313,-15,-39,3.1),(774,322,-19,-40,3.0),
    (806,330,-17,-33,2.5),(837,338,-15,-25,1.8),
    (623,245,-4,-25,1.8),(652,251,-4,-31,2.2),(680,261,-8,-29,1.9),
    (254,524,28,-25,2.5),(278,501,26,-25,2.5),
    (846,520,-26,-25,2.5),(819,496,-23,-25,2.5),
    (139,1500,-12,-32,2.3),(171,1519,-17,-38,2.9),
    (958,1500,12,-32,2.3),(925,1519,17,-38,2.9),
]:strand(x,y,dx,dy,w,1.2)

items=v.ITEMS
before_face=next(i for i,item in enumerate(items) if item[1] is b.HEAD_TOP)
v.ITEMS=items[:before_face]+fur+items[before_face:]
b.dims['detail_texture'].update({'hand_drawn_fur_strands':len(fur),'fur_type':'closed tapered vector ink marks'})

def main():
    texture.main()
    info={'hand_drawn_fur_strands':len(fur),'all_strands_inside_green_safe_area':True,
          'fur_strands_disjoint':True,'cut_geometry_unchanged':True,
          'outer_path_sha256':hashlib.sha256(b.OUTER.svg().encode()).hexdigest(),
          'mouth_path_sha256':hashlib.sha256(b.MOUTH.svg().encode()).hexdigest()}
    (OUT/'04-GUIDE'/'FUR-DETAILS.json').write_text(json.dumps(info,indent=2),encoding='utf-8')
    shutil.copy2(Path(__file__),OUT/'05-SOURCE'/Path(__file__).name)
    print(json.dumps(info,indent=2),flush=True)

if __name__=='__main__':main()
