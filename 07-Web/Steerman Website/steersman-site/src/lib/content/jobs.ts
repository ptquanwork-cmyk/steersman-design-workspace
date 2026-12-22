import type { Job } from "./types";

/**
 * Open roles. Careers applications go to careers@ via mailto (plan §59).
 * Seed roles are illustrative — edit in CMS.
 */
export const jobs: Job[] = [
  {
    slug: "taproom-bartender",
    title: { en: "Taproom Bartender", vi: "Nhân viên pha chế Taproom" },
    type: { en: "Part-time / Full-time", vi: "Bán thời gian / Toàn thời gian" },
    location: { en: "Pham Viet Chanh, HCMC", vi: "Phạm Viết Chánh, TP.HCM" },
    summary: {
      en: "Pour our beers and hard sodas, talk people through the lineup, and keep the taproom humming.",
      vi: "Rót bia và hard soda, giới thiệu dàn sản phẩm cho khách, và giữ taproom luôn rộn ràng.",
    },
    responsibilities: [
      { en: "Serve drinks and food with care and speed.", vi: "Phục vụ đồ uống và món ăn chu đáo, nhanh nhẹn." },
      { en: "Know the lineup well enough to make recommendations.", vi: "Hiểu rõ dàn sản phẩm để tư vấn cho khách." },
      { en: "Keep the bar clean, stocked and welcoming.", vi: "Giữ quầy bar sạch sẽ, đầy đủ và thân thiện." },
    ],
  },
];

export function getJob(slug: string): Job | undefined {
  return jobs.find((j) => j.slug === slug);
}
