import type { Partner } from "./types";

/**
 * Owner-approved partner wall, seeded from Midway Saigon and Roadhouse Da Nang
 * (plan §25). No map in v1; 2–3 spotlights. Replace/extend from CMS as venues
 * confirm. Use real venue logos before production.
 */
export const partners: Partner[] = [
  {
    id: "midway-saigon",
    name: "Midway Saigon",
    city: "Ho Chi Minh City",
    area: { en: "District 1, Saigon", vi: "Quận 1, Sài Gòn" },
    type: { en: "Bar", vi: "Quán bar" },
    featured: true,
    spotlight: {
      en: "A long-time home for Steersman on tap in the heart of Saigon.",
      vi: "Nơi quen thuộc rót Steersman tươi giữa lòng Sài Gòn.",
    },
  },
  {
    id: "roadhouse-da-nang",
    name: "Roadhouse Da Nang",
    city: "Da Nang",
    area: { en: "Da Nang beachfront", vi: "Ven biển Đà Nẵng" },
    type: { en: "Bar & Grill", vi: "Quán bar & nướng" },
    featured: true,
    spotlight: {
      en: "Cold Steersman by the coast — find the cans and a few on tap.",
      vi: "Steersman mát lạnh bên bờ biển — có lon và vài dòng bia tươi.",
    },
  },
];
