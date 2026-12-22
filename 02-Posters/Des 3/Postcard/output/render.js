const { chromium } = require("playwright");
const { pathToFileURL } = require("url");
const path = require("path");
const fs = require("fs");

const root = __dirname;
const html = pathToFileURL(path.join(root, "postcard.html")).href;

(async () => {
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage({ viewport: { width: 2480, height: 3496 }, deviceScaleFactor: 1 });

  for (let variant = 1; variant <= 3; variant++) {
    const dir = path.join(root, `variant-0${variant}`);
    const outputs = [];

    for (const category of ["soda", "beer"]) {
      const output = path.join(dir, category === "soda" ? "hard-soda.png" : "craft-beer.png");
      await page.goto(`${html}?variant=${variant}&category=${category}`, { waitUntil: "networkidle" });
      await page.evaluate(async () => {
        await document.fonts.ready;
        await Promise.all([...document.images].map(img => img.complete
          ? Promise.resolve()
          : new Promise(resolve => {
              img.addEventListener("load", resolve, { once: true });
              img.addEventListener("error", resolve, { once: true });
            })));
      });

      const overflow = await page.evaluate(() => [...document.querySelectorAll(".copy")]
        .filter(el => el.scrollHeight > el.clientHeight + 1)
        .map(el => el.querySelector(".product-name").textContent));
      if (overflow.length) throw new Error(`Text overflow: variant ${variant} ${category}: ${overflow.join(", ")}`);

      await page.locator("#page").screenshot({ path: output });
      outputs.push(output);
    }

    const previewPage = await browser.newPage({
      viewport: { width: 2160, height: 1510 },
      deviceScaleFactor: 1
    });
    const [sodaData, beerData] = outputs.map(file =>
      `data:image/png;base64,${fs.readFileSync(file).toString("base64")}`
    );
    await previewPage.setContent(`
      <style>
        * { box-sizing: border-box; }
        html, body { margin: 0; width: 2160px; height: 1510px; overflow: hidden; }
        body { background: #d7bea0; font-family: Arial, sans-serif; }
        h1 {
          height: 118px; margin: 0; display: grid; place-items: center;
          color: #f3c441; background: #23160f; font-size: 44px;
          letter-spacing: 4px; text-transform: uppercase;
        }
        main { display: flex; gap: 80px; padding: 72px 100px; }
        img {
          width: 900px; height: 1269px; object-fit: cover;
          box-shadow: 0 26px 46px rgba(39, 19, 9, .3);
        }
      </style>
      <h1>Concept 0${variant} · Hard Soda / Craft Beer</h1>
      <main><img src="${sodaData}"><img src="${beerData}"></main>
    `, { waitUntil: "load" });
    await previewPage.screenshot({
      path: path.join(root, `concept-0${variant}-both-sides.jpg`),
      type: "jpeg",
      quality: 94
    });
    await previewPage.close();
  }

  await browser.close();
  console.log("Rendered 3 bilingual postcard concepts and 6 print sides.");
})().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
