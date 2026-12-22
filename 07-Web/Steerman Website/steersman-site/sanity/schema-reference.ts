/**
 * Sanity schema REFERENCE for Steersman Brewery (plan §45).
 *
 * This is the production CMS model written as Sanity v3 `defineType` objects.
 * It is documentation / a drop-in starting point for the Studio — it is NOT
 * imported by the website (the site reads from src/lib/content/* which mirrors
 * this shape). To use: create a Sanity project, add `sanity` deps, and register
 * `schemaTypes` below.
 *
 * Bilingual fields use the `localizedString` / `localizedText` objects so every
 * piece of copy is { en, vi } with English fallback handled in the front-end.
 */
import { defineType, defineField, defineArrayMember } from "sanity";

/* --------------------------------------------------------- shared objects -- */
const localizedString = defineType({
  name: "localizedString",
  title: "Localized string",
  type: "object",
  fields: [
    defineField({ name: "en", title: "English", type: "string", validation: (r) => r.required() }),
    defineField({ name: "vi", title: "Tiếng Việt", type: "string" }),
  ],
});

const localizedText = defineType({
  name: "localizedText",
  title: "Localized text",
  type: "object",
  fields: [
    defineField({ name: "en", title: "English", type: "text", validation: (r) => r.required() }),
    defineField({ name: "vi", title: "Tiếng Việt", type: "text" }),
  ],
});

/* ------------------------------------------------------------ siteSettings -- */
const siteSettings = defineType({
  name: "siteSettings",
  title: "Site settings",
  type: "document",
  fields: [
    defineField({ name: "name", type: "string" }),
    defineField({ name: "foundedYear", type: "number" }),
    defineField({ name: "logo", type: "image" }),
    defineField({ name: "phone", type: "string" }),
    defineField({ name: "infoEmail", type: "string" }),
    defineField({ name: "salesEmail", type: "string" }),
    defineField({ name: "careersEmail", type: "string" }),
    defineField({ name: "instagramUrl", type: "url" }),
    defineField({ name: "addressLine1", type: "string" }),
    defineField({ name: "ward", type: "string" }),
    defineField({ name: "city", type: "string" }),
    defineField({ name: "mapsUrl", type: "url" }),
    // Owner-gated claim — keep false until re-confirmed (plan §23).
    defineField({ name: "claimVenues150", title: "Show '150+ venues' claim", type: "boolean", initialValue: false }),
  ],
});

/* ------------------------------------------------------------------ taproom -- */
const taproom = defineType({
  name: "taproom",
  title: "Taproom",
  type: "document",
  fields: [
    defineField({ name: "intro", type: "localizedText" }),
    defineField({
      name: "openingHours",
      type: "array",
      of: [
        defineArrayMember({
          type: "object",
          fields: [
            defineField({ name: "day", type: "number", description: "0=Sun … 6=Sat" }),
            defineField({ name: "open", type: "string" }),
            defineField({ name: "close", type: "string" }),
            defineField({ name: "closed", type: "boolean" }),
          ],
        }),
      ],
    }),
    defineField({ name: "highlights", type: "array", of: [defineArrayMember({ type: "localizedString" })] }),
  ],
});

/* -------------------------------------------------------------------- drink -- */
const drink = defineType({
  name: "drink",
  title: "Drink",
  type: "document",
  fields: [
    defineField({ name: "name", type: "string", validation: (r) => r.required() }),
    defineField({ name: "slug", type: "slug", options: { source: "name" } }),
    defineField({ name: "style", type: "localizedString" }),
    defineField({
      name: "category",
      type: "string",
      options: { list: ["beer", "soda", "water"] },
    }),
    defineField({ name: "abv", type: "number" }),
    defineField({ name: "ibu", type: "number" }),
    // Source of truth for these = Current Menu.png (plan §21).
    defineField({ name: "price200", title: "Price 200ml (000 VND)", type: "number" }),
    defineField({ name: "price330", title: "Price 330ml (000 VND)", type: "number" }),
    defineField({ name: "price900", title: "Price 900ml (000 VND)", type: "number" }),
    defineField({ name: "packshot", type: "image" }),
    defineField({ name: "accent", title: "Accent colour (hex)", type: "string" }),
    defineField({ name: "accentInk", title: "Accent ink colour (hex)", type: "string" }),
    defineField({
      name: "available",
      type: "string",
      options: { list: ["distributed", "taproom"] },
    }),
    defineField({ name: "tagline", type: "localizedString" }),
    defineField({ name: "aroma", type: "localizedString" }),
    defineField({ name: "flavor", type: "localizedString" }),
    defineField({ name: "mouthfeel", type: "localizedString" }),
    defineField({ name: "pairing", type: "localizedString" }),
  ],
});

/* ---------------------------------------------------------------- menuItem -- */
const menuItem = defineType({
  name: "menuItem",
  title: "Menu item",
  type: "document",
  fields: [
    defineField({ name: "drink", type: "reference", to: [{ type: "drink" }] }),
    defineField({ name: "section", type: "string", options: { list: ["beer", "soda", "non-alcoholic"] } }),
    defineField({ name: "order", type: "number" }),
    defineField({ name: "image", title: "Dish/food image", type: "image" }),
  ],
});

/* --------------------------------------------------------------- promotion -- */
const promotion = defineType({
  name: "promotion",
  title: "Promotion",
  type: "document",
  fields: [
    defineField({ name: "title", type: "localizedString" }),
    defineField({ name: "body", type: "localizedText" }),
    defineField({ name: "startAt", type: "datetime" }),
    defineField({ name: "endAt", type: "datetime" }),
    defineField({ name: "recurrence", type: "string", options: { list: ["none", "weekly"] } }),
    defineField({ name: "sourceUrl", type: "url" }),
    defineField({ name: "ctaHref", type: "string" }),
    defineField({ name: "ctaLabel", type: "localizedString" }),
  ],
});

/* ------------------------------------------------------------------- event -- */
const event = defineType({
  name: "event",
  title: "Event",
  type: "document",
  fields: [
    defineField({ name: "title", type: "localizedString" }),
    defineField({ name: "slug", type: "slug", options: { source: "title.en" } }),
    defineField({ name: "summary", type: "localizedText" }),
    defineField({ name: "body", type: "localizedText" }),
    defineField({ name: "startAt", type: "datetime" }),
    defineField({ name: "endAt", type: "datetime" }),
    defineField({ name: "location", type: "localizedString" }),
    defineField({ name: "cover", type: "image" }),
    defineField({ name: "sourceUrl", type: "url" }),
  ],
});

/* ----------------------------------------------------------------- partner -- */
const partner = defineType({
  name: "partner",
  title: "Partner",
  type: "document",
  fields: [
    defineField({ name: "name", type: "string" }),
    defineField({ name: "city", type: "string" }),
    defineField({ name: "area", type: "localizedString" }),
    defineField({ name: "type", type: "localizedString" }),
    defineField({ name: "logo", type: "image" }),
    defineField({ name: "spotlight", type: "localizedText" }),
    defineField({ name: "featured", type: "boolean" }),
  ],
});

/* -------------------------------------------------------------------- post -- */
const post = defineType({
  name: "post",
  title: "Journal post",
  type: "document",
  fields: [
    defineField({ name: "title", type: "localizedString" }),
    defineField({ name: "slug", type: "slug", options: { source: "title.en" } }),
    defineField({ name: "excerpt", type: "localizedText" }),
    defineField({ name: "cover", type: "image" }),
    defineField({ name: "author", type: "string" }),
    defineField({ name: "publishedAt", type: "datetime" }),
    defineField({ name: "tags", type: "array", of: [defineArrayMember({ type: "string" })] }),
    // Body as an array of localized blocks/paragraphs.
    defineField({ name: "body", type: "array", of: [defineArrayMember({ type: "localizedText" })] }),
  ],
});

/* --------------------------------------------------------------------- job -- */
const job = defineType({
  name: "job",
  title: "Job posting",
  type: "document",
  fields: [
    defineField({ name: "title", type: "localizedString" }),
    defineField({ name: "slug", type: "slug", options: { source: "title.en" } }),
    defineField({ name: "type", type: "localizedString" }),
    defineField({ name: "location", type: "localizedString" }),
    defineField({ name: "summary", type: "localizedText" }),
    defineField({ name: "responsibilities", type: "array", of: [defineArrayMember({ type: "localizedString" })] }),
  ],
});

export const schemaTypes = [
  localizedString,
  localizedText,
  siteSettings,
  taproom,
  drink,
  menuItem,
  promotion,
  event,
  partner,
  post,
  job,
];
