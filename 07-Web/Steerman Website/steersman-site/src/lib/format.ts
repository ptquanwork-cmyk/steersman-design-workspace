import type { Locale } from "@/i18n/config";

const localeTag: Record<Locale, string> = { en: "en-GB", vi: "vi-VN" };

export function formatDate(iso: string, locale: Locale): string {
  return new Date(iso).toLocaleDateString(localeTag[locale], {
    day: "numeric",
    month: "long",
    year: "numeric",
  });
}

export function formatDateRange(startIso: string, endIso: string, locale: Locale): string {
  const start = new Date(startIso);
  const end = new Date(endIso);
  const sameDay = start.toDateString() === end.toDateString();
  const tag = localeTag[locale];
  if (sameDay) {
    return `${start.toLocaleDateString(tag, { day: "numeric", month: "long", year: "numeric" })}`;
  }
  const sameMonth = start.getMonth() === end.getMonth() && start.getFullYear() === end.getFullYear();
  if (sameMonth) {
    return `${start.toLocaleDateString(tag, { day: "numeric" })}–${end.toLocaleDateString(tag, {
      day: "numeric",
      month: "long",
      year: "numeric",
    })}`;
  }
  return `${start.toLocaleDateString(tag, { day: "numeric", month: "short" })} – ${end.toLocaleDateString(
    tag,
    { day: "numeric", month: "short", year: "numeric" },
  )}`;
}
