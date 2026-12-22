import type { EventItem } from "./types";

/**
 * Events auto-archive after `endAt` (plan §22). BBQ & Brews Fest 04–05 Jul 2026
 * is seeded; it moves to "past" automatically once it ends.
 */
export const events: EventItem[] = [
  {
    slug: "bbq-brews-fest-2026",
    title: { en: "BBQ & Brews Fest", vi: "Lễ hội BBQ & Brews" },
    summary: {
      en: "Two days of low-and-slow BBQ, fresh Steersman pours and live music at the taproom.",
      vi: "Hai ngày BBQ nướng chậm, bia Steersman tươi và nhạc sống tại taproom.",
    },
    body: {
      en: "Roll up to the taproom for our biggest weekend of the year. Smokers fired up all day, the full beer and hard-soda lineup on tap (including taproom exclusives), and live music both nights. Free entry — come hungry.",
      vi: "Ghé taproom cho cuối tuần lớn nhất năm. Lò khói đỏ lửa cả ngày, đầy đủ dàn bia và hard soda (bao gồm các dòng chỉ có tại taproom), nhạc sống cả hai đêm. Vào cửa miễn phí — nhớ đến khi đói bụng.",
    },
    startAt: "2026-07-04T16:00:00+07:00",
    endAt: "2026-07-05T23:00:00+07:00",
    location: { en: "Steersman Taproom, 84 Pham Viet Chanh", vi: "Steersman Taproom, 84 Phạm Viết Chánh" },
  },
];

const ms = (iso: string) => new Date(iso).getTime();

export function upcomingEvents(now = new Date()): EventItem[] {
  const t = now.getTime();
  return events
    .filter((e) => ms(e.endAt) >= t)
    .sort((a, b) => ms(a.startAt) - ms(b.startAt));
}

export function pastEvents(now = new Date()): EventItem[] {
  const t = now.getTime();
  return events
    .filter((e) => ms(e.endAt) < t)
    .sort((a, b) => ms(b.startAt) - ms(a.startAt));
}

export function getEvent(slug: string): EventItem | undefined {
  return events.find((e) => e.slug === slug);
}
