import "dotenv/config";

/**
 * Cau hinh ket noi Odoo, doc tu bien moi truong (.env).
 *
 * TAI SAO doc tu env ma khong hardcode:
 *  - API key la bi mat. Hardcode = lo key khi push code/chia se man hinh.
 *  - Moi moi truong (local / staging Odoo.sh / production) co URL+DB khac nhau;
 *    env cho phep doi ma khong sua code.
 */
export interface OdooConfig {
  url: string;
  db: string;
  login: string;
  apiKey: string;
  timeoutMs: number;
}

function required(name: string): string {
  const v = process.env[name];
  if (!v || v.trim() === "") {
    throw new Error(
      `[steersman-odoo] Thieu bien moi truong ${name}.\n` +
        `  -> Copy .env.example thanh .env va dien gia tri.\n` +
        `  -> Huong dan: docs/02-ket-noi-va-bao-mat.md`,
    );
  }
  return v.trim();
}

/**
 * Chuan hoa URL ve goc instance de ghep "/jsonrpc" cho dung.
 * Chap nhan ca khi nguoi dung dan kem duong dan web client:
 *   https://x.odoo.com/odoo  ->  https://x.odoo.com
 *   https://x.odoo.com/web/  ->  https://x.odoo.com
 */
export function normalizeOdooUrl(raw: string): string {
  return raw
    .trim()
    .replace(/\/+$/, "") // bo "/" cuoi
    .replace(/\/(odoo|web)$/i, "") // bo duong dan web client neu co
    .replace(/\/+$/, ""); // bo "/" cuoi lan nua (phong khi "/odoo/")
}

export function loadConfig(): OdooConfig {
  const timeoutRaw = process.env.ODOO_TIMEOUT_MS ?? "30000";
  const timeoutMs = Number.parseInt(timeoutRaw, 10);
  return {
    url: normalizeOdooUrl(required("ODOO_URL")),
    db: required("ODOO_DB"),
    login: required("ODOO_LOGIN"),
    apiKey: required("ODOO_API_KEY"),
    timeoutMs: Number.isFinite(timeoutMs) && timeoutMs > 0 ? timeoutMs : 30000,
  };
}
