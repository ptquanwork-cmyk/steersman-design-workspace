const fs = require('node:fs');
const path = require('node:path');
const sharp = require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
sharp.cache({ memory: 96, files: 10, items: 30 });
sharp.concurrency(1);
const folder = path.resolve(__dirname, '../output/Hoppy-Monster-Standee-100x160cm-PRINT-2026-10-16');
const source = path.join(folder, '02-VECTOR-CUT/Hoppy-ARTWORK-1000x1600mm.svg');
(async () => {
  const preview = path.join(folder, '03-PREVIEWS/Hoppy-Front-Preview-2000x3200.png');
  await sharp(source, { density: 60, limitInputPixels: false }).resize(2000, 3200).png().toFile(preview);
  console.log('Preview ready', preview);
  const high = path.join(folder, '03-PREVIEWS/Hoppy-100x160cm-300dpi-RGBA.png');
  const svgPixels = fs.readFileSync(source, 'utf8').replace('width="1000mm" height="1600mm"', 'width="11811px" height="18898px"');
  await sharp(Buffer.from(svgPixels), { density: 72, limitInputPixels: false }).png({ compressionLevel: 9 }).toFile(high);
  const m = await sharp(high, { limitInputPixels: false }).metadata();
  if (m.width !== 11811 || m.height !== 18898 || !m.hasAlpha) throw new Error('High-res export dimensions/alpha mismatch');
  fs.writeFileSync(path.join(folder, '04-GUIDE/RASTER-VALIDATION.json'), JSON.stringify({ width: m.width, height: m.height, density: m.density, hasAlpha: m.hasAlpha, effectiveDpiAtFinishedSize: 300, source: 'Native SVG vectors, not enlarged mockup' }, null, 2));
  console.log('300 DPI pixel dimensions ready; pHYs tag is set during validation', { width: m.width, height: m.height, alpha: m.hasAlpha });
})().catch(e => { console.error(e); process.exit(1); });
