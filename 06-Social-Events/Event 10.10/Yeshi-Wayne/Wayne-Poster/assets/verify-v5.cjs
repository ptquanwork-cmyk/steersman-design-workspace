const fs=require('fs'),path=require('path'),sharp=require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root=path.resolve(__dirname,'..'),d=path.join(root,'V5'),a=path.join(d,'assets');
(async()=>{
 const src=await sharp(path.join(root,'V4','Wayne-10.10-V4-Blue-Original-Bottles-1080x1350.png')).removeAlpha().raw().toBuffer();
 const dst=await sharp(path.join(d,'Wayne-10.10-V5-Original-Photography-1080x1350.png')).removeAlpha().raw().toBuffer();
 const mask=await sharp(path.join(a,'protected-menu-mask.png')).greyscale().raw().toBuffer();
 let header=0,footer=0,menus=0;
 for(let p=0;p<1080*1350;p++){const y=Math.floor(p/1080);let diff=false;for(let c=0;c<3;c++)if(src[p*3+c]!==dst[p*3+c])diff=true;if(diff){if(y<367)header++;if(y>=941)footer++;if(mask[p]>240)menus++;}}
 const photos=[];
 for(const key of ['main','left','right']){
  const original=await sharp(path.join(a,key+'-original.jpg')).removeAlpha().raw().toBuffer();
  const cutout=await sharp(path.join(a,key+'-cutout-original.png')).ensureAlpha().raw().toBuffer();
  let rgbChanges=0,labelOpaquePixels=0;
  for(let p=0;p<1920*2560;p++)if(cutout[p*4+3]>0){for(let c=0;c<3;c++)if(original[p*3+c]!==cutout[p*4+c])rgbChanges++;labelOpaquePixels++;}
  if(rgbChanges)throw Error('Original RGB altered in '+key);
  photos.push({subject:key,sourceRGBChanges:rgbChanges,visibleOriginalPixels:labelOpaquePixels});
 }
 const exports=[];
 for(const f of fs.readdirSync(d).filter(f=>f.endsWith('.png')||f.endsWith('.jpg'))){const m=await sharp(path.join(d,f)).metadata();await sharp(path.join(d,f)).raw().toBuffer();exports.push({file:f,width:m.width,height:m.height,decoded:true});}
 const report={headerPixelsChanged:header,footerPixelsChanged:footer,menuInteriorPixelsChanged:menus,photos,exports};
 if(header||footer||menus)throw Error('Protected artwork altered');
 fs.writeFileSync(path.join(d,'verification.json'),JSON.stringify(report,null,2));console.log(JSON.stringify(report,null,2));
})().catch(e=>{console.error(e);process.exit(1)});

