# File de xuat 4 trang A3 ngang + chot TrimBox/BleedBox cho PDF in.
import glob, subprocess, fitz
from pathlib import Path

R = Path(__file__).resolve().parent.parent
CH = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
A, B, H, C = '#051C2C', '#FED141', '#003C71', '#F5E1A4'
WARN = '#C8321E'
k = .1  # ti le so do: 1 mm that = .1 mm tren giay


def dot(n, x, y, r=4.6):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{B}" stroke="{A}" stroke-width=".5"/>'
            f'<text x="{x}" y="{y + 1.7}" font-size="5" font-weight="800" text-anchor="middle" fill="{A}">{n}</text>')


def diagram():
    s = []
    sw, sh, fw = 580 * k, 1840 * k, 560 * k
    gap = 13
    xl, xf, xr = 4, 4 + sw + gap, 4 + sw + gap + fw + gap
    top = 12

    def r(x, y, w, h, fill, stroke=A, extra=''):
        s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width=".4" {extra}/>')

    def lab(t, x, y, a='middle', size=3.6, col=A, w=600):
        s.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" text-anchor="{a}" fill="{col}">{t}</text>')

    lab('HÔNG TRÁI', xl + sw / 2, top - 4)
    lab('MẶT TRƯỚC', xf + fw / 2, top - 4)
    lab('HÔNG PHẢI', xr + sw / 2, top - 4)
    r(xl, top, sw, sh, '#F4F1E8')
    r(xr, top, sw, sh, '#F4F1E8')
    z = lambda mm: top + mm * k
    r(xf, z(0), fw, 300 * k, C)                        # hop den
    r(xf, z(300), fw, 1340 * k, '#E7E7E4')             # cua
    gx, gw = xf + 50 * k, 460 * k
    r(gx, z(350), gw, 1225 * k, '#FFFFFF')             # kinh
    r(gx, z(1425), gw, 150 * k, C)                     # bang kinh
    for mm in (640, 900, 1160):
        r(gx, z(mm), gw, 35 * k, '#D9E3EC')            # nep ke
    r(xf, z(1640), fw, 200 * k, '#F6D9D3', WARN)       # chan tu
    for i in range(4):
        s.append(f'<line x1="{xf + 3}" x2="{xf + fw - 3}" y1="{z(1700 + i * 32)}" y2="{z(1700 + i * 32)}" stroke="{WARN}" stroke-width=".5"/>')
    r(xf + 130 * k, z(1648), 300 * k, 40 * k, C)       # bang che ten
    s.append(f'<rect x="{xf + 1.2}" y="{z(910)}" width="2.6" height="26" fill="{A}"/>')  # tay nam
    lab('tay nắm', xf - 2, z(1040), 'end', 2.8, A, 400)
    lab('Lam gió: không dán', xf + fw / 2, z(1840) + 5, 'middle', 3.2, WARN, 600)
    lab('Giữ trong để thấy sản phẩm', xf + fw / 2, z(500), 'middle', 2.9, '#5A6670', 400)
    s += [dot(1, xf + fw / 2, z(150)), dot(2, xl + sw / 2, z(800)), dot(3, xr + sw / 2, z(800)),
          dot(4, xf + fw - 2.5, z(1000), 4), dot(5, xf + fw / 2, z(1500)), dot(6, xf + fw / 2 - 26, z(1668), 3.4),
          dot(7, xf + fw / 2, z(917), 3.6)]
    return f'<svg viewBox="0 0 {xr + sw + 6} {top + sh + 9}" style="width:100%;font-family:CM">{"".join(s)}</svg>'


ROWS = [
    ('1', 'Hộp đèn', '600 × 300', 'Film đèn in thay tấm Darling hiện có', 'Nên làm'),
    ('2', 'Hông trái', '580 × 1840', 'Decal PVC, cán màng mờ', 'Nên làm'),
    ('3', 'Hông phải', '580 × 1840', 'Decal PVC, cán màng mờ', 'Nên làm'),
    ('4', 'Khung cửa', '560 × 50, 560 × 65, 2 thanh 50 × 1300', 'Decal PVC, xén tại chỗ quanh tay nắm và bản lề', 'Nên làm'),
    ('5', 'Kính phía dưới', '460 × 150', 'Decal cắt theo đường sóng, dán mặt ngoài', 'Tùy chọn'),
    ('6', 'Bảng che tên Darling', '300 × 40', 'Decal PVC, dán trên lam gió', 'Tùy chọn'),
    ('7', 'Nẹp kệ', '440 × 35, 4 thanh', 'Decal bồi nhựa, gài vào vỉ kệ', 'Tùy chọn'),
]


def flats(v, folder):
    p = lambda key: Path(glob.glob(str(R / folder / f'{v}-{key}*.png'))[0]).as_uri()
    return f'''<div class=flats>
      <div class=fcol><img src="{p('02')}"><b>2. Hông trái</b></div>
      <div class=fcol><img src="{p('03')}"><b>3. Hông phải</b></div>
      <div class=fstack>
        <div><img src="{p('01')}"><b>1. Hộp đèn</b></div>
        <div class="glass {v}"><img src="{p('05')}"></div><b>5. Kính phía dưới</b>
        <div><img src="{p('04a')}"><img src="{p('04b')}" style="margin-top:1.2mm"><b>4. Khung cửa</b></div>
        <div><img src="{p('07-Nep-ke-beer')}"><img src="{p('06')}" style="width:68%;margin-top:1.2mm"><b>7. Nẹp kệ, 6. Bảng che tên</b></div>
      </div></div>'''


def mock(v, w):
    return (R / 'Mockups' / f'{v}-mock-{w}.png').as_uri()


def concept(v, folder, title, line, n):
    return f'''<section><header><span>Steersman Brewery</span><span>Đề xuất decal tủ mát</span><span>{n} / 4</span></header>
    <h1>{title}</h1><p class=lede>{line}</p>
    <div class=cgrid><div class=mocks><img src="{mock(v, 'L')}"><img src="{mock(v, 'R')}"></div>{flats(v, folder)}</div></section>'''


rows = ''.join(f'<tr><td class=n>{a}</td><td><b>{b}</b></td><td>{c}</td><td>{d}</td><td>{e}</td></tr>' for a, b, c, d, e in ROWS)
html = f'''<!doctype html><meta charset=utf-8><style>
@font-face{{font-family:BG;src:url({(R / 'assets/fonts/BricolageGrotesque-ExtraBold.ttf').as_uri()});font-weight:800}}
@font-face{{font-family:CM;src:url({(R / 'assets/fonts/Commissioner-Regular.ttf').as_uri()});font-weight:400}}
@font-face{{font-family:CM;src:url({(R / 'assets/fonts/Commissioner-SemiBold.ttf').as_uri()});font-weight:600}}
@font-face{{font-family:CM;src:url({(R / 'assets/fonts/Commissioner-Bold.ttf').as_uri()});font-weight:700}}
@page{{size:420mm 297mm;margin:0}}*{{box-sizing:border-box}}html,body{{margin:0}}
body{{font:400 4mm/1.45 CM;color:{A};-webkit-print-color-adjust:exact;print-color-adjust:exact}}
section{{width:420mm;height:297mm;padding:12mm 16mm 12mm;overflow:hidden;break-after:page;background:#FFFDF6;position:relative}}
header{{display:flex;justify-content:space-between;font:600 3.2mm CM;border-bottom:.3mm solid {A};padding-bottom:2.5mm;margin-bottom:6mm}}
h1{{font:800 13mm/1.05 BG;margin:0 0 2mm}}.lede{{margin:0 0 6mm;max-width:300mm;font-size:4.6mm}}
.two{{display:grid;grid-template-columns:1fr 1fr;gap:10mm}}
.two figure{{margin:0}}.two .pair{{display:grid;grid-template-columns:1fr 1fr;gap:2mm}}.two img{{width:100%;height:178mm;object-fit:cover;display:block}}
.two h2{{font:800 7.5mm/1.1 BG;margin:4mm 0 1mm}}.two p{{margin:0}}
.rec{{position:absolute;left:16mm;right:16mm;bottom:11mm;background:{B};padding:3mm 5mm;font-weight:600}}
.map{{display:grid;grid-template-columns:186mm 1fr;gap:8mm;height:226mm}}
table{{border-collapse:collapse;width:100%;font-size:3.3mm}}th{{text-align:left;font:700 3.2mm CM;border-bottom:.4mm solid {A};padding:1.5mm 2mm}}
td{{padding:1.6mm 1.5mm;border-bottom:.15mm solid #C9CDD0;vertical-align:top}}td.n{{font:800 4.6mm BG}}
.notes{{margin-top:6mm;display:grid;grid-template-columns:1fr 1fr;gap:8mm;font-size:3.6mm}}.notes h3{{font:800 5mm BG;margin:0 0 1.5mm}}.notes ul{{margin:0;padding-left:4.5mm}}.notes li{{margin-bottom:1.2mm}}
.cgrid{{display:grid;grid-template-columns:186mm 1fr;gap:8mm;height:216mm}}
.mocks{{display:grid;grid-template-columns:1fr 1fr;gap:2mm;height:100%}}.mocks img{{width:100%;height:100%;object-fit:cover;display:block}}
.flats{{display:grid;grid-template-columns:62mm 62mm 1fr;gap:4mm;height:100%;font-size:3mm}}
.fcol img{{height:196mm;width:100%;object-fit:contain;display:block}}.flats b{{display:block;margin:1mm 0 2.5mm;font-weight:600}}
.fstack img{{width:100%;display:block}}.glass.A,.glass.B{{background:#DDE3E6}}
</style>
<section><header><span>Steersman Brewery</span><span>Đề xuất decal tủ mát</span><span>1 / 4</span></header>
<h1>Hai phương án decal cho tủ mát ở sảnh</h1>
<p class=lede>Cùng một tủ, cùng các mặt dán. Bản A để logo dẫn dắt, bản B để dàn nhân vật dẫn dắt.</p>
<div class=two>
<figure><div class=pair><img src="{mock('A', 'L')}"><img src="{mock('A', 'R')}"></div><h2>A. The Helm</h2><p>Thân vàng Beacon, hộp đèn navy. Bánh lái khổ lớn nổi trên sóng biển. Đọc rõ từ xa, sạch và đậm thương hiệu.</p></figure>
<figure><div class=pair><img src="{mock('B', 'L')}"><img src="{mock('B', 'R')}"></div><h2>B. The Crew</h2><p>Thân navy Anchor, hộp đèn vàng. Thuyền trưởng, Hoppy Monster, ong, chai và lon dán kiểu sticker. Nhiều icon, vui khi đứng gần.</p></figure>
</div>
<div class=rec>Đề xuất: chọn B cho sảnh vì đúng yêu cầu nhiều icon và logo. Chọn A nếu tủ cần nổi từ xa hoặc cần trông tối giản hơn.</div></section>
<section><header><span>Steersman Brewery</span><span>Đề xuất decal tủ mát</span><span>2 / 4</span></header>
<h1>Các mặt dán</h1><p class=lede>Bốn mặt chính tạo độ nhận diện, ba mặt tùy chọn hoàn thiện. Kích thước tính bằng mm, chưa gồm bleed 10 mm mỗi cạnh.</p>
<div class=map><div>{diagram()}</div><div>
<table><tr><th></th><th>Mặt</th><th>Khổ thành phẩm</th><th>Vật liệu gợi ý</th><th>Mức</th></tr>{rows}</table>
<div class=notes><div><h3>Không dán</h3><ul><li>Lam gió chân tủ: cần thoát nhiệt cho máy.</li><li>Mặt sau tủ.</li><li>Gioăng cửa và bản lề.</li><li>Phần kính phía trên dải sóng.</li></ul></div>
<div><h3>Trước khi in</h3><ul><li>Đo lại tủ thật. Số trong tin nhắn (cao 177–180, rộng 55–60 cm) khác sơ đồ Darling (184 × 56 × 58 cm).</li><li>Khung cửa, kính và nẹp kệ là số ước lượng từ ảnh.</li><li>File làm theo mức lớn nhất, nhà in xén xuống theo số đo.</li><li>Xin bản in thử màu vì file đang ở hệ RGB.</li></ul></div></div>
</div></div></section>
{concept('A', 'A-The-Helm', 'A. The Helm', 'Logo là nhân vật chính: bánh lái lớn ở hông trái, khẩu hiệu ở hông phải, cùng một đường sóng chạy qua hai hông.', 3)}
{concept('B', 'B-The-Crew', 'B. The Crew', 'Một chiếc tủ bia dán đầy sticker của chính thương hiệu: hông trái kể Craft Beer, hông phải kể Hard Soda.', 4)}
'''
f = R / 'build' / '_proposal.html'
f.write_text(html, encoding='utf8')
out = R / 'Steersman-De-xuat-decal-tu-mat.pdf'
subprocess.run([CH, '--headless=new', '--disable-gpu', '--no-pdf-header-footer', '--allow-file-access-from-files',
                f'--print-to-pdf={out}', f.as_uri()], capture_output=True, timeout=170)
f.unlink()
d = fitz.open(out)
print('pages', len(d))
assert len(d) == 4
for i, p in enumerate(d):
    p.get_pixmap(dpi=110).save(R / 'build' / f'_prop{i + 1}.png')
