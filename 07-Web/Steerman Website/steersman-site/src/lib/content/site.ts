import type { Localized } from "@/i18n/config";
import type { OpeningHours } from "./types";

/** siteSettings — global brand + contact data (mirrors Sanity `siteSettings`). */
export const siteSettings = {
  name: "Steersman Brewery",
  legalName: "Steersman Brewery",
  foundedYear: 2019,
  domain: "steersmanbrewery.com",
  logo: "/logo-steersman.png",
  contact: {
    phone: "076-760-1869",
    phoneE164: "+84767601869",
    infoEmail: "info@steersman-brewery.com",
    salesEmail: "sales@steersman-brewery.com",
    careersEmail: "careers@steersman-brewery.com",
    instagram: "steersmanbrewery",
    instagramUrl: "https://www.instagram.com/steersmanbrewery/",
  },
  address: {
    line1: "84 Pham Viet Chanh",
    ward: "Thanh My Tay",
    city: "Ho Chi Minh City",
    country: "Vietnam",
    full: "84 Pham Viet Chanh, Thanh My Tay, Ho Chi Minh City",
    mapsUrl:
      "https://www.google.com/maps/search/?api=1&query=Steersman+Brewery+84+Pham+Viet+Chanh+Ho+Chi+Minh+City",
    embedQuery: "Steersman Brewery 84 Pham Viet Chanh Ho Chi Minh City",
    lat: 10.7916,
    lng: 106.6996,
  },
  /**
   * Owner-gated claims. "150+ venues" stays OFF until re-confirmed (plan §23).
   * Flip to true once verified.
   */
  claims: {
    venues150: false,
  },
} as const;

/** taproom — opening hours + visit info (mirrors Sanity `taproom`). */
export const openingHours: OpeningHours[] = [
  { day: 1, label: { en: "Monday", vi: "Thứ Hai" }, open: "16:00", close: "23:00" },
  { day: 2, label: { en: "Tuesday", vi: "Thứ Ba" }, open: "16:00", close: "23:00" },
  { day: 3, label: { en: "Wednesday", vi: "Thứ Tư" }, open: "16:00", close: "23:00" },
  { day: 4, label: { en: "Thursday", vi: "Thứ Năm" }, open: "16:00", close: "23:00" },
  { day: 5, label: { en: "Friday", vi: "Thứ Sáu" }, open: "16:00", close: "00:00" },
  { day: 6, label: { en: "Saturday", vi: "Thứ Bảy" }, open: "12:00", close: "00:00" },
  { day: 0, label: { en: "Sunday", vi: "Chủ Nhật" }, open: "12:00", close: "22:00" },
];

export const taproom = {
  intro: {
    en: "Steersman started as a dorm-room project in 2019. Today the taproom on Pham Viet Chanh is where it all comes together — beer poured straight from the tanks, hard sodas over ice, and a crew that loves to talk brewing.",
    vi: "Steersman khởi đầu từ một dự án trong phòng ký túc xá năm 2019. Hôm nay, taproom trên đường Phạm Viết Chánh là nơi mọi thứ hội tụ — bia rót thẳng từ tank, hard soda với đá, và một đội ngũ mê chuyện nấu bia.",
  } as Localized,
  /** A short, honest list — no fabricated taproom photography (plan §40). */
  highlights: [
    { en: "Fresh-from-the-tank pours", vi: "Bia tươi rót thẳng từ tank" },
    { en: "Full craft beer & hard soda lineup", vi: "Đầy đủ dàn bia thủ công & hard soda" },
    { en: "Taproom-exclusive brews", vi: "Các mẻ bia chỉ có tại taproom" },
    { en: "Cash & QR bank transfer", vi: "Tiền mặt & chuyển khoản QR" },
  ] as Localized[],
};

/** "Open now" helper based on Asia/Ho_Chi_Minh local time. */
export function getOpenStatus(now = new Date()): {
  open: boolean;
  today?: OpeningHours;
} {
  // Convert to ICT (UTC+7) regardless of server timezone.
  const ict = new Date(now.getTime() + (7 * 60 + now.getTimezoneOffset()) * 60_000);
  const day = ict.getDay();
  const today = openingHours.find((h) => h.day === day);
  if (!today || today.closed) return { open: false, today };
  const minutes = ict.getHours() * 60 + ict.getMinutes();
  const [oh, om] = today.open.split(":").map(Number);
  let [ch, cm] = today.close.split(":").map(Number);
  const openMin = oh * 60 + om;
  let closeMin = ch * 60 + cm;
  if (closeMin <= openMin) closeMin += 24 * 60; // past-midnight close
  const open = minutes >= openMin && minutes < closeMin;
  return { open, today };
}
