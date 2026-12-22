# Steersman Brewery — Website

Bilingual (EN/VI), taproom-first marketing site for **Steersman Brewery**, built to
`plan.md`. Next.js (App Router) · TypeScript · direct Three.js · Nautical-Poster
art direction. English is the default; a per-page EN/VI switch is in the header.

> **Status:** fully functional locally. Content lives in typed data modules that
> mirror the planned Sanity schema (see `sanity/`). The lead API, analytics and
> spam protection all **degrade gracefully** with no credentials, and become
> production-ready once the `.env` values in the launch checklist are filled in.

---

## Quick start

```bash
npm install
npm run dev          # http://localhost:3000  → redirects to /en
```

Other scripts:

```bash
npm run build        # production build (prerenders every route in EN + VI)
npm start            # serve the production build
npm run typecheck    # tsc --noEmit
npm test             # vitest — locale fallback, promo expiry, availability, form validation
```

Copy `.env.example` → `.env.local` and fill in values to enable email/sheets/
Turnstile/analytics. Everything works without them for local development.

---

## What's built (mapped to `plan.md`)

| Plan area | Implementation |
|---|---|
| Bilingual EN/VI, EN default, header switch | `src/middleware.ts` (locale negotiation), `src/i18n/*`, `[locale]` routing |
| Homepage section order (§13) | `src/app/[locale]/page.tsx` — hero → promo/event → taproom+hours → menu preview → lineup → story/awards → partners → wholesale → journal/careers/club |
| All routes (§15) | taproom, menu, drinks, drinks/[slug], events, about, wholesale, beer-club, merch, careers, contact, blog, blog/[slug], privacy |
| Nautical Poster design (§7) | `src/app/globals.css` — black/cream/Steersman-yellow, print grain, per-product accents from the can/bottle art |
| Bronco + Geist (§8) | `src/app/fonts.ts` (Bronco = local `Bronco.ttf` for display; Geist for body) |
| Three.js hero, 2.5D fleet (§29–34) | `src/components/Hero3D.tsx` — static SSR poster shows instantly; canvas mounts **after age gate** on capable devices; pointer/scroll steer + particles; logo wheel anchors the centre; mobile / reduced-motion / low-memory fall back to the static fleet |
| Logo used as-is (§35) | `logo-steersman.png` never recoloured/redrawn |
| Menu from `Current Menu.png` (§19–21) | `src/lib/content/drinks.ts` is the data source; **ABV/IBU/price/size are taken from the menu image**; Mango uses 5.0% (legacy 4.9% packshot flagged) |
| Distribution lineup (§20) | 4 craft beers + 4 hard sodas distributed; Easy Voyage Pilsner & Yuzu Lemon = Taproom Exclusive; Hop Water = menu-only |
| Promotion & event auto-state (§22, §49) | `promotions.ts` / `events.ts` honour start/end windows; BBQ & Brews Fest (4–5 Jul 2026) auto-archives |
| Story + verified awards (§23–24) | `story.ts`, `awards.ts` (ABC 2022/23, with source PDFs). "150+ venues" claim is **gated off** in `siteSettings.claims` |
| Partner wall (§25) | `partners.ts` seeded with Midway Saigon + Roadhouse Da Nang, no map |
| `POST /api/leads` (§51–60) | `src/app/api/leads/route.ts` + `src/lib/leads.ts` — wholesale/contact/club, server validation, honeypot, Turnstile, parallel Resend + Google-Sheet delivery, submission ID, "succeeds if ≥1 channel" |
| Consent-gated analytics (§62) | `src/components/Analytics.tsx` — GA4 + Meta Pixel load only after consent; `trackEvent` for maps/call/IG/menu/partner/wholesale events |
| Age gate (§66) | `src/components/AgeGate.tsx` — stores confirmation cookie only, no DOB |
| Cookie consent / privacy / responsible drinking / 18+ (§62, §67) | `CookieConsent.tsx`, `/privacy` (cites Law 44/2019/QH14 & Decree 24/2020/NĐ-CP), footer responsible-drinking strip |
| Tests (§68) | `src/lib/__tests__/*` — locale fallback, promotion expiry, event archive, availability, form validation |
| SEO (§71) | canonical + `hreflang` (en/vi/x-default), `sitemap.ts`, `robots.ts`, Open Graph, JSON-LD for brewery/taproom, product, event, article, job |

---

## Architecture

```
src/
  middleware.ts            Locale negotiation + redirect
  i18n/                    locale config, pick() fallback helper, UI dictionaries
  lib/
    content/               Typed content = the CMS data source (mirrors Sanity)
    leads.ts               Validation + Turnstile + Resend/Sheets delivery
    seo.ts                 metadata + hreflang + JSON-LD helpers
    format.ts              locale-aware dates
    nav.ts                 primary/secondary navigation
  components/              AgeGate, Header, Footer, Hero3D, LeadForm, DrinkCard, …
  app/
    [locale]/              Root layout (html lang) + all pages
    api/leads/route.ts     Lead intake
    sitemap.ts, robots.ts
public/                    Assets: logo, packshots, fonts, menu image, brand decks
```

### Why local content modules instead of live Sanity?

`plan.md` lists Sanity/Vercel/Resend/Turnstile/GA4 credentials as **launch
prerequisites**, so they can't be wired up here. The content is therefore authored
as typed `{ en, vi }` modules with the *exact shape* of the planned Sanity
documents. Migrating = swapping the data source in `src/lib/content/*`, not
rewriting the UI. The reference schema is in [`sanity/`](./sanity).

---

## Production launch checklist (from plan §72)

Not yet wired (needs credentials / assets / sign-off):

- [ ] Sanity Studio at `/studio` + revalidation webhook
- [ ] Resend API key & verified sending domain; `sales@` / `info@` / `careers@` aliases
- [ ] Google service account + "Steersman Website Leads" sheet (3 tabs)
- [ ] Cloudflare Turnstile keys
- [ ] GA4 + Meta Pixel IDs
- [ ] **Re-shot Mango packshot at 5.0%** (current asset reads 4.9%)
- [ ] Owner-approved partner logos; confirm/enable the "150+ venues" claim
- [ ] Real food-menu data + reference food photography (no fabricated taproom/food imagery)
- [ ] Legal review (Law 44/2019/QH14, Decree 24/2020/NĐ-CP) + DNS for `steersmanbrewery.com`
- [ ] Browser QA at 375 / 768 / 1440px: age gate, language switch, nav, menu filters, Three.js + fallback, every form & CTA

## Assets used

All workspace assets are wired in (originals kept in the parent workspace):
`logo-steersman.png`, `Bronco.ttf`, `Current Menu.png`, the 8 product packshots
(`Products/**`), and the `brand-summary-*.png` deck. Per `plan.md`, no fake logos,
packshots, taproom spaces or un-referenced dishes are generated.
