const path = require("path");
const { pathToFileURL } = require("url");
const { chromium } = require("playwright");

(async () => {
  const browser = await chromium.launch({
    headless: true,
    args: ["--disable-gpu", "--force-color-profile=srgb"],
  });
  const html = path.join(__dirname, "menu-layouts.html");

  const menus = process.argv[2] ? [Number(process.argv[2])] : [1, 2, 3, 4, 5];
  for (const i of menus) {
    const page = await browser.newPage({ viewport: { width: 1800, height: 2520 } });
    await page.goto(pathToFileURL(html).href, { waitUntil: "networkidle" });
    await page.evaluate(() => document.fonts.ready);
    const id = `#menu-${String(i).padStart(2, "0")}`;
    await page.evaluate((target) => {
      document.body.style.padding = "0";
      document.body.style.display = "block";
      document.querySelectorAll(".menu").forEach((menu) => {
        menu.style.display = `#${menu.id}` === target ? "block" : "none";
      });
    }, id);
    await page.locator(id).screenshot({
      path: path.join(__dirname, `Steersmans-Menu-${String(i).padStart(2, "0")}.png`),
    });
    await page.close();
  }

  await browser.close();
})();
