"""Split layout.html / wayne.html into Canva layers -> canva/<page>/<id>.png (2x, transparent, cropped)
+ canva/<page>.json with each layer's px box. Text is exported as image layers too: the Canva API can't set fonts,
so editable Canva text fell back to the default font and broke the look (manager complaint 2026-11-30).
Run after cutout_v2.py / prep_wayne.py:  py -3.12 layers.py
"""
import json
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

H = Path(__file__).parent
OUT = H / "canva"
PAGES = {  # page name: (html, query, height)
    "post-chicken": ("layout.html", "f=post&chicken=1", 1350),
    "post-no-chicken": ("layout.html", "f=post&chicken=0", 1350),
    "story-chicken": ("layout.html", "f=story&chicken=1", 1920),
    "story-no-chicken": ("layout.html", "f=story&chicken=0", 1920),
    "story-wayne": ("wayne.html", "", 1920),
}
TEXT_JS = """() => [...document.querySelectorAll('.txt')].map(e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e);
  return {id: e.id || e.parentElement.id, text: e.innerText, box: [r.left, r.top, r.width, r.height], size: parseFloat(s.fontSize),
          color: s.color || s.fill, vertical: s.writingMode.startsWith('vertical')}; })"""
SOLO_JS = """id => { document.body.style.background = 'transparent';
  document.querySelectorAll('body > *').forEach(e => e.style.visibility = (e.id === id ? 'visible' : 'hidden')); }"""

with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", args=["--allow-file-access-from-files"])
    for name, (html, q, h) in PAGES.items():
        d = OUT / name; d.mkdir(parents=True, exist_ok=True)
        pg = b.new_page(viewport={"width": 1080, "height": h}, device_scale_factor=2)
        url = f"{(H / html).as_uri()}?{q}"
        pg.goto(url); pg.wait_for_selector("body[data-ready]")
        texts = pg.evaluate(TEXT_JS)
        ids = pg.evaluate("() => [...document.querySelectorAll('body > [id]')].map(e => e.id)")
        layers = []
        for i in ids:  # back-to-front = DOM order = Canva insert order
            pg.goto(url); pg.wait_for_selector("body[data-ready]"); pg.evaluate(SOLO_JS, i)
            f = d / f"{i}.png"; pg.screenshot(path=f, omit_background=True)
            im = Image.open(f); bb = im.getchannel("A").getbbox()
            if not bb: f.unlink(); continue
            im.crop(bb).save(f)
            layers.append({"id": i, "file": str(f.relative_to(H)), "box": [bb[0] / 2, bb[1] / 2, (bb[2] - bb[0]) / 2, (bb[3] - bb[1]) / 2]})
        (OUT / f"{name}.json").write_text(json.dumps({"height": h, "layers": layers, "texts": texts}, ensure_ascii=False, indent=1), "utf-8")
        print(name, [l["id"] for l in layers], [t["id"] for t in texts])
    b.close()
