const fs = require('node:fs');
const path = require('node:path');
const { Resvg } = require('./hoppy-render-runtime/node_modules/@resvg/resvg-js');
const dir=path.resolve(__dirname,'../output/Hoppy-Monster-Standee-110x160cm-SHADOW-v6-2026-10-19');
const source=path.join(dir,'02-VECTOR-CUT/Hoppy-ARTWORK-1100x1600mm.svg');
(async()=>{
  const svg=fs.readFileSync(source,'utf8');
  const smallSvg=svg.replace('width="1100mm" height="1600mm"','width="2200px" height="3200px"');
  fs.writeFileSync(path.join(dir,'03-PREVIEWS/Hoppy-Front-Preview-2200x3200.png'),new Resvg(smallSvg).render().asPng());
  console.log('Preview ready');
  const pixelSvg=fs.readFileSync(source,'utf8').replace('width="1100mm" height="1600mm"','width="12992px" height="18898px"');
  const high=path.join(dir,'03-PREVIEWS/Hoppy-110x160cm-300dpi-RGBA.png');
  fs.writeFileSync(high,new Resvg(pixelSvg).render().asPng());
  const ihdr=fs.readFileSync(high).subarray(16,26);
  if(ihdr.readUInt32BE(0)!==12992||ihdr.readUInt32BE(4)!==18898||ihdr[9]!==6)throw new Error('Wrong 300 dpi RGBA export');
  console.log('High-resolution RGBA ready',12992,18898);
})().catch(e=>{console.error(e);process.exit(1)});




