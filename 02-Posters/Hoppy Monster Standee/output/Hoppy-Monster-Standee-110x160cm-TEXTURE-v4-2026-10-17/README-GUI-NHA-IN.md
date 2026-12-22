# Hoppy Monster - Detail & Texture V4
Bản này thay V3 về artwork; đường dao và kích thước giữ nguyên V3. Ngày 17/10/2026.

## Chi tiết mới ở V4
- Thêm highlight xanh nhạt ở trán và má, bóng xanh đậm ở viền phải và chân khung.
- Thêm texture chấm mịn thưa, gồm 703 hình vector, tránh vùng mắt/mũi/miệng.
- Tất cả chi tiết mới nằm trên lớp artwork; không thay đường khoét hoặc silhouette.
- Mắt, sừng, mũi giữ nguyên path nguồn Hoppy; không tạo lại mascot bằng ảnh AI để in.

## Bố cục và kết cấu hình ảnh
- Giữ khổ thành phẩm 110 × 160 cm, mở rộng thân khung để phần bìa hai má giữa dày 21 cm mỗi bên (V2: 12,5 cm).
- Thu ô khoét ngang còn 64 cm; chiều cao khoét tối đa khoảng 89,39 cm.
- Bỏ vòng viền mắt rời, bỏ các nét chia răng gây giao chéo. Mảng trắng và đường khoét dùng chung hình học; không có nét răng treo hoặc mảng chữ.
- Tách mắt khỏi miệng, mũi khỏi miệng và họa tiết dưới khỏi viền miệng bằng khoảng trống kiểm tra được.
- Mắt, sừng và mũi vẫn dùng các path Hoppy gốc; có sắp lại vị trí cho bố cục.
- Đây là bản dựng hình học 2D; độ bền thực tế còn phụ thuộc tấm bồi, gia cường và chân chống.

## Thông số gửi nhà in
Thành phẩm NGANG 1100 mm × CAO 1600 mm, không tính chân đế rời.
File in chính: 01-PRINT-PDF/02-PRINT-BLEED3mm-CMYK-1100x1600mm.pdf.
In Actual size / 100%, không Fit to page.
PDF bleed: 1106 × 1606 mm; TrimBox đúng 1100 × 1600 mm. Bleed 3 mm cả ngoài viền và vào phần khoét sẽ bỏ.
Dùng 03-CUT-ONLY-1100x1600mm.pdf hoặc SVG cut-only trong bộ V4 để cắt.
- CutContour / magenta: cắt ngoài theo silhouette.
- CutMouth / cyan: khoét bỏ toàn bộ lòng miệng.
- Đường dao là đường tâm; thợ bù dao theo thiết bị/vật liệu.
- Không in màu đường dao lên thành phẩm.
- Không dùng lại file dao V2, vì ô khoét V3/V4 đã thay đổi.
- Nhà in chốt tấm cứng, khung gia cường và chân chống/đế rời phù hợp. Mockup không phải bản kết cấu hoặc chứng nhận độ bền.
- Chốt ICC/RIP và thử màu theo máy/vật liệu. Không tự nhận đây là PDF/X.

## Kích thước ô chụp
Ô khoét tối đa: rộng 640 mm × cao khoảng 893,89 mm.
Đỉnh ô cách sàn 1112,5 mm; đáy ô cách sàn khoảng 218,61 mm.
Vùng vai kiểm tra được: 540 × 300 mm, trong khoảng giữa miệng.
Người lớn vào từ bên hông, ngồi thấp hoặc khom phía sau. Khung cao 160 cm không phải cổng để đứng thẳng bước xuyên.

## Độ nét
PDF CMYK và SVG là vector native, không phóng ảnh mockup để làm file in.
PNG 300 dpi: 12.992 × 18.898 px, RGBA, nền ngoài và lòng miệng trong suốt; PNG là tham chiếu RGB.
Nhà in ưu tiên PDF vector. Preview nhỏ/ảnh trong chat không dùng in.

## Preview
Physical-Material-Mockup-Illustrative.png là mockup vật liệu/đặt tại quán bằng imagegen tích hợp. Một số chi tiết có thể được mô phỏng; file vector là chuẩn để in, không lấy ảnh mockup làm artwork.
Ảnh mockup thể hiện mép tấm, chân đế và bóng đổ, không có người mẫu che ô khoét.
PROMPT-Mockup.md lưu prompt và vai trò ảnh đầu vào.

## Bộ file
01-PRINT-PDF: in trim, in bleed chính và dao cắt riêng.
02-VECTOR-CUT: SVG artwork, layered và cut-only đúng mm.
03-PREVIEWS: PNG 300 dpi, preview, mockup vật liệu.
04-GUIDE: bản kích thước A3, thông số, audit nguồn và QA.
05-SOURCE: scripts để chỉnh tiếp trong workspace.

Kích thước chưa đối chiếu số đo vị trí tại quán. Nhà in cần kiểm tra khoảng đứng và kết cấu thực tế trước gia công.

