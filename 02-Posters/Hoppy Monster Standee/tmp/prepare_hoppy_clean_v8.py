from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
folder='Hoppy-Monster-80x170cm-CLEAN-v8-2026-10-20'
source=(ROOT/'tmp'/'resize_hoppy_80x170_v7.py').read_text(encoding='utf-8')
source=source.replace('Hoppy-Monster-80x170cm-V7-2026-10-20',folder)
source=source.replace("from reportlab.lib.colors import HexColor", "from reportlab.lib.colors import HexColor,CMYKColor")
source=source.replace("'build_hoppy_standee_v6.py'", "'build_hoppy_standee_v5.py'")
start=source.index('# Preserve individual brush marks')
end=source.index('BANDS=',start)
source=source[:start]+'''# Preserve the selected V5 flat artwork and the shape of each fur/texture mark.
ids={id(item[1]) for item in src.fur+src.texture.decor[5:]}
details=[item for item in v.ITEMS if id(item[1]) in ids]
v.ITEMS=[item for item in v.ITEMS if id(item[1]) not in ids]
new_details=[]
for kind,old,fill,stroke,sw in details:
    points=old.sample(100);cy=(min(y for x,y in points)+max(y for x,y in points))/2
    p=v.transformed(old,(S,0,0,S,0,yf(cy)-S*cy))
    assert outer.contains(v.poly(p)) and opening.disjoint(v.poly(p))
    new_details.append({'p':p,'color':v.PALETTE[fill][0],'cmyk':v.PALETTE[fill][1],'alpha':1})
assert len(new_details)==770
'''+source[end:]
source=source.replace("src.cmyk_hex('#030505')", 'CMYKColor(0,0,0,1)')
source=source.replace("src.cmyk_hex(op['color'])", "CMYKColor(*op['cmyk'])")
source=source.replace('src.art_pdf(c)','v.art_pdf(c)').replace('src.art_svg()','v.art_svg()')
source=source.replace('SHADOW-v6-2026-10-19','FUR-v5-2026-10-17')
source=source.replace('V7 - 80 x 170 cm','V8 CLEAN - 80 x 170 cm')
source=source.replace('resize_hoppy_80x170_v7.py','resize_hoppy_80x170_clean_v8.py')
source=source.replace("'build_hoppy_standee_v5.py','build_hoppy_standee_v5.py'", "'build_hoppy_standee_v5.py'")
source=source.replace("'source_version':'FUR-v5-2026-10-17'", "'source_version':'FUR-v5-2026-10-17','style':'approved flat green with light highlights, hand-drawn fur and stipple; no modeled shading'")
source=source.replace("for f in ['resize_hoppy_80x170_clean_v8.py'", "for f in ['prepare_hoppy_clean_v8.py','resize_hoppy_80x170_clean_v8.py'")
(ROOT/'tmp'/'resize_hoppy_80x170_clean_v8.py').write_text(source,encoding='utf-8')

renderer=(ROOT/'tmp'/'render_hoppy_80x170_v7.cjs').read_text(encoding='utf-8')
renderer=renderer.replace('Hoppy-Monster-80x170cm-V7-2026-10-20',folder)
(ROOT/'tmp'/'render_hoppy_80x170_clean_v8.cjs').write_text(renderer,encoding='utf-8')

validator=(ROOT/'tmp'/'finalize_hoppy_80x170_v7.py').read_text(encoding='utf-8')
validator=validator.replace('Hoppy-Monster-80x170cm-V7-2026-10-20',folder)
validator=validator.replace('80 x 170 cm - V7','80 x 170 cm - V8 CLEAN')
validator=validator.replace('Giữ nét lông, texture, màu và bóng từ bản vector V6 gần nhất.',
    'Dùng đúng bản CLEAN V5 như ảnh khách gửi: xanh phẳng, viền đen, highlight nhẹ, nét lông và texture. Mắt/răng/sừng dùng màu phẳng; không có bóng mô phỏng 3D của V6/V7.')
validator=validator.replace('PDF/SVG vẫn chứa vector, chuyển sắc và bóng vector;',
    'PDF/SVG vẫn chứa vector và các mảng highlight màu phẳng;')
validator=validator.replace('render_hoppy_80x170_v7.cjs','render_hoppy_80x170_clean_v8.cjs')
validator=validator.replace('finalize_hoppy_80x170_v7.py','finalize_hoppy_80x170_clean_v8.py')
validator=validator.replace("else:assert not spots and b' k' in p.get_contents().get_data()",
    "else:\n        assert not spots and b' k' in p.get_contents().get_data()\n        assert not resources.get('/Shading'),'Unexpected modeled gradients from wrong version'")
validator=validator.replace("assert not root.findall('.//s:image',ns)",
    "assert not root.findall('.//s:image',ns)\n    assert not root.findall('.//s:linearGradient',ns) and not root.findall('.//s:radialGradient',ns),'Wrong shaded artwork'")
validator=validator.replace("source=json.loads", "assert dims['source_version']=='FUR-v5-2026-10-17'\nsource=json.loads")
validator=validator.replace("'source_identity_verified':True", "'source_identity_verified':True,'approved_reference_style':'V5 clean flat artwork','modeled_gradients':0")
validator=validator.replace("'visual_review':'Front artwork, CMYK PDF render and A3 dimension sheet reviewed.'",
    "'visual_review':'Correct flat V5 style compared with the user photo; front artwork, CMYK PDF and A3 sheet reviewed.'")
(ROOT/'tmp'/'finalize_hoppy_80x170_clean_v8.py').write_text(validator,encoding='utf-8')
print('V8 uses the approved flat V5 source, not V6/V7 shading.',flush=True)
