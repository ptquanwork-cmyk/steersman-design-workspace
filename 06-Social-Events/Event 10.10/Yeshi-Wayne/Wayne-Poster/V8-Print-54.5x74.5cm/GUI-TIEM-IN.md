# Hướng dẫn in poster Wayne — thiết kế V8 đã duyệt

- Thành phẩm: ngang **54,5 cm × cao 74,5 cm** (545 × 745 mm).
- In màu đầy đủ / full color.
- Cán mờ (matte), không cán bóng.
- In **Actual size / 100%**, không dùng Fit to page.

## Chọn file

- `Wayne-V8-PRINT-54.5x74.5cm.pdf`: trang đúng kích thước thành phẩm 545 × 745 mm.
- `Wayne-V8-PRINT-54.5x74.5cm-BLEED-3mm.pdf`: bản có bleed 3 mm mỗi cạnh; khổ trang 551 × 751 mm. Cắt theo TrimBox để được thành phẩm 545 × 745 mm. Không co cả trang bleed về kích thước thành phẩm.
- `Wayne-V8-PRINT-54.5x74.5cm-300dpi.png`: ảnh lossless 6437 × 8799 px, metadata 300 dpi. PDF là file ưu tiên để giữ kích thước vật lý chính xác.
- `Wayne-V8-PRINT-Preview.png`: ảnh xem nhanh, không dùng làm file in.

## Bảo toàn thiết kế

Toàn bộ V8 được giữ nguyên, không cắt, không vẽ lại, không sửa chữ, nhãn chai, khuôn mặt, màu sắc hay bố cục. Thiết kế gốc có tỷ lệ 4:5; khổ in yêu cầu có tỷ lệ khác. Vì vậy, phần thiết kế được đặt ở kích thước 545 × 681,25 mm, thêm nền cream phía trên và dưới, mỗi bên 31,875 mm (khoảng 3,19 cm).

Phóng ảnh bằng Lanczos3, không dùng AI tái tạo chi tiết. File xuất 300 dpi vẫn giữ mức chi tiết thực tế của bản gốc V8; thông số 300 dpi không đồng nghĩa có thêm chi tiết ảnh mới. Màu RGB/sRGB được giữ theo nguồn; tiệm in chuyển màu theo profile máy in của mình.

`verification.json` ghi lại kiểm tra kích thước trang, TrimBox/bleed, độ phân giải raster và tính toàn vẹn ảnh nhúng. Bản V8 gốc vẫn được giữ riêng.
