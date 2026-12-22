# 07 · Mua hàng (Purchasing)

**Mục tiêu:** mua nguyên liệu & bao bì đúng lúc, đúng giá, không bao giờ thiếu giữa mẻ;
chi phí mua tự cập nhật giá vốn và tự vào kế toán.

**App Odoo:** `purchase` · **Model:** `res.partner` (NCC), `purchase.order` (đơn mua/RFQ),
`account.move` (hóa đơn NCC).

---

## 1. Luồng & tại sao

```
Định mức kho chạm ngưỡng  (doc 05)
   → Odoo đề xuất RFQ (yêu cầu báo giá)
   → Gửi NCC → nhận giá → xác nhận thành Purchase Order
   → Nhận hàng (phiếu nhập kho, tự cộng tồn + cập nhật giá vốn)
   → Hóa đơn NCC (vendor bill) → vào sổ kế toán (doc 08)
```

> **Tại sao nối định mức → mua tự động:** sản xuất craft beer phụ thuộc nguyên liệu theo
> mùa/nhập khẩu (hops, malt). Hệ thống nhắc mua sớm tránh "đang lên kế hoạch nấu thì hết
> nguyên liệu".

---

## 2. Cấu hình (greenfield)

1. Tạo **nhà cung cấp** (NCC) trong danh bạ: malt, hops, men, lon/nắp/nhãn, CO₂, đồ ăn.
2. Trên mỗi **sản phẩm nguyên liệu**, tab **Purchase**: thêm NCC + **giá mua** + thời
   gian giao (lead time). Odoo dùng dữ liệu này khi đề xuất mua.
3. Đặt **Reordering Rules** (min/max) cho nguyên liệu — [doc 05 §3](05-inventory.md).
4. **Purchase → Configuration → Settings:** bật cảnh báo, quy tắc duyệt nếu đơn lớn.

---

## 3. Vận hành

- **Purchase → Run Scheduler** (hoặc cron Odoo) sinh RFQ từ định mức.
- Duyệt RFQ → gửi NCC → xác nhận PO.
- Khi hàng về: xác nhận **Receipt** ở Inventory → tồn tăng, sẵn cho sản xuất.
- Kế toán nhập **vendor bill** đối chiếu PO + phiếu nhập (khớp 3 bên: đơn–nhận–hóa đơn).

---

## 4. Tích hợp code

Lớp tích hợp tập trung vào web/AI nên Purchasing chủ yếu vận hành trong Odoo. Vẫn đọc
được cho báo cáo:

```ts
import { odoo } from "steersman-odoo";
const rfqDangCho = await odoo.searchRead("purchase.order",
  [["state", "in", ["draft", "sent"]]],
  { fields: ["name", "partner_id", "amount_total", "date_order"], order: "date_order desc" });
```

→ báo cáo AI có thể nhắc "có N RFQ chưa duyệt", hoặc cảnh báo nguyên liệu sắp hết qua
WhatsApp cho người phụ trách mua.

---

## 5. Lưu ý

- **Nhập khẩu:** hops/malt nhập khẩu có thuế nhập + phí vận chuyển → dùng **Landed Costs**
  để phân bổ vào giá vốn cho chính xác.
- **NCC giá theo bậc số lượng:** khai nhiều dòng giá để Odoo chọn đúng theo lượng mua.
