/**
 * Cai cac app con thieu qua API (ir.module.module.button_immediate_install).
 * Chay:  npm run install:apps
 *
 * - Idempotent: app da cai se bo qua.
 * - Dat timeout cao vi cai module + reload registry co the lau (nhat la eCommerce).
 * - LUU Y (Odoo Online/SaaS): cai them app CO THE lam tang phi thue bao.
 */
import { loadConfig } from "../odoo/config.js";
import { OdooClient, OdooError } from "../odoo/client.js";

// Cac app muon cai (ten ky thuat).
const TARGETS = ["purchase", "whatsapp", "website_sale"];

interface Module {
  id: number;
  name: string;
  shortdesc: string;
  state: string; // uninstalled | installed | to install | to upgrade ...
}

async function main(): Promise<void> {
  // Client rieng voi timeout 5 phut cho buoc cai.
  const odoo = new OdooClient({ ...loadConfig(), timeoutMs: 300000 });

  const mods = await odoo.searchRead<Module>(
    "ir.module.module",
    [["name", "in", TARGETS]],
    { fields: ["name", "shortdesc", "state"] },
  );

  console.log("→ Trang thai hien tai:\n");
  for (const m of mods) {
    console.log(`  ${m.state.padEnd(12)} ${m.name.padEnd(16)} ${m.shortdesc}`);
  }

  const toInstall = mods.filter((m) => m.state === "uninstalled");
  if (toInstall.length === 0) {
    console.log("\n✅ Khong co gi de cai — tat ca da cai.");
    return;
  }

  console.log(
    `\n→ Dang cai (co the mat 1-3 phut): ${toInstall.map((m) => m.name).join(", ")} ...`,
  );

  // Cai tat ca cung mot lan (mot lan reload registry).
  await odoo.execute("ir.module.module", "button_immediate_install", [
    toInstall.map((m) => m.id),
  ]);

  // Doc lai trang thai sau khi cai.
  const after = await odoo.searchRead<Module>(
    "ir.module.module",
    [["name", "in", TARGETS]],
    { fields: ["name", "state"] },
  );
  console.log("\n→ Trang thai sau khi cai:\n");
  for (const m of after) {
    const ok = m.state === "installed" ? "✓" : "…";
    console.log(`  ${ok} ${m.name.padEnd(16)} ${m.state}`);
  }
  console.log("\n✅ Xong. Chay `npm run explore` de doi chieu lai voi ke hoach 12 mang.");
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
