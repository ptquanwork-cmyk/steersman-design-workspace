# ponytail: throwaway probe - does a Chrome PDF land in Canva with live text?
import pathlib, sys
from playwright.sync_api import sync_playwright
root = pathlib.Path(__file__).resolve().parent.parent
html = f"""<html><head><style>
@font-face{{font-family:B;src:url('{(root/'fonts/BricolageGrotesque-ExtraBold.ttf').as_uri()}')}}
@page{{size:1080px 1080px;margin:0}} body{{margin:0;width:1080px;height:1080px;background:#003C71}}
h1{{font:800 160px B;color:#F5E1A4;margin:0;position:absolute;top:300px;left:80px}}
</style></head><body><h1>TAP TEST</h1>
<img src="{(root/'assets/steersman-vert-canvas.svg').as_uri()}" style="position:absolute;top:80px;left:270px;width:540px">
<svg style="position:absolute;top:600px;left:80px" width="300" height="200"><path d="M0 100 C50 0 250 0 300 100 S50 200 0 100Z" fill="#1d5a96"/></svg>
</body></html>"""
p = root/'work/canva_test.html'; p.write_text(html, encoding='utf-8')
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome'); pg = b.new_page()
    pg.goto(p.as_uri()); pg.wait_for_timeout(300)
    pg.pdf(path=str(root/'work/canva_test.pdf'), width='1080px', height='1080px', print_background=True)
    b.close()
print('ok')
