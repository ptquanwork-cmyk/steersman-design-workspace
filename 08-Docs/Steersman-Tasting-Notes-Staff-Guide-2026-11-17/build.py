# Tasting-note sheets for all 8 Steersman products (4 craft beers, 4 hard sodas).
# Run from the Steerman folder:  python output/Steersman-Tasting-Notes-Staff-Guide-2026-11-17/build.py
# Sources:
#   Flying Bees, Hoppy Monster, Dark Horse, Pink Guava: Steersman_Staff_Training_Guide-v2-QuyNhon (1).docx (fixed 2026-11-17).
#   Space Pirate: EN Products/Craft Beer/craft_beer_description.md, VN website drinks.ts.
#   Peach, Tropical Punch, Mango: VN = newest can label (Hard Soda_Sticker Label (1).pdf), EN = Hard Sodas Description.md
#     (Peach EN translated from the label, as sent to Manuel on 2026-11-08).
#   Pitch for Space Pirate / Peach / Tropical Punch / Mango: DRAFT written from label + website facts, not yet approved.
#   No Appearance copy exists for those four, so the row is left out.
# ABV: newest bottle/can label (Dark Horse 4.5%, Pink Guava 4.9%); Hoppy Monster 6.0% and Space Pirate 4.2% confirmed by the user.
import os, sys, tempfile, fitz
from PIL import Image
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
KIT = '01-Elements/Package to understand Steerman/Steersman-Marketing-Brand-Kit-2026-10-06/'
CORE = KIT + '09-Fonts-and-Logos/Fonts/Core/'
FONTS = {'head': CORE + 'BricolageGrotesque-ExtraBold.ttf', 'body': CORE + 'Commissioner-Regular.ttf',
         'semi': CORE + 'Commissioner-SemiBold.ttf',
         'flare': '02-Posters/Dis poster/output/fonts/Commissioner/Commissioner.012/fonts/static/ttfs/CommissionerFlare-Bold.ttf'}
F = {k: fitz.Font(fontfile=v) for k, v in FONTS.items()}
LOGO = fitz.open('pdf', fitz.open(KIT + '09-Fonts-and-Logos/Logos/Logotype/Horizontal Version/SVG/3.Logotype_Horizontal_Anchor.svg').convert_to_pdf())
hx = lambda h: tuple(int(h[i:i+2], 16)/255 for i in (0, 2, 4))
INK, CARD, RULE, WHITE = hx('051C2C'), hx('FFF8EA'), hx('E7D5B5'), (1, 1, 1)
TMP = tempfile.mkdtemp()

P = [
 dict(key='flying-bees', img='05-Flying-Bees-Craft-Beer.png', name=['FLYING', 'BEES'], style='Honey Ale',
      abv='4.9%', ibu='13', base='F7C325', dark='7A4F00',
      rows=[('Aroma', 'Hương thơm', 'Honey and slightly fruity.', 'Mật ong và trái cây nhẹ.'),
            ('Appearance', 'Màu', 'Light gold.', 'Vàng nhạt.'),
            ('Flavor', 'Hương vị', 'Gentle malt sweetness up front, then a delicious honey finish.', 'Vị ngọt mạch nha nhẹ nhàng lúc ban đầu. Mật ong đến ở hậu vị.'),
            ('Mouthfeel', 'Cảm giác', 'Low bitterness and high drinkability. Light body and medium carbonation.', 'Nhẹ nhàng và tinh tế, lượng carbon vừa phải.')],
      pitch=('A highly approachable, easy-drinking ale brewed with premium honey. Perfect for beginners or those who prefer a sweeter, less bitter beer.',
             'Một loại bia dễ uống, được ủ bằng mật ong hảo hạng. Hoàn hảo cho người mới bắt đầu hoặc những ai thích vị bia ngọt ngào, ít đắng.')),
 dict(key='hoppy-monster', img='07-Hoppy-Monster-Craft-Beer.png', name=['HOPPY', 'MONSTER'], style='Session IPA',
      abv='6.0%', ibu='45', base='4CC24F', dark='1B6B26',
      rows=[('Aroma', 'Hương thơm', 'Intense citrusy, floral, and tropical hops.|Citra · Cascade · Galaxy · Saaz · Centennial.',
             'Cam quýt, bưởi, hoa, chanh, trái cây nhiệt đới.|Citra · Cascade · Galaxy · Saaz · Centennial.'),
            ('Appearance', 'Màu', 'Light gold with a hint of hazy.', 'Vàng nhạt.'),
            ('Flavor', 'Hương vị', 'Strong hop with medium-low malt flavor. Medium bitterness and a clean, dry finish.', 'Vị hoa bia đậm đà đến từ cam quýt, hoa, trái cây nhiệt đới với vị đắng trung bình. Vị mạch nha trung bình thấp và hậu vị sạch.'),
            ('Mouthfeel', 'Cảm giác', 'Medium-light body with extra smooth texture and medium-high carbonation.', 'Độ đậm đà trung bình và lượng cacbon trung bình cao.')],
      pitch=('Packed with refreshing tropical and citrus hop flavors. Great for hop-lovers looking for a clean, dry finish and smooth texture.',
             'Tràn ngập hương vị hoa bia trái cây nhiệt đới và cam quýt tươi mát. Tuyệt vời cho những người yêu thích hoa bia đang tìm kiếm một hậu vị sạch, khô và mượt mà.')),
 dict(key='dark-horse', img='06-Dark-Horse-Craft-Beer.png', name=['DARK', 'HORSE'], style='Brown Ale',
      abv='4.5%', ibu='25', base='EF8227', dark='9A3A08',
      rows=[('Aroma', 'Hương thơm', 'Caramel malt with fruity hops.', 'Kẹo bơ cứng, mùi cafe từ mạch nha với mùi trái cây từ hoa bia.'),
            ('Appearance', 'Màu', 'Dark brown.', 'Nâu đậm.'),
            ('Flavor', 'Hương vị', 'Delicious toffee coffee balanced with medium-body malt.', 'Sự cân bằng hoàn hảo giữa hương cà phê caramel và mạch nha nhẹ nhàng. Hậu vị khô trầm lắng với vị đắng vừa phải.'),
            ('Mouthfeel', 'Cảm giác', 'Dry finish with medium-low bitterness. Medium body and medium carbonation.', 'Độ đậm đà trung bình và lượng cacbon trung bình.')],
      pitch=('An award-winning brown ale (Asia Beer Championship 2022 Silver Award). Perfectly balanced with delicious toffee and coffee notes.',
             'Một loại bia nâu từng đạt giải Bạc tại Asia Beer Championship 2022. Sự cân bằng hoàn hảo cùng hương vị cà phê và kẹo bơ cứng thơm ngon.')),
 dict(key='space-pirate', img='08-Space-Pirate-Craft-Beer.png', name=['SPACE', 'PIRATE'], style='Galaxy Hopped Lager',
      abv='4.2%', ibu='20', base='A47AD8', dark='5B2E91',
      rows=[('Aroma', 'Hương thơm', 'Prominent Galaxy hop with a tropical profile and peach notes.', 'Hoa bia Galaxy nổi bật, hương nhiệt đới và nốt đào.'),
            ('Flavor', 'Hương vị', 'Low malt with fruity, medium hop bitterness.', 'Malt nhẹ, vị trái cây và đắng hoa bia vừa.'),
            ('Mouthfeel', 'Cảm giác', 'Smooth, light-bodied lager with medium-high carbonation.', 'Lager mượt, thân nhẹ, ga vừa-cao.')],
      pitch=('A crisp, light lager hopped with Galaxy for tropical and peach notes. Easy to drink and great with seafood, salads and summer rolls.',
             'Lager thanh mát, dùng hoa bia Galaxy cho hương nhiệt đới và nốt đào. Dễ uống, rất hợp với hải sản, salad và gỏi cuốn.')),
 dict(key='peach', img='01-Peach-Hard-Soda.png', name=['PEACH'], style='Hard Soda',
      abv='5.5%', ibu=None, base='F4936A', dark='A23A1C',
      rows=[('Aroma', 'Hương thơm', 'Fresh peach blended with delicate floral notes.', 'Đào tươi hòa quyện cùng hương hoa nhẹ nhàng.'),
            ('Flavor', 'Hương vị', 'Clean and refreshing, balanced and easy to drink.', 'Vị thanh mát, cân bằng và dễ uống.'),
            ('Mouthfeel', 'Cảm giác', 'Light-to-medium body, lively carbonation, smooth and fresh finish.', 'Nhẹ vừa, gas sảng khoái, hậu vị mượt và tươi mới.')],
      pitch=('A light, refreshing hard soda made with real peach juice. Fresh peach with soft floral notes, an easy pick for guests who want something fruity instead of beer.',
             'Soda có cồn nhẹ nhàng, sảng khoái, làm từ nước ép đào thật. Hương đào tươi xen chút hương hoa, lựa chọn dễ uống cho khách thích vị trái cây thay cho bia.')),
 dict(key='tropical-punch', img='02-Tropical-Punch-Hard-Soda.png', name=['TROPICAL', 'PUNCH'], style='Hard Soda',
      abv='6.9%', ibu=None, base='3FB4E3', dark='0B5E8A',
      rows=[('Aroma', 'Hương thơm', 'Fresh lychee with a hint of tropical fruit sweetness.', 'Vải tươi hòa quyện cùng hương trái cây nhiệt đới.'),
            ('Flavor', 'Hương vị', 'Gentle sweetness of lychee with subtle tartness.', 'Vị ngọt dịu, điểm chút chua nhẹ cân bằng.'),
            ('Mouthfeel', 'Cảm giác', 'Refreshing and light-bodied.', 'Nhẹ vừa, tươi mát và gas sảng khoái.')],
      pitch=('A bold 6.9% hard soda made with real lychee, passion fruit and strawberry juice. Sweet, lightly tart and refreshing, great for sharing at a big table.',
             'Hard soda đậm vị với độ cồn 6.9%, làm từ nước ép vải, chanh dây và dâu tây thật. Ngọt dịu, chua nhẹ, tươi mát, rất hợp để chia sẻ cùng nhóm bạn.')),
 dict(key='mango', img='03-Mango-Hard-Soda.png', name=['MANGO'], style='Hard Soda',
      abv='4.9%', ibu=None, base='FFB21E', dark='8A4B00',
      rows=[('Aroma', 'Hương thơm', 'Fresh mango with a hint of sour.', 'Xoài chín hòa quyện cùng chút hương chua thanh.'),
            ('Flavor', 'Hương vị', 'Fresh ripe mango with a slight lime sourness.', 'Vị ngọt dịu, thoang thoảng vị chanh.'),
            ('Mouthfeel', 'Cảm giác', 'Juicy, fizzy and a medium-sweet aftertaste.', 'Mọng nước, gas sảng khoái, hậu vị ngọt vừa.')],
      pitch=('Made with real mango juice, with a slight lime kick and a juicy finish. A bright, fizzy pick that pairs well with spicy snacks.',
             'Làm từ nước ép xoài thật, thoảng vị chanh và hậu vị mọng nước. Lựa chọn tươi mát, sủi ga, rất hợp với đồ ăn cay.')),
 dict(key='pink-guava', img='04-Pink-Guava-Hard-Soda.png', name=['PINK', 'GUAVA'], style='Hard Soda',
      abv='4.9%', ibu=None, base='E05A9C', dark='9C1F5E',
      rows=[('Aroma', 'Hương thơm', 'Fresh pink guava with bubble gum sweetness.', 'Ổi hồng tươi mát, thoảng hương kẹo cao su ngọt ngào.'),
            ('Appearance', 'Màu', 'Glassy flamingo pink.', 'Hồng nhạt trong suốt.'),
            ('Flavor', 'Hương vị', 'Gentle sweetness of pink guava.', 'Ngọt nhẹ nhàng vị ổi hồng.'),
            ('Mouthfeel', 'Cảm giác', 'Slightly-bodied and well-carbonated.', 'Nhẹ nhàng dễ uống với lượng gas vừa đủ.')],
      pitch=('A vibrant, fruity hard soda that highlights fresh guava. Perfect for a refreshing, sweet, and lightly carbonated alternative to beer.',
             'Một loại soda có cồn mang hương vị trái cây sống động, làm nổi bật vị ổi tươi. Hoàn hảo cho một sự lựa chọn thay thế bia đầy tươi mát, ngọt ngào.')),
]
LANG = {
 'EN': dict(kicker='TASTING NOTES', pitch=['Pitch'], cols=None,
            foot='STAFF TRAINING  ·  CUSTOMER INFORMATION GUIDE', warn='18+  ·  Please enjoy responsibly.'),
 'VN': dict(kicker='GHI CHÚ HƯƠNG VỊ', pitch=['Lời chào hàng'], cols=None,
            foot='ĐÀO TẠO NHÂN VIÊN  ·  THÔNG TIN CHO KHÁCH HÀNG', warn='Sản phẩm không dành cho người dưới 18 tuổi.'),
 'EN-VN': dict(kicker='TASTING NOTES  ·  GHI CHÚ HƯƠNG VỊ', pitch=['Pitch', 'Lời chào hàng'], cols=['ENGLISH', 'TIẾNG VIỆT'],
            foot='STAFF TRAINING  ·  ĐÀO TẠO NHÂN VIÊN', warn='18+  ·  Sản phẩm không dành cho người dưới 18 tuổi.'),
}


def crop(path):
    im = Image.open(KIT + '07-Products-Transparent-8/' + path)
    im = im.crop(im.getbbox())
    im.thumbnail((2000, 1050))  # ~260 dpi at the printed size; keeps the PDFs small enough to send
    out = os.path.join(TMP, path)
    im.save(out)
    return out, im.width / im.height


def wrap(t, f, sz, w):
    """Greedy word wrap; '|' forces a new line."""
    out = []
    for seg in t.split('|'):
        lines, cur = [], ''
        for word in seg.split():
            test = (cur + ' ' + word).strip()
            if F[f].text_length(test, fontsize=sz) <= w or not cur:
                cur = test
            else:
                lines.append(cur)
                cur = word
        out += lines + [cur]
    return out


def page(doc, p, lang):
    L = LANG[lang]
    W, H = fitz.paper_size('a4')
    pg = doc.new_page(width=W, height=H)
    base, dark = hx(p['base']), hx(p['dark'])

    def text(x, y, t, f, sz, col, align='l'):
        n = F[f].text_length(t, fontsize=sz)
        x = x - n / 2 if align == 'c' else x - n if align == 'r' else x
        pg.insert_text((x, y), t, fontname=f, fontfile=FONTS[f], fontsize=sz, color=col)
        return n

    def para(x, y, lines, f, sz, col, lh):
        for i, ln in enumerate(lines):
            text(x, y + i * lh, ln, f, sz, col)

    pg.draw_rect(pg.rect, color=None, fill=base)
    # logo top-centre (client rule)
    lr = LOGO[0].rect
    lw = 176
    pg.show_pdf_page(fitz.Rect(W / 2 - lw / 2, 26, W / 2 + lw / 2, 26 + lw * lr.height / lr.width), LOGO, 0)

    # hero: product left, name block right
    img, ar = crop(p['img'])
    ph, cx = 292, 150
    pw = ph * ar
    pg.draw_oval(fitz.Rect(cx - 125, 92, cx + 125, 342), color=None, fill=WHITE, fill_opacity=.22)
    pg.draw_oval(fitz.Rect(cx - pw / 2 - 6, 368, cx + pw / 2 + 6, 384), color=None, fill=INK, fill_opacity=.18)
    pg.insert_image(fitz.Rect(cx - pw / 2, 82, cx + pw / 2, 82 + ph), filename=img)
    x0, y = 292, 130
    text(x0, y, L['kicker'], 'flare', 11, INK)
    pg.draw_line((x0, y + 9), (x0 + 46, y + 9), color=INK, width=2)
    y += 58
    sz = 54  # one size for every name line, sized to the longest
    while max(F['head'].text_length(ln, fontsize=sz) for ln in p['name']) > W - 36 - x0:
        sz -= 1
    if len(p['name']) == 1:
        y += 18
    for ln in p['name']:
        text(x0, y, ln, 'head', sz, INK)
        y += sz * .95
    y += 2
    text(x0, y, p['style'].upper(), 'flare', 17, INK)
    y += 30
    chips = [f"{p['abv']} ABV"] + ([f"{p['ibu']} IBU"] if p['ibu'] else []) + ['330 ML']
    x = x0
    for c in chips:
        w = F['flare'].text_length(c, fontsize=12) + 26
        pg.draw_rect(fitz.Rect(x, y, x + w, y + 27), color=None, fill=INK, radius=.5)
        text(x + 13, y + 18, c, 'flare', 12, base)
        x += w + 8

    # notes card: shrink body size until everything fits, then spread the spare room between rows
    card = fitz.Rect(30, 392, W - 30, 782)
    pg.draw_rect(card, color=None, fill=CARD, radius=.035)
    pad = 24
    inner = card.width - 2 * pad
    two = L['cols'] is not None
    rows = p['rows'] if two else [(r[0], r[2]) if lang == 'EN' else (r[1], r[3]) for r in p['rows']]
    pitch = p['pitch'] if two else p['pitch'][0] if lang == 'EN' else p['pitch'][1]
    head_h = 36 if two else 0
    for bsz in [s / 2 for s in range(26 if two else 28, 17, -1)]:  # 14/13 pt down to 9 pt
        lh = bsz * 1.36
        if two:
            cw = (inner - 28) / 2
            blocks = [[(r[0], wrap(r[2], 'body', bsz, cw)), (r[1], wrap(r[3], 'body', bsz, cw))] for r in rows]
            heights = [max(len(c[1]) for c in bl) * lh + 22 for bl in blocks]
            pb = [wrap(t, 'semi', bsz, cw - 24) for t in pitch]
            pbh = max(map(len, pb)) * lh + 46
        else:
            lw2 = 118
            cw = inner - lw2
            blocks = [wrap(b, 'body', bsz, cw) for _, b in rows]
            heights = [len(bl) * lh + 8 for bl in blocks]
            pb = wrap(pitch, 'semi', bsz + .5, inner - 36)
            pbh = len(pb) * (lh + .7) + 48
        need = 22 + head_h + sum(heights) + 4 * len(rows) + 6 + pbh + 12
        if need <= card.height:
            break
    else:
        raise SystemExit(f"{p['key']} {lang}: copy does not fit ({need:.0f} > {card.height:.0f})")
    gap = min(30, (card.height - need) / (len(rows) + 1))
    spare = (card.height - need - gap * (len(rows) + 1)) / 2  # centre what is left
    print(f"  {p['key']:14} {lang:5} body {bsz}pt")
    y = card.y0 + 22 + spare
    if two:
        for i, lab in enumerate(L['cols']):
            x = card.x0 + pad + i * (cw + 28)
            w = F['flare'].text_length(lab, fontsize=9.5) + 22
            pg.draw_rect(fitz.Rect(x, y, x + w, y + 20), color=None, fill=INK, radius=.5)
            text(x + 11, y + 13.5, lab, 'flare', 9.5, base)
        y += head_h
    for i, hgt in enumerate(heights):
        if two or i:  # rules between rows only
            pg.draw_line((card.x0 + pad, y), (card.x1 - pad, y), color=RULE, width=.8)
        y += gap / 2 + 4
        if two:
            for j, (h, lines) in enumerate(blocks[i]):
                x = card.x0 + pad + j * (cw + 28)
                text(x, y + 9, h, 'flare', 11.5, dark)
                para(x, y + 13 + lh, lines, 'body', bsz, INK, lh)
        else:
            text(card.x0 + pad, y + bsz, rows[i][0], 'flare', 12, dark)
            para(card.x0 + pad + lw2, y + bsz, blocks[i], 'body', bsz, INK, lh)
        y += hgt + gap / 2
    pr = fitz.Rect(card.x0 + 16, y + 6, card.x1 - 16, y + 6 + pbh)
    pg.draw_rect(pr, color=None, fill=base, fill_opacity=.28, radius=.12)
    pg.draw_rect(fitz.Rect(pr.x0, pr.y0 + 12, pr.x0 + 4, pr.y1 - 12), color=None, fill=dark)
    if two:
        for j in range(2):
            x = pr.x0 + 20 + j * (cw + 28)
            text(x, pr.y0 + 22, L['pitch'][j], 'flare', 11.5, dark)
            para(x, pr.y0 + 26 + lh, pb[j], 'semi', bsz, INK, lh)
    else:
        text(pr.x0 + 20, pr.y0 + 23, L['pitch'][0], 'flare', 12, dark)
        para(pr.x0 + 20, pr.y0 + 27 + lh, pb, 'semi', bsz + .5, INK, lh + .7)
    assert pr.y1 <= card.y1 - 8, (p['key'], lang, pr.y1)

    # footer
    text(36, 805, L['foot'], 'flare', 10.5, INK)
    text(36, 818, '@steersmanbrewery  ·  steersmanbrewery.com', 'semi', 9, INK)
    text(W - 36, 805, L['warn'], 'semi', 8.5, INK, 'r')
    text(W - 36, 818, f"{' '.join(p['name']).title()}  ·  {p['style']}", 'semi', 8.5, INK, 'r')


if __name__ == '__main__':
    names = {'EN': 'Steersman-Tasting-Notes-EN.pdf', 'VN': 'Steersman-Tasting-Notes-VN.pdf',
             'EN-VN': 'Steersman-Tasting-Notes-EN-VN.pdf'}
    for lang, fn in names.items():
        out = os.path.join(HERE, fn)
        doc = fitz.open()
        for p in P:
            page(doc, p, lang)
        doc.set_metadata({'title': f'Steersman Tasting Notes ({lang})', 'author': 'Steersman Brewery'})
        doc.save(out, garbage=4, deflate=True)
        # self-check: every source line is on its page; the other language does not leak in
        d = fitz.open(out)
        for p, q in zip(P, d):
            t = ' '.join(q.get_text().split())
            ens = [r[2] for r in p['rows']] + [p['pitch'][0]]
            vns = [r[3] for r in p['rows']] + [p['pitch'][1]]
            want = [f"{p['abv']} ABV"] + (ens if lang == 'EN' else vns if lang == 'VN' else ens + vns)
            for w in want:
                assert ' '.join(w.replace('|', ' ').split()) in t, (lang, p['key'], w)
            if lang == 'EN':
                assert 'Hương' not in t
            if lang == 'VN':
                assert 'Mouthfeel' not in t
        print(fn, d.page_count, 'pages', os.path.getsize(out) // 1024, 'KB')
