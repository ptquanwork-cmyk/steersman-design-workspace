/**
 * Steersman Brewery — lop tich hop Odoo.
 * Import tu day trong Next.js (steersman-site) hoac script bat ky.
 *
 *   import { odoo, createWholesaleLead, lowStock } from "steersman-odoo";
 */
export { odoo, OdooClient, OdooError } from "./odoo/client.js";
export type { Domain, SearchReadOptions } from "./odoo/client.js";
export { loadConfig } from "./odoo/config.js";
export type { OdooConfig } from "./odoo/config.js";

export * from "./odoo/models/partner.js";
export * from "./odoo/models/crm.js";
export * from "./odoo/models/inventory.js";
export * from "./odoo/models/production.js";
export * from "./odoo/models/sales.js";
export * from "./odoo/models/reporting.js";
