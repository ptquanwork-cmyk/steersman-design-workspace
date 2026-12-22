# Steersman Hard Soda Color Studio

Web thử màu nền nhãn hard soda với nhãn vector gốc, mô hình lon 3D, so sánh trước/sau và mô phỏng tủ lạnh.

Production: https://steersman-hard-soda-color-studio.vercel.app

Giao diện mặc định tiếng Anh, có EN/VI. Light/dark mode theo thiết bị hoặc lựa chọn đã lưu. Ánh sáng studio, đèn tủ lạnh và phản chiếu kim loại đã được làm dịu theo feedback. Màu nhãn và artwork gốc không đổi khi chuyển giao diện.

Deploy Vercel từ thư mục `dist`: `vercel deploy --prod --yes`. Project linkage ở `dist/.vercel/project.json` được bỏ qua khi commit.

## Dùng web

- Chọn Peach, Tropical Punch, Mango hoặc Pink Guava.
- Nhập HEX, dùng bảng chọn màu hoặc thử bộ màu gợi ý cho cả 4 vị.
- Xem nhãn 2D đầy đủ, kéo xoay lon 3D, hoặc dùng thanh xoay bằng bàn phím.
- Trong tủ lạnh: chọn nền tối, nền sáng hoặc kệ lẫn sản phẩm khác; LED lạnh, trung tính hoặc ánh vàng; 12 hoặc 24 lon; một vị hoặc cả bộ.
- So sánh 3D trước/sau. Trong tủ lạnh, nút "Xem bộ nhãn gốc" đổi toàn bộ kệ về màu nguồn để đối chiếu.
- Xuất SVG vector 204 × 88 mm, PNG 2400 × 1035 px, ảnh góc nhìn hoặc bảng màu cả bộ. Link chia sẻ chứa đủ 4 mã màu.
- Tự lưu màu trên trình duyệt. Không có API key và không có upload dữ liệu thiết kế khi đổi màu.

## Nguồn và độ chính xác

Nguồn: `New Brochures/Hard Soda_Sticker Label (1).pdf`, 4 trang, ngày sửa 10/08/2026, bản mới nhất tìm thấy trong workspace ngày 25/10/2026. SHA-256 và thông tin từng vị ở `dist/assets/source.json`. Bản PDF gốc được giữ tại `dist/assets/original-labels.pdf`.

Mỗi trang PDF được chuyển thành SVG với toàn bộ glyph và minh họa vector gốc. Mặc định chỉ thay fill của path nền toàn trang. Trình chỉnh nâng cao cho phép đổi từng màu mực gốc hoặc chỉnh HSL cả nhãn. Các màu trùng mã được đổi cùng nhau, bao gồm chữ, hình minh họa và mã vạch. Kiểm tra tự động và SVG tải trực tiếp từ UI xác nhận mọi hình dạng vector, ký tự và bố cục giữ nguyên.

Nhãn 2D thể hiện RGB trực tiếp. 3D dùng cùng artwork làm texture, có ánh sáng và vật liệu giả lập. Thân lon 330 ml dựng theo ảnh `Can size.jpg`, chu vi khớp nhãn 204 mm; chiều cao và vai lon là mô phỏng tham chiếu, không phải CAD từ nhà sản xuất. Bối cảnh tủ dựng 3D. Chai bên cạnh là vật thể mô phỏng không thương hiệu.

Bộ màu được AI đề xuất khi xây dựng công cụ. Web không gọi mô hình AI hoặc vẽ lại artwork. Màu hiển thị, độ bóng và độ tương phản không thay thế việc kiểm tra bản in thực tế trên vật liệu nhãn.

## Chạy tại máy

Yêu cầu Python 3. Tất cả thư viện trình duyệt đã nằm trong `dist/assets/vendor`, nên không cần npm install để chạy web.

```powershell
python -m http.server 4317 --bind 127.0.0.1 --directory dist
```

Mở http://127.0.0.1:4317. Không dùng file:// vì trình duyệt cần tải ES modules và SVG qua HTTP.

Kiểm tra logic và tính toàn vẹn vector: `npm test`. Dependencies npm chỉ dùng khi cập nhật thư viện Three.js vendored.

## Xác minh

- Cả 4 SVG chỉ thay đúng fill nền; SVG xuất giữ kích thước vật lý 204 × 88 mm.
- HEX validation, lưu sai định dạng, khôi phục mặc định, đọc palette từ URL, công thức tương phản.
- Browser: desktop 1440 × 1000, mobile 390 × 844, 4 chế độ xem, palette, nhập HEX sai/đúng, xoay tới mặt sau, tủ 24 lon, đổi nền/ánh sáng, xuất SVG/PNG/ảnh tủ/bảng màu.
- PNG được mở và kiểm tra kích thước; SVG tải từ UI được đối chiếu toàn bộ phần không phải nền với bản gốc.

Three.js 0.186.1, MIT. License được giữ tại `dist/assets/vendor/THREE-LICENSE.txt`.

## Thư viện và chỉnh sắc độ

- 124 bộ phối nền cho cả 4 vị, 216 màu đơn, lọc 6 nhóm phong cách, tạo phối ngẫu nhiên.
- Mọi ô màu đều hiện HEX; màu đơn có RGB; editor có HEX, RGB và HSL.
- HSL nền, HSL từng màu mực gốc, và Hue/Saturation/Lightness tương đối cho cả nhãn.
- Màu mực chỉnh sửa được tự lưu và đi theo link chia sẻ, SVG, PNG, preview 3D/tủ lạnh.
- Xuất CSV đủ 91 mục màu (nền + mực gốc của 4 nhãn).
- Chỉnh màu không thay hình dạng. Khôi phục từng màu, nhãn đang chọn hoặc toàn bộ 4 nhãn.
