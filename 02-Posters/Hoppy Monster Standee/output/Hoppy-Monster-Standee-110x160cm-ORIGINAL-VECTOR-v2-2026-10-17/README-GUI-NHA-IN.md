# Hoppy Monster - bản rộng hơn, dùng feature vector gốc
Ngày 17/10/2026. Bộ này thay cho bản 100 × 160 cm ngày 16/10.

## Thông số gửi nhà in
- Thành phẩm: NGANG 1100 mm × CAO 1600 mm (110 × 160 cm), không tính chân đế rời.
- In đúng tỷ lệ 1:1 / Actual size / 100%. Không Fit to page.
- File in chính: 01-PRINT-PDF/02-PRINT-BLEED3mm-CMYK-1100x1600mm.pdf.
- File PDF có bleed: 1106 × 1606 mm. TrimBox đúng 1100 × 1600 mm. Bleed 3 mm ngoài viền và vào vùng khoét.
- File cắt: 01-PRINT-PDF/03-CUT-ONLY-1100x1600mm.pdf hoặc SVG cut-only cùng tên khổ.
- MAGENTA / CutContour: cắt viền ngoài của nhân vật. Không cắt theo hình chữ nhật của trang.
- CYAN / CutMouth: cắt bỏ toàn bộ lòng miệng. Không giữ một tấm nền đen bên trong.
- Đường dao là tâm dao; nhà in bù dao theo máy/vật liệu. Không in hai màu đường dao lên sản phẩm.
- Vật liệu bồi/tấm cứng, gia cường và chân chống riêng: nhà in chốt để standee đứng ổn định.
- ICC/RIP và màu in vật lý cần nhà in kiểm tra trên thiết bị thực tế. Không tuyên bố đây là PDF/X hoặc profile riêng của một máy.

## Kích thước ô chụp
- Ô khoét rộng tối đa 700 mm × cao tối đa 935 mm (70 × 93,5 cm).
- Đỉnh ô cách sàn 1184 mm; đáy ô cách sàn 249 mm.
- Phần bìa hai bên tại thân giữa dày 125 mm / 12,5 cm mỗi bên; bản trước là 75 mm / 7,5 cm. Đây là bề rộng phần bìa, không chỉ riêng màu xanh.
- Vùng vai kiểm tra được: 560 × 300 mm. Không phải toàn bộ ô là hình chữ nhật vì có răng và đường cong.
- Người lớn vào phía sau từ bên hông, ngồi thấp hoặc khom người để chụp. Khung cao 160 cm không phải cổng bước xuyên đứng thẳng.
- Chưa có số đo vị trí thực tế tại quán. Khổ mới rộng hơn 10 cm so với khổ trước.

## Độ sắc nét
- Ưu tiên PDF vector CMYK để in. Artwork không chứa ảnh raster và không được lấy bằng cách phóng lớn ảnh mockup.
- SVG artwork/layered cũng là vector, màu RGB tham chiếu. Hai layer dao trong SVG layered mặc định ẩn.
- PNG 300 dpi: 12.992 × 18.898 px, RGBA; bên ngoài và lòng miệng trong suốt. PNG là tham chiếu RGB, không có đường dao.
- Preview nhỏ và hình trong chat chỉ để xem nhanh, không dùng in.

## Hoppy gốc được giữ thế nào
Mắt, sừng, mũi và họa tiết zigzag được lấy trực tiếp từ các path trong Hoppy-Original-Vector.svg đã có trong bộ asset của bạn. Các feature dùng phép phóng đồng đều và dịch vị trí; không dùng ảnh AI để vẽ lại mắt/sừng/mũi.
Màu xanh #54b848, vàng #fbe221, tím #3c50a2 và đỏ #d02645 theo vector nguồn. Bản CMYK dùng màu process gần tương ứng; độ khớp màu khi in phụ thuộc ICC/RIP và vật liệu.
Phần miệng lớn và hai má được thích ứng cho khung chụp. Không tuyên bố toàn bộ silhouette là mascot gốc không sửa.
BRAND-SOURCE-AUDIT.json lưu mã băm vector nguồn và các path feature dùng lại.

## Cấu trúc bộ file
01-PRINT-PDF: bản in khổ trim, bản in bleed chính, đường cắt riêng.
02-VECTOR-CUT: SVG artwork, layered và cut-only.
03-PREVIEWS: PNG 300 dpi, preview màu RGB/CMYK và bản kích thước.
04-GUIDE: bản hướng dẫn A3, thông số, audit nguồn và biên bản kiểm tra.
05-SOURCE: nguồn và scripts phục vụ chỉnh tiếp.

## Tin nhắn có thể gửi nhà in
“Em gửi standee Hoppy Monster, thành phẩm ngang 110 cm × cao 160 cm. Nhờ anh/chị in từ PDF vector CMYK ở Actual size / 100%, có bleed 3 mm; cắt viền ngoài và khoét bỏ lòng miệng theo hai đường dao trong file cắt. Vui lòng không in các màu đường dao và giúp em chốt tấm cứng/gia cường, chân chống rời phù hợp.”

