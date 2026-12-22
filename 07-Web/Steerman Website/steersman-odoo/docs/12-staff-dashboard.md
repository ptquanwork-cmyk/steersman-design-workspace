# 12 · Bảng điều khiển nhân viên (Staff Dashboard)

**Mục tiêu:** một màn hình duy nhất cho nhân viên/quản lý thấy ngay tình hình: doanh thu
hôm nay, bia sắp hết, mẻ đang nấu, lead mới — không phải mở 5 app Odoo.

---

## 1. Hai lựa chọn (và nên chọn gì)

| Cách | Ưu | Nhược | Khi nào |
|---|---|---|---|
| **A. Dùng dashboard Odoo** (Spreadsheet/Dashboards Enterprise) | Không code, có sẵn | Giao diện Odoo, ít tùy biến | Quản lý nội bộ, làm ngay |
| **B. Trang Next.js riêng** đọc Odoo qua API | Đẹp, gọn, đúng nhu cầu, mở trên điện thoại | Phải code | Khi muốn màn hình "treo tường" cho staff |

> Khuyến nghị: **bắt đầu A** (dùng ngay), làm **B** khi muốn màn hình đẹp cho quầy/bếp.
> Cả hai đọc cùng dữ liệu Odoo nên không mâu thuẫn.

---

## 2. Cách A — Dashboard trong Odoo

- **Dashboards** app (Enterprise): kéo-thả widget từ POS, Sales, Inventory, MRP.
- **Spreadsheet:** pivot doanh thu theo bia/tuần, công thức trực tiếp trên dữ liệu Odoo.
- Phân quyền: quản lý xem tất cả; nhân viên chỉ xem phần liên quan.

---

## 3. Cách B — Trang Next.js `/staff` (mẫu)

Các hàm dữ liệu đã viết sẵn trong lớp tích hợp:

```ts
// steersman-site/src/app/[locale]/staff/page.tsx  (server component)
import { posSummary, posSalesByProduct } from "../../../../../steersman-odoo/src/odoo/models/reporting.js";
import { lowStock } from "../../../../../steersman-odoo/src/odoo/models/inventory.js";
import { listOpenManufacturingOrders } from "../../../../../steersman-odoo/src/odoo/models/production.js";
import { listPipeline } from "../../../../../steersman-odoo/src/odoo/models/crm.js";

export const dynamic = "force-dynamic"; // luôn số liệu mới

export default async function StaffDashboard() {
  const today = new Date().toISOString().slice(0, 10);
  const tomorrow = new Date(Date.now() + 864e5).toISOString().slice(0, 10);

  const [doanhThu, topMon, sapHet, meDangNau, pipeline] = await Promise.all([
    posSummary({ from: today, to: tomorrow }),
    posSalesByProduct({ from: today, to: tomorrow }),
    lowStock(24),
    listOpenManufacturingOrders(),
    listPipeline(10),
  ]);

  // ...render thẻ: Doanh thu hôm nay, Top món, Bia sắp hết, Mẻ đang nấu, Lead mới
}
```

**Bắt buộc về bảo mật:** trang `/staff` phải **đăng nhập mới vào được** (đây là dữ liệu
nội bộ). Đặt sau auth (middleware/cookie), không để public. Gọi Odoo ở **server** —
không bao giờ ở client.

---

## 4. Gợi ý thẻ hiển thị

- 💰 **Doanh thu hôm nay** + số đơn (POS).
- 🍺 **Top 5 món bán chạy** hôm nay.
- ⚠️ **Bia/nguyên liệu sắp hết** (`lowStock`).
- 🏭 **Mẻ đang nấu** + tank, dự kiến xong.
- 🤝 **Lead wholesale mới** tuần này.
- 📄 **Công nợ quá hạn** (từ [doc 08](08-accounting.md)).

---

## 5. Hiệu năng

- Dùng `Promise.all` gọi song song (như trên).
- Cân nhắc cache ngắn (10–30s) cho màn hình treo tường để đỡ tải Odoo.
- Tất cả truy vấn dùng `read_group` nên nhẹ — xem [`reporting.ts`](../src/odoo/models/reporting.ts).
