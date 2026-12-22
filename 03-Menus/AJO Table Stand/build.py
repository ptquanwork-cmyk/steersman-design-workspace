"""AJO table stand, A5 two-sided (EN / VI). Run: python build.py"""
import pathlib, subprocess, fitz

HERE = pathlib.Path(__file__).parent
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
W, H, BLEED = 148, 210, 3  # mm
RED, INK, PAPER = "#CB1E1B", "#2C1E18", "#F7F1E6"

COPY = {
    "EN": dict(sub="Fresh craft beer, poured from the tap", size="330ml", by="Brewed by Steersman Brewery",
               a_style="Session Ale", a="Citrus, grapefruit and tropical fruit. Bold hop flavor, clean dry finish.",
               b_style="Galaxy Hopped Lager", b="Galaxy hops with tropical fruit and peach. Light, smooth, gently bitter."),
    "VI": dict(sub="Bia thủ công tươi, rót từ vòi", size="ly 330ml", by="Sản xuất bởi Steersman Brewery",
               a_style="Session Ale", a="Cam chanh, bưởi và trái cây nhiệt đới. Vị hoa bia rõ, hậu vị sạch và khô.",
               b_style="Galaxy Hopped Lager", b="Hoa bia Galaxy, trái cây nhiệt đới và đào. Thân nhẹ, êm mượt, hơi đắng."),
}


def face(family, file, weight, style, rng):
    return (f"@font-face{{font-family:'{family}';src:url(assets/fonts/{file}.woff2);"
            f"font-weight:{weight};font-style:{style};unicode-range:{rng}}}")


LATIN = "U+0000-00FF,U+2000-206F,U+20AC"
EXT = "U+0100-02BA,U+1E00-1E9F,U+20A0-20AB,U+20AD-20C0"
VIET = "U+0102-0103,U+0110-0111,U+0128-0129,U+0168-0169,U+01A0-01A1,U+01AF-01B0,U+0300-0323,U+1EA0-1EF9,U+20AB"
FONTS = "".join(
    [face("Bodoni", f"bodoni-moda-{s}-{w}-normal", w, "normal", r)
     for w in (400, 500) for s, r in (("latin", LATIN), ("latin-ext", EXT))]
    + [face("Garamond", f"eb-garamond-{s}-{w}-{st}", w, st, r)
       for w in (400, 500) for st in ("normal", "italic")
       for s, r in (("latin", LATIN), ("latin-ext", EXT), ("vietnamese", VIET))])


def lockup():
    """Traced script + tagline reset as live type (the source is too small to trace the letters)."""
    d = (HERE / "assets/ajo-script-path.txt").read_text()

    def t(y, s, w):
        return (f'<text x="271" y="{y}" textLength="{w}" lengthAdjust="spacingAndGlyphs" '
                f'font-family="Bahnschrift" font-weight="700" font-stretch="75%" font-size="22.8" fill="{RED}">{s}</text>')

    return (f'<svg class="logo" viewBox="0 0 384 409"><g transform="scale(.125)">'
            f'<path fill="{RED}" fill-rule="evenodd" d="{d}"/></g>'
            + t(226, "TRATTORIA", 104.5) + t(248, "ITALIANA", 87)
            + f'<text x="271" y="291" font-family="Bahnschrift" font-weight="700" font-size="24" fill="{RED}">*</text>'
            + t(315, "SPECIALITÀ", 108) + t(336.6, "SARDA", 62) + "</svg>")


def beer(cls, img, name, style, desc, size, key, color):
    """Label colour arch, the label character and the flavour ingredients sit behind the glass."""
    return f"""<section class="beer {cls}" style="--c:{color}">
      <i class="arch"></i><img class="char" src="assets/char-{key}.png" alt="">
      <img class="el" src="assets/el-{key}.png" alt=""><img class="glass" src="assets/{img}.png" alt="">
      <div class="txt"><h2>{name}</h2><p class="style">{style}</p><p class="desc">{desc}</p>
      <p class="price">95,000₫<span> / {size}</span></p></div></section>"""


def page(c):
    return f"""<article class="page"><div class="slot"><div class="trim">
      <div class="frame"></div>
      {lockup()}
      <div class="band"><h1>Beer on Tap</h1><p>Birre artigianali alla spina</p></div><p class="sub">{c['sub']}</p>
      <div class="shelf"></div>
      {beer('l', 'glass-amber', 'Hoppy Monster', c['a_style'], c['a'], c['size'], 'hoppy', '#93DE70')}
      {beer('r', 'glass-golden', 'Space Pirate', c['b_style'], c['b'], c['size'], 'pirate', '#BE93D4')}
      <p class="by">{c['by']}</p>
    </div></div></article>"""


def css(pw, ph):
    """Layout is drawn once in A5 millimetres; other sizes zoom it (A4 = x1.414, centred)."""
    return f"""{FONTS}
@page{{size:{pw+2*BLEED}mm {ph+2*BLEED}mm;margin:0}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.page{{width:{pw+2*BLEED}mm;height:{ph+2*BLEED}mm;background:{PAPER};position:relative;overflow:hidden;break-after:page}}
.page:last-child{{break-after:auto}}
.slot{{position:absolute;left:{BLEED}mm;top:{BLEED}mm;width:{pw}mm;height:{ph}mm;display:flex;justify-content:center}}
.trim{{position:relative;flex:none;zoom:{ph/H};width:{W}mm;height:{H}mm;color:{INK};
  font-family:Garamond,serif;text-align:center}}
.frame{{position:absolute;inset:6mm;border:.2mm solid {RED}}}
.frame::after{{content:"";position:absolute;inset:.9mm;border:.12mm solid {RED}}}
.logo{{position:absolute;top:10.5mm;left:56mm;width:36mm;height:38.3mm}}
.band{{position:absolute;top:51.5mm;left:7.1mm;right:7.1mm;height:16.5mm;background:{RED};color:{PAPER};padding-top:2mm}}
h1{{font:500 22pt/1.05 Bodoni,serif;letter-spacing:.2em;text-indent:.2em;text-transform:uppercase}}
.band p{{font:500 7pt Garamond,serif;letter-spacing:.26em;text-indent:.26em;text-transform:uppercase;margin-top:.5mm}}
.sub{{position:absolute;top:69.4mm;left:0;right:0;font:italic 400 11.5pt Garamond,serif}}
.shelf{{position:absolute;top:155mm;left:14mm;right:14mm;height:.16mm;background:{RED}}}
.beer{{position:absolute;top:0;width:58mm}}
.beer.l{{left:12mm}} .beer.r{{right:12mm}}
.beer img{{position:absolute}}
.arch{{position:absolute;left:4mm;width:50mm;top:84mm;height:71mm;background:var(--c);border-radius:25mm 25mm 1.5mm 1.5mm}}
.char{{width:38mm;left:10mm;top:76.5mm}}
.el{{width:56mm;left:1mm;top:118mm}}
.beer.l .el{{left:10mm}}
.beer.r .char{{top:77.3mm}}
.glass{{height:58mm;top:97mm;left:50%;transform:translateX(-50%)}}
.txt{{position:absolute;top:159mm;left:0;right:0}}
h2{{font:500 13pt Bodoni,serif;letter-spacing:.09em;text-transform:uppercase;white-space:nowrap}}
.style{{font:italic 400 10.5pt Garamond,serif;color:{RED};margin-top:.6mm}}
.desc{{font:400 9.6pt/1.22 Garamond,serif;margin:1.4mm auto 0;width:50mm}}
.price{{font:500 12pt Bodoni,Garamond,serif;letter-spacing:.04em;margin-top:2mm}}
.price span{{font:italic 400 10.5pt Garamond,serif;letter-spacing:0;color:{RED}}}
.by{{position:absolute;bottom:8.6mm;left:0;right:0;font:400 7pt Garamond,serif;letter-spacing:.14em;text-transform:uppercase}}
"""

mm = 72 / 25.4
for fmt, (pw, ph) in {"A5": (148, 210), "A4": (210, 297), "A2": (420, 594)}.items():
    html = HERE / f"ajo-table-stand-{fmt}.html"
    html.write_text(f"<!doctype html><meta charset=utf-8><title>AJO Table Stand</title><style>{css(pw, ph)}</style>"
                    + "".join(page(COPY[k]) for k in ("EN", "VI")), encoding="utf-8")
    pdf = HERE / f"AJO-Table-Stand-On-Tap-{fmt}-{pw}x{ph}mm.pdf"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    "--virtual-time-budget=8000", f"--print-to-pdf={pdf}", html.as_uri()],
                   check=True, capture_output=True)
    doc = fitz.open(pdf)
    assert len(doc) == 2, (fmt, len(doc))
    for p, lang in zip(doc, COPY):
        # Print shops read the page size, so the page IS the finished size (Chrome rounds its own to 0.1 mm).
        # MediaBox is in PDF space (y up); Chrome's page is 0..h with the art BLEED mm in from the top-left.
        h = p.mediabox.height
        p.set_mediabox(fitz.Rect(BLEED * mm, h - (BLEED + ph) * mm, (BLEED + pw) * mm, h - BLEED * mm))
        assert (round(p.rect.width / mm, 2), round(p.rect.height / mm, 2)) == (pw, ph), p.rect
        p.get_pixmap(dpi=300 * 148 // pw).save(HERE / f"AJO-Table-Stand-On-Tap-{fmt}-{lang}.png")
    doc.saveIncr()
    print(fmt, round(doc[0].rect.width / mm, 2), round(doc[0].rect.height / mm, 2), len(doc))
