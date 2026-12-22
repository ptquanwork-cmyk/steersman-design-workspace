const fs = require('node:fs');
const path = require('node:path');
const sharp = require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const specs = [
 {type:'Post',w:1080,h:1080,top:250,bottom:997,left:100,right:980},
 {type:'Story',w:1080,h:1920,top:405,bottom:1680,left:100,right:980}
];
(async()=>{
 const checks=[];
 for(const s of specs.filter(s=>!process.argv[2]||s.type===process.argv[2])){
  const original=await sharp(path.join(__dirname,'02-Masters',s.type+'-Approved-v6.png')).removeAlpha().raw().toBuffer();
  const edit=await sharp(path.join(__dirname,'02-Masters',s.type+'-Layout-Edit.png')).resize(s.w,s.h,{fit:'fill'}).removeAlpha().raw().toBuffer();
  const mask=Buffer.alloc(s.w*s.h);
  for(let y=s.top;y<s.bottom;y++)for(let x=s.left;x<s.right;x++)mask[y*s.w+x]=255;
  const creamMap=Buffer.alloc(s.w*s.h),frameMap=Buffer.alloc(s.w*s.h);
  for(let y=0;y<s.h;y++)for(let x=0;x<s.w;x++){
   const p=(y*s.w+x)*3,r=original[p],g=original[p+1],b=original[p+2];
   if(r>150&&g>150&&b>120)creamMap[y*s.w+x]=1;
  }
  const visited=Buffer.alloc(s.w*s.h);
  for(let i=0;i<creamMap.length;i++)if(creamMap[i]&&!visited[i]){
   const component=[i];visited[i]=1;
   for(let q=0;q<component.length;q++){
    const v=component[q],x=v%s.w,y=Math.floor(v/s.w);
    for(const n of [x>0?v-1:-1,x<s.w-1?v+1:-1,y>0?v-s.w:-1,y<s.h-1?v+s.w:-1])if(n>=0&&creamMap[n]&&!visited[n]){visited[n]=1;component.push(n);}
   }
   const touchesFrame=component.some(v=>v%s.w<250||v%s.w>830||Math.floor(v/s.w)>s.h*0.9);
   if(component.length>2000&&touchesFrame)for(const v of component)frameMap[v]=1;
  }
  for(let y=s.top-10;y<s.bottom+10;y++)for(let x=s.left-10;x<s.right+10;x++){
   const p=(y*s.w+x)*3, r=original[p],g=original[p+1],b=original[p+2];
   const green=g>80&&g>r*1.5&&g>b*1.6;
   const cream=frameMap[y*s.w+x];
   if(green||cream)for(let yy=Math.max(0,y-8);yy<=Math.min(s.h-1,y+8);yy++)for(let xx=Math.max(0,x-8);xx<=Math.min(s.w-1,x+8);xx++)mask[yy*s.w+xx]=0;
  }
  let output=Buffer.from(original);
  for(let y=s.top;y<s.bottom;y++)for(let x=s.left;x<s.right;x++){
   const i=y*s.w+x;if(!mask[i])continue;
   const edge=Math.min(x-s.left,s.right-1-x,y-s.top,s.bottom-1-y),a=Math.min(1,edge/7),p=i*3;
   for(let c=0;c<3;c++)output[p+c]=Math.round(edit[p+c]*a+original[p+c]*(1-a));
  }
  const logoWidth=s.type==='Post'?450:500;
  const logoTop=s.type==='Post'?266:439;
  const logo=await sharp(path.join(__dirname,'03-Original-Assets','Steersman-Original.svg'),{density:300}).resize({width:logoWidth}).png().toBuffer();
  output=await sharp(output,{raw:{width:s.w,height:s.h,channels:3}}).composite([{input:logo,left:Math.round((s.w-logoWidth)/2),top:logoTop}]).removeAlpha().raw().toBuffer();
  const name=`Steersman-Halloween-${s.type}-${s.w}x${s.h}-v7`;
  const png=path.join(__dirname,'01-Instagram',name+'.png');
  await sharp(output,{raw:{width:s.w,height:s.h,channels:3}}).png().toFile(png);
  await sharp(png).jpeg({quality:97,chromaSubsampling:'4:4:4'}).toFile(path.join(__dirname,'01-Instagram',name+'.jpg'));
  await sharp(mask,{raw:{width:s.w,height:s.h,channels:1}}).png().toFile(path.join(__dirname,'02-Masters',s.type+'-Edit-Mask.png'));
  const final=await sharp(png).removeAlpha().raw().toBuffer();let outside=0;
  for(let i=0;i<mask.length;i++)if(!mask[i]&&(final[i*3]!==original[i*3]||final[i*3+1]!==original[i*3+1]||final[i*3+2]!==original[i*3+2]))outside++;
  if(outside)throw new Error('Changed outside edit area');
  checks.push({type:s.type,width:s.w,height:s.h,changedPixelsOutsideEditMask:outside,originalLogoSVGUsed:true,logoWidth,logoTop,originalUpperFacePixelsPreserved:true});
 }
 fs.writeFileSync(path.join(__dirname,'VALIDATION.json'),JSON.stringify({checks},null,2));console.log(JSON.stringify(checks));
})().catch(e=>{console.error(e);process.exit(1)});

