# 05 · Kho (Inventory)

**Mục tiêu:** luôn biết *cái gì, bao nhiêu, ở đâu, còn tươi không* — từ malt trong kho
nguyên liệu đến lon bia trong tủ mát taproom.

**App Odoo:** `stock` · **Model:** `stock.quant` (tồn thực tế), `stock.location` (vị trí),
`stock.lot` (lô), `stock.picking` (phiếu xuất/nhập), `stock.warehouse` (kho).

---

## 1. Cấu trúc kho & vị trí (tại sao nhiều vị trí)

Tồn kho ở Odoo gắn với **vị trí (location)**, không chỉ "một con số". Gợi ý cho Steersman:

```
Steersman (Warehouse)
├── Kho nguyên liệu      (malt, hops, yeast, bao bì)
├── Brewhouse / Tanks    (WIP — bia đang lên men, theo tank)
├── Kho lạnh thành phẩm  (lon/keg đã đóng)
├── Taproom Saigon       (hàng bán tại quầy)
└── Taproom Da Nang      (nếu có chi nhánh 2)
```

**Tại sao tách vị trí:** để biết bia ở **quầy** sắp hết trong khi **kho lạnh** vẫn còn →
chỉ cần điều chuyển nội bộ, không nhầm là hết hàng. Cũng tách được tồn của từng chi nhánh.

---

## 2. Theo lô + hạn dùng + FEFO

- Mỗi mẻ bia là một **lô** (từ [doc 04](04-brewery-production.md)) có **hạn dùng**.
- Đặt chiến lược lấy hàng = **FEFO** (First Expiry, First Out):
  *Inventory → Configuration → Warehouses/Locations*, hoặc theo product category đặt
  **Removal Strategy = FEFO**.

> **Tại sao FEFO chứ không FIFO:** với bia, cái vào trước chưa chắc hết hạn trước (mẻ nấu
> sau có thể hạn ngắn hơn). FEFO luôn đẩy lô **sắp hết hạn** ra bán trước → giảm bia quá
> đát, giữ độ tươi.

---

## 3. Định mức đặt lại (Reordering Rules)

Cho nguyên liệu & bao bì, đặt **min/max**:

- Ví dụ malt Pilsner: min 50kg, max 200kg. Khi tồn < 50kg, Odoo tự tạo **đề nghị mua**
  (RFQ) — nối sang [doc 07 · Mua hàng](07-purchasing.md).
- Bật chạy tự động: *Inventory → Operations → Run Scheduler* (hoặc cron của Odoo).

**Tại sao:** không bao giờ "đang nấu thì hết hops". Hệ thống nhắc mua trước.

---

## 4. Điều chuyển & kiểm kê

- **Điều chuyển nội bộ** (Internal Transfer): chuyển bia từ kho lạnh ra quầy taproom.
- **Kiểm kê (Inventory Adjustment):** đếm thực tế định kỳ, Odoo ghi chênh lệch (vd bia
  hỏng, hao hụt, dùng nội bộ/nếm thử).

---

## 5. Tích hợp code

- Tồn theo sản phẩm (tổng các kho nội bộ): `stockByProduct()`
- Cảnh báo sắp hết: `lowStock(threshold)`
  → [`src/odoo/models/inventory.ts`](../src/odoo/models/inventory.ts).

```ts
import { lowStock } from "steersman-odoo";
const canhBao = await lowStock(24);   // sản phẩm còn < 24 đơn vị khả dụng
// dùng cho: cảnh báo WhatsApp cho purchasing, thẻ "Low stock" trên staff dashboard
```

Hai hàm này dùng `read_group` để **Odoo tự cộng tồn**, không kéo từng quant về client →
nhanh và nhẹ.

---

## 6. Vận hành hằng ngày

- Nhập nguyên liệu mua về: xác nhận **phiếu nhập** từ đơn mua (tự động khi nhận hàng).
- Đầu ca taproom: điều chuyển bia ra quầy nếu thiếu.
- Cuối tuần: kiểm kê nhanh tủ mát quầy.
- Theo dõi thẻ **Reordering** để duyệt RFQ nguyên liệu.

---

## 7. Lưu ý craft beer

- **Keg là tài sản quay vòng:** quản lý keg rỗng/đầy bằng lô hoặc serial để biết keg
  đang ở quán đối tác nào, thu hồi đúng.
- **CO₂, hóa chất vệ sinh** cũng nên là sản phẩm có định mức đặt lại — hết giữa chừng rất
  phiền.
- Đồng bộ tồn → website/menu: xem [doc 09](09-website.md) (ẩn bia hết hàng khỏi menu).
