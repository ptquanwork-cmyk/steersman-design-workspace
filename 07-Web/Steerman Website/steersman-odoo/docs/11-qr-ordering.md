# 11 · Đặt món QR (QR Ordering)

**Mục tiêu:** khách tại taproom quét QR trên bàn → xem menu → gọi món → (tùy chọn) trả
tiền, đơn chạy thẳng vào POS và xuống bar/bếp.

**App Odoo:** `pos_self_order` (POS Self-Order, Enterprise) — chạy trên nền POS ([doc 06](06-pos.md)).

---

## 1. Vì sao dùng POS Self-Order native (không tự xây)

Bạn ở Odoo.sh Enterprise → có sẵn **Self-Order**. Nó cho:
- Menu QR theo **bàn** (mỗi bàn một mã).
- Đơn khách tự đặt vào **đúng `pos.session`** → **tự trừ kho** + vào doanh thu như mọi đơn POS.
- Tùy chọn: chỉ xem menu / đặt món gọi nhân viên / đặt + thanh toán online.

> **Tại sao không tự code QR menu bằng Next.js (ngay từ đầu):** Self-Order đã khép kín
> với POS, kho, kế toán, in bill bar/bếp. Tự xây = phải tự nối lại tất cả. Chỉ tự xây khi
> cần trải nghiệm rất đặc thù (mức nâng cao §4).

---

## 2. Cấu hình (greenfield)

1. **Point of Sale → Configuration → Settings → bật "Self-Order"** (và "QR menu").
2. Khai **bàn** (Floor & Tables) cho taproom.
3. Odoo sinh **mã QR cho từng bàn** → in dán lên bàn.
4. Chọn chế độ: *Menu only* / *Order* / *Order + Pay*. Bật phương thức thanh toán online
   (thẻ/VietQR) nếu muốn khách tự trả.
5. Đặt **menu hiển thị**: ảnh món, mô tả song ngữ, nhóm (Bia/Hard Soda/Đồ ăn).

---

## 3. Luồng vận hành

```
Khách quét QR bàn 5
  → mở web menu (Odoo) → chọn 2 Dark Horse + 1 khoai chiên
  → gửi → đơn vào pos.session đang mở, gắn bàn 5
  → bar nhận in phiếu, làm đồ
  → khách trả tại quầy hoặc tự trả online
  → trừ kho + doanh thu như đơn POS thường
```

---

## 4. (Nâng cao, tùy chọn) QR menu mang thương hiệu bằng Next.js

Nếu muốn menu QR trông hệt website (font Bronco, màu thương hiệu), có thể tự dựng trang
`/{locale}/order/[table]` trong `steersman-site`, đọc món từ Odoo và **tạo `pos.order`**
qua API. Đây là việc lớn hơn — **chỉ làm sau** khi Self-Order native đã chạy ổn và bạn
thật sự cần khác biệt. Bắt đầu bằng native.

---

## 5. Lưu ý

- **Đồ uống có cồn:** thêm bước xác nhận tuổi trên menu QR (nhắc 18+), nhân viên vẫn kiểm
  tra khi giao.
- **Mạng quán:** Self-Order cần wifi/4G ổn cho khách; có sẵn poster menu giấy dự phòng.
- **Giờ phục vụ:** ẩn món hết (đồng bộ tồn) để khách không đặt món không có.
