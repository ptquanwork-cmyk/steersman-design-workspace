"""poster.html -> canva/spec.json: per format, back-to-front list of
image layers (asset key + px box), shapes (svg path for Canva insert_shape) and live text (for Canva add_text).
Also renders the Steersman SVG wordmark to canva/st.png (Canva wants raster uploads).
Run: py -3.12 layers.py
"""
import json, re
from pathlib import Path
from playwright.sync_api import sync_playwright
from build import FMT

H = Path(__file__).parent; OUT = H / "canva"; OUT.mkdir(exist_ok=True)
JS = r"""() => {
  const hex = c => '#' + c.match(/\d+/g).slice(0, 3).map(n => (+n).toString(16).padStart(2, '0')).join('').toUpperCase();
  const box = e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height].map(v => Math.round(v * 10) / 10); };
  const out = [];
  document.querySelectorAll('[data-layer], .txt').forEach(e => {
    if (e.classList.contains('txt')) { const s = getComputedStyle(e);
      out.push({kind: 'text', id: e.id, text: e.textContent, box: box(e), size: Math.round(parseFloat(s.fontSize)), color: hex(s.color),
                align: {left: 'start', right: 'end', center: 'center'}[s.textAlign] || 'start', lh: Math.round(parseFloat(s.lineHeight) / parseFloat(s.fontSize) * 100) / 100 || 1}); }
    else if (e.dataset.shape !== undefined) { const vb = e.viewBox.baseVal, el = e.firstElementChild, s = getComputedStyle(e);
      let d = el.getAttribute('d');
      if (!d) { const w = vb.width, h = vb.height, r = h / 2; d = `M${r} 0H${w - r}A${r} ${r} 0 0 1 ${w - r} ${h}H${r}A${r} ${r} 0 0 1 ${r} 0Z`; }
      out.push({kind: 'shape', id: e.id, path: d, vb: [vb.width, vb.height], box: box(e), color: hex(s.fill)}); }
    else out.push({kind: 'image', id: e.id, src: e.getAttribute('src'), box: box(e)});
  });
  return out; }"""

spec = {}
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", args=["--allow-file-access-from-files"])
    for f, (w, h, name) in FMT.items():
        pg = b.new_page(viewport={"width": w, "height": h})
        pg.goto(f"{(H / 'poster.html').as_uri()}?f={f}"); pg.wait_for_selector("body[data-ready]")
        spec[f] = {"w": w, "h": h, "name": name, "layers": pg.evaluate(JS)}; pg.close()
    pg = b.new_page(viewport={"width": 1400, "height": 400})  # wordmark raster, 1200 px wide
    pg.set_content(f'<body style="margin:0;background:transparent"><img id=i src="{(H / "assets/steersman-vert-canvas.svg").as_uri()}" style="width:1200px;display:block">')
    pg.wait_for_timeout(300); pg.locator("#i").screenshot(path=OUT / "st.png", omit_background=True)
    b.close()
for f, s in spec.items():
    for l in s["layers"]:
        if l["kind"] == "image":  # asset key = file name without per-format suffix noise
            l["asset"] = "st" if l["id"] == "st" else Path(l["src"]).stem
(OUT / "spec.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1), "utf-8")
for f, s in spec.items(): print(f, [(l["kind"][0], l["id"]) for l in s["layers"]])
