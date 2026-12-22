/**
 * Kiem tra ket noi Odoo bang API key.
 * Chay:  npm run test:connection
 *
 * Day la viec dau tien lam sau khi dien .env — chung minh key hoat dong.
 */
import { odoo, OdooError } from "../odoo/client.js";

async function main(): Promise<void> {
  console.log("→ Dang ket noi Odoo...\n");

  const version = await odoo.version();
  console.log("  Server version :", (version as { server_version?: string }).server_version ?? "?");

  const uid = await odoo.authenticate();
  console.log("  Xac thuc OK    : uid =", uid);

  const partners = await odoo.searchCount("res.partner");
  console.log("  res.partner    :", partners, "ban ghi");

  // Cac model duoi co the chua co neu app tuong ung chua cai — dem co kiem soat loi.
  await safeCount("product.template", "San pham (Inventory/Sales)");
  await safeCount("crm.lead", "Lead/Co hoi (CRM)");
  await safeCount("mrp.production", "Lenh san xuat (Manufacturing)");
  await safeCount("pos.order", "Don POS (Point of Sale)");
  await safeCount("purchase.order", "Don mua (Purchase)");
  await safeCount("account.move", "But toan/Hoa don (Accounting)");

  console.log("\n✅ Ket noi OK. San sang dung lop tich hop.");
}

async function safeCount(model: string, label: string): Promise<void> {
  try {
    const n = await odoo.searchCount(model);
    console.log(`  ${label.padEnd(28)}: ${n}`);
  } catch {
    console.log(`  ${label.padEnd(28)}: (chua truy cap duoc — app chua cai?)`);
  }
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
