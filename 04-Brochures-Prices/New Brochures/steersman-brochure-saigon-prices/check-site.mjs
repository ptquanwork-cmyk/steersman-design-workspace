import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = dirname(fileURLToPath(import.meta.url));
const html = readFileSync(join(root, "index.html"), "utf8");
const content = JSON.parse(readFileSync(join(root, "content.json"), "utf8"));
const get = (path) => path.split(".").reduce((value, key) => value?.[key], content);

assert.equal((html.match(/class="product-chapter /g) ?? []).length, 8, "expected 8 product chapters");
assert.equal(new Set([...html.matchAll(/\sid="([^"]+)"/g)].map((match) => match[1])).size,
  [...html.matchAll(/\sid="([^"]+)"/g)].length, "duplicate HTML id");
assert.equal((html.match(/class="product-specs product-prices"/g) ?? []).length, 8, "expected 8 product price blocks");
for (const field of ["salesUnitLabel", "bottleCanPrice", "boxOf24Price", "unitPrice", "kegPrice", "recommendedUnitLabel", "recommendedBottleCanPrice"]) {
  assert.equal((html.match(new RegExp(`data-i18n="products\\.\\d+\\.${field}"`, "g")) ?? []).length, 8, `expected 8 ${field} fields`);
}
assert(!html.includes("packs-visual"), "Removed pack reference image found");
assert(!html.includes("recommendedKegPrice"), "Recommended keg selling price found");
assert(!html.includes("hero-gallery"), "Life at STEERSMAN section found");
assert(!html.includes("Along the way"), "Along the way copy found");

const expectedPrices = {
  "Flying Bees": ["41,000 VND", "984,000 VND", "41,000 VND / bottle", "1,700,000 VND", "90,000 VND"],
  "Dark Horse": ["41,000 VND", "984,000 VND", "41,000 VND / bottle", "1,700,000 VND", "90,000 VND"],
  "Hoppy Monster": ["44,000 VND", "1,056,000 VND", "44,000 VND / bottle", "1,900,000 VND", "99,000 VND"],
  "Space Pirate": ["44,000 VND", "1,056,000 VND", "44,000 VND / bottle", "1,900,000 VND", "99,000 VND"],
  "Mango": ["31,000 VND", "744,000 VND", "31,000 VND / can", "1,400,000 VND", "80,000 VND"],
  "Pink Guava": ["34,000 VND", "816,000 VND", "34,000 VND / can", "1,550,000 VND", "80,000 VND"],
  "Peach": ["34,000 VND", "816,000 VND", "34,000 VND / can", "1,550,000 VND", "80,000 VND"],
  "Tropical Punch": ["36,000 VND", "864,000 VND", "36,000 VND / can", "1,600,000 VND", "90,000 VND"]
};
for (const product of content.products) {
  assert.deepEqual([product.bottleCanPrice, product.boxOf24Price, product.unitPrice.en, product.kegPrice, product.recommendedBottleCanPrice], expectedPrices[product.name], `wrong Saigon price: ${product.name}`);
  assert.equal(product.salesUnitLabel.en, product.category === "craft-beer" ? "Bottle" : "Can", `wrong sales unit: ${product.name}`);
}

for (const [, path] of html.matchAll(/data-i18n(?:-aria-label)?="([^"]+)"/g)) {
  assert.notEqual(get(path), undefined, `missing content path: ${path}`);
}

for (const [, reference] of html.matchAll(/(?:src|href)="([^"#]+)"/g)) {
  if (/^(?:https?:|mailto:|tel:)/.test(reference)) continue;
  assert(existsSync(join(root, reference)), `missing local file: ${reference}`);
}

console.log("STEERSMAN static checks passed");
