"""Dimensional light/shade added to the original V5 print geometry.
All gradients, soft-shadow rings and native feature contours stay vector.
"""
from pathlib import Path
import importlib.util, json, hashlib, shutil, math
from reportlab.lib.colors import CMYKColor

HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
spec=importlib.util.spec_from_file_location('fur_v5',HERE/'build_hoppy_standee_v5.py')
fur=importlib.util.module_from_spec(spec);spec.loader.exec_module(fur)
b=fur.b;v=b.v;P=b.P
OUT=ROOT/'output'/'Hoppy-Monster-Standee-110x160cm-SHADOW-v6-2026-10-19'
for folder in ['01-PRINT-PDF','02-VECTOR-CUT','03-PREVIEWS','04-GUIDE','05-SOURCE']:
    (OUT/folder).mkdir(parents=True,exist_ok=True)
for mod in [fur,fur.texture,b,v]:mod.OUT=OUT
b.GUIDE_TITLE='HOPPY MONSTER / DIMENSIONAL SHADE V6'
b.GUIDE_SUBTITLE='Chuyển sắc và bóng mềm nằm trong file in. Miệng khoét rỗng; đường dao được tách riêng.'
b.GUIDE_FOOTER='19/10/2026 | V6: chuyển sắc, bóng mềm và tương phản. Khổ và đường khoét giữ nguyên V5.'

OPS=[]
def flat(p,color,alpha=1,stroke=None,sw=0):
    OPS.append(dict(p=p,kind='flat',color=color,alpha=alpha,stroke=stroke,sw=sw))
def gradient(p,kind,coords,colors,positions=None):
    OPS.append(dict(p=p,kind=kind,coords=coords,colors=colors,
                    positions=positions or [i/(len(colors)-1) for i in range(len(colors))],alpha=1))
def soft(cx,cy,rx,ry,color,opacity,clip=None,steps=40):
    op=dict(p=v.ellipse(cx,cy,rx,ry),kind='soft',cx=cx,cy=cy,rx=rx,ry=ry,
            color=color,opacity=opacity,alpha=1,steps=steps)
    if clip is not None:op['clip']=clip
    OPS.append(op)

def bbox(p):
    pts=p.sample(100)
    return min(x for x,y in pts),min(y for x,y in pts),max(x for x,y in pts),max(y for x,y in pts)
def feature(p,key):
    x0,y0,x1,y1=bbox(p);w=x1-x0;h=y1-y0
    if key=='yellow':
        gradient(p,'linear',(x0,y0,x1,y1),['#fff7ac','#ffe54f','#d5a521','#765018'],[0,.32,.72,1])
    elif key=='purple':
        gradient(p,'linear',(x0,y0,x1,y1),['#b0b6e8','#6978c4','#35458f','#19224e'],[0,.32,.72,1])
    elif key=='white':
        gradient(p,'radial',(x0+w*.31,y0+h*.25,max(w,h)*.82),
                 ['#fffff4','#f2f3e7','#b3c0ad','#65756a'],[0,.46,.78,1])
    elif key=='red':
        gradient(p,'radial',(x0+w*.34,y0+h*.27,max(w,h)*.86),
                 ['#ff8c8c','#e62e49','#9a1832','#480c20'],[0,.34,.75,1])
    elif key=='black':
        gradient(p,'linear',(x0,y0,x1,y1),['#28392f','#07110c','#010604'],[0,.45,1])
    else:flat(p,v.PALETTE[key][0])

for kind,p,fill,stroke,sw in v.ITEMS:
    if fill in ['highlight','highlight_edge','shade']:continue
    if p is b.BODY:
        gradient(p,'linear',(40,220,1080,1000),
                 ['#b6e785','#77c84c','#43a63b','#237f33','#104a2c'],[0,.23,.48,.75,1])
        soft(438,284,352,208,'#efffc0',.32,p)
        soft(100,940,156,628,'#d7f6a2',.40,p)
        soft(1046,966,130,640,'#001b10',.50,p)
        soft(550,1540,520,96,'#00160d',.24,p)
        soft(572,994,475,552,'#00180d',.43,p)
        # Contact shadows from the raised-looking eyes and horn roots.
        for g in [b.left_eye,b.right_eye]:
            x0,y0,x1,y1=v.bounds(g)
            soft((x0+x1)/2+16,y1-1,(x1-x0)*.60,(y1-y0)*.38,'#00170e',.68,p)
        soft(309,273,86,42,'#0a2e15',.14,p)
        soft(831,270,82,44,'#082a16',.17,p)
        for np,nf,ni in b.nostrils:
            x0,y0,x1,y1=bbox(np)
            soft((x0+x1)/2+6,y1+3,(x1-x0)*.73,(y1-y0)*.38,'#183a1b',.42,p)
        continue
    if p is b.HEAD_TOP:continue  # Smooth modeling replaces the heavy drawn brow outline.
    if p is b.BLACK_MOUTH:
        gradient(p,'linear',(180,445,905,1430),['#3c5840','#102b1a','#010805','#0b2115'],[0,.22,.58,1])
        continue
    if fill=='white' and p not in [q for g in [b.left_eye,b.right_eye] for q,f,i in g]:
        x0,y0,x1,y1=bbox(p)
        gradient(p,'linear',(x0,y0,x1,y1),['#ffffef','#eee9d5','#c2c5ad','#728472'],[0,.38,.78,1])
        continue
    if fill in ['texture_light','texture_dark']:
        flat(p,v.PALETTE[fill][0],.37)
    elif fill in ['fur_ink','fur_soft']:
        flat(p,'#143e28' if fill=='fur_ink' else '#38783c',.85 if fill=='fur_ink' else .65)
    elif fill:
        feature(p,fill)
    elif stroke:
        flat(p,None,stroke=v.PALETTE[stroke][0],sw=sw)

# Small catchlights are clipped to the native pupil contours.
for g in [b.left_eye,b.right_eye]:
    for p,f,i in g:
        if v.lookup[f.lower()]!='black':continue
        x0,y0,x1,y1=bbox(p);w=x1-x0;h=y1-y0
        if 25<w<100 and 25<h<100:
            soft(x0+w*.29,y0+h*.25,w*.11,h*.13,'#f5ffe5',.90,p,steps=20)
            flat(v.ellipse(x0+w*.27,y0+h*.23,w*.045,h*.055),'#ffffef',.88)

def cmyk_hex(h):
    r,g,bb=[int(h[j:j+2],16)/255 for j in [1,3,5]]
    k=1-max(r,g,bb)
    return CMYKColor(*([0,0,0,k] if k>.99999 else [(1-r-k)/(1-k),(1-g-k)/(1-k),(1-bb-k)/(1-k),k]))

def art_pdf(c):
    c.saveState();c.setLineJoin(1);c.setLineCap(1)
    c.setFillColor(cmyk_hex('#030505'));c.setStrokeColor(cmyk_hex('#030505'));c.setLineWidth(6)
    c.drawPath(v.RING.pdf(c),fill=1,stroke=1,fillMode=0)
    c.clipPath(v.RING.pdf(c),fill=0,stroke=0,fillMode=0)
    for op in OPS:
        c.saveState()
        if op.get('clip') is not None:c.clipPath(op['clip'].pdf(c),fill=0,stroke=0,fillMode=1)
        if op['kind']=='soft':
            c.setFillColor(cmyk_hex(op['color']));prev=0
            for j in range(op['steps']):
                radius=1-j/op['steps'];target=op['opacity']*(1-radius*radius)**2
                alpha=(target-prev)/(1-prev) if target>prev else 0
                if alpha>0:
                    c.setFillAlpha(alpha)
                    c.drawPath(v.ellipse(op['cx'],op['cy'],op['rx']*radius,op['ry']*radius).pdf(c),fill=1,stroke=0)
                prev=target
        elif op['kind']=='flat':
            if op['color']:c.setFillColor(cmyk_hex(op['color']))
            if op['stroke']:c.setStrokeColor(cmyk_hex(op['stroke']));c.setLineWidth(op['sw'])
            c.setFillAlpha(op['alpha']);c.setStrokeAlpha(op['alpha'])
            c.drawPath(op['p'].pdf(c),fill=bool(op['color']),stroke=bool(op['stroke']),fillMode=1)
        else:
            c.clipPath(op['p'].pdf(c),fill=0,stroke=0,fillMode=1)
            colors=[cmyk_hex(col) for col in op['colors']]
            method=c.linearGradient if op['kind']=='linear' else c.radialGradient
            method(*op['coords'],colors=colors,positions=op['positions'],extend=True)
        c.restoreState()
    # Fine dark contour retains clean cutter registration without a cartoon-heavy rim.
    c.setStrokeColor(cmyk_hex('#030b07'));c.setLineWidth(5)
    for p in [b.OUTER,b.MOUTH]:c.drawPath(p.pdf(c),fill=0,stroke=1)
    c.restoreState()

def art_svg():
    defs=[f'<clipPath id="board-ring"><path d="{v.RING.svg()}" clip-rule="evenodd"/></clipPath>']
    painted=[]
    for i,op in enumerate(OPS):
        gid=f'g{i}';clip=''
        if op.get('clip') is not None:
            defs.append(f'<clipPath id="c{i}"><path d="{op["clip"].svg()}"/></clipPath>')
            clip=f' clip-path="url(#c{i})"'
        if op['kind']=='soft':
            stops=''.join(f'<stop offset="{j/20}" stop-color="{op["color"]}" stop-opacity="{op["opacity"]*(1-(j/20)**2)**2:.6f}"/>' for j in range(21))
            defs.append(f'<radialGradient id="{gid}" cx="50%" cy="50%" r="50%">{stops}</radialGradient>')
            attrs=f'fill="url(#{gid})"'
        elif op['kind']=='flat':
            attrs=f'fill="{op["color"] or "none"}" opacity="{op["alpha"]:.6f}"'
            if op['stroke']:attrs+=f' stroke="{op["stroke"]}" stroke-width="{op["sw"]}"'
        else:
            coords=op['coords']
            if op['kind']=='linear':tag='linearGradient';coord=' '.join(f'{k}="{z}"' for k,z in zip(['x1','y1','x2','y2'],coords))
            else:tag='radialGradient';coord=' '.join(f'{k}="{z}"' for k,z in zip(['cx','cy','r'],coords))
            stops=''.join(f'<stop offset="{pos}" stop-color="{col}"/>' for pos,col in zip(op['positions'],op['colors']))
            defs.append(f'<{tag} id="{gid}" gradientUnits="userSpaceOnUse" {coord}>{stops}</{tag}>')
            attrs=f'fill="url(#{gid})"'
        painted.append(f'<path d="{op["p"].svg()}" {attrs}{clip} fill-rule="nonzero"/>')
    return ('<defs>'+''.join(defs)+'</defs>'
            +f'<path d="{v.RING.svg()}" fill="#030505" stroke="#030505" stroke-width="6" fill-rule="evenodd"/>'
            +'<g clip-path="url(#board-ring)" stroke-linecap="round" stroke-linejoin="round">'
            +''.join(painted)+''.join(f'<path d="{p.svg()}" fill="none" stroke="#030b07" stroke-width="5"/>' for p in [b.OUTER,b.MOUTH])+'</g>')

v.art_pdf=art_pdf;v.art_svg=art_svg
b.dims['surface_shading']={'type':'native CMYK vector gradients and vector soft shadows',
    'light_direction':'upper left','same_cut_geometry_as_v5':True,
    'soft_shadow_raster_filters':0,'operations':len(OPS)}

def main():
    fur.main()
    tone_record=OUT/'04-GUIDE'/'TEXTURE-AND-GEOMETRY.json'
    tone_data=json.loads(tone_record.read_text(encoding='utf-8'))
    tone_data.update({'new_tonal_shapes':0,'V4_flat_tonal_shapes_replaced_by_V6_shading':True})
    tone_record.write_text(json.dumps(tone_data,indent=2),encoding='utf-8')
    info={'operations':len(OPS),'gradients':sum(op['kind'] in ['linear','radial'] for op in OPS),
      'soft_shadows':sum(op['kind']=='soft' for op in OPS),
      'native_vector_shadows':True,'embedded_raster_artwork':False,
      'source_feature_contours_unchanged':True,'cut_geometry_unchanged':True,
      'outer_path_sha256':hashlib.sha256(b.OUTER.svg().encode()).hexdigest(),
      'mouth_path_sha256':hashlib.sha256(b.MOUTH.svg().encode()).hexdigest()}
    (OUT/'04-GUIDE'/'SHADE-DETAILS.json').write_text(json.dumps(info,indent=2),encoding='utf-8')
    shutil.copy2(Path(__file__),OUT/'05-SOURCE'/Path(__file__).name)
    print(json.dumps(info,indent=2),flush=True)

if __name__=='__main__':main()
