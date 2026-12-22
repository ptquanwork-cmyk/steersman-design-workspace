"""Print Canva edit-design operations for one page from canva/spec.json + canva/uploads.json.
  py -3.12 canva_ops.py <fmt> <page_id>            -> inserts (images, shapes, live text) back-to-front
  py -3.12 canva_ops.py <fmt> fmt '<json {text: locator}>' -> format_text ops for the added text boxes
Text boxes get slack on the side away from their alignment, because Canva's API can't set the font
(Canva default font replaces Bricolage until the user switches it)."""
import json, sys
from pathlib import Path
H = Path(__file__).parent
spec = json.loads((H / "canva/spec.json").read_text("utf-8"))
media = {k: v["mediaId"] for k, v in json.loads((H / "canva/uploads.json").read_text()).items() if k != "_"}
f, page = sys.argv[1], sys.argv[2]
L = spec[f]["layers"]
r = lambda v: round(v, 1)
ops = []
if page != "fmt":
    for l in L:
        x, y, w, h = l["box"]
        if l["kind"] == "image":
            ops.append({"type": "insert_fill", "page_id": page, "asset_type": "image", "asset_id": media[l["asset"]],
                        "alt_text": l["id"], "left": r(x), "top": r(y), "width": r(w), "height": r(h)})
        elif l["kind"] == "shape":
            ops.append({"type": "insert_shape", "page_id": page, "left": r(x), "top": r(y), "width": r(w), "height": r(h),
                        "path": l["path"], "view_box_width": l["vb"][0], "view_box_height": l["vb"][1], "color": l["color"]})
        else:
            slack = w * 0.3 + 20
            x = x - slack if l["align"] == "end" else x - slack / 2 if l["align"] == "center" else x
            ops.append({"type": "add_text", "page_id": page, "text": l["text"], "left": r(x), "top": r(y), "width": r(w + slack)})
else:
    loc = json.loads(sys.argv[3])
    for l in L:
        if l["kind"] == "text":
            ops.append({"type": "format_text", "locator_id": loc[l["id"]], "formatting": {
                "font_size": l["size"], "color": l["color"], "font_weight": "bold", "text_align": l["align"], "line_height": max(l["lh"], 0.9)}})
sys.stdout.reconfigure(encoding="utf-8"); print(json.dumps(ops, ensure_ascii=False))
