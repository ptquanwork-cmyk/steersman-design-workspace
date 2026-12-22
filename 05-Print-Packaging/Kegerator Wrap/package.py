"""After build.py: PDF/ holds only what gets printed (reference files in a sub-folder), and the review site.
Run: py -3.12 package.py      Deploy: cd steersman-kegerator-wrap && vercel deploy --prod --yes"""
import shutil
import fitz
from PIL import Image, ImageFont, ImageDraw
from build import HERE, OUT, ASSETS, KIT, BRONCO, COMM, W, D, H, TOWER, ANCHOR, BEACON, STRIP

HOST = "https://steersman-kegerator-wrap.vercel.app"   # production alias, used for the link-preview image
# print as one strip (team, 2026-11-25; worktop not wrapped)
PRINTS = [("DAI-4-MAT", "Dải 4 mặt", "hông trái + trước + hông phải + sau, liền một dải")]
SPEC = "Steersman-Kegerator-Wrap-SPEC-so-do-A3.pdf"
THREE_D = "Steersman-Kegerator-Wrap-3D.html"
mb = lambda p: f"{p.stat().st_size / 1e6:.1f}".replace(".", ",") + " MB"
cm2 = lambda r: (round(r.width / 72 * 2.54, 2), round(r.height / 72 * 2.54, 2))
size = lambda key: f"{2 * (W + D)} × {H} cm"

# ---- PDF/: print files only. The spec (red marks, guide lines) and the 3D go to a "do not print" sub-folder -------
pdf_dir = HERE / "PDF"
ref_dir = pdf_dir / "Tham-khao-KHONG-IN"
shutil.rmtree(pdf_dir, ignore_errors=True)        # names carry the size: no stale files from older layouts
ref_dir.mkdir(parents=True)
prints = {k: STRIP.name for k, _, _ in PRINTS}
for k, f in prints.items():
    shutil.copy2(OUT / f, pdf_dir / f)
    assert cm2(fitz.open(pdf_dir / f)[0].rect) == (2 * (W + D), H), f
for f in (SPEC, THREE_D):
    shutil.copy2(OUT / f, ref_dir / f)

# ---- review site ------------------------------------------------------------------------------------------
site = HERE / "steersman-kegerator-wrap"
shutil.rmtree(site / "pdf", ignore_errors=True)
shutil.rmtree(site / "img", ignore_errors=True)
for sub in ("pdf", "img", "fonts"):
    (site / sub).mkdir(parents=True, exist_ok=True)
for f in prints.values():
    shutil.copy2(pdf_dir / f, site / "pdf" / f)
shutil.copy2(ref_dir / SPEC, site / "pdf" / SPEC)
shutil.copy2(OUT / THREE_D, site / "3d.html")
shutil.copy2(BRONCO, site / "fonts/Bronco.ttf")
shutil.copy2(COMM, site / "fonts/Commissioner-SemiBold.ttf")
shutil.copy2(KIT / "Logos/Logomark/SVG/4.Logomark_Beacon.svg", site / "img/logo.svg")
for k, f in prints.items():
    fitz.open(pdf_dir / f)[0].get_pixmap(dpi=20).pil_save(site / f"img/{k}.png")
for i in (1, 2):
    Image.open(OUT / f"preview-spec-{i}.png").convert("RGB").save(site / f"img/spec-{i}.jpg", quality=84)

# link-preview card 1200x630: title over the print strip
og = Image.new("RGB", (1200, 630), ANCHOR)
band = Image.open(site / "img/DAI-4-MAT.png").convert("RGB")
band = band.resize((1140, round(1140 * band.height / band.width)), Image.LANCZOS)
og.paste(band, (30, 630 - band.height - 30))
d = ImageDraw.Draw(og)
d.text((600, 70), "KEGERATOR WRAP", font=ImageFont.truetype(str(BRONCO), 84), fill=BEACON, anchor="mm")
d.text((600, 125), "STEERSMAN BREWERY  /  REVIEW", font=ImageFont.truetype(str(BRONCO), 30), fill="#F5E1A4", anchor="mm")
og.save(site / "img/og.jpg", quality=85)

cards = "".join(f"""
    <figure class="card">
      <a href="img/{k}.png" target="_blank" rel="noopener"><img src="img/{k}.png" alt="{name}, {size(k)}" loading="lazy"></a>
      <figcaption><b>{name}</b><span>{size(k)}</span></figcaption>
      <p class="what">{what}</p>
      <a class="btn" href="pdf/{prints[k]}" target="_blank" rel="noopener">File in PDF · {mb(pdf_dir / prints[k])}</a>
    </figure>""" for k, name, what in PRINTS)
specs = "".join(f'<a href="img/spec-{i}.jpg" target="_blank" rel="noopener"><img src="img/spec-{i}.jpg" alt="Bảng thông số trang {i}" loading="lazy"></a>' for i in (1, 2))
desc = f"Bản review wrap tủ bia Steersman {W} × {D} × {H} cm: xem 3D mở cửa và file in dạng dải 4 mặt."
(site / "index.html").write_text(f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Steersman Kegerator Wrap</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="Steersman · Kegerator Wrap (review)">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{HOST}/img/og.jpg">
<meta property="og:url" content="{HOST}/">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="img/logo.svg">
<style>
  @font-face {{ font-family: Bronco; src: url(fonts/Bronco.ttf); font-display: swap; }}
  @font-face {{ font-family: Comm; src: url(fonts/Commissioner-SemiBold.ttf); font-display: swap; }}
  :root {{ --anchor:#051C2C; --deep:#0A2A45; --beacon:#FED141; --canvas:#F5E1A4; }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: var(--anchor); color: var(--canvas); font: 16px/1.5 Comm, system-ui, sans-serif; }}
  header {{ text-align: center; padding: 32px 16px 12px; }}
  header img {{ width: 104px; height: 104px; }}
  h1 {{ font: 400 clamp(46px, 9vw, 92px)/.9 Bronco, sans-serif; color: var(--beacon); margin: 14px 0 6px; letter-spacing: .02em; }}
  .sub {{ margin: 0; opacity: .85; }}
  main {{ max-width: 1180px; margin: 0 auto; padding: 0 16px 56px; }}
  h2 {{ font-size: 14px; letter-spacing: .14em; text-transform: uppercase; color: var(--beacon); margin: 40px 0 12px; }}
  .viewer {{ height: min(72vh, 680px); border-radius: 14px; overflow: hidden; border: 1px solid #FED14140; background: #0c151d; }}
  .viewer iframe {{ width: 100%; height: 100%; border: 0; display: block; }}
  .hint {{ font-size: 14px; opacity: .8; margin: 10px 0 0; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 16px; }}
  .card {{ margin: 0; background: var(--deep); border-radius: 12px; padding: 12px; display: flex; flex-direction: column; gap: 10px; }}
  .card img {{ background: #fff; }}
  .what {{ margin: 0; font-size: 14px; opacity: .8; }}
  .card img, .spec img {{ width: 100%; display: block; border-radius: 6px; }}
  figcaption {{ display: flex; justify-content: space-between; gap: 8px; }}
  figcaption span {{ opacity: .75; }}
  .btn {{ display: inline-block; text-align: center; padding: 11px 16px; border-radius: 999px; background: var(--beacon); color: var(--anchor);
          text-decoration: none; font-weight: 600; margin-top: auto; }}
  .btn.ghost {{ background: none; color: var(--beacon); border: 1px solid var(--beacon); }}
  .row {{ display: flex; flex-wrap: wrap; gap: 10px; margin-top: 14px; }}
  .spec {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 16px; }}
  .spec img {{ background: #fff; }}
  ul {{ padding-left: 20px; margin: 0; }} li {{ margin: 6px 0; }}
  footer {{ text-align: center; font-size: 13px; opacity: .6; padding: 0 16px 32px; }}
  @media (max-width: 640px) {{ .viewer {{ height: 62vh; }} }}
</style>
</head>
<body>
<header>
  <img src="img/logo.svg" alt="Steersman Brewery">
  <h1>KEGERATOR WRAP</h1>
  <p class="sub">Bản review thiết kế · tủ {W} × {D} × {H} cm · tháp vòi {TOWER} cm</p>
</header>
<main>
  <h2>Xem 3D</h2>
  <div class="viewer"><iframe src="3d.html" title="Kegerator wrap 3D" loading="lazy"></iframe></div>
  <p class="hint">Kéo để xoay, bấm “Mở cửa” để xem cánh cửa mở ra mở vào. Muốn zoom thì <a href="3d.html" target="_blank" rel="noopener" style="color:var(--beacon)">mở toàn màn hình</a>.</p>

  <h2>File in dạng dải 4 mặt · đúng kích thước, không bleed, nóc không dán</h2>
  <div class="grid">{cards}
  </div>

  <h2>Số đo &amp; vùng khoét (tham khảo, không in)</h2>
  <div class="spec">{specs}</div>
  <div class="row">
    <a class="btn ghost" href="pdf/{SPEC}" target="_blank" rel="noopener">Bảng thông số A3 · {mb(ref_dir / SPEC)}</a>
  </div>

  <h2>Lưu ý khi dán</h2>
  <ul>
    <li>Không dán đè lưới gió máy nén và màn hình nhiệt độ: khoét theo viền thật.</li>
    <li>Mặt trước dán nguyên tấm rồi rọc theo khe cửa, để cửa vẫn mở bình thường.</li>
    <li>Dải vàng 6 cm trên cùng dán vòng quanh mép mặt bàn inox. Phần 2,5 cm dưới cùng là khe bánh xe nên cắt bỏ.</li>
    <li>Vị trí khoét lấy từ ảnh: thợ đo và rọc theo máy thật.</li>
  </ul>
</main>
<footer>Steersman Brewery · Steer your own way</footer>
</body>
</html>
""", encoding="utf-8")
print("PDF/:", *sorted(p.name for p in pdf_dir.iterdir()), sep="\n  ")
print("site:", site.name, f"{sum(p.stat().st_size for p in site.rglob('*') if p.is_file()) / 1e6:.0f} MB")
