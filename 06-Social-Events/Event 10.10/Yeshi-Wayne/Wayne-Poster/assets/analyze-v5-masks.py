import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'V5'/'tool-deps'))
import cv2
import numpy as np
from PIL import Image
folder=Path(__file__).resolve().parent.parent/'V5'/'assets'
anchors={
'main':[(600,755,70,95),(690,1290,150,245),(228,1025,28,45),(234,905,18,62),(294,704,34,48),(325,901,24,64),(1191,1015,47,35),(1083,850,26,38),(1030,612,40,48),(982,838,28,75)],
'left':[(491,696,51,56),(561,992,90,180),(307,729,15,81),(315,481,17,26),(305,576,18,41),(801,951,50,23)],
'right':[(698,698,50,74),(624,1072,116,182),(999,883,27,65),(1000,623,24,27),(963,745,18,53),(282,1048,14,52),(376,1358,32,19)]
}
report=[]
for key in ['main','left','right']:
    rgb=np.array(Image.open(folder/f'{key}-original.jpg').convert('RGB'))
    seed=np.array(Image.open(folder/f'{key}-seed.png').convert('RGBA'))[:,:,3]
    h,w=rgb.shape[:2]
    cw,ch=960,1280
    photo=cv2.resize(rgb,(cw,ch),interpolation=cv2.INTER_AREA)
    rough=cv2.resize(seed,(cw,ch),interpolation=cv2.INTER_NEAREST)>128
    expanded=cv2.dilate(rough.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(35,35)))>0
    mask=np.zeros((ch,cw),np.uint8)
    mask[expanded]=cv2.GC_PR_BGD
    mask[rough]=cv2.GC_PR_FGD
    for x,y,rx,ry in anchors[key]:
        cv2.ellipse(mask,(round(x*cw/1368),round(y*ch/1824)),(round(rx*cw/1368),round(ry*ch/1824)),0,0,360,cv2.GC_FGD,-1)
    bg=np.zeros((1,65),np.float64);fg=np.zeros((1,65),np.float64)
    cv2.grabCut(cv2.cvtColor(photo,cv2.COLOR_RGB2BGR),mask,None,bg,fg,6,cv2.GC_INIT_WITH_MASK)
    alpha=((mask==cv2.GC_FGD)|(mask==cv2.GC_PR_FGD)).astype(np.uint8)*255
    alpha=cv2.resize(alpha,(w,h),interpolation=cv2.INTER_CUBIC)
    alpha=cv2.GaussianBlur(alpha,(3,3),0.45)
    Image.fromarray(alpha).save(folder/f'{key}-segmentation-mask.png')
    ys,xs=np.where(alpha>128)
    report.append({'subject':key,'method':'GrabCut segmentation only; original RGB photograph remains unchanged','size':[w,h],'bounds':[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]})
(folder/'mask-analysis.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))

