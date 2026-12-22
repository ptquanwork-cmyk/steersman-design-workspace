import type { Metadata } from "next";
import { locales, type Locale } from "@/i18n/config";

export const SITE_URL = (
  process.env.NEXT_PUBLIC_SITE_URL ?? "https://steersmanbrewery.com"
).replace(/\/$/, "");

/** Build hreflang alternates for a given path (without locale prefix). */
export function alternates(path: string): Metadata["alternates"] {
  const clean = path === "/" ? "" : path;
  const languages: Record<string, string> = {};
  for (const l of locales) {
    languages[l] = `${SITE_URL}/${l}${clean}`;
  }
  languages["x-default"] = `${SITE_URL}/en${clean}`;
  return { languages };
}

interface PageMetaArgs {
  locale: Locale;
  path: string; // e.g. "/menu" (no locale prefix)
  title: string;
  description: string;
  image?: string;
}

export function pageMetadata({ locale, path, title, description, image }: PageMetaArgs): Metadata {
  const url = `${SITE_URL}/${locale}${path === "/" ? "" : path}`;
  const ogImage = image ?? "/logo-steersman.png";
  return {
    title,
    description,
    alternates: {
      canonical: url,
      ...alternates(path),
    },
    openGraph: {
      type: "website",
      url,
      title,
      description,
      siteName: "Steersman Brewery",
      locale: locale === "vi" ? "vi_VN" : "en_US",
      images: [{ url: ogImage }],
    },
    twitter: {
      card: "summary_large_image",
      title,
      description,
      images: [ogImage],
    },
  };
}

/** JSON-LD helpers (plan §71: structured data for taproom/product/event/article/job). */
export function jsonLd(data: Record<string, unknown>): string {
  return JSON.stringify(data);
}
