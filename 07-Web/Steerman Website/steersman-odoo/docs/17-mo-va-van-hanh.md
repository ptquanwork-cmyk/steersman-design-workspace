# 17 · Mở Odoo lên & vận hành (hướng dẫn thực hành)

Đây là hướng dẫn "cầm tay" để bạn **đăng nhập và lái** Odoo hằng ngày trong giao diện
web. Bổ trợ cho các doc nghiệp vụ (03–14) và runbook ([doc 16](16-van-hanh-hang-ngay.md)).

> ✅ Tình trạng hiện tại (đã cài qua API): **đủ 13 app** — CRM, Manufacturing, Inventory,
> POS, POS Self-Order, **Purchase (mới)**, Accounting, Website, **eCommerce (mới)**,
> Portal, **WhatsApp (mới)**, Quality, l10n_vn.

---

## 1. Đăng nhập (quan trọng: 2 loại "chìa khoá" khác nhau)

| | Đăng nhập web (CON NGƯỜI) | API key (MÁY) |
|---|---|---|
| Dùng để | Bạn/nhân viên mở Odoo trên trình duyệt | Lớp `steersman-odoo` nối vào Odoo |
| Là gì | **Email + mật khẩu** | Chuỗi key trong `.env` |
| **Đừng nhầm** | KHÔNG đăng nhập web bằng API key | KHÔNG dán key vào web |

**Các bước mở Odoo:**
1. Mở trình duyệt → vào **<https://steerman.odoo.com/odoo>**
   (`/odoo` là màn hình chính của Odoo 19; nếu gõ `steerman.odoo.com` nó tự chuyển vào).
2. Đăng nhập bằng **email `ptquan.work@gmail.com` + mật khẩu** tài khoản Odoo của bạn.
   - Quên mật khẩu? Bấm *Reset password*, hoặc đăng nhập qua tài khoản odoo.com đã liên kết.
3. Lần đầu nên **đổi mật khẩu mạnh** và bật **2FA** (avatar góc phải → *My Profile →
   Account Security → Two-factor Authentication*).

**Cài app trên điện thoại (rất tiện cho POS/duyệt việc):** tải app **Odoo** (iOS/Android),
nhập server `https://steerman.odoo.com`, đăng nhập như trên.

---

## 2. Làm quen giao diện trong 3 phút

- **Menu apps:** bấm icon ô vuông góc trên-trái (hoặc logo) → lưới tất cả app. Đây là cách
  chuyển giữa CRM, POS, Inventory...
- **Thanh trên cùng:** tên app đang mở + các menu con (vd trong Inventory có *Operations,
  Products, Reporting, Configuration*).
- **Breadcrumb:** đường dẫn quay lui (vd `Inventory ‹ Products ‹ Dark Horse`).
- **3 kiểu xem dữ liệu:**
  - **List** (bảng) — xem nhiều dòng.
  - **Kanban** (thẻ) — kéo-thả qua các cột (vd pipeline CRM).
  - **Form** — chi tiết một bản ghi.
- **Tìm kiếm & lọc:** ô search trên cùng → gõ từ khoá; bấm mũi tên để **Filters**
  (lọc), **Group By** (gom nhóm), **Favorites** (lưu bộ lọc hay dùng).
- **Tạo mới:** nút **New** (góc trên-trái vùng nội dung).
- **Lưu:** Odoo hiện đám mây "unsaved" — bấm ✓ (hoặc Ctrl/Cmd+S). Bấm ✗ để bỏ.

**Bật Developer Mode** (để thấy tên kỹ thuật, dễ tra cứu khi đọc docs này):
*Settings → cuộn xuống cuối → Developer Tools → Activate the developer mode*.

---

## 3. Bản đồ "mở app nào, làm gì đầu tiên"

| App | Mở để | Việc đầu tiên nên làm |
|---|---|---|
| **Settings** | Cấu hình gốc | Đặt công ty: VND, múi giờ, logo, MST ([doc 01 §2](01-cai-dat-odoo-sh.md)) |
| **Inventory** | Kho, sản phẩm | Xem 7 sản phẩm sẵn có; bật lot tracking cho bia ([doc 05](05-inventory.md)) |
| **Manufacturing** | Công thức, mẻ bia | Tạo BoM cho 4 craft beer ([doc 04](04-brewery-production.md)) |
| **Purchase** ⭐mới | Mua nguyên liệu | Khai nhà cung cấp + giá mua (§5 dưới) |
| **Point of Sale** | Bán tại quán | Cấu hình quầy + thanh toán ([doc 06](06-pos.md)) |
| **CRM** | Lead wholesale | Dựng pipeline + nhập khách ([doc 03](03-crm.md)) |
| **Sales** | Đơn/báo giá B2B | Tạo bảng giá wholesale |
| **Accounting** | Sổ sách, hoá đơn | Kiểm tra thuế VAT, journal ([doc 08](08-accounting.md)) |
| **WhatsApp** ⭐mới | Nhắn tự động | Kết nối Meta + tạo template (§6 dưới) |
| **Website / eCommerce** ⭐mới | Shop online | Quyết định dùng hay để Next.js lo (§7 dưới) |

---

## 4. Trước tiên: rà 7 sản phẩm đang có

1. **Inventory → Products → Products** (hoặc **Sales → Products**).
2. Xem 7 sản phẩm: chúng là gì? (có thể là demo data hoặc bạn đã thêm).
3. Với mỗi loại **bia thành phẩm**, mở ra và đặt đúng:
   - **Product Type:** bật **"Track Inventory"** (để có tồn kho thật).
   - Tab **Inventory → Tracking = "By Lots"** (mỗi mẻ = một lô) — [doc 04 §3](04-brewery-production.md).
   - **Sales Price** (giá bán) + **Cost** (giá vốn, sẽ tự cập nhật khi mua/sản xuất).
4. Sản phẩm rác/demo không dùng → bấm bánh răng *Action → Archive* (đừng xoá nếu đã phát
   sinh giao dịch).

> Hoặc chạy `npm run seed:beer` để tạo nhanh 4 craft beer chuẩn SKU `BEER-*` (idempotent,
> không trùng) rồi chỉnh trong UI.

---

## 5. ⭐ Purchase (Mua hàng) — cấu hình & vận hành

**Mục tiêu:** mua malt/hops/men/bao bì, hàng về tự cộng kho, hoá đơn vào sổ.
Nền tảng lý thuyết: [doc 07](07-purchasing.md). Các bước trong UI:

**A. Khai nhà cung cấp (NCC)**
1. **Purchase → Orders → Vendors** (hoặc Contacts) → **New**.
2. Nhập tên NCC (vd "Nhà cung cấp Malt ABC"), địa chỉ, MST, email/điện thoại → Save.

**B. Gắn NCC + giá vào sản phẩm nguyên liệu**
1. Mở sản phẩm nguyên liệu (vd "Malt Pilsner") → tab **Purchase**.
2. Thêm dòng **Vendor**: chọn NCC, nhập **Price** (giá mua), **Delivery Lead Time** (số
   ngày giao). → Save.

**C. Tạo đơn mua (PO) thủ công**
1. **Purchase → Orders → Purchase Orders → New**.
2. Chọn **Vendor** → thêm dòng sản phẩm + số lượng → **Confirm Order**.
3. Khi hàng về: bấm nút **Receive Products** (góc trên) → xác nhận → **tồn kho tăng**.
4. Bấm **Create Bill** → nhập số hoá đơn NCC → **Confirm** → vào kế toán.

**D. Tự động đề xuất mua (khuyên dùng)**
1. Mở sản phẩm → tab **Inventory → Reordering Rules → Add a line**: đặt **Min/Max**
   (vd malt min 50, max 200 kg).
2. Khi tồn < Min, Odoo tự tạo RFQ. Kích hoạt: **Inventory → Operations → Run Scheduler**
   (hoặc để cron Odoo chạy hằng đêm).

---

## 6. ⭐ WhatsApp — kết nối Meta & vận hành (phần công phu nhất)

WhatsApp cần một **tài khoản Meta WhatsApp Business** + **số điện thoại doanh nghiệp**.
Đây là yêu cầu của Meta, không phải của Odoo. Nền tảng: [doc 14](14-whatsapp-automation.md).

**A. Chuẩn bị bên Meta (làm 1 lần)**
1. Tạo **Meta Business Account** tại <https://business.facebook.com>.
2. Vào **Meta for Developers** <https://developers.facebook.com> → **Create App** →
   loại **Business** → thêm sản phẩm **WhatsApp**.
3. Thêm & **xác minh số điện thoại** doanh nghiệp (số chưa dùng cho WhatsApp thường).
4. Ghi lại 4 thứ: **App ID**, **App Secret**, **Phone Number ID**, **WhatsApp Business
   Account ID**, và tạo **Permanent Access Token** (token vĩnh viễn, không phải token tạm
   24h).

**B. Khai trong Odoo**
1. Mở app **WhatsApp** (hoặc **Settings → Technical → WhatsApp → WhatsApp Business
   Accounts**) → **New**.
2. Dán **App ID, App Secret, Account ID (WABA), Phone Number ID, Access Token**.
3. Odoo hiện sẵn **Callback URL** + **Webhook Verify Token** — **copy 2 cái này**.

**C. Nối webhook (quay lại Meta)**
1. Trong Meta App → WhatsApp → **Configuration → Webhook → Edit**.
2. Dán **Callback URL** và **Verify Token** lấy từ Odoo → **Verify and Save**.
3. **Subscribe** các trường: `messages` (và `message_template_status_update`).

**D. Tạo & duyệt template**
1. Odoo: **WhatsApp → Templates → New**. Soạn mẫu (vd "Xác nhận đơn", có biến lấy từ
   `sale.order`). Chọn ngôn ngữ (vi/en).
2. **Submit** template → Meta duyệt (vài phút–vài giờ). Chỉ template đã duyệt mới gửi
   chủ động được (quy tắc ngoài cửa sổ 24h của Meta).

**E. Vận hành**
- Gửi template từ chính bản ghi: mở một `sale.order`/hoá đơn → nút **Send WhatsApp**.
- Lịch sử nhắn tin lưu trong **WhatsApp → Discuss/Inbox**.
- Báo cáo AI hằng ngày gửi cho **chính bạn** dùng luồng Cloud API ở [doc 14 §2](14-whatsapp-automation.md).

> ⏳ Nếu chưa có số doanh nghiệp/Meta ngay, **cứ bỏ qua WhatsApp** và làm các phần khác
> trước. App đã sẵn, bật khi nào có tài khoản Meta.

---

## 7. ⭐ eCommerce (website_sale) — dùng hay không?

Bạn đã có website Next.js đẹp (`steersman-site`). Vậy eCommerce của Odoo đóng vai trò gì?

- **Khuyến nghị:** *chưa* mở shop Odoo ra công khai. Giữ Next.js làm mặt tiền
  ([doc 09](09-website.md)). eCommerce hữu ích khi bạn muốn **bán lon/merch online** mà
  không tự code giỏ hàng/thanh toán — lúc đó Odoo lo toàn bộ commerce, Next.js chỉ link sang.
- **Nếu muốn thử:** **Website → eCommerce → Products**, bật **"Published"** cho sản phẩm
  muốn bán; cấu hình **Payment Providers** (VietQR/thẻ) và **Delivery**.
- Trang shop Odoo ở `https://steerman.odoo.com/shop`.

> 💡 eCommerce là app tốn thêm phí trên SaaS và chồng vai trò với Next.js. Nếu không định
> bán online ngay, có thể **Archive/Uninstall** để tiết kiệm (Apps → website_sale → ⋮ →
> Uninstall). Tôi cài theo yêu cầu của bạn; quyền quyết định giữ/bỏ là của bạn.

---

## 8. Một ngày vận hành điển hình (gắn với app)

```
SÁNG
  • Quản lý: mở Odoo (điện thoại) → liếc Dashboard/CRM/Inventory
  • Bar: Point of Sale → Open Session → nhập tiền đầu ca
TRONG NGÀY
  • Bán: POS (tại quầy) + khách quét QR (Self-Order tự vào POS)
  • Brewer: Manufacturing → cập nhật mẻ đang nấu, nhập QC
  • Sale: CRM → xử lý lead wholesale mới (tự từ website đổ vào)
CHIỀU/TỐI
  • Bar: POS → Close Session → đếm tiền, đối soát
  • Mua: duyệt RFQ nguyên liệu (Purchase)
  • Chủ: nhận báo cáo AI qua WhatsApp (khi đã bật)
ĐỊNH KỲ
  • Kế toán: vendor bill, đối soát NH, HĐĐT (Accounting)
  • Tuần: kiểm kê tủ mát, review pipeline
```

Chi tiết theo vai trò: [doc 16 · Runbook](16-van-hanh-hang-ngay.md).

---

## 9. Mẹo & lỗi thường gặp trong UI

| Tình huống | Cách xử lý |
|---|---|
| Không thấy menu/tính năng | Bật đúng **app**; bật **Developer Mode**; kiểm tra **quyền user** |
| Không xoá được bản ghi | Đã phát sinh giao dịch → dùng **Archive** thay vì Delete |
| Sửa nhầm | Odoo có **lịch sử** (Developer Mode → bánh răng → *View Metadata/Log*) |
| Cần dữ liệu thử | Tạo **bản sao database** (Online: trang quản lý DB) — [doc 00 §6](00-tong-quan-kien-truc.md) |
| Nhiều người cùng sửa | Odoo cảnh báo xung đột; lưu thường xuyên |
| Muốn báo cáo nhanh | Mọi app có menu **Reporting** + nút **Pivot/Graph** |

---

## 10. Việc nên làm tuần này (thứ tự)

1. Đổi mật khẩu mạnh + bật 2FA (§1).
2. Rà 7 sản phẩm, bật lot tracking cho bia (§4).
3. Khai vài NCC chính + giá nguyên liệu (§5).
4. Dựng pipeline CRM + nhập khách wholesale hiện có ([doc 03](03-crm.md)).
5. Cấu hình 1 quầy POS, chạy thử 1 ca ([doc 06](06-pos.md)).
6. (Khi có tài khoản Meta) kết nối WhatsApp (§6).

Theo lộ trình đầy đủ: [doc 15](15-lo-trinh-trien-khai.md).
