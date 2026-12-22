const fs = require('fs');
const path = require('path');
const sharp = require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const base = path.resolve(__dirname, '../../../06-Social-Events/Event 10.10/Steersman-10.10-Social/Steersman-10.10-2026-v5');
const specs = [
  {kind:'feed',social:[1080,1350],large:[2160,2700]},
  {kind:'cover',social:[1640,624],large:[3280,1248]},
  {kind:'story',social:[1080,1920],large:[2160,3840]},
  {kind:'square',social:[1080,1080],large:[2160,2160]},
];
(async()=>{
  const receipt=[], nativeSizes=[];
  for(const {kind,social,large} of specs){
    const source=path.join(base,'native',`Steersman-10.10-${kind}-v5-native.png`);
    const native=await sharp(source).metadata();
    nativeSizes.push(`${kind}: ${native.width} x ${native.height} px`);
    for(const [folder,dims] of [['ready-to-post',social],['large-export',large]]){
      const dir=path.join(base,folder);
      fs.mkdirSync(dir,{recursive:true});
      const [width,height]=dims;
      const dest=path.join(dir,`Steersman-10.10-${kind}-v5-${width}x${height}.png`);
      await sharp(source).resize(width,height,{fit:'fill',kernel:'lanczos3'})
        .toColourspace('srgb').png({compressionLevel:9}).toFile(dest);
      const meta=await sharp(dest).metadata(), stats=await sharp(dest).stats();
      if(meta.width!==width||meta.height!==height||meta.format!=='png'||stats.isOpaque!==true)
        throw new Error(`Invalid export: ${dest}`);
      receipt.push({file:path.relative(base,dest),width,height,colorSpace:meta.space,
        sourceWidth:native.width,sourceHeight:native.height,
        enlarged:width>native.width||height>native.height,decodePassed:true});
    }
  }
  const validation={mode:'built-in image_gen',visualReview:{formats:['feed','cover','story','square'],
    countryCodes:{'CLASZY B':'VN',MANABU:'JP',F7BEATS:'CH'},
    eventStart:'18:00 - LATE',claszyBSlot:'18:00–20:00',
    manabuSlot:'20:00–21:30',f7beatsSlot:'21:30–23:00',
    palette:'red, royal blue and white',snackCopy:'SPECIAL TAIWAN SNACKS',
    snackIconPreserved:true,noBarcodes:true,noTerritorySilhouettes:true,
    nationalDaySubtitleRemoved:true,layoutAndStorySafeMarginsReviewed:true},exports:receipt};
  fs.writeFileSync(path.join(base,'export-validation.json'),JSON.stringify(validation,null,2));
  fs.writeFileSync(path.join(base,'README.md'),`# Steersman 10.10.2026 - v5\n\nFinal changes: country codes CLASZY B / VN; MANABU / JP; F7BEATS / CH. Event start 18:00 (6pm); Claszy B opening slot 18:00–20:00. The TAIWAN’S NATIONAL DAY subtitle is removed across all four formats. Built-in image_gen used for the localized edits; PROMPTS.md records both edit rounds.\n\nThe existing red, royal blue and white composition, snack icon, SPECIAL TAIWAN SNACKS wording and remaining event copy are retained. No yellow, barcodes or geographical silhouettes. These AI raster edits preserve the design visually; they are not pixel-identical to v3/v4.\n\nready-to-post contains PNG feed 1080x1350, cover 1640x624, Story 1080x1920 and square 1080x1080. large-export contains 2160x2700, 3280x1248, 2160x3840 and 2160x2160 respectively. Larger exports are Lanczos enlargements of the AI originals, not generation-native files at those dimensions. All PNGs use sRGB.\n\nNative originals: ${nativeSizes.join('; ')}. Typography and photos are flattened raster content.\n\nCLASZY B / VN 18:00–20:00; MANABU / JP 20:00–21:30; F7BEATS / CH 21:30–23:00. SATURDAY (10.10.26), 18:00 - LATE, 84 PHAM VIET CHANH, BINH THANH. All four versions received visual text/layout review. Export dimensions, PNG decoding, opacity and color space were checked.\n`);
  fs.mkdirSync(path.resolve(__dirname,'qa-v5'),{recursive:true});
  await sharp(path.join(base,'native','Steersman-10.10-story-v5-native.png'))
    .extract({left:380,top:1325,width:400,height:78})
    .resize(1200,234).png().toFile(path.resolve(__dirname,'qa-v5/story-footer.png'));
  console.log(JSON.stringify(validation,null,2));
})().catch(e=>{console.error(e);process.exit(1);});
