import type { Drink } from "./types";
import type { Locale } from "@/i18n/config";

/**
 * Canonical drink catalogue.
 *
 * Source of truth for ABV / IBU / price / size = `Current Menu.png` (plan §21).
 * Note: the Mango packshot reads 4.9% — that is a known legacy asset; the
 * website uses 5.0% per the current menu and must be reshot before production.
 * Tasting copy = the kitchen's product descriptions.
 */
export const drinks: Drink[] = [
  // ---------------------------- CRAFT BEER --------------------------------
  {
    slug: "flying-bees",
    name: "Flying Bees",
    style: { en: "Honey Ale", vi: "Honey Ale" },
    category: "beer",
    abv: 4.9,
    ibu: 13,
    prices: [55, 85, 220],
    image: "/products/craft-beer/flying-bees.png",
    accent: "#F7C600",
    accentInk: "#161310",
    available: "distributed",
    tagline: {
      en: "Brewed with premium honey.",
      vi: "Nấu cùng mật ong thượng hạng.",
    },
    tasting: {
      aroma: { en: "Honey and slightly fruity.", vi: "Mật ong và thoảng vị trái cây." },
      flavor: {
        en: "Gentle malt sweetness up front, then a delicious honey finish.",
        vi: "Vị ngọt malt nhẹ nhàng mở đầu, rồi kết bằng hậu vị mật ong thơm ngon.",
      },
      mouthfeel: {
        en: "Low bitterness and high drinkability. Light body and medium carbonation.",
        vi: "Đắng nhẹ, rất dễ uống. Thân bia nhẹ và ga vừa.",
      },
    },
    pairing: { en: "Grilled chicken, fresh cheese.", vi: "Gà nướng, phô mai tươi." },
  },
  {
    slug: "dark-horse",
    name: "Dark Horse",
    style: { en: "Brown Ale", vi: "Brown Ale" },
    category: "beer",
    abv: 5.5,
    ibu: 25,
    prices: [55, 85, 220],
    image: "/products/craft-beer/dark-horse.png",
    accent: "#EE7A30",
    accentInk: "#1a1009",
    available: "distributed",
    tagline: {
      en: "Toffee, coffee and a dry finish.",
      vi: "Toffee, cà phê và hậu vị khô.",
    },
    tasting: {
      aroma: { en: "Caramel malt with fruity hops.", vi: "Malt caramel cùng hương hoa bia trái cây." },
      flavor: {
        en: "Delicious toffee and coffee balanced with medium-body malt.",
        vi: "Toffee và cà phê thơm ngon, cân bằng cùng malt thân vừa.",
      },
      mouthfeel: {
        en: "Dry finish with medium-low bitterness. Medium body and medium carbonation.",
        vi: "Hậu vị khô, đắng vừa-thấp. Thân vừa và ga vừa.",
      },
    },
    pairing: { en: "BBQ, roast meats, dark chocolate.", vi: "Đồ nướng BBQ, thịt quay, sô-cô-la đen." },
  },
  {
    slug: "hoppy-monster",
    name: "Hoppy Monster",
    style: { en: "Session IPA", vi: "Session IPA" },
    category: "beer",
    abv: 6.0,
    ibu: 45,
    prices: [60, 95, 245],
    image: "/products/craft-beer/hoppy-monster.png",
    accent: "#57B947",
    accentInk: "#0e1a0b",
    available: "distributed",
    tagline: {
      en: "A monster of hops, easy to chase.",
      vi: "Một con quái vật hoa bia, vẫn dễ uống.",
    },
    tasting: {
      aroma: {
        en: "Intense hop aroma — citrus, grapefruit, floral, lime, tropical fruit.",
        vi: "Hương hoa bia mãnh liệt — cam chanh, bưởi, hoa, chanh, trái cây nhiệt đới.",
      },
      flavor: {
        en: "High hop flavour with medium bitterness and medium-low malt. Clean, dry finish.",
        vi: "Vị hoa bia đậm, đắng vừa và malt vừa-thấp. Kết sạch, khô.",
      },
      mouthfeel: {
        en: "Medium-light body with a very smooth texture and medium-high carbonation.",
        vi: "Thân vừa-nhẹ, kết cấu rất mượt và ga vừa-cao.",
      },
    },
    pairing: { en: "Spicy food, fried chicken, tacos.", vi: "Đồ cay, gà rán, tacos." },
  },
  {
    slug: "space-pirate",
    name: "Space Pirate",
    style: { en: "Galaxy Hopped Lager", vi: "Lager hoa bia Galaxy" },
    category: "beer",
    abv: 4.2,
    ibu: 20,
    prices: [60, 95, 245],
    image: "/products/craft-beer/space-pirate.png",
    accent: "#8E5CC4",
    accentInk: "#150d20",
    available: "distributed",
    tagline: {
      en: "A crisp lager under galaxy-hop sails.",
      vi: "Lager thanh mát dưới cánh buồm hoa bia Galaxy.",
    },
    tasting: {
      aroma: {
        en: "Prominent Galaxy hop with a tropical profile and peach notes.",
        vi: "Hoa bia Galaxy nổi bật, hương nhiệt đới và nốt đào.",
      },
      flavor: {
        en: "Low malt with fruity character and medium hop bitterness.",
        vi: "Malt nhẹ, vị trái cây và đắng hoa bia vừa.",
      },
      mouthfeel: {
        en: "Smooth, light-bodied lager with medium-high carbonation.",
        vi: "Lager mượt, thân nhẹ, ga vừa-cao.",
      },
    },
    pairing: { en: "Seafood, salads, summer rolls.", vi: "Hải sản, salad, gỏi cuốn." },
  },
  {
    slug: "easy-voyage",
    name: "Easy Voyage",
    style: { en: "Pilsner", vi: "Pilsner" },
    category: "beer",
    abv: 5.0,
    ibu: 16,
    prices: [40, 50, 130],
    image: null,
    accent: "#E9CE6B",
    accentInk: "#1a1606",
    available: "taproom",
    tagline: {
      en: "Our crisp, clean house pilsner — taproom only.",
      vi: "Pilsner nhà thanh sạch — chỉ có tại taproom.",
    },
    tasting: {
      aroma: { en: "Soft bready malt with gentle noble hop.", vi: "Malt bánh mì nhẹ cùng hoa bia noble dịu." },
      flavor: {
        en: "Clean and crisp with a balanced, lightly bitter finish.",
        vi: "Sạch và thanh, hậu vị cân bằng, đắng nhẹ.",
      },
      mouthfeel: { en: "Light, refreshing and highly sessionable.", vi: "Nhẹ, sảng khoái và rất dễ uống nhiều ly." },
    },
    pairing: { en: "Pretty much anything on the menu.", vi: "Gần như hợp với mọi món trên thực đơn." },
  },

  // ---------------------------- HARD SODA ---------------------------------
  {
    slug: "mango",
    name: "Mango",
    style: { en: "Hard Soda", vi: "Hard Soda" },
    category: "soda",
    abv: 5.0,
    ibu: null,
    prices: [50, 75, 195],
    image: "/products/hard-sodas/mango.png",
    accent: "#D8392F",
    accentInk: "#fdecea",
    available: "distributed",
    tagline: { en: "Fresh ripe mango with a lime kick.", vi: "Xoài chín mọng cùng chút chanh." },
    tasting: {
      aroma: { en: "Fresh mango with a hint of sour.", vi: "Xoài tươi với chút chua nhẹ." },
      flavor: {
        en: "Fresh ripe mango with a slight lime sourness.",
        vi: "Xoài chín mọng với chút chua của chanh.",
      },
      mouthfeel: {
        en: "Juicy and fizzy with a medium-sweet aftertaste.",
        vi: "Mọng nước, sủi ga và hậu ngọt vừa.",
      },
    },
    pairing: { en: "Spicy snacks, the pool, sunshine.", vi: "Đồ ăn cay, hồ bơi, nắng đẹp." },
  },
  {
    slug: "pink-guava",
    name: "Pink Guava",
    style: { en: "Hard Soda", vi: "Hard Soda" },
    category: "soda",
    abv: 5.0,
    ibu: null,
    prices: [50, 75, 195],
    image: "/products/hard-sodas/pink-guava.png",
    accent: "#E8557E",
    accentInk: "#2a0a16",
    available: "distributed",
    tagline: { en: "Pink guava with a bubble-gum lift.", vi: "Ổi hồng cùng nốt kẹo cao su." },
    tasting: {
      aroma: { en: "Fresh pink guava with bubble-gum sweetness.", vi: "Ổi hồng tươi với vị ngọt kẹo cao su." },
      flavor: { en: "Gentle sweetness of pink guava.", vi: "Vị ngọt dịu của ổi hồng." },
      mouthfeel: { en: "Slightly bodied and well carbonated.", vi: "Thân nhẹ và ga đầy." },
    },
    pairing: { en: "Fruit plates, light bites.", vi: "Đĩa trái cây, món ăn nhẹ." },
  },
  {
    slug: "tropical-punch",
    name: "Tropical Punch",
    style: { en: "Hard Soda", vi: "Hard Soda" },
    category: "soda",
    abv: 6.9,
    ibu: null,
    prices: [55, 85, 220],
    image: "/products/hard-sodas/tropical-punch.png",
    accent: "#2E9BD6",
    accentInk: "#04121c",
    available: "distributed",
    tagline: { en: "Lychee and tropical fruit, dialled up.", vi: "Vải và trái cây nhiệt đới, đậm đà hơn." },
    tasting: {
      aroma: {
        en: "Fresh lychee with a hint of tropical-fruit sweetness.",
        vi: "Vải tươi với chút ngọt trái cây nhiệt đới.",
      },
      flavor: {
        en: "Gentle sweetness of lychee with subtle tartness.",
        vi: "Vị ngọt dịu của vải cùng chút chua nhẹ.",
      },
      mouthfeel: { en: "Refreshing and light-bodied.", vi: "Sảng khoái và thân nhẹ." },
    },
    pairing: { en: "Late nights, big tables, good company.", vi: "Đêm muộn, bàn đông, bạn hiền." },
  },
  {
    slug: "peach",
    name: "Peach",
    style: { en: "Hard Soda", vi: "Hard Soda" },
    category: "soda",
    abv: 5.5,
    ibu: null,
    prices: [50, 75, 195],
    image: "/products/hard-sodas/peach.png",
    accent: "#F2934F",
    accentInk: "#1f0f04",
    available: "distributed",
    tagline: { en: "Sun-ripe peach, soft and easy.", vi: "Đào chín nắng, dịu và dễ uống." },
    tasting: {
      aroma: { en: "A blended scent of peach with citrus.", vi: "Hương pha trộn của đào và cam chanh." },
      flavor: { en: "Gentle sweetness of peach.", vi: "Vị ngọt dịu của đào." },
      mouthfeel: { en: "Slightly bodied and well carbonated.", vi: "Thân nhẹ và ga đầy." },
    },
    pairing: { en: "Brunch, desserts, lazy afternoons.", vi: "Bữa brunch, tráng miệng, chiều thảnh thơi." },
  },
  {
    slug: "yuzu-lemon",
    name: "Yuzu Lemon",
    style: { en: "Hard Soda", vi: "Hard Soda" },
    category: "soda",
    abv: 7.9,
    ibu: null,
    prices: [55, 85, 220],
    image: null,
    accent: "#E4D24A",
    accentInk: "#1b1903",
    available: "taproom",
    tagline: {
      en: "Bright yuzu and lemon — taproom only.",
      vi: "Yuzu và chanh tươi sáng — chỉ có tại taproom.",
    },
    tasting: {
      aroma: { en: "Zesty yuzu and fresh lemon.", vi: "Yuzu the và chanh tươi." },
      flavor: { en: "Bright, citrus-forward with a clean tart edge.", vi: "Tươi sáng, đậm cam chanh với chút chua sạch." },
      mouthfeel: { en: "Crisp, fizzy and refreshing.", vi: "Thanh, sủi ga và sảng khoái." },
    },
    pairing: { en: "Hot days and oysters.", vi: "Ngày nóng và hàu tươi." },
  },

  // --------------------------- NON-ALCOHOLIC ------------------------------
  {
    slug: "hop-water",
    name: "Hop Water",
    style: { en: "Seltzer · Non-Alcoholic", vi: "Seltzer · Không cồn" },
    category: "water",
    abv: 0,
    ibu: null,
    prices: [null, 30, null],
    image: null,
    accent: "#7FB7A6",
    accentInk: "#06140f",
    available: "taproom",
    tagline: {
      en: "Dry-hopped sparkling water. Zero alcohol, all aroma.",
      vi: "Nước có ga ướp hoa bia. Không cồn, trọn hương.",
    },
    tasting: {
      aroma: { en: "Aromatic hops over clean sparkling water.", vi: "Hoa bia thơm trên nền nước có ga sạch." },
      flavor: { en: "Crisp, dry and refreshing with no sweetness.", vi: "Thanh, khô và sảng khoái, không ngọt." },
      mouthfeel: { en: "Light, lively carbonation.", vi: "Nhẹ, ga lanh tanh tách." },
    },
    pairing: { en: "The designated driver's best friend.", vi: "Người bạn của tài xế." },
  },
];

export function getDrink(slug: string): Drink | undefined {
  return drinks.find((d) => d.slug === slug);
}

export function drinksByCategory(category: Drink["category"]): Drink[] {
  return drinks.filter((d) => d.category === category);
}

/** The 8 distributed/photographed products that fly in the hero fleet. */
export const fleetDrinks: Drink[] = drinks.filter(
  (d) => d.image !== null && d.available === "distributed",
);

export function formatPrice(thousand: number | null): string | null {
  if (thousand === null) return null;
  return `${thousand}k`;
}

export function abvLabel(drink: Drink, locale: Locale): string {
  if (drink.abv === null) return "";
  // Vietnamese decimal convention uses a comma.
  const n = locale === "vi" ? drink.abv.toFixed(1).replace(".", ",") : drink.abv.toFixed(1);
  return `${n}%`;
}
