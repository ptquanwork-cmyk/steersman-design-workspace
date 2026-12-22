import type { MetadataRoute } from "next";
import { locales } from "@/i18n/config";
import { SITE_URL } from "@/lib/seo";
import { drinks } from "@/lib/content/drinks";
import { posts } from "@/lib/content/posts";

const staticPaths = [
  "",
  "/taproom",
  "/menu",
  "/drinks",
  "/events",
  "/about",
  "/wholesale",
  "/beer-club",
  "/merch",
  "/careers",
  "/contact",
  "/blog",
  "/privacy",
];

export default function sitemap(): MetadataRoute.Sitemap {
  const entries: MetadataRoute.Sitemap = [];
  const now = new Date();

  const allPaths = [
    ...staticPaths,
    ...drinks.map((d) => `/drinks/${d.slug}`),
    ...posts.map((p) => `/blog/${p.slug}`),
  ];

  for (const path of allPaths) {
    entries.push({
      url: `${SITE_URL}/en${path}`,
      lastModified: now,
      changeFrequency: path === "" ? "weekly" : "monthly",
      priority: path === "" ? 1 : 0.7,
      alternates: {
        languages: Object.fromEntries(locales.map((l) => [l, `${SITE_URL}/${l}${path}`])),
      },
    });
  }

  return entries;
}
