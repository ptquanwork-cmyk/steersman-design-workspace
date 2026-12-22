const fs = require('node:fs');
const path = require('node:path');
const sharp = require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
sharp.cache({memory:96,files:10,items:30}); sharp.concurrency(1);
const dir=path.resolve(__dirname,'../output/Hoppy-Monster-Standee-110x160cm-ORIGINAL-VECTOR-v2-2026-10-17');
const source=path.join(dir,'02-VECTOR-CUT/Hoppy-ARTWORK-1100x1600mm.svg');
(async()=>{
  await sharp(source,{density:60,limitInputPixels:false}).resize(2200,3200).png().toFile(path.join(dir,'03-PREVIEWS/Hoppy-Front-Preview-2200x3200.png'));
  console.log('Preview ready');
  const pixelSvg=fs.readFileSync(source,'utf8').replace('width="1100mm" height="1600mm"','width="12992px" height="18898px"');
  const high=path.join(dir,'03-PREVIEWS/Hoppy-110x160cm-300dpi-RGBA.png');
  await sharp(Buffer.from(pixelSvg),{density:72,limitInputPixels:false}).png({compressionLevel:9}).toFile(high);
  const meta=await sharp(high,{limitInputPixels:false}).metadata();
  if(meta.width!==12992||meta.height!==18898||!meta.hasAlpha)throw new Error('Wrong 300 dpi export');
  console.log('High-resolution RGBA ready',meta.width,meta.height);
})().catch(e=>{console.error(e);process.exit(1)});
