/**
 * Minimal, self-contained Odoo JSON-RPC client for the website.
 *
 * Why a copy here (instead of importing ../../steersman-odoo): the site deploys
 * to Vercel on its own, so everything it ships must live inside steersman-site.
 * This file does ONLY what the site needs — push a wholesale lead into Odoo CRM.
 * The full typed integration layer + all docs live in the sibling `steersman-odoo`.
 *
 * Configure via env (Vercel → Project → Settings → Environment Variables):
 *   ODOO_URL, ODOO_DB, ODOO_LOGIN, ODOO_API_KEY
 * If ODOO_API_KEY is unset, callers skip Odoo (graceful degradation).
 */

interface OdooEnv {
  url: string;
  db: string;
  login: string;
  apiKey: string;
}

function readEnv(): OdooEnv | null {
  const url = process.env.ODOO_URL;
  const db = process.env.ODOO_DB;
  const login = process.env.ODOO_LOGIN;
  const apiKey = process.env.ODOO_API_KEY;
  if (!url || !db || !login || !apiKey) return null;
  // Normalize to the instance root so we can append "/jsonrpc".
  const base = url
    .trim()
    .replace(/\/+$/, "")
    .replace(/\/(odoo|web)$/i, "")
    .replace(/\/+$/, "");
  return { url: base, db, login, apiKey };
}

async function rpc<T>(
  base: string,
  service: string,
  method: string,
  args: unknown[],
): Promise<T> {
  const res = await fetch(`${base}/jsonrpc`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      jsonrpc: "2.0",
      method: "call",
      id: Date.now(),
      params: { service, method, args },
    }),
  });
  if (!res.ok) throw new Error(`Odoo HTTP ${res.status}`);
  const payload = (await res.json()) as {
    result?: T;
    error?: { message: string; data?: { message?: string } };
  };
  if (payload.error) {
    throw new Error(`Odoo RPC: ${payload.error.data?.message || payload.error.message}`);
  }
  return payload.result as T;
}

export interface WebsiteLeadInput {
  type: "wholesale" | "contact" | "club";
  title: string;
  contactName: string;
  email?: string;
  phone?: string;
  companyName?: string;
  city?: string;
  details: string[];
  locale?: string;
  submissionId?: string;
}

/**
 * Create a crm.lead from any website form. Wholesale becomes an opportunity;
 * contact and club submissions stay as leads for triage.
 * Returns the new record id. Throws if Odoo isn't configured or the call fails
 * (the caller in leads.ts catches and degrades gracefully).
 */
export async function createWebsiteLeadInOdoo(input: WebsiteLeadInput): Promise<number> {
  const env = readEnv();
  if (!env) throw new Error("Odoo not configured (ODOO_URL/DB/LOGIN/API_KEY)");

  const uid = await rpc<number | false>(env.url, "common", "authenticate", [
    env.db,
    env.login,
    env.apiKey,
    {},
  ]);
  if (!uid) throw new Error("Odoo authentication failed");

  const description = [
    ...input.details,
    input.locale ? `Ngôn ngữ form: ${input.locale}` : null,
    input.submissionId ? `Mã submission: ${input.submissionId}` : null,
    `Nguồn: Website Steersman (form ${input.type})`,
  ]
    .filter(Boolean)
    .join("\n");

  return rpc<number>(env.url, "object", "execute_kw", [
    env.db,
    uid,
    env.apiKey,
    "crm.lead",
    "create",
    [
      {
        name: input.title,
        type: input.type === "wholesale" ? "opportunity" : "lead",
        contact_name: input.contactName,
        partner_name: input.companyName || false,
        email_from: input.email || false,
        phone: input.phone || false,
        city: input.city || false,
        description,
      },
    ],
  ]);
}
