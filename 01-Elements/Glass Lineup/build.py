"""Steersman glass pours for the whole range (4 craft beers + 4 hard sodas) for partner menus.
Run: py -3.12 build.py
  output/glasses/Steersman-Glass-<Name>.png : transparent cut-outs, all 824x1497, glass base on the same line
  output/Steersman-Glass-Lineup.png         : overview sheet (black, like the Mayflower poster) with name/style/ABV
Glass = the real sailor glass (Dis poster golden beer asset). Beers keep their foam head, liquid recoloured.
Sodas = Mayflower v5 look: no foam, fizzy liquid to the rim + real floating ice (Mayflower prep.over_ice).
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "../02-Posters/Mayflower Hard Soda"))
import prep as mf  # noqa: E402  ponytail: reuse the approved Mayflower glass + ice code, don't fork it

OUT = HERE / "output"
GL = OUT / "glasses"

# (name, style, abv, liquid (hue deg, sat x, value x) or None = untouched golden, soda?)
# ABV/style = On Tap posters (beer: newest bottle label, Dark Horse 5.2% from the real bottle photo; soda: newest can)
RANGE = [
    ("Flying Bees", "Honey Ale", "4.9%", None, False),
    ("Hoppy Monster", "Session IPA", "6.0%", (30, 1.12, .90), False),
    ("Space Pirate", "Galaxy Hopped Lager", "4.2%", (47, .62, 1.10), False),
    ("Dark Horse", "Brown Ale", "5.2%", (20, 1.05, .34), False),
    ("Peach", "Hard Soda", "5.0%", mf.LIQUID["peach"], True),
    ("Pink Guava", "Hard Soda", "4.9%", mf.LIQUID["pink-guava"], True),
    ("Tropical Punch", "Hard Soda", "6.5%", mf.LIQUID["tropical-punch"], True),
    ("Mango", "Hard Soda", "4.9%", (40, .66, 1.10), True),
]
# Mango needs its own ice mix (Mayflower only had the other three); a different 4-cube combo so no two glasses match
mf.FLOAT["mango"] = [(1, .92, 96, 40, .52, False), (5, .90, 486, 38, .54, True),
                     (0, .86, 250, 66, .42, True), (2, .88, 500, 70, .42, False)]


def slug(n):
    return n.lower().replace(" ", "-")


def pour(name, liq, soda):
    i = Image.open(mf.GLASS_SRC).convert("RGBA")
    a = i.getchannel("A").point(lambda v: 0 if v < 40 else v)  # drop the glow halo (as Mayflower)
    i.putalpha(a)
    i = i.crop(a.point(lambda v: 255 if v > 200 else 0).getbbox())
    out = i
    if liq:
        hsv = np.asarray(i.convert("RGB").convert("HSV"), np.float32)
        h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
        m = np.clip((s - 40) / 50, 0, 1) * ((h > 8) & (h < 60))  # golden beer only; foam/print/clear glass untouched
        deg, ks, kv = liq
        o = np.stack([np.where(m > 0, deg / 360 * 255, h), np.clip(s * (1 - m * (1 - ks)), 0, 255),
                      np.clip(v * (1 + m * (kv - 1)), 0, 255)], -1)
        out = Image.fromarray(np.uint8(o), "HSV").convert("RGB").convert("RGBA")
        out.putalpha(i.getchannel("A"))
    if soda:
        return mf.over_ice(out, np.asarray(i.convert("L"), np.float32), slug(name))
    if liq and liq[2] < .6:  # dark beer: cream-tan head instead of snow white
        g = np.asarray(out, np.float32)
        hsv = np.asarray(out.convert("RGB").convert("HSV"), np.float32)
        foam = ((hsv[..., 1] < 60) & (hsv[..., 2] > 150))[:mf.FOAM_END, :, None]
        g[:mf.FOAM_END, :, :3] *= np.where(foam, np.array([1, .93, .80]), 1)
        out = Image.fromarray(np.uint8(np.clip(g, 0, 255)), "RGBA")
    pad = Image.new("RGBA", (out.width, out.height + mf.HEAD))  # same canvas as the sodas: bases line up
    pad.paste(out, (0, mf.HEAD))
    return pad


SHEET = """<!doctype html><meta charset=utf-8><style>
@font-face{{font-family:Bronco;src:url('{bronco}')}}
@font-face{{font-family:Archivo;src:url('{archivo}')}}
body{{margin:0;width:1600px;height:2000px;background:#000;color:#fff;font-family:Archivo;overflow:hidden}}
.top{{text-align:center;padding-top:56px}} .top img{{height:92px}}
h1{{font:400 104px/1 Bronco;letter-spacing:3px;margin:22px 0 0}}
.sub{{font:600 20px/1 Archivo;letter-spacing:7px;color:#bbb;margin-top:14px}}
h2{{font:400 46px/1 Bronco;letter-spacing:3px;color:#FFC845;text-align:center;margin:56px 0 0}}
.row{{display:flex;justify-content:center;gap:28px;margin-top:20px}}
.it{{width:360px;text-align:center}} .it img{{height:560px;display:block;margin:0 auto}}
.n{{font:400 38px/1 Bronco;letter-spacing:1.5px;margin-top:14px}}
.s{{font:600 16px/1 Archivo;letter-spacing:3px;color:#bbb;margin-top:10px;text-transform:uppercase}}
.abv{{display:inline-block;font:800 17px/1 Archivo;background:#FFC845;color:#000;padding:6px 10px;margin-top:12px;letter-spacing:1px}}
</style>
<div class=top><img src='{logo}'><h1>ON TAP</h1><div class=sub>CRAFT BEER · HARD SODA · BREWED IN VIETNAM</div></div>
<h2>CRAFT BEER</h2><div class=row>{beer}</div>
<h2>HARD SODA</h2><div class=row>{soda}</div>"""


def card(name, style, abv):
    return (f"<div class=it><img src='glasses/Steersman-Glass-{name.replace(' ', '-')}.png'>"
            f"<div class=n>{name.upper()}</div><div class=s>{style}</div><div class=abv>{abv} ABV</div></div>")


if __name__ == "__main__":
    GL.mkdir(parents=True, exist_ok=True)
    for name, style, abv, liq, soda in RANGE:
        g = pour(name, liq, soda)
        assert g.size == (824, 1497), (name, g.size)
        g.save(GL / f"Steersman-Glass-{name.replace(' ', '-')}.png")
        print("glass", name, g.size)
    html = SHEET.format(
        bronco=(ROOT / "../06-Social-Events/4 July/Bronco.ttf").as_uri(), archivo=(ROOT / "../02-Posters/Mart Combo Posters/assets/fonts/Archivo.ttf").as_uri(),
        logo=(ROOT / "../02-Posters/Mayflower Hard Soda/assets/steersman-white.svg").as_uri(),
        beer="".join(card(n, s, a) for n, s, a, _, so in RANGE if not so),
        soda="".join(card(n, s, a) for n, s, a, _, so in RANGE if so))
    (OUT / "sheet.html").write_text(html, encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")  # bundled chromium missing on this machine
        page = b.new_page(device_scale_factor=2, viewport={"width": 1600, "height": 2000})
        page.goto((OUT / "sheet.html").as_uri(), wait_until="networkidle")
        page.evaluate("document.fonts.ready")
        over = page.evaluate("Math.max(...[...document.querySelectorAll('.it')].map(e => e.getBoundingClientRect().bottom))")
        assert over <= 1960, f"sheet content overflows: {over}px"
        page.screenshot(path=str(OUT / "Steersman-Glass-Lineup.png"))
        b.close()
    print("ok")
