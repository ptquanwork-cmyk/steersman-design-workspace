"""Render poster.html -> out/Steersman-x-HoD-Tap-Takeover-<fmt>.png (flat, brand fonts) and check bg = exact Horizon.
Run: py -3.12 build.py [fmt ...]
"""
import sys
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

H = Path(__file__).parent
FMT = {"sq": (1080, 1080, "1x1"), "story": (1080, 1920, "9x16-story"), "ev": (1920, 1005, "FB-event-cover"), "fb": (1640, 624, "FB-page-cover")}
OVER = """() => { const t = [...document.querySelectorAll('.txt')].map(e => { const r = e.getBoundingClientRect(); return [e.id, r.left, r.right, r.top, r.bottom]; });
  return t.filter(([id, l, r]) => l < 0 || r > innerWidth).map(x => x[0]); }"""

# teaser = Design 1 (Steersman only, no HoD in art or file name): py -3.12 build.py teaser
PAGES = {"poster": ("poster.html", "Steersman-x-HoD-Tap-Takeover", list(FMT)),
         "teaser": ("teaser.html", "Steersman-Tap-Takeover-Teaser", ["sq", "story"]),
         "teaser-beacon": ("teaser.html", "Steersman-Tap-Takeover-Teaser-Beacon", ["sq", "story"], "&c=beacon")}

def render(fmts, page="poster"):
    html, prefix, _, *q = PAGES[page]
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", args=["--allow-file-access-from-files"])
        for f in fmts:
            w, h, name = FMT[f]
            pg = b.new_page(viewport={"width": w, "height": h})
            pg.goto(f"{(H / html).as_uri()}?f={f}{''.join(q)}"); pg.wait_for_selector("body[data-ready]")
            if (bad := pg.evaluate(OVER)): print("  !! text off-canvas:", bad)
            o = H / "out" / f"{prefix}-{name}.png"
            pg.screenshot(path=o); pg.close()
            px = Image.open(o).convert("RGB").getpixel((w // 2, h - 3 if f != "fb" else 3))
            print(f, o.name, "bg sample", "#%02X%02X%02X" % px)
        b.close()

if __name__ == "__main__":
    a = sys.argv[1:]
    page = a.pop(0) if a and a[0] in PAGES else "poster"
    render(a or PAGES[page][2], page)
