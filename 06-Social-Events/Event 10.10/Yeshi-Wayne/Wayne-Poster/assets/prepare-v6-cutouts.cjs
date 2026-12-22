const fs=require('fs'),path=require('path');
const sharp=require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root=path.resolve(__dirname,'..'),old=path.join(root,'V5/assets'),dir=path.join(root,'V6/assets');
(async()=>{
fs.mkdirSync(dir,{recursive:true});
const crops={};
for(const key of ['main','left','right']){
 const original=path.join(old,key+'-original.jpg');
 fs.copyFileSync(original,path.join(dir,key+'-original.jpg'));
 const source=path.join(old,key+'-cutout-original.png');
 const {info}=await sharp(source).trim({threshold:2}).png().toBuffer({resolveWithObject:true});
 crops[key]={left:-info.trimOffsetLeft,top:-info.trimOffsetTop,width:info.width,height:info.height};
 let alpha=await sharp(source).extractChannel(3).raw().toBuffer();
 if(key==='main'){
  // Exact original neckline, traced in the 1368 x 1824 source preview.
  const svg='<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="2560" viewBox="0 0 1368 1824"><path fill="white" d="M 690 772 L 703 778 Q 707 780 705 791 C 704 824 706 847 710 862 C 714 877 722 887 740 895 L 745 918 L 668 919 L 670 795 Z"/></svg>';
  const patch=await sharp(Buffer.from(svg)).ensureAlpha().extractChannel(3).raw().toBuffer();
  for(let p=0;p<alpha.length;p++)alpha[p]=Math.max(alpha[p],patch[p]);
 }
 // Smooth only the matte. Original photographic RGB is never filtered.
 const {data:smooth,info:maskInfo}=await sharp(alpha,{raw:{width:1920,height:2560,channels:1}}).median(7).blur(2.2).toColourspace('b-w').raw().toBuffer({resolveWithObject:true});
 if(maskInfo.channels!==1||smooth.length!==1920*2560)throw Error('Invalid matte channels');
 for(let p=0;p<smooth.length;p++)smooth[p]=Math.round(Math.max(0,Math.min(1,(smooth[p]-96)/64))*255);
 const rgb=await sharp(original).removeAlpha().raw().toBuffer(),rgba=Buffer.alloc(1920*2560*4);
 for(let p=0;p<smooth.length;p++){rgba[p*4]=rgb[p*3];rgba[p*4+1]=rgb[p*3+1];rgba[p*4+2]=rgb[p*3+2];rgba[p*4+3]=smooth[p];}
 await sharp(smooth,{raw:{width:1920,height:2560,channels:1}}).png().toFile(path.join(dir,key+'-final-mask.png'));
 await sharp(rgba,{raw:{width:1920,height:2560,channels:4}}).png().toFile(path.join(dir,key+'-cutout-original.png'));
 await sharp(rgba,{raw:{width:1920,height:2560,channels:4}}).extract(crops[key]).png().toFile(path.join(dir,key+'-cutout-trimmed.png'));
}
fs.writeFileSync(path.join(dir,'fixed-crops.json'),JSON.stringify(crops,null,2));
for(const f of ['generated-clean-background.png','protected-menu-mask.png','native-menu-signs.png'])fs.copyFileSync(path.join(old,f),path.join(dir,f));
console.log(crops);
})().catch(e=>{console.error(e);process.exit(1)});
