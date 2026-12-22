# 09 · Website — kiến trúc lai Next.js + Odoo

**Quyết định quan trọng:** bạn đã có website Next.js đẹp (`steersman-site`, 3D, song ngữ).
**Giữ nó làm mặt tiền.** Odoo **không** thay thế website, mà cấp **dữ liệu** và xử lý phần
**giao dịch**.

```
        CÔNG KHAI (khách xem)              GIAO DỊCH (cần đăng nhập)
   ┌──────────────────────────┐      ┌────────────────────────────┐
   │  steersman-site (Next.js) │      │  Odoo Portal / eCommerce    │
   │  trang chủ 3D, menu,      │      │  đơn wholesale, hóa đơn,    │
   │  story, sự kiện, form     │      │  đặt lại, theo dõi giao     │
   └────────────┬─────────────┘      └──────────────┬─────────────┘
                │ đọc dữ liệu qua API                 │ native Odoo
                └───────────────► ODOO ◄──────────────┘
```

> **Tại sao lai (hybrid) thay vì dồn hết vào Odoo Website:** Website builder của Odoo
> không tái tạo được hero Three.js, art direction "Nautical Poster", hiệu năng và SEO mà
> bạn đã đầu tư. Ngược lại, tự xây cổng khách hàng/giao dịch từ đầu thì phí — Odoo có sẵn.
> Lấy điểm mạnh của cả hai.

---

## 1. Ba mức tích hợp (chọn theo nhu cầu, làm dần)

| Mức | Làm gì | Khi nào |
|---|---|---|
| **A. Lead in** (đã mô tả) | Form wholesale/club → Odoo CRM | Làm ngay (doc 03) |
| **B. Data out** | Menu/sản phẩm/tồn đọc từ Odoo về Next.js | Khi muốn quản lý giá/hàng ở Odoo |
| **C. Commerce** | Đơn online/cổng KH dùng Odoo | Khi cần bán online/B2B self-serve |

Hiện tại danh mục đồ uống nằm trong code:
[`steersman-site/src/lib/content/drinks.ts`](../../steersman-site/src/lib/content/drinks.ts).
Đó là khởi điểm tốt. Mức B chỉ cần khi bạn muốn đổi giá/ẩn món **không phải sửa code**.

---

## 2. Mức B — đồng bộ sản phẩm Odoo → website (tùy chọn)

Map `product.template` (Odoo) ↔ `Drink` (website):

| Odoo `product.template` | Website `Drink` |
|---|---|
| `name` | `name` |
| `default_code` | `slug` (chuẩn hóa) |
| `list_price` | `prices[]` |
| `x_abv`, `x_ibu` (custom field qua Studio) | `abv`, `ibu` |
| tồn kho (`stock.quant`) | `available` (ẩn nếu hết) |

Ví dụ endpoint Next.js đọc sản phẩm từ Odoo:

```ts
// steersman-site/src/app/api/products/route.ts
import { odoo } from "../../../../steersman-odoo/src/index.js";

export const revalidate = 600; // cache 10 phút, đừng gọi Odoo mỗi request

export async function GET() {
  const rows = await odoo.searchRead("product.template",
    [["sale_ok", "=", true], ["default_code", "like", "BEER-"]],
    { fields: ["name", "default_code", "list_price", "description_sale"] });
  return Response.json(rows);
}
```

> **Lưu ý hiệu năng/độ bền:** luôn **cache** (ISR `revalidate`) và có **fallback** về
> `drinks.ts` nếu Odoo lỗi — website công khai không bao giờ được sập vì backend.

**Custom field `x_abv`/`x_ibu`:** tạo bằng **Studio** (có trong Enterprise/Odoo.sh) trên
`product.template`, không cần code.

---

## 3. Quan hệ với Sanity CMS (trong plan.md)

- **Sanity** giữ nội dung biên tập: bài blog, sự kiện, story, ảnh.
- **Odoo** giữ dữ liệu vận hành: sản phẩm, giá, tồn, đơn.
- Đừng để hai nơi cùng "sở hữu" một dữ liệu. Sản phẩm/giá → Odoo là nguồn. Nội dung
  marketing → Sanity là nguồn. Rõ ranh giới = không xung đột.

---

## 4. Triển khai

- Đặt biến `ODOO_URL/DB/LOGIN/API_KEY` trong **Vercel → Environment Variables**.
- Các route gọi Odoo phải chạy **Node runtime** (`export const runtime = "nodejs"`), như
  route leads sẵn có.
- Không gọi Odoo từ client component (lộ key). Luôn qua **API route / server component**.

→ Phần khách đăng nhập xem [doc 10 · Cổng khách hàng](10-customer-portal.md).
