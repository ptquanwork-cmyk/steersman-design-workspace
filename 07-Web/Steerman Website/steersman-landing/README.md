# Steersman Brewery — Landing Page

A self-contained, on-brand **marketing landing page** for Steersman Brewery — same
build style as the ops dashboard (single HTML file, no build step), using the real brand
assets and product data.

## Open it
- **Double-click `index.html`** (opens in any browser), or
- Serve it: `npx serve .`  /  `python -m http.server 8090`

## What's inside
- **Age gate** (18+), remembered via `localStorage`.
- **Hero** with floating product packshots + primary CTAs (Visit Taproom / Wholesale).
- **The Lineup** — all 11 drinks (4 craft beers, 4 hard sodas, taproom exclusives, hop
  water) with real ABV / IBU / prices, filterable by category. Data lives in the `DRINKS`
  array in `index.html`.
- **Taproom** — opening hours (today highlighted, ICT), address, phone, payment.
- **Events** — BBQ & Brews Fest (Jul 4–5) + Thirsty Thursday.
- **Story & Awards** — founded 2019; Dark Horse Silver 2022/2023, Flying Bees Chairman's
  Selection 2022.
- **Wholesale** CTA + footer.

Nautical-poster art direction: black / cream / Steersman yellow, **Bronco** display font,
per-product accent colours.

## Assets
`assets/` holds the logo, Bronco font and 8 product packshots, copied from
`steersman-site/public`. Products without a packshot (Easy Voyage, Yuzu Lemon, Hop Water)
render as branded colour tiles.

## Notes
- **Data source:** product names, styles, ABV, IBU and prices come from the same catalogue
  as the main site (`steersman-site/src/lib/content/drinks.ts` / `Current Menu.png`).
- This is a static marketing page. To make forms (wholesale / contact) actually submit,
  point them at the existing `steersman-site` `POST /api/leads` endpoint (already wired to
  Odoo CRM) — the "Become a stockist" button currently opens a `mailto:` as a simple default.
- Product PNGs are large (~1 MB each). For production, export responsive WebP/AVIF.
