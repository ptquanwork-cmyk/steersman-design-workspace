# 16 · Vận hành hằng ngày (Runbook)

Cẩm nang "ai làm gì, khi nào" sau khi hệ thống chạy. In ra dán ở quầy/bếp nếu cần.

---

## 1. Theo vai trò

### Nhân viên bar / phục vụ
- **Đầu ca:** mở **phiên POS**, nhập tiền đầu ca, kiểm tra bia trên tap.
- **Trong ca:** bán qua POS; đơn QR tự vào — chỉ cần làm đồ & xác nhận.
- **Cuối ca:** **đóng phiên POS**, đếm tiền, đối soát chênh lệch, báo quản lý nếu lệch.

### Quản lý quán
- Sáng: liếc **dashboard** ([doc 12](12-staff-dashboard.md)) — doanh thu hôm qua, hàng sắp hết.
- Điều chuyển bia từ kho lạnh ra quầy nếu thiếu ([doc 05](05-inventory.md)).
- Duyệt **RFQ** nguyên liệu Odoo đề xuất ([doc 07](07-purchasing.md)).
- Theo dõi **lead/đơn wholesale**, nhắc sale ([doc 03](03-crm.md)).

### Brewer (người nấu)
- Cập nhật **work order** mẻ đang chạy (Start/Done từng bước).
- Nhập **QC** sau lên men (FG/pH/ABV) ([doc 04](04-brewery-production.md)).
- Khi đóng gói: tạo **lô**, nhập **hạn dùng** + số đo thật.

### Kế toán
- Nhập **vendor bill**, khớp PO + phiếu nhập.
- **Đối soát ngân hàng**; theo dõi công nợ; phát hành **HĐĐT** ([doc 08](08-accounting.md)).

### Chủ quán
- Tối: đọc **báo cáo AI** qua WhatsApp ([doc 13](13-ai-reporting.md)).
- Tuần: xem xu hướng bán, biên lợi nhuận, quyết định nên nấu mẻ gì.

---

## 2. Theo nhịp thời gian

| Nhịp | Việc |
|---|---|
| **Mỗi ca** | Mở/đóng phiên POS, đối soát tiền |
| **Hằng ngày** | Dashboard buổi sáng; báo cáo AI buổi tối; điều chuyển bia ra quầy |
| **Hằng tuần** | Kiểm kê tủ mát quầy; duyệt RFQ; review pipeline wholesale |
| **Mỗi mẻ bia** | Tạo MO → QC → lô + hạn dùng → đóng gói |
| **Hằng tháng** | Đối soát ngân hàng; báo cáo thuế; review giá vốn/biên LN |

---

## 3. Khi có sự cố

| Tình huống | Xử lý nhanh |
|---|---|
| Mất mạng ở quán | POS Odoo có chế độ offline, đồng bộ khi có mạng lại; có menu giấy dự phòng |
| Website không tải được sản phẩm từ Odoo | Đã có **fallback** về `drinks.ts` ([doc 09 §2](09-website.md)) — web không sập |
| `test:connection` đỏ | Theo bảng lỗi [doc 02 §5](02-ket-noi-va-bao-mat.md) |
| Báo cáo AI không gửi | Kiểm tra `ANTHROPIC_API_KEY`/`WHATSAPP_*`; xem log cron |
| Mẻ bia lỗi QC | Quality chặn đóng gói; ghi chú lô; quyết định hủy/hạ cấp |
| Nghi key lộ | Tạo key mới → đổi `.env`/Vercel → xoá key cũ ngay ([doc 02 §4](02-ket-noi-va-bao-mat.md)) |

---

## 4. Bảo trì định kỳ

- **Hằng tháng:** rà soát quyền user; kiểm tra ai còn cần truy cập.
- **Hằng quý:** **xoay API key**; cập nhật module/Odoo trên **staging** trước khi lên production.
- **Sao lưu:** Odoo.sh tự backup; vẫn nên tải bản backup định kỳ giữ ngoài.
- **Tài liệu:** khi đổi quy trình, cập nhật đúng file `docs/` để cả đội theo kịp.

---

## 5. Sức khỏe hệ thống — kiểm tra nhanh

```bash
cd steersman-odoo
npm run test:connection   # kết nối Odoo còn tốt?
npm run explore           # app cài đủ chưa, đối chiếu kế hoạch
```

Hai lệnh này là "đèn báo" nhanh nhất khi nghi ngờ có gì đó sai ở tầng tích hợp.
