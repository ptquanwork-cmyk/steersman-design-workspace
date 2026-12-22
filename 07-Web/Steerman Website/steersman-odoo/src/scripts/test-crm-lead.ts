/**
 * Kiem chung pipeline: Website (form Wholesale) -> Odoo CRM.
 * Chay:  npm run test:crm
 *
 * Tao 1 lead THU NGHIEM, doc lai, roi XOA (cleanup) -> khong de lai rac.
 * Chung minh quyen create/read/unlink tren crm.lead deu OK.
 */
import { odoo, OdooError } from "../odoo/client.js";
import { createWholesaleLead } from "../odoo/models/crm.js";

async function main(): Promise<void> {
  console.log("→ Tao lead wholesale THU NGHIEM trong Odoo CRM...");
  const id = await createWholesaleLead({
    businessName: "[TEST] Midway Saigon",
    contactName: "Test Contact",
    email: "test@example.com",
    phone: "0900000000",
    location: "District 1, HCMC",
    products: "Dark Horse, Flying Bees",
    estimatedVolume: "50 thung/thang",
    notes: "Lead thu nghiem do script test-crm-lead tao.",
    locale: "vi",
  });
  console.log("✓ Da tao crm.lead #" + id);

  const recs = await odoo.read("crm.lead", [id], [
    "name",
    "partner_name",
    "email_from",
    "stage_id",
  ]);
  console.log("✓ Doc lai :", JSON.stringify(recs[0]));

  await odoo.unlink("crm.lead", [id]);
  console.log("✓ Da xoa lead thu nghiem (cleanup).");

  console.log("\n✅ Pipeline Website -> Odoo CRM hoat dong dung.");
}

main().catch((err: unknown) => {
  if (err instanceof OdooError) {
    console.error("\n❌ Loi Odoo:", err.message);
    if (err.debug) console.error("\n--- chi tiet ---\n" + err.debug);
  } else {
    console.error("\n❌ Loi:", err instanceof Error ? err.message : err);
  }
  process.exit(1);
});
