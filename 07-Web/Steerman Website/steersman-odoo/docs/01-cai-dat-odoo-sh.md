# 01 · Cài đặt & cấu hình Odoo

Tài liệu này dựng nền tảng và lấy đủ 3 thứ lớp tích hợp cần: `ODOO_URL`, `ODOO_DB`,
`ODOO_API_KEY`.

> ### 🔎 Thực tế instance của bạn (đã kiểm tra qua API ngày 2026-06-30)
> - **Phiên bản:** Odoo **19.3 Enterprise** (`saas~19.3+e`).
> - **Hosting:** dấu `saas~` + domain `steerman.odoo.com` ⇒ rất có thể là **Odoo Online
>   (SaaS)**, *không phải Odoo.sh*. Khác biệt thực dụng duy nhất: **Online không cài được
>   custom module / third-party module** (chỉ app chính thức của Odoo). **Toàn bộ hệ
>   thống này vẫn chạy nguyên vẹn** vì lớp tích hợp là *bên ngoài* (headless), không cần
>   addon trong Odoo. Nếu sau này cần code module riêng → chuyển sang **Odoo.sh**.
> - **Đã cài sẵn 281 module**, gồm: CRM, Manufacturing, Inventory, POS, POS Self-Order
>   (QR), Accounting (Enterprise), Website, Portal, Quality Control, **l10n_vn (VN)**.
> - **Còn thiếu:** `purchase` (Mua hàng), `whatsapp` (WhatsApp), `website_sale`
>   (eCommerce — chỉ cần nếu bán online).
>
> ⇒ Bạn **không còn ở trạng thái greenfield**. Bỏ qua phần "tạo project" bên dưới, đi
> thẳng tới **§3 (cài 3 app còn thiếu)** và **§7 (API key — đã xong)**. Các phần cấu trúc
> dữ liệu (công ty, thuế VN, user) vẫn nên rà lại.

> 💡 Tên menu có thể lệch nhẹ giữa các phiên bản — nếu không thấy đúng chữ, dùng ô tìm
> kiếm trong *Apps* / *Settings*.

---

## 1. Tạo dự án Odoo.sh

1. Vào <https://www.odoo.sh> → đăng nhập bằng tài khoản Odoo (email `ptquan.work@gmail.com`).
2. Tạo **project mới**, kết nối với một **repo GitHub** (Odoo.sh quản lý code custom
   module qua Git). Repo có thể trống lúc đầu.
3. Chọn **phiên bản Odoo** (lấy bản mới nhất ổn định) và **gói Enterprise** — bắt buộc
   để có **WhatsApp**, **POS Self-Order (QR)**, **Studio**, **Kế toán đầy đủ**.
4. Odoo.sh tạo sẵn 3 nhánh: `production`, `staging`, `development`
   (xem [doc 00 §6](00-tong-quan-kien-truc.md)).

Sau bước này bạn có URL dạng `https://<tên-dự-án>.odoo.com` → đây là **`ODOO_URL`**.

---

## 2. Tạo công ty Steersman (cấu hình gốc)

Vào **Settings → Users & Companies → Companies**, sửa công ty mặc định:

- **Tên:** Steersman Brewery
- **Tiền tệ:** **VND** (quan trọng — đặt sớm, đổi sau rất phiền)
- **Múi giờ:** Asia/Ho_Chi_Minh
- **Địa chỉ, mã số thuế (MST):** điền thật để in hóa đơn hợp lệ
- **Logo:** dùng `steersman-site/public/logo-steersman.png`

Vào **Settings → Translations → Languages**: cài thêm **Tiếng Việt** (giữ English) để
giao diện song ngữ cho nhân viên.

---

## 3. Cài đúng các app cho 12 mảng nghiệp vụ

Vào **Apps**, gỡ filter "Apps" để thấy cả module phụ, rồi cài theo bảng:

| Mảng kế hoạch | App cần cài | Tên kỹ thuật |
|---|---|---|
| CRM | **CRM** | `crm` |
| Sản xuất bia | **Manufacturing** | `mrp` |
| ↳ kiểm tra chất lượng mẻ | **Quality** (Enterprise) | `quality_control` |
| Kho | **Inventory** | `stock` |
| POS | **Point of Sale** | `point_of_sale` |
| Đặt món QR | **POS Self-Order** | `pos_self_order` |
| Mua hàng | **Purchase** | `purchase` |
| Kế toán | **Accounting** (Enterprise) | `account_accountant` |
| ↳ bản địa hóa VN | **Vietnam - Accounting** | `l10n_vn` |
| Website | **Website** | `website` |
| ↳ bán online (nếu cần) | **eCommerce** | `website_sale` |
| Cổng khách hàng | **Portal** (thường có sẵn) | `portal` |
| WhatsApp | **WhatsApp Messaging** (Enterprise) | `whatsapp` |
| Bán wholesale | **Sales** | `sale_management` |

> ✅ **Trạng thái thực tế:** hầu hết đã cài rồi. Chỉ cần vào **Apps** bật thêm:
> **Purchase** (`purchase`), **WhatsApp** (`whatsapp`), và **eCommerce** (`website_sale`,
> chỉ khi muốn bán online). Mỗi cái là một cú bấm "Install".

> **Mẹo:** với hệ thống mới, kích hoạt/cấu hình theo **pha**, đừng dùng hết một lúc (xem
> [doc 15 · Lộ trình](15-lo-trinh-trien-khai.md)).

Sau khi cài, chạy `npm run explore` (xem [doc 02](02-ket-noi-va-bao-mat.md)) để máy
đối chiếu app đã cài với danh sách trên.

---

## 4. Bản địa hóa kế toán Việt Nam

Khi cài **Accounting**, chọn **gói bản địa hóa = Vietnam** (`l10n_vn`) để có:
- Hệ thống tài khoản theo **Thông tư 200/133**.
- Thuế **VAT 8%/10%** dựng sẵn.
- Mẫu báo cáo thuế VN.

Hóa đơn điện tử (HĐĐT) hợp lệ pháp luật VN cần tích hợp nhà cung cấp HĐĐT
(Viettel, VNPT, MISA meInvoice...). Chi tiết ở [doc 08 · Kế toán](08-accounting.md).

---

## 5. Tạo user và phân quyền

Vào **Settings → Users & Companies → Users**. Tạo tối thiểu:

| User | Vai trò | Quyền chính |
|---|---|---|
| Bạn (chủ) | Administrator | Toàn quyền |
| Quản lý quán | Manager | POS, Inventory, CRM, đọc báo cáo |
| Nhân viên bar | POS user | Chỉ POS |
| Brewer | Manufacturing user | MRP, Inventory |
| Kế toán | Accountant | Accounting |
| **`api@steersman-brewery.com`** | **User tích hợp** | **Vừa đủ cho automation — xem [doc 02 §3](02-ket-noi-va-bao-mat.md)** |

> **Tại sao có user `api` riêng:** automation (website, WhatsApp, báo cáo) nên chạy
> bằng một tài khoản giới hạn quyền, **không** phải tài khoản admin của bạn. Lộ key thì
> chỉ xoay key của user này, không ảnh hưởng bạn.

---

## 6. Lấy tên database (`ODOO_DB`)

- Trên Odoo.sh, mỗi nhánh có một DB tên kiểu `tên-dự-án-production-xxxxx`.
- Cách chắc chắn: mở `https://<ODOO_URL>/web/database/selector` — nó liệt kê tên DB.
- Hoặc trong Odoo: **Settings → bật Developer Mode**, tên DB hiện ở góc/URL.

Ghi lại tên chính xác → đó là **`ODOO_DB`**.

---

## 7. Tạo API key (`ODOO_API_KEY`)

> Làm khi **đăng nhập bằng đúng user** sẽ dùng để chạy automation (khuyến nghị user
> `api@steersman-brewery.com`; ban đầu test bằng tài khoản của bạn cũng được).

1. Bật **Developer Mode**: *Settings → Developer Tools → Activate the developer mode*.
2. Góc trên phải → avatar → **My Profile** (Preferences).
3. Tab **Account Security → New API Key**.
4. Đặt tên gợi nhớ: `steersman-integration`, xác nhận mật khẩu.
5. **Copy ngay** chuỗi key (chỉ hiện một lần) → dán vào `.env` ở dòng `ODOO_API_KEY`.

> 🔁 **Việc cần làm ngay:** key cũ (`22cc7c45…`) đã lộ trong chat → tạo key mới theo
> các bước trên, rồi **xóa key cũ** trong cùng màn hình *Account Security*.

---

## 8. Xong phần Odoo — sang nối dây

Bạn giờ có đủ:
- `ODOO_URL` = `https://<dự-án>.odoo.com`
- `ODOO_DB` = tên database
- `ODOO_LOGIN` = email user (vd `api@steersman-brewery.com` hoặc của bạn)
- `ODOO_API_KEY` = key vừa tạo

→ Sang [02 · Kết nối & Bảo mật](02-ket-noi-va-bao-mat.md) để điền `.env` và test.
