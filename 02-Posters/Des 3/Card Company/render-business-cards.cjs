const fs = require("fs");
const path = require("path");
const { pathToFileURL } = require("url");
const { chromium } = require("playwright");

(async () => {
  const edge = "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe";
  const browser = await chromium.launch({
    headless: true,
    ...(fs.existsSync(edge) ? { executablePath: edge } : {}),
  });
  const page = await browser.newPage({ viewport: { width: 2200, height: 1200 } });
  await page.goto(pathToFileURL(path.join(__dirname, "business-card-concepts.html")).href, {
    waitUntil: "networkidle",
  });
  await page.evaluate(() => document.fonts.ready);

  for (let i = 1; i <= 3; i += 1) {
    const number = String(i).padStart(2, "0");
    await page.locator(`#concept-${number}`).screenshot({
      path: path.join(__dirname, `Steersman-Business-Card-${number}.png`),
    });
  }

  await browser.close();
})();
