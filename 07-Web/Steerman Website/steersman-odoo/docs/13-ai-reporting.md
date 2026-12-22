# 13 · Báo cáo AI (Claude)

**Mục tiêu:** biến số liệu thô trong Odoo thành **báo cáo tiếng người** + **cảnh báo** +
**gợi ý hành động**, gửi tự động cho chủ quán (file `.md`, email, hoặc WhatsApp).

**Thành phần:** lớp tích hợp (lấy số từ Odoo) → **Claude API** (viết báo cáo) → đầu ra.

---

## 1. Vì sao dùng LLM ở đây

Odoo cho **số**; con người cần **ý nghĩa**. Claude giỏi:
- Tóm tắt: "Tuần này doanh thu 42tr (+8% so với tuần trước), Dark Horse dẫn đầu."
- Phát hiện bất thường: "Flying Bees tụt 30%, kiểm tra tồn/giá?"
- Gợi ý: "Hoppy Monster sắp hết + bán chạy → lên lịch nấu mẻ mới."

Đây là việc khó viết bằng if/else, nhưng LLM làm tự nhiên.

---

## 2. Chọn model (đặt trong `.env`: `AI_REPORT_MODEL`)

| Model | ID | Dùng cho |
|---|---|---|
| Haiku 4.5 | `claude-haiku-4-5-20251001` | Cảnh báo ngắn, phân loại nhanh — **rẻ nhất** |
| Sonnet 4.6 | `claude-sonnet-4-6` | **Báo cáo hằng ngày/tuần — cân bằng (mặc định)** |
| Opus 4.8 | `claude-opus-4-8` | Phân tích sâu, dự báo, khuyến nghị chiến lược |

> Lấy `ANTHROPIC_API_KEY` ở <https://console.anthropic.com>. Bắt đầu bằng **Sonnet 4.6**;
> dùng Haiku cho cảnh báo nhỏ để tiết kiệm.

---

## 3. Cách hoạt động

```
cron (hằng ngày 21:00)
  → lấy số từ Odoo: posSummary, posSalesByProduct, lowStock, MO đang chạy...
  → gói thành JSON gọn
  → gọi Claude với system prompt "bạn là trợ lý vận hành nhà máy bia"
  → nhận báo cáo Markdown
  → lưu reports/2026-06-30.md  +  gửi WhatsApp cho chủ (doc 14)
```

**Quan trọng:** lớp tích hợp **tổng hợp số trước** (dùng `read_group`), chỉ gửi **số liệu
đã gói gọn** cho Claude — không gửi dữ liệu thô khổng lồ. Vừa rẻ, vừa nhanh, vừa kín dữ liệu.

---

## 4. Mẫu code (thêm vào `steersman-odoo`)

Tạo `src/ai/report.ts`:

```ts
import { posSummary, posSalesByProduct } from "../odoo/models/reporting.js";
import { lowStock } from "../odoo/models/inventory.js";
import { listOpenManufacturingOrders } from "../odoo/models/production.js";

const MODEL = process.env.AI_REPORT_MODEL ?? "claude-sonnet-4-6";

export async function dailyReport(date: string): Promise<string> {
  const next = new Date(new Date(date).getTime() + 864e5).toISOString().slice(0, 10);
  const [sum, top, low, mos] = await Promise.all([
    posSummary({ from: date, to: next }),
    posSalesByProduct({ from: date, to: next }),
    lowStock(24),
    listOpenManufacturingOrders(),
  ]);

  const data = {
    ngay: date,
    doanhThu: sum,
    topMon: top.slice(0, 8),
    bia_sap_het: low.map((s) => ({ sp: s.product_id[1], con: Math.round(s.available) })),
    me_dang_nau: mos.map((m) => ({ ma: m.name, sp: m.product_id[1], sl: m.product_qty })),
  };

  const res = await fetch("https://api.anthropic.com/v1/messages", {
    method: "POST",
    headers: {
      "x-api-key": process.env.ANTHROPIC_API_KEY ?? "",
      "anthropic-version": "2023-06-01",
      "content-type": "application/json",
    },
    body: JSON.stringify({
      model: MODEL,
      max_tokens: 1200,
      system:
        "Bạn là trợ lý vận hành cho nhà máy craft beer Steersman. " +
        "Viết báo cáo ngắn gọn bằng tiếng Việt, có: (1) tóm tắt doanh thu, " +
        "(2) 3 điểm đáng chú ý, (3) cảnh báo tồn kho, (4) 1-2 gợi ý hành động. " +
        "Dùng Markdown, súc tích, không bịa số ngoài dữ liệu được cấp.",
      messages: [
        { role: "user", content: "Số liệu hôm nay (JSON):\n" + JSON.stringify(data, null, 2) },
      ],
    }),
  });

  const json = (await res.json()) as { content?: Array<{ text?: string }> };
  return json.content?.[0]?.text ?? "(không tạo được báo cáo)";
}
```

Một script `src/scripts/run-daily-report.ts` gọi `dailyReport`, ghi ra `reports/<ngày>.md`,
rồi (tùy chọn) đẩy sang WhatsApp ([doc 14](14-whatsapp-automation.md)).

> Muốn dùng SDK chính thức thay vì `fetch`: cài `@anthropic-ai/sdk`. `fetch` ở trên giữ
> cho zero-dependency, chạy được cả trong cron lẫn Vercel.

---

## 5. Lên lịch chạy

- **Vercel Cron** (nếu để trong `steersman-site`): khai trong `vercel.json` gọi một API
  route bảo vệ bằng secret.
- **Odoo Scheduled Action** kích hoạt webhook.
- **GitHub Actions** chạy `npm run` theo lịch.
- Trong Claude Code: skill `/schedule` tạo routine chạy định kỳ.

Chọn cái nào tùy nơi bạn deploy; nguyên tắc: chạy ở **server tin cậy** có `ANTHROPIC_API_KEY`
+ `ODOO_*`, không ở thiết bị cá nhân.

---

## 6. Ý tưởng báo cáo

- **Hằng ngày:** doanh thu, top món, tồn cảnh báo → WhatsApp chủ quán.
- **Hằng tuần:** xu hướng theo bia, biên lợi nhuận (giá vốn từ [doc 04](04-brewery-production.md)),
  gợi ý nên nấu mẻ gì.
- **Cảnh báo tức thời (Haiku):** "nguyên liệu X dưới định mức", "công nợ Y quá hạn".

---

## 7. An toàn dữ liệu

- Chỉ gửi cho Claude **số liệu tổng hợp** cần cho báo cáo, không gửi PII khách hàng nếu
  không cần.
- `ANTHROPIC_API_KEY` để trong `.env`/biến môi trường, như mọi secret khác (doc 02).
