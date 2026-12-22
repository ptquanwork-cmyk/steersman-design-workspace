/**
 * Real AI operations report (English) powered by OpenAI.
 * Pulls a compact LIVE summary from Odoo, asks the model to write a brief.
 *
 * Aggregation is done client-side via search_read (Odoo 19 removed the public
 * read_group RPC method), which is fine for these small volumes.
 *
 * Used by:  npm run report   (src/scripts/run-report.ts)
 *           live server /api/report (steersman-ops-demo/server.mjs)
 */
import { odoo } from "../odoo/client.js";

const OPENAI_URL = "https://api.openai.com/v1/chat/completions";

export interface OdooSummary {
  date: string;
  products: number;
  customers: number;
  wholesale: { orders: number; revenue: number };
  topCustomers: { name: string; revenue: number }[];
  purchases: { orders: number; spend: number };
  production: { state: string; qty: number; count: number }[];
  crm: { stage: string; count: number; expected: number }[];
  invoicing: { unpaidCount: number; unpaidAmount: number };
  lowStock: { name: string; onHand: number }[];
}

type M2O = [number, string] | false;
const sum = (arr: number[]) => arr.reduce((s, n) => s + (n || 0), 0);

/** Gather a compact, aggregated snapshot from Odoo (small search_read calls). */
export async function gatherOdooSummary(): Promise<OdooSummary> {
  const sos = await odoo.searchRead<{ amount_total: number; partner_id: M2O }>(
    "sale.order", [["state", "in", ["sale", "done"]]], { fields: ["amount_total", "partner_id"] });
  const byCust = new Map<string, number>();
  for (const o of sos) if (o.partner_id) byCust.set(o.partner_id[1], (byCust.get(o.partner_id[1]) || 0) + (o.amount_total || 0));
  const topCustomers = [...byCust.entries()].sort((a, b) => b[1] - a[1]).slice(0, 5).map(([name, revenue]) => ({ name, revenue }));

  const pos = await odoo.searchRead<{ amount_total: number }>(
    "purchase.order", [["state", "in", ["purchase", "done"]]], { fields: ["amount_total"] });

  const mos = await odoo.searchRead<{ state: string; product_qty: number }>(
    "mrp.production", [], { fields: ["state", "product_qty"] });
  const moMap = new Map<string, { qty: number; count: number }>();
  for (const m of mos) { const e = moMap.get(m.state) || { qty: 0, count: 0 }; e.qty += m.product_qty || 0; e.count++; moMap.set(m.state, e); }

  const leads = await odoo.searchRead<{ stage_id: M2O; expected_revenue: number }>(
    "crm.lead", [["type", "=", "opportunity"]], { fields: ["stage_id", "expected_revenue"] });
  const stageMap = new Map<string, { count: number; expected: number }>();
  for (const l of leads) { const n = l.stage_id ? l.stage_id[1] : "—"; const e = stageMap.get(n) || { count: 0, expected: 0 }; e.count++; e.expected += l.expected_revenue || 0; stageMap.set(n, e); }

  const products = await odoo.searchCount("product.template", [["sale_ok", "=", true]]);
  const customers = await odoo.searchCount("res.partner", [["customer_rank", ">", 0]]);

  let invoicing = { unpaidCount: 0, unpaidAmount: 0 };
  try {
    const invs = await odoo.searchRead<{ amount_residual: number }>("account.move",
      [["move_type", "=", "out_invoice"], ["payment_state", "in", ["not_paid", "partial"]], ["state", "=", "posted"]],
      { fields: ["amount_residual"] });
    invoicing = { unpaidCount: invs.length, unpaidAmount: sum(invs.map((i) => i.amount_residual)) };
  } catch { /* accounting may have no posted invoices yet */ }

  let lowStock: { name: string; onHand: number }[] = [];
  try {
    const quants = await odoo.searchRead<{ product_id: M2O; quantity: number }>("stock.quant",
      [["location_id.usage", "=", "internal"]], { fields: ["product_id", "quantity"] });
    const s = new Map<string, number>();
    for (const q of quants) if (q.product_id) s.set(q.product_id[1], (s.get(q.product_id[1]) || 0) + (q.quantity || 0));
    lowStock = [...s.entries()].sort((a, b) => a[1] - b[1]).slice(0, 6).map(([name, onHand]) => ({ name, onHand: Math.round(onHand) }));
  } catch { /* no stock yet */ }

  return {
    date: new Date().toISOString().slice(0, 10),
    products, customers,
    wholesale: { orders: sos.length, revenue: sum(sos.map((o) => o.amount_total)) },
    topCustomers,
    purchases: { orders: pos.length, spend: sum(pos.map((o) => o.amount_total)) },
    production: [...moMap.entries()].map(([state, v]) => ({ state, qty: Math.round(v.qty), count: v.count })),
    crm: [...stageMap.entries()].map(([stage, v]) => ({ stage, count: v.count, expected: v.expected })),
    invoicing, lowStock,
  };
}

async function callOpenAI(system: string, user: string): Promise<string> {
  const key = process.env.OPENAI_API_KEY;
  if (!key) throw new Error("Missing OPENAI_API_KEY");
  const res = await fetch(OPENAI_URL, {
    method: "POST",
    headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
    body: JSON.stringify({
      model: process.env.OPENAI_REPORT_MODEL ?? "gpt-4o-mini",
      temperature: 0.4,
      messages: [{ role: "system", content: system }, { role: "user", content: user }],
    }),
  });
  if (!res.ok) throw new Error(`OpenAI HTTP ${res.status}: ${(await res.text()).slice(0, 200)}`);
  const j = (await res.json()) as { choices?: { message?: { content?: string } }[] };
  return j.choices?.[0]?.message?.content ?? "(no content)";
}

async function callClaude(system: string, user: string): Promise<string> {
  const key = process.env.ANTHROPIC_API_KEY;
  if (!key) throw new Error("Missing ANTHROPIC_API_KEY");
  const res = await fetch("https://api.anthropic.com/v1/messages", {
    method: "POST",
    headers: { "x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json" },
    body: JSON.stringify({
      model: process.env.AI_REPORT_MODEL ?? "claude-sonnet-4-6",
      max_tokens: 1200, system, messages: [{ role: "user", content: user }],
    }),
  });
  if (!res.ok) throw new Error(`Anthropic HTTP ${res.status}: ${(await res.text()).slice(0, 200)}`);
  const j = (await res.json()) as { content?: { text?: string }[] };
  return j.content?.[0]?.text ?? "(no content)";
}

const SYSTEM = [
  "You are the operations analyst for Steersman Brewery, a craft beer brewery and taproom in Ho Chi Minh City.",
  "Write a concise English operations brief from the JSON data provided. Use Markdown.",
  "Structure: (1) Headline summary (2–3 sentences). (2) Sales & wholesale. (3) Production & inventory.",
  "(4) Cash & receivables. (5) Sales pipeline. (6) 2–3 concrete recommended actions.",
  "All money is Vietnamese Dong (VND). Be specific and use the numbers given. Never invent data not present.",
].join(" ");

const usd = new Intl.NumberFormat("en-US");
const vnd = (n: number) => usd.format(Math.round(n)) + " VND";

/** Deterministic, data-driven brief used when no LLM is available. */
function buildFallbackMarkdown(d: OdooSummary): string {
  const pipeline = d.crm.reduce((s, c) => s + c.expected, 0);
  const openLeads = d.crm.filter((c) => !/won/i.test(c.stage)).reduce((s, c) => s + c.count, 0);
  const top = d.topCustomers.slice(0, 3).map((c) => `${c.name} (${vnd(c.revenue)})`).join(", ") || "—";
  const prod = d.production.map((p) => `${p.count} ${p.state} (${usd.format(p.qty)} units)`).join(", ") || "no orders";
  const recs: string[] = [];
  if (d.invoicing.unpaidAmount > 0) recs.push(`Follow up on **${d.invoicing.unpaidCount} unpaid invoice(s)** totalling ${vnd(d.invoicing.unpaidAmount)}.`);
  if (d.lowStock.length) recs.push(`Review low stock: ${d.lowStock.slice(0, 3).map((s) => `${s.name} (${s.onHand})`).join(", ")} — schedule a brew or restock.`);
  if (openLeads > 0) recs.push(`Progress **${openLeads} open wholesale lead(s)** worth ${vnd(pipeline)} in the pipeline.`);
  if (!recs.length) recs.push("Keep the current cadence; no urgent operational flags.");
  return [
    `## Summary`,
    `Across current records, wholesale has booked **${vnd(d.wholesale.revenue)}** over **${d.wholesale.orders} order(s)**, against **${vnd(d.purchases.spend)}** of purchasing. ${d.products} sellable products, ${d.customers} customers on file.`,
    ``,
    `## Sales & Wholesale`,
    `- Wholesale revenue: **${vnd(d.wholesale.revenue)}** (${d.wholesale.orders} orders)`,
    `- Top customers: ${top}`,
    ``,
    `## Production & Inventory`,
    `- Manufacturing orders: ${prod}`,
    `- Low stock: ${d.lowStock.length ? d.lowStock.map((s) => `${s.name} (${s.onHand})`).join(", ") : "none flagged"}`,
    ``,
    `## Cash & Receivables`,
    `- Unpaid customer invoices: **${d.invoicing.unpaidCount}** = ${vnd(d.invoicing.unpaidAmount)}`,
    `- Purchasing spend: ${vnd(d.purchases.spend)} (${d.purchases.orders} orders)`,
    ``,
    `## Sales Pipeline`,
    ...d.crm.map((c) => `- ${c.stage}: ${c.count} lead(s), ${vnd(c.expected)} expected`),
    ``,
    `## Recommended Actions`,
    ...recs.map((r) => `- ${r}`),
  ].join("\n");
}

export interface ReportResult { markdown: string; data: OdooSummary; model: string; }

export async function generateReport(): Promise<ReportResult> {
  const data = await gatherOdooSummary();
  const user = "Operations data (JSON):\n" + JSON.stringify(data, null, 2);
  try {
    if (process.env.OPENAI_API_KEY) {
      return { markdown: await callOpenAI(SYSTEM, user), data, model: process.env.OPENAI_REPORT_MODEL ?? "gpt-4o-mini" };
    }
    if (process.env.ANTHROPIC_API_KEY) {
      return { markdown: await callClaude(SYSTEM, user), data, model: process.env.AI_REPORT_MODEL ?? "claude-sonnet-4-6" };
    }
    throw new Error("No LLM key configured");
  } catch (err) {
    const reason = err instanceof Error ? err.message : String(err);
    const note = `\n\n> ℹ️ _AI narrative unavailable (${reason}). Showing a data-driven summary. ` +
      `Add OpenAI billing at platform.openai.com (or set ANTHROPIC_API_KEY) to enable the AI-written version._`;
    return { markdown: buildFallbackMarkdown(data) + note, data, model: "data-driven fallback" };
  }
}

