import sys; sys.path.insert(0, 'work')
from PIL import Image, ImageDraw
from geom import *
im = Image.open('../../01-Elements/SOURCE/2aoborgg28sojf8bzlbu3o2zsnaltofxc4rfwbre6.jpg').convert('RGB')
d = ImageDraw.Draw(im)
d.polygon(bowl_poly(), outline=(0,255,0))
x0,x1,y0,y1 = STEM; d.rectangle([x0,y0,x1,y1], outline=(0,255,0))
cx,cy,a,b = FOOT; d.ellipse([cx-a,cy-b,cx+a,cy+b], outline=(255,0,255))
cx,cy,a,b = SURF; d.ellipse([cx-a,cy-b,cx+a,cy+b], outline=(255,255,0))
d.line([(x, float(edge_y(x))) for x in range(0,1708,10)], fill=(0,255,255), width=2)
im.crop((1260,900,1580,1320)).resize((640,840)).save('work/ov_pink.png')
im.crop((0,1000,1708,1700)).resize((1200,492)).save('work/ov_edge.png')
