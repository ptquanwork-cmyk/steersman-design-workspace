"""Beacon (#FED141) version of Design 2: cream ink/wear/wordmark recoloured to Anchor, then poster.html?c=beacon
-> out/Steersman-x-HoD-Tap-Takeover-Beacon-<fmt>.png.   Run: py -3.12 beacon.py [fmt ...]
"""
import re, sys
from PIL import Image
from playwright.sync_api import sync_playwright
from build import FMT, OVER, H

A = H / "assets"
ANCHOR = (5, 28, 44)  # #051C2C
for n in ["ink-pint", "ink-keg", *(f"wear-{f}" for f in FMT)]:  # single-colour cream art: keep alpha, swap rgb
    a = Image.open(A / f"{n}.png").convert("RGBA").getchannel("A")
    im = Image.new("RGBA", a.size, ANCHOR); im.putalpha(a); im.save(A / f"{n}-anchor.png")
a = Image.open(H / "canva/st-wordmark.png").getchannel("A")  # Canva upload of the wordmark
im = Image.new("RGBA", a.size, ANCHOR); im.putalpha(a); im.save(H / "canva/st-wordmark-anchor.png")
svg = (A / "steersman-vert-canvas.svg").read_text("utf-8")
(A / "steersman-vert-anchor.svg").write_text(re.sub("#f5e1a4", "#051c2c", svg, flags=re.I), "utf-8")

with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", args=["--allow-file-access-from-files"])
    for f in sys.argv[1:] or FMT:
        w, h, name = FMT[f]
        pg = b.new_page(viewport={"width": w, "height": h})
        pg.goto(f"{(H / 'poster.html').as_uri()}?f={f}&c=beacon"); pg.wait_for_selector("body[data-ready]")
        if (bad := pg.evaluate(OVER)): print("  !! text off-canvas:", bad)
        o = H / "out" / f"Steersman-x-HoD-Tap-Takeover-Beacon-{name}.png"
        pg.screenshot(path=o); pg.close()
        px = Image.open(o).convert("RGB").getpixel((w // 2, h - 3 if f != "fb" else 3))
        print(f, o.name, "bg sample #%02X%02X%02X" % px)
    b.close()
