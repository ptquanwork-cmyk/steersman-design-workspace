const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const root = __dirname;
const font = fs.readFileSync(path.join(root, "Card Company", "Bronco.ttf")).toString("base64");
const products = [
  {
    output: "Dark-Horse-Poster.png",
    background: "C:\\Users\\quanp\\.codex\\generated_images\\019f2739-e954-7f22-946b-3183ffd2b6c0\\call_o3AcMOOVvkvo19bcaeOykxvS.png",
    name: "DARK HORSE",
    style: "BROWN ALE",
    stats: "5.5% ABV  •  45 IBU",
    description:
      "Caramel malt with fruity hops. Delicious toffee and coffee, balanced by medium-bodied malt. A dry finish with medium-low bitterness.",
    accent: "#18110a",
    nameSize: 108,
  },
  {
    output: "Hoppy-Monster-IPA-Poster.png",
    background: "C:\\Users\\quanp\\.codex\\generated_images\\019f2739-e954-7f22-946b-3183ffd2b6c0\\call_7aGWFmoUckBoO6YmWK3Q9LnI.png",
    name: "HOPPY MONSTER",
    style: "SESSION IPA",
    stats: "6.0% ABV  •  25 IBU",
    description:
      "Intense citrus, grapefruit, floral, lime and tropical-fruit aromas. High hop flavor, medium bitterness and a clean, dry finish.",
    accent: "#a8cf3a",
    nameSize: 79,
  },
];

(async () => {
  const browser = await chromium.launch({
    headless: true,
    args: ["--disable-gpu", "--force-color-profile=srgb"],
  });

  for (const product of products) {
    const page = await browser.newPage({ viewport: { width: 1006, height: 1564 } });
    const background = fs.readFileSync(product.background).toString("base64");
    await page.setContent(`
      <style>
        @font-face {
          font-family: "Bronco";
          src: url(data:font/ttf;base64,${font}) format("truetype");
          font-display: block;
        }
        * { box-sizing: border-box; }
        html, body { margin: 0; width: 1006px; height: 1564px; overflow: hidden; }
        body { font-family: Arial, Helvetica, sans-serif; }
        .poster {
          position: relative;
          width: 1006px;
          height: 1564px;
          overflow: hidden;
          background: url(data:image/png;base64,${background}) center/cover no-repeat;
        }
        .poster::after {
          content: "";
          position: absolute;
          inset: 0 auto 0 0;
          width: 55%;
          background: linear-gradient(90deg, rgba(42, 20, 7, .16), rgba(42, 20, 7, 0));
          pointer-events: none;
        }
        .copy {
          position: absolute;
          z-index: 1;
          top: 130px;
          left: 44px;
          width: 500px;
          color: #fff1cf;
          text-shadow: 0 2px 1px rgba(37, 18, 6, .14);
        }
        .name, .style {
          font-family: "Bronco", Impact, sans-serif;
          margin: 0;
          white-space: nowrap;
          line-height: .9;
          letter-spacing: 1px;
          text-transform: uppercase;
        }
        .name {
          color: ${product.accent};
          font-size: ${product.nameSize}px;
          text-shadow: 0 3px 0 rgba(255, 223, 151, .12);
        }
        .style {
          margin-top: 8px;
          color: #fff0c9;
          font-size: 94px;
        }
        .stats {
          display: inline-block;
          margin-top: 30px;
          padding: 9px 17px 7px;
          border-radius: 10px;
          background: #20140b;
          color: ${product.accent === "#18110a" ? "#eeb646" : product.accent};
          font-size: 31px;
          font-weight: 800;
          letter-spacing: 1px;
        }
        .description {
          width: 440px;
          margin: 26px 0 0;
          color: #fff1d4;
          font-size: 25px;
          line-height: 1.42;
          font-weight: 600;
          text-wrap: balance;
        }
        .divider {
          display: flex;
          align-items: center;
          gap: 10px;
          width: 360px;
          margin-top: 30px;
          color: #d79a25;
        }
        .divider::before, .divider::after {
          content: "";
          height: 2px;
          flex: 1;
          background: currentColor;
          opacity: .9;
        }
        .divider span {
          font-size: 24px;
          letter-spacing: -5px;
        }
      </style>
      <article class="poster">
        <section class="copy">
          <h1 class="name">${product.name}</h1>
          <h2 class="style">${product.style}</h2>
          <div class="stats">${product.stats}</div>
          <p class="description">${product.description}</p>
          <div class="divider"><span>›››×‹‹‹</span></div>
        </section>
      </article>
    `);
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: path.join(root, product.output) });
    await page.close();
  }

  await browser.close();
})().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
