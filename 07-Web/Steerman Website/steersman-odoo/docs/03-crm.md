# 03 · CRM

**Mục tiêu:** mọi khách hàng tiềm năng (đặc biệt **wholesale**: bar, nhà hàng, đại lý)
được quản lý trên một pipeline duy nhất, không rơi rớt trong email.

**App Odoo:** `crm` · **Model chính:** `crm.lead` (lead/cơ hội), `res.partner` (danh bạ).

---

## 1. Cấu trúc dữ liệu & tại sao

- **`crm.lead`** là một cơ hội bán hàng. Trường hay dùng:
  `name` (tiêu đề), `partner_name` (tên doanh nghiệp), `contact_name` (người liên hệ),
  `email_from`, `phone`, `city`, `description`, `stage_id` (giai đoạn), `expected_revenue`.
- **Pipeline = chuỗi giai đoạn.** Gợi ý cho Steersman wholesale:

```
Mới → Đã liên hệ → Gửi mẫu/bảng giá → Đàm phán → Chốt (Won) / Mất (Lost)
```

> **Tại sao tách lead khỏi khách hàng (`res.partner`):** lead là *khả năng*; chỉ khi
> chốt mới tạo/đời thành khách hàng thật để xuất đơn. Tránh làm bẩn danh bạ bằng những
> liên hệ chưa mua gì.

---

## 2. Cấu hình (greenfield)

1. Mở app **CRM → Configuration → Stages**: tạo các giai đoạn ở trên.
2. **Configuration → Sales Teams**: tạo team *Wholesale* (gán sale phụ trách).
3. (Tùy chọn) **Lead Generation**: bật "Leads" để có bước lead trước opportunity nếu
   muốn lọc trước.
4. Phân loại khách bằng **Tags**: `Bar`, `Nhà hàng`, `Đại lý`, `Khách lẻ`.

---

## 3. Tích hợp: form Wholesale website → CRM

Website đã có sẵn API nhận lead: [`steersman-site/src/app/api/leads/route.ts`](../../steersman-site/src/app/api/leads/route.ts)
gọi `deliverLead()` trong [`steersman-site/src/lib/leads.ts`](../../steersman-site/src/lib/leads.ts)
(hiện gửi email + Google Sheet).

**Việc cần thêm:** thêm Odoo làm một đích đến nữa. Trong `deliverLead`, thêm:

```ts
// steersman-site/src/lib/leads.ts  (thêm 1 đích đến)
import { createWholesaleLead } from "../../steersman-odoo/src/odoo/models/crm.js";

async function sendToOdoo(lead: Lead): Promise<boolean> {
  if (lead.type !== "wholesale") return false;   // chỉ wholesale vào CRM
  try {
    await createWholesaleLead({
      businessName: lead.businessName,
      contactName: lead.contactName,
      email: lead.email,
      phone: lead.phone,
      location: lead.location,
      products: lead.products,
      estimatedVolume: lead.estimatedVolume,
      notes: lead.notes,
      locale: lead.locale,
    });
    return true;
  } catch (e) {
    console.error("[leads] Odoo CRM failed", e);
    return false;
  }
}
```

rồi thêm `sendToOdoo(lead)` vào `Promise.all([...])` hiện có. Triết lý "**ít nhất một
đích nhận là thành công**" của bạn được giữ nguyên — nếu Odoo lỗi, email/Sheet vẫn cứu.

> Hàm `createWholesaleLead` đã viết sẵn ở
> [`src/odoo/models/crm.ts`](../src/odoo/models/crm.ts) — nó map đúng các field của
> `WholesaleLead` (định nghĩa trong `leads.ts` của bạn) sang `crm.lead`.

**Lưu ý môi trường:** API route chạy `runtime = "nodejs"` (đã đặt sẵn) nên `fetch`/JSON-RPC
hoạt động. Đặt biến `ODOO_*` trong *Vercel → Environment Variables* (xem [doc 02 §4](02-ket-noi-va-bao-mat.md)).

---

## 4. Vận hành hằng ngày

- Sale mở **CRM → My Pipeline**, kéo-thả cơ hội qua các giai đoạn.
- Mỗi cơ hội: ghi log cuộc gọi, đặt **Activity** (việc cần làm: gọi lại, gửi mẫu).
- Chốt deal → nút **"New Quotation"** tạo `sale.order` (sang [doc 07/Sales] & đơn wholesale).
- Beer Club lead (`type="club"` từ website) **không** vào pipeline bán hàng; nên đưa vào
  **danh sách email marketing** (Email Marketing app) hoặc tag riêng — đừng trộn với
  cơ hội wholesale.

---

## 5. Báo cáo

- CRM có sẵn báo cáo tỉ lệ thắng, doanh thu kỳ vọng theo giai đoạn.
- Báo cáo AI (doc 13) có thể đọc `crm.lead` để tóm tắt "tuần này có X lead wholesale
  mới, Y đang đàm phán" gửi cho chủ qua WhatsApp.
