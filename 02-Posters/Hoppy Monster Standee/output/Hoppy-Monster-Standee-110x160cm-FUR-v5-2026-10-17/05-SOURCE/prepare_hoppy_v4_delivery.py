from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output'/'Hoppy-Monster-Standee-110x160cm-TEXTURE-v4-2026-10-17'
OLD=ROOT/'output'/'Hoppy-Monster-Standee-110x160cm-SOLID-v3-2026-10-17'
readme=(OLD/'README-GUI-NHA-IN.md').read_text(encoding='utf-8')
readme=readme.replace('# Hoppy Monster - Solid Frame V3', '# Hoppy Monster - Detail & Texture V4')
readme=readme.replace('Bản này thay V2.', 'Bản này thay V3 về artwork; đường dao và kích thước giữ nguyên V3.')
readme=readme.replace('## Đã chỉnh', '## Chi tiết mới ở V4\n- Thêm highlight xanh nhạt ở trán và má, bóng xanh đậm ở viền phải và chân khung.\n- Thêm texture chấm mịn thưa, gồm 703 hình vector, tránh vùng mắt/mũi/miệng.\n- Tất cả chi tiết mới nằm trên lớp artwork; không thay đường khoét hoặc silhouette.\n- Mắt, sừng, mũi giữ nguyên path nguồn Hoppy; không tạo lại mascot bằng ảnh AI để in.\n\n## Bố cục và kết cấu hình ảnh')
readme=readme.replace('SVG cut-only V3', 'SVG cut-only trong bộ V4')
readme=readme.replace('vì ô khoét V3 đã thay đổi', 'vì ô khoét V3/V4 đã thay đổi')
(OUT/'README-GUI-NHA-IN.md').write_text(readme,encoding='utf-8')

validator=(ROOT/'tmp'/'validate_hoppy_standee_v3.py').read_text(encoding='utf-8')
validator=validator.replace('Hoppy-Monster-Standee-110x160cm-SOLID-v3-2026-10-17',OUT.name)
validator=validator.replace("spec=importlib.util.spec_from_file_location('solid',ROOT/'tmp'/'build_hoppy_standee_v3.py')", "spec=importlib.util.spec_from_file_location('texture',ROOT/'tmp'/'build_hoppy_standee_v4.py')")
validator=validator.replace('b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)', 'texture=importlib.util.module_from_spec(spec);spec.loader.exec_module(texture);b=texture.b')
extra='''
v3_cut=ROOT/'output'/'Hoppy-Monster-Standee-110x160cm-SOLID-v3-2026-10-17'/'02-VECTOR-CUT'/'Hoppy-CUT-ONLY-1100x1600mm.svg'
new_cut=OUT/'02-VECTOR-CUT'/'Hoppy-CUT-ONLY-1100x1600mm.svg'
assert v3_cut.read_bytes()==new_cut.read_bytes(),'Cut geometry must remain byte-identical to V3'
geometry=json.loads((OUT/'04-GUIDE'/'TEXTURE-AND-GEOMETRY.json').read_text())
assert geometry['mouth_path_sha256']==hashlib.sha256(b.MOUTH.svg().encode()).hexdigest()
assert geometry['outer_path_sha256']==hashlib.sha256(b.OUTER.svg().encode()).hexdigest()
assert texture.dots==703
for item in texture.decor[5:]:
    assert texture.paint.contains(b.v.poly(item[1])),'Texture dot overlaps protected face/mouth area'
'''
validator=validator.replace("for s in ['build_hoppy_standee_v3.py'", extra+"\nfor s in ['build_hoppy_standee_v4.py','render_hoppy_standee_v4.cjs','validate_hoppy_standee_v4.py','prepare_hoppy_v4_delivery.py','build_hoppy_standee_v3.py'")
validator=validator.replace("'visual_review':'Latest artwork, print render, dimension sheet and physical material mockup reviewed.'", "'visual_review':'V4 artwork, CMYK print render, A3 dimension sheet and textured physical mockup reviewed.',\n 'texture_vector_dots':texture.dots,'same_cut_file_as_v3':True,'new_texture_avoids_face_features':True")
(ROOT/'tmp'/'validate_hoppy_standee_v4.py').write_text(validator,encoding='utf-8')
print('V4 handoff notes and validator prepared',flush=True)
