/**
 * Publish the production Vercel frontend inside Odoo Website.
 * Run: STEERSMAN_SITE_URL=https://... npm run seed:website
 *
 * The frontend remains a single deploy on Vercel; Odoo owns CRM/backend data.
 * This page is an idempotent, full-viewport host for that same production UI.
 */
import { loadConfig } from "../odoo/config.js";
import { OdooClient, OdooError } from "../odoo/client.js";

const odoo = new OdooClient({ ...loadConfig(), timeoutMs: 180000 });

function siteUrl(): string {
  const value = process.env.STEERSMAN_SITE_URL?.trim().replace(/\/+$/, "");
  if (!value || !/^https:\/\//i.test(value)) {
    throw new Error("STEERSMAN_SITE_URL must be the HTTPS Vercel production URL.");
  }
  return value.replace(/&/g, "&amp;").replace(/"/g, "&quot;");
}

async function main(): Promise<void> {
  const source = siteUrl();
  const key = "website.steersman_landing";
  const arch = `<t t-name="${key}">
    <html>
      <head>
        <meta charset="utf-8"/>
        <meta name="viewport" content="width=device-width, initial-scale=1"/>
        <title>Steersman Brewery</title>
      </head>
      <body style="margin:0;overflow:hidden;background:#14110c">
        <iframe src="${source}" title="Steersman Brewery" style="display:block;width:100%;height:100dvh;border:0" allow="fullscreen"> </iframe>
      </body>
    </html>
  </t>`;

  const existingView = await odoo.searchRead<{ id: number }>(
    "ir.ui.view",
    [["key", "=", key]],
    { fields: ["id"], limit: 1 },
  );
  const viewId =
    existingView[0]?.id ??
    (await odoo.create("ir.ui.view", {
      name: "Steersman Landing",
      key,
      type: "qweb",
      arch,
    }));
  if (existingView[0]) await odoo.write("ir.ui.view", [viewId], { arch });

  const url = "/steersman";
  const existingPage = await odoo.searchRead<{ id: number }>(
    "website.page",
    [["url", "=", url]],
    { fields: ["id"], limit: 1 },
  );
  const pageId =
    existingPage[0]?.id ??
    (await odoo.create("website.page", {
      name: "Steersman Landing",
      url,
      view_id: viewId,
      is_published: true,
    }));
  if (existingPage[0]) {
    await odoo.write("website.page", [pageId], { view_id: viewId, is_published: true });
  }

  console.log(`Published: ${loadConfig().url}${url} -> ${source}`);
}

main().catch((err: unknown) => {
  if (err instanceof OdooError) {
    console.error("Odoo error:", err.message);
    if (err.debug) console.error(err.debug);
  } else {
    console.error("Error:", err instanceof Error ? err.message : err);
  }
  process.exit(1);
});
