# 00 · Tổng quan kiến trúc — và **tại sao**

Tài liệu này giải thích bức tranh lớn trước khi bạn chạm vào bất cứ thứ gì. Đọc xong
bạn sẽ hiểu *mỗi mảnh nằm ở đâu, nói chuyện với nhau ra sao, và vì sao chọn cách đó.*

---

## 1. Vấn đề cần giải

Một quán craft beer như Steersman thực ra là **4 doanh nghiệp trong một**:

1. **Nhà máy bia** (sản xuất: công thức, mẻ, lên men, đóng lon/keg).
2. **Nhà phân phối** (wholesale: bán cho bar/nhà hàng như Midway, Roadhouse).
3. **Quán/taproom** (bán lẻ tại chỗ: POS, đặt món QR, sự kiện).
4. **Thương hiệu** (website, beer club, marketing).

Nếu mỗi mảng dùng một công cụ rời rạc (Excel kho, sổ tay sản xuất, máy POS riêng,
sổ kế toán, Google Sheet lead...) thì dữ liệu **không khớp nhau**: bán 1 ly ở POS
không trừ kho, sản xuất xong không biết giá vốn, lead website không vào tay sale.

> **Quyết định nền tảng:** Dùng **Odoo làm một nguồn sự thật (single source of truth)**
> cho toàn bộ dữ liệu vận hành. Mọi hệ thống khác (website, QR, AI, WhatsApp) chỉ
> **đọc/ghi vào Odoo qua API**, không tự giữ bản sao dữ liệu riêng.

**Tại sao Odoo (không phải tự code hết, hay ghép nhiều SaaS):**
- Odoo đã có sẵn 12 mảng bạn cần, **chung một database** → bán hàng tự trừ kho, sản
  xuất tự tính giá vốn, hóa đơn tự vào sổ. Không phải xây lại ERP.
- Bản Enterprise (qua Odoo.sh) có **POS Self-Order (QR)** và **WhatsApp** native →
  bớt phần phải tự viết.
- Có API mở (JSON-RPC/XML-RPC) → website Next.js đẹp sẵn của bạn vẫn giữ được, chỉ
  cần nối dây.

---

## 2. Sơ đồ tổng thể

```
                    KHÁCH HÀNG / NHÂN VIÊN / CHỦ QUÁN
   ┌───────────────┬──────────────┬───────────────┬──────────────────┐
   │               │              │               │                  │
┌──▼─────────┐ ┌───▼────────┐ ┌───▼─────────┐ ┌───▼──────────┐ ┌─────▼───────┐
│ Website    │ │ Đặt món QR │ │ Cổng KH     │ │ Staff        │ │ WhatsApp    │
│ Next.js    │ │ (tại bàn)  │ │ wholesale   │ │ dashboard    │ │ khách+chủ   │
│ (mặt tiền) │ │            │ │             │ │ (Next.js)    │ │             │
└──┬─────────┘ └───┬────────┘ └───┬─────────┘ └───┬──────────┘ └─────┬───────┘
   │               │              │               │                  │
   │ HTTPS/JSON    │ native       │ native        │ JSON-RPC         │ webhook
   │               │ POS Self-    │ Odoo Portal   │                  │ + Cloud API
   │               │ Order        │               │                  │
   ▼               ▼              ▼               ▼                  ▼
┌──────────────────────────────────────────────────────────────────────────┐
│                   LỚP TÍCH HỢP  (steersman-odoo, TypeScript)               │
│      client JSON-RPC · model wrappers · scripts · cron báo cáo            │
└──────────────────────────────────┬───────────────────────────────────────┘
                                    │ /jsonrpc  (API key)
                                    ▼
┌──────────────────────────────────────────────────────────────────────────┐
│                          ODOO  (Odoo.sh, Enterprise)                       │
│                       ★ MỘT NGUỒN SỰ THẬT DUY NHẤT ★                       │
│  CRM · Manufacturing(MRP) · Inventory · POS · Purchase · Accounting ·     │
│  Website/eCommerce · Portal · WhatsApp · Quality · l10n_vn                │
│  ───────────────────  cùng một PostgreSQL database  ───────────────────   │
└────────────────────────────────┬─────────────────────────────────────────┘
                                  │ số liệu tổng hợp (read_group)
                                  ▼
                       ┌──────────────────────┐
                       │  Báo cáo AI (Claude)  │  → file .md / WhatsApp / email
                       └──────────────────────┘
```

---

## 3. Ai chịu trách nhiệm gì (và vì sao)

| Thành phần | Giữ cái gì | Vì sao đặt ở đây |
|---|---|---|
| **Odoo** | Toàn bộ dữ liệu nghiệp vụ: sản phẩm, kho, mẻ bia, đơn, hóa đơn, khách | Một DB → mọi thứ tự khớp; có sẵn nghiệp vụ; có kế toán hợp lệ VN |
| **Next.js (`steersman-site`)** | Giao diện công khai: trang chủ 3D, menu, story, form | Trải nghiệm thương hiệu cao cấp khó làm bằng Website builder của Odoo |
| **`steersman-odoo` (lớp này)** | Cách *nối dây* giữa web/AI/WhatsApp ↔ Odoo | Tập trung 1 chỗ, có kiểu (typed), test được, tái dùng nhiều nơi |
| **POS Self-Order** | Đặt món QR tại bàn | Native trong Odoo Enterprise → khỏi tự xây, tự trừ kho ngay |
| **Odoo Portal** | Trang tự phục vụ của khách wholesale | Native → bar/nhà hàng tự xem hóa đơn, đặt lại |
| **Claude (AI)** | Biến số liệu thô thành báo cáo/cảnh báo tiếng người | LLM giỏi tóm tắt + phát hiện bất thường; Odoo chỉ cho số |

**Nguyên tắc vàng:** *không có dữ liệu vận hành nào sống ngoài Odoo.* Website không
giữ "đơn hàng" của riêng nó; dashboard không giữ "tồn kho" của riêng nó. Tất cả hỏi
Odoo. Nhờ vậy không bao giờ có hai con số đá nhau.

---

## 4. Hai luồng dữ liệu ví dụ (cho dễ hình dung)

**Luồng A — Lead wholesale từ website vào tay sale**
```
Khách điền form Wholesale trên steersman-site
  → POST /api/leads (đã có sẵn)
  → [thêm mới] gọi createWholesaleLead() trong lớp tích hợp
  → Odoo tạo crm.lead trong pipeline
  → Sale thấy ngay trên app CRM, gọi điện, báo giá (sale.order)
```

**Luồng B — Bán 1 ly bia ở taproom**
```
Nhân viên bấm POS (hoặc khách tự đặt QR)
  → pos.order trong Odoo
  → tự trừ stock.quant (kho) theo lô bia
  → cuối ca: phiên POS kết sổ → bút toán account.move (kế toán)
  → tối: script báo cáo AI đọc pos.order.line → gửi tóm tắt cho chủ qua WhatsApp
```

Không có bước nào phải nhập tay lần hai. Đó là toàn bộ giá trị của kiến trúc này.

---

## 5. Tại sao lớp tích hợp viết bằng **TypeScript**

- Website của bạn đã là **Next.js + TypeScript**. Cùng ngôn ngữ → một đội, một bộ kiểu
  dữ liệu, deploy chung trên Vercel, không phải nuôi thêm runtime Python.
- Các mảng bạn cần nối (Website, Cổng KH, QR, Staff dashboard, WhatsApp webhook,
  AI report) **đều là việc web** → TypeScript là nhà.
- Client chỉ dùng `fetch` có sẵn (Node 18+/Vercel) → **không phụ thuộc nặng**, chạy được
  cả trong API route của Next.js lẫn script cron.

> Khi nào nên thêm Python? Chỉ khi bạn làm phân tích dữ liệu/ML nặng (dự báo nhu cầu
> bằng mô hình thống kê). Lúc đó chạy nó như một service riêng, vẫn đọc Odoo qua API.
> Hiện tại **chưa cần**.

---

## 6. Ba môi trường trên Odoo.sh (đừng nghịch trên production)

Odoo.sh cho bạn nhiều nhánh Git, mỗi nhánh là một bản Odoo chạy thật:

```
development  →  staging  →  production
(thử nghiệm)   (giống thật, (DỮ LIỆU THẬT,
 dữ liệu giả)   để duyệt)    khách dùng)
```

- **production:** dữ liệu thật, khách hàng thật. Chỉ đụng khi đã chắc.
- **staging:** bản sao gần giống production để thử cấu hình/automation trước.
- **development:** nghịch thoải mái, dữ liệu rác.

**Tại sao quan trọng:** mọi script trong `steersman-odoo` đọc `ODOO_URL`/`ODOO_DB` từ
`.env`. Khi muốn thử, **trỏ `.env` vào staging**, chạy cho yên tâm rồi mới đổi sang
production. Một dòng đổi env, không sửa code.

> 📌 **Instance của bạn là Odoo Online (SaaS)**, không có nhánh Git như Odoo.sh. Thay vào
> đó, để có "bản nháp" hãy dùng tính năng **Duplicate database** (Odoo Online → quản lý
> database → tạo bản sao test). Thử cấu hình trên bản sao rồi mới áp vào bản chính. Lớp
> tích hợp vẫn chỉ cần đổi `ODOO_DB`/`ODOO_URL` trong `.env`.

---

## 7. Mô hình bảo mật (nguyên tắc, chi tiết ở doc 02)

- **API key = mật khẩu.** Để trong `.env` (đã `.gitignore`), không hardcode, không
  commit, không dán vào chat/issue.
- **Dùng một user tích hợp riêng** (vd `api@steersman-brewery.com`) với quyền vừa đủ,
  **không** dùng tài khoản admin của bạn để chạy automation. Nếu key lộ, thiệt hại bị
  giới hạn và bạn xoay key đó mà không ảnh hưởng đăng nhập của mình.
- **Key xoay được:** tạo key mới, đổi `.env`, xóa key cũ — xong, không sửa code.

---

## 8. Bước tiếp theo

Sang [01 · Cài đặt Odoo.sh](01-cai-dat-odoo-sh.md) để dựng Odoo và lấy đúng
`ODOO_URL`, `ODOO_DB`, và tạo `ODOO_API_KEY`.
