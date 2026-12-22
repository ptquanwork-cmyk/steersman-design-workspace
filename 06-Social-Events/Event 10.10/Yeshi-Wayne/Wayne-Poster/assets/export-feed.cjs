const fs = require('fs');
const path = require('path');
const sharp = require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root = path.resolve(__dirname, '..');
const out = path.join(root, 'output');
const source = 'C:/Users/quanp/.codex/generated_images/01a110a0-0a7a-7e82-96ee-83f771e4471f/exec-bf8b847f-0089-4cd7-adca-e410bdab6a1d.png';
(async () => {
  fs.mkdirSync(out, {recursive:true});
  fs.copyFileSync(source,path.join(root,'assets','Wayne-generated-original.png'));
  const base = sharp(source).resize(1080,1350,{fit:'fill',kernel:'lanczos3'}).withMetadata({density:144});
  await base.clone().png().toFile(path.join(out,'Wayne-10.10-Feed-1080x1350.png'));
  await base.clone().jpeg({quality:98,chromaSubsampling:'4:4:4'}).toFile(path.join(out,'Wayne-10.10-Feed-1080x1350.jpg'));
  await sharp(source).resize(2160,2700,{fit:'fill',kernel:'lanczos3'}).withMetadata({density:300}).png().toFile(path.join(out,'Wayne-10.10-Feed-2160x2700.png'));
  const report=[];
  for(const f of fs.readdirSync(out).filter(f=>/\.(png|jpg)$/.test(f))) {
    const file=path.join(out,f), m=await sharp(file).metadata();
    await sharp(file).raw().toBuffer();
    if(m.width/m.height!==0.8) throw new Error('Invalid 4:5 aspect ratio: '+f);
    report.push({file:f,width:m.width,height:m.height,format:m.format,bytes:fs.statSync(file).size,decoded:true});
  }
  fs.writeFileSync(path.join(out,'export-check.json'),JSON.stringify({original:{width:1122,height:1402},largeExport:'2160x2700 is a resampled export, not additional native detail.',files:report},null,2));
  console.log(JSON.stringify(report,null,2));
})().catch(e=>{console.error(e);process.exit(1)});

