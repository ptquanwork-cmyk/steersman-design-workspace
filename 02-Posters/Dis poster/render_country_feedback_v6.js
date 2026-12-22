const fs = require('fs');
const path = require('path');
const sharp = require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const dir = path.join(__dirname, 'output', 'Country-BBQ-feedback-v6');
async function run() {
  for (const [name, width, height] of [
    ['Country-BBQ-x-Steersman_1080x1350-v6',1080,1350],
    ['Country-BBQ-x-Steersman_A5-v6',1748,2480],
    ['Country-BBQ-x-Steersman_A5-v6-bleed',1819,2551],
    ['Country-BBQ-x-Steersman_A5-v6-photography',1819,2551],
  ]) {
    const source = name.endsWith('photography') ? `${name}.svg` : `${name}-source.svg`;
    const output = path.join(dir,`${name}.png`);
    await sharp(fs.readFileSync(path.join(dir,source)))
      .flatten({background:'#F5EBDD'}).withMetadata({density:300}).png().toFile(output);
    const meta=await sharp(output).metadata();
    if(meta.width!==width || meta.height!==height || meta.density!==300) throw Error(`Bad export: ${name}`);
    console.log(JSON.stringify({name,width,height,dpi:meta.density}));
  }
  await sharp(path.join(dir,'Country-BBQ-x-Steersman_A5-v6.png')).resize({width:1100}).png()
    .toFile(path.join(dir,'Country-BBQ-x-Steersman_A5-v6-preview.png'));
}
run().catch(e=>{console.error(e);process.exitCode=1;});
