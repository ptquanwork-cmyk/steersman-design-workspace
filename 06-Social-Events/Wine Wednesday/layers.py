"""Split carousel.html into Canva layers -> canva/s<N>/<NN-name>.png|jpg (2x, cropped) + canva/layers.json.
Text goes out as image layers in the real fonts: the Canva API can't set fonts (see Tuesday Mega Chicken/layers.py).
Run after build.py:  py -3.12 layers.py
"""
import hashlib
import json
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
OUT = HERE / "canva"
# back-to-front = Canva insert order
SEL = [("photo", ".photo"), ("shade", ".shade"), ("kicker", ".kick"), ("title", ".big"),
       ("offer-200k", ".offer b"), ("offer-text", ".offer span"), ("sub", ".sub"),
       ("label", ".lab"), ("arrow", "svg.arrows g")]
SOLO_CSS = """html,body,.sheet{background:transparent!important}
.solo-mode *{visibility:hidden!important}.solo-mode .solo,.solo-mode .solo *{visibility:visible!important}
body.keep-bg{background:var(--ink)!important}"""  # body: the sheet itself is visibility:hidden in solo mode
OPAQUE = {1}  # slides whose photo is the Canva page background: bake it onto the ink so it is fully opaque

with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
    pages, seen = [], {}
    for s in (1, 2, 3, 4):
        d = OUT / f"s{s}"
        d.mkdir(parents=True, exist_ok=True)
        pg.goto(f"{(HERE / 'carousel.html').as_uri()}?s={s}", wait_until="networkidle")
        pg.evaluate("document.fonts.ready")
        pg.add_style_tag(content=SOLO_CSS)
        targets = []
        for name, sel in SEL:
            n = pg.evaluate(f"(sel) => document.querySelectorAll('.slide{s} ' + sel).length", sel)
            targets += [(f"{name}{'-' + str(i + 1) if n > 1 else ''}", f".slide{s} {sel}", i) for i in range(n)]
        targets.append(("logo", ".logo", 0))
        layers = []
        for k, (name, sel, i) in enumerate(targets):
            pg.evaluate("""([sel, i]) => { document.querySelectorAll('.solo').forEach(e => e.classList.remove('solo'));
                document.body.classList.add('solo-mode'); document.querySelectorAll(sel)[i].classList.add('solo'); }""", [sel, i])
            pg.evaluate("on => document.body.classList.toggle('keep-bg', on)", name == "photo" and s in OPAQUE)
            tmp = d / "_tmp.png"
            pg.screenshot(path=str(tmp), omit_background=True, clip={"x": 0, "y": 0, "width": 1080, "height": 1350})
            im = Image.open(tmp).convert("RGBA")  # chrome drops alpha when the shot is fully opaque
            bb = im.getchannel("A").getbbox()
            if not bb:
                continue
            im = im.crop(bb)
            opaque = im.getchannel("A").getextrema()[0] == 255
            f = d / f"{k:02d}-{name}.{'jpg' if opaque else 'png'}"
            (im.convert("RGB").save(f, quality=94) if opaque else im.save(f, optimize=True))
            h = hashlib.md5(im.convert("RGBA").tobytes()).hexdigest()
            layers.append({"name": name, "file": str(f.relative_to(HERE)).replace("\\", "/"), "dup_of": seen.get(h), "hash": h,
                           "box": [bb[0] / 2, bb[1] / 2, (bb[2] - bb[0]) / 2, (bb[3] - bb[1]) / 2]})
            seen.setdefault(h, layers[-1]["file"])
        tmp.unlink(missing_ok=True)
        pages.append({"slide": s, "layers": layers})
        print(s, [l["name"] for l in layers])
    b.close()
(OUT / "layers.json").write_text(json.dumps(pages, indent=1), "utf-8")
