const fs=require('fs');
const path=require('path');
const crypto=require('crypto');
const sharp=require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root=path.resolve(__dirname,'..');
const generated='C:/Users/quanp/.codex/generated_images/01a110a0-0a7a-7e82-96ee-83f771e4471f/exec-49e8de82-756a-4d3a-b618-603f8ea9799b.png';
const out=path.join(root,'V2');
const maskSvg='<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1350"><defs><filter id="soft" x="-25%" y="-25%" width="150%" height="150%"><feGaussianBlur stdDeviation="3"/></filter></defs><path d="M466 638 Q514 655 563 638 Q600 619 617 626 L631 681 Q630 707 599 718 Q551 734 505 707 Q481 689 466 662 Z" fill="white" filter="url(#soft)"/></svg>';
async function build(w,h) {
 const name='Wayne-10.10-V2-'+w+'x'+h;
 const baseline=path.join(root,'V1','Wayne-10.10-V1-'+w+'x'+h+'.png');
 const original=await sharp(baseline).removeAlpha().raw().toBuffer();
 const edited=await sharp(generated).resize(w,h,{fit:'fill',kernel:'lanczos3'}).removeAlpha().raw().toBuffer();
 const mask=await sharp(Buffer.from(maskSvg)).resize(w,h,{fit:'fill'}).ensureAlpha().raw().toBuffer();
 const final=Buffer.from(original);
 let changed=0,changedOutside=0;let left=w,top=h,right=0,bottom=0;
 for(let p=0;p<w*h;p++) {
   const a=mask[p*4+3]/255;
   if(a===0) continue;
   let different=false;
   for(let c=0;c<3;c++){const i=p*3+c;final[i]=Math.round(original[i]*(1-a)+edited[i]*a);if(final[i]!==original[i])different=true;}
   if(different){changed++;const x=p%w,y=Math.floor(p/w);left=Math.min(left,x);top=Math.min(top,y);right=Math.max(right,x);bottom=Math.max(bottom,y);}
 }
 for(let p=0;p<w*h;p++) if(mask[p*4+3]===0) for(let c=0;c<3;c++) if(final[p*3+c]!==original[p*3+c]) changedOutside++;
 if(changedOutside!==0)throw new Error('Pixels outside edit region changed');
 await sharp(final,{raw:{width:w,height:h,channels:3}}).withMetadata({density:w===1080?144:300}).png().toFile(path.join(out,name+'.png'));
 if(w===1080)await sharp(final,{raw:{width:w,height:h,channels:3}}).jpeg({quality:98,chromaSubsampling:'4:4:4'}).toFile(path.join(out,name+'.jpg'));
 return {file:name+'.png',width:w,height:h,changedPixels:changed,changedOutsideMask:changedOutside,changedBounds:{left,top,right,bottom},decoded:true};
}
(async()=>{
fs.mkdirSync(out,{recursive:true});
fs.copyFileSync(generated,path.join(out,'Wayne-V2-ImageGen-retouch-original.png'));
const files=[await build(1080,1350),await build(2160,2700)];
const hash=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const preserved=hash(path.join(root,'V1','Wayne-10.10-V1-1080x1350.png'))===hash(path.join(root,'output','Wayne-10.10-Feed-1080x1350.png'));
if(!preserved)throw new Error('V1 changed');
const report={V1Preserved:true,method:'ImageGen under-chin retouch; feathered local skin region from generated result merged onto unchanged V1 pixels',files};
fs.writeFileSync(path.join(out,'verification.json'),JSON.stringify(report,null,2));
console.log(JSON.stringify(report,null,2));
})().catch(e=>{console.error(e);process.exit(1)});

