from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output'/'Hoppy-Monster-Standee-110x160cm-FUR-v5-2026-10-17'
readme='''# Hoppy Monster - Fur Details V5
Ngày 17/10/2026. Bản artwork mới nhất, gồm nét lông vẽ tay, highlight và texture.

## Thay đổi
- Thêm 67 nét lông vuốt nhọn bằng vector trên trán và hai má, xen nét đậm và mảnh.
- Giữ highlight xanh nhạt, bóng xanh đậm và 703 chấm texture vector từ V4.
- Các nét lông nằm trong vùng xanh, tách khỏi mắt, mũi, viền miệng và họa tiết dưới.
- Giữ 24 path nguồn mắt/sừng/mũi Hoppy. Các đặc điểm được sắp vị trí cho khung chụp.
- Giữ nguyên silhouette và đường khoét của V3/V4. Cut-only SVG được kiểm tra byte-identical.

## Gửi nhà in
- Thành phẩm: NGANG 1100 mm × CAO 1600 mm, chưa tính chân đế rời.
- File in chính: 01-PRINT-PDF/02-PRINT-BLEED3mm-CMYK-1100x1600mm.pdf.
- In Actual size / 100%, không Fit to page.
- TrimBox: 1100 × 1600 mm. Trang bleed: 1106 × 1606 mm, bleed 3 mm cả viền ngoài và vào phần miệng sẽ bỏ.
- Ưu tiên PDF CMYK vector. Chốt profile ICC/RIP và thử màu theo máy, mực và vật liệu; đây không phải PDF/X được chứng nhận.
- Cắt theo 03-CUT-ONLY-1100x1600mm.pdf hoặc SVG cut-only trong cùng bộ V5.
- CutContour / magenta: cắt silhouette ngoài. CutMouth / cyan: khoét bỏ toàn bộ lòng miệng.
- Không in màu đường dao lên thành phẩm. Thợ bù dao theo máy và vật liệu.

## Ô chụp và vật liệu
- Ô khoét tối đa: 640 × 893,889 mm; vùng vai kiểm tra được 540 × 300 mm ở giữa miệng.
- Đỉnh ô cách sàn 1112,5 mm; đáy ô cách sàn 218,611 mm.
- Hai má tại thân giữa dày 210 mm mỗi bên.
- Người lớn vào từ bên hông, ngồi thấp hoặc khom phía sau. Khung cao 160 cm không phải cổng đứng thẳng bước xuyên.
- Nhà in chốt tấm cứng/bồi, gia cường và chân chống. Artwork và mockup không phải bản kết cấu.
- Kích thước chưa đối chiếu số đo vị trí tại quán.

## Độ nét và preview
PDF/SVG là vector native, gồm cả các nét lông và texture; không phóng ảnh mockup thành file in.
PNG RGB 300 dpi: 12.992 × 18.898 px, RGBA, nền ngoài và lòng miệng trong suốt.
Ảnh chat/preview nhỏ không dùng in.
Physical-Material-Mockup-Illustrative.png được chỉnh bằng imagegen tích hợp để hình dung tại quán; file vector là chuẩn artwork.
PROMPT-Mockup.md lưu prompt và vai trò ảnh đầu vào.

## Nội dung
01-PRINT-PDF: PDF trim, PDF bleed chính, PDF dao cắt.
02-VECTOR-CUT: SVG artwork, layered art/cut, cut-only đúng mm.
03-PREVIEWS: PNG 300 dpi, front preview, CMYK render, A3 render, mockup tại quán.
04-GUIDE: bản kích thước A3, thông số, nguồn Hoppy, hình học, texture/lông và QA.
05-SOURCE: scripts phụ thuộc lẫn nhau để chỉnh tiếp trong workspace.
MANIFEST-SHA256.json: danh mục và mã kiểm tra các file; ZIP đã kiểm tra CRC và hashes.
'''
(OUT/'README-GUI-NHA-IN.md').write_text(readme,encoding='utf-8')

validator=(ROOT/'tmp'/'validate_hoppy_standee_v4.py').read_text(encoding='utf-8')
validator=validator.replace('Hoppy-Monster-Standee-110x160cm-TEXTURE-v4-2026-10-17',OUT.name)
validator=validator.replace("ROOT/'tmp'/'build_hoppy_standee_v4.py'", "ROOT/'tmp'/'build_hoppy_standee_v5.py'")
validator=validator.replace('texture=importlib.util.module_from_spec(spec);spec.loader.exec_module(texture);b=texture.b',
                            'fur=importlib.util.module_from_spec(spec);spec.loader.exec_module(fur);texture=fur.texture;b=fur.b')
extra='''
assert len(fur.fur)==67
for i,pg in enumerate(fur.fur_polys):
    assert fur.safe.contains(pg),'Fur overlaps protected face/mouth area'
    assert all(pg.disjoint(old) for old in fur.fur_polys[:i]),'Fur strokes overlap'
'''
validator=validator.replace("for s in ['build_hoppy_standee_v4.py'", extra+"\nfor s in ['build_hoppy_standee_v5.py','render_hoppy_standee_v5.cjs','validate_hoppy_standee_v5.py','prepare_hoppy_v5_delivery.py','build_hoppy_standee_v4.py'")
validator=validator.replace('V4 artwork, CMYK print render, A3 dimension sheet and textured physical mockup reviewed.',
                            'V5 fur artwork, CMYK print render, A3 dimension sheet and physical mockup reviewed.')
validator=validator.replace("'texture_vector_dots':texture.dots", "'fur_vector_strands':len(fur.fur),'fur_avoids_protected_features':True,'texture_vector_dots':texture.dots")
(ROOT/'tmp'/'validate_hoppy_standee_v5.py').write_text(validator,encoding='utf-8')
print('V5 handoff and validator prepared',flush=True)
