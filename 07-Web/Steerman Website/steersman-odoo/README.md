# Steersman Brewery — Hệ thống vận hành trên Odoo

Đây là "bộ não vận hành" cho Steersman: một nền tảng Odoo duy nhất nối liền
**CRM · Sản xuất bia · Kho · POS · Mua hàng · Kế toán · Website · Cổng khách hàng ·
Đặt món QR · Bảng điều khiển nhân viên · Báo cáo AI · Tự động hóa WhatsApp** — cộng
với một **lớp tích hợp TypeScript** để website Next.js (`steersman-site`) và các tự
động hóa nói chuyện được với Odoo.

> ⚠️ **Bảo mật trước tiên:** API key bạn từng dán trong chat coi như **đã lộ**. Hãy vào
> Odoo → *Settings → Account Security → New API Key*, tạo key mới, xóa key cũ, rồi dán
> key mới vào file `.env` (file này đã được `.gitignore`, **không bao giờ commit**).
> Chi tiết: [docs/02-ket-noi-va-bao-mat.md](docs/02-ket-noi-va-bao-mat.md).

---

## 1. Đọc theo thứ tự này

| # | Tài liệu | Nội dung |
|---|----------|----------|
| 00 | [Tổng quan kiến trúc](docs/00-tong-quan-kien-truc.md) | Bức tranh lớn + **tại sao** thiết kế như vậy |
| 01 | [Cài đặt Odoo.sh](docs/01-cai-dat-odoo-sh.md) | Dựng Odoo từ con số 0, cài app, tạo API key |
| 02 | [Kết nối & Bảo mật](docs/02-ket-noi-va-bao-mat.md) | Điền `.env`, test kết nối, user tích hợp, xoay key |
| 03 | [CRM](docs/03-crm.md) | Lead wholesale, pipeline, danh bạ khách |
| 04 | [Sản xuất bia](docs/04-brewery-production.md) | Công thức (BoM), mẻ bia, lô, lên men, QC |
| 05 | [Kho](docs/05-inventory.md) | Đa kho, theo lô, FEFO, định mức đặt lại |
| 06 | [POS](docs/06-pos.md) | Bán tại taproom, nhiều quầy, kết nối kho/kế toán |
| 07 | [Mua hàng](docs/07-purchasing.md) | NCC, RFQ, tự động đặt nguyên liệu |
| 08 | [Kế toán](docs/08-accounting.md) | Bản địa hóa VN, VAT, hóa đơn điện tử |
| 09 | [Website](docs/09-website.md) | Next.js (mặt tiền) + Odoo (dữ liệu): kiến trúc lai |
| 10 | [Cổng khách hàng](docs/10-customer-portal.md) | Wholesale tự xem đơn/hóa đơn/đặt lại |
| 11 | [Đặt món QR](docs/11-qr-ordering.md) | POS Self-Order native theo bàn |
| 12 | [Bảng điều khiển nhân viên](docs/12-staff-dashboard.md) | Dashboard Next.js đọc dữ liệu Odoo |
| 13 | [Báo cáo AI](docs/13-ai-reporting.md) | Claude tóm tắt số liệu → báo cáo/cảnh báo |
| 14 | [WhatsApp](docs/14-whatsapp-automation.md) | Native Odoo + chatbot Cloud API |
| 15 | [Lộ trình triển khai](docs/15-lo-trinh-trien-khai.md) | Chia pha theo tuần, làm gì trước |
| 16 | [Vận hành hằng ngày](docs/16-van-hanh-hang-ngay.md) | Runbook cho nhân viên & chủ quán |
| 17 | [Mở Odoo & vận hành](docs/17-mo-va-van-hanh.md) | 👉 **Hướng dẫn cầm tay: đăng nhập + lái Odoo trong UI** |
| 18 | [Ví dụ Dark Horse end-to-end](docs/18-vi-du-dark-horse-end-to-end.md) | 🍺 Nấu → lô → đóng lon một mẻ thật, từng bước |

---

## 2. Bắt đầu nhanh (5 phút)

```bash
cd steersman-odoo
npm install                 # cài phụ thuộc (đã làm sẵn nếu bạn nhận folder này)
cp .env.example .env        # tạo file cấu hình  (Windows PowerShell: copy .env.example .env)
# → mở .env, điền ODOO_URL, ODOO_DB, ODOO_LOGIN, ODOO_API_KEY
npm run test:connection     # kiểm tra key có hoạt động không
npm run explore             # xem app nào đã cài, đối chiếu với 12 module kế hoạch
npm run install:apps        # cài các app còn thiếu qua API (purchase/whatsapp/website_sale)
npm run seed:beer           # tạo 4 sản phẩm craft beer mẫu (SKU BEER-*, idempotent)
```

> ℹ️ Trạng thái hiện tại: đã kết nối `https://steerman.odoo.com` (Odoo **19.3
> Enterprise**), **đủ 13/13 app**. Hướng dẫn lái Odoo: [docs/17](docs/17-mo-va-van-hanh.md).

Nếu `test:connection` báo ✅ là bạn đã kết nối được Odoo bằng key.

---

## 3. Cấu trúc thư mục

```
steersman-odoo/
├── README.md                 ← bạn đang đọc
├── .env.example              ← mẫu cấu hình (copy thành .env)
├── package.json
├── docs/                     ← TOÀN BỘ tài liệu thiết kế & vận hành (17 file)
├── src/
│   ├── index.ts              ← điểm export: import từ đây trong Next.js
│   ├── odoo/
│   │   ├── config.ts         ← đọc .env (an toàn, có kiểm tra)
│   │   ├── client.ts         ← client JSON-RPC (lõi "dùng key")
│   │   └── models/           ← wrapper có kiểu cho từng mảng nghiệp vụ
│   │       ├── partner.ts    ← khách hàng & nhà cung cấp
│   │       ├── crm.ts        ← lead/cơ hội
│   │       ├── inventory.ts  ← tồn kho, cảnh báo hết hàng
│   │       ├── production.ts ← lệnh sản xuất, công thức
│   │       ├── sales.ts      ← đơn bán / báo giá wholesale
│   │       └── reporting.ts  ← truy vấn tổng hợp cho AI
│   └── scripts/
│       ├── test-connection.ts
│       ├── explore-models.ts
│       └── seed-craft-beer.ts
└── reports/                  ← nơi báo cáo AI được sinh ra
```

**Tại sao tách `steersman-odoo` thành folder riêng** thay vì nhét vào `steersman-site`:
lớp tích hợp dùng được cho **nhiều thứ** (website, cron job báo cáo, webhook WhatsApp,
script vận hành), không chỉ riêng website. Tách ra giúp test độc lập, và sau này nếu
muốn bạn vẫn import nó vào `steersman-site` như một package nội bộ
(xem [docs/09-website.md](docs/09-website.md)).

---

## 4. Triết lý thiết kế (tóm tắt 1 dòng mỗi cái)

- **Một nguồn sự thật:** Odoo giữ dữ liệu vận hành; mọi thứ khác đọc/ghi qua API.
- **Mặt tiền đẹp, lõi mạnh:** Next.js lo trải nghiệm; Odoo lo nghiệp vụ.
- **Bí mật trong `.env`, không trong code.** Key xoay được, user tích hợp giới hạn quyền.
- **Làm theo pha:** kết nối → CRM/Kho → Sản xuất/POS → Kế toán → AI/WhatsApp.

Đầy đủ lý do trong [docs/00-tong-quan-kien-truc.md](docs/00-tong-quan-kien-truc.md).
