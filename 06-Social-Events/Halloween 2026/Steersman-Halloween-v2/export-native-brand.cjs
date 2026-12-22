const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const sharp = require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root = __dirname;
const logoPath = path.join(root, '03-Original-Assets', 'Steersman-Wordmark-Beacon.svg');
const mascotPath = path.join(root, '03-Original-Assets', 'Hoppy-Original-Vector.svg');
const hash = b => crypto.createHash('sha256').update(b).digest('hex');
const configs = [
  { type: 'Post', width: 1080, height: 1080, mascot: { left: 426, top: 5, width: 228, height: 257 }, logo: { left: 250, top: 267, width: 580 } },
  { type: 'Story', width: 1080, height: 1920, mascot: { left: 368, top: 20, width: 344, height: 388 }, logo: { left: 215, top: 434, width: 650 } }
];
const isTypePixel = (b, p) => b[p] > 100 && b[p + 1] > 80 && b[p] > b[p + 2] * 1.13;
(async () => {
  const records = [];
  for (const c of configs) {
    const name = `Steersman-Halloween-${c.type}-${c.width}x${c.height}`;
    const opts = { raw: { width: c.width, height: c.height, channels: 3 } };
    const original = await sharp(path.join(root, '02-Masters', c.type + '-Approved-Original.png')).removeAlpha().toColourspace('srgb').raw().toBuffer();
    const generated = await sharp(path.join(root, '02-Masters', c.type + '-Edit-Base.png')).resize(c.width, c.height, { fit: 'fill' }).removeAlpha().toColourspace('srgb').raw().toBuffer();
    const mask = Buffer.alloc(c.width * c.height);
    for (let y = 0; y < c.height; y++) {
      for (let x = 0; x < c.width; x++) {
        const i = y * c.width + x, p = i * 3;
        const headerEnd = c.type === 'Post' ? .43 : .34;
        const yn = y / c.height, xn = x / c.width;
        const textZone = c.type === 'Post'
          ? ((yn >= .43 && yn < .71 && xn > .09 && xn < .91) || (yn >= .71 && yn < .86 && xn > .23 && xn < .77) || (yn >= .86 && yn < .925 && xn > .31 && xn < .69))
          : ((yn >= .34 && yn < .63 && xn > .07 && xn < .93) || (yn >= .63 && yn < .68 && xn > .16 && xn < .84) || (yn >= .68 && yn < .80 && xn > .21 && xn < .79) || (yn >= .80 && yn < .86 && xn > .27 && xn < .73));
        const edgeTransition = (xn < .2 || xn > .8) && Math.abs(y - c.height * headerEnd) < 40;
        if (edgeTransition) {
          mask[i] = Math.round(255 * (c.height * headerEnd + 40 - y) / 80);
        } else if (yn < headerEnd) {
          mask[i] = 255;
        } else if (textZone && (isTypePixel(original, p) || isTypePixel(generated, p))) {
          for (let yy = Math.max(0, y - 3); yy <= Math.min(c.height - 1, y + 3); yy++) {
            for (let xx = Math.max(0, x - 3); xx <= Math.min(c.width - 1, x + 3); xx++) mask[yy * c.width + xx] = 255;
          }
        }
      }
    }
    const headerEndPixel = c.height * (c.type === 'Post' ? .43 : .34);
    for (let y = Math.max(0, Math.floor(headerEndPixel - 43)); y < Math.min(c.height, headerEndPixel + 43); y++) for (let x = 0; x < c.width; x++) {
      const p = (y * c.width + x) * 3;
      const yellow = b => b[p] > 130 && b[p + 1] > 110 && b[p + 2] < 125;
      if (yellow(original) || yellow(generated)) {
        for (let yy = y - 4; yy <= y + 4; yy++) for (let xx = x - 4; xx <= x + 4; xx++) {
          if (yy >= 0 && yy < c.height && xx >= 0 && xx < c.width) mask[yy * c.width + xx] = 255;
        }
      }
    }
    const base = Buffer.from(original);
    for (let i = 0; i < mask.length; i++) if (mask[i]) {
      const a = mask[i] / 255;
      for (let channel = 0; channel < 3; channel++) {
        const p = i * 3 + channel;
        base[p] = Math.round(generated[p] * a + original[p] * (1 - a));
      }
    }
    const mascot = await sharp(mascotPath, { density: 288 }).resize(c.mascot.width, c.mascot.height).png().toBuffer();
    const logo = await sharp(logoPath, { density: 288 }).resize({ width: c.logo.width }).png().toBuffer();
    const logoMeta = await sharp(logo).metadata();
    const png = path.join(root, '01-Instagram', name + '-v2.png');
    const jpg = path.join(root, '01-Instagram', name + '-v2.jpg');
    await sharp(base, opts).composite([{ input: mascot, left: c.mascot.left, top: c.mascot.top }, { input: logo, left: c.logo.left, top: c.logo.top }]).png().toFile(png);
    await sharp(png).jpeg({ quality: 97, chromaSubsampling: '4:4:4' }).toFile(jpg);
    const final = await sharp(png).removeAlpha().raw().toBuffer();
    let outsideChanges = 0;
    for (let i = 0; i < mask.length; i++) if (!mask[i]) {
      const p = i * 3;
      if (final[p] !== original[p] || final[p + 1] !== original[p + 1] || final[p + 2] !== original[p + 2]) outsideChanges++;
    }
    if (outsideChanges) throw new Error(`${c.type}: ${outsideChanges} unexpected background changes`);
    const renderedLogo = await sharp(logo).ensureAlpha().raw().toBuffer();
    let opaquePixels = 0, mismatch = 0;
    for (let y = 0; y < logoMeta.height; y++) for (let x = 0; x < logoMeta.width; x++) {
      const lp = (y * logoMeta.width + x) * 4;
      if (renderedLogo[lp + 3] === 255) {
        opaquePixels++;
        const fp = ((c.logo.top + y) * c.width + c.logo.left + x) * 3;
        if (renderedLogo[lp] !== final[fp] || renderedLogo[lp + 1] !== final[fp + 1] || renderedLogo[lp + 2] !== final[fp + 2]) mismatch++;
      }
    }
    if (mismatch || !opaquePixels) throw new Error('Native SVG logo pixel check failed');
    const renderedMascot = await sharp(mascot).ensureAlpha().raw().toBuffer();
    let mascotOpaque = 0, mascotMismatch = 0;
    for (let y = 0; y < c.mascot.height; y++) for (let x = 0; x < c.mascot.width; x++) {
      const mp = (y * c.mascot.width + x) * 4;
      if (renderedMascot[mp + 3] === 255) {
        mascotOpaque++;
        const fp = ((c.mascot.top + y) * c.width + c.mascot.left + x) * 3;
        if (renderedMascot[mp] !== final[fp] || renderedMascot[mp + 1] !== final[fp + 1] || renderedMascot[mp + 2] !== final[fp + 2]) mascotMismatch++;
      }
    }
    if (mascotMismatch || !mascotOpaque) throw new Error('Original Hoppy pixel check failed');
    const metadata = await sharp(png).metadata();
    if (metadata.width !== c.width || metadata.height !== c.height) throw new Error('Wrong dimensions');
    await sharp(mask, { raw: { width: c.width, height: c.height, channels: 1 } }).png().toFile(path.join(root, '02-Masters', c.type + '-Authorized-Edit-Mask.png'));
    records.push({ type: c.type, width: c.width, height: c.height, png: path.relative(root, png), jpg: path.relative(root, jpg), outsideAuthorizedMaskChangedPixels: outsideChanges, originalLogoOpaquePixelsVerified: opaquePixels, originalLogoMismatchedPixels: mismatch, originalHoppyOpaquePixelsVerified: mascotOpaque, originalHoppyMismatchedPixels: mascotMismatch, originalLogoSvgSHA256: hash(fs.readFileSync(logoPath)), originalMascotVectorSHA256: hash(fs.readFileSync(mascotPath)), pngSHA256: hash(fs.readFileSync(png)), jpgSHA256: hash(fs.readFileSync(jpg)), mascotPlacement: c.mascot, logoPlacement: { ...c.logo, height: logoMeta.height } });
  }
  fs.writeFileSync(path.join(root, 'VALIDATION.json'), JSON.stringify({ source: 'Original Hoppy vector paths from supplied Sticker.pdf; unmodified official Beacon wordmark SVG', brandAssetsRedrawnByAI: false, checks: records }, null, 2));
  console.log(JSON.stringify(records, null, 2));
})().catch(e => { console.error(e.message); process.exit(1); });
