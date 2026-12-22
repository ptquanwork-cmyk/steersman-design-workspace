import sys,json
from pathlib import Path
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'V5'/'tool-deps'))
import cv2,numpy as np,onnxruntime as ort
from PIL import Image
a=root/'V5'/'assets'
opts=ort.SessionOptions();opts.intra_op_num_threads=4
session=ort.InferenceSession(str(a/'u2netp.onnx'),sess_options=opts,providers=['CPUExecutionProvider'])
report=[]
for key in ['main','left','right']:
    im=Image.open(a/f'{key}-original.jpg').convert('RGB')
    small=np.array(im.resize((320,320),Image.Resampling.LANCZOS)).astype(np.float32)
    small=small/max(small.max(),1e-6)
    small=(small-np.array([.485,.456,.406],np.float32))/np.array([.229,.224,.225],np.float32)
    raw=session.run(None,{session.get_inputs()[0].name:small.transpose(2,0,1)[None].astype(np.float32)})[0][0,0]
    raw=(raw-raw.min())/(raw.max()-raw.min())
    prob=cv2.resize(raw,(960,1280),interpolation=cv2.INTER_CUBIC)
    seed=np.array(Image.open(a/f'{key}-seed.png').convert('RGBA'))[:,:,3]
    rough=cv2.resize(seed,(960,1280),interpolation=cv2.INTER_NEAREST)>128
    allowed=cv2.dilate(rough.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(19,19)))>0
    probable=(prob>.40)&allowed
    init=np.zeros((1280,960),np.uint8)
    init[(prob>.03)&allowed]=cv2.GC_PR_BGD
    init[probable]=cv2.GC_PR_FGD
    init[(prob>.97)&allowed]=cv2.GC_FGD
    image=cv2.resize(np.array(im),(960,1280),interpolation=cv2.INTER_AREA)
    bg=np.zeros((1,65),np.float64);fg=np.zeros((1,65),np.float64)
    cv2.grabCut(cv2.cvtColor(image,cv2.COLOR_RGB2BGR),init,None,bg,fg,4,cv2.GC_INIT_WITH_MASK)
    result=((init==cv2.GC_FGD)|(init==cv2.GC_PR_FGD)).astype(np.uint8)
    num,components,stats,_=cv2.connectedComponentsWithStats(result,8)
    if num>1:
        idx=1+np.argmax(stats[1:,cv2.CC_STAT_AREA])
        result=(components==idx).astype(np.uint8)
    alpha=cv2.resize(result*255,im.size,interpolation=cv2.INTER_CUBIC)
    alpha=cv2.GaussianBlur(alpha,(3,3),.4)
    Image.fromarray(alpha).save(a/f'{key}-model-mask.png')
    Image.fromarray(np.clip(prob*255,0,255).astype(np.uint8)).save(a/f'{key}-probability.png')
    report.append({'subject':key,'maskOnly':True,'photoPixelsRegenerated':False,'sourceSize':list(im.size)})
(a/'segmentation-check.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))

