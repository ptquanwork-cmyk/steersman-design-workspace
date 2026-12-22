# 02 · Kết nối & Bảo mật

Nối lớp tích hợp với Odoo bằng API key, và làm đúng phần bảo mật ngay từ đầu.

---

## 1. Điền `.env` rồi test

```bash
cd steersman-odoo
cp .env.example .env       # PowerShell: copy .env.example .env
```

Mở `.env`, điền 4 dòng:

```ini
ODOO_URL="https://steersman.odoo.com"     # KHÔNG có dấu / ở cuối
ODOO_DB="steersman-production-12345"        # tên DB lấy ở doc 01 §6
ODOO_LOGIN="api@steersman-brewery.com"      # đúng user đã tạo key
ODOO_API_KEY="dán-key-MỚI-vào-đây"
```

Chạy:

```bash
npm run test:connection
```

Kỳ vọng:

```
→ Đang kết nối Odoo...
  Server version : 18.0
  Xác thực OK    : uid = 7
  res.partner    : 12 bản ghi
  ...
✅ Kết nối OK. Sẵn sàng dùng lớp tích hợp.
```

Nếu lỗi, xem §5 bên dưới.

---

## 2. Cơ chế xác thực (hiểu để debug)

Lớp tích hợp gọi **JSON-RPC** tới `${ODOO_URL}/jsonrpc`. Hai bước:

```
1) authenticate(db, login, api_key)        → trả về uid (số định danh user)
        service = "common"
2) execute_kw(db, uid, api_key, model, method, args, kwargs)
        service = "object"      ← mọi thao tác CRUD đi qua đây
```

- **API key thay cho mật khẩu** ở cả hai bước (Odoo 14+). Vì vậy key gắn chặt với
  `ODOO_LOGIN` — key tạo bởi user A **không** xác thực được cho user B.
- `uid` được client **cache** sau lần đầu, các lần sau khỏi đăng nhập lại.

Code liên quan: [`src/odoo/client.ts`](../src/odoo/client.ts) (hàm `authenticate`,
`execute`).

---

## 3. ★ Best practice: user tích hợp giới hạn quyền

**Đừng** chạy automation bằng tài khoản admin của bạn. Hãy dùng user
`api@steersman-brewery.com` (tạo ở [doc 01 §5](01-cai-dat-odoo-sh.md)) và chỉ cấp quyền
thực sự cần:

| Automation | Cần quyền |
|---|---|
| Đẩy lead website → CRM | Tạo `crm.lead`, đọc/tạo `res.partner` |
| Đọc tồn kho cho dashboard | Đọc `stock.quant`, `product.*` |
| Báo cáo AI | Đọc `pos.order*`, `sale.*`, `mrp.*` |
| Tạo đơn từ cổng KH | Tạo `sale.order` |

**Vì sao:**
- **Giới hạn thiệt hại** nếu key lộ (key này không xóa được dữ liệu kế toán chẳng hạn).
- **Nhật ký rõ ràng:** mọi thay đổi do automation tạo ra mang tên user `api`, dễ truy vết.
- **Xoay key độc lập** mà không làm bạn bị đăng xuất.

---

## 4. Quy tắc bảo mật bắt buộc

1. **`.env` không bao giờ được commit.** Đã nằm trong `.gitignore`. Kiểm tra:
   `git status` không được thấy `.env`.
2. **Không dán key** vào chat, issue, ảnh chụp màn hình, Slack.
3. **Xoay key cũ đã lộ ngay** (key `22cc7c45…`): tạo key mới →
   sửa `.env` → xóa key cũ trong *Account Security*. Không cần sửa code.
4. **Mỗi môi trường một key:** local, Vercel (production), cron — key riêng, dễ thu hồi
   từng cái.
5. Trên **Vercel**, đặt các biến này trong *Project → Settings → Environment Variables*,
   **không** đẩy `.env` lên.

---

## 5. Bảng lỗi thường gặp

| Triệu chứng | Nguyên nhân | Cách sửa |
|---|---|---|
| `Xác thực thất bại` | sai DB / login / key, hoặc key tạo bởi user khác | Kiểm tra `ODOO_DB`, `ODOO_LOGIN` khớp user tạo key |
| `HTTP 404 tại /jsonrpc` | sai `ODOO_URL` | Bỏ `/` cuối, đúng `https://...odoo.com` |
| `Hết thời gian chờ` | mạng chậm / server ngủ | Tăng `ODOO_TIMEOUT_MS`, thử lại |
| `Access Denied` khi tạo bản ghi | user `api` thiếu quyền | Cấp thêm quyền ở *Users* (xem §3) |
| Trả về `false` khi `unlink` | bản ghi bị ràng buộc | Đừng xóa; nên hủy/archive thay vì xóa |

Bật chi tiết lỗi: `OdooError` có trường `debug` (traceback từ Odoo) — script
`test-connection` đã in ra khi có.

---

## 6. Giới hạn tần suất & độ bền

- Gom truy vấn: dùng `searchRead` (1 lần lấy nhiều field) và `readGroup` (Odoo tự tổng
  hợp) thay vì lặp nhiều `read` nhỏ. Xem [`src/odoo/models/reporting.ts`](../src/odoo/models/reporting.ts).
- Với cron báo cáo, **đọc theo khoảng ngày**, đừng kéo toàn bộ bảng.
- Tôn trọng giới hạn của Odoo.sh: tránh vòng lặp tạo hàng nghìn bản ghi đồng thời; nếu
  cần nhập số lượng lớn, chia lô (batch) vài trăm bản ghi mỗi lần.

---

## 7. Dùng lớp tích hợp ở nơi khác

Trong bất kỳ script/route nào:

```ts
import { odoo, createWholesaleLead, lowStock, posSummary } from "../steersman-odoo/src/index.js";

const beersLow = await lowStock(24);           // sản phẩm dưới 24 đơn vị
const today = await posSummary({ from: "2026-06-30", to: "2026-07-01" });
```

Cách nối vào Next.js (`steersman-site`) nằm ở [doc 09 · Website](09-website.md) và
[doc 12 · Staff dashboard](12-staff-dashboard.md).

→ Tiếp theo: các tài liệu nghiệp vụ, bắt đầu từ [03 · CRM](03-crm.md).
