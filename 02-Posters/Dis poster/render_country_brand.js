const path = require('path');
const fs = require('fs');
const sharp = require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root = __dirname;
const dir = path.join(root, 'output');
const prefix = process.argv[2] || 'Country-BBQ-x-Steersman_A4-brand-v4';
async function run() {
  const svg = fs.readFileSync(path.join(dir, `${prefix}-source.svg`));
  const full = path.join(dir, `${prefix}-bleed.png`);
  await sharp(svg).flatten({background:'#F5EBDD'}).withMetadata({density:300}).png().toFile(full);
  await sharp(full).extract({left:35,top:35,width:2481,height:3509}).withMetadata({density:300})
    .png().toFile(path.join(dir,'preview',`${prefix}-preview.png`));
  await sharp(full).resize({width:1400}).png().toFile(path.join(dir,'preview',`${prefix}-screen.png`));
  await sharp(fs.readFileSync(path.join(dir, `${prefix}-photography.svg`))).flatten({background:'#F5EBDD'})
    .withMetadata({density:300}).png().toFile(path.join(dir, `${prefix}-photography.png`));
  console.log(JSON.stringify({full,trim:[2481,3509],density:300}));
}
run().catch(e=>{console.error(e);process.exitCode=1;});
