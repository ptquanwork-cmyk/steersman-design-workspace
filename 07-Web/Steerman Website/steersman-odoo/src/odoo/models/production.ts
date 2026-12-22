import { odoo } from "../client.js";

/**
 * Brewery production = app Manufacturing (MRP) cua Odoo.
 *  - mrp.bom       = cong thuc (Bill of Materials): malt, hops, yeast, nuoc, bao bi.
 *  - mrp.production = lenh san xuat (mot me bia / mot batch).
 *
 * Moi me bia nen gan mot LOT (so lo) de truy xuat nguon goc + han su dung.
 * Xem chi tiet: docs/04-brewery-production.md
 */

export interface ManufacturingOrder {
  id: number;
  name: string; // vi du WH/MO/00012
  product_id: [number, string];
  product_qty: number;
  state: string; // draft | confirmed | progress | to_close | done | cancel
  date_start: string | false;
  lot_producing_id: [number, string] | false;
}

const MO_FIELDS = [
  "name",
  "product_id",
  "product_qty",
  "state",
  "date_start",
  "lot_producing_id",
];

/** Cac me dang san xuat / chua hoan tat (cho dashboard nha may). */
export function listOpenManufacturingOrders(limit = 50): Promise<ManufacturingOrder[]> {
  return odoo.searchRead<ManufacturingOrder>(
    "mrp.production",
    [["state", "not in", ["done", "cancel"]]],
    { fields: MO_FIELDS, limit, order: "date_start asc" },
  );
}

/** Tat ca cong thuc bia da khai bao. */
export function listBoms(limit = 100) {
  return odoo.searchRead(
    "mrp.bom",
    [],
    { fields: ["display_name", "product_tmpl_id", "product_qty"], limit },
  );
}

/**
 * Tao mot lenh san xuat (me bia) o trang thai draft.
 * productId = id cua product.product (variant) cua loai bia thanh pham.
 */
export function createManufacturingOrder(
  productId: number,
  qty: number,
): Promise<number> {
  return odoo.create("mrp.production", {
    product_id: productId,
    product_qty: qty,
  });
}
