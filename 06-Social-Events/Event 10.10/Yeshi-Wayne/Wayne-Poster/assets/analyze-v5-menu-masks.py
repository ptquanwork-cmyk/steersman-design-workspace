import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'V5'/'tool-deps'))
import cv2,numpy as np
from PIL import Image
root=Path(__file__).resolve().parent.parent
arr=np.array(Image.open(root/'V4'/'Wayne-10.10-V4-Blue-Original-Bottles-1080x1350.png').convert('RGB'))
mask=np.zeros((1350,1080),np.uint8)
for x,y,w,h in [(12,691,298,129),(14,798,308,143),(802,702,271,121),(793,811,285,136)]:
    part=arr[y:y+h,x:x+w].astype(np.int16)
    sel=((part[:,:,2]>part[:,:,0]+20)&(part[:,:,2]>part[:,:,1]+20)).astype(np.uint8)*255
    contours,_=cv2.findContours(sel,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    contours=[c for c in contours if cv2.contourArea(c)>1000]
    if not contours: raise Exception('Missing menu outline')
    c=max(contours,key=cv2.contourArea)
    local=np.zeros((h,w),np.uint8);cv2.drawContours(local,[c],-1,255,-1)
    local=cv2.dilate(local,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
    mask[y:y+h,x:x+w]=np.maximum(mask[y:y+h,x:x+w],local)
Image.fromarray(mask).save(root/'V5'/'assets'/'protected-menu-mask.png')
print('Native menu signs isolated unchanged.')

