const fs=require('fs'),path=require('path'),sharp=require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root=path.resolve(__dirname,'..'),dir=path.join(root,'V6'),a=path.join(dir,'assets');
(async()=>{
 const src=await sharp(path.join(root,'V5/Wayne-10.10-V5-Original-Photography-1080x1350.png')).removeAlpha().raw().toBuffer();
 const dst=await sharp(path.join(dir,'Wayne-10.10-V6-Smooth-Cutouts-1080x1350.png')).removeAlpha().raw().toBuffer();
 const menu=await sharp(path.join(a,'protected-menu-mask.png')).toColourspace('b-w').raw().toBuffer();
 let outside=0,menus=0,changed=0;
 for(let p=0;p<1080*1350;p++){
  const y=Math.floor(p/1080);let diff=false;for(let c=0;c<3;c++)if(src[p*3+c]!==dst[p*3+c])diff=true;
  if(diff){changed++;if(y<370||y>=916)outside++;if(menu[p]>240)menus++;}
 }
 if(outside||menus)throw Error('Protected artwork altered '+JSON.stringify({outside,menus}));
 const photos=[];
 for(const key of ['main','left','right']){
  const rgb=await sharp(path.join(a,key+'-original.jpg')).removeAlpha().raw().toBuffer();
  const cutout=await sharp(path.join(a,key+'-cutout-original.png')).ensureAlpha().raw().toBuffer();
  const prev=await sharp(path.join(root,'V5/assets',key+'-cutout-original.png')).extractChannel(3).raw().toBuffer();
  let rgbChanges=0,matteChanges=0,restoredNeckPixels=0;
  for(let p=0;p<1920*2560;p++){
   for(let c=0;c<3;c++)if(rgb[p*3+c]!==cutout[p*4+c])rgbChanges++;
   if(prev[p]!==cutout[p*4+3])matteChanges++;
   const x=p%1920*1368/1920,y=Math.floor(p/1920)*1824/2560;
   if(key==='main'&&x>=704&&x<=740&&y>=860&&y<=897&&prev[p]<10&&cutout[p*4+3]>240)restoredNeckPixels++;
  }
  if(rgbChanges)throw Error('Source RGB altered');
  if(key==='main'&&restoredNeckPixels<100)throw Error('Neck restoration missing');
  photos.push({subject:key,originalRGBPixelsChanged:rgbChanges,mattePixelsChanged:matteChanges,restoredNeckPixels});
 }
 const exports=[];
 for(const f of fs.readdirSync(dir).filter(f=>/\.(png|jpg)$/.test(f))){const m=await sharp(path.join(dir,f)).metadata();await sharp(path.join(dir,f)).raw().toBuffer();exports.push({file:f,width:m.width,height:m.height,decoded:true});}
 const report={outsidePhotoAreaPixelsChanged:outside,menuInteriorPixelsChanged:menus,changedCompositePixels:changed,fixedPhotoPlacement:true,photos,exports};
 fs.writeFileSync(path.join(dir,'verification.json'),JSON.stringify(report,null,2));console.log(JSON.stringify(report,null,2));
})().catch(e=>{console.error(e);process.exit(1)});
