# ponytail: throwaway - Canva edit-design ops for one Design 2 page from canva/spec.json, with the fixes learned on page 1
# (own wordmark upload, centered boxes clamped on-page, big headline lifted for Canva's default font).
# py -3.12 work/canva-d2/gen.py <fmt> <page_id>       -> inserts + add_text (back-to-front)
# py -3.12 work/canva-d2/gen.py <fmt> fmt '<json {text: locator}>' -> format_text ops
import json, sys
from pathlib import Path
H = Path(__file__).resolve().parents[2]
spec = json.loads((H / "canva/spec.json").read_text("utf-8"))
MEDIA = {"wear-sq": "MAHcloWiWPw", "wear-story": "MAHclrqtGF4", "wear-ev": "MAHclpihGMw", "wear-fb": "MAHclsVPX2M",
         "ink-tap-tower": "MAHclt4Di3k", "ink-pint": "MAHclovtR2E", "ink-keg": "MAHcltSvTBI", "hod-logo": "MAHclnM5rNs",
         "st": "MAHcl4tEgpM"}  # st = canva/st-wordmark.png (true 1200x308); uploads.json 'st' belongs to the teaser session
ALT = {"wear": "worn edge texture", "tower": "tap tower ink drawing", "pint": "pint ink drawing", "keg": "keg ink drawing",
       "st": "Steersman Brewery logo", "hod": "Heart of Darkness Brewery logo"}
f, page = sys.argv[1], sys.argv[2]
W = spec[f]["w"]; L = spec[f]["layers"]
r = lambda v: round(v, 1)
ops = []
for l in L:
    x, y, w, h = l["box"]
    if page == "fmt":
        if l["kind"] == "text":
            ops.append({"type": "format_text", "locator_id": json.loads(sys.argv[3])[l["text"]], "formatting": {
                "font_size": l["size"], "color": "#F5E1A4", "font_weight": "bold", "text_align": l["align"], "line_height": max(l["lh"], 0.9)}})
        continue
    if l["kind"] == "image":
        ops.append({"type": "insert_fill", "page_id": page, "asset_type": "image", "asset_id": MEDIA[l["asset"]],
                    "alt_text": ALT[l["id"]], "left": r(x), "top": r(y), "width": r(w), "height": r(h)})
    elif l["kind"] == "shape":
        ops.append({"type": "insert_shape", "page_id": page, "left": r(x), "top": r(y), "width": r(w), "height": r(h),
                    "path": l["path"], "view_box_width": l["vb"][0], "view_box_height": l["vb"][1], "color": l["color"]})
    else:
        slack = w * 0.3 + 20  # Canva default font != Bricolage: room on the side away from the alignment
        if l["align"] == "end": x -= slack
        elif l["align"] == "center": x -= slack / 2
        w += slack
        if x < 0 or x + w > W:  # keep boxes on the page (centered ones stay centered)
            c = x + w / 2; half = min(c, W - c); x, w = c - half, 2 * half
        if l["size"] >= 100: y -= 0.19 * l["size"]  # page-1 check: Canva sets big lh<1 headlines ~0.19em lower
        ops.append({"type": "add_text", "page_id": page, "text": l["text"], "left": r(x), "top": r(y), "width": r(w)})
sys.stdout.reconfigure(encoding="utf-8"); print(json.dumps(ops, ensure_ascii=False, separators=(",", ":")))
