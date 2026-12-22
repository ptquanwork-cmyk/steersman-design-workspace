# ponytail: throwaway - HTML option 11 at Canva page size (2268 px), with and without text, for align.py
from pathlib import Path
from playwright.sync_api import sync_playwright
H = Path(__file__).resolve().parent
HIDE = """.k1,.k2a,.k2b,.s1,.s2,.pick,.flavors li b,.flavors li span,.kinds li b,.kinds li span,.kb b,.kb span,.sb b{
  color:transparent!important;-webkit-text-fill-color:transparent!important;text-shadow:none!important}
.pick i{background:#F5E1A4!important} svg text{fill:transparent!important}"""
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); pg = b.new_page(viewport={'width': 2268, 'height': 4536})
    pg.goto((H.parent / 'layouts.html').as_uri() + '?v=11&px=2268', wait_until='networkidle'); pg.evaluate('document.fonts.ready')
    pg.screenshot(path=str(H / 'ref-text.png'), clip={'x': 0, 'y': 0, 'width': 2268, 'height': 4535})
    pg.add_style_tag(content=HIDE); pg.wait_for_timeout(300)
    pg.screenshot(path=str(H / 'ref-notext.png'), clip={'x': 0, 'y': 0, 'width': 2268, 'height': 4535})
    b.close()
