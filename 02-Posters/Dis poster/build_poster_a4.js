const fs = require('fs');
const path = require('path');

const workspace = __dirname;
const outDir = path.join(workspace, 'output');
const assetDir = path.join(outDir, 'assets');
const previewDir = path.join(outDir, 'preview');
const nodeModules = 'C:\\Users\\quanp\\.cache\\codex-runtimes\\codex-primary-runtime\\dependencies\\node\\node_modules';
const sharp = require(path.join(nodeModules, 'sharp'));

const W = 2551;
const H = 3579;
const BLEED = 35;

function dataUri(file, mime) {
  return `data:${mime};base64,${fs.readFileSync(file).toString('base64')}`;
}

const countryLogo = dataUri(path.join(assetDir, 'country-bbq-logo.jpg'), 'image/jpeg');
const steersmanWhite = dataUri(path.join(assetDir, 'steersman-logo-white.svg'), 'image/svg+xml');
const flying = dataUri(path.join(assetDir, 'flying-bees.png'), 'image/png');
const hoppy = dataUri(path.join(assetDir, 'hoppy-monster.png'), 'image/png');
const dark = dataUri(path.join(assetDir, 'dark-horse.png'), 'image/png');
const bbqProps = dataUri(path.join(assetDir, 'bbq-props-realistic-v2.png'), 'image/png');

const fontExtraBold = dataUri(path.join(assetDir, 'fonts', 'BricolageGrotesque-ExtraBold.ttf'), 'font/ttf');
const fontSemiBold = dataUri(path.join(assetDir, 'fonts', 'BricolageGrotesque-SemiBold.ttf'), 'font/ttf');
const fontRegular = dataUri(path.join(assetDir, 'fonts', 'Commissioner-Regular.ttf'), 'font/ttf');
const fontBold = dataUri(path.join(assetDir, 'fonts', 'Commissioner-Bold.ttf'), 'font/ttf');

const svg = `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
  <defs>
    <style>
      @font-face { font-family: 'Bricolage'; src: url('${fontExtraBold}'); font-weight: 800; }
      @font-face { font-family: 'Bricolage'; src: url('${fontSemiBold}'); font-weight: 600; }
      @font-face { font-family: 'Commissioner'; src: url('${fontRegular}'); font-weight: 400; }
      @font-face { font-family: 'Commissioner'; src: url('${fontBold}'); font-weight: 700; }
      .display { font-family: 'Bricolage', Arial, sans-serif; font-weight: 800; }
      .subdisplay { font-family: 'Bricolage', Arial, sans-serif; font-weight: 600; }
      .body { font-family: 'Commissioner', Arial, sans-serif; }
      .bold { font-weight: 700; }
    </style>
    <clipPath id="countryClipA4"><rect x="126" y="78" width="292" height="292" rx="38"/></clipPath>
    <linearGradient id="paper" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#FFF9EE"/>
      <stop offset="1" stop-color="#F1DFC1"/>
    </linearGradient>
    <radialGradient id="heroGlow" cx="50%" cy="42%" r="62%">
      <stop offset="0" stop-color="#FFB35D" stop-opacity=".58"/>
      <stop offset=".62" stop-color="#F27028" stop-opacity=".22"/>
      <stop offset="1" stop-color="#E65318" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="priceOrange" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#FF7B2C"/>
      <stop offset="1" stop-color="#D94312"/>
    </linearGradient>
    <filter id="heroShadow" x="-45%" y="-30%" width="190%" height="190%">
      <feGaussianBlur in="SourceAlpha" stdDeviation="31" result="blur"/>
      <feOffset dy="35" result="offset"/>
      <feColorMatrix in="offset" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 .42 0"/>
      <feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="badgeShadow" x="-30%" y="-40%" width="160%" height="190%">
      <feDropShadow dx="0" dy="18" stdDeviation="18" flood-color="#160C08" flood-opacity=".28"/>
    </filter>
  </defs>

  <rect width="${W}" height="${H}" fill="url(#paper)"/>

  <!-- Bold collaboration masthead -->
  <path d="M0 0 H${W} V430 C1980 505 570 485 0 395 Z" fill="#14100E"/>
  <rect width="${W}" height="28" fill="#EF5A18"/>
  <rect x="106" y="58" width="332" height="332" rx="52" fill="#090807" stroke="#F6E6C8" stroke-width="5"/>
  <image x="126" y="78" width="292" height="292" xlink:href="${countryLogo}" clip-path="url(#countryClipA4)"/>
  <text x="526" y="264" class="display" font-size="86" fill="#F06A24">×</text>
  <image x="650" y="135" width="1710" height="122" xlink:href="${steersmanWhite}" preserveAspectRatio="xMidYMid meet"/>
  <text x="655" y="330" class="body bold" font-size="33" letter-spacing="10" fill="#F2DCC0">COUNTRY BBQ EXCLUSIVE</text>

  <!-- Compressed message hierarchy -->
  <text x="132" y="622" class="body bold" font-size="34" letter-spacing="8" fill="#D84A17">CRAFT BEER × TEXAS-STYLE BBQ</text>
  <text x="126" y="815" class="display" font-size="174" letter-spacing="-6" fill="#17110E">FIRE MEETS</text>
  <text x="126" y="1005" class="display" font-size="210" letter-spacing="-7" fill="#E75218">CRAFT.</text>

  <!-- Price is the second visual anchor -->
  <g filter="url(#badgeShadow)">
    <circle cx="2052" cy="806" r="325" fill="#15110E"/>
    <circle cx="2052" cy="806" r="294" fill="none" stroke="#F36B23" stroke-width="8" stroke-dasharray="16 18"/>
    <text x="2052" y="713" text-anchor="middle" class="body bold" font-size="34" letter-spacing="8" fill="#FF8A3C">EACH BOTTLE</text>
    <text x="2052" y="842" text-anchor="middle" class="display" font-size="102" fill="#FFF2D5">129,000₫</text>
    <rect x="1878" y="893" width="348" height="66" rx="33" fill="url(#priceOrange)"/>
    <text x="2052" y="940" text-anchor="middle" class="body bold" font-size="29" letter-spacing="4" fill="#FFF9EE">SERVED COLD</text>
  </g>

  <!-- Oversized hero arena -->
  <ellipse cx="1276" cy="2035" rx="1115" ry="1165" fill="url(#heroGlow)"/>
  <ellipse cx="1276" cy="2010" rx="910" ry="975" fill="none" stroke="#DE4A17" stroke-width="5" opacity=".22"/>
  <path d="M195 2385 Q1276 2140 2356 2385" fill="none" stroke="#1C1511" stroke-width="5" opacity=".18"/>

  <!-- Deep footer first so products can break across it -->
  <path d="M0 2828 C535 2700 936 2910 1390 2804 C1882 2688 2175 2785 2551 2860 V3579 H0 Z" fill="#15110E"/>

  <!-- Photoreal BBQ frame -->
  <image x="0" y="415" width="2551" height="3827" xlink:href="${bbqProps}" preserveAspectRatio="xMidYMid meet"/>

  <!-- Side bottles create depth; center bottle owns the foreground -->
  <g filter="url(#heroShadow)">
    <g transform="rotate(-7 475 2050)">
      <image x="-70" y="1220" width="1080" height="1525" xlink:href="${flying}" preserveAspectRatio="xMidYMid meet"/>
    </g>
    <g transform="rotate(7 2072 2050)">
      <image x="1540" y="1220" width="1080" height="1525" xlink:href="${dark}" preserveAspectRatio="xMidYMid meet"/>
    </g>
    <image x="641" y="1010" width="1268" height="1794" xlink:href="${hoppy}" preserveAspectRatio="xMidYMid meet"/>
  </g>

  <!-- Product names on the dark stage -->
  <g text-anchor="middle">
    <g>
      <rect x="118" y="2930" width="685" height="225" rx="32" fill="#211A16" stroke="#F4C632" stroke-width="4"/>
      <text x="461" y="3017" class="display" font-size="57" fill="#FFF4DA">FLYING BEES</text>
      <text x="461" y="3085" class="body bold" font-size="30" letter-spacing="3" fill="#F4C632">HONEY ALE</text>
      <text x="461" y="3135" class="body" font-size="27" fill="#DCCDB6">Smooth • honey finish</text>
    </g>
    <g>
      <rect x="933" y="2890" width="685" height="265" rx="32" fill="#211A16" stroke="#65C953" stroke-width="5"/>
      <text x="1276" y="2995" class="display" font-size="62" fill="#FFF4DA">HOPPY MONSTER</text>
      <text x="1276" y="3070" class="body bold" font-size="32" letter-spacing="3" fill="#7CDB65">SESSION IPA</text>
      <text x="1276" y="3123" class="body" font-size="28" fill="#DCCDB6">Citrusy • bright hops</text>
    </g>
    <g>
      <rect x="1748" y="2930" width="685" height="225" rx="32" fill="#211A16" stroke="#EF8750" stroke-width="4"/>
      <text x="2090" y="3017" class="display" font-size="57" fill="#FFF4DA">DARK HORSE</text>
      <text x="2090" y="3085" class="body bold" font-size="30" letter-spacing="3" fill="#EF8750">BROWN ALE</text>
      <text x="2090" y="3135" class="body" font-size="27" fill="#DCCDB6">Toffee • coffee malt</text>
    </g>
  </g>

  <path d="M135 3268 H2416" stroke="#F1DDC2" stroke-width="3" opacity=".28"/>
  <text x="1276" y="3405" text-anchor="middle" class="display" font-size="91" fill="#FFF2D4">CHOOSE YOUR POUR.</text>
  <text x="1276" y="3493" text-anchor="middle" class="body bold" font-size="35" letter-spacing="8" fill="#FF7430">PAIR IT WITH YOUR BBQ</text>
</svg>`;

async function main() {
  fs.mkdirSync(outDir, { recursive: true });
  fs.mkdirSync(previewDir, { recursive: true });
  const sourcePath = path.join(outDir, 'Country-BBQ-x-Steersman-table-stand_A4-source.svg');
  const bleedPath = path.join(outDir, 'Country-BBQ-x-Steersman-table-stand_A4-bleed.png');
  const previewPath = path.join(previewDir, 'Country-BBQ-x-Steersman-table-stand_A4-preview.png');
  fs.writeFileSync(sourcePath, svg);
  await sharp(Buffer.from(svg)).withMetadata({ density: 300 }).png({ compressionLevel: 9 }).toFile(bleedPath);
  await sharp(bleedPath)
    .extract({ left: BLEED, top: BLEED, width: W - BLEED * 2, height: H - BLEED * 2 })
    .withMetadata({ density: 300 })
    .png({ compressionLevel: 9 })
    .toFile(previewPath);
  console.log(JSON.stringify({ sourcePath, bleedPath, previewPath, width: W, height: H }, null, 2));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
