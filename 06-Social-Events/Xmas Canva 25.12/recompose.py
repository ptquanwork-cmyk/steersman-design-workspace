"""Check: rebuild each page from canva/spec.json image layers only (no text) -> work/recomposed.png"""
import json
from pathlib import Path
from PIL import Image, ImageDraw
H = Path(__file__).parent; spec = json.loads((H / "canva/spec.json").read_text("utf-8"))
BG = {"1": "#003C71", "2": "#F5E1A4", "3": "#003C71"}
out = Image.new("RGB", (1650, 675), "white")
for i, (pg, L) in enumerate(spec.items()):
    im = Image.new("RGBA", (1080, 1350), BG[pg])
    for l in L:
        if l["kind"] == "image":
            x, y, w, h = l["box"]; t = Image.open(H / "canva/L" / l["file"]).convert("RGBA").resize((round(w), round(h)), Image.LANCZOS)
            im.alpha_composite(t, (round(x), round(y)))
        elif l["kind"] == "shape":
            ImageDraw.Draw(im).polygon([(0, 0), (262, 0), (1080, 830), (1080, 1350), (0, 1350)], fill=l["color"])  # ponytail: only the page-2 panel
        else:
            ImageDraw.Draw(im).rectangle([l["x"], l["y"], l["x"] + l["w"], l["y"] + l["h"]], outline="#FF00FF", width=2)
    out.paste(im.convert("RGB").resize((540, 675)), (i * 555, 0))
out.save(H / "work/recomposed.png")
