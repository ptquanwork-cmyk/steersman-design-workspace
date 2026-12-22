"""Render layout.html -> output/ PNGs: post/story x chicken/blank x with placeholder copy / no text.
Run: py -3.12 cutout_v2.py && py -3.12 render_v2.py
"""
from pathlib import Path

from playwright.sync_api import sync_playwright

H = Path(__file__).parent
O = H / "output"; O.mkdir(exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", args=["--allow-file-access-from-files"])
    for f, h in (("post", 1350), ("story", 1920)):
        pg = b.new_page(viewport={"width": 1080, "height": h})
        for ch in (1, 0):
            for tx in (1, 0):
                pg.goto(f"{(H / 'layout.html').as_uri()}?f={f}&chicken={ch}&text={tx}")
                pg.wait_for_selector("body[data-ready]"); pg.wait_for_timeout(300)
                name = f"{f}-{'chicken' if ch else 'no-chicken'}{'' if tx else '-notext'}.png"
                pg.screenshot(path=O / name); print(name)
    b.close()
