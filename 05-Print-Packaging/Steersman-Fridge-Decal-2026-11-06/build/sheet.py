from PIL import Image
import sys,glob,os
v=sys.argv[1]
keys=sys.argv[2:] or ['01','02','03']
fs=[f for k in keys for f in sorted(glob.glob(f'{v}/*-{k}-*.png'))]
ims=[Image.open(f).convert('RGBA') for f in fs]
H=1400;x=10;out=[]
for i in ims:
    s=min(H/i.height,1 if i.height>i.width else 900/i.width); j=i.resize((int(i.width*s),int(i.height*s)));out.append((j,x));x+=j.width+14
S=Image.new('RGB',(x,H+20),(120,120,120))
for j,xx in out:S.paste(j,(xx,10),j)
S.save(os.environ['TEMP']+f'/sheet_{v[0]}.png');print(S.size)
