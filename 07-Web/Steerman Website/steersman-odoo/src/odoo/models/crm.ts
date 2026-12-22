import { odoo } from "../client.js";

/**
 * crm.lead = Lead/Co hoi ban hang.
 *
 * Diem tich hop quan trong: form "Wholesale" tren website (steersman-site,
 * POST /api/leads, type="wholesale") se tao mot crm.lead o day -> doi sale
 * lam viec ngay tren pipeline Odoo thay vi chi nhan email.
 */

export interface WholesaleLeadInput {
  businessName: string;
  contactName: string;
  email: string;
  phone?: string;
  location?: string;
  products?: string;
  estimatedVolume?: string;
  notes?: string;
  locale?: string;
}

export interface CrmLead {
  id: number;
  name: string;
  contact_name: string | false;
  partner_name: string | false;
  email_from: string | false;
  stage_id: [number, string] | false;
}

/** Tao opportunity tu lead wholesale cua website. Tra ve id crm.lead. */
export async function createWholesaleLead(input: WholesaleLeadInput): Promise<number> {
  const description = [
    input.notes ? `Ghi chu: ${input.notes}` : null,
    input.products ? `San pham quan tam: ${input.products}` : null,
    input.estimatedVolume ? `San luong uoc tinh: ${input.estimatedVolume}` : null,
    input.location ? `Dia diem: ${input.location}` : null,
    input.locale ? `Ngon ngu form: ${input.locale}` : null,
    "Nguon: Website Steersman (form Wholesale)",
  ]
    .filter(Boolean)
    .join("\n");

  return odoo.create("crm.lead", {
    name: `[Wholesale] ${input.businessName}`,
    type: "opportunity",
    contact_name: input.contactName,
    partner_name: input.businessName,
    email_from: input.email,
    phone: input.phone || false,
    city: input.location || false,
    description,
  });
}

/** Doc nhanh pipeline (cho staff dashboard). */
export function listPipeline(limit = 50): Promise<CrmLead[]> {
  return odoo.searchRead<CrmLead>("crm.lead", [["type", "=", "opportunity"]], {
    fields: ["name", "contact_name", "partner_name", "email_from", "stage_id"],
    limit,
    order: "create_date desc",
  });
}
