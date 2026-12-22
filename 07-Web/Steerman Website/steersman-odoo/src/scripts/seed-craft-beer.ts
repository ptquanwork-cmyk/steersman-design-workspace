/**
 * Tao san pham bia thanh pham trong Odoo (greenfield helper).
 * Chay:  npm run seed:beer
 *
 * - Idempotent: chay nhieu lan khong tao trung (kiem tra theo default_code).
 * - CHI tao product.template co ban. Sau khi chay, vao Odoo de:
 *     1) Danh dau "Track Inventory" (storable) + Tracking = "By Lots".
 *     2) Tao mrp.bom (cong thuc) cho tung loai — xem docs/04-brewery-production.md.
 *
 * Nguon du lieu: steersman-site/src/lib/content/drinks.ts
 */
import { odoo, OdooError } from "../odoo/client.js";

interface BeerSeed {
  code: string; // default_code (SKU noi bo)
  name: string;
  style: string;
  abv: number;
  listPrice: number; // gia tham chieu (VND) — chinh lai theo bang gia thuc te
}

const CRAFT_BEERS: BeerSeed[] = [
  { code: "BEER-FLYBEE", name: "Flying Bees", style: "Honey Ale", abv: 4.9, listPrice: 55000 },
  { code: "BEER-DRKHRS", name: "Dark Horse", style: "Brown Ale", abv: 5.5, listPrice: 55000 },
  { code: "BEER-SPCPRT", name: "Space Pirate", style: "Craft Beer", abv: 5.0, listPrice: 55000 },
  { code: "BEER-HPMNST", name: "Hoppy Monster", style: "Craft Beer", abv: 6.0, listPrice: 65000 },
];

async function ensureProduct(b: BeerSeed): Promise<{ name: string; created: boolean; id: number }> {
  const existing = await odoo.searchRead<{ id: number }>(
    "product.template",
    [["default_code", "=", b.code]],
    { fields: ["id"], limit: 1 },
  );
  if (existing[0]) {
    return { name: b.name, created: false, id: existing[0].id };
  }
  const id = await odoo.create("product.template", {
    name: b.name,
    default_code: b.code,
    list_price: b.listPrice,
    description_sale: `${b.style} · ABV ${b.abv}%`,
    // Khong set 'type' o day de tuong thich nhieu phien ban Odoo;
    // hay danh dau storable + lot tracking trong giao dien (xem ghi chu cuoi).
  });
  return { name: b.name, created: true, id };
}

async function main(): Promise<void> {
  console.log("→ Seed san pham craft beer...\n");
  for (const b of CRAFT_BEERS) {
    const r = await ensureProduct(b);
    console.log(`  ${r.created ? "TAO MOI" : "da co  "}  #${r.id}  ${r.name} (${b.code})`);
  }

  console.log("\n✅ Xong. Buoc tiep theo trong Odoo:");
  console.log("   1) Inventory > Products: mo tung bia -> tab General Info");
  console.log("      - Product Type: bat 'Track Inventory' (storable).");
  console.log("      - Tab Inventory > Tracking: chon 'By Lots' (theo lo/me bia).");
  console.log("   2) Manufacturing > Bills of Materials: tao cong thuc cho tung bia.");
  console.log("   3) Tao bien the bao bi (330ml can / 500ml / keg 20L) neu can.");
  console.log("   -> Chi tiet: docs/04-brewery-production.md & docs/05-inventory.md");
}

main().catch((err: unknown) => {
  if (err instanceof OdooError) console.error("\n❌ Loi Odoo:", err.message);
  else console.error("\n❌ Loi:", err instanceof Error ? err.message : err);
  process.exit(1);
});
