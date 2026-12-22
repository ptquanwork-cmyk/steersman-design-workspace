import { odoo } from "../client.js";

/**
 * sale.order = don ban (chu yeu cho WHOLESALE B2B: quan bar, nha hang).
 * Don tu Customer Portal va don wholesale deu nam o day.
 */

export interface SaleOrder {
  id: number;
  name: string;
  partner_id: [number, string];
  state: string; // draft(quotation) | sent | sale | done | cancel
  amount_total: number;
  date_order: string;
}

export interface SaleOrderLineInput {
  productId: number;
  qty: number;
  priceUnit?: number; // bo trong de Odoo tu lay gia theo bang gia (pricelist)
}

const SO_FIELDS = ["name", "partner_id", "state", "amount_total", "date_order"];

export function listSaleOrders(limit = 50): Promise<SaleOrder[]> {
  return odoo.searchRead<SaleOrder>("sale.order", [], {
    fields: SO_FIELDS,
    limit,
    order: "date_order desc",
  });
}

/**
 * Tao bao gia (sale.order o trang thai draft).
 * Dung cu phap "command" cua Odoo: (0, 0, {...}) = tao dong moi.
 */
export function createQuotation(
  partnerId: number,
  lines: SaleOrderLineInput[],
): Promise<number> {
  return odoo.create("sale.order", {
    partner_id: partnerId,
    order_line: lines.map((l) => [
      0,
      0,
      {
        product_id: l.productId,
        product_uom_qty: l.qty,
        ...(l.priceUnit != null ? { price_unit: l.priceUnit } : {}),
      },
    ]),
  });
}
