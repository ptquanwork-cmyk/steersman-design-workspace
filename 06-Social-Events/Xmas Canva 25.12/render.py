"""Preview: py -3.12 render.py [1 2 3] -> work/preview-<p>.png (1080x1350) + work/side-<p>.png (ref | ours)."""
import sys
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

H = Path(__file__).parent; W = H / "work"; W.mkdir(exist_ok=True)
REF = {"1": "8a7d4874-image.jpg", "2": "4a674d9e-image.jpg", "3": "4e728457-image.jpg"}
pages = sys.argv[1:] or ["1", "2", "3"]
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", args=["--allow-file-access-from-files"])
    for pg_ in pages:
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        pg.goto(f"{(H / 'poster.html').as_uri()}?p={pg_}"); pg.wait_for_selector("body[data-ready]")
        pg.screenshot(path=W / f"preview-{pg_}.png"); pg.close()
        ref = Image.open(H / "ref" / REF[pg_]).convert("RGB"); ours = Image.open(W / f"preview-{pg_}.png").convert("RGB")
        ref = ref.resize((round(ref.width * 900 / ref.height), 900)); ours = ours.resize((720, 900))
        side = Image.new("RGB", (ref.width + 740, 900), "white"); side.paste(ref, (0, 0)); side.paste(ours, (ref.width + 20, 0))
        side.save(W / f"side-{pg_}.png")
    b.close()
print("ok", pages)
