from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
code=(ROOT/'output/build_menu_october_onepage.py').read_text()
code=code.replace("ROOT=Path(__file__).resolve().parent.parent", "ROOT=Path(__file__).resolve().parent.parent")
code=code.replace("output/menu-october-2026-onepage", "output/menu-october-2026-watermark")
code=code.replace('Steersman-October-2026-One-Page-A5', 'Steersman-October-2026-A5-Watermark')
watermark="""
# Original official logomark, 124 mm wide, centered behind every foreground item.
# Apply real vector opacity recursively so SVG fills retain the same 5% opacity.
mark=svg2rlg(str(ROOT/'Package to understand Steerman/New Logo and Font/Logo/Logomark/SVG/3.Logomark_Anchor.svg'))
def faint(node):
 if hasattr(node,'fillOpacity'): node.fillOpacity=0.05
 if hasattr(node,'strokeOpacity'): node.strokeOpacity=0.05
 for child in getattr(node,'contents',[]): faint(child)
faint(mark)
mw=124; mh=mw*mark.height/mark.width
c.saveState()
c.translate((W-mw)/2*mm,(H-113-mh/2)*mm)
c.scale(mw*mm/mark.width,mw*mm/mark.width)
renderPDF.draw(mark,c,0,0)
c.restoreState()
"""
code=code.replace('rect(0,0,W,H,PAPER)\n','rect(0,0,W,H,PAPER)\n'+watermark,1)
exec(compile(code,str(__file__),'exec'))

# The watermark is the only change to the existing foreground content.
prior=ROOT/'output/menu-october-2026-onepage'
assert (OUT/'verified-copy.txt').read_text()==(prior/'verified-copy.txt').read_text()
assert (OUT/'photo-manifest.json').read_bytes()==(prior/'photo-manifest.json').read_bytes()
(OUT/'README.txt').write_text('Same single-page A5 menu with official 124 mm Steersman logomark added behind the content at 5% opacity. Foreground text, image positions, photographs and layout unchanged. 600 dpi PNG and vector PDF.',encoding='utf-8')
with ZipFile(OUT/'Steersman-October-A5-Watermark-Package.zip','w',ZIP_DEFLATED) as z:
 for p in [PDF,OUT/'Steersman-October-2026-A5-Watermark-600dpi.png',OUT/'README.txt']:z.write(p,p.name)
print('Watermark complete; foreground copy and placements unchanged.',flush=True)
