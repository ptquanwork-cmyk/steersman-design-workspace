# 14 · Tự động hóa WhatsApp

**Mục tiêu:** dùng WhatsApp cho 2 việc — **giao dịch** (xác nhận đơn, nhắc công nợ, gửi
báo cáo) và **hội thoại** (khách hỏi/đặt, chatbot trả lời).

**Hai con đường** (dùng cả hai, mỗi cái cho việc của nó):

| | A. WhatsApp native Odoo | B. WhatsApp Cloud API + Claude |
|---|---|---|
| Có sẵn? | ✅ Enterprise (`whatsapp`) | Tự nối qua Meta |
| Mạnh ở | Mẫu giao dịch gắn dữ liệu Odoo | Chatbot hội thoại tự do |
| Việc | Xác nhận đơn, nhắc hóa đơn, marketing | Hỏi-đáp, đặt món, gợi ý bia |

---

## 1. Con đường A — WhatsApp native trong Odoo (làm trước)

Bạn ở Odoo.sh Enterprise nên có module **WhatsApp** sẵn.

**Cấu hình** (trong Odoo, không cần code):
1. Tạo **Meta WhatsApp Business App** + số điện thoại doanh nghiệp đã xác minh.
2. Odoo: *Settings → WhatsApp*: nhập **App ID, App Secret, Phone Number ID, Token**,
   cấu hình webhook theo hướng dẫn Odoo.
3. Tạo **WhatsApp Templates** (Meta phải duyệt mẫu) cho:
   - Xác nhận đơn wholesale.
   - Nhắc thanh toán hóa đơn quá hạn.
   - Thông báo khuyến mãi/sự kiện (vd BBQ & Brews Fest).

**Tại sao native cho giao dịch:** mẫu gắn thẳng biến từ `sale.order`/`account.move` →
gửi đúng số liệu, log vào hồ sơ khách trong Odoo, không cần tự code.

> Lưu ý Meta: tin nhắn **chủ động** (ngoài cửa sổ 24h) phải dùng **template đã duyệt**.

---

## 2. Con đường B — Chatbot Cloud API + Claude (nâng cao)

Cho hội thoại tự do (khách nhắn "còn Dark Horse không?", "đặt 2 thùng giao quận 1").

```
Khách nhắn WhatsApp
  → Meta gọi webhook  (một API route, vd trong steersman-site)
  → đọc tồn/giá/đơn từ Odoo (lớp tích hợp)
  → Claude soạn câu trả lời (có thể tạo lead/đơn nháp trong Odoo)
  → gửi lại qua WhatsApp Cloud API
```

Biến môi trường (đã có trong `.env.example`): `WHATSAPP_PHONE_NUMBER_ID`,
`WHATSAPP_ACCESS_TOKEN`, `WHATSAPP_VERIFY_TOKEN`, `WHATSAPP_OWNER_NUMBER`.

**Mẫu webhook xác minh + nhận tin (Next.js API route):**

```ts
// steersman-site/src/app/api/whatsapp/route.ts
export const runtime = "nodejs";

// Meta gọi GET để xác minh webhook
export function GET(req: Request) {
  const url = new URL(req.url);
  const mode = url.searchParams.get("hub.mode");
  const token = url.searchParams.get("hub.verify_token");
  const challenge = url.searchParams.get("hub.challenge");
  if (mode === "subscribe" && token === process.env.WHATSAPP_VERIFY_TOKEN) {
    return new Response(challenge ?? "", { status: 200 });
  }
  return new Response("forbidden", { status: 403 });
}

// Meta POST tin nhắn đến
export async function POST(req: Request) {
  const body = await req.json();
  // 1) parse tin nhắn khách
  // 2) lấy ngữ cảnh từ Odoo (tồn/giá/đơn) qua lớp tích hợp
  // 3) gọi Claude soạn trả lời (xem doc 13 cách gọi /v1/messages)
  // 4) gửi trả lời qua Cloud API:
  //    POST https://graph.facebook.com/v21.0/<PHONE_NUMBER_ID>/messages
  //    Authorization: Bearer <WHATSAPP_ACCESS_TOKEN>
  return Response.json({ ok: true });
}
```

**Hàm gửi tin chủ động** (dùng cho báo cáo AI hằng ngày tới chủ quán):

```ts
export async function sendWhatsApp(to: string, text: string) {
  const id = process.env.WHATSAPP_PHONE_NUMBER_ID;
  const res = await fetch(`https://graph.facebook.com/v21.0/${id}/messages`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${process.env.WHATSAPP_ACCESS_TOKEN}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      messaging_product: "whatsapp",
      to,                       // E.164, vd "84901234567"
      type: "text",
      text: { body: text },
    }),
  });
  return res.ok;
}
```

> Nhắc lại quy tắc 24h của Meta: gửi chủ động tới khách phải dùng template duyệt sẵn; gửi
> cho **chính chủ quán** (đã opt-in, chủ động chat lại) thì linh hoạt hơn — phù hợp để
> đẩy **báo cáo AI** hằng ngày.

---

## 3. Các tự động hóa nên bật

| Tự động hóa | Đường | Kích hoạt |
|---|---|---|
| Xác nhận đơn wholesale | A (template) | Khi `sale.order` xác nhận |
| Nhắc hóa đơn quá hạn | A (template) | Cron đọc `account.move` quá hạn |
| Khuyến mãi/sự kiện | A (template) | Thủ công/lịch |
| **Báo cáo AI hằng ngày cho chủ** | B (`sendWhatsApp`) | Cron 21:00 ([doc 13](13-ai-reporting.md)) |
| Cảnh báo nguyên liệu sắp hết | B | Khi `lowStock` vượt ngưỡng |
| Chatbot hỏi-đáp/đặt món | B + Claude | Khách nhắn đến |

---

## 4. Bảo mật & tuân thủ

- Token WhatsApp = secret → `.env`/biến môi trường (doc 02). **Không** commit.
- **Verify token** webhook tự đặt, khó đoán (đã có placeholder trong `.env.example`).
- Tôn trọng **opt-in/opt-out**: chỉ nhắn marketing cho người đồng ý (Beer Club có field
  `consent`). Luật quảng cáo/cồn VN áp dụng — nhắn có chừng mực, đúng đối tượng 18+.
