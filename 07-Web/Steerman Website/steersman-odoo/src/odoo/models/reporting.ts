import { odoo } from "../client.js";

/**
 * Truy van tong hop POS phuc vu dashboard / AI reporting.
 * Tong hop client-side bang search_read (Odoo 19 da bo read_group RPC).
 */

export interface ProductSales {
  product: string;
  qty: number;
  revenue: number;
}

/** Khoang ngay [from, to) dang 'YYYY-MM-DD'. */
export interface DateRange {
  from: string;
  to: string;
}

interface PosLine {
  product_id: [number, string] | false;
  qty: number;
  price_subtotal: number;
}

/** Doanh thu POS theo san pham trong khoang ngay (taproom). */
export async function posSalesByProduct(range: DateRange): Promise<ProductSales[]> {
  const lines = await odoo.searchRead<PosLine>("pos.order.line",
    [["order_id.date_order", ">=", `${range.from} 00:00:00`], ["order_id.date_order", "<", `${range.to} 00:00:00`]],
    { fields: ["product_id", "qty", "price_subtotal"] });
  const map = new Map<string, { qty: number; rev: number }>();
  for (const l of lines) {
    if (!l.product_id) continue;
    const n = l.product_id[1];
    const e = map.get(n) ?? { qty: 0, rev: 0 };
    e.qty += l.qty ?? 0;
    e.rev += l.price_subtotal ?? 0;
    map.set(n, e);
  }
  return [...map.entries()]
    .map(([product, e]) => ({ product, qty: e.qty, revenue: e.rev }))
    .sort((a, b) => b.revenue - a.revenue);
}

/** Tong doanh thu POS + so don trong khoang ngay. */
export async function posSummary(range: DateRange): Promise<{ orders: number; revenue: number }> {
  const orders = await odoo.searchRead<{ amount_total: number }>("pos.order",
    [["date_order", ">=", `${range.from} 00:00:00`], ["date_order", "<", `${range.to} 00:00:00`],
     ["state", "in", ["paid", "done", "invoiced"]]],
    { fields: ["amount_total"] });
  return { orders: orders.length, revenue: orders.reduce((s, o) => s + (o.amount_total ?? 0), 0) };
}
