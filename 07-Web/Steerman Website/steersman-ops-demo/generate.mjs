// ===========================================================================
// Steersman Ops Demo — 2-month mock data generator (May 1 – Jun 30, 2026).
// Run:  node generate.mjs
// Output: data.js (browser) + demo-data.json (Odoo seed)
//
// Deterministic (seeded PRNG). Each entity maps to an Odoo model (odooModel).
// All UI-facing text is English.
// ===========================================================================
import { writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const __dirname = dirname(fileURLToPath(import.meta.url));

// --- seeded PRNG (mulberry32) ---------------------------------------------
function mulberry32(seed) {
  return function () {
    seed |= 0; seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const rnd = mulberry32(20260701);
const rint = (a, b) => Math.floor(rnd() * (b - a + 1)) + a;
const pick = (arr) => arr[Math.floor(rnd() * arr.length)];
const round1k = (n) => Math.round(n / 1000) * 1000;

// --- time window -----------------------------------------------------------
const PERIOD_START = "2026-05-01";
const PERIOD_END = "2026-06-30";
const TODAY = "2026-07-01";
const dayMs = 86400000;
const d = (iso) => new Date(iso + (iso.length === 10 ? "T00:00:00+07:00" : ""));
const iso = (date) => new Date(date).toISOString().slice(0, 10);
const addDays = (isoDate, n) => iso(d(isoDate).getTime() + n * dayMs);
function eachDay(s, e) { const out = []; for (let t = d(s).getTime(); t <= d(e).getTime(); t += dayMs) out.push(iso(t)); return out; }
const DAYS = eachDay(PERIOD_START, PERIOD_END);
const vndFmt = (n) => new Intl.NumberFormat("en-US").format(Math.round(n)) + " VND";

// --- company ---------------------------------------------------------------
const company = {
  name: "Steersman Brewery", founded: 2019,
  address: "84 Pham Viet Chanh, Thanh My Tay, Ho Chi Minh City",
  phone: "+84 76 760 1869", email: "info@steersman-brewery.com", currency: "VND",
};

// --- products (source: steersman-site/.../drinks.ts) -----------------------
const RAW = [
  ["BEER-FLYBEE", "Flying Bees", "beer", "Honey Ale", 4.9, 13, 55000, "distributed", "#F7C600"],
  ["BEER-DRKHRS", "Dark Horse", "beer", "Brown Ale", 5.5, 25, 55000, "distributed", "#EE7A30"],
  ["BEER-HPMNST", "Hoppy Monster", "beer", "Session IPA", 6.0, 45, 60000, "distributed", "#57B947"],
  ["BEER-SPCPRT", "Space Pirate", "beer", "Galaxy Hopped Lager", 4.2, 20, 60000, "distributed", "#8E5CC4"],
  ["BEER-EZVOYG", "Easy Voyage", "beer", "Pilsner", 5.0, 16, 40000, "taproom", "#E9CE6B"],
  ["SODA-MANGO", "Mango", "soda", "Hard Soda", 5.0, null, 50000, "distributed", "#D8392F"],
  ["SODA-PNKGUA", "Pink Guava", "soda", "Hard Soda", 5.0, null, 50000, "distributed", "#E8557E"],
  ["SODA-TRPNCH", "Tropical Punch", "soda", "Hard Soda", 6.9, null, 55000, "distributed", "#2E9BD6"],
  ["SODA-PEACH", "Peach", "soda", "Hard Soda", 5.5, null, 50000, "distributed", "#F2934F"],
  ["SODA-YUZLEM", "Yuzu Lemon", "soda", "Hard Soda", 7.9, null, 55000, "taproom", "#E4D24A"],
  ["NA-HOPWTR", "Hop Water", "water", "Seltzer (Non-Alcoholic)", 0, null, 30000, "taproom", "#7FB7A6"],
];
const products = RAW.map(([sku, name, cat, style, abv, ibu, glass, available, accent], i) => ({
  id: i + 1, odooModel: "product.template", sku, name, category: cat, style, abv, ibu,
  available, accent, priceGlass: glass, priceWholesaleCan: round1k(glass * 0.55),
  priceKeg20: round1k(glass * 0.55 * 54), costCan: round1k(glass * 0.30), popularity: 0,
}));
const bySku = Object.fromEntries(products.map((p) => [p.sku, p]));
const distributed = products.filter((p) => p.available === "distributed");
const POP = { "BEER-FLYBEE": 16, "BEER-DRKHRS": 14, "BEER-HPMNST": 12, "BEER-SPCPRT": 11,
  "BEER-EZVOYG": 9, "SODA-MANGO": 10, "SODA-PNKGUA": 7, "SODA-TRPNCH": 8, "SODA-PEACH": 6,
  "SODA-YUZLEM": 5, "NA-HOPWTR": 2 };
products.forEach((p) => (p.popularity = POP[p.sku] || 5));
const totalPop = products.reduce((s, p) => s + p.popularity, 0);

// --- partners: wholesale, club, vendors ------------------------------------
const WHOLESALE = [
  ["Midway Saigon", "Ho Chi Minh City", "District 1", "Bar"],
  ["Roadhouse Da Nang", "Da Nang", "My Khe Beachfront", "Bar & Grill"],
  ["Sailaway Bar", "Ho Chi Minh City", "District 1", "Cocktail Bar"],
  ["Anchor Tap House", "Ho Chi Minh City", "Thao Dien, District 2", "Tap House"],
  ["Harbor 76", "Ho Chi Minh City", "District 7", "Gastropub"],
  ["Mariner Bottle Shop", "Ho Chi Minh City", "District 3", "Bottle Shop"],
  ["Lighthouse Bistro", "Da Nang", "Son Tra", "Bistro"],
  ["Dockside Grill", "Da Nang", "An Thuong", "Restaurant"],
  ["The Galley Pub", "Hanoi", "Tay Ho", "Pub"],
  ["Compass Lounge", "Hanoi", "Hoan Kiem", "Lounge"],
];
const VENDORS = [
  ["Weyermann Malt VN", "Malt supplier", "malt"],
  ["Yakima Hops Imports", "Imported hops", "hops"],
  ["Lallemand Yeast Asia", "Brewing yeast", "yeast"],
  ["Crown Cans & Packaging", "Cans, lids, cartons", "packaging"],
  ["SaigonGas CO2", "Food-grade CO2", "co2"],
];
const FIRST = ["An", "Minh", "Lan", "Tu", "Ha", "Khoa", "Mai", "Long", "Trang", "Nam", "Linh", "Phuc", "Vy", "Quan", "Thao"];
const LAST = ["Nguyen", "Tran", "Le", "Pham", "Hoang", "Vu", "Dang", "Bui", "Do", "Ho"];

const partners = [];
let pid = 0;
WHOLESALE.forEach(([name, city, area, type], i) => {
  partners.push({ id: ++pid, odooModel: "res.partner", kind: "wholesale", isCompany: true,
    name, city, area, venueType: type, contact: `${pick(FIRST)} ${pick(LAST)}`,
    phone: `09${rint(10, 99)} ${rint(100, 999)} ${rint(100, 999)}`,
    email: `order@${name.toLowerCase().replace(/[^a-z]+/g, "")}.vn`,
    since: addDays(PERIOD_START, -rint(30, 400)), featured: i < 2 });
});
const clubMembers = [];
for (let i = 0; i < 42; i++) {
  const name = `${pick(FIRST)} ${pick(LAST)}`;
  const p = { id: ++pid, odooModel: "res.partner", kind: "club", isCompany: false, name,
    city: pick(["Ho Chi Minh City", "Ho Chi Minh City", "Ho Chi Minh City", "Da Nang", "Hanoi"]),
    email: `${name.toLowerCase().replace(/[^a-z]+/g, ".")}${rint(1, 99)}@gmail.com`,
    phone: `09${rint(10, 99)}${rint(100000, 999999)}`, joinedAt: addDays(PERIOD_START, rint(0, 60)), consent: true };
  partners.push(p); clubMembers.push(p);
}
const vendors = VENDORS.map(([name, desc, kind]) => {
  const v = { id: ++pid, odooModel: "res.partner", kind: "vendor", isCompany: true, name, desc, vendorKind: kind };
  partners.push(v); return v;
});
const wholesale = partners.filter((p) => p.kind === "wholesale");

// --- production (mrp.production) -------------------------------------------
const TANKS = ["FV1", "FV2", "FV3", "FV4", "Brite-1"];
const batches = []; const schedule = []; const producedCans = {};
let bn = 0;
const brewRotation = [...distributed, ...distributed, bySku["BEER-EZVOYG"], bySku["SODA-YUZLEM"]].filter(Boolean);
for (let day = 0; day < DAYS.length; day += 4) {
  const brewDate = DAYS[day];
  const p = brewRotation[bn % brewRotation.length];
  const liters = pick([200, 200, 300, 400]);
  const cans = Math.round((liters * 0.95) / 0.33);
  const kegs = pick([2, 3, 4, 0]);
  const packDate = addDays(brewDate, rint(16, 24));
  const tank = TANKS[bn % TANKS.length];
  const done = d(packDate).getTime() < d(TODAY).getTime();
  const fermenting = !done && d(brewDate).getTime() <= d(TODAY).getTime();
  const lot = `L-${p.sku.split("-")[1]}-${brewDate.replace(/-/g, "").slice(2)}`;
  batches.push({ id: ++bn, odooModel: "mrp.production", ref: `WH/MO/${String(1000 + bn).slice(1)}`,
    productId: p.id, product: p.name, style: p.style, sku: p.sku, liters, cans, kegs, tank, lot,
    brewDate, packageDate: packDate, state: done ? "done" : fermenting ? "progress" : "confirmed",
    fg: +(1.008 + rnd() * 0.006).toFixed(3), abvReal: +(p.abv + (rnd() - 0.5) * 0.3).toFixed(1),
    expiry: addDays(packDate, 270), costPerLiter: round1k(p.costCan / 0.33) });
  schedule.push({ tank, productId: p.id, product: p.name, accent: p.accent, start: brewDate, end: packDate,
    stage: done ? "Packaged" : fermenting ? "Fermenting" : "Scheduled" });
  if (done) producedCans[p.sku] = (producedCans[p.sku] || 0) + cans;
}

// --- wholesale orders (sale.order) -----------------------------------------
const soldWholesaleCans = {}; const wholesaleOrders = [];
let on = 0;
for (let day = 2; day < DAYS.length; day += rint(2, 3)) {
  const date = DAYS[day]; const partner = pick(wholesale);
  const lines = []; const chosen = new Set();
  for (let l = 0; l < rint(2, 4); l++) {
    const prod = pick(distributed);
    if (chosen.has(prod.sku)) continue; chosen.add(prod.sku);
    const asKeg = prod.category === "beer" && rnd() < 0.4;
    if (asKeg) { const qty = rint(2, 6);
      lines.push({ productId: prod.id, product: prod.name, unit: "Keg 20L", qty, price: prod.priceKeg20, subtotal: qty * prod.priceKeg20 });
    } else { const qty = rint(2, 12) * 24;
      lines.push({ productId: prod.id, product: prod.name, unit: "Can 330ml", qty, price: prod.priceWholesaleCan, subtotal: qty * prod.priceWholesaleCan });
      soldWholesaleCans[prod.sku] = (soldWholesaleCans[prod.sku] || 0) + qty; }
  }
  const total = lines.reduce((s, x) => s + x.subtotal, 0);
  const ageDays = (d(TODAY).getTime() - d(date).getTime()) / dayMs;
  let state, invoice;
  if (ageDays > 20) { state = "done"; invoice = rnd() < 0.85 ? "paid" : "open"; }
  else if (ageDays > 7) { state = "sale"; invoice = rnd() < 0.5 ? "open" : "to_invoice"; }
  else { state = rnd() < 0.6 ? "sale" : "draft"; invoice = "no"; }
  wholesaleOrders.push({ id: ++on, odooModel: "sale.order", ref: `S${String(10000 + on).slice(1)}`,
    partnerId: partner.id, partner: partner.name, city: partner.city, date, deliveryDate: addDays(date, rint(1, 4)),
    lines, total, state, invoiceState: invoice });
}
const wholesaleRevenue = wholesaleOrders.filter((o) => o.state !== "draft").reduce((s, x) => s + x.total, 0);

// --- POS taproom (pos.order) — daily revenue -------------------------------
const posDaily = []; const posUnitsBySku = {};
for (const date of DAYS) {
  const dow = d(date).getDay();
  const weekend = dow === 5 || dow === 6 || dow === 0;
  const thursday = dow === 4;
  const base = weekend ? rint(55, 85) : rint(28, 48);
  const covers = thursday ? base + rint(10, 20) : base;
  const revenue = round1k(covers * rint(150, 240) * 1000 * (0.9 + rnd() * 0.3));
  posDaily.push({ date, dow, weekend, thursday, covers, orders: Math.round(covers / rint(2, 3)), revenue, odooModel: "pos.order" });
  const units = Math.round(revenue / 52000);
  for (const p of products) posUnitsBySku[p.sku] = (posUnitsBySku[p.sku] || 0) + Math.round((units * p.popularity) / totalPop);
}
const posRevenue = posDaily.reduce((s, x) => s + x.revenue, 0);
const posRecent = [];
let prn = 0;
for (const date of DAYS.slice(-3)) {
  for (let k = 0; k < rint(4, 6); k++) {
    const lines = [];
    for (let l = 0; l < rint(1, 4); l++) { const p = weightedProduct(); const qty = rint(1, 4);
      lines.push({ product: p.name, qty, price: p.priceGlass, subtotal: qty * p.priceGlass }); }
    const total = lines.reduce((s, x) => s + x.subtotal, 0);
    posRecent.push({ id: ++prn, odooModel: "pos.order", ref: `POS/${date.slice(5).replace("-", "")}/${String(100 + prn).slice(1)}`,
      datetime: `${date} ${rint(16, 23)}:${String(rint(0, 59)).padStart(2, "0")}`, table: `Table ${rint(1, 14)}`,
      lines, total, payment: pick(["Cash", "QR transfer", "QR transfer", "Card"]) });
  }
}
function weightedProduct() { let r = rnd() * totalPop; for (const p of products) { r -= p.popularity; if (r <= 0) return p; } return products[0]; }

// --- purchasing (purchase.order) -------------------------------------------
const MATERIALS = [
  ["Pale Malt", "kg", 28000, "malt"], ["Munich Malt", "kg", 32000, "malt"],
  ["Crystal Malt 60L", "kg", 38000, "malt"], ["Chocolate Malt", "kg", 42000, "malt"],
  ["Galaxy Hops", "kg", 1250000, "hops"], ["Citra Hops", "kg", 1400000, "hops"],
  ["EKG Hops", "kg", 980000, "hops"], ["English Ale Yeast", "pack", 320000, "yeast"],
  ["Empty Can 330ml", "can", 2600, "packaging"], ["Can Lid", "pc", 350, "packaging"],
  ["Carton (24)", "carton", 9000, "packaging"], ["CO2 Cylinder", "cyl", 480000, "co2"],
];
const purchases = [];
let pon = 0;
for (let day = 0; day < DAYS.length; day += rint(5, 7)) {
  const date = DAYS[day]; const vendor = pick(vendors);
  const mats = MATERIALS.filter((m) => m[3] === vendor.vendorKind);
  const lines = mats.slice(0, rint(1, mats.length)).map(([name, uom, price]) => {
    const qty = uom === "can" || uom === "pc" ? rint(20, 60) * 100 : rint(20, 120);
    return { material: name, uom, qty, price, subtotal: qty * price };
  });
  if (!lines.length) continue;
  const total = lines.reduce((s, x) => s + x.subtotal, 0);
  const ageDays = (d(TODAY).getTime() - d(date).getTime()) / dayMs;
  purchases.push({ id: ++pon, odooModel: "purchase.order", ref: `P${String(10000 + pon).slice(1)}`,
    vendorId: vendor.id, vendor: vendor.name, date, lines, total,
    state: ageDays > 10 ? "purchase" : rnd() < 0.5 ? "purchase" : "draft", received: ageDays > 6 });
}

// --- inventory (stock.quant) -----------------------------------------------
const inventory = products.map((p) => {
  let onHand = (producedCans[p.sku] || 0) - (soldWholesaleCans[p.sku] || 0) - (posUnitsBySku[p.sku] || 0);
  if (p.available !== "distributed") onHand = rint(40, 160);
  if (onHand < 0) onHand = rint(6, 28);
  const reorderMin = p.category === "beer" ? 120 : 96;
  return { productId: p.id, odooModel: "stock.quant", sku: p.sku, name: p.name, category: p.category,
    accent: p.accent, onHand, uom: "Can 330ml", reorderMin, low: onHand < reorderMin, location: "Finished Goods Cold Store" };
});
const matInventory = MATERIALS.slice(0, 8).map(([name, uom], i) => ({
  productId: 1000 + i, odooModel: "stock.quant", name, uom, onHand: rint(15, 200),
  reorderMin: 40, low: rnd() < 0.3, location: "Raw Materials", category: "material" }));

// --- CRM (crm.lead) --------------------------------------------------------
const STAGES = ["New", "Qualified", "Proposal", "Negotiation", "Won"];
const LEAD_NAMES = [
  ["Coastline Beer Garden", "Da Nang", "Bar", 32000000],
  ["Saigon Rooftop 23", "Ho Chi Minh City", "Rooftop Bar", 48000000],
  ["West Lake Taproom", "Hanoi", "Tap House", 28000000],
  ["The Local Pour", "Ho Chi Minh City", "Gastropub", 22000000],
  ["Beachcomber Hoi An", "Hoi An", "Beach Bar", 18000000],
  ["Hub Nguyen Hue", "Ho Chi Minh City", "Lounge", 55000000],
  ["Mekong Brews & Bites", "Can Tho", "Restaurant", 15000000],
  ["Northside Bottle Co.", "Hanoi", "Bottle Shop", 26000000],
];
const crm = LEAD_NAMES.map(([name, city, type, rev], i) => ({
  id: i + 1, odooModel: "crm.lead", name: `[Wholesale] ${name}`, partnerName: name, city, venueType: type,
  contact: `${pick(FIRST)} ${pick(LAST)}`, email: `sales@${name.toLowerCase().replace(/[^a-z]+/g, "")}.vn`,
  stage: STAGES[Math.min(i % STAGES.length, STAGES.length - 1)], expectedRevenue: rev,
  source: pick(["Website (Wholesale form)", "Referral", "Event", "Instagram"]), createdAt: addDays(PERIOD_START, rint(2, 58)) }));

// --- Accounting (account.move) ---------------------------------------------
const invoices = []; let invn = 0;
for (const o of wholesaleOrders) {
  if (o.invoiceState === "no" || o.invoiceState === "to_invoice") continue;
  const paid = o.invoiceState === "paid"; invn++;
  invoices.push({ id: invn, odooModel: "account.move", moveType: "out_invoice",
    number: `INV/2026/${String(1000 + invn).slice(1)}`, partner: o.partner, partnerId: o.partnerId,
    invoiceDate: o.date, dueDate: addDays(o.date, 15), amount: o.total, residual: paid ? 0 : o.total,
    state: "posted", paymentState: paid ? "paid" : "not_paid" });
}
const bills = []; let billn = 0;
for (const po of purchases) {
  if (!po.received) continue; const paid = (d(TODAY).getTime() - d(po.date).getTime()) / dayMs > 20; billn++;
  bills.push({ id: billn, odooModel: "account.move", moveType: "in_invoice",
    number: `BILL/2026/${String(1000 + billn).slice(1)}`, vendor: po.vendor, invoiceDate: addDays(po.date, 2),
    dueDate: addDays(po.date, 30), amount: po.total, residual: paid ? 0 : po.total, state: "posted",
    paymentState: paid ? "paid" : "not_paid" });
}
const arOpen = invoices.filter((i) => i.paymentState !== "paid");
const apOpen = bills.filter((b) => b.paymentState !== "paid");
const accounting = {
  invoices, bills,
  arOpen: { count: arOpen.length, amount: arOpen.reduce((s, i) => s + i.residual, 0) },
  apOpen: { count: apOpen.length, amount: apOpen.reduce((s, b) => s + b.residual, 0) },
  cashIn: invoices.filter((i) => i.paymentState === "paid").reduce((s, i) => s + i.amount, 0) + posRevenue,
  cashOut: bills.filter((b) => b.paymentState === "paid").reduce((s, b) => s + b.amount, 0),
  vatCollected: round1k((wholesaleRevenue + posRevenue) * 0.08),
};

// --- Planning / shifts (planning.slot) — upcoming week ---------------------
const ROLE_COLOR = { Bartender: "#F7C600", Server: "#57B947", Brewer: "#2E9BD6", Kitchen: "#EE7A30", Manager: "#8E5CC4" };
const STAFF = ["Tu", "Lan", "Khoa", "Mai", "Long", "Trang", "Nam", "Linh", "Phuc", "Vy"];
const planning = []; let plid = 0;
for (let dd = 0; dd < 7; dd++) {
  const date = addDays(TODAY, dd); const dow = d(date).getDay();
  const fest = date === "2026-07-04" || date === "2026-07-05";
  const slots = fest ? [["Bartender", 2], ["Server", 3], ["Brewer", 1], ["Kitchen", 2], ["Manager", 1]]
    : [["Bartender", 1], ["Server", 1], ["Kitchen", 1], ["Manager", 1]];
  for (const [role, cnt] of slots) for (let c = 0; c < cnt; c++)
    planning.push({ id: ++plid, odooModel: "planning.slot", date, role, person: pick(STAFF),
      start: dow === 6 || dow === 0 ? "12:00" : "16:00", end: "23:00", color: ROLE_COLOR[role], fest });
}

// --- To-Do (project.task) --------------------------------------------------
const TODOS = [
  ["Order Citra & Galaxy hops for July brews", "Procurement", "High"],
  ["Reply to Coastline Beer Garden wholesale enquiry", "Sales", "High"],
  ["Design BBQ & Brews Fest poster", "Marketing", "Medium"],
  ["Service FV3 glycol cooling", "Brewery Ops", "High"],
  ["Restock 330ml cans (below reorder point)", "Procurement", "Medium"],
  ["Schedule Space Pirate brew (low stock)", "Brewery Ops", "High"],
  ["Reconcile June bank statement", "Finance", "Medium"],
  ["Follow up unpaid invoices (Roadhouse, Harbor 76)", "Finance", "High"],
  ["Update taproom menu boards", "Taproom", "Low"],
  ["Onboard new bartender", "Taproom", "Low"],
  ["Send Beer Club July newsletter", "Marketing", "Medium"],
  ["Submit e-invoice provider paperwork", "Finance", "Medium"],
];
const todos = TODOS.map(([title, project, priority], i) => ({
  id: i + 1, odooModel: "project.task", title, project, priority, assignee: pick(STAFF),
  stage: i < 5 ? "In Progress" : i < 9 ? "To Do" : "Done", due: addDays(TODAY, rint(-3, 12)) }));

// --- Discuss channels (discuss.channel) ------------------------------------
const discuss = [
  { name: "general", desc: "Whole-team announcements", members: 14, messages: [
    { author: "Quan (Owner)", time: "2026-06-30 18:20", text: "Great month, team! BBQ & Brews Fest this weekend — let's make it the best one yet." },
    { author: "Mai (Manager)", time: "2026-06-30 18:25", text: "Shifts are posted in Planning. Extra hands Fri–Sun." } ] },
  { name: "brewing", desc: "Brewery operations & batches", members: 4, messages: [
    { author: "Khoa (Brewer)", time: "2026-06-29 09:10", text: "FV1 Dark Horse hit FG 1.012 — packaging Thursday." },
    { author: "Long (Brewer)", time: "2026-06-29 09:30", text: "Space Pirate stock is low — scheduling a 400L batch Monday." } ] },
  { name: "taproom-pos", desc: "Taproom & POS floor", members: 6, messages: [
    { author: "Lan (Bar)", time: "2026-06-30 22:50", text: "Closed session: 11.8M VND, cash counted & matched." },
    { author: "Tu (Bar)", time: "2026-06-30 23:02", text: "QR self-order working great at tables 5–9." } ] },
  { name: "sales-wholesale", desc: "Wholesale accounts & pipeline", members: 3, messages: [
    { author: "Nam (Sales)", time: "2026-06-29 14:15", text: "Anchor Tap House wants 4 kegs Hoppy Monster + 5 cases Mango this week." },
    { author: "Trang (Sales)", time: "2026-06-29 15:00", text: "Coastline Beer Garden moved to Proposal — sending samples." } ] },
  { name: "management", desc: "Owners & managers", members: 3, messages: [
    { author: "Mai (Manager)", time: "2026-06-30 21:05", text: "AI daily report is in. Receivables to chase: Roadhouse, Harbor 76." } ] },
];

// --- Events (event.event) --------------------------------------------------
const events = [
  { id: 1, odooModel: "event.event", title: "BBQ & Brews Fest", start: "2026-07-04T16:00:00+07:00",
    end: "2026-07-05T23:00:00+07:00", location: "Steersman Taproom, 84 Pham Viet Chanh", type: "Festival", status: "Upcoming",
    desc: "Two days of low-and-slow BBQ, the full beer & hard-soda lineup on tap (including taproom exclusives), and live music both nights. Free entry." },
  { id: 2, odooModel: "event.event", title: "Tap Takeover @ Sailaway Bar", start: "2026-06-20T18:00:00+07:00",
    end: "2026-06-20T23:00:00+07:00", location: "Sailaway Bar, District 1", type: "Tap Takeover", status: "Past",
    desc: "Six Steersman lines on tap at Sailaway, first-pint specials." },
  { id: 3, odooModel: "event.event", title: "Brewery Tour & Tasting", start: "2026-06-07T15:00:00+07:00",
    end: "2026-06-07T17:00:00+07:00", location: "Steersman Brewery", type: "Tour", status: "Past",
    desc: "Brewery tour + tasting of 5 lines, the dorm-room-2019 origin story." },
  { id: 4, odooModel: "event.event", title: "Thirsty Thursday (weekly)", start: "2026-05-01T16:00:00+07:00",
    end: "2026-12-31T23:59:59+07:00", location: "Steersman Taproom", type: "Promotion", status: "Recurring",
    desc: "Every Thursday: 20% off all 900ml growlers to take home." },
];

// --- Messages (whatsapp.message) -------------------------------------------
const messages = []; let mn = 0;
for (const o of wholesaleOrders.slice(-6)) messages.push({ id: ++mn, odooModel: "whatsapp.message", channel: "WhatsApp",
  direction: "out", party: o.partner, datetime: `${o.date} 09:${String(rint(0, 59)).padStart(2, "0")}`,
  type: "Order confirmation", status: "Sent",
  text: `Hi ${o.partner}! Steersman confirms order ${o.ref} for ${vndFmt(o.total)}. Delivery expected ${o.deliveryDate}. Thank you!` });
for (const o of wholesaleOrders.filter((x) => x.invoiceState === "open").slice(0, 4)) messages.push({ id: ++mn,
  odooModel: "whatsapp.message", channel: "WhatsApp", direction: "out", party: o.partner,
  datetime: `${addDays(o.date, 15)} 10:30`, type: "Payment reminder", status: "Sent",
  text: `Dear ${o.partner}, the invoice for order ${o.ref} (${vndFmt(o.total)}) is now due. Kindly arrange payment. Thank you!` });
messages.push({ id: ++mn, odooModel: "whatsapp.message", channel: "WhatsApp", direction: "out",
  party: "Beer Club (42 members)", datetime: "2026-06-28 17:00", type: "Promotion", status: "Sent",
  text: "BBQ & Brews Fest Jul 4–5 at the taproom! Live music, low-and-slow BBQ, full beer lineup. Free entry — see you there!" });
messages.push({ id: ++mn, odooModel: "whatsapp.message", channel: "WhatsApp", direction: "in",
  party: "Anchor Tap House", datetime: "2026-06-29 14:12", type: "Order enquiry", status: "Received",
  text: "Do you have Hoppy Monster 20L kegs in stock? We'll take 4 kegs + 5 cases of Mango this week." });
messages.push({ id: ++mn, odooModel: "whatsapp.message", channel: "WhatsApp", direction: "out",
  party: "Owner (AI report)", datetime: "2026-06-30 21:00", type: "AI daily report", status: "Sent",
  text: "Jun 30 report: Taproom revenue 11.8M (+9% d/d). Top sellers: Flying Bees, Dark Horse, Mango. Space Pirate low (18 cans). Suggest scheduling a Space Pirate brew next week." });

// --- KPIs + top products ---------------------------------------------------
const litersBrewed = batches.filter((b) => b.state === "done").reduce((s, b) => s + b.liters, 0);
const cansProduced = Object.values(producedCans).reduce((s, n) => s + n, 0);
const kpis = {
  totalRevenue: posRevenue + wholesaleRevenue, posRevenue, wholesaleRevenue,
  posOrders: posDaily.reduce((s, x) => s + x.orders, 0), wholesaleOrders: wholesaleOrders.length,
  batches: batches.length, litersBrewed, cansProduced, wholesaleAccounts: wholesale.length,
  clubMembers: clubMembers.length, openLeads: crm.filter((c) => c.stage !== "Won").length,
  lowStock: inventory.filter((i) => i.low).length,
  arOpen: accounting.arOpen.amount, apOpen: accounting.apOpen.amount,
  openTasks: todos.filter((t) => t.stage !== "Done").length,
};
const topProducts = products.map((p) => ({ name: p.name, sku: p.sku, accent: p.accent, category: p.category,
  units: posUnitsBySku[p.sku] || 0, revenue: (posUnitsBySku[p.sku] || 0) * p.priceGlass })).sort((a, b) => b.revenue - a.revenue);

// --- write -----------------------------------------------------------------
const DATA = {
  meta: { generatedAt: new Date().toISOString(), periodStart: PERIOD_START, periodEnd: PERIOD_END, today: TODAY, company, source: "mock" },
  kpis, topProducts, products, partners, wholesale, clubMembers, vendors,
  batches, schedule, wholesaleOrders, posDaily, posRecent, purchases, inventory, matInventory,
  crm, accounting, planning, todos, discuss, events, messages,
};
writeFileSync(join(__dirname, "data.js"), "window.STEERSMAN = " + JSON.stringify(DATA) + ";\n");
writeFileSync(join(__dirname, "demo-data.json"), JSON.stringify(DATA, null, 2));

console.log("Generated mock data:");
console.log("  Products       :", products.length);
console.log("  Partners       :", partners.length, `(wholesale ${wholesale.length}, club ${clubMembers.length}, vendor ${vendors.length})`);
console.log("  Batches        :", batches.length, `(${litersBrewed} L, ${cansProduced} cans)`);
console.log("  Wholesale ords :", wholesaleOrders.length);
console.log("  POS days       :", posDaily.length);
console.log("  Purchases      :", purchases.length);
console.log("  Invoices/Bills :", invoices.length, "/", bills.length);
console.log("  Planning slots :", planning.length);
console.log("  To-Do tasks    :", todos.length);
console.log("  Discuss chans  :", discuss.length);
console.log("  CRM / Events   :", crm.length, "/", events.length);
console.log("  Total revenue  :", vndFmt(kpis.totalRevenue));
console.log("  -> data.js + demo-data.json");
