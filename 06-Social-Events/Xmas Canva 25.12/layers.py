"""poster.html -> canva/spec.json + canva/L/<page>-<id>.png (2x, trimmed). Back-to-front per page:
image layers (box = trimmed px box on the 1080x1350 page), the panel shape, live texts (unrotated box + rotation).
Run: py -3.12 layers.py"""
import json
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

H = Path(__file__).parent; OUT = H / "canva" / "L"; OUT.mkdir(parents=True, exist_ok=True)
JS = r"""() => {
  const hex = c => '#' + c.match(/[\d.]+/g).slice(0, 3).map(n => (+n | 0).toString(16).padStart(2, '0')).join('').toUpperCase();
  const r1 = v => Math.round(v * 10) / 10;
  return [...document.querySelectorAll('main.on [data-layer], main.on .txt')].map(e => {
    const b = e.getBoundingClientRect(), s = getComputedStyle(e);
    if (e.classList.contains('txt')) { const fs = parseFloat(s.fontSize);
      return {kind: 'text', id: e.id, text: e.textContent, x: r1(parseFloat(s.left)), y: r1(parseFloat(s.top)), w: r1(e.offsetWidth), h: r1(e.offsetHeight),
              size: Math.round(fs), color: hex(s.color), opacity: +s.opacity, align: {left: 'start', right: 'end', center: 'center'}[s.textAlign] || 'start',
              lh: r1(parseFloat(s.lineHeight) / fs * 100) / 100 || 1.2, rot: +(e.dataset.rot || 0), font: s.fontFamily, weight: s.fontWeight, ls: r1((parseFloat(s.letterSpacing) || 0) / fs * 1000)}; }
    if (e.dataset.shape !== undefined) { const p = e.querySelector('path');
      return {kind: 'shape', id: e.id, path: p.getAttribute('d'), vb: [e.viewBox.baseVal.width, e.viewBox.baseVal.height], box: [b.left, b.top, b.width, b.height], color: hex(getComputedStyle(p).fill)}; }
    const pad = +(e.dataset.pad || 0);
    return {kind: 'image', id: e.id, clip: [b.left - pad, b.top - pad, b.width + 2 * pad, b.height + 2 * pad]}; }); }"""

spec = {}
with sync_playwright() as p:
    br = p.chromium.launch(channel="chrome", args=["--allow-file-access-from-files"])
    for pg_ in "123":
        pg = br.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
        pg.goto(f"{(H / 'poster.html').as_uri()}?p={pg_}"); pg.wait_for_selector("body[data-ready]")
        L = pg.evaluate(JS)
        pg.evaluate("document.body.classList.add('solo')")
        for l in L:
            if l["kind"] != "image": continue
            pg.evaluate("id => { document.querySelectorAll('.solo-on').forEach(e => e.classList.remove('solo-on')); document.getElementById(id).classList.add('solo-on'); }", l["id"])
            x, y, w, h = l.pop("clip")
            x0, y0 = max(0, x), max(0, y); x1, y1 = min(1080, x + w), min(1350, y + h)  # Canva layers are cut at the page edge anyway
            f = OUT / f"{pg_}-{l['id']}.png"
            pg.screenshot(path=f, clip={"x": x0, "y": y0, "width": x1 - x0, "height": y1 - y0}, omit_background=True)
            im = Image.open(f); bb = im.getbbox(); im.crop(bb).save(f)
            l["box"] = [round(x0 + bb[0] / 2, 1), round(y0 + bb[1] / 2, 1), round((bb[2] - bb[0]) / 2, 1), round((bb[3] - bb[1]) / 2, 1)]
            l["file"] = f.name
        spec[pg_] = L; pg.close()
    br.close()
(H / "canva" / "spec.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1), "utf-8")
for k, L in spec.items(): print(k, len([l for l in L if l["kind"] == "image"]), "images,", len([l for l in L if l["kind"] == "text"]), "texts,", [l["id"] for l in L if l["kind"] == "shape"])
