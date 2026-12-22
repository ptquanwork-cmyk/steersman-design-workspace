import { randomUUID } from "crypto";
import { createWebsiteLeadInOdoo } from "./odoo";

/**
 * Lead intake for POST /api/leads. Three lead types (plan §51):
 *  - wholesale → sales@steersman-brewery.com
 *  - contact   → info@steersman-brewery.com
 *  - club      → info@steersman-brewery.com
 * Plus a Google Sheet "Steersman Website Leads" (tab per type).
 *
 * Delivery succeeds if AT LEAST ONE destination accepts the lead; remaining
 * failures are logged with the submission ID (plan §60). Everything degrades
 * gracefully: with no credentials configured, the lead is logged server-side
 * and still reported as received so local/dev flows work end-to-end.
 */

export type LeadType = "wholesale" | "contact" | "club";

export interface BaseLead {
  type: LeadType;
  locale?: string;
  // anti-spam
  token?: string; // Turnstile token
  company_website?: string; // honeypot (must stay empty)
}

export interface WholesaleLead extends BaseLead {
  type: "wholesale";
  businessName: string;
  contactName: string;
  email: string;
  phone?: string;
  location: string;
  products?: string;
  estimatedVolume?: string;
  notes?: string;
}

export interface ContactLead extends BaseLead {
  type: "contact";
  name: string;
  email: string;
  subject: string;
  message: string;
}

export interface ClubLead extends BaseLead {
  type: "club";
  name: string;
  email?: string;
  phone?: string;
  city?: string;
  consent: boolean;
}

export type Lead = WholesaleLead | ContactLead | ClubLead;

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export interface ValidationResult {
  ok: boolean;
  errors: string[];
  lead?: Lead;
}

function str(v: unknown): string {
  return typeof v === "string" ? v.trim() : "";
}

/** Server-side validation. Returns a normalised lead or a list of errors. */
export function validateLead(body: Record<string, unknown>): ValidationResult {
  const errors: string[] = [];
  const type = str(body.type) as LeadType;

  // Honeypot — silently reject (treated as spam upstream).
  const honeypot = str(body.company_website);

  if (type === "wholesale") {
    const lead: WholesaleLead = {
      type,
      locale: str(body.locale) || undefined,
      token: str(body.token) || undefined,
      company_website: honeypot,
      businessName: str(body.businessName),
      contactName: str(body.contactName),
      email: str(body.email),
      phone: str(body.phone) || undefined,
      location: str(body.location),
      products: str(body.products) || undefined,
      estimatedVolume: str(body.estimatedVolume) || undefined,
      notes: str(body.notes) || undefined,
    };
    if (!lead.businessName) errors.push("businessName");
    if (!lead.contactName) errors.push("contactName");
    if (!EMAIL_RE.test(lead.email)) errors.push("email");
    if (!lead.location) errors.push("location");
    return { ok: errors.length === 0, errors, lead: errors.length ? undefined : lead };
  }

  if (type === "contact") {
    const lead: ContactLead = {
      type,
      locale: str(body.locale) || undefined,
      token: str(body.token) || undefined,
      company_website: honeypot,
      name: str(body.name),
      email: str(body.email),
      subject: str(body.subject),
      message: str(body.message),
    };
    if (!lead.name) errors.push("name");
    if (!EMAIL_RE.test(lead.email)) errors.push("email");
    if (!lead.subject) errors.push("subject");
    if (!lead.message) errors.push("message");
    return { ok: errors.length === 0, errors, lead: errors.length ? undefined : lead };
  }

  if (type === "club") {
    const lead: ClubLead = {
      type,
      locale: str(body.locale) || undefined,
      token: str(body.token) || undefined,
      company_website: honeypot,
      name: str(body.name),
      email: str(body.email) || undefined,
      phone: str(body.phone) || undefined,
      city: str(body.city) || undefined,
      consent: body.consent === true || body.consent === "true" || body.consent === "on",
    };
    if (!lead.name) errors.push("name");
    if (!lead.email && !lead.phone) errors.push("contact"); // need at least one channel
    if (lead.email && !EMAIL_RE.test(lead.email)) errors.push("email");
    if (!lead.consent) errors.push("consent");
    return { ok: errors.length === 0, errors, lead: errors.length ? undefined : lead };
  }

  return { ok: false, errors: ["type"] };
}

export function isHoneypotTripped(body: Record<string, unknown>): boolean {
  return str(body.company_website).length > 0;
}

/** Cloudflare Turnstile verification. Skipped (passes) when no secret is set. */
export async function verifyTurnstile(token: string | undefined, ip?: string): Promise<boolean> {
  const secret = process.env.TURNSTILE_SECRET_KEY;
  if (!secret) return true; // not configured → don't block local/dev
  if (!token) return false;
  try {
    const form = new URLSearchParams();
    form.append("secret", secret);
    form.append("response", token);
    if (ip) form.append("remoteip", ip);
    const res = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", {
      method: "POST",
      body: form,
    });
    const data = (await res.json()) as { success?: boolean };
    return Boolean(data.success);
  } catch {
    return false;
  }
}

function routeEmail(type: LeadType): string {
  if (type === "wholesale") return process.env.WHOLESALE_TO_EMAIL ?? "sales@steersman-brewery.com";
  return process.env.CONTACT_TO_EMAIL ?? "info@steersman-brewery.com";
}

function leadSubject(lead: Lead, id: string): string {
  switch (lead.type) {
    case "wholesale":
      return `[Wholesale] ${lead.businessName} — ${id}`;
    case "contact":
      return `[Contact] ${lead.subject} — ${id}`;
    case "club":
      return `[Beer Club] ${lead.name} — ${id}`;
  }
}

function leadToRows(lead: Lead): [string, string][] {
  const e = Object.entries(lead).filter(
    ([k]) => !["token", "company_website"].includes(k),
  ) as [string, unknown][];
  return e.map(([k, v]) => [k, v == null ? "" : String(v)]);
}

function leadEmailHtml(lead: Lead, id: string): string {
  const rows = leadToRows(lead)
    .map(
      ([k, v]) =>
        `<tr><td style="padding:4px 12px 4px 0;color:#555;text-transform:capitalize">${k}</td><td style="padding:4px 0"><strong>${escapeHtml(
          v,
        )}</strong></td></tr>`,
    )
    .join("");
  return `<div style="font-family:system-ui,sans-serif">
    <h2 style="margin:0 0 4px">New ${lead.type} lead</h2>
    <p style="margin:0 0 12px;color:#888">Submission ID: ${id}</p>
    <table style="border-collapse:collapse">${rows}</table>
  </div>`;
}

function escapeHtml(s: string): string {
  return s.replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c] as string,
  );
}

async function sendViaResend(lead: Lead, id: string): Promise<boolean> {
  const apiKey = process.env.RESEND_API_KEY;
  if (!apiKey) return false;
  const from = process.env.LEADS_FROM_EMAIL ?? "Steersman Website <website@steersman-brewery.com>";
  try {
    const res = await fetch("https://api.resend.com/emails", {
      method: "POST",
      headers: {
        Authorization: `Bearer ${apiKey}`,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        from,
        to: [routeEmail(lead.type)],
        reply_to: "email" in lead && lead.email ? lead.email : undefined,
        subject: leadSubject(lead, id),
        html: leadEmailHtml(lead, id),
      }),
    });
    return res.ok;
  } catch {
    return false;
  }
}

async function sendToSheet(lead: Lead, id: string): Promise<boolean> {
  const url = process.env.GOOGLE_SHEETS_WEBHOOK_URL;
  if (!url) return false;
  try {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        tab: lead.type, // one tab per lead type
        submissionId: id,
        receivedAt: new Date().toISOString(),
        data: Object.fromEntries(leadToRows(lead)),
      }),
    });
    return res.ok;
  } catch {
    return false;
  }
}

/**
 * Push every website form into Odoo CRM (crm.lead). Full integration:
 * ../../steersman-odoo.
 */
async function sendToOdoo(lead: Lead, id: string): Promise<boolean> {
  if (!process.env.ODOO_API_KEY) return false;
  try {
    const leadId = await createWebsiteLeadInOdoo({
      type: lead.type,
      title: leadSubject(lead, id),
      contactName: lead.type === "wholesale" ? lead.contactName : lead.name,
      email: lead.email,
      phone: "phone" in lead ? lead.phone : undefined,
      companyName: lead.type === "wholesale" ? lead.businessName : undefined,
      city:
        lead.type === "wholesale"
          ? lead.location
          : lead.type === "club"
            ? lead.city
            : undefined,
      details: leadToRows(lead).map(([key, value]) => `${key}: ${value}`),
      locale: lead.locale,
      submissionId: id,
    });
    return leadId > 0;
  } catch (err) {
    console.error(`[leads] ${id} Odoo CRM failed`, err);
    return false;
  }
}

export interface DeliveryResult {
  submissionId: string;
  delivered: boolean;
  channels: { email: boolean; sheet: boolean; odoo: boolean };
}

export async function deliverLead(lead: Lead): Promise<DeliveryResult> {
  const submissionId = randomUUID().split("-")[0].toUpperCase();
  const [email, sheet, odoo] = await Promise.all([
    sendViaResend(lead, submissionId),
    sendToSheet(lead, submissionId),
    sendToOdoo(lead, submissionId),
  ]);

  const anyConfigured = Boolean(
    process.env.RESEND_API_KEY ||
      process.env.GOOGLE_SHEETS_WEBHOOK_URL ||
      process.env.ODOO_API_KEY,
  );

  // No destinations configured → log and treat as received (dev-friendly).
  if (!anyConfigured) {
    console.info(`[leads] ${submissionId} (${lead.type}) received (no delivery configured):`, lead);
    return { submissionId, delivered: true, channels: { email, sheet, odoo } };
  }

  const delivered = email || sheet || odoo;
  if (!delivered) {
    console.error(`[leads] ${submissionId} (${lead.type}) FAILED all channels`, {
      email,
      sheet,
      odoo,
    });
  } else if (!email || !sheet) {
    console.warn(`[leads] ${submissionId} (${lead.type}) partial delivery`, { email, sheet, odoo });
  }
  return { submissionId, delivered, channels: { email, sheet, odoo } };
}
