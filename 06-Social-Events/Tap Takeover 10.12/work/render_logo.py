import pathlib
from playwright.sync_api import sync_playwright
root = pathlib.Path(__file__).resolve().parent.parent
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome'); pg = b.new_page(viewport={'width':2500,'height':1200})
    for name in ['steersman-vert-canvas', 'steersman-canvas']:
        svg = (root/f'assets/{name}.svg').read_text(encoding='utf-8').split('?>',1)[-1]
        h = root/'work/_logo.html'
        h.write_text(f"<html><body style='margin:0;background:transparent'><div id=i style='width:2400px'>{svg}</div></body></html>", encoding='utf-8')
        pg.goto(h.as_uri()); pg.add_style_tag(content='#i svg{width:2400px;height:auto;display:block}'); pg.wait_for_timeout(200)
        pg.locator('#i').screenshot(path=str(root/f'work/{name}.png'), omit_background=True)
    b.close()
