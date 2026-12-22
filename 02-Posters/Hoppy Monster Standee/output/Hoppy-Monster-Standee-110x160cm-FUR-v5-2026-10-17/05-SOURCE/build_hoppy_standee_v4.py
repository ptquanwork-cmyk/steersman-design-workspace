from pathlib import Path
import importlib.util,random,json,shutil,hashlib
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
spec=importlib.util.spec_from_file_location('solid',HERE/'build_hoppy_standee_v3.py')
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
from shapely.geometry import Point
P=b.P;v=b.v
OUT=ROOT/'output'/'Hoppy-Monster-Standee-110x160cm-TEXTURE-v4-2026-10-17'
for folder in ['01-PRINT-PDF','02-VECTOR-CUT','03-PREVIEWS','04-GUIDE','05-SOURCE']:(OUT/folder).mkdir(parents=True,exist_ok=True)
b.OUT=OUT;v.OUT=OUT
b.GUIDE_TITLE='HOPPY MONSTER / DETAIL & TEXTURE V4'
b.GUIDE_FOOTER='17/10/2026 | V4: thêm highlight, sắc độ xanh và texture vector. Kích thước/đường khoét giữ nguyên V3.'
v.PALETTE.update({
    'highlight':('#72c65b',(.50,0,.73,0)),
    'highlight_edge':('#91d676',(.37,0,.58,0)),
    'shade':('#419f3e',(.73,.02,.91,.04)),
    'texture_dark':('#46a641',(.71,.01,.89,.02)),
    'texture_light':('#8bd16f',(.40,0,.61,0)),
})
decor=[]
def detail(p,color):
    clipped=v.poly(p).intersection(v.poly(b.BODY))
    if not clipped.is_empty:decor.append(('path',b.polygon_path(clipped),color,None,0))

# Broad tonal shapes supply depth; the dots remain small, quiet print texture.
detail(P().M(1001,522).C(1036,682,1012,905,1014,1125).L(1014,1478)
       .Q(1014,1531,989,1555).L(1053,1555).Q(1070,1515,1070,1452).L(1070,643)
       .C(1070,592,1095,538,1085,447).C(1080,385,1056,358,1022,344)
       .C(1043,422,1029,480,1001,522).Z(),'shade')
detail(P().M(70,720).C(95,635,160,610,188,630).C(122,720,104,920,110,1135)
       .C(112,1290,135,1395,185,1485).C(112,1473,87,1416,74,1310)
       .C(48,1084,48,867,70,720).Z(),'highlight')
detail(P().M(285,300).C(370,190,520,165,665,190)
       .C(527,190,400,230,322,324).Q(298,340,285,300).Z(),'highlight')
detail(P().M(365,239).C(442,191,531,179,603,186)
       .C(508,184,430,210,373,250).Q(363,252,365,239).Z(),'highlight_edge')
detail(P().M(91,1510).Q(94,1551,151,1551).L(947,1551).Q(1000,1551,1010,1507)
       .L(1010,1560).Q(996,1580,965,1580).L(131,1580).Q(83,1580,82,1541).Z(),'shade')

paint=v.poly(b.BODY).difference(b.mouth_black).difference(b.feature_poly(b.left_eye))
paint=paint.difference(b.feature_poly(b.right_eye)).difference(b.feature_poly(b.nostrils)).buffer(-16)
rng=random.Random(17102026);dots=0
for x0,x1,y0,y1,col in [(880,1045,610,1460,'texture_dark'),(66,166,918,1425,'texture_light'),(690,905,223,403,'texture_dark')]:
    for y in range(y0,y1,13):
        for x in range(x0,x1,13):
            xx=x+rng.uniform(-2.4,2.4);yy=y+rng.uniform(-2.4,2.4)
            # A sparse staggered grid reads as fine print texture, not a noisy raster.
            if rng.random()<.34:continue
            radius=rng.uniform(.65,1.45)
            if paint.contains(Point(xx,yy).buffer(radius+1)):
                decor.append(('path',v.ellipse(xx,yy,radius,radius),col,None,0));dots+=1

items=v.ITEMS
body_i=next(i for i,item in enumerate(items) if item[1] is b.BODY)
v.ITEMS=items[:body_i+1]+decor+items[body_i+1:]
b.dims['detail_texture']={'type':'native vector tonal shapes and sparse stipple','vector_dots':dots,
                        'geometry_unchanged_from':'SOLID-v3','artwork_print_effects_only':True}

def main():
    b.main()
    record={'outer_path_sha256':hashlib.sha256(b.OUTER.svg().encode()).hexdigest(),
            'mouth_path_sha256':hashlib.sha256(b.MOUTH.svg().encode()).hexdigest(),
            'same_cut_geometry_as_v3':True,'vector_texture_dots':dots,'new_tonal_shapes':5,
            'native_hoppy_features_unchanged':True,'source':'SOLID-v3'}
    (OUT/'04-GUIDE'/'TEXTURE-AND-GEOMETRY.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
    shutil.copy2(Path(__file__),OUT/'05-SOURCE'/Path(__file__).name)
    print(json.dumps(record,indent=2),flush=True)

if __name__=='__main__':main()
