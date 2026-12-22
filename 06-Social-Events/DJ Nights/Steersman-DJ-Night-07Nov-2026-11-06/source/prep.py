# Builds poster layers: B&W DJ cutout, scissor-cut sticker backing, bottle, paper background.
import os,numpy as np,cv2
A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets')
P=lambda n:os.path.join(A,n)
KIT=r'C:\Users\quanp\Downloads\CODEX WORKSPACE\Steerman\01-Elements\Package to understand Steerman\Steersman-Marketing-Brand-Kit-2026-10-06\07-Products-Transparent-8'
BEACON=np.array([0x41,0xD1,0xFE],float)  # BGR
src=cv2.imread(P('dj-original.jpg'));H,W=src.shape[:2]
a=cv2.imread(P('dj-model-mask.png'),0).astype(np.float32)/255
# drop crate, cables, ashtray and lighter: keep everything above the controller's front edge
cutaway=np.array([[0,1503],[22,1508],[46,1592],[290,1612],[560,1640],[800,1664],[822,1640],[832,1590],[868,1535],[905,1484],[W,1484],[W,H],[0,H]])
keep=np.full((H,W),255,np.uint8);cv2.fillPoly(keep,[cutaway],0)
a*=cv2.GaussianBlur(keep,(0,0),1.1).astype(np.float32)/255
a=np.clip((a-.08)/.84,0,1)
# B&W grade
lab=cv2.cvtColor(src,cv2.COLOR_BGR2LAB);L=lab[...,0]
L=cv2.createCLAHE(1.25,(8,8)).apply(cv2.fastNlMeansDenoising(L,None,3,5,15)).astype(np.float32)/255
g=np.clip((L-.035)/.90,0,1);g=g*g*(3-2*g)*.55+g*.45
out=np.dstack([g*244+8,g*250+8,g*255+8])
# controller LEDs and pads stay lit in Beacon yellow
b,gr,r=[src[...,i].astype(np.float32) for i in range(3)]
led=((r>150)&(gr>95)&(b<125)&(r-b>70)).astype(np.float32)
zone=np.zeros((H,W),np.float32);cv2.fillPoly(zone,[np.array([[20,1505],[225,1400],[908,1460],[908,1540],[800,1664],[46,1592]])],1)
led=cv2.GaussianBlur(led*zone,(0,0),1.3)[...,None]
out=out*(1-led)+(BEACON*(.55+.6*g[...,None]))*led
rgba=np.dstack([np.clip(out,0,255),a*255]).astype(np.uint8)
ys,xs=np.where(a>.02);box=(xs.min(),ys.min(),xs.max()+1,ys.max()+1);print('dj box',box)
pad=44;x0,y0,x1,y1=box[0]-pad,box[1]-pad,box[2]+pad,box[3]+pad
canvas=np.zeros((H+400,W+400,4),np.uint8);canvas[200:200+H,200:200+W]=rgba
crop=canvas[y0+200:y1+200,x0+200:x1+200];cv2.imwrite(P('dj.png'),crop)
# scissor-cut sticker: dilate then facet the contour
m=(crop[...,3]>110).astype(np.uint8)*255
m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25)))
d=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(55,55)))
c=max(cv2.findContours(d,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0],key=cv2.contourArea)
poly=cv2.approxPolyDP(c,11,True);print('facets',len(poly))
S=4;st=np.zeros((crop.shape[0]*S,crop.shape[1]*S),np.uint8);cv2.fillPoly(st,[poly*S],255)
st=cv2.resize(st,(crop.shape[1],crop.shape[0]),interpolation=cv2.INTER_AREA)
cv2.imwrite(P('dj-sticker.png'),np.dstack([np.full_like(st,255),np.full_like(st,255),np.full_like(st,255),st]))
# bottle + its sticker backing
p=cv2.imread(os.path.join(KIT,'05-Flying-Bees-Craft-Beer.png'),cv2.IMREAD_UNCHANGED)
ys,xs=np.where(p[...,3]>200);p=p[ys.min():ys.max()+1,xs.min():xs.max()+1]
p=cv2.copyMakeBorder(p,50,50,50,50,cv2.BORDER_CONSTANT,value=(0,0,0,0));cv2.imwrite(P('bottle.png'),p);print('bottle',p.shape)
d=cv2.dilate((p[...,3]>128).astype(np.uint8)*255,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(61,61)))
c=max(cv2.findContours(d,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0],key=cv2.contourArea)
st=np.zeros(d.shape,np.uint8);cv2.fillPoly(st,[cv2.approxPolyDP(c,10,True)],255,cv2.LINE_AA)
cv2.imwrite(P('bottle-sticker.png'),np.dstack([np.full_like(st,255)]*3+[st]))
# paper background
def paper(w,h,seed):
    rng=np.random.default_rng(seed)
    n=sum(cv2.resize(rng.normal(0,1,(h//s+2,w//s+2)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)*k for s,k in((320,1),(110,.55),(36,.3),(9,.14)))
    n=n/np.abs(n).max()
    bg=np.ones((h,w,3),np.float32)*BEACON
    bg*=(1+.03*n)[...,None]
    ink=np.clip((cv2.GaussianBlur(rng.random((h,w)).astype(np.float32),(0,0),.8)-.655)/.03,0,1)*.16  # fine print specks
    bg=bg*(1-ink[...,None])+16*ink[...,None]
    return np.clip(bg,0,255).astype(np.uint8)
cv2.imwrite(P('paper-post.png'),paper(1080,1350,7));cv2.imwrite(P('paper-story.png'),paper(1080,1920,11))
