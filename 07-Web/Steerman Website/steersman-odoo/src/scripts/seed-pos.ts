/**
 * Seed real POS orders into Odoo (opens a POS session, creates paid orders).
 * Run:  npm run seed:pos
 *
 * Orders are tagged name "DEMO/POS/xxxx" (idempotent) and marked paid via a
 * cash payment. Reverse with clear:demo.
 */
import { loadConfig } from "../odoo/config.js";
import { OdooClient, OdooError } from "../odoo/client.js";

const odoo = new OdooClient({ ...loadConfig(), timeoutMs: 120000 });

interface Cfg { id: number; current_session_id: [number, string] | false; current_session_state: string | false; company_id: [number, string]; }

async function main(): Promise<void> {
  console.log("→ Seeding real POS orders...\n");
  const uid = await odoo.authenticate();

  const [cfg] = await odoo.searchRead<Cfg>("pos.config", [], {
    fields: ["id", "current_session_id", "current_session_state", "company_id"], limit: 1 });
  if (!cfg) { console.log("No pos.config found — is POS installed?"); return; }
  const companyId = cfg.company_id[0];

  // Cash payment method
  const [cash] = await odoo.searchRead<{ id: number }>("pos.payment.method", [["is_cash_count", "=", true]], { fields: ["id"], limit: 1 });
  const paymentMethodId = cash?.id;

  // Open (or reuse) a session
  let sessionId: number;
  if (cfg.current_session_state === "opened" && cfg.current_session_id) {
    sessionId = cfg.current_session_id[0];
    console.log("  Using open session #" + sessionId);
  } else {
    sessionId = await odoo.create("pos.session", { config_id: cfg.id, user_id: uid });
    try { await odoo.execute("pos.session", "action_pos_session_open", [[sessionId]]); } catch { /* may already be opening */ }
    console.log("  Opened session #" + sessionId);
  }

  // Sellable drink variants + prices
  const prods = await odoo.searchRead<{ id: number; name: string; lst_price: number; default_code: string }>(
    "product.product", [["default_code", "in", ["BEER-FLYBEE", "BEER-DRKHRS", "BEER-HPMNST", "BEER-SPCPRT", "BEER-EZVOYG",
      "SODA-MANGO", "SODA-PNKGUA", "SODA-TRPNCH", "SODA-PEACH", "SODA-YUZLEM", "NA-HOPWTR"]]],
    { fields: ["id", "name", "lst_price", "default_code"] });
  if (!prods.length) { console.log("No drink products found — run seed:beer/seed:demo first."); return; }

  const rint = (a: number, b: number) => Math.floor(Math.random() * (b - a + 1)) + a;
  const pick = <T,>(a: T[]) => a[Math.floor(Math.random() * a.length)]!;
  const TARGET = 24;

  let created = 0, skipped = 0, failed = 0, firstErr = "";
  for (let n = 1; n <= TARGET; n++) {
    const name = `DEMO/POS/${String(n).padStart(4, "0")}`;
    try {
      const exists = await odoo.searchRead<{ id: number }>("pos.order", [["name", "=", name]], { fields: ["id"], limit: 1 });
      if (exists[0]) { skipped++; continue; }

      const lines: unknown[] = [];
      let total = 0;
      for (let l = 0; l < rint(1, 3); l++) {
        const p = pick(prods); const qty = rint(1, 3); const sub = qty * p.lst_price; total += sub;
        lines.push([0, 0, { name: p.name, product_id: p.id, qty, price_unit: p.lst_price,
          price_subtotal: sub, price_subtotal_incl: sub, tax_ids: [[6, 0, []]] }]);
      }
      const day = pick(["2026-06-28", "2026-06-29", "2026-06-30"]);
      const orderId = await odoo.create("pos.order", {
        name, pos_reference: `Order ${n}`, session_id: sessionId, company_id: companyId,
        date_order: `${day} ${rint(16, 22)}:${String(rint(0, 59)).padStart(2, "0")}:00`,
        amount_tax: 0, amount_total: total, amount_paid: total, amount_return: 0, lines });

      if (paymentMethodId) {
        await odoo.create("pos.payment", { pos_order_id: orderId, payment_method_id: paymentMethodId, amount: total });
        try { await odoo.execute("pos.order", "action_pos_order_paid", [[orderId]]); } catch { /* may already be paid */ }
      }
      created++;
    } catch (e) { failed++; if (!firstErr) firstErr = e instanceof OdooError ? e.message : String(e); }
  }

  console.log(`\n  POS orders: created ${created} · skipped ${skipped} · failed ${failed}`);
  if (firstErr) console.log("  first error:", firstErr);
  console.log("\n✅ Done. See them in Odoo → Point of Sale → Orders.");
}

main().catch((err: unknown) => {
  if (err instanceof OdooError) { console.error("\n❌ Odoo error:", err.message); if (err.debug) console.error(err.debug); }
  else console.error("\n❌ Error:", err instanceof Error ? err.message : err);
  process.exit(1);
});
