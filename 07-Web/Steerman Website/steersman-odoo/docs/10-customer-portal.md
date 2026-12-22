# 10 · Cổng khách hàng (Customer Portal)

**Mục tiêu:** khách **wholesale** (bar, nhà hàng, đại lý) tự đăng nhập xem đơn, hóa đơn,
tình trạng giao hàng và **đặt lại** — giảm việc gọi/nhắn thủ công cho đội sale.

**App Odoo:** `portal` (thường có sẵn) + `sale`/`account` ·
Khách dùng **portal user** (khác nhân viên nội bộ).

---

## 1. Vì sao dùng Portal native của Odoo

Xây cổng B2B tự phục vụ từ đầu (đăng nhập, xem hóa đơn, tải PDF, đặt lại) là cả một dự án.
Odoo có sẵn, **miễn phí về công sức**, và gắn thẳng dữ liệu thật:

```
Khách wholesale đăng nhập Portal
   ├─ Xem báo giá / đơn (sale.order)        — duyệt, ký online
   ├─ Xem & tải hóa đơn (account.move) PDF
   ├─ Theo dõi giao hàng (stock.picking)
   └─ Đặt lại đơn cũ → tạo sale.order mới
```

---

## 2. Cấu hình (greenfield)

1. Với mỗi khách wholesale: mở `res.partner` → **Action → Grant Portal Access**, nhập
   email → Odoo gửi lời mời đặt mật khẩu.
2. **Settings → bật** "Customer Account" cho phép tự đăng ký nếu muốn (cân nhắc duyệt tay
   cho B2B).
3. Giao diện portal mặc định ở `https://<ODOO_URL>/my`.

---

## 3. Nối từ website Next.js

Không cần xây lại giao diện — chỉ cần **một lối vào** từ trang Wholesale:

```tsx
// Trong steersman-site, trang /wholesale: thêm nút
<a href="https://steersman.odoo.com/my" className="cta">
  Đăng nhập đại lý (Wholesale Login)
</a>
```

> Có thể đặt subdomain đẹp hơn (vd `portal.steersmanbrewery.com`) trỏ về Odoo.sh để liền
> mạch thương hiệu. Cấu hình domain trong Odoo.sh → Settings → Domains.

**Tại sao link sang Odoo thay vì nhúng:** dữ liệu tài chính/đơn hàng nhạy cảm + đã có
bảo mật/đăng nhập của Odoo. Tự proxy lại sẽ phải tự lo auth, rủi ro cao, lợi ích thấp.

---

## 4. Trải nghiệm khách B2B điển hình

```
Midway Saigon hết Dark Horse
  → đăng nhập portal → mở đơn tháng trước → "Order Again"
  → điều chỉnh số lượng → gửi
  → Odoo tạo sale.order (draft) → sale duyệt → giao → xuất hóa đơn
  → tất cả tự vào kho + kế toán
```

---

## 5. Lưu ý

- **Bảng giá riêng:** mỗi nhóm khách wholesale có thể gắn **pricelist** riêng → portal
  hiển thị đúng giá của họ.
- **Hạn mức công nợ:** đặt credit limit cho khách; Odoo cảnh báo khi vượt.
- **B2C (Beer Club):** nếu sau này bán lẻ online, dùng `website_sale` (eCommerce) thay vì
  portal B2B — xem [doc 09 mức C](09-website.md).
