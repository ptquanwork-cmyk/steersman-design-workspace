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
assert.equal((html.match(/data-i18n="products\.\d+\.casePrice"/g) ?? []).length, 8, "expected 8 case prices");
assert.equal((html.match(/data-i18n="products\.\d+\.unitPrice"/g) ?? []).length, 8, "expected 8 unit prices");
assert.equal((html.match(/data-i18n="products\.\d+\.sellingPrice"/g) ?? []).length, 8, "expected 8 selling prices");
assert(!html.includes("packs-visual"), "Choose your course reference image found");
assert(!html.includes("hero-gallery"), "Life at STEERSMAN section found");
assert(!html.includes("Along the way"), "Along the way copy found");

const expectedPrices = {
  "Flying Bees": ["1,104,000 VND", "46,000 VND / unit", "60,000 VND"],
  "Dark Horse": ["1,104,000 VND", "46,000 VND / unit", "60,000 VND"],
  "Hoppy Monster": ["1,176,000 VND", "49,000 VND / unit", "65,000 VND"],
  "Space Pirate": ["1,176,000 VND", "49,000 VND / unit", "65,000 VND"],
  "Mango": ["864,000 VND", "36,000 VND / unit", "50,000 VND"],
  "Pink Guava": ["936,000 VND", "39,000 VND / unit", "52,000 VND"],
  "Peach": ["936,000 VND", "39,000 VND / unit", "52,000 VND"],
  "Tropical Punch": ["984,000 VND", "41,000 VND / unit", "55,000 VND"]
};
for (const product of content.products) {
  assert.deepEqual([product.casePrice, product.unitPrice.en, product.sellingPrice], expectedPrices[product.name], `wrong price: ${product.name}`);
  assert.equal(Number(product.casePrice.replace(/\D/g, "")) / 24,
    Number(product.unitPrice.en.replace(/\D/g, "")), `unit price is not case price / 24: ${product.name}`);
}

for (const [, path] of html.matchAll(/data-i18n(?:-aria-label)?="([^"]+)"/g)) {
  assert.notEqual(get(path), undefined, `missing content path: ${path}`);
}

for (const [, reference] of html.matchAll(/(?:src|href)="([^"#]+)"/g)) {
  if (/^(?:https?:|mailto:|tel:)/.test(reference)) continue;
  assert(existsSync(join(root, reference)), `missing local file: ${reference}`);
}

console.log("STEERSMAN static checks passed");
