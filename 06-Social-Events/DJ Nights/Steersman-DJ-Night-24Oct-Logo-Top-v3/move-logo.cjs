const fs = require('fs');
const path = require('path');
const sharp = require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root = __dirname;
const previous = path.join(root,'../Steersman-DJ-Night-24Oct-Ref-v2');
async function move(name, old, destination) {
  const original = fs.readFileSync(path.join(previous,name+'.svg'),'utf8');
  const token = `<image x="${old[0]}" y="${old[1]}" width="${old[2]}" height="${old[2]}" href="data:image/svg+xml;base64,`;
  if(original.split(token).length!==2) throw Error('Expected exactly one logo layer');
  const replacement = `<image x="${destination[0]}" y="${destination[1]}" width="${old[2]}" height="${old[2]}" href="data:image/svg+xml;base64,`;
  const svg = original.replace(token,replacement);
  fs.writeFileSync(path.join(root,name+'.svg'),svg);
  const file = path.join(root,name+'.png');
  await sharp(Buffer.from(svg)).png().toFile(file);
  await sharp(file).jpeg({quality:97,chromaSubsampling:'4:4:4'}).toFile(path.join(root,name+'.jpg'));
  const before = await sharp(path.join(previous,name+'.png')).ensureAlpha().raw().toBuffer({resolveWithObject:true});
  const after = await sharp(file).ensureAlpha().raw().toBuffer();
  let changedPixels=0, outside=0;
  for(let y=0;y<before.info.height;y++) for(let x=0;x<before.info.width;x++) {
    const at=(y*before.info.width+x)*4;
    if(before.data.subarray(at,at+4).equals(after.subarray(at,at+4))) continue;
    changedPixels++;
    const inside = r => x>=r[0]-1 && x<=r[0]+old[2]+1 && y>=r[1]-1 && y<=r[1]+old[2]+1;
    if(!inside(old) && !inside(destination)) outside++;
  }
  if(outside) throw Error(`${outside} pixels changed outside logo regions`);
  return {file:name+'.png',oldLogo:old,newLogo:[...destination,old[2]],changedPixels,pixelsChangedOutsideLogoRegions:outside};
}
async function main() {
  const checks=[];
  checks.push(await move('Story-1080x1920',[870,253,150],[465,16]));
  checks.push(await move('Facebook-Event-Cover-1920x1005',[88,755,142],[889,16]));
  fs.writeFileSync(path.join(root,'LOGO-MOVE-VALIDATION.json'),JSON.stringify(checks,null,2));
  console.log(JSON.stringify(checks,null,2));
}
main().catch(e=>{console.error(e);process.exit(1)});
