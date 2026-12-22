// Export generated masters to exact delivery dimensions; do not retouch artwork.
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const sharp = require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root = __dirname;
const inputs = [
  { name: 'Steersman-Halloween-Skull-Post-1080x1080', master: 'Post-Master.png', width: 1080, height: 1080 },
  { name: 'Steersman-Halloween-Skull-Story-1080x1920', master: 'Story-Master.png', width: 1080, height: 1920 }
];
(async () => {
  const records = [];
  for (const item of inputs) {
    const source = path.join(root, '02-Masters', item.master);
    const sourceMeta = await sharp(source).metadata();
    for (const ext of ['png', 'jpg']) {
      const file = path.join(root, '01-Instagram', item.name + '.' + ext);
      let pipeline = sharp(source).rotate().resize(item.width, item.height, { fit: 'contain', background: '#051C2C' }).flatten({ background: '#051C2C' }).toColourspace('srgb');
      pipeline = ext === 'png' ? pipeline.png({ compressionLevel: 9 }) : pipeline.jpeg({ quality: 96, chromaSubsampling: '4:4:4' });
      await pipeline.toFile(file);
      const meta = await sharp(file).metadata();
      if (meta.width !== item.width || meta.height !== item.height || meta.space !== 'srgb') throw new Error('Export validation failed: ' + file);
      records.push({ file: path.relative(root, file), width: meta.width, height: meta.height, format: meta.format, colourSpace: meta.space, sourceWidth: sourceMeta.width, sourceHeight: sourceMeta.height, bytes: fs.statSync(file).size, sha256: crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex') });
    }
  }
  fs.writeFileSync(path.join(root, 'VALIDATION.json'), JSON.stringify({ exportDimensionsPassed: true, encoding: 'sRGB', process: 'ImageGen artwork; proportional export with contain fit, no content cropping or retouching', files: records }, null, 2));
  console.log(JSON.stringify(records, null, 2));
})().catch(error => { console.error(error.message); process.exit(1); });

