export const locales = ["en", "vi"] as const;
export type Locale = (typeof locales)[number];

export const defaultLocale: Locale = "en";

export const localeNames: Record<Locale, string> = {
  en: "English",
  vi: "Tiếng Việt",
};

export const localeLabels: Record<Locale, string> = {
  en: "EN",
  vi: "VI",
};

export function isLocale(value: string): value is Locale {
  return (locales as readonly string[]).includes(value);
}

/**
 * Bilingual content helper. Content authored as { en, vi }; falls back to
 * English whenever the Vietnamese value is missing or empty (plan §CMS).
 */
export type Localized<T = string> = { en: T; vi?: T };

export function pick<T>(value: Localized<T> | undefined, locale: Locale): T | undefined {
  if (!value) return undefined;
  if (locale === "vi") {
    const vi = value.vi;
    if (vi !== undefined && vi !== null && String(vi).trim() !== "") return vi;
    return value.en;
  }
  return value.en;
}
