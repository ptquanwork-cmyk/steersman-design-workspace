/**
 * Seed du lieu DEMO 2 thang vao Odoo that (tu steersman-ops-demo/demo-data.json).
 * Chay:  npm run seed:demo
 *
 * - Idempotent: chay lai khong tao trung (kiem tra theo ma/ten).
 * - Moi ban ghi giao dich gan nhan "DEMO-" de de loc & xoa (xem clear-demo.ts).
 * - Bat loi tung hang muc -> mot phan that bai khong lam hong ca seed.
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

async function findId(model: string, domain: unknown[]): Promise<number | null> {
  const r = await odoo.searchRead<{ id: number }>(model, domain as never, { fields: ["id"], limit: 1 });
  return r[0]?.id ?? null;
}

interface Counts { created: number; skipped: number; failed: number }
const tally = (): Counts => ({ created: 0, skipped: 0, failed: 0 });
function log(label: string, c: Counts) {
  console.log(`  ${label.padEnd(22)} tao ${c.created}  ·  bo qua ${c.skipped}  ·  loi ${c.failed}`);
}

async function main(): Promise<void> {
  console.log("→ Seed du lieu DEMO vao Odoo...\n");

  // ---- 1. San pham (drinks) ----
  const tmplBySku: Record<string, number> = {};
  const cP = tally();
  for (const p of data.products) {
    try {
      let id = await findId("product.template", [["default_code", "=", p.sku]]);
      if (id) { cP.skipped++; } else {
        id = await odoo.create("product.template", {
          name: p.name, default_code: p.sku, list_price: p.priceGlass,
          standard_price: p.costCan, sale_ok: true, purchase_ok: false,
          description_sale: `${p.style} · ABV ${p.abv}%`,
        });
        cP.created++;
      }
      tmplBySku[p.sku] = id!;
    } catch { cP.failed++; }
  }
  log("San pham", cP);

  // ---- 2. Nguyen lieu (tu cac don mua) ----
  const matByName: Record<string, { sku: string; price: number }> = {};
  for (const po of data.purchases)
    for (const l of po.lines)
      if (!matByName[l.material]) matByName[l.material] = { sku: "MAT-" + slug(l.material), price: l.price };
  const cM = tally();
  for (const [name, m] of Object.entries(matByName)) {
    try {
      const id = await findId("product.template", [["default_code", "=", m.sku]]);
      if (id) { cM.skipped++; continue; }
      await odoo.create("product.template", {
        name, default_code: m.sku, standard_price: m.price, sale_ok: false, purchase_ok: true,
      });
      cM.created++;
    } catch { cM.failed++; }
  }
  log("Nguyen lieu", cM);

  // ---- fetch variant + uom cho moi product.product ----
  const allSkus = [...Object.keys(tmplBySku), ...Object.values(matByName).map((m) => m.sku)];
  const variants = await odoo.searchRead<{ id: number; default_code: string; uom_id: [number, string] }>(
    "product.product", [["default_code", "in", allSkus]], { fields: ["id", "default_code", "uom_id"] });
  const prodBySku: Record<string, number> = {};
  const uomBySku: Record<string, number> = {};
  for (const v of variants) { prodBySku[v.default_code] = v.id; uomBySku[v.default_code] = v.uom_id[0]; }
  const matSkuByName: Record<string, string> = Object.fromEntries(
    Object.entries(matByName).map(([n, m]) => [n, m.sku]));
  const idToSku: Record<number, string> = Object.fromEntries(data.products.map((p: any) => [p.id, p.sku]));

  // ---- 3. Doi tac (khach + NCC + club) ----
  const partnerById: Record<number, number> = {};
  const cPa = tally();
  for (const pt of data.partners) {
    try {
      let id = await findId("res.partner", [["name", "=", pt.name]]);
      if (!id) {
        const vals: Record<string, unknown> = { name: pt.name, is_company: pt.isCompany ?? false };
        if (pt.email) vals.email = pt.email;
        if (pt.phone) vals.phone = pt.phone;
        if (pt.city) vals.city = pt.city;
        if (pt.kind === "vendor") vals.supplier_rank = 1; else vals.customer_rank = 1;
        id = await odoo.create("res.partner", vals);
        cPa.created++;
      } else cPa.skipped++;
      partnerById[pt.id] = id!;
    } catch { cPa.failed++; }
  }
  log("Doi tac", cPa);

  // ---- 4. CRM leads ----
  const stages = await odoo.searchRead<{ id: number; name: string }>("crm.stage", [], { fields: ["id", "name"] });
  const STAGE_EN: Record<string, string> = {
    "Mới": "new", "Đã liên hệ": "qualif", "Gửi mẫu": "propos", "Đàm phán": "propos", "Chốt (Won)": "won" };
  const mapStage = (vn: string): number | null => {
    const en = STAGE_EN[vn]; if (!en) return null;
    const s = stages.find((x) => x.name.toLowerCase().includes(en)); return s?.id ?? null;
  };
  const cC = tally();
  for (const c of data.crm) {
    try {
      if (await findId("crm.lead", [["name", "=", c.name]])) { cC.skipped++; continue; }
      const vals: Record<string, unknown> = {
        name: c.name, type: "opportunity", partner_name: c.partnerName, contact_name: c.contact,
        email_from: c.email, city: c.city, expected_revenue: c.expectedRevenue,
        description: `Nguồn: ${c.source} · ${c.venueType}`,
      };
      const sid = mapStage(c.stage); if (sid) vals.stage_id = sid;
      await odoo.create("crm.lead", vals); cC.created++;
    } catch { cC.failed++; }
  }
  log("CRM leads", cC);

  // ---- 5. Don wholesale (sale.order) ----
  const cS = tally(); let confirmedS = 0;
  for (const o of data.wholesaleOrders) {
    try {
      const ref = "DEMO-" + o.ref;
      if (await findId("sale.order", [["client_order_ref", "=", ref]])) { cS.skipped++; continue; }
      const partnerId = partnerById[o.partnerId]; if (!partnerId) { cS.failed++; continue; }
      const lines = o.lines.map((l: any) => {
        const sku = idToSku[l.productId];
        if (!sku) return null;
        const pid = prodBySku[sku];
        if (!pid) return null;
        return [0, 0, {
          product_id: pid, product_uom_qty: l.qty, price_unit: l.price,
          name: `${l.product} (${l.unit})`,
        }];
      }).filter(Boolean);
      const id = await odoo.create("sale.order", {
        partner_id: partnerId, client_order_ref: ref, date_order: o.date + " 09:00:00", order_line: lines });
      cS.created++;
      if (o.state !== "draft") { try { await odoo.execute("sale.order", "action_confirm", [[id]]); confirmedS++; } catch {} }
    } catch { cS.failed++; }
  }
  log("Don wholesale", cS); console.log(`     (xac nhan ${confirmedS} don)`);

  // ---- 6. Don mua (purchase.order) ----
  const cPo = tally(); let confirmedP = 0;
  for (const po of data.purchases) {
    try {
      const ref = "DEMO-" + po.ref;
      if (await findId("purchase.order", [["partner_ref", "=", ref]])) { cPo.skipped++; continue; }
      const vendorId = partnerById[po.vendorId]; if (!vendorId) { cPo.failed++; continue; }
      const lines = po.lines.map((l: any) => {
        const sku = matSkuByName[l.material];
        if (!sku) return null;
        const pid = prodBySku[sku];
        if (!pid) return null;
        return [0, 0, {
          product_id: pid, product_qty: l.qty, price_unit: l.price,
          name: l.material, date_planned: po.date + " 09:00:00",
        }];
      }).filter(Boolean);
      const id = await odoo.create("purchase.order", {
        partner_id: vendorId, partner_ref: ref, date_order: po.date + " 09:00:00", order_line: lines });
      cPo.created++;
      if (po.state === "purchase") { try { await odoo.execute("purchase.order", "button_confirm", [[id]]); confirmedP++; } catch {} }
    } catch { cPo.failed++; }
  }
  log("Don mua", cPo); console.log(`     (xac nhan ${confirmedP} don)`);

  // ---- 7. Lenh san xuat (mrp.production) — draft ----
  const cMo = tally();
  for (const b of data.batches) {
    try {
      const origin = "DEMO-" + b.ref;
      if (await findId("mrp.production", [["origin", "=", origin]])) { cMo.skipped++; continue; }
      const pid = prodBySku[b.sku]; if (!pid) { cMo.failed++; continue; }
      await odoo.create("mrp.production", {
        product_id: pid, product_qty: b.cans, origin });
      cMo.created++;
    } catch { cMo.failed++; }
  }
  log("Lenh san xuat", cMo);

  console.log("\n✅ Seed xong. Mo Odoo de xem du lieu demo o moi app.");
  console.log("   Go bo: npm run clear:demo");
}

main().catch((err: unknown) => {
  if (err instanceof OdooError) { console.error("\n❌ Loi Odoo:", err.message); if (err.debug) console.error(err.debug); }
  else console.error("\n❌ Loi:", err instanceof Error ? err.message : err);
  process.exit(1);
});
