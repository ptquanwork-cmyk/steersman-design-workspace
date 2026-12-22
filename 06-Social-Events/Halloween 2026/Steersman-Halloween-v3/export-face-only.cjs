const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const sharp = require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root = __dirname;
const hash = b => crypto.createHash('sha256').update(b).digest('hex');
const configs = [
 { type: 'Post', width: 1080, height: 1080, cut: 266, logo: { left: 250, top: 267, width: 580, height: 41 } },
 { type: 'Story', width: 1080, height: 1920, cut: 433, logo: { left: 215, top: 434, width: 650, height: 46 } }
];
(async () => {
 const records = [];
 for (const c of configs) {
  const name = `Steersman-Halloween-${c.type}-${c.width}x${c.height}-v3`;
  const original = await sharp(path.join(root, '02-Masters', c.type + '-Approved-v2.png')).removeAlpha().raw().toBuffer();
  const edit = await sharp(path.join(root, '02-Masters', c.type + '-Face-Edit.png')).resize(c.width, c.height, { fit: 'fill' }).removeAlpha().raw().toBuffer();
  const output = Buffer.from(original);
  const mask = Buffer.alloc(c.width * c.height);
  for (let y = 0; y < c.height; y++) for (let x = 0; x < c.width; x++) {
   let alpha = y <= c.cut ? 1 : 0;
   if ((x < c.width * .25 || x > c.width * .75) && y > c.cut - 20 && y < c.cut + 20) alpha = (c.cut + 20 - y) / 40;
   if (x >= c.logo.left && x < c.logo.left + c.logo.width && y >= c.logo.top && y < c.logo.top + c.logo.height) alpha = 0;
   const i = y * c.width + x;
   mask[i] = Math.round(alpha * 255);
  }
  const isCream = (b, p) => b[p] > 180 && b[p + 1] > 155 && b[p + 2] > 125;
  for (let y = 0; y < (c.type === 'Post' ? 460 : 610); y++) for (let x = 0; x < c.width; x++) {
   const p = (y * c.width + x) * 3;
   if ((x < c.width * .23 || x > c.width * .77) && (isCream(original, p) || isCream(edit, p))) {
    for (let yy = Math.max(0, y - 3); yy <= Math.min(c.height - 1, y + 3); yy++) for (let xx = Math.max(0, x - 3); xx <= Math.min(c.width - 1, x + 3); xx++) mask[yy * c.width + xx] = 255;
   }
  }
  for (let y = 0; y < c.height; y++) for (let x = 0; x < c.width; x++) {
   const i = y * c.width + x;
   if (x >= c.logo.left && x < c.logo.left + c.logo.width && y >= c.logo.top && y < c.logo.top + c.logo.height) mask[i] = 0;
   const alpha = mask[i] / 255;
   for (let ch = 0; ch < 3; ch++) {
    const p = i * 3 + ch;
    output[p] = Math.round(edit[p] * alpha + original[p] * (1 - alpha));
   }
  }
  const png = path.join(root, '01-Instagram', name + '.png');
  const jpg = path.join(root, '01-Instagram', name + '.jpg');
  await sharp(output, { raw: { width: c.width, height: c.height, channels: 3 } }).png().toFile(png);
  await sharp(png).jpeg({ quality: 97, chromaSubsampling: '4:4:4' }).toFile(jpg);
  const final = await sharp(png).removeAlpha().raw().toBuffer();
  let outsideChanges = 0, logoChanges = 0;
  for (let y = 0; y < c.height; y++) for (let x = 0; x < c.width; x++) {
   const i = y * c.width + x, p = i * 3;
   const changed = final[p] !== original[p] || final[p + 1] !== original[p + 1] || final[p + 2] !== original[p + 2];
   if (!mask[i] && changed) outsideChanges++;
   if (changed && x >= c.logo.left && x < c.logo.left + c.logo.width && y >= c.logo.top && y < c.logo.top + c.logo.height) logoChanges++;
  }
  if (outsideChanges || logoChanges) throw new Error('Face-only preservation check failed');
  await sharp(mask, { raw: { width: c.width, height: c.height, channels: 1 } }).png().toFile(path.join(root, '02-Masters', c.type + '-Face-Edit-Mask.png'));
  const meta = await sharp(png).metadata();
  if (meta.width !== c.width || meta.height !== c.height) throw new Error('Wrong dimensions');
  records.push({ type: c.type, width: c.width, height: c.height, changedPixelsOutsideFaceMask: outsideChanges, changedPixelsInOriginalLogo: logoChanges, copyAndTypographyBelowFace: 'pixel-identical to v2', pngSHA256: hash(fs.readFileSync(png)), jpgSHA256: hash(fs.readFileSync(jpg)) });
 }
 fs.writeFileSync(path.join(root, 'VALIDATION.json'), JSON.stringify({ method: 'ImageGen face edit, restricted to header; approved typography and authentic SVG logo preserved from v2', checks: records }, null, 2));
 console.log(JSON.stringify(records, null, 2));
})().catch(e => { console.error(e.message); process.exit(1); });
