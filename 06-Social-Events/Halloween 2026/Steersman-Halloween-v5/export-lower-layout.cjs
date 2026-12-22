const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const sharp = require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root = __dirname;
const specs = [
 { type: 'Post', width: 1080, height: 1080, region: { left: 260, top: 732, right: 820, bottom: 999 }, titleEnd: 780 },
 { type: 'Story', width: 1080, height: 1920, region: { left: 200, top: 1180, right: 880, bottom: 1680 }, titleEnd: 1290 }
];
(async () => {
 const checks = [];
 for (const s of specs) {
  const original = await sharp(path.join(root, '02-Masters', s.type + '-Approved-v4.png')).removeAlpha().raw().toBuffer();
  const edit = await sharp(path.join(root, '02-Masters', s.type + '-Lower-Edit.png')).resize(s.width, s.height, { fit: 'fill' }).removeAlpha().raw().toBuffer();
  const mask = Buffer.alloc(s.width * s.height);
  for (let y = s.region.top; y < s.region.bottom; y++) for (let x = s.region.left; x < s.region.right; x++) {
   const preserveFrame = s.type === 'Post' ? (y > 940 && (x < 320 || x > 760)) : (y > 1430 && (x < 250 || x > 830));
   if (!preserveFrame) mask[y * s.width + x] = 255;
  }
  for (let y = s.region.top; y < s.titleEnd; y++) for (let x = 0; x < s.width; x++) {
   const p = (y * s.width + x) * 3;
   if (original[p] > 130 && original[p + 1] > 105 && original[p] > original[p + 2] * 2.5) {
    for (let yy = Math.max(0, y - 4); yy <= Math.min(s.height - 1, y + 4); yy++) for (let xx = Math.max(0, x - 4); xx <= Math.min(s.width - 1, x + 4); xx++) mask[yy * s.width + xx] = 0;
   }
  }
  const output = Buffer.from(original);
  for (let y = s.region.top; y < s.region.bottom; y++) for (let x = s.region.left; x < s.region.right; x++) {
   const i = y * s.width + x;
   if (!mask[i]) continue;
   const edge = Math.min(x - s.region.left, s.region.right - 1 - x, y - s.region.top, s.region.bottom - 1 - y);
   const a = Math.min(1, edge / 5);
   const p = i * 3;
   for (let c = 0; c < 3; c++) output[p + c] = Math.round(edit[p + c] * a + original[p + c] * (1 - a));
  }
  const name = `Steersman-Halloween-${s.type}-${s.width}x${s.height}-v5`;
  const png = path.join(root, '01-Instagram', name + '.png');
  await sharp(output, { raw: { width: s.width, height: s.height, channels: 3 } }).png().toFile(png);
  await sharp(png).jpeg({ quality: 97, chromaSubsampling: '4:4:4' }).toFile(path.join(root, '01-Instagram', name + '.jpg'));
  const final = await sharp(png).removeAlpha().raw().toBuffer();
  let outsideChanges = 0;
  for (let i = 0; i < mask.length; i++) if (!mask[i]) {
   const p = i * 3;
   if (final[p] !== original[p] || final[p + 1] !== original[p + 1] || final[p + 2] !== original[p + 2]) outsideChanges++;
  }
  if (outsideChanges) throw new Error('Unexpected change outside lower layout area');
  const meta = await sharp(png).metadata();
  if (meta.width !== s.width || meta.height !== s.height) throw new Error('Wrong dimensions');
  await sharp(mask, { raw: { width: s.width, height: s.height, channels: 1 } }).png().toFile(path.join(root, '02-Masters', s.type + '-Lower-Edit-Mask.png'));
  checks.push({ type: s.type, width: s.width, height: s.height, lowerInformationRegion: s.region, changedPixelsOutsideLowerEditMask: outsideChanges, originalFaceLogoAndHeadline: 'pixel-identical to v4 PNG', pngSHA256: crypto.createHash('sha256').update(fs.readFileSync(png)).digest('hex') });
 }
 fs.writeFileSync(path.join(root, 'VALIDATION.json'), JSON.stringify({ edits: ['Centered date above smaller time', 'Large yellow DJ left, Secret Treats awaiting.. right', 'Bình Thạnh Ward added to address'], checks }, null, 2));
 console.log(JSON.stringify(checks, null, 2));
})().catch(e => { console.error(e.message); process.exit(1); });

