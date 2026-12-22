# 08 · Kế toán (Accounting)

**Mục tiêu:** mọi nghiệp vụ (bán POS, bán wholesale, mua nguyên liệu, sản xuất) tự chảy
vào sổ sách đúng chuẩn Việt Nam, ít nhập tay, sẵn sàng quyết toán thuế.

**App Odoo:** `account_accountant` (Enterprise) + `l10n_vn` ·
**Model:** `account.move` (hóa đơn/bút toán), `account.journal` (sổ nhật ký),
`account.tax` (thuế), `account.payment` (thanh toán).

---

## 1. Vì sao để kế toán trong cùng Odoo

Vì bán hàng, kho, mua hàng đã ở Odoo, kế toán **tự sinh bút toán** từ chúng:

```
POS đóng ca        → bút toán doanh thu + thuế (theo ca)
Hóa đơn wholesale  → công nợ phải thu khách
Vendor bill        → công nợ phải trả NCC
Nhập/xuất kho      → giá vốn hàng bán (COGS), giá trị tồn
```

Không còn cảnh xuất Excel từ POS rồi gõ lại vào phần mềm kế toán.

---

## 2. Cấu hình bản địa hóa VN (greenfield)

1. Cài **Accounting** → chọn gói **Vietnam (`l10n_vn`)**: nạp **hệ thống tài khoản theo
   Thông tư 200/133** và thuế VAT.
2. **Accounting → Configuration → Taxes:** kiểm tra VAT **8%/10%** đầu ra/đầu vào đúng.
3. **Journals:** Bán hàng, Mua hàng, Tiền mặt, Ngân hàng (mỗi tài khoản NH một journal).
4. **Kỳ tài khoán & khóa sổ:** đặt năm tài chính, khóa kỳ đã quyết toán.

---

## 3. Hóa đơn điện tử (HĐĐT) — bắt buộc ở VN

Odoo `l10n_vn` cho hóa đơn nội bộ, nhưng **HĐĐT hợp lệ pháp luật** cần kết nối nhà cung
cấp HĐĐT được cấp phép (Viettel SInvoice, VNPT, MISA meInvoice, EasyInvoice...).

- Cách làm: dùng module kết nối HĐĐT (Odoo App Store hoặc đối tác Odoo VN), hoặc gọi API
  nhà cung cấp HĐĐT từ một bước phát hành.
- **Tại sao tách riêng:** quy định HĐĐT thay đổi theo thời gian và theo nhà cung cấp →
  giữ phần này ở module chuyên biệt, đừng tự chế.

> ⚠️ **Lưu ý vì bạn đang ở Odoo Online (SaaS):** SaaS **không cài được module
> third-party** (kể cả module HĐĐT của đối tác VN). Hai đường khả thi:
> 1. Chọn nhà cung cấp HĐĐT tích hợp qua **API ngoài** → phát hành hóa đơn từ lớp tích
>    hợp `steersman-odoo` (đọc `account.move` rồi đẩy sang API HĐĐT), hoặc
> 2. Nếu bắt buộc dùng module HĐĐT cài trong Odoo → cân nhắc chuyển sang **Odoo.sh**
>    (cho phép custom/third-party module).
> Chốt phương án với kế toán/đại lý thuế trước khi phát hành hóa đơn thật.

> 📌 Đây là điểm nên hỏi **kế toán/đại lý thuế** của bạn để chọn nhà cung cấp HĐĐT trước
> khi phát hành hóa đơn thật.

---

## 4. Thuế tiêu thụ đặc biệt (TTĐB) với bia

Bia thuộc diện chịu **thuế TTĐB** ở VN. Cấu hình loại thuế phù hợp và nhờ kế toán xác
nhận cách hạch toán (thường tính ở khâu sản xuất/nhập khẩu). **Không tự suy đoán** — đây
là phần pháp lý, để chuyên môn kế toán chốt; Odoo chỉ là công cụ ghi nhận.

---

## 5. Vận hành

- **Đối soát ngân hàng:** nạp sao kê (hoặc nối bank feed) → Odoo gợi ý khớp.
- **Công nợ:** theo dõi tuổi nợ wholesale; nhắc thu qua [doc 14 · WhatsApp](14-whatsapp-automation.md).
- **Báo cáo:** P&L, Balance Sheet, tờ khai thuế VN có sẵn.

---

## 6. Tích hợp code

```ts
import { odoo } from "steersman-odoo";
// Công nợ phải thu chưa thanh toán (cho dashboard chủ quán)
const congNo = await odoo.searchRead("account.move",
  [["move_type", "=", "out_invoice"], ["payment_state", "in", ["not_paid", "partial"]]],
  { fields: ["name", "partner_id", "amount_residual", "invoice_date_due"], order: "invoice_date_due asc" });
```

Báo cáo AI (doc 13) có thể tóm tắt "công nợ quá hạn", "doanh thu vs chi phí tháng".

---

## 7. Ranh giới trách nhiệm

Hệ thống này **ghi nhận** số liệu chính xác; **quyết toán thuế và tuân thủ** vẫn cần kế
toán có nghiệp vụ ký duyệt. Mục tiêu của Odoo là cho kế toán dữ liệu sạch, real-time.
