import type { Promotion } from "./types";

/**
 * Promotions carry start/end dates + recurrence and auto-show/hide (plan §22, §49).
 * Seed: a weekly taproom promo. Dates are illustrative — edit in CMS.
 */
export const promotions: Promotion[] = [
  {
    id: "thirsty-thursday",
    title: { en: "Thirsty Thursday", vi: "Thứ Năm Khát Bia" },
    body: {
      en: "Every Thursday: 20% off all 900ml growlers to take home. Fill up before the weekend.",
      vi: "Mỗi Thứ Năm: giảm 20% mọi growler 900ml mang về. Đổ đầy trước cuối tuần.",
    },
    startAt: "2026-01-01T00:00:00+07:00",
    endAt: "2026-12-31T23:59:59+07:00",
    recurrence: "weekly",
    ctaHref: "/taproom",
    ctaLabel: { en: "Plan your visit", vi: "Lên kế hoạch ghé thăm" },
  },
];

/** Returns the active promotion for `now`, respecting start/end windows. */
export function getActivePromotion(now = new Date()): Promotion | null {
  const t = now.getTime();
  const active = promotions.find((p) => {
    const start = new Date(p.startAt).getTime();
    const end = new Date(p.endAt).getTime();
    return t >= start && t <= end;
  });
  return active ?? null;
}
