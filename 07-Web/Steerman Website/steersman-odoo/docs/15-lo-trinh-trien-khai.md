# 15 · Lộ trình triển khai (theo pha)

Đừng bật cả 12 mảng cùng lúc — sẽ ngợp và dễ sai dữ liệu. Triển khai theo **pha**, mỗi
pha chạy được và tạo giá trị ngay. Mốc thời gian là gợi ý, tùy nguồn lực của bạn.

> Nguyên tắc xuyên suốt: **làm trên `staging` trước**, chạy ổn rồi mới lên `production`
> ([doc 00 §6](00-tong-quan-kien-truc.md)). Mỗi pha: cấu hình Odoo → nối code → kiểm thử →
> đào tạo người dùng.

---

## Pha 0 — Nền tảng (Tuần 1)

**Mục tiêu:** Odoo sống, kết nối được bằng key.

- [ ] Tạo project Odoo.sh (Enterprise), 3 nhánh ([doc 01](01-cai-dat-odoo-sh.md)).
- [ ] Lập công ty Steersman: VND, múi giờ, tiếng Việt, logo.
- [ ] Tạo user `api@steersman-brewery.com` + **API key mới** (xoá key đã lộ).
- [ ] Điền `.env`, `npm run test:connection` → ✅ ([doc 02](02-ket-noi-va-bao-mat.md)).

**Xong pha:** `test:connection` xanh.

---

## Pha 1 — Bán hàng & Khách (Tuần 2–3)

**Mục tiêu:** quản lý khách + lead, có danh mục sản phẩm.

- [ ] Cài **CRM, Sales, Inventory**.
- [ ] `npm run seed:beer` → bật storable + lot tracking cho sản phẩm ([doc 04](04-brewery-production.md)).
- [ ] Dựng pipeline wholesale + nhập khách hiện có (Midway, Roadhouse...) ([doc 03](03-crm.md)).
- [ ] Nối form Wholesale website → CRM (`createWholesaleLead`) ([doc 03 §3](03-crm.md)).

**Xong pha:** lead website rơi vào pipeline Odoo; có danh mục sản phẩm.

---

## Pha 2 — Quán & Kho (Tuần 4–5)

**Mục tiêu:** bán tại taproom, tồn kho chính xác.

- [ ] Cài **Point of Sale**; cấu hình quầy + phương thức thanh toán (gồm VietQR).
- [ ] Lập vị trí kho + định mức đặt lại + FEFO ([doc 05](05-inventory.md)).
- [ ] Chạy thử ca POS, đối soát cuối ca ([doc 06](06-pos.md)).

**Xong pha:** bán ở quầy tự trừ kho; thấy hàng sắp hết.

---

## Pha 3 — Sản xuất & Mua hàng (Tuần 6–8)

**Mục tiêu:** nấu bia có công thức, truy xuất lô, tự đề xuất mua.

- [ ] Cài **Manufacturing (+ Quality)** và **Purchase**.
- [ ] Khai BoM cho 4 craft beer + work center (tank) + QC point ([doc 04](04-brewery-production.md)).
- [ ] Khai NCC + giá mua + định mức → RFQ tự động ([doc 07](07-purchasing.md)).
- [ ] Chạy thử 1 mẻ end-to-end: nấu → lô → đóng gói → vào kho.

**Xong pha:** một mẻ bia chạy trọn vòng, biết giá vốn.

---

## Pha 4 — Kế toán (Tuần 9–10)

**Mục tiêu:** sổ sách tự động, sẵn cho thuế VN.

- [ ] Cài **Accounting + l10n_vn**; cấu hình thuế, journal ([doc 08](08-accounting.md)).
- [ ] Chốt nhà cung cấp **HĐĐT** với kế toán.
- [ ] Đối chiếu: POS/đơn/mua tự sinh bút toán đúng.

**Xong pha:** kế toán làm việc trên dữ liệu real-time.

---

## Pha 5 — Tự phục vụ (Tuần 11–12)

**Mục tiêu:** khách tự tương tác.

- [ ] Bật **POS Self-Order (QR)** theo bàn ([doc 11](11-qr-ordering.md)).
- [ ] Cấp **Portal** cho khách wholesale + link từ trang Wholesale ([doc 10](10-customer-portal.md)).
- [ ] (Tùy chọn) đồng bộ sản phẩm Odoo → website ([doc 09 mức B](09-website.md)).

**Xong pha:** khách đặt QR tại bàn; đại lý tự xem/đặt lại.

---

## Pha 6 — Trí tuệ & Tự động hóa (Tuần 13+)

**Mục tiêu:** hệ thống tự báo cáo và nhắc việc.

- [ ] Staff dashboard ([doc 12](12-staff-dashboard.md)).
- [ ] Báo cáo AI hằng ngày bằng Claude ([doc 13](13-ai-reporting.md)).
- [ ] WhatsApp: template giao dịch (A) + báo cáo/cảnh báo (B) ([doc 14](14-whatsapp-automation.md)).

**Xong pha:** mỗi tối chủ quán nhận báo cáo qua WhatsApp; cảnh báo tự bắn.

---

## Bảng phụ thuộc (cái gì cần cái gì)

```
Pha 0 (kết nối)
  └─► Pha 1 (CRM/Sales/Inventory)
        ├─► Pha 2 (POS/Kho)
        │     └─► Pha 5 (QR/Portal)
        └─► Pha 3 (Sản xuất/Mua)
              └─► Pha 4 (Kế toán)
                    └─► Pha 6 (Dashboard/AI/WhatsApp)  ← cần dữ liệu các pha trước
```

AI/WhatsApp để **cuối cùng** vì chúng chỉ hữu ích khi đã có dữ liệu thật chảy qua POS,
kho, sản xuất.
