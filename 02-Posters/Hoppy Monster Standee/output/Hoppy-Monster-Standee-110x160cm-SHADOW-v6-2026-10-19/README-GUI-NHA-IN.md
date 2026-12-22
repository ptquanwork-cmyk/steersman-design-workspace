# Hoppy Monster - Dimensional Shade V6
Ngày 19/10/2026. Bản mới thêm chiều sâu và tương phản vào artwork V5.

## Ánh sáng V6
- Mảng xanh chuyển sắc liên tục theo ánh sáng góc trên trái; giảm các mảng highlight phẳng.
- Bóng tiếp xúc mềm dưới mắt, mũi, chân sừng và quanh miệng; viền phải và chân khung tối hơn.
- Tròng mắt, đồng tử, sừng và răng có sắc độ; thêm điểm bắt sáng nhỏ trong đồng tử.
- Hiệu ứng nằm trong artwork để in, không chỉ có trong ảnh mockup.
- 27 gradient và 13 vùng bóng mềm là vector. PDF CMYK không chứa ảnh bitmap artwork.
- Giữ đường contour các đặc điểm Hoppy, nét lông, miệng khoét và khổ 110 × 160 cm từ V5.
- Đây vẫn là tấm in 2D có hiệu ứng chiều sâu; không phải mô hình điêu khắc 3D.

## Thay đổi
- Thêm 67 nét lông vuốt nhọn bằng vector trên trán và hai má, xen nét đậm và mảnh.
- Giữ 703 chấm texture vector ở sắc độ nhẹ; highlight và bóng phẳng V4 được thay bằng V6.
- Các nét lông nằm trong vùng xanh, tách khỏi mắt, mũi, viền miệng và họa tiết dưới.
- Giữ 24 path nguồn mắt/sừng/mũi Hoppy. Các đặc điểm được sắp vị trí cho khung chụp.
- Giữ nguyên silhouette và đường khoét của V3/V4. Cut-only SVG được kiểm tra byte-identical.

## Gửi nhà in
- Thành phẩm: NGANG 1100 mm × CAO 1600 mm, chưa tính chân đế rời.
- File in chính: 01-PRINT-PDF/02-PRINT-BLEED3mm-CMYK-1100x1600mm.pdf.
- In Actual size / 100%, không Fit to page.
- TrimBox: 1100 × 1600 mm. Trang bleed: 1106 × 1606 mm, bleed 3 mm cả viền ngoài và vào phần miệng sẽ bỏ.
- Ưu tiên PDF CMYK vector. Chốt profile ICC/RIP và thử màu theo máy, mực và vật liệu; đây không phải PDF/X được chứng nhận.
- Cắt theo 03-CUT-ONLY-1100x1600mm.pdf hoặc SVG cut-only trong cùng bộ V6.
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
