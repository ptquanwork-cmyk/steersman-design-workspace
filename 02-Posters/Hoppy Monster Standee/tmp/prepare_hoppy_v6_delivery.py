from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output'/'Hoppy-Monster-Standee-110x160cm-SHADOW-v6-2026-10-19'
OLD=ROOT/'output'/'Hoppy-Monster-Standee-110x160cm-FUR-v5-2026-10-17'
text=(OLD/'README-GUI-NHA-IN.md').read_text(encoding='utf-8')
text=text.replace('# Hoppy Monster - Fur Details V5','# Hoppy Monster - Dimensional Shade V6')
text=text.replace('Ngày 17/10/2026. Bản artwork mới nhất, gồm nét lông vẽ tay, highlight và texture.',
'''Ngày 19/10/2026. Bản mới thêm chiều sâu và tương phản vào artwork V5.

## Ánh sáng V6
- Mảng xanh chuyển sắc liên tục theo ánh sáng góc trên trái; giảm các mảng highlight phẳng.
- Bóng tiếp xúc mềm dưới mắt, mũi, chân sừng và quanh miệng; viền phải và chân khung tối hơn.
- Tròng mắt, đồng tử, sừng và răng có sắc độ; thêm điểm bắt sáng nhỏ trong đồng tử.
- Hiệu ứng nằm trong artwork để in, không chỉ có trong ảnh mockup.
- 27 gradient và 13 vùng bóng mềm là vector. PDF CMYK không chứa ảnh bitmap artwork.
- Giữ đường contour các đặc điểm Hoppy, nét lông, miệng khoét và khổ 110 × 160 cm từ V5.
- Đây vẫn là tấm in 2D có hiệu ứng chiều sâu; không phải mô hình điêu khắc 3D.''')
text=text.replace('Giữ highlight xanh nhạt, bóng xanh đậm và 703 chấm texture vector từ V4.',
                  'Giữ 703 chấm texture vector ở sắc độ nhẹ; highlight và bóng phẳng V4 được thay bằng V6.')
text=text.replace('cùng bộ V5','cùng bộ V6')
(OUT/'README-GUI-NHA-IN.md').write_text(text,encoding='utf-8')

validator=(ROOT/'tmp'/'validate_hoppy_standee_v5.py').read_text(encoding='utf-8')
validator=validator.replace('Hoppy-Monster-Standee-110x160cm-FUR-v5-2026-10-17',OUT.name)
validator=validator.replace("ROOT/'tmp'/'build_hoppy_standee_v5.py'", "ROOT/'tmp'/'build_hoppy_standee_v6.py'")
validator=validator.replace('fur=importlib.util.module_from_spec(spec);spec.loader.exec_module(fur);texture=fur.texture;b=fur.b',
                          'shade=importlib.util.module_from_spec(spec);spec.loader.exec_module(shade);fur=shade.fur;texture=fur.texture;b=shade.b')
validator=validator.replace("else:assert not spots and b' k' in p.get_contents().get_data()", """else:
        assert not spots and b' k' in p.get_contents().get_data()
        shadings=res.get('/Shading',{})
        assert len(shadings)==27
        assert all(sh.get_object()['/ColorSpace']=='/DeviceCMYK' for sh in shadings.values())
        assert b' gs' in p.get_contents().get_data(),'Soft-shadow transparency missing'""")
extra='''
old_cut=ROOT/'output'/'Hoppy-Monster-Standee-110x160cm-FUR-v5-2026-10-17'/'02-VECTOR-CUT'/'Hoppy-CUT-ONLY-1100x1600mm.svg'
assert old_cut.read_bytes()==new_cut.read_bytes()
assert len([o for o in shade.OPS if o['kind'] in ['linear','radial']])==27
assert len([o for o in shade.OPS if o['kind']=='soft'])==13
assert not any(o.get('kind') in ['raster','image'] for o in shade.OPS)
'''
validator=validator.replace("for s in ['build_hoppy_standee_v5.py'",extra+"\nfor s in ['build_hoppy_standee_v6.py','render_hoppy_standee_v6.cjs','validate_hoppy_standee_v6.py','prepare_hoppy_v6_delivery.py','build_hoppy_standee_v5.py'")
validator=validator.replace('V5 fur artwork, CMYK print render, A3 dimension sheet and physical mockup reviewed.',
                          'V6 shade artwork, CMYK print render, A3 dimension sheet and material mockup reviewed.')
validator=validator.replace("'fur_vector_strands':len(fur.fur)","'CMYK_vector_gradients':27,'vector_soft_shadows':13,'same_cut_file_as_v5':True,'fur_vector_strands':len(fur.fur)")
validator='\n'.join(
    "for s in ['build_hoppy_standee_v6.py','render_hoppy_standee_v6.cjs','validate_hoppy_standee_v6.py','prepare_hoppy_v6_delivery.py','build_hoppy_standee_v5.py','build_hoppy_standee_v4.py','build_hoppy_standee_v3.py','build_hoppy_standee_110x160.py','build_hoppy_standee_100x160.py']:shutil.copy2(ROOT/'tmp'/s,OUT/'05-SOURCE'/s)"
    if line.startswith('for s in [') else line for line in validator.splitlines())+'\n'
validator=validator.replace('manifest=[]', '''
for name in ['package.json','package-lock.json']:
    shutil.copy2(ROOT/'tmp'/'hoppy-render-runtime'/name,OUT/'05-SOURCE'/('render-runtime-'+name))
tone=OUT/'04-GUIDE'/'TEXTURE-AND-GEOMETRY.json'
td=json.loads(tone.read_text(encoding='utf-8'))
td.update({'new_tonal_shapes':0,'V4_flat_tonal_shapes_replaced_by_V6_shading':True})
tone.write_text(json.dumps(td,indent=2),encoding='utf-8')
manifest=[]''')
(ROOT/'tmp'/'validate_hoppy_standee_v6.py').write_text(validator,encoding='utf-8')
print('V6 handoff and validator prepared',flush=True)
