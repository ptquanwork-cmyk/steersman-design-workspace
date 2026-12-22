const products = [
  {
    id: "flying-bees",
    category: "beer",
    categoryLabel: "Craft Beer",
    name: "Flying Bees Honey Ale",
    abv: "4.9%",
    ibu: "13",
    image: "assets/products/flying-bees.webp",
    icon: "assets/icons/flying-bees.webp",
    accent: "#f6df16",
    description: {
      en: {
        aroma: "Honey and slightly fruity.",
        appearance: "Light gold.",
        flavor: "Gentle malt sweetness up front, then a delicious honey finish.",
        mouthfeel: "Low bitterness and high drinkability with light body and medium carbonation."
      },
      vi: {
        aroma: "Mật ong và trái cây nhẹ.",
        appearance: "Vàng nhạt.",
        flavor: "Vị ngọt mạch nha nhẹ nhàng lúc ban đầu, mật ong đến ở hậu vị.",
        mouthfeel: "Vị đắng thấp, dễ uống, thân bia nhẹ và lượng gas vừa phải."
      }
    }
  },
  {
    id: "dark-horse",
    category: "beer",
    categoryLabel: "Craft Beer",
    name: "Dark Horse Brown Ale",
    abv: "5.5%",
    ibu: "25",
    image: "assets/products/dark-horse.webp",
    icon: "assets/icons/dark-horse.webp",
    accent: "#f38b2f",
    description: {
      en: {
        aroma: "Caramel malt with fruity hops.",
        appearance: "Dark brown.",
        flavor: "Toffee coffee character balanced with medium-body malt.",
        mouthfeel: "Dry finish with medium-low bitterness, medium body and medium carbonation."
      },
      vi: {
        aroma: "Kẹo bơ cứng, mùi cà phê từ mạch nha với mùi trái cây từ hoa bia.",
        appearance: "Nâu đậm.",
        flavor: "Cân bằng giữa hương cà phê caramel và mạch nha nhẹ nhàng.",
        mouthfeel: "Hậu vị khô với vị đắng vừa phải, độ đậm đà và lượng gas trung bình."
      }
    }
  },
  {
    id: "hoppy-monster",
    category: "beer",
    categoryLabel: "Craft Beer",
    name: "Hoppy Monster Session IPA",
    abv: "6%",
    ibu: "45",
    image: "assets/products/hoppy-monster.webp",
    icon: "assets/icons/hoppy-monster.webp",
    accent: "#5bc55d",
    description: {
      en: {
        aroma: "Intense citrusy, floral, and tropical hops.",
        appearance: "Light gold with a hint of haze.",
        flavor: "Strong hop flavor with medium bitterness and a clean, dry finish.",
        mouthfeel: "Medium-light body with extra smooth texture and medium-high carbonation."
      },
      vi: {
        aroma: "Cam quýt, bưởi chùm, hoa, chanh và trái cây nhiệt đới.",
        appearance: "Vàng nhạt, hơi mờ nhẹ.",
        flavor: "Vị hoa bia đậm đà với vị đắng trung bình và hậu vị sạch.",
        mouthfeel: "Thân bia trung bình nhẹ, mượt và lượng gas trung bình cao."
      }
    }
  },
  {
    id: "space-pirate",
    category: "beer",
    categoryLabel: "Craft Beer",
    name: "Space Pirate Lager",
    abv: "4.2%",
    ibu: "20",
    image: "assets/products/space-pirate.webp",
    icon: "assets/icons/space-pirate.webp",
    accent: "#7550ad",
    description: {
      en: {
        aroma: "Prominent galaxy hop with tropical profile and peach notes.",
        appearance: "Pale gold.",
        flavor: "Fresh and fruity with medium hop bitterness.",
        mouthfeel: "Smooth, light-bodied lager with medium-high carbonation."
      },
      vi: {
        aroma: "Hương thơm nổi bật của galaxy hop, trái cây nhiệt đới và nốt đào.",
        appearance: "Vàng nhạt.",
        flavor: "Tươi mát cùng hương trái cây và vị đắng vừa phải từ hoa bia.",
        mouthfeel: "Lager nhẹ thân, mượt và có lượng gas trung bình cao."
      }
    }
  },
  {
    id: "mango",
    category: "soda",
    categoryLabel: "Hard Soda",
    name: "Mango Hard Soda",
    abv: "4.9%",
    image: "assets/products/mango.webp",
    icon: "assets/icons/mango.webp",
    accent: "#d78518",
    description: {
      en: {
        aroma: "Fresh mango aroma with a hint of sourness.",
        appearance: "White, pale golden color.",
        flavor: "Mango with slightly lime sourness.",
        mouthfeel: "Juicy, fizzy and medium sweetness in the aftertaste."
      },
      vi: {
        aroma: "Xoài nhiệt đới thanh mát cùng vị chua nhẹ nhàng.",
        appearance: "Vàng nhạt và trong.",
        flavor: "Xoài chín ngọt thanh và chua nhẹ của chanh.",
        mouthfeel: "Mát lạnh, sảng khoái cùng hậu vị ngọt thanh dịu nhẹ."
      }
    }
  },
  {
    id: "pink-guava",
    category: "soda",
    categoryLabel: "Hard Soda",
    name: "Pink Guava Hard Soda",
    abv: "5%",
    image: "assets/products/pink-guava.webp",
    icon: "assets/icons/pink-guava.webp",
    accent: "#ef6570",
    description: {
      en: {
        aroma: "Fresh pink guava with bubble gum sweetness.",
        appearance: "Glassy flamingo pink.",
        flavor: "Gentle sweetness of pink guava.",
        mouthfeel: "Slightly-bodied and well-carbonated."
      },
      vi: {
        aroma: "Ổi hồng tươi mát, thoảng hương kẹo gôm ngọt ngào.",
        appearance: "Hồng nhạt trong suốt.",
        flavor: "Ngọt nhẹ nhàng vị ổi hồng.",
        mouthfeel: "Nhẹ nhàng dễ uống với lượng gas vừa đủ."
      }
    }
  },
  {
    id: "tropical-punch",
    category: "soda",
    categoryLabel: "Hard Soda",
    name: "Tropical Punch Hard Soda",
    abv: "6.9%",
    image: "assets/products/tropical-punch.webp",
    icon: "assets/icons/tropical-punch.webp",
    accent: "#68bdc5",
    description: {
      en: {
        aroma: "Fresh lychee aroma with tropical fruit sweetness.",
        appearance: "Light pink.",
        flavor: "Gentle sweetness of lychee with subtle tartness.",
        mouthfeel: "Refreshing and light-bodied."
      },
      vi: {
        aroma: "Vải thơm lừng cùng vị trái cây nhiệt đới.",
        appearance: "Hồng nhạt.",
        flavor: "Vị ngọt thanh mát của vải hòa quyện với vị chua nhẹ.",
        mouthfeel: "Tươi mát và dễ chịu."
      }
    }
  },
  {
    id: "peach",
    category: "soda",
    categoryLabel: "Hard Soda",
    name: "Peach Hard Soda",
    abv: "5.5%",
    image: "assets/products/peach.webp",
    icon: "assets/icons/beer-glass-dark.webp",
    accent: "#fa9049",
    description: {
      en: {
        aroma: "Bright and juicy with soft floral notes and refreshing sweetness.",
        appearance: "Clear peach tone with a soft translucent glow.",
        flavor: "Gentle sweetness of peach.",
        mouthfeel: "Slightly-bodied and well-carbonated."
      },
      vi: {
        aroma: "Hương đào chín tươi mát đặc trưng, xen lẫn hương hoa nhẹ nhàng.",
        appearance: "Sắc đào trong veo, bọt khí li ti tạo cảm giác tươi mát.",
        flavor: "Vị thanh mát, ngọt dịu của đào.",
        mouthfeel: "Sảng khoái thanh mát, hậu vị nhẹ nhàng."
      }
    }
  }
];

const labels = {
  en: ["Aroma", "Appearance", "Flavor", "Mouthfeel"],
  vi: ["Hương thơm", "Màu", "Hương vị", "Cảm giác"]
};

const keys = ["aroma", "appearance", "flavor", "mouthfeel"];
const productGrid = document.querySelector("#productGrid");
const categoryButtons = document.querySelectorAll("[data-category]");
const languageButtons = document.querySelectorAll("[data-lang]");
let activeCategory = "beer";
let activeLang = navigator.language && navigator.language.toLowerCase().startsWith("vi") ? "vi" : "en";

function renderProducts() {
  document.documentElement.lang = activeLang === "vi" ? "vi" : "en";
  productGrid.innerHTML = products
    .filter((product) => product.category === activeCategory)
    .map((product) => {
      const specHtml = product.ibu
        ? `<span>${product.abv} ABV</span><span>${product.ibu} IBU</span>`
        : `<span>${product.abv} ABV</span>`;
      const tastingHtml = keys.map((key, index) => `
        <div>
          <dt>${labels[activeLang][index]}</dt>
          <dd>${product.description[activeLang][key]}</dd>
        </div>
      `).join("");

      return `
        <article class="product-card" style="--accent: ${product.accent}">
          <div class="product-art">
            <img class="product-icon" src="${product.icon}" alt="" aria-hidden="true">
            <img class="product-image" src="${product.image}" alt="${product.name}">
          </div>
          <div class="product-body">
            <p class="product-kicker">${product.categoryLabel}</p>
            <h3>${product.name}</h3>
            <div class="specs" aria-label="${product.name} specifications">${specHtml}</div>
            <dl class="tasting">${tastingHtml}</dl>
          </div>
        </article>
      `;
    }).join("");
}

function updateControls() {
  categoryButtons.forEach((button) => {
    const active = button.dataset.category === activeCategory;
    button.classList.toggle("is-active", active);
    button.setAttribute("aria-pressed", String(active));
  });

  languageButtons.forEach((button) => {
    const active = button.dataset.lang === activeLang;
    button.classList.toggle("is-active", active);
    button.setAttribute("aria-pressed", String(active));
  });
}

categoryButtons.forEach((button) => {
  button.addEventListener("click", () => {
    activeCategory = button.dataset.category;
    updateControls();
    renderProducts();
  });
});

languageButtons.forEach((button) => {
  button.addEventListener("click", () => {
    activeLang = button.dataset.lang;
    updateControls();
    renderProducts();
  });
});

updateControls();
renderProducts();
