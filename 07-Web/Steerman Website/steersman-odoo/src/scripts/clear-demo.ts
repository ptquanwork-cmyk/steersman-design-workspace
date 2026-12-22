/**
 * Go bo toan bo du lieu DEMO khoi Odoo (dao nguoc seed-demo.ts).
 * Chay:  npm run clear:demo
 *
 * Xoa theo dung ma/ten trong demo-data.json -> KHONG dung toi du lieu that.
 * Thu tu: giao dich (SO/PO/MO) -> CRM -> doi tac -> san pham.
 * Don da xac nhan se duoc HUY truoc khi xoa.
 */
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { loadConfig } from "../odoo/config.js";
import { OdooClient, OdooError } from "../odoo/client.js";

const here = dirname(fileURLToPath(import.meta.url));
const data = JSON.parse(
  readFileSync(join(here, "../../../steersman-ops-demo/demo-data.json"), "utf8"),
);
const odoo = new OdooClient({ ...loadConfig(), timeoutMs: 120000 });
const slug = (s: string) => s.toUpperCase().replace(/[^A-Z0-9]+/g, "").slice(0, 10);

async function ids(model: string, domain: unknown[]): Promise<number[]> {
  const r = await odoo.searchRead<{ id: number }>(model, domain as never, { fields: ["id"] });
  return r.map((x) => x.id);
}
async function removeWithCancel(model: string, domain: unknown[], cancelMethod?: string): Promise<number> {
  const list = await ids(model, domain);
  let n = 0;
  for (const id of list) {
    try {
      if (cancelMethod) { try { await odoo.execute(model, cancelMethod, [[id]]); } catch {} }
      await odoo.unlink(model, [id]); n++;
    } catch { /* con rang buoc -> bo qua */ }
  }
  return n;
}

async function main(): Promise<void> {
  console.log("→ Go bo du lieu DEMO khoi Odoo...\n");

  let n;
  n = await removeWithCancel("website.page", [["url", "=", "/steersman"]]);
  console.log(`  Website page   : xoa ${n}`);
  n = await removeWithCancel("ir.ui.view", [["key", "=", "website.steersman_landing"]]);
  console.log(`  Website view   : xoa ${n}`);
  n = await removeWithCancel("ir.attachment", [["name", "like", "steersman-%"]]);
  console.log(`  Attachments    : xoa ${n}`);

  n = await removeWithCancel("account.move", [["ref", "like", "DEMO-%"]], "button_draft");
  console.log(`  Invoices/Bills : xoa ${n}`);

  n = await removeWithCancel("pos.order", [["name", "like", "DEMO/POS/%"]]);
  console.log(`  POS orders     : xoa ${n}`);

  n = await removeWithCancel("discuss.channel", [["name", "like", "steersman-%"]]);
  console.log(`  Discuss chans  : xoa ${n}`);

  n = await removeWithCancel("project.task", [["project_id.name", "=", "Steersman Operations"]]);
  console.log(`  To-Do tasks    : xoa ${n}`);

  n = await removeWithCancel("sale.order",
    [["client_order_ref", "in", data.wholesaleOrders.map((o: any) => "DEMO-" + o.ref)]], "action_cancel");
  console.log(`  Don wholesale  : xoa ${n}`);

  n = await removeWithCancel("purchase.order",
    [["partner_ref", "in", data.purchases.map((p: any) => "DEMO-" + p.ref)]], "button_cancel");
  console.log(`  Don mua        : xoa ${n}`);

  n = await removeWithCancel("mrp.production",
    [["origin", "in", data.batches.map((b: any) => "DEMO-" + b.ref)]], "action_cancel");
  console.log(`  Lenh san xuat  : xoa ${n}`);

  n = await removeWithCancel("crm.lead", [["name", "in", data.crm.map((c: any) => c.name)]]);
  console.log(`  CRM leads      : xoa ${n}`);

  n = await removeWithCancel("res.partner", [["name", "in", data.partners.map((p: any) => p.name)]]);
  console.log(`  Doi tac        : xoa ${n}`);

  const skus = [
    ...data.products.map((p: any) => p.sku),
    ...[...new Set(data.purchases.flatMap((po: any) => po.lines.map((l: any) => "MAT-" + slug(l.material))))],
  ];
  n = await removeWithCancel("product.template", [["default_code", "in", skus]]);
  console.log(`  San pham       : xoa ${n}`);

  console.log("\n✅ Da go bo du lieu demo (cac ban ghi con rang buoc se duoc bo qua an toan).");
  console.log("   Muon sach tuyet doi: tao ban sao database moi tren Odoo Online.");
}

main().catch((err: unknown) => {
  if (err instanceof OdooError) console.error("\n❌ Loi Odoo:", err.message);
  else console.error("\n❌ Loi:", err instanceof Error ? err.message : err);
  process.exit(1);
});
