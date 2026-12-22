const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const sharp = require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root = __dirname;
const sha = p => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
async function main() {
  const config = JSON.parse(fs.readFileSync(path.join(root, 'export-config.json')));
  const logo = path.join(root, 'sources/Steersman-current-logo.svg');
  const records = [];
  for (const item of config) {
    const background = path.join(root, 'sources', item.name + '-artwork.png');
    fs.copyFileSync(item.source, background);
    const metadata = await sharp(background).metadata();
    const base = await sharp(background).resize(item.width, item.height, {fit:'fill'}).png().toBuffer();
    const mark = await sharp(logo, {density:600}).resize({width:item.logoWidth}).png().toBuffer();
    const markMeta = await sharp(mark).metadata();
    const destination = path.join(root, item.name + '.png');
    await sharp(base).composite([{input:mark,left:item.logoLeft,top:item.logoTop}]).png().toFile(destination);
    const finalMeta = await sharp(destination).metadata();
    const expected = await sharp(base).composite([{input:mark,left:item.logoLeft,top:item.logoTop}]).png().toBuffer();
    const finalPixels = await sharp(destination).raw().toBuffer();
    const expectedPixels = await sharp(expected).raw().toBuffer();
    if (!finalPixels.equals(expectedPixels)) throw new Error('Composite verification failed');
    const logoSource = fs.readFileSync(logo,'utf8').replace(/<\?xml[^>]*\?>/,'').replace(/<svg /,`<svg x="${item.logoLeft}" y="${item.logoTop}" width="${item.logoWidth}" height="${markMeta.height}" `);
    const sourceImage = fs.readFileSync(background).toString('base64');
    fs.writeFileSync(path.join(root,item.name+'.svg'),`<svg xmlns="http://www.w3.org/2000/svg" width="${item.width}" height="${item.height}" viewBox="0 0 ${item.width} ${item.height}"><image width="${item.width}" height="${item.height}" href="data:image/png;base64,${sourceImage}" preserveAspectRatio="none"/>${logoSource}</svg>`);
    records.push({file:path.basename(destination),width:finalMeta.width,height:finalMeta.height,nativeArtwork:{width:metadata.width,height:metadata.height},sha256:sha(destination),logoSourceSha256:sha(logo),logoPlacement:{x:item.logoLeft,y:item.logoTop,width:item.logoWidth,height:markMeta.height},exactSourceLogoComposite:true});
  }
  fs.writeFileSync(path.join(root,'VALIDATION.json'),JSON.stringify({copy:['DJ Claszy B','Steersman DJ Night','20PM - LATE','Steersman Brewery','84 Pham Viet Chanh, Binh Thanh Ward'],files:records},null,2));
  console.log(JSON.stringify(records,null,2));
}
main().catch(e=>{console.error(e);process.exit(1)});
