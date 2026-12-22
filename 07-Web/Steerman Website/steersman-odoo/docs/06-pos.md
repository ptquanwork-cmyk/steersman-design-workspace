# 06 · POS (Point of Sale — bán tại Taproom)

**Mục tiêu:** bán bia/đồ ăn/merch tại quán nhanh gọn, tự trừ kho, tự vào sổ kế toán.

**App Odoo:** `point_of_sale` · **Model:** `pos.config` (quầy/điểm bán),
`pos.session` (phiên/ca bán), `pos.order` + `pos.order.line` (đơn & dòng đơn).

---

## 1. Khái niệm & tại sao

- **`pos.config`** = một điểm bán (vd "Taproom Saigon — Quầy 1"). Mỗi chi nhánh/quầy một
  config.
- **`pos.session`** = một **ca bán**. Mở ca đầu giờ, đóng ca cuối giờ → Odoo chốt tiền
  mặt, tổng hợp doanh thu, tạo bút toán kế toán cho cả ca.

> **Tại sao theo phiên/ca:** đối soát tiền cuối ca minh bạch (tiền mặt đếm thực tế vs hệ
> thống), và kế toán nhận đúng một bút toán tổng/ca thay vì hàng trăm bút toán lẻ.

---

## 2. Cấu hình (greenfield)

1. **Point of Sale → Configuration → Settings**:
   - Gắn **kho** nguồn (Taproom Saigon) để bán là trừ đúng vị trí.
   - Bật phương thức thanh toán: Tiền mặt, Thẻ, **chuyển khoản/QR ngân hàng** (phổ biến ở VN).
   - Bật **thuế** mặc định (VAT) để giá đã gồm thuế đúng quy định.
2. Tạo **product** cho mọi thứ bán tại quầy: bia theo ly/pint, flight nếm thử, đồ ăn,
   merch. Đặt **POS Category** (Bia / Hard Soda / Đồ ăn / Merch) để bấm nhanh.
3. Gán **giá** (có thể khác giá wholesale nhờ **pricelist** riêng cho taproom).

---

## 3. Liên kết với các mảng khác (sức mạnh thật sự)

```
Bán 1 pint Dark Horse ở POS
   ├─► trừ stock.quant tại "Taproom Saigon" theo lô FEFO     (Kho · doc 05)
   ├─► ghi pos.order.line                                    (dữ liệu cho báo cáo)
   └─► đóng ca → account.move (doanh thu + thuế)             (Kế toán · doc 08)
```

Bán bia ở quầy cũng **giảm tồn thành phẩm** do [sản xuất](04-brewery-production.md) tạo ra
→ vòng tròn khép kín nguyên liệu → mẻ → lon → bán.

---

## 4. Nhiều quầy / nhiều chi nhánh

- Mỗi chi nhánh: một `pos.config` + một vị trí kho riêng.
- Báo cáo gộp hoặc tách theo từng điểm bán đều được.
- Hard soda **Taproom Exclusive** (Yuzu Lemon) và **Hop Water** (chỉ menu quán) → chỉ thêm
  vào POS, **không** đưa vào danh mục phân phối wholesale.

---

## 5. Tích hợp code (báo cáo)

Số liệu bán tại quầy phục vụ dashboard & AI:

```ts
import { posSummary, posSalesByProduct } from "steersman-odoo";

const range = { from: "2026-06-30", to: "2026-07-01" };  // [from, to)
const tong = await posSummary(range);                      // { orders, revenue }
const topMon = await posSalesByProduct(range);             // xếp theo doanh thu giảm dần
```

→ [`src/odoo/models/reporting.ts`](../src/odoo/models/reporting.ts). Dùng cho
[doc 12 · Staff dashboard](12-staff-dashboard.md) và [doc 13 · AI](13-ai-reporting.md).

---

## 6. Vận hành hằng ngày

- Đầu ca: **mở phiên POS**, nhập tiền đầu ca.
- Trong ca: bán hàng; đổi/hủy món có kiểm soát quyền.
- Cuối ca: **đóng phiên**, đếm tiền mặt, đối soát, Odoo chốt sổ.
- QR đặt món tại bàn chạy chung hệ POS này — xem [doc 11](11-qr-ordering.md).

---

## 7. Lưu ý VN / craft beer

- **Bán cồn:** đảm bảo quy trình từ chối khách dưới 18 (nhắc nhở nhân viên; website đã có
  age gate, quán cần quy trình tương ứng).
- **Hóa đơn:** nếu khách cần hóa đơn VAT, POS Odoo xuất được; nối HĐĐT ở [doc 08](08-accounting.md).
- **Happy hour / khuyến mãi:** dùng pricelist theo giờ thay vì sửa giá tay.
