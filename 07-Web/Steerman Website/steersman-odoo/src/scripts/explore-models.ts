/**
 * Liet ke cac app/module DA CAI va dem ban ghi cac model loi.
 * Chay:  npm run explore
 *
 * Dung de biet Odoo dang co gi (sau khi cai app theo docs/01-cai-dat-odoo-sh.md).
 */
import { odoo, OdooError } from "../odoo/client.js";

interface Module {
  name: string;
  shortdesc: string;
}

// Map ten ky thuat module -> mang nghiep vu trong ke hoach cua ban.
const WANTED: Record<string, string> = {
  crm: "CRM",
  mrp: "Brewery production (Manufacturing)",
  stock: "Inventory",
  point_of_sale: "POS",
  pos_self_order: "QR ordering (POS Self-Order)",
  purchase: "Purchasing",
  account_accountant: "Accounting (full, Enterprise)",
  website: "Website",
  website_sale: "eCommerce/Website shop",
  portal: "Customer portal",
  whatsapp: "WhatsApp (Enterprise)",
  l10n_vn: "Localization Vietnam",
  quality_control: "Quality Control (kiem tra chat luong me bia)",
};

async function main(): Promise<void> {
  const installed = await odoo.searchRead<Module>(
    "ir.module.module",
    [["state", "=", "installed"]],
    { fields: ["name", "shortdesc"], limit: 1000, order: "name asc" },
  );
  const installedNames = new Set(installed.map((m) => m.name));

  console.log(`\n=== Da cai ${installed.length} module ===\n`);
  console.log("Doi chieu voi ke hoach Steersman:\n");
  for (const [tech, label] of Object.entries(WANTED)) {
    const mark = installedNames.has(tech) ? "✓" : "✗ CHUA CAI";
    console.log(`  ${mark.padEnd(11)} ${label.padEnd(40)} (${tech})`);
  }

  console.log("\n=== Goi y buoc tiep ===");
  const missing = Object.entries(WANTED).filter(([t]) => !installedNames.has(t));
  if (missing.length === 0) {
    console.log("  Tat ca module trong ke hoach da co. ✅");
  } else {
    console.log("  Vao Odoo > Apps de cai cac module con thieu o tren.");
    console.log("  (Chi tiet: docs/01-cai-dat-odoo-sh.md)");
  }
}

main().catch((err: unknown) => {
  if (err instanceof OdooError) console.error("\n❌ Loi Odoo:", err.message);
  else console.error("\n❌ Loi:", err instanceof Error ? err.message : err);
  process.exit(1);
});
