/**
 * Seed Accounting into Odoo: customer invoices (from wholesale orders) +
 * vendor bills (from purchases). Posts them; registers payment best-effort
 * for the ones marked paid. Run:  npm run seed:accounting
 *
 * Idempotent via account.move.ref = "DEMO-INV-<ref>" / "DEMO-BILL-<ref>".
 * Reverse with clear:demo (removes DEMO-tagged moves too).
 */
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { loadConfig } from "../odoo/config.js";
import { OdooClient, OdooError } from "../odoo/client.js";

const here = dirname(fileURLToPath(import.meta.url));
const data = JSON.parse(readFileSync(join(here, "../../../steersman-ops-demo/demo-data.json"), "utf8"));
const odoo = new OdooClient({ ...loadConfig(), timeoutMs: 120000 });
const slug = (s: string) => "MAT-" + s.toUpperCase().replace(/[^A-Z0-9]+/g, "").slice(0, 10);

async function findId(model: string, domain: unknown[]): Promise<number | null> {
  const r = await odoo.searchRead<{ id: number }>(model, domain as never, { fields: ["id"], limit: 1 });
  return r[0]?.id ?? null;
}
async function tryPay(moveId: number): Promise<boolean> {
  try {
    const ctx = { active_model: "account.move", active_ids: [moveId] };
    const reg = await odoo.execute<number>("account.payment.register", "create", [{}], { context: ctx });
    await odoo.execute("account.payment.register", "action_create_payments", [[reg]], { context: ctx });
    return true;
  } catch { return false; }
}

async function main(): Promise<void> {
  console.log("→ Seeding Accounting (invoices + bills)...\n");

  // maps
  const partnerNames = [...new Set([
    ...data.wholesaleOrders.map((o: any) => o.partner),
    ...data.purchases.map((p: any) => p.vendor),
  ])];
  const partners = await odoo.searchRead<{ id: number; name: string }>("res.partner", [["name", "in", partnerNames]], { fields: ["id", "name"] });
  const partnerId: Record<string, number> = {};
  for (const p of partners) partnerId[p.name] = p.id;

  const idToSku: Record<number, string> = Object.fromEntries(data.products.map((p: any) => [p.id, p.sku]));
  const matNames = [...new Set(data.purchases.flatMap((p: any) => p.lines.map((l: any) => l.material)))] as string[];

  // Ensure material products exist (data may have been regenerated with new names).
  for (const name of matNames) {
    const sku = slug(name);
    if (!(await findId("product.template", [["default_code", "=", sku]]))) {
      await odoo.create("product.template", { name, default_code: sku, purchase_ok: true, sale_ok: false });
    }
  }

  const skus = [...data.products.map((p: any) => p.sku), ...matNames.map(slug)];
  const variants = await odoo.searchRead<{ id: number; default_code: string }>("product.product", [["default_code", "in", skus]], { fields: ["id", "default_code"] });
  const prodBySku: Record<string, number> = {};
  for (const v of variants) prodBySku[v.default_code] = v.id;

  // ---- Customer invoices ----
  let inv = { created: 0, skipped: 0, paid: 0, failed: 0 };
  let firstErr = "";
  for (const o of data.wholesaleOrders) {
    if (o.invoiceState !== "paid" && o.invoiceState !== "open") continue;
    try {
      const ref = "DEMO-INV-" + o.ref;
      if (await findId("account.move", [["ref", "=", ref]])) { inv.skipped++; continue; }
      const pid = partnerId[o.partner]; if (!pid) { inv.failed++; continue; }
      const lines = o.lines.map((l: any) => {
        const sku = idToSku[l.productId];
        const pv = sku ? prodBySku[sku] : undefined;
        return pv ? [0, 0, { product_id: pv, quantity: l.qty, price_unit: l.price, name: `${l.product} (${l.unit})` }] : null;
      }).filter(Boolean);
      if (!lines.length) { inv.failed++; continue; }
      const id = await odoo.create("account.move", {
        move_type: "out_invoice", partner_id: pid, invoice_date: o.date, ref, invoice_line_ids: lines,
      });
      await odoo.execute("account.move", "action_post", [[id]]);
      inv.created++;
      if (o.invoiceState === "paid" && await tryPay(id)) inv.paid++;
    } catch (e) { inv.failed++; if (!firstErr) firstErr = e instanceof OdooError ? e.message : String(e); }
  }
  console.log(`  Customer invoices : created ${inv.created} · skipped ${inv.skipped} · paid ${inv.paid} · failed ${inv.failed}`);
  if (firstErr) console.log("     first error:", firstErr);

  // ---- Vendor bills ----
  let bill = { created: 0, skipped: 0, paid: 0, failed: 0 };
  firstErr = "";
  for (const po of data.purchases) {
    if (!po.received) continue;
    try {
      const ref = "DEMO-BILL-" + po.ref;
      if (await findId("account.move", [["ref", "=", ref]])) { bill.skipped++; continue; }
      const pid = partnerId[po.vendor]; if (!pid) { bill.failed++; continue; }
      const lines = po.lines.map((l: any) => {
        const pv = prodBySku[slug(l.material)];
        return pv ? [0, 0, { product_id: pv, quantity: l.qty, price_unit: l.price, name: l.material }] : null;
      }).filter(Boolean);
      if (!lines.length) { bill.failed++; continue; }
      const paid = (Date.now() - new Date(po.date).getTime()) / 86400000 > 20;
      const id = await odoo.create("account.move", {
        move_type: "in_invoice", partner_id: pid, invoice_date: po.date, ref, invoice_line_ids: lines,
      });
      await odoo.execute("account.move", "action_post", [[id]]);
      bill.created++;
      if (paid && await tryPay(id)) bill.paid++;
    } catch (e) { bill.failed++; if (!firstErr) firstErr = e instanceof OdooError ? e.message : String(e); }
  }
  console.log(`  Vendor bills      : created ${bill.created} · skipped ${bill.skipped} · paid ${bill.paid} · failed ${bill.failed}`);
  if (firstErr) console.log("     first error:", firstErr);

  console.log("\n✅ Accounting seeded. /api/live Accounting section is now live from Odoo.");
}

main().catch((err: unknown) => {
  if (err instanceof OdooError) { console.error("\n❌ Odoo error:", err.message); if (err.debug) console.error(err.debug); }
  else console.error("\n❌ Error:", err instanceof Error ? err.message : err);
  process.exit(1);
});
