# 18 · Ví dụ end-to-end: nấu & đóng gói **Dark Horse**

Đây là một mẻ bia **chạy trọn vòng trong Odoo**, từ nguyên liệu → lên men → lô có hạn
dùng → đóng lon → nhập kho → biết giá vốn. Làm theo từng bước là bạn nắm được toàn bộ
[doc 04 · Sản xuất](04-brewery-production.md) một cách thực tế.

> **Dark Horse** — Brown Ale, ABV 5.5%, IBU 25. Ví dụ dùng **mẻ 200 L → ~600 lon 330ml**.
> Mọi con số nguyên liệu là **ví dụ** — thay bằng công thức thật của brewer.

> ✅ Bật sẵn 2 cài đặt trước khi bắt đầu:
> - **Manufacturing → Settings →** bật **Work Orders** (để dùng công đoạn/tank).
> - **Inventory → Settings →** bật **Lots & Serial Numbers** + **Expiration Dates**.

---

## Tổng quan luồng (2 giai đoạn)

```
GIAI ĐOẠN 1 — NẤU                         GIAI ĐOẠN 2 — ĐÓNG LON
MO1: sản xuất "Dark Horse Bulk" (200 L)   MO2: sản xuất "Dark Horse 330ml" (600 lon)
tiêu thụ: malt, hops, yeast, nước    ──►   tiêu thụ: 198 L bulk + 600 lon rỗng
tạo ra: bulk + LÔ B-DH-... (hạn dùng)      + 600 nắp + 600 nhãn
                                           tạo ra: 600 lon + LÔ C-DH-...
```

---

## Bước 0 · Tạo các sản phẩm cần có

Hiện danh mục **chưa có bia thật** (8 sản phẩm đang có chỉ là Tips/Delivery/Deposit...).
Tạo nhanh khung 4 craft beer:

```bash
cd steersman-odoo && npm run seed:beer    # tạo Dark Horse... (SKU BEER-DRKHRS)
```

Rồi vào Odoo tạo/đặt các sản phẩm sau (**Inventory → Products → New**). Cột "Loại" =
*Track Inventory* (storable); "Lot" = bật tracking By Lots ở tab Inventory.

| Sản phẩm | Vai trò | UoM | Storable | Lot | Mua |
|---|---|---|---|---|---|
| Pale Malt | nguyên liệu | kg | ✓ | tùy | ✓ |
| Munich Malt | nguyên liệu | kg | ✓ | tùy | ✓ |
| Crystal Malt 60L | nguyên liệu | kg | ✓ | tùy | ✓ |
| Chocolate Malt | nguyên liệu | kg | ✓ | tùy | ✓ |
| Hops — Bittering | nguyên liệu | g | ✓ | tùy | ✓ |
| Hops — Aroma | nguyên liệu | g | ✓ | tùy | ✓ |
| English Ale Yeast | nguyên liệu | Unit | ✓ | tùy | ✓ |
| Lon rỗng 330ml | bao bì | Unit | ✓ | – | ✓ |
| Nắp lon | bao bì | Unit | ✓ | – | ✓ |
| Nhãn Dark Horse | bao bì | Unit | ✓ | – | ✓ |
| **Dark Horse — Bulk** | bán thành phẩm | **Lít** | ✓ | **✓ By Lots** | – |
| **Dark Horse 330ml Can** | **thành phẩm** | **Unit** | ✓ | **✓ By Lots** | – (bán ✓) |

> Trên 2 sản phẩm bulk & thành phẩm: đặt **Route = Manufacture** (tab Inventory) để Odoo
> biết chúng được "sản xuất" chứ không phải "mua".

---

## Bước 1 · Đơn vị tính (UoM)

**Inventory → Configuration → Settings →** bật **Units of Measure**. Kiểm tra có sẵn:
**Liter** (nhóm Volume) và **Units**. 330 ml = 0.33 L (ta khai trực tiếp 0.33 L trong BoM,
khỏi tạo UoM ml riêng cho đơn giản).

---

## Bước 2 · Work Centers (công đoạn / tank)

**Manufacturing → Configuration → Work Centers → New**, tạo:

| Work Center | Vai trò | Ghi chú |
|---|---|---|
| Mash Tun | đường hóa | công suất 1 mẻ |
| Boil Kettle | đun sôi | |
| Fermenter FV1 | lên men | mẻ chiếm tank đến khi xong |
| Brite Tank | ổn định/carbonation | |
| Canning Line | đóng lon | |

> Tank lên men là work center → khi FV1 đang bận, mẻ khác không "đặt" được FV1 → bạn thấy
> **lịch tank** ngay trong Odoo.

---

## Bước 3 · BoM 1 — Công thức NẤU (ra bulk)

**Manufacturing → Products → Bills of Materials → New:**

- **Product:** `Dark Horse — Bulk`
- **Quantity:** `200` (Lít) · **BoM Type:** *Manufacture this product*
- **Tab Components** (ví dụ cho 200 L — thay bằng công thức thật):

| Component | Quantity | UoM |
|---|---|---|
| Pale Malt | 38 | kg |
| Munich Malt | 5 | kg |
| Crystal Malt 60L | 4 | kg |
| Chocolate Malt | 1.5 | kg |
| Hops — Bittering | 250 | g |
| Hops — Aroma | 200 | g |
| English Ale Yeast | 1 | Unit |
| Nước (nếu theo dõi) | 260 | L |

- **Tab Operations** (cần đã bật Work Orders) — thêm các bước, gán work center + thời lượng:

| Operation | Work Center | Thời lượng (ví dụ) |
|---|---|---|
| Mash | Mash Tun | 90 phút |
| Boil | Boil Kettle | 90 phút |
| Ferment | Fermenter FV1 | 14 ngày |
| Condition | Brite Tank | 7 ngày |

Lưu BoM.

---

## Bước 4 · Điểm kiểm tra chất lượng (QC)

**Quality → Quality Control Points → New:**

- **Product:** Dark Horse — Bulk · **Operation:** Manufacturing
- **Control Type:** Measure · thêm các phép đo: **FG (gravity)**, **pH**, **ABV** với
  ngưỡng min/max. Khi đóng mẻ, brewer nhập số đo; ngoài ngưỡng Odoo cảnh báo/chặn.

---

## Bước 5 · BoM 2 — Công thức ĐÓNG LON (ra thành phẩm)

Tạo BoM thứ hai, định nghĩa cho **1 lon** (Odoo nhân lên theo số lon sản xuất):

- **Product:** `Dark Horse 330ml Can` · **Quantity:** `1` (Unit) · *Manufacture this product*
- **Components:**

| Component | Quantity | UoM |
|---|---|---|
| Dark Horse — Bulk | 0.33 | L |
| Lon rỗng 330ml | 1 | Unit |
| Nắp lon | 1 | Unit |
| Nhãn Dark Horse | 1 | Unit |

- **Operations:** Canning → Canning Line (vd 0.2 phút/lon).

> Vậy 600 lon sẽ tự tiêu thụ **198 L bulk** + 600 lon + 600 nắp + 600 nhãn.

---

## Bước 6 · Chạy MO 1 — NẤU (trong giao diện)

1. **Manufacturing → Operations → Manufacturing Orders → New.**
2. **Product:** Dark Horse — Bulk · **Quantity:** 200 · chọn BoM 1 → **Confirm**.
   - Odoo **reserve** nguyên liệu (cần đã có tồn — nhập kho qua [Purchase](07-purchasing.md)
     hoặc kiểm kê tay trước).
3. Bấm **Produce/Start** từng work order: Mash → Boil → Ferment → Condition.
4. Sau lên men: nhập **QC** (FG/pH/ABV).
5. Khi xong, **Produce**: Odoo yêu cầu **tạo Lô**:
   - **Lot:** `B-DH-2026-001`
   - **Expiration Date:** ví dụ +9 tháng (best before)
   - (ghi ABV/IBU thực đo vào ghi chú lô)
6. **Mark as Done** → 200 L `Dark Horse — Bulk` (lô B-DH-2026-001) vào kho WIP.

---

## Bước 7 · Chạy MO 2 — ĐÓNG LON

1. Tạo MO mới: **Product:** Dark Horse 330ml Can · **Quantity:** 600 · BoM 2 → **Confirm**.
2. Odoo reserve **198 L bulk** (chọn lô B-DH-2026-001) + 600 lon/nắp/nhãn.
3. **Produce** → tạo **Lô thành phẩm** `C-DH-2026-001` + expiration date.
4. **Mark as Done** → **600 lon Dark Horse 330ml** (lô C-DH-2026-001) vào **kho lạnh thành
   phẩm**, sẵn sàng bán ở [POS](06-pos.md) / [wholesale](10-customer-portal.md).

---

## Bước 8 · Kiểm tra kết quả

- **Tồn kho:** `npm run inspect:products` hoặc Inventory → Products → "Dark Horse 330ml
  Can" thấy **On Hand = 600**.
- **Giá vốn:** Odoo cộng chi phí nguyên liệu (+ công đoạn) → **giá vốn/lít** và **/lon**.
  Mở sản phẩm → tab "Cost". Đây là đầu vào cho biên lợi nhuận trong [báo cáo AI](13-ai-reporting.md).
- **Truy xuất lô:** Inventory → Products → Lot/Serial Numbers → `C-DH-2026-001` →
  **Traceability** thấy nó sinh từ bulk B-DH-2026-001, từ nguyên liệu nào, bán cho ai.

---

## Bước 9 (tùy chọn) · Tạo MO bằng code

Tự động hoá tạo lệnh sản xuất (vd lên lịch nấu theo dự báo):

```ts
import { odoo } from "steersman-odoo";
import { createManufacturingOrder } from "steersman-odoo";

// Tìm id product.product (variant) của bulk
const [bulk] = await odoo.searchRead<{ id: number }>(
  "product.product", [["default_code", "=", "BEER-DRKHRS-BULK"]], { fields: ["id"], limit: 1 });
if (bulk) {
  const moId = await createManufacturingOrder(bulk.id, 200); // 200 L, trạng thái draft
  console.log("Đã tạo MO #", moId);
}
```

→ xem [`src/odoo/models/production.ts`](../src/odoo/models/production.ts).

---

## Mẹo & lưu ý

- **Muốn đơn giản hơn lúc đầu?** Dùng **1 BoM duy nhất** ra thẳng lon (gộp nguyên liệu +
  bao bì), bỏ qua bước bulk. Nâng cấp lên 2 giai đoạn khi sản lượng lớn — [doc 04 §1](04-brewery-production.md).
- **Hao hụt:** 200 L hiếm khi ra đúng 200 L. Ghi nhận hao bằng kiểm kê hoặc đặt sản lượng
  thực tế khi Produce.
- **Keg:** thêm BoM "Dark Horse Keg 20L" (tiêu thụ 20 L bulk + 1 keg) song song BoM lon.
- **FEFO:** đã bật ở [doc 05 §2](05-inventory.md) → bán luôn ưu tiên lô sắp hết hạn.
- **Lặp cho 3 bia còn lại** (Flying Bees, Space Pirate, Hoppy Monster) theo đúng khuôn này.
