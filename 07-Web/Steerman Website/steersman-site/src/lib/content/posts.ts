import type { Post } from "./types";

/**
 * Journal posts. Launch copy is AI-authored and published directly; post-launch
 * posts are entered bilingually by staff (plan §48).
 */
export const posts: Post[] = [
  {
    slug: "why-we-brew-with-honey",
    title: { en: "Why we brew with real honey", vi: "Vì sao chúng tôi nấu bia với mật ong thật" },
    excerpt: {
      en: "Flying Bees isn't flavoured — it's brewed with premium honey. Here's what that does to the beer.",
      vi: "Flying Bees không phải bia hương liệu — nó được nấu với mật ong thượng hạng. Đây là điều mật ong làm với mẻ bia.",
    },
    body: [
      {
        en: "Honey is a tricky ingredient. Add it too early and the delicate aromatics boil off; add it too late and you risk an unbalanced sweetness. For Flying Bees we add premium honey at just the right point so the sugars ferment out, leaving a dry beer with a soft honey finish rather than a sticky one.",
        vi: "Mật ong là nguyên liệu khó chiều. Cho vào quá sớm thì hương thơm tinh tế bay hết; cho quá muộn thì dễ bị ngọt mất cân bằng. Với Flying Bees, chúng tôi cho mật ong thượng hạng vào đúng thời điểm để đường lên men hết, để lại một mẻ bia khô với hậu vị mật ong dịu nhẹ thay vì ngọt gắt.",
      },
      {
        en: "The result is a 4.9% honey ale that's low in bitterness and extremely drinkable — the beer that first put Steersman on the map, and a 2022 Chairman's Selection at the Asia Beer Championship.",
        vi: "Kết quả là một honey ale 4.9%, ít đắng và cực kỳ dễ uống — mẻ bia đầu tiên đưa Steersman lên bản đồ, và là Lựa chọn của Chủ tịch tại Asia Beer Championship 2022.",
      },
    ],
    author: "Steersman Brewing Team",
    publishedAt: "2026-05-12T09:00:00+07:00",
    tags: ["brewing", "flying-bees"],
  },
  {
    slug: "hard-soda-explained",
    title: { en: "Hard soda, explained", vi: "Hard soda là gì?" },
    excerpt: {
      en: "Not a beer, not a cocktail. Here's what makes our hard sodas different — and why they go down so easy.",
      vi: "Không phải bia, cũng không phải cocktail. Đây là điều khiến hard soda của chúng tôi khác biệt — và vì sao chúng dễ uống đến vậy.",
    },
    body: [
      {
        en: "A hard soda starts like a soda — bright fruit, clean carbonation — but it's fermented to a real ABV. Our range runs from a breezy 5% Mango up to a punchy 7.9% Yuzu Lemon (taproom only). No malt heaviness, no hop bitterness: just fruit, fizz and a clean buzz.",
        vi: "Hard soda khởi đầu như một loại soda — trái cây tươi sáng, ga sạch — nhưng được lên men tới nồng độ cồn thật. Dải sản phẩm của chúng tôi từ Mango 5% nhẹ nhàng đến Yuzu Lemon 7.9% đậm đà (chỉ có tại taproom). Không nặng malt, không đắng hoa bia: chỉ có trái cây, ga và cảm giác lâng lâng sạch.",
      },
      {
        en: "Serve them very cold, ideally over ice. They're the easiest thing on the menu for friends who say they 'don't really like beer'.",
        vi: "Hãy phục vụ thật lạnh, lý tưởng nhất là với đá. Đây là lựa chọn dễ uống nhất trên thực đơn cho những người bạn nói rằng họ 'không thích bia lắm'.",
      },
    ],
    author: "Steersman Brewing Team",
    publishedAt: "2026-06-02T09:00:00+07:00",
    tags: ["hard-soda"],
  },
];

const ms = (iso: string) => new Date(iso).getTime();

export function sortedPosts(): Post[] {
  return [...posts].sort((a, b) => ms(b.publishedAt) - ms(a.publishedAt));
}

export function getPost(slug: string): Post | undefined {
  return posts.find((p) => p.slug === slug);
}
