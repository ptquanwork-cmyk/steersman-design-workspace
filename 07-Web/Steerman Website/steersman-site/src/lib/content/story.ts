import type { Localized } from "@/i18n/config";

/**
 * Founding story (plan §23): a 2019 dorm-room project that grew into a Saigon
 * brewery. The "150+ venues" claim is intentionally NOT stated here — it stays
 * gated behind siteSettings.claims.venues150 until the owner re-confirms.
 */
export const story: { heading: Localized; paragraphs: Localized[] } = {
  heading: {
    en: "From a dorm room to the tanks on Pham Viet Chanh",
    vi: "Từ phòng ký túc xá đến những chiếc tank trên đường Phạm Viết Chánh",
  },
  paragraphs: [
    {
      en: "Steersman began in 2019 as a dorm-room project — a couple of friends, a few buckets, and a stubborn belief that Saigon deserved better fresh beer.",
      vi: "Steersman bắt đầu năm 2019 như một dự án trong phòng ký túc xá — vài người bạn, vài chiếc xô lên men, và một niềm tin bền bỉ rằng Sài Gòn xứng đáng có bia tươi ngon hơn.",
    },
    {
      en: "Batch after batch, the recipes got sharper. Flying Bees, brewed with real honey, earned a Chairman's Selection at the Asia Beer Championship in 2022. Dark Horse, our toffee-and-coffee brown ale, took Silver in both 2022 and 2023.",
      vi: "Mẻ này nối mẻ kia, công thức ngày càng sắc bén. Flying Bees, nấu với mật ong thật, giành Lựa chọn của Chủ tịch tại Asia Beer Championship 2022. Dark Horse, dòng brown ale vị toffee và cà phê, đoạt Huy chương Bạc cả hai năm 2022 và 2023.",
    },
    {
      en: "Today we brew four core craft beers and four hard sodas, plus a rotating set of taproom exclusives you can only get at the source. The wheel keeps turning — and we'd love you to take the helm with us.",
      vi: "Hôm nay chúng tôi nấu bốn dòng bia thủ công chủ lực và bốn loại hard soda, cùng những mẻ chỉ có tại taproom mà bạn chỉ tìm được tận nguồn. Bánh lái vẫn xoay — và chúng tôi rất mong bạn cùng cầm lái.",
    },
  ],
};

export const values: { title: Localized; body: Localized }[] = [
  {
    title: { en: "Brewed by hand", vi: "Nấu thủ công" },
    body: {
      en: "Small batches, real ingredients, no shortcuts.",
      vi: "Mẻ nhỏ, nguyên liệu thật, không đi đường tắt.",
    },
  },
  {
    title: { en: "Fresh at the source", vi: "Tươi tận nguồn" },
    body: {
      en: "The best place to drink Steersman is the taproom, poured straight from the tanks.",
      vi: "Nơi tuyệt nhất để uống Steersman là taproom, rót thẳng từ tank.",
    },
  },
  {
    title: { en: "Award-winning", vi: "Đạt giải thưởng" },
    body: {
      en: "Recognised at the Asia Beer Championship in 2022 and 2023.",
      vi: "Được vinh danh tại Asia Beer Championship 2022 và 2023.",
    },
  },
];
