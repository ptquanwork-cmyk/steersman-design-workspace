# Sanity schema reference

This folder documents the **production CMS model** for Steersman Brewery
(plan §45). The website currently reads from typed modules in
`src/lib/content/*` that have the same shape, so wiring Sanity later means
pointing the data layer at Sanity instead of rewriting pages.

## Models (plan §45)

`siteSettings`, `taproom`, `drink`, `menuItem`, `promotion`, `event`,
`partner`, `post`, `job`.

## Conventions

- **Bilingual fields** are objects `{ en, vi }`. Vietnamese is optional; the UI
  falls back to English via `pick()` (plan §48). The reference uses a reusable
  `localizedString` / `localizedText` object type.
- **Promotions & events** carry `startAt`, `endAt`, `recurrence`, `sourceUrl`
  and derive their live/archived state from dates (plan §49) — no manual toggle.
- **Drinks** mirror `src/lib/content/types.ts#Drink`: `abv`, `ibu`, the
  `[200ml, 330ml, 900ml]` price tier, packshot image, per-product accent colour,
  and `available: "distributed" | "taproom"`.
- Instagram content is **staff-approved and uploaded** to the CMS — never
  hotlinked or auto-synced (plan §50).

See `schema-reference.ts` for the concrete `defineType` definitions. They are
intentionally not wired into a running Studio here (Studio at `/studio` +
project credentials are a launch prerequisite, plan §72).

## Revalidation (plan §61)

On publish, a Sanity webhook should `POST` to a Next.js route that calls
`revalidatePath()` / `revalidateTag()` for the affected documents, guarded by
`SANITY_REVALIDATE_SECRET`.
