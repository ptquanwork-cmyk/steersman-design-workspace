import { odoo } from "../client.js";

/**
 * res.partner = danh ba dung chung cho KHACH HANG (customer_rank > 0)
 * va NHA CUNG CAP (supplier_rank > 0). Mot ban ghi co the la ca hai.
 */
export interface Partner {
  id: number;
  name: string;
  email: string | false;
  phone: string | false;
  is_company: boolean;
  customer_rank: number;
  supplier_rank: number;
  city: string | false;
}

const FIELDS = [
  "name",
  "email",
  "phone",
  "is_company",
  "customer_rank",
  "supplier_rank",
  "city",
];

export function listCustomers(limit = 50): Promise<Partner[]> {
  return odoo.searchRead<Partner>("res.partner", [["customer_rank", ">", 0]], {
    fields: FIELDS,
    limit,
    order: "name asc",
  });
}

export function listVendors(limit = 50): Promise<Partner[]> {
  return odoo.searchRead<Partner>("res.partner", [["supplier_rank", ">", 0]], {
    fields: FIELDS,
    limit,
    order: "name asc",
  });
}

export async function findPartnerByEmail(email: string): Promise<Partner | null> {
  const rows = await odoo.searchRead<Partner>(
    "res.partner",
    [["email", "=ilike", email]],
    { fields: FIELDS, limit: 1 },
  );
  return rows[0] ?? null;
}

/**
 * Tao moi neu chua co (theo email), nguoc lai tra ve ban ghi cu.
 * Tranh tao trung danh ba khi lead tu website day vao nhieu lan.
 */
export async function upsertPartnerByEmail(values: {
  name: string;
  email: string;
  phone?: string;
  is_company?: boolean;
  city?: string;
}): Promise<number> {
  const existing = await findPartnerByEmail(values.email);
  if (existing) return existing.id;
  return odoo.create("res.partner", { ...values, customer_rank: 1 });
}
