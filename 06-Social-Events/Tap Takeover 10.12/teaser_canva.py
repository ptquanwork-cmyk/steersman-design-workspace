"""Teaser -> layered Canva.
  py -3.12 teaser_canva.py                 -> canva/teaser/t-*.png (text as 2x PNG in brand font) + canva/teaser-spec.json
  py -3.12 teaser_canva.py ops <fmt> <page_id>  -> edit-design insert ops, back-to-front (needs canva/uploads.json keys)
Text PNGs are cut to the tight text rect (scales with font size), so one PNG serves both sq and story.
"""
import json, sys
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
from build import FMT

H = Path(__file__).parent; OUT = H / "canva" / "teaser"; OUT.mkdir(parents=True, exist_ok=True)
SPEC = H / "canva" / "teaser-spec.json"
JS = r"""() => {
  const hex = c => '#' + c.match(/\d+/g).slice(0, 3).map(n => (+n).toString(16).padStart(2, '0')).join('').toUpperCase();
  const box = r => [r.left, r.top, r.width, r.height].map(v => Math.round(v * 10) / 10);
  return [...document.querySelectorAll('[data-layer], .txt')].map(e => {
    if (e.classList.contains('txt')) { const g = document.createRange(); g.selectNodeContents(e);
      const r = g.getBoundingClientRect(), p = parseFloat(getComputedStyle(e).fontSize) * .06;
      const s = getComputedStyle(e), fs = parseFloat(s.fontSize);
      return {kind: 'text', id: e.id, box: box(new DOMRect(r.left - p, r.top - p, r.width + 2 * p, r.height + 2 * p)),
              el: box(e.getBoundingClientRect()), tight: box(r), text: e.textContent, size: fs, color: hex(s.color),
              align: {left: 'start', right: 'end', center: 'center'}[s.textAlign] || 'start',
              lh: parseFloat(s.lineHeight) / fs || 1, ls: (parseFloat(s.letterSpacing) || 0) / fs, font: s.fontFamily}; }
    if (e.dataset.shape !== undefined) { const vb = e.viewBox.baseVal, el = e.firstElementChild;
      let d = el.getAttribute('d');
      if (!d) { const w = vb.width, h = vb.height, r = h / 2; d = `M${r} 0H${w - r}A${r} ${r} 0 0 1 ${w - r} ${h}H${r}A${r} ${r} 0 0 1 ${r} 0Z`; }
      return {kind: 'shape', id: e.id, path: d, vb: [vb.width, vb.height], box: box(e.getBoundingClientRect()), color: hex(getComputedStyle(e).fill)}; }
    const src = e.getAttribute('src') || '';
    return {kind: 'image', id: e.id, asset: e.id === 'st' ? 'st' : e.id === 'wear' ? `wear-${document.body.className}` : src.split('/').pop().replace(/\.\w+$/, ''),
            box: box(e.getBoundingClientRect())}; }); }"""
SOLO = "id => { for (const c of document.body.children) c.style.visibility = c.id === id ? 'visible' : 'hidden'; document.body.style.background = 'transparent'; }"

def export():
    spec = {}
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", args=["--allow-file-access-from-files"])
        for f in ("sq", "story"):
            w, h, name = FMT[f]
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
            pg.goto(f"{(H / 'teaser.html').as_uri()}?f={f}"); pg.wait_for_selector("body[data-ready]")
            spec[f] = {"w": w, "h": h, "layers": pg.evaluate(JS)}
            if f == "story":  # larger type -> crisper shared PNGs
                for l in spec[f]["layers"]:
                    if l["kind"] == "text":
                        pg.evaluate(SOLO, l["id"]); x, y, bw, bh = l["box"]
                        pg.screenshot(path=OUT / f"t-{l['id']}.png", clip={"x": x, "y": y, "width": bw, "height": bh}, omit_background=True)
            pg.close()
        b.close()
    for s in spec.values():
        for l in s["layers"]:
            if l["kind"] == "text": l["asset"] = f"t-{l['id']}"
    SPEC.write_text(json.dumps(spec, indent=1), "utf-8")
    for f, s in spec.items(): print(f, [(l["kind"][0], l["id"], l.get("asset")) for l in s["layers"]])

def ops(f, page):
    L = json.loads(SPEC.read_text("utf-8"))[f]["layers"]
    media = {k: v["mediaId"] for k, v in json.loads((H / "canva/uploads.json").read_text()).items() if k != "_"}
    r = lambda v: round(v, 1); out = []
    for l in L:
        x, y, w, h = l["box"]
        if l["kind"] == "shape":
            out.append({"type": "insert_shape", "page_id": page, "left": r(x), "top": r(y), "width": r(w), "height": r(h),
                        "path": l["path"], "view_box_width": l["vb"][0], "view_box_height": l["vb"][1], "color": l["color"]})
        else:
            if l["kind"] == "text":  # keep the PNG's own aspect (rounding to device px), centred on the box
                pw, ph = Image.open(OUT / f"{l['asset']}.png").size; nh = w * ph / pw; y += (h - nh) / 2; h = nh
            out.append({"type": "insert_fill", "page_id": page, "asset_type": "image", "asset_id": media[l["asset"]],
                        "alt_text": l["id"], "left": r(x), "top": r(y), "width": r(w), "height": r(h)})
    print(json.dumps(out))

# Live text (user wants it editable): add_text boxes at the CSS line box, slack on the side away from the alignment.
# Canva's API can't set font family / letter spacing -> set in the editor: BrEB = Bricolage Grotesque ExtraBold,
# BrB = Bricolage Grotesque Bold, ComSB = Commissioner SemiBold; spacing = ls*1000.
def text_ops(f, page, loc=None):
    L = [l for l in json.loads(SPEC.read_text("utf-8"))[f]["layers"] if l["kind"] == "text"]
    out = []
    for l in L:
        x, y, w, h = l["tight"]; ex, ey, ew, eh = l["el"]; sl = w * 0.08 + 24
        x = x - sl if l["align"] == "end" else x - sl / 2 if l["align"] == "center" else x
        if loc is None:
            out.append({"type": "add_text", "page_id": page, "text": l["text"], "left": round(x, 1), "top": round(ey, 1), "width": round(w + sl, 1)})
        else:
            out.append({"type": "format_text", "locator_id": loc[l["id"]], "formatting": {"font_size": round(l["size"]), "color": l["color"],
                        "font_weight": "bold", "text_align": l["align"], "line_height": max(round(l["lh"], 2), 0.5)}})
    print(json.dumps(out)); print({l["id"]: (l["font"], round(l["ls"] * 1000)) for l in L}, file=sys.stderr)

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["ops"]: ops(*a[1:3])
    elif a[:1] == ["text"]: text_ops(a[1], a[2], json.loads(a[3]) if len(a) > 3 else None)
    else: export()
