const fs = require('fs');
const path = require('path');

const workspace = __dirname;
const outDir = path.join(workspace, 'output');
const assetDir = path.join(outDir, 'assets');
const previewDir = path.join(outDir, 'preview');
const nodeModules = 'C:\\Users\\quanp\\.cache\\codex-runtimes\\codex-primary-runtime\\dependencies\\node\\node_modules';
const sharp = require(path.join(nodeModules, 'sharp'));

const W = 1819;
const H = 2551;
const BLEED = 35;

function dataUri(file, mime) {
  return `data:${mime};base64,${fs.readFileSync(file).toString('base64')}`;
}

function esc(value) {
  return value.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

const countryLogo = dataUri(path.join(assetDir, 'country-bbq-logo.jpg'), 'image/jpeg');
const steersmanLogo = dataUri(path.join(assetDir, 'steersman-logo-black.svg'), 'image/svg+xml');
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
    <clipPath id="countryClip"><rect x="104" y="76" width="254" height="254" rx="26"/></clipPath>
    <linearGradient id="softCream" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#FFF9EE"/>
      <stop offset="1" stop-color="#F4E5C8"/>
    </linearGradient>
    <linearGradient id="orangeBand" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#FF6B22"/>
      <stop offset="1" stop-color="#D94616"/>
    </linearGradient>
    <filter id="bottleShadow" x="-40%" y="-25%" width="180%" height="170%">
      <feGaussianBlur in="SourceAlpha" stdDeviation="20" result="blur"/>
      <feOffset dy="24" result="offset"/>
      <feColorMatrix in="offset" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 .33 0"/>
      <feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="smallShadow" x="-20%" y="-20%" width="140%" height="150%">
      <feDropShadow dx="0" dy="10" stdDeviation="12" flood-color="#180D08" flood-opacity=".18"/>
    </filter>
  </defs>

  <!-- Full-bleed clean background -->
  <rect width="${W}" height="${H}" fill="url(#softCream)"/>
  <rect width="${W}" height="24" fill="#EE5D1A"/>
  <path d="M0 430 H${W}" stroke="#19130F" stroke-width="3" opacity=".18"/>

  <!-- Collaboration lockup -->
  <g aria-label="Country BBQ x Steersman Brewery collaboration logos">
    <rect x="86" y="58" width="290" height="290" rx="38" fill="#0E0D0C"/>
    <image x="104" y="76" width="254" height="254" xlink:href="${countryLogo}" clip-path="url(#countryClip)"/>
    <text x="458" y="225" class="display" font-size="72" fill="#EE5D1A">×</text>
    <image x="566" y="149" width="1090" height="78" xlink:href="${steersmanLogo}" preserveAspectRatio="xMidYMid meet"/>
    <text x="568" y="276" class="body bold" font-size="28" letter-spacing="7" fill="#31271F">COUNTRY BBQ EXCLUSIVE</text>
  </g>

  <!-- Headline -->
  <g text-anchor="middle">
    <text x="910" y="548" class="display" font-size="120" letter-spacing="-3" fill="#17120F">COLD CRAFT.</text>
    <text x="910" y="661" class="display" font-size="120" letter-spacing="-3" fill="#E65318">HOT BBQ.</text>
    <text x="910" y="724" class="body bold" font-size="29" letter-spacing="5" fill="#4E4035">THREE STEERSMAN FAVORITES • SERVED HERE</text>
  </g>

  <!-- Price flag -->
  <g filter="url(#smallShadow)">
    <rect x="423" y="772" width="974" height="154" rx="77" fill="#17120F"/>
    <text x="908" y="871" text-anchor="middle" class="display" font-size="82" fill="#FFF3D8">129,000₫ <tspan class="body bold" font-size="30" letter-spacing="3" fill="#FF7A2D">/ BOTTLE</tspan></text>
  </g>

  <!-- Restrained Western sun motif -->
  <circle cx="910" cy="1460" r="535" fill="#F0732E" opacity=".105"/>
  <circle cx="910" cy="1460" r="455" fill="none" stroke="#D45120" stroke-width="3" opacity=".18"/>
  <path d="M124 1818 H1695" stroke="#2A201A" stroke-width="4" opacity=".18"/>

  <!-- Photorealistic BBQ framing props, kept behind all labels and bottles -->
  <image x="0" y="210" width="1819" height="2730" xlink:href="${bbqProps}" preserveAspectRatio="xMidYMid meet"/>

  <!-- Three exact product cutouts -->
  <g filter="url(#bottleShadow)">
    <image x="86" y="1010" width="610" height="860" xlink:href="${flying}" preserveAspectRatio="xMidYMid meet"/>
    <image x="579" y="938" width="660" height="934" xlink:href="${hoppy}" preserveAspectRatio="xMidYMid meet"/>
    <image x="1112" y="1010" width="610" height="860" xlink:href="${dark}" preserveAspectRatio="xMidYMid meet"/>
  </g>

  <!-- Product selector -->
  <g>
    <rect x="82" y="1874" width="1655" height="329" rx="34" fill="#FFF9ED" stroke="#241A14" stroke-width="4"/>
    <path d="M634 1913 V2164 M1186 1913 V2164" stroke="#D5C6AA" stroke-width="3"/>

    <g text-anchor="middle">
      <circle cx="358" cy="1949" r="29" fill="#F4C931"/><text x="358" y="1961" class="display" font-size="31" fill="#17120F">01</text>
      <text x="358" y="2031" class="display" font-size="43" fill="#17120F">FLYING BEES</text>
      <text x="358" y="2084" class="body bold" font-size="28" fill="#D74A16">HONEY ALE</text>
      <text x="358" y="2133" class="body" font-size="25" fill="#57473C">Smooth • honey finish</text>

      <circle cx="910" cy="1949" r="29" fill="#72C95A"/><text x="910" y="1961" class="display" font-size="31" fill="#17120F">02</text>
      <text x="910" y="2031" class="display" font-size="43" fill="#17120F">HOPPY MONSTER</text>
      <text x="910" y="2084" class="body bold" font-size="28" fill="#D74A16">SESSION IPA</text>
      <text x="910" y="2133" class="body" font-size="25" fill="#57473C">Citrusy • bright hops</text>

      <circle cx="1462" cy="1949" r="29" fill="#EF8C52"/><text x="1462" y="1961" class="display" font-size="31" fill="#17120F">03</text>
      <text x="1462" y="2031" class="display" font-size="43" fill="#17120F">DARK HORSE</text>
      <text x="1462" y="2084" class="body bold" font-size="28" fill="#D74A16">BROWN ALE</text>
      <text x="1462" y="2133" class="body" font-size="25" fill="#57473C">Toffee • coffee malt</text>
    </g>
  </g>

  <!-- CTA footer -->
  <path d="M0 2276 C330 2218 514 2315 820 2276 C1124 2238 1430 2178 1819 2260 V2551 H0 Z" fill="#17120F"/>
  <g text-anchor="middle">
    <text x="910" y="2396" class="display" font-size="75" fill="#FFF3D8">PAIR ONE WITH YOUR BBQ.</text>
    <text x="910" y="2461" class="body bold" font-size="29" letter-spacing="5" fill="#FF7A2D">ASK YOUR SERVER • SERVED ICE-COLD</text>
  </g>

  <!-- Safe trim boundary is 35 px in from each edge; no visible crop marks -->
</svg>`;

async function main() {
  fs.mkdirSync(outDir, { recursive: true });
  fs.mkdirSync(previewDir, { recursive: true });

  const sourcePath = path.join(outDir, 'Country-BBQ-x-Steersman-table-stand_A5-source.svg');
  const bleedPath = path.join(outDir, 'Country-BBQ-x-Steersman-table-stand_A5-bleed.png');
  const previewPath = path.join(previewDir, 'Country-BBQ-x-Steersman-table-stand_A5-preview.png');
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
