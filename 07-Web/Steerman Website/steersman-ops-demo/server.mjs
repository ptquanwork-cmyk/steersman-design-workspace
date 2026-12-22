// ===========================================================================
// Steersman Ops Demo — LIVE server (zero dependencies).
// Run:  node server.mjs    then open http://localhost:8080
//
// Serves the dashboard and two live endpoints:
//   GET /api/live    -> dashboard data with key sections pulled LIVE from Odoo
//   GET /api/report  -> AI operations report (OpenAI, with data-driven fallback)
//
// Reads Odoo + OpenAI credentials from ../steersman-odoo/.env (never committed).
// ===========================================================================
import { createServer } from "node:http";
import { readFileSync, existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join, extname } from "node:path";

const __dirname = dirname(fileURLToPath(import.meta.url));
const PORT = process.env.PORT || 8080;

// --- env (parse ../steersman-odoo/.env) ------------------------------------
function loadEnv() {
  const p = join(__dirname, "../steersman-odoo/.env");
  const env = {};
  if (existsSync(p)) for (const line of readFileSync(p, "utf8").split("\n")) {
    const m = line.match(/^\s*([A-Z0-9_]+)\s*=\s*(.*?)\s*$/);
    if (!m) continue;
    let v = m[2];
    if ((v.startsWith('"') && v.endsWith('"')) || (v.startsWith("'") && v.endsWith("'"))) v = v.slice(1, -1);
    env[m[1]] = v;
  }
  return env;
}
const ENV = { ...loadEnv(), ...process.env };
const ODOO_URL = (ENV.ODOO_URL || "").replace(/\/+$/, "").replace(/\/(odoo|web)$/i, "");
const { ODOO_DB, ODOO_LOGIN, ODOO_API_KEY } = ENV;

// --- Odoo JSON-RPC ---------------------------------------------------------
let uid = null;
async function rpc(service, method, args) {
  const r = await fetch(ODOO_URL + "/jsonrpc", { method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ jsonrpc: "2.0", method: "call", id: Date.now(), params: { service, method, args } }) });
  const j = await r.json();
  if (j.error) throw new Error(j.error.data?.message || j.error.message);
  return j.result;
}
async function auth() { if (uid) return uid; uid = await rpc("common", "authenticate", [ODOO_DB, ODOO_LOGIN, ODOO_API_KEY, {}]); if (!uid) throw new Error("Odoo auth failed"); return uid; }
async function sr(model, domain, fields, opts = {}) { await auth(); return rpc("object", "execute_kw", [ODOO_DB, uid, ODOO_API_KEY, model, "search_read", [domain], { fields, ...opts }]); }
async function sc(model, domain) { await auth(); return rpc("object", "execute_kw", [ODOO_DB, uid, ODOO_API_KEY, model, "search_count", [domain]]); }

const base = () => JSON.parse(readFileSync(join(__dirname, "demo-data.json"), "utf8"));
const day10 = (s) => (s || "").slice(0, 10);
function mapStage(n) { n = (n || "").toLowerCase(); if (n.includes("won")) return "Won"; if (n.includes("negoti")) return "Negotiation"; if (n.includes("propos")) return "Proposal"; if (n.includes("qualif")) return "Qualified"; return "New"; }

// --- build LIVE data (override key sections of the base sample) -------------
async function buildLive() {
  const data = base();
  data.meta.source = "live";
  data.meta.generatedAt = new Date().toISOString();

  // Wholesale orders (sale.order) + lines
  const sos = await sr("sale.order", [["state", "!=", "cancel"]], ["name", "partner_id", "date_order", "amount_total", "state", "invoice_status"], { order: "date_order desc", limit: 80 });
  const ids = sos.map((o) => o.id);
  const lines = ids.length ? await sr("sale.order.line", [["order_id", "in", ids], ["display_type", "=", false]], ["order_id", "product_id", "product_uom_qty", "price_subtotal"]) : [];
  const lbo = {};
  for (const l of lines) { const oid = l.order_id[0]; (lbo[oid] = lbo[oid] || []).push({ product: l.product_id ? l.product_id[1] : "?", qty: l.product_uom_qty, unit: "unit", subtotal: l.price_subtotal }); }
  data.wholesaleOrders = sos.map((o) => ({ ref: o.name, partner: o.partner_id ? o.partner_id[1] : "?", city: "",
    date: day10(o.date_order), total: o.amount_total, state: o.state === "done" ? "done" : o.state === "sale" ? "sale" : "draft",
    invoiceState: o.invoice_status === "invoiced" ? "open" : o.invoice_status === "to invoice" ? "to_invoice" : "no", lines: lbo[o.id] || [] }));

  // Purchases (purchase.order)
  const pos = await sr("purchase.order", [["state", "!=", "cancel"]], ["name", "partner_id", "date_order", "amount_total", "state"], { order: "date_order desc", limit: 60 });
  data.purchases = pos.map((o) => ({ ref: o.name, vendor: o.partner_id ? o.partner_id[1] : "?", date: day10(o.date_order),
    total: o.amount_total, state: (o.state === "purchase" || o.state === "done") ? "purchase" : "draft", received: o.state === "purchase" || o.state === "done", lines: [] }));

  // CRM (crm.lead)
  const leads = await sr("crm.lead", [["type", "=", "opportunity"]], ["partner_name", "name", "stage_id", "expected_revenue", "city"], { limit: 60 });
  data.crm = leads.map((l) => ({ partnerName: l.partner_name || l.name, city: l.city || "", venueType: "",
    stage: mapStage(l.stage_id ? l.stage_id[1] : ""), expectedRevenue: l.expected_revenue, source: "Odoo" }));

  // Accounting (account.move)
  const moves = await sr("account.move", [["move_type", "in", ["out_invoice", "in_invoice"]], ["state", "=", "posted"]],
    ["name", "move_type", "partner_id", "invoice_date", "invoice_date_due", "amount_total", "amount_residual", "payment_state"], { order: "invoice_date desc", limit: 80 });
  const invoices = [], bills = [];
  for (const m of moves) {
    const paid = ["paid", "in_payment", "reversed"].includes(m.payment_state);
    const rec = { number: m.name, partner: m.partner_id ? m.partner_id[1] : "?", vendor: m.partner_id ? m.partner_id[1] : "?",
      invoiceDate: day10(m.invoice_date), dueDate: day10(m.invoice_date_due), amount: m.amount_total, residual: m.amount_residual, paymentState: paid ? "paid" : "not_paid" };
    (m.move_type === "out_invoice" ? invoices : bills).push(rec);
  }
  const arO = invoices.filter((i) => i.paymentState !== "paid"), apO = bills.filter((b) => b.paymentState !== "paid");
  if (invoices.length || bills.length) data.accounting = { invoices, bills,
    arOpen: { count: arO.length, amount: arO.reduce((s, i) => s + i.residual, 0) },
    apOpen: { count: apO.length, amount: apO.reduce((s, b) => s + b.residual, 0) },
    cashIn: data.accounting.cashIn, cashOut: data.accounting.cashOut, vatCollected: data.accounting.vatCollected };

  // POS recent orders (real pos.order); the 61-day chart stays from the sample base
  try {
    const pods = await sr("pos.order", [], ["name", "date_order", "amount_total"], { order: "date_order desc", limit: 14 });
    const oids = pods.map((o) => o.id);
    const pls = oids.length ? await sr("pos.order.line", [["order_id", "in", oids]], ["order_id", "full_product_name", "product_id", "qty"]) : [];
    const plbo = {};
    for (const l of pls) { const oid = l.order_id[0]; (plbo[oid] = plbo[oid] || []).push({ product: l.product_id ? l.product_id[1] : (l.full_product_name || "?"), qty: l.qty }); }
    if (pods.length) data.posRecent = pods.map((o) => ({ ref: o.name, datetime: (o.date_order || "").replace("T", " ").slice(0, 16), table: "Taproom", lines: plbo[o.id] || [], total: o.amount_total, payment: "Cash" }));
  } catch { /* POS may be empty */ }

  // KPIs recomputed from live figures (POS series stays from the sample base)
  const wRev = data.wholesaleOrders.filter((o) => o.state !== "draft").reduce((s, o) => s + o.total, 0);
  data.kpis = { ...data.kpis, wholesaleRevenue: wRev, wholesaleOrders: data.wholesaleOrders.length,
    totalRevenue: data.kpis.posRevenue + wRev, arOpen: data.accounting.arOpen.amount, apOpen: data.accounting.apOpen.amount,
    openLeads: data.crm.filter((c) => c.stage !== "Won").length,
    batches: await sc("mrp.production", []), wholesaleAccounts: await sc("res.partner", [["customer_rank", ">", 0], ["is_company", "=", true]]) };

  return data;
}

// --- AI report (OpenAI + fallback) -----------------------------------------
const sum = (a) => a.reduce((s, n) => s + (n || 0), 0);
const vnd = (n) => new Intl.NumberFormat("en-US").format(Math.round(n)) + " VND";
async function gather() {
  const sos = await sr("sale.order", [["state", "in", ["sale", "done"]]], ["amount_total", "partner_id"]);
  const byC = new Map(); for (const o of sos) if (o.partner_id) byC.set(o.partner_id[1], (byC.get(o.partner_id[1]) || 0) + o.amount_total);
  const pos = await sr("purchase.order", [["state", "in", ["purchase", "done"]]], ["amount_total"]);
  const leads = await sr("crm.lead", [["type", "=", "opportunity"]], ["stage_id", "expected_revenue"]);
  const sm = new Map(); for (const l of leads) { const n = l.stage_id ? l.stage_id[1] : "—"; const e = sm.get(n) || { count: 0, expected: 0 }; e.count++; e.expected += l.expected_revenue || 0; sm.set(n, e); }
  let inv = { count: 0, amount: 0 };
  try { const m = await sr("account.move", [["move_type", "=", "out_invoice"], ["payment_state", "in", ["not_paid", "partial"]], ["state", "=", "posted"]], ["amount_residual"]); inv = { count: m.length, amount: sum(m.map((x) => x.amount_residual)) }; } catch {}
  return { date: new Date().toISOString().slice(0, 10),
    wholesale: { orders: sos.length, revenue: sum(sos.map((o) => o.amount_total)) },
    topCustomers: [...byC.entries()].sort((a, b) => b[1] - a[1]).slice(0, 5).map(([name, revenue]) => ({ name, revenue })),
    purchases: { orders: pos.length, spend: sum(pos.map((o) => o.amount_total)) },
    crm: [...sm.entries()].map(([stage, v]) => ({ stage, count: v.count, expected: v.expected })),
    invoicing: { unpaidCount: inv.count, unpaidAmount: inv.amount } };
}
function fallbackReport(d) {
  const pipe = sum(d.crm.map((c) => c.expected));
  const top = d.topCustomers.slice(0, 3).map((c) => `${c.name} (${vnd(c.revenue)})`).join(", ") || "—";
  const recs = [];
  if (d.invoicing.unpaidAmount > 0) recs.push(`Follow up **${d.invoicing.unpaidCount} unpaid invoice(s)** = ${vnd(d.invoicing.unpaidAmount)}.`);
  if (pipe > 0) recs.push(`Progress the wholesale pipeline worth ${vnd(pipe)}.`);
  recs.push("Maintain current production cadence; watch low-stock SKUs.");
  return [`## Summary`, `Wholesale has booked **${vnd(d.wholesale.revenue)}** across **${d.wholesale.orders} order(s)**, against **${vnd(d.purchases.spend)}** of purchasing.`, ``,
    `## Sales`, `- Revenue: ${vnd(d.wholesale.revenue)} (${d.wholesale.orders} orders)`, `- Top customers: ${top}`, ``,
    `## Pipeline`, ...d.crm.map((c) => `- ${c.stage}: ${c.count} lead(s), ${vnd(c.expected)}`), ``,
    `## Recommended Actions`, ...recs.map((r) => `- ${r}`)].join("\n");
}
async function aiReport() {
  const d = await gather();
  const user = "Operations data (JSON):\n" + JSON.stringify(d, null, 2);
  const SYSTEM = "You are the operations analyst for Steersman Brewery (craft beer, Ho Chi Minh City). Write a concise English Markdown ops brief: headline, sales, pipeline, cash, and 2-3 recommended actions. Money is VND. Use only the numbers given.";
  try {
    if (!ENV.OPENAI_API_KEY) throw new Error("no OPENAI_API_KEY");
    const r = await fetch("https://api.openai.com/v1/chat/completions", { method: "POST",
      headers: { Authorization: `Bearer ${ENV.OPENAI_API_KEY}`, "Content-Type": "application/json" },
      body: JSON.stringify({ model: ENV.OPENAI_REPORT_MODEL || "gpt-4o-mini", temperature: 0.4,
        messages: [{ role: "system", content: SYSTEM }, { role: "user", content: user }] }) });
    if (!r.ok) throw new Error("OpenAI HTTP " + r.status);
    const j = await r.json();
    return { model: ENV.OPENAI_REPORT_MODEL || "gpt-4o-mini", markdown: j.choices?.[0]?.message?.content || "(empty)" };
  } catch (e) {
    return { model: "data-driven fallback", markdown: fallbackReport(d) + `\n\n> _AI text unavailable (${e.message}); add OpenAI billing to enable it._` };
  }
}

// --- static + routes -------------------------------------------------------
const MIME = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".png": "image/png", ".ttf": "font/ttf", ".css": "text/css" };
function serveStatic(req, res) {
  let p = decodeURIComponent(req.url.split("?")[0]); if (p === "/") p = "/index.html";
  const file = join(__dirname, p);
  if (!file.startsWith(__dirname) || !existsSync(file)) { res.writeHead(404); return res.end("Not found"); }
  res.writeHead(200, { "Content-Type": MIME[extname(file)] || "application/octet-stream" });
  res.end(readFileSync(file));
}
function json(res, code, obj) { res.writeHead(code, { "Content-Type": "application/json", "Cache-Control": "no-store" }); res.end(JSON.stringify(obj)); }

createServer(async (req, res) => {
  try {
    if (req.url.startsWith("/api/live")) return json(res, 200, await buildLive());
    if (req.url.startsWith("/api/report")) return json(res, 200, await aiReport());
    return serveStatic(req, res);
  } catch (e) {
    console.error("ERR", req.url, e.message);
    json(res, 500, { error: e.message });
  }
}).listen(PORT, () => {
  console.log(`\n  Steersman Ops Dashboard — LIVE`);
  console.log(`  → http://localhost:${PORT}`);
  console.log(`  Odoo: ${ODOO_URL || "(ODOO_URL not set)"} · DB: ${ODOO_DB || "?"}`);
  console.log(`  /api/live  /api/report\n`);
});
