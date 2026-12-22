# Steersman Ops Dashboard

A single-page **operations dashboard** for Steersman Brewery — a clear, on-brand overview
to present to the owner. It runs two ways:

- **Static demo** — open `index.html`, shows a consistent 2-month mock dataset.
- **LIVE mode** — run the server and key sections pull **real, realtime data from Odoo**
  (`steerman.odoo.com`), refreshing every 20 seconds. A green **LIVE** badge appears.

Everything is in **English**. Currency is VND. Brand assets (logo, Bronco font) come from
the existing `steersman-site`.

---

## Run it

### Option A — LIVE (recommended)
```bash
cd steersman-ops-demo
npm run live          # = node server.mjs
# open http://localhost:8080
```
The server reads Odoo + OpenAI credentials from `../steersman-odoo/.env` (never committed)
and exposes:
- `GET /api/live` — dashboard data with live sections from Odoo
- `GET /api/report` — AI operations report (OpenAI, with data-driven fallback)

### Option B — Static
Double-click `index.html` (or `npx serve .`). Shows the mock dataset only, badge says
**DEMO DATA**.

---

## Sections (14) and their Odoo models

| Section | Odoo model | Live in server mode? |
|---|---|---|
| Overview | multiple | ✅ KPIs blended |
| Wholesale | `sale.order` | ✅ live |
| POS / Taproom | `pos.order` | Chart = sample · recent orders ✅ live |
| Production | `mrp.production` | sample (rich) |
| Inventory | `stock.quant` | sample |
| Purchasing | `purchase.order` | ✅ live |
| Accounting | `account.move` | ✅ live (invoices, bills, A/R, A/P) |
| CRM | `crm.lead` | ✅ live |
| Planning | `planning.slot` | sample |
| To-Do | `project.task` | sample (also seeded in Odoo) |
| Team Chat | `discuss.channel` | sample (also seeded in Odoo) |
| Events | `event.event` | sample |
| Messages | `whatsapp.message` | sample |
| AI Report | OpenAI + Odoo | ✅ live |

> “Live” sections re-query Odoo on every refresh. “Sample” sections show the generated
> 2-month dataset (e.g. the 61-day POS revenue chart) so the dashboard stays rich even
> where Odoo data is sparse. The underlying records for To-Do / Team Chat / POS / Accounting
> were also **seeded into Odoo**, so the owner can drill into them in the Odoo apps too.

---

## The AI report

`/api/report` gathers a live snapshot from Odoo and asks **OpenAI** (`OPENAI_REPORT_MODEL`,
default `gpt-4o-mini`) to write an English brief. If the LLM is unavailable (e.g. the
OpenAI account is out of quota), it returns a **data-driven fallback** built from the same
numbers — so the feature always works. Add OpenAI billing to get the AI-written version.

Command-line version (saves to `steersman-odoo/reports/`):
```bash
cd ../steersman-odoo && npm run report
```

---

## Data

- **Products, prices, ABV/IBU** come from the real assets (`steersman-site/.../drinks.ts`,
  `Current Menu.png`).
- **Transactions** (orders, batches, POS, purchases, invoices, CRM, tasks, chat) are
  generated deterministically for 1 May – 30 Jun 2026.

Regenerate / tweak:
```bash
npm run generate      # = node generate.mjs  -> data.js + demo-data.json
```

---

## Seeding the same data into real Odoo

From `../steersman-odoo` (see that project's README/docs):
```bash
npm run seed:demo        # products, partners, CRM, wholesale orders, purchases, MOs
npm run seed:accounting  # customer invoices + vendor bills (posted, part-paid)
npm run seed:pos         # real POS orders (opens a session, paid via cash)
npm run seed:teams       # Discuss channels + To-Do tasks (project.task)
npm run report           # AI operations report from live Odoo data
npm run clear:demo       # remove all seeded demo data
```

> 🔐 The Odoo API key and OpenAI key live only in `steersman-odoo/.env` (git-ignored).
> Both were shared in chat during setup — rotate them when convenient
> (Odoo → Account Security; platform.openai.com → API keys).
