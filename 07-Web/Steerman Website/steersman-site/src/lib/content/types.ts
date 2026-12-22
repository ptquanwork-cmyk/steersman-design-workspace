import type { Localized } from "@/i18n/config";

/**
 * These types mirror the planned Sanity schema (siteSettings, taproom, drink,
 * menuItem, promotion, event, partner, post, job). Content currently lives in
 * sibling data modules; swapping to Sanity = replacing the data source, not the
 * shape. All authored copy is { en, vi } with English fallback.
 */

export type DrinkCategory = "beer" | "soda" | "water";
export type Availability = "distributed" | "taproom";

/** Prices in thousands of VND for [200ml, 330ml, 900ml]; null where N/A. */
export type PriceTier = [number | null, number | null, number | null];

export interface Drink {
  slug: string;
  /** Proper-noun product name — kept identical across locales. */
  name: string;
  style: Localized;
  category: DrinkCategory;
  abv: number | null;
  ibu: number | null;
  prices: PriceTier;
  /** Packshot path under /public, or null for items without a real packshot. */
  image: string | null;
  /** Per-product accent (from the can/bottle art). */
  accent: string;
  /** Readable ink colour on top of the accent. */
  accentInk: string;
  available: Availability;
  /** Marketing one-liner. */
  tagline: Localized;
  tasting: {
    aroma: Localized;
    flavor: Localized;
    mouthfeel: Localized;
  };
  pairing?: Localized;
}

export interface MenuSize {
  key: "ml200" | "ml330" | "ml900";
  label: string;
}

export interface Award {
  id: string;
  title: string;
  organisation: string;
  year: number;
  result: Localized;
  sourceUrl?: string;
}

export interface Partner {
  id: string;
  name: string;
  city: string;
  area: Localized;
  type: Localized;
  spotlight?: Localized;
  featured?: boolean;
}

export interface Promotion {
  id: string;
  title: Localized;
  body: Localized;
  startAt: string; // ISO date
  endAt: string; // ISO date
  recurrence?: "weekly" | "none";
  ctaHref?: string;
  ctaLabel?: Localized;
  sourceUrl?: string;
}

export interface EventItem {
  slug: string;
  title: Localized;
  summary: Localized;
  body: Localized;
  startAt: string; // ISO
  endAt: string; // ISO
  location: Localized;
  cover?: string;
  sourceUrl?: string;
}

export interface Post {
  slug: string;
  title: Localized;
  excerpt: Localized;
  body: Localized[]; // paragraphs
  cover?: string;
  author: string;
  publishedAt: string; // ISO
  tags?: string[];
}

export interface Job {
  slug: string;
  title: Localized;
  type: Localized; // Full-time / Part-time
  location: Localized;
  summary: Localized;
  responsibilities: Localized[];
}

export interface OpeningHours {
  /** 0 = Sunday … 6 = Saturday */
  day: number;
  label: Localized;
  open: string; // "16:00"
  close: string; // "23:00"
  closed?: boolean;
}
