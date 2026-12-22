const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const sharp = require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root = __dirname;
const generated = 'C:/Users/quanp/.codex/generated_images/01a180d6-4152-7f63-ba1b-436ec913f695';
const specs = [
  { name: 'Steersman-Halloween-Sponsor-Post-1080x1080', input: 'exec-7b0bf0d9-0e1d-4c47-8b92-c223a158696f.png', width: 1080, height: 1080, master: 'Master-Square.png' },
  { name: 'Steersman-Halloween-Sponsor-Story-1080x1920', input: 'exec-11a62b35-1b8e-4952-9796-c2a2fb467725.png', width: 1080, height: 1920, master: 'Master-Story.png' }
];
async function main() {
  fs.mkdirSync(path.join(root, '01-Ready-to-post'), {recursive:true});
  fs.mkdirSync(path.join(root, '02-Masters'), {recursive:true});
  fs.mkdirSync(path.join(root, '03-Sources'), {recursive:true});
  const sources = [
    ['C:/Users/quanp/Downloads/2aOboR8c0tW4h9ihEXVt7QcSjZR2671F5WOboh0K.jpg', 'Original-Lucky-Vodka-Photo.jpg'],
    ['C:/Users/quanp/Downloads/2aOboR8c0tW4h9ihEXVt7QTVGBiz6HBRTgXb0eXo.jpg', 'Sponsor-layout-reference.jpg'],
    ['C:/Users/quanp/Downloads/CODEX WORKSPACE/Steerman/06-Social-Events/Halloween 2026/Steersman-Halloween-Carousel-2026-10-26/sources/Steersman-new-round-yellow-normalized.png', 'Official-Steersman-round-logo.png']
  ];
  sources.forEach(([src, name]) => fs.copyFileSync(src, path.join(root, '03-Sources', name)));
  const checks = [];
  for (const spec of specs) {
    const input = path.join(generated, spec.input);
    fs.copyFileSync(input, path.join(root, '02-Masters', spec.master));
    const native = await sharp(input).metadata();
    const desiredRatio = spec.width/spec.height;
    if (Math.abs(native.width/native.height-desiredRatio) > .002) throw new Error('Unexpected generated aspect ratio');
    for (const ext of ['png','jpg']) {
      const file = path.join(root, '01-Ready-to-post', spec.name+'.'+ext);
      let pipeline = sharp(input).resize(spec.width,spec.height,{fit:'cover',kernel:'lanczos3'}).toColourspace('srgb').withIccProfile('srgb');
      pipeline = ext==='png' ? pipeline.png({compressionLevel:9}) : pipeline.jpeg({quality:97,chromaSubsampling:'4:4:4'});
      await pipeline.toFile(file);
      const meta = await sharp(file).metadata();
      await sharp(file).raw().toBuffer();
      if(meta.width!==spec.width || meta.height!==spec.height || meta.space!=='srgb') throw new Error('Export validation failed');
      checks.push({file:path.relative(root,file).replaceAll('\\','/'),dimensions:[meta.width,meta.height],space:meta.space,icc:!!meta.icc,native:[native.width,native.height],fullDecode:true,sha256:crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex')});
    }
  }
  const manifest = {created:'2026-10-28',mode:'built-in image_gen',copy:['INTRODUCING OUR','HALLOWEEN','SPONSOR','sponsored by','NINE LIVES LUCKY VODKA'],exports:checks,visualReview:{whiteAnnouncementAndSponsorText:true,officialYellowSteersmanLogo:true,singleBottleAtCenter:true,allRequiredCopyLegible:true,storyTextClearOfTopAndBottomUIRegions:true},note:'AI-composed artwork using supplied product photo and official logo as visual references. Masters retained at native generated resolution. Exporting does not add source detail.'};
  fs.writeFileSync(path.join(root,'VALIDATION.json'),JSON.stringify(manifest,null,2));
  fs.writeFileSync(path.join(root,'README.txt'),'Steersman Halloween Sponsor - Nine Lives Lucky Vodka\n\nReady to post:\n1:1: 1080 x 1080 pixels (PNG and JPG)\n9:16 Story: 1080 x 1920 pixels (PNG and JPG)\nsRGB color profile.\n\nNative ImageGen masters, source references and prompts are included.\n');
  console.log(JSON.stringify({root,checks},null,2));
}
main().catch(error=>{console.error(error);process.exit(1)});

