# 04 · Sản xuất bia (Brewery Production)

Đây là phần "đặc thù craft beer" nhất. **Mục tiêu:** mỗi mẻ bia được nấu theo công thức
chuẩn, truy xuất được nguồn gốc theo lô, biết giá vốn, và tự trừ nguyên liệu khỏi kho.

**App Odoo:** `mrp` (Manufacturing) + `quality_control` (Quality) ·
**Model:** `mrp.bom` (công thức), `mrp.production` (lệnh sản xuất = mẻ),
`stock.lot` (lô), `mrp.workcenter` (công đoạn/tank), `mrp.routing.workcenter` (quy trình).

---

## 1. Mô hình hóa quy trình nấu bia trong Odoo

Một mẻ craft beer đi qua: **Mash → Boil → Ferment → Condition → Package**. Trong Odoo,
cách chuẩn cho nhà máy bia là **2 giai đoạn sản xuất**, vì lý do đơn vị tính (UoM):

```
GIAI ĐOẠN 1 — NẤU (bulk)                GIAI ĐOẠN 2 — ĐÓNG GÓI (units)
┌───────────────────────────┐          ┌────────────────────────────────┐
│ BoM: "Dark Horse — Bulk"  │          │ BoM: "Dark Horse 330ml Can"    │
│ Tiêu thụ: malt, hops,     │  ───►    │ Tiêu thụ: 0.33 L bulk + 1 lon  │
│   yeast, nước, adjunct    │          │   + 1 nhãn + 1 nắp             │
│ Tạo ra: "Dark Horse Bulk" │          │ Tạo ra: "Dark Horse 330ml"     │
│   (đơn vị: Lít)           │          │   (đơn vị: Lon/Unit)           │
└───────────────────────────┘          └────────────────────────────────┘
```

> **Tại sao tách 2 giai đoạn:** bạn **nấu theo lít** nhưng **bán theo lon/keg**. Tách ra
> giúp: (1) một mẻ bulk đóng ra nhiều quy cách (330ml, 500ml, keg 20L); (2) tính giá vốn
> bia gốc tách khỏi chi phí bao bì; (3) tồn kho "bia trong tank" (WIP) thấy rõ ràng.

Quy cách nhỏ hơn (đơn giản hơn) cho lúc mới bắt đầu: **1 BoM duy nhất** tạo thẳng thành
phẩm đóng lon, tiêu thụ luôn cả nguyên liệu + bao bì. Đổi sang mô hình 2 giai đoạn khi
sản lượng lớn. **Bắt đầu đơn giản, nâng cấp sau.**

---

## 2. Đơn vị tính (UoM) — đặt đúng từ đầu

- Nguyên liệu: **kg** (malt, hops, adjunct), **g** (hops nhỏ), **Lít** (nước), **gói/lần**
  (yeast).
- Bia bulk: **Lít**.
- Thành phẩm: **Lon (Unit)**, **Keg 20L/30L/50L**.
- Bật **Units of Measure**: *Inventory → Configuration → Settings → Units of Measure*.

Tạo nhóm UoM cho bia nếu cần quy đổi (vd 1 keg 20L = 20 L bulk). **Tại sao quan trọng:**
sai UoM là sai toàn bộ giá vốn và tồn kho.

---

## 3. Theo lô (Lot tracking) — bắt buộc với bia

Bật cho **mọi thành phẩm bia** và lý tưởng cả nguyên liệu chính:

1. Sản phẩm → tab **Inventory → Tracking = "By Lots"**.
2. Bật *Inventory → Settings → Lots & Serial Numbers* + *Expiration Dates*.

**Mỗi mẻ sản xuất = một lô (`stock.lot`).** Ghi vào lô: ngày nấu, ngày đóng gói, **hạn
sử dụng (best before)**, ABV/IBU đo thực tế, ghi chú men.

**Tại sao:**
- **Truy xuất nguồn gốc & thu hồi:** nếu 1 mẻ có vấn đề, biết chính xác lô nào, đã bán
  cho ai (qua đơn), thu hồi đúng lô.
- **Độ tươi:** craft beer nhạy thời gian. Kết hợp chiến lược xuất kho **FEFO** (hết hạn
  trước, xuất trước) ở [doc 05 · Kho](05-inventory.md).
- **Tuân thủ:** dữ liệu lô + hạn dùng phục vụ ghi nhãn theo quy định VN.

---

## 4. Công đoạn & tank lên men (Work Centers)

Mô hình mỗi thiết bị/khu vực là một **work center**:

- `Mash Tun`, `Boil Kettle`, `Fermenter FV1`, `Fermenter FV2`, `Brite Tank`,
  `Canning Line`.
- Trong **routing** của BoM, gán mỗi bước (operation) vào work center + thời lượng.
- **Lên men** = một operation dài ngày trên một Fermenter. Tank đang bận thì mẻ khác
  không "đặt" được tank đó → bạn thấy **lịch tank** và công suất.

> Đây là cách quản lý "tank nào đang nuôi mẻ nào, đến khi nào trống" mà không cần phần
> mềm brewery chuyên dụng riêng.

---

## 5. Kiểm tra chất lượng (Quality)

App **Quality** cho phép đặt **điểm kiểm tra (Quality Control Point)** gắn vào bước sản
xuất:

- Sau lên men: đo **gravity (FG)**, **pH**, **ABV** → nhập số đo, hệ thống cảnh báo nếu
  ngoài ngưỡng.
- Trước đóng gói: kiểm tra cảm quan, độ trong, carbonation.

**Tại sao trong Odoo thay vì sổ tay:** số đo gắn thẳng vào mẻ/lô → báo cáo AI đọc được,
và lô lỗi bị chặn đóng gói.

---

## 6. Giá vốn (Costing)

- Khai **giá nguyên liệu** (mua qua [doc 07](07-purchasing.md) sẽ tự cập nhật giá).
- Khi hoàn tất mẻ, Odoo cộng chi phí nguyên liệu (+ chi phí công đoạn nếu cấu hình) →
  **giá vốn / lít** và **/lon**.
- Nhờ đó biết **biên lợi nhuận thực** của Dark Horse vs Flying Bees — đầu vào quý giá cho
  báo cáo AI "nên đẩy bán loại nào".

---

## 7. Quy trình một mẻ bia (vận hành)

```
1. Manufacturing → Bills of Materials: đảm bảo có công thức cho loại bia.
2. Manufacturing → Operations → Manufacturing Orders → New.
   - Chọn thành phẩm (vd "Dark Horse Bulk"), nhập số lít, chọn ngày.
3. "Confirm" → Odoo đặt giữ (reserve) nguyên liệu trong kho.
4. Bắt đầu nấu: "Start" từng work order (Mash, Boil...).
5. Lên men: work order Ferment chạy nhiều ngày; nhập QC khi xong.
6. "Produce" → tạo LÔ mới, nhập hạn dùng + số đo ABV/IBU.
7. (2 giai đoạn) Tạo MO đóng gói: tiêu thụ bulk + bao bì → ra thành phẩm lon/keg.
8. Thành phẩm tự vào kho, sẵn sàng bán ở POS / wholesale.
```

---

## 8. Tích hợp code

- Liệt kê mẻ đang chạy, công thức, tạo MO: [`src/odoo/models/production.ts`](../src/odoo/models/production.ts)
  (`listOpenManufacturingOrders`, `listBoms`, `createManufacturingOrder`).
- Script seed 4 craft beer ban đầu: `npm run seed:beer`
  ([`src/scripts/seed-craft-beer.ts`](../src/scripts/seed-craft-beer.ts)) — sau khi chạy,
  vào Odoo bật storable + lot tracking + tạo BoM như trên.
- Dashboard nhà máy (tank nào bận, mẻ nào sắp xong): [doc 12](12-staff-dashboard.md).

---

## 9. Checklist craft beer

- [ ] 4 craft beer + hard sodas đều là sản phẩm storable, tracking **By Lots**.
- [ ] Mỗi loại có BoM (công thức) với đúng nguyên liệu & UoM.
- [ ] Work center cho từng tank lên men.
- [ ] QC point đo FG/pH/ABV sau lên men.
- [ ] Lô ghi hạn dùng → bật FEFO ở kho.
- [ ] Bao bì (lon/nắp/nhãn/keg) là sản phẩm có tồn kho, nằm trong BoM đóng gói.
