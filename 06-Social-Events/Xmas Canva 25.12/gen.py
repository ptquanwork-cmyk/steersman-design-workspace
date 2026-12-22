# spec.json + uploads.json -> edit-design-v2 JS per page (canva/page-<n>.js)
import json, sys
from pathlib import Path

spec = json.loads(Path("canva/spec.json").read_text("utf-8"))
up = json.loads(Path("canva/uploads.json").read_text())
BG = {"1": "#D89A1E", "2": "#F5E1A4", "3": "#003C71"}
ALIGN = {"start": "start", "end": "end", "center": "center", "left": "left", "right": "right"}
DY = float(sys.argv[1]) if len(sys.argv) > 1 else 0  # Canva sets text lower than Chrome; nudge up

def js(p, first):
    o = ["const ops = [];", "const pg = describe_page();", "const P = pg ? pg.page_id : null;", "if (P) {"]
    o.append("const BRICO = search_fonts('Bricolage Grotesque')?.fontRef; const SCRIPT = search_fonts('Yellowtail')?.fontRef;")
    if first:
        o += ["for (const e of pg.elements) ops.push(remove({ locator_id: P + '-' + e.id }));"]
    o.append(f"ops.push(set_background({{ page_id: P, color: '{BG[p]}' }}));")
    for e in spec[p]:
        if e["kind"] == "image":
            x, y, w, h = e["box"]
            o.append(f"ops.push(add_image({{ page_id: P, media_id: '{up[e['file']]}', left: {x}, top: {y}, width: {w}, height: {h}, alt_text: '{e['id']}' }}));")
        elif e["kind"] == "shape":
            x, y, w, h = e["box"]
            o.append(f"ops.push(add_shape({{ page_id: P, path: '{e['path']}', view_box_width: {e['vb'][0]}, view_box_height: {e['vb'][1]}, left: {x}, top: {y}, width: {w}, height: {h}, color: '{e['color']}' }}));")
        else:
            font = {"Bronco": "'YAHNRuqGAwI'", "Script": "SCRIPT"}.get(e["font"], "BRICO")
            a = dict(page_id="§P", text=e["text"], left=e["x"], top=round(e["y"] - DY * e["size"], 1), width=e["w"],
                     font_size=e["size"], color=e["color"], text_align=ALIGN[e["align"]], line_height=round(e["lh"], 3))
            if e["weight"] in ("600", "800"): a["font_weight"] = "bold"
            if e["ls"]: a["letter_spacing"] = e["ls"] / 1000
            if e["rot"]: a["rotation"] = e["rot"]
            if e["opacity"] != 1: a["opacity"] = e["opacity"]
            s = json.dumps(a, ensure_ascii=False).replace('"§P"', "P")
            o.append(f"ops.push(add_text({{ ...{s}, font_ref: {font} }}));")
    if first:
        o.append("ops.push(add_page({ width: 1080, height: 1350, background_color: '#F5E1A4' }));")
        o.append("ops.push(add_page({ width: 1080, height: 1350, background_color: '#003C71' }));")
        o.append("ops.push(update_title({ title: 'Steersman – Christmas 25.12 (3 trang)' }));")
    o += ["}", "return ops;"]
    return "\n".join(o)

for p in spec:
    Path(f"canva/page-{p}.js").write_text(js(p, p == "1"), "utf-8")
    print(p, len(spec[p]), "elements")
