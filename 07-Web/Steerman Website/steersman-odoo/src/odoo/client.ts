import { loadConfig, type OdooConfig } from "./config.js";

/**
 * Client Odoo dung JSON-RPC qua endpoint `${ODOO_URL}/jsonrpc`.
 *
 * TAI SAO JSON-RPC (khong phai XML-RPC):
 *  - Khong can thu vien parse XML; chi dung `fetch` co san trong Node 18+ / Vercel.
 *  - Cung mot lop dich vu (`common`, `object`) nhu XML-RPC nen tinh nang day du.
 *  - API key dung y het password: truyen vao vi tri password cua authenticate/execute_kw.
 *
 * Vong doi:
 *  1) authenticate(db, login, apiKey)  -> tra ve uid (cache lai).
 *  2) execute_kw(db, uid, apiKey, model, method, args, kwargs) -> goi bat ky model nao.
 */

export type Domain = Array<[string, string, unknown] | "&" | "|" | "!">;

export interface SearchReadOptions {
  fields?: string[];
  offset?: number;
  limit?: number;
  order?: string;
  context?: Record<string, unknown>;
}

interface JsonRpcResponse<T> {
  jsonrpc: "2.0";
  id: number;
  result?: T;
  error?: {
    code: number;
    message: string;
    data?: {
      name?: string;
      debug?: string;
      message?: string;
      arguments?: unknown[];
    };
  };
}

let rpcId = 0;

export class OdooError extends Error {
  constructor(
    message: string,
    readonly odooName?: string,
    readonly debug?: string,
  ) {
    super(message);
    this.name = "OdooError";
  }
}

export class OdooClient {
  private uid: number | null = null;

  constructor(private readonly cfg: OdooConfig = loadConfig()) {}

  /** Goi JSON-RPC tho. Tu xu ly timeout + bóc loi Odoo thanh OdooError. */
  private async rpc<T>(service: string, method: string, args: unknown[]): Promise<T> {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), this.cfg.timeoutMs);
    try {
      const res = await fetch(`${this.cfg.url}/jsonrpc`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        signal: controller.signal,
        body: JSON.stringify({
          jsonrpc: "2.0",
          method: "call",
          id: ++rpcId,
          params: { service, method, args },
        }),
      });

      if (!res.ok) {
        throw new OdooError(
          `Odoo tra ve HTTP ${res.status} ${res.statusText} tai ${this.cfg.url}/jsonrpc. ` +
            `Kiem tra lai ODOO_URL (co dung instance khong?).`,
        );
      }

      const payload = (await res.json()) as JsonRpcResponse<T>;
      if (payload.error) {
        const d = payload.error.data;
        const msg = d?.message?.trim() || payload.error.message;
        throw new OdooError(`Odoo RPC: ${msg}`, d?.name, d?.debug);
      }
      return payload.result as T;
    } catch (err) {
      if (err instanceof Error && err.name === "AbortError") {
        throw new OdooError(
          `Het thoi gian cho (${this.cfg.timeoutMs}ms) khi goi Odoo. ` +
            `Tang ODOO_TIMEOUT_MS hoac kiem tra mang.`,
        );
      }
      throw err;
    } finally {
      clearTimeout(timer);
    }
  }

  /** Thong tin phien ban server — khong can dang nhap, dung de test ket noi. */
  version(): Promise<Record<string, unknown>> {
    return this.rpc("common", "version", []);
  }

  /** Dang nhap mot lan, cache uid cho cac lan goi sau. */
  async authenticate(): Promise<number> {
    if (this.uid != null) return this.uid;
    const uid = await this.rpc<number | false>("common", "authenticate", [
      this.cfg.db,
      this.cfg.login,
      this.cfg.apiKey,
      {},
    ]);
    if (!uid) {
      throw new OdooError(
        "Xac thuc that bai. Kiem tra ODOO_DB / ODOO_LOGIN / ODOO_API_KEY.\n" +
          "Luu y: API key phai duoc tao boi DUNG tai khoan ODOO_LOGIN.",
      );
    }
    this.uid = uid;
    return uid;
  }

  /** Workhorse: goi bat ky method nao tren bat ky model nao. */
  async execute<T = unknown>(
    model: string,
    method: string,
    args: unknown[] = [],
    kwargs: Record<string, unknown> = {},
  ): Promise<T> {
    const uid = await this.authenticate();
    return this.rpc<T>("object", "execute_kw", [
      this.cfg.db,
      uid,
      this.cfg.apiKey,
      model,
      method,
      args,
      kwargs,
    ]);
  }

  // --- Cac helper CRUD thuong dung -----------------------------------------

  searchRead<T = Record<string, unknown>>(
    model: string,
    domain: Domain = [],
    opts: SearchReadOptions = {},
  ): Promise<T[]> {
    // JSON.stringify tu dong bo cac key co gia tri undefined -> kwargs sach.
    return this.execute<T[]>(model, "search_read", [domain], {
      fields: opts.fields,
      offset: opts.offset,
      limit: opts.limit,
      order: opts.order,
      context: opts.context,
    });
  }

  searchCount(model: string, domain: Domain = []): Promise<number> {
    return this.execute<number>(model, "search_count", [domain]);
  }

  read<T = Record<string, unknown>>(
    model: string,
    ids: number[],
    fields?: string[],
  ): Promise<T[]> {
    return this.execute<T[]>(model, "read", [ids], { fields });
  }

  create(model: string, values: Record<string, unknown>): Promise<number> {
    return this.execute<number>(model, "create", [values]);
  }

  write(model: string, ids: number[], values: Record<string, unknown>): Promise<boolean> {
    return this.execute<boolean>(model, "write", [ids, values]);
  }

  unlink(model: string, ids: number[]): Promise<boolean> {
    return this.execute<boolean>(model, "unlink", [ids]);
  }

  // Luu y: Odoo 19 da bo public RPC `read_group`. Tong hop lam client-side
  // bang search_read (xem models/reporting.ts, models/inventory.ts, ai/report.ts).

  /** Metadata cac field cua model — huu ich de kham pha schema. */
  fieldsGet(
    model: string,
    attributes: string[] = ["string", "type", "required", "relation", "selection"],
  ): Promise<Record<string, Record<string, unknown>>> {
    return this.execute(model, "fields_get", [], { attributes });
  }
}

/** Instance dung chung — import o bat ky dau. */
export const odoo = new OdooClient();
