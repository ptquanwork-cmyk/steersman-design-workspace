/**
 * Soi chi tiet san pham dang co trong Odoo.
 * Chay:  npm run inspect:products
 *
 * Giup biet 7 san pham san co la gi, da bat ton kho/lot tracking chua.
 */
import { odoo, OdooError } from "../odoo/client.js";

interface ProductTmpl {
  id: number;
  name: string;
  default_code: string | false;
  list_price: number;
  standard_price: number;
  type: string;
  is_storable?: boolean;
  tracking?: string;
  sale_ok: boolean;
  purchase_ok: boolean;
  qty_available: number;
  categ_id: [number, string] | false;
  barcode: string | false;
  active: boolean;
}

const FIELDS = [
  "name",
  "default_code",
  "list_price",
  "standard_price",
  "type",
  "is_storable",
  "tracking",
  "sale_ok",
  "purchase_ok",
  "qty_available",
  "categ_id",
  "barcode",
  "active",
];

async function main(): Promise<void> {
  // active_test:false -> thay ca san pham da archive.
  const rows = await odoo.searchRead<ProductTmpl>("product.template", [], {
    fields: FIELDS,
    order: "id asc",
    context: { active_test: false },
  });

  console.log(`\n=== ${rows.length} san pham (product.template) ===\n`);
  for (const p of rows) {
    console.log(`#${p.id}  ${p.name}${p.active ? "" : "  [ARCHIVED]"}`);
    console.log(`     SKU        : ${p.default_code || "(trong)"}`);
    console.log(`     Loai       : ${p.type}${p.is_storable != null ? `  storable=${p.is_storable}` : ""}`);
    console.log(`     Tracking   : ${p.tracking ?? "(n/a)"}`);
    console.log(`     Gia ban    : ${fmt(p.list_price)}   Gia von: ${fmt(p.standard_price)}`);
    console.log(`     Ton kho    : ${p.qty_available}`);
    console.log(`     Ban/Mua    : sale_ok=${p.sale_ok}  purchase_ok=${p.purchase_ok}`);
    console.log(`     Nhom       : ${p.categ_id ? p.categ_id[1] : "(khong)"}`);
    console.log(`     Barcode    : ${p.barcode || "(trong)"}`);
    console.log("");
  }

  console.log("Ghi chu: bia thanh pham nen co  type/storable = storable  va  tracking = lot.");
}

function fmt(n: number): string {
  return new Intl.NumberFormat("vi-VN").format(n ?? 0);
}

main().catch((err: unknown) => {
  if (err instanceof OdooError) {
    console.error("\n❌ Loi Odoo:", err.message);
    if (err.debug) console.error("\n--- chi tiet ---\n" + err.debug);
  } else {
    console.error("\n❌ Loi:", err instanceof Error ? err.message : err);
  }
  process.exit(1);
});
