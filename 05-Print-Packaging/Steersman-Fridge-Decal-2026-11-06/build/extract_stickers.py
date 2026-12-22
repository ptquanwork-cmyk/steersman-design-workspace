# Tach sticker vector tu Sticker.pdf -> PNG nen trong suot, do phan giai cao.
import fitz,re,sys
from pathlib import Path
SRC=Path('../../02-Posters/Dis poster/Package to understand Steerman/Misc. Icon Pack/Sticker.pdf')
OUT=Path('assets/stickers')
d=fitz.open(SRC);p=d[0]
dr=p.get_drawings();print(dr[0]['rect'],dr[0].get('fill'),dr[1]['rect'],dr[1].get('fill'))
xref=p.get_contents()[0];s=d.xref_stream(xref)
print(len(p.get_contents()),s[:300])
# cluster: merge bbox overlap
rects=[fitz.Rect(x['rect']) for x in dr[1:] if x['rect'].width<500]
cl=[]
for r in rects:
    r=fitz.Rect(r)
    hit=[c for c in cl if (c+(-3,-3,3,3)).intersects(r)]
    for c in hit: r|=c; cl.remove(c)
    cl.append(r)
ch=True
while ch:
    ch=False
    for i in range(len(cl)):
        for j in range(i+1,len(cl)):
            if (cl[i]+(-3,-3,3,3)).intersects(cl[j]):
                cl[i]|=cl[j];cl.pop(j);ch=True;break
        if ch:break
cl=[c for c in cl if c.width>20]
cl.sort(key=lambda c:(round(c.y0/170),c.x0))
for i,c in enumerate(cl): print(i,[round(v) for v in c])
names={0:'bottle_plain',1:'bottle_flying',2:'bottle_hoppy',3:'bottle_dark',4:'bee_barley',5:'monster',6:'bee_hops',
10:'captain_honey',11:'captain_horse',12:'glass_light',13:'glass_dark',14:'captain_monster',15:'money',16:'tray',17:'hop'}
c=cl[0]+(-2,-2,2,2);z=3400/max(c.width,c.height)
p.get_pixmap(matrix=fitz.Matrix(z,z),clip=c).save(OUT/'_plain_rgb.png')  # nhan chai plain can nen goc
d.update_stream(xref,s.replace(b'0.02 0.21 0.96 0 k\n/GS0 gs\n0 0 1190.552 841.89 re\nf\n',b'',1))
p=d[0]
from PIL import Image
for i,n in names.items():
    c=cl[i]+(-2,-2,2,2)
    z=3400/max(c.width,c.height)
    pm=p.get_pixmap(matrix=fitz.Matrix(z,z),clip=c,alpha=True)
    pm.save(OUT/f'{n}.png')
    im=Image.open(OUT/f'{n}.png');bb=im.getchannel('A').point(lambda v:255 if v>8 else 0).getbbox()
    im=im.crop(bb)
    # o trong sticker goc de lo nen vang cua to A3 (vd nhan chai): lap lai bang dung mau nen
    from PIL import ImageDraw,ImageFilter
    sm=im.getchannel('A').resize((im.width//3,im.height//3)).point(lambda v:255 if v>100 else 0)
    pad=Image.new('L',(sm.width+4,sm.height+4),0);pad.paste(sm,(2,2))
    ImageDraw.floodfill(pad,(0,0),128)
    hole=pad.crop((2,2,sm.width+2,sm.height+2)).point(lambda v:255 if v==0 else 0).filter(ImageFilter.MaxFilter(5)).resize(im.size)
    base=Image.new('RGBA',im.size,(0,0,0,0));base.paste((250,200,31,255),(0,0),hole);base.alpha_composite(im)
    if n=='bottle_plain':
        rgb=Image.open(OUT/'_plain_rgb.png').convert('RGBA').crop(bb);rgb.putalpha(im.getchannel('A'));base=rgb
    base.save(OUT/f'{n}.png',optimize=True);print(n,bb)
# pin/keychain PNG goc (chi co raster): cat sat vien
PK=Path('../../02-Posters/Dis poster/Package to understand Steerman')
for src,n in [('Pin/Pin/Pin Boat 3.5x4cm.png','boat'),('Pin/Pin/Pin Cheer 4.6x4cm.png','captain_cheer'),('Pin/Pin/Pin Surf 2.7x4cm.png','surf'),('Pin/Pin/Pin Bee Left 3.1x4cm.png','bee_pin')]:
    im=Image.open(PK/src).convert('RGBA');bb=im.getchannel('A').point(lambda v:255 if v>8 else 0).getbbox()
    im=im.crop(bb);im=im.resize((im.width*4,im.height*4),Image.LANCZOS).filter(ImageFilter.UnsharpMask(8,110,2));print(n,im.size);im.save(OUT/f'{n}.png')
(OUT/'_plain_rgb.png').unlink()
