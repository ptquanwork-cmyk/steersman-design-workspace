const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const sharp = require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root = __dirname;
const specs = [
 { type: 'Post', width: 1080, height: 1080, search: { left: 250, top: 311, right: 830, bottom: 371 } },
 { type: 'Story', width: 1080, height: 1920, search: { left: 250, top: 500, right: 830, bottom: 621 } }
];
(async () => {
 const checks = [];
 for (const s of specs) {
  const original = await sharp(path.join(root, '02-Masters', s.type + '-Approved-v3.png')).removeAlpha().raw().toBuffer();
  const edit = await sharp(path.join(root, '02-Masters', s.type + '-Line-Removal.png')).resize(s.width, s.height, { fit: 'fill' }).removeAlpha().raw().toBuffer();
  let left = s.search.right, right = s.search.left, top = s.search.bottom, bottom = s.search.top;
  for (let y = s.search.top; y < s.search.bottom; y++) for (let x = s.search.left; x < s.search.right; x++) {
   const p = (y * s.width + x) * 3;
   if (original[p] > 160 && original[p + 1] > 130 && original[p + 2] > 110) {
    left = Math.min(left, x); right = Math.max(right, x); top = Math.min(top, y); bottom = Math.max(bottom, y);
   }
  }
  if (left >= right || top >= bottom) throw new Error('Could not identify cream Steersman line');
  left -= 8; right += 9; top = Math.max(s.search.top, top - 8); bottom = Math.min(s.search.bottom, bottom + 9);
  const output = Buffer.from(original);
  for (let y = top; y < bottom; y++) for (let x = left; x < right; x++) {
   const edge = Math.min(x - left, right - 1 - x, y - top, bottom - 1 - y);
   const a = Math.min(1, edge / 4);
   const p = (y * s.width + x) * 3;
   for (let c = 0; c < 3; c++) output[p + c] = Math.round(edit[p + c] * a + original[p + c] * (1 - a));
  }
  const name = `Steersman-Halloween-${s.type}-${s.width}x${s.height}-v4`;
  const png = path.join(root, '01-Instagram', name + '.png');
  await sharp(output, { raw: { width: s.width, height: s.height, channels: 3 } }).png().toFile(png);
  await sharp(png).jpeg({ quality: 97, chromaSubsampling: '4:4:4' }).toFile(path.join(root, '01-Instagram', name + '.jpg'));
  const final = await sharp(png).removeAlpha().raw().toBuffer();
  let outsideChanges = 0;
  for (let y = 0; y < s.height; y++) for (let x = 0; x < s.width; x++) if (x < left || x >= right || y < top || y >= bottom) {
   const p = (y * s.width + x) * 3;
   if (final[p] !== original[p] || final[p + 1] !== original[p + 1] || final[p + 2] !== original[p + 2]) outsideChanges++;
  }
  if (outsideChanges) throw new Error('Unexpected change outside removed text line');
  const meta = await sharp(png).metadata();
  if (meta.width !== s.width || meta.height !== s.height) throw new Error('Wrong dimensions');
  checks.push({ type: s.type, width: s.width, height: s.height, removedLineRegion: { left, top, width: right - left, height: bottom - top }, changedPixelsOutsideRemovedLine: outsideChanges, originalLogoAndAllOtherArtwork: 'pixel-identical to v3 PNG', pngSHA256: crypto.createHash('sha256').update(fs.readFileSync(png)).digest('hex') });
 }
 fs.writeFileSync(path.join(root, 'VALIDATION.json'), JSON.stringify({ edit: 'Remove cream Steersman’s line only', checks }, null, 2));
 console.log(JSON.stringify(checks, null, 2));
})().catch(e => { console.error(e.message); process.exit(1); });
