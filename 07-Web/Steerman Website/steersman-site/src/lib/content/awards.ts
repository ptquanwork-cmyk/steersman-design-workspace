import type { Award } from "./types";

/**
 * Verified awards only (plan §24). Sources:
 *  - Asia Beer Championship 2022 results brochure
 *  - Asia Beer Championship 2023 results brochure
 */
export const awards: Award[] = [
  {
    id: "dark-horse-silver-2023",
    title: "Dark Horse Brown Ale",
    organisation: "Asia Beer Championship",
    year: 2023,
    result: { en: "Silver Medal", vi: "Huy chương Bạc" },
    sourceUrl: "https://0501.nccdn.net/4_2/000/000/008/486/abc-2023-results-brochure.pdf",
  },
  {
    id: "dark-horse-silver-2022",
    title: "Dark Horse Brown Ale",
    organisation: "Asia Beer Championship",
    year: 2022,
    result: { en: "Silver Medal", vi: "Huy chương Bạc" },
    sourceUrl:
      "https://0501.nccdn.net/4_2/000/000/064/d40/asia-beer-championship-2022-results-brochure.pdf",
  },
  {
    id: "flying-bees-chairman-2022",
    title: "Flying Bees Honey Ale",
    organisation: "Asia Beer Championship",
    year: 2022,
    result: { en: "Chairman's Selection", vi: "Lựa chọn của Chủ tịch" },
    sourceUrl:
      "https://0501.nccdn.net/4_2/000/000/064/d40/asia-beer-championship-2022-results-brochure.pdf",
  },
];
