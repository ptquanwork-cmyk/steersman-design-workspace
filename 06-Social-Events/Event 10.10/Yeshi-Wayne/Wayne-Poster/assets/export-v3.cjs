const fs=require('fs');
const path=require('path');
const sharp=require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root=path.resolve(__dirname,'..'), out=path.join(root,'V3');
const generated='C:/Users/quanp/.codex/generated_images/01a110a0-0a7a-7e82-96ee-83f771e4471f/exec-2aa16c1e-141a-462a-8212-d40d0bf00554.png';
function smooth(a,b,v){const t=Math.max(0,Math.min(1,(v-a)/(b-a)));return t*t*(3-2*t);}
function region(x,y){
 return (x>=271&&x<=834&&y>=435&&y<=915) ||
        (x>=23&&x<=346&&y>=374&&y<=705) ||
        (x>=800&&x<=1035&&y>=433&&y<=700);
}
function skin(r,g,b){
 const max=Math.max(r,g,b),min=Math.min(r,g,b),d=max-min;
 if(!d||max!==r)return 0;
 const hue=60*(g-b)/d,sat=d/max;
 return (1-smooth(33,39,hue))*smooth(.04,.08,sat)*(1-smooth(.72,.85,sat))*smooth(90,130,max);
}
async function build(w,h){
 const baseline=path.join(root,'V2','Wayne-10.10-V2-'+w+'x'+h+'.png');
 const original=await sharp(baseline).removeAlpha().raw().toBuffer();
 const edited=await sharp(generated).resize(w,h,{fit:'fill',kernel:'lanczos3'}).removeAlpha().raw().toBuffer();
 const mask=Buffer.alloc(w*h);
 for(let p=0;p<w*h;p++){
   const x=p%w,y=Math.floor(p/w),nx=x*1080/w,ny=y*1350/h,i=p*3;
   if(region(nx,ny))mask[p]=Math.round(skin(original[i],original[i+1],original[i+2])*255);
 }
 // Restrict the ImageGen retouch to selected exposed skin, preserving the baseline elsewhere.
 const final=Buffer.from(original);let changed=0,protectedChanges=0;
 for(let p=0;p<w*h;p++){
  const a=mask[p]/255;if(!a)continue;let diff=false;
  for(let c=0;c<3;c++){const i=p*3+c;final[i]=Math.round(original[i]*(1-a)+edited[i]*a);if(final[i]!==original[i])diff=true;}
  if(diff)changed++;
 }
 for(let p=0;p<w*h;p++)if(!mask[p])for(let c=0;c<3;c++)if(final[p*3+c]!==original[p*3+c])protectedChanges++;
 if(protectedChanges)throw new Error('Protected pixels changed');
 const name='Wayne-10.10-V3-'+w+'x'+h;
 await sharp(final,{raw:{width:w,height:h,channels:3}}).withMetadata({density:w===1080?144:300}).png().toFile(path.join(out,name+'.png'));
 if(w===1080)await sharp(final,{raw:{width:w,height:h,channels:3}}).jpeg({quality:98,chromaSubsampling:'4:4:4'}).toFile(path.join(out,name+'.jpg'));
 await sharp(path.join(out,name+'.png')).raw().toBuffer();
 return {file:name+'.png',width:w,height:h,changedPixels:changed,changesOutsideSelectedSkin:protectedChanges,decoded:true};
}
(async()=>{
 fs.mkdirSync(out,{recursive:true});fs.copyFileSync(generated,path.join(out,'Wayne-V3-ImageGen-original.png'));
 const files=[await build(1080,1350),await build(2160,2700)];
 fs.writeFileSync(path.join(out,'verification.json'),JSON.stringify({basis:'V2',edit:'Built-in ImageGen complexion brightening, composited only onto exposed skin selected from V2; V1 and V2 preserved.',files},null,2));
 console.log(JSON.stringify(files,null,2));
})().catch(e=>{console.error(e);process.exit(1)});
