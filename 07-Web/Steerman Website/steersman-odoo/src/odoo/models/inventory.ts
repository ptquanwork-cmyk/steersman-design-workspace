import { odoo } from "../client.js";

/**
 * Ton kho doc tu stock.quant (so luong thuc te theo san pham + vi tri kho).
 * Tong hop client-side (Odoo 19 da bo read_group RPC); volume nho nen nhe.
 */

export interface StockLine {
  product_id: [number, string];
  quantity: number; // tong ton (gom ca da dat truoc)
  available: number; // co the dung ngay (quantity - reserved)
}

interface Quant {
  product_id: [number, string] | false;
  quantity: number;
  reserved_quantity: number;
}

/** Ton kho theo san pham, chi cac vi tri kho noi bo (internal). */
export async function stockByProduct(): Promise<StockLine[]> {
  const quants = await odoo.searchRead<Quant>(
    "stock.quant", [["location_id.usage", "=", "internal"]],
    { fields: ["product_id", "quantity", "reserved_quantity"] });
  const map = new Map<number, { name: string; qty: number; res: number }>();
  for (const q of quants) {
    if (!q.product_id) continue;
    const [id, name] = q.product_id;
    const e = map.get(id) ?? { name, qty: 0, res: 0 };
    e.qty += q.quantity ?? 0;
    e.res += q.reserved_quantity ?? 0;
    map.set(id, e);
  }
  return [...map.entries()]
    .map(([id, e]) => ({ product_id: [id, e.name] as [number, string], quantity: e.qty, available: e.qty - e.res }))
    .sort((a, b) => a.available - b.available);
}

/** Danh sach san pham duoi nguong (mac dinh 24 don vi) — canh bao het hang. */
export async function lowStock(threshold = 24): Promise<StockLine[]> {
  const all = await stockByProduct();
  return all.filter((s) => s.available < threshold);
}
