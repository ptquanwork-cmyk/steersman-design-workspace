# Renders Post + Story from the layers in assets/. Run prep.py first.
import os,math,subprocess,random
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__));OUT=os.path.dirname(HERE)
CHROME=r'C:\Program Files\Google\Chrome\Application\chrome.exe'
KIT=r'file:///C:/Users/quanp/Downloads/CODEX WORKSPACE/Steerman/01-Elements/Package to understand Steerman/Steersman-Marketing-Brand-Kit-2026-10-06/09-Fonts-and-Logos/Fonts/Core/'
Y,K,W='#FED141','#101010','#FFFFFF'

def sparkle(x,y,r,fill=K,rot=0):
    q=r*.13;p=f'M0 {-r}Q{q} {-q} {r} 0Q{q} {q} 0 {r}Q{-q} {q} {-r} 0Q{-q} {-q} 0 {-r}Z'
    return f'<svg class=a style="left:{x-r}px;top:{y-r}px;transform:rotate({rot}deg)" width={2*r} height={2*r} viewBox="{-r} {-r} {2*r} {2*r}"><path d="{p}" fill="{fill}"/></svg>'

def vinyl(x,y,r,dark=False):
    g=''.join(f'<circle r="{i}" fill="none" stroke="#2c2c2c" stroke-width=".9"/>' for i in range(int(r*.40),int(r*.97),5))
    return f'''<svg class=a style="left:{x-r}px;top:{y-r}px" width={2*r} height={2*r} viewBox="{-r} {-r} {2*r} {2*r}">
    <circle r="{r}" fill="{'#1d1d1d' if dark else K}"/>{g}
    <path d="M0 0L{r*.98} {-r*.20}A{r} {r} 0 0 1 {r*.84} {r*.54}Z" fill="#fff" opacity=".10"/>
    <path d="M0 0L{-r*.98} {r*.20}A{r} {r} 0 0 1 {-r*.84} {-r*.54}Z" fill="#fff" opacity=".10"/>
    <circle r="{r*.33}" fill="{Y}"/><circle r="{r*.27}" fill="none" stroke="{K}" stroke-width="2"/><circle r="{r*.045}" fill="{K}"/></svg>'''

def speaker(x,y,w,rot):
    h=w*1.3
    def cone(cx,cy,r):
        return f'''<circle cx="{cx}" cy="{cy}" r="{r}" fill="#0b0b0b" stroke="#6d6d6d" stroke-width="{r*.05}"/>
        <circle cx="{cx}" cy="{cy}" r="{r*.86}" fill="url(#cone)"/><circle cx="{cx}" cy="{cy}" r="{r*.62}" fill="none" stroke="#000" stroke-width="{r*.03}" opacity=".6"/>
        <circle cx="{cx}" cy="{cy}" r="{r*.34}" fill="url(#dome)"/>'''
    sc=''.join(f'<circle cx="{a}" cy="{b}" r="4.5" fill="#8a8a8a"/>' for a,b in((16,16),(w-16,16),(16,h-16),(w-16,h-16)))
    return f'''<svg class="a cut" style="left:{x}px;top:{y}px;transform:rotate({rot}deg)" width={w+28} height={h+28} viewBox="-14 -14 {w+28} {h+28}">
    <defs><radialGradient id=cone cx=".42" cy=".38"><stop offset="0" stop-color="#6b6b6b"/><stop offset=".55" stop-color="#2b2b2b"/><stop offset="1" stop-color="#0c0c0c"/></radialGradient>
    <radialGradient id=dome cx=".36" cy=".32"><stop offset="0" stop-color="#ffffff"/><stop offset=".45" stop-color="#a9a9a9"/><stop offset="1" stop-color="#303030"/></radialGradient>
    <linearGradient id=box x2="1" y2="1"><stop offset="0" stop-color="#3a3a3a"/><stop offset="1" stop-color="#121212"/></linearGradient></defs>
    <rect x="-14" y="-14" width="{w+28}" height="{h+28}" fill="{W}"/><rect width="{w}" height="{h}" rx="7" fill="url(#box)"/>{sc}
    {cone(w/2,h*.31,w*.17)}{cone(w/2,h*.68,w*.36)}</svg>'''

def badge(x,y,r,l1,l2):
    n=18;pts=[]
    for i in range(n*2):
        a=i*math.pi/n;rr=r if i%2==0 else r*.87
        pts.append(f'{rr*math.cos(a):.1f},{rr*math.sin(a):.1f}')
    return f'''<div class=a style="left:{x-r}px;top:{y-r}px;width:{2*r}px;height:{2*r}px;transform:rotate(9deg)">
    <svg width={2*r} height={2*r} viewBox="{-r} {-r} {2*r} {2*r}" style="position:absolute;overflow:visible;filter:drop-shadow(7px 8px 0 {W})"><polygon points="{' '.join(pts)}" fill="{K}"/></svg>
    <div class=imp style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;color:{Y};line-height:1">
    <span style="font-size:{r*.38}px;color:{W}">{l1}</span><span style="font-size:{r*.46}px;margin-top:{r*.04}px;letter-spacing:-1px">{l2}</span></div></div>'''

def strip(x,y,text,size,rot,bg=W,fg=K,padx=.14,shadow=K,seed=1):
    random.seed(seed);j=lambda:random.uniform(0,1.1)
    clip=f'polygon({j()}% {j()*3}%,{100-j()}% 0,100% {100-j()*3}%,{j()}% 100%)'
    return f'''<div class="a imp" style="left:{x}px;top:{y}px;transform:rotate({rot}deg);filter:drop-shadow(8px 9px 0 {shadow})">
    <div style="background:{bg};color:{fg};font-size:{size}px;line-height:1.14;padding:0 {size*padx}px;clip-path:{clip}">{text}</div></div>'''

def word(x,y,text,size,rot,tilts,stroke=30,dx=''):
    """Black Bricolage lettering on a hand-cut white contour, each letter nudged."""
    return f'''<svg class=a style="left:{x}px;top:{y}px;overflow:visible;transform:rotate({rot}deg);transform-origin:0 100%;filter:drop-shadow(8px 9px 0 {K})" width=10 height={size}>
    <text y="{size}" dx="{dx}" style="font-kerning:none;font-variant-ligatures:none" font-family="Bricolage" font-weight="800" font-size="{size}" fill="{K}" stroke="{W}" stroke-width="{stroke}" stroke-linejoin="miter" stroke-miterlimit="1.6" paint-order="stroke" rotate="{tilts}" letter-spacing="{size*.045}">{text}</text></svg>'''

def dj(x,y,s):
    w,h=int(1243*s),int(1212*s)
    return f'''<img class=a src="assets/dj-sticker.png" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;filter:drop-shadow(10px 12px 0 {K})">
    <img class=a src="assets/dj.png" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">'''

def logo(x,y,d):
    p=d*.075
    return f'''<div class=a style="left:{x-p}px;top:{y-p}px;width:{d+2*p}px;height:{d+2*p}px;border-radius:50%;background:{W};filter:drop-shadow(7px 8px 0 {K})"></div>
    <img class=a src="assets/logo.svg" style="left:{x}px;top:{y}px;width:{d}px;height:{d}px">'''

def band(y,h,w,name_size,name_y,addr_y):
    """Black band with a hand-torn top edge; artist name and venue live here."""
    random.seed(3);p=[(0,30)];x=0
    while x<w:
        x+=random.randint(24,70);p.append((min(x,w),random.randint(0,30)))
    pts=' '.join(f'{a},{b}' for a,b in p)+f' {w},{h} 0,{h}'
    return f'''<svg class=a style="left:0;top:{y}px" width={w} height={h}><polygon points="{pts}" fill="{K}"/></svg>
    <div class=a style="left:0;width:{w}px;top:{name_y}px;text-align:center;color:{Y};font:800 {name_size}px/1 Bricolage;letter-spacing:-2px;white-space:nowrap">DJ CLASZY B</div>
    <div class=a style="left:0;width:{w}px;top:{addr_y}px;display:flex;justify-content:center;align-items:center;gap:16px;color:{W}">
    <span class=imp style="font-size:33px;color:{W}">STEERSMAN BREWERY</span>
    <span style="width:3px;height:36px;background:{Y}"></span>
    <span style="font:700 31px Commissioner">84 Phạm Viết Chánh, Bình Thạnh</span></div>'''

def page(w,h,body,paper):
    return f'''<!doctype html><meta charset=utf-8><style>
    @font-face{{font-family:Bricolage;font-weight:800;src:url("{KIT}BricolageGrotesque-ExtraBold.ttf")}}
    @font-face{{font-family:Commissioner;font-weight:700;src:url("{KIT}Commissioner-Bold.ttf")}}
    html,body{{margin:0;width:{w}px;height:{h}px;overflow:hidden}}
    body{{position:relative;background:url(assets/{paper}) 0 0/100% 100%}}
    .a{{position:absolute}} .imp{{font-family:Bricolage,sans-serif;font-weight:800;white-space:nowrap}}
    .cut{{filter:drop-shadow(8px 9px 0 {K})}}
    </style>{body}'''

POST=(1080,1350,'paper-post.png',''.join([
    vinyl(30,30,235),
    logo(345,40,160),
    sparkle(610,110,46,W),sparkle(565,205,17,K),sparkle(176,300,22,K),sparkle(1030,350,30,K),sparkle(1000,440,14,W),
    dj(96,176,.80),
    badge(932,136,118,'SAT','07.11.26'),
    word(66,352,'DJ',262,-5,'-2 2'),
    word(58,612,'NIGHT',150,-3,'-1 1 -1 1 0',dx='0 0 0 0 9'),
    strip(70,802,'STARTING 8PM',50,3,bg=K,fg=Y,shadow=W,seed=8),
    speaker(796,936,150,-4),
    band(1124,226,1080,152,1146,1280),
]))
STORY=(1080,1920,'paper-story.png',''.join([  # text kept inside IG safe zone: y 250-1600
    vinyl(0,120,300),
    logo(350,272,176),
    sparkle(640,330,46,W),sparkle(590,440,18,K),sparkle(180,500,24,K),sparkle(1030,610,30,K),sparkle(1000,700,14,W),
    dj(96,430,.80),
    badge(902,350,126,'SAT','07.11.26'),
    word(66,606,'DJ',262,-5,'-2 2'),
    word(58,866,'NIGHT',150,-3,'-1 1 -1 1 0',dx='0 0 0 0 9'),
    strip(70,1056,'STARTING 8PM',50,3,bg=K,fg=Y,shadow=W,seed=8),
    speaker(796,1190,150,-4),
    band(1378,542,1080,152,1400,1534),
    vinyl(540,1970,300,dark=True),
    sparkle(130,1760,34,Y),sparkle(205,1700,14,W),sparkle(950,1760,34,Y),sparkle(875,1700,14,W),
]))

for name,(w,h,paper,body) in {'Post':POST,'Story':STORY}.items():
    f=os.path.join(HERE,f'{name}.html');open(f,'w',encoding='utf8').write(page(w,h,body,paper))
    big=os.path.join(HERE,f'.{name}@2x.png')
    subprocess.run([CHROME,'--headless=new','--disable-gpu','--hide-scrollbars','--force-device-scale-factor=2',f'--window-size={w},{h}',f'--screenshot={big}','--allow-file-access-from-files','--virtual-time-budget=3000','file:///'+f.replace('\\','/')],check=True,capture_output=True,timeout=90)
    im=Image.open(big).convert('RGB');print(name,im.size)
    im=im.crop((0,0,w*2,h*2)).resize((w,h),Image.LANCZOS)
    n=os.path.join(OUT,f'Steersman-DJ-Night-07Nov-{name}-{w}x{h}')
    im.save(n+'.png');im.save(n+'.jpg',quality=95,subsampling=0);os.remove(big)
