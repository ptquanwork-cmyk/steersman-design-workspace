const fs=require('node:fs');
const path=require('node:path');
const crypto=require('node:crypto');
const sharp=require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root=__dirname;
const previous=path.join(root,'../Steersman-Halloween-Sponsor-Nine-Lives-2026-10-28');
const generated='C:/Users/quanp/.codex/generated_images/01a180d6-4152-7f63-ba1b-436ec913f695';
const specs=[
 {base:'Steersman-Halloween-Sponsor-Post-1080x1080',w:1080,h:1080,edit:'exec-b36a5749-bff4-4f42-b2e5-6407a3f48337.png',rect:[310,0,470,183],feather:[12,0,12,3]},
 {base:'Steersman-Halloween-Sponsor-Story-1080x1920',w:1080,h:1920,edit:'exec-898793a4-9e49-4ec8-99e6-08b461dd0e97.png',rect:[260,210,590,250],feather:[16,16,16,8]}
];
function hash(b){return crypto.createHash('sha256').update(b).digest('hex')}
async function sourceLogo(file,type){
 const {data,info}=await sharp(file).removeAlpha().raw().toBuffer({resolveWithObject:true});
 const rgba=Buffer.alloc(info.width*info.height*4);
 let x0=info.width,y0=info.height,x1=0,y1=0;
 for(let y=0;y<info.height;y++)for(let x=0;x<info.width;x++){
  const at=(y*info.width+x),i=at*3,o=at*4;
  const a=type==='white'?255-Math.round((data[i]+data[i+1]+data[i+2])/3):Math.max(0,Math.min(255,Math.round((data[i]-17)*255/238)));
  rgba[o]=255;rgba[o+1]=type==='white'?255:215;rgba[o+2]=type==='white'?255:64;rgba[o+3]=a;
  if(a>4){x0=Math.min(x0,x);y0=Math.min(y0,y);x1=Math.max(x1,x);y1=Math.max(y1,y)}
 }
 return sharp(rgba,{raw:{width:info.width,height:info.height,channels:4}}).extract({left:x0,top:y0,width:x1-x0+1,height:y1-y0+1}).png().toBuffer();
}
function clearLogoPlate(buffer,stride,rect){
 const [left,top,width,height]=rect;
 const samples=[[],[],[]];
 for(let y=top;y<top+height;y++)for(const x of [left-3,left+width+3]){
  const i=(y*stride+x)*3;
  if(buffer[i]+buffer[i+1]+buffer[i+2]<90)for(let c=0;c<3;c++)samples[c].push(buffer[i+c]);
 }
 const tone=samples.map(a=>a.sort((x,y)=>x-y)[Math.floor(a.length/2)]??8);
 for(let y=top;y<top+height;y++){
  for(let x=left;x<left+width;x++){
   const a=Math.min(1,(x-left)/3,(left+width-1-x)/3,(y-top)/3,(top+height-1-y)/3),i=(y*stride+x)*3;
   const grain=(((Math.imul(x,374761393)^Math.imul(y,668265263))>>>0)%5)-2;
   for(let c=0;c<3;c++){const bg=Math.max(0,tone[c]+grain);buffer[i+c]=Math.round(buffer[i+c]*(1-a)+bg*a)}
  }
 }
}
async function placeLogo(buffer,stride,source,left,top,height){
 const {data,info}=await sharp(source).resize({height,kernel:'lanczos3'}).ensureAlpha().raw().toBuffer({resolveWithObject:true});
 for(let y=0;y<info.height;y++)for(let x=0;x<info.width;x++){
  const at=(y*info.width+x)*4,to=((y+top)*stride+x+left)*3,a=data[at+3]/255;
  for(let c=0;c<3;c++)buffer[to+c]=Math.round(buffer[to+c]*(1-a)+data[at+c]*a);
 }
}
async function main(){
 for(const dir of ['01-Ready-to-post','02-ImageGen-Revisions','03-Sources'])fs.mkdirSync(path.join(root,dir),{recursive:true});
 fs.copyFileSync('C:/Users/quanp/AppData/Local/Temp/codex-clipboard-7f8ad138-302d-401c-9076-725de1d9ce04.png',path.join(root,'03-Sources','Nine-Lives-Lucky-Vodka-user-logo.png'));
 fs.copyFileSync(path.join(previous,'03-Sources','Official-Steersman-round-logo.png'),path.join(root,'03-Sources','Official-Steersman-round-logo.png'));
 const lucky=await sourceLogo(path.join(root,'03-Sources','Nine-Lives-Lucky-Vodka-user-logo.png'),'white');
 const steersman=await sourceLogo(path.join(root,'03-Sources','Official-Steersman-round-logo.png'),'yellow');
 fs.writeFileSync(path.join(root,'03-Sources','Nine-Lives-Lucky-Vodka-white-transparent.png'),lucky);
 fs.writeFileSync(path.join(root,'03-Sources','Steersman-yellow-transparent.png'),steersman);
 const checks=[];
 for(const s of specs){
  const before=await sharp(path.join(previous,'01-Ready-to-post',s.base+'.png')).removeAlpha().raw().toBuffer();
  const revisedPath=path.join(generated,s.edit);
  fs.copyFileSync(revisedPath,path.join(root,'02-ImageGen-Revisions',s.base+'.png'));
  const edit=await sharp(revisedPath).resize(s.w,s.h,{fit:'fill',kernel:'lanczos3'}).removeAlpha().raw().toBuffer();
  const output=Buffer.from(before),[left,top,width,height]=s.rect;
  const [fl,ft,fr,fb]=s.feather;
  for(let y=top;y<top+height;y++)for(let x=left;x<left+width;x++){
   const a=Math.min(1,fl?(x-left)/fl:1,ft?(y-top)/ft:1,fr?(left+width-1-x)/fr:1,fb?(top+height-1-y)/fb:1);
   const i=(y*s.w+x)*3;
   for(let c=0;c<3;c++)output[i+c]=Math.round(before[i+c]*(1-a)+edit[i+c]*a);
  }
  if(s.h===1080){
   clearLogoPlate(output,s.w,[346,22,164,160]);clearLogoPlate(output,s.w,[578,28,180,154]);
   await placeLogo(output,s.w,steersman,352,26,150);await placeLogo(output,s.w,lucky,581,29,150);
  }else{
   clearLogoPlate(output,s.w,[278,230,236,224]);clearLogoPlate(output,s.w,[575,246,252,206]);
   await placeLogo(output,s.w,steersman,288,232,216);await placeLogo(output,s.w,lucky,582,250,198);
  }
  const png=path.join(root,'01-Ready-to-post',s.base+'-v2.png');
  const jpg=path.join(root,'01-Ready-to-post',s.base+'-v2.jpg');
  await sharp(output,{raw:{width:s.w,height:s.h,channels:3}}).withIccProfile('srgb',{attach:true}).png({compressionLevel:9}).toFile(png);
  await sharp(png).jpeg({quality:97,chromaSubsampling:'4:4:4'}).withIccProfile('srgb',{attach:true}).toFile(jpg);
  const actual=await sharp(png).removeAlpha().raw().toBuffer();
  let changed=0,outside=0;
  for(let y=0;y<s.h;y++)for(let x=0;x<s.w;x++){
   const i=(y*s.w+x)*3;
   if(before[i]===actual[i]&&before[i+1]===actual[i+1]&&before[i+2]===actual[i+2])continue;
   changed++;
   if(x<left||x>=left+width||y<top||y>=top+height)outside++;
  }
  if(outside!==0)throw new Error('Changes outside authorized header rectangle');
  for(const file of [png,jpg]){
   const meta=await sharp(file).metadata();
   await sharp(file).raw().toBuffer();
   if(meta.width!==s.w||meta.height!==s.h)throw new Error('Wrong output dimensions');
  }
  checks.push({format:s.base,dimensions:[s.w,s.h],headerRect:s.rect,changedPixels:changed,changedPixelsOutsideHeader:outside,bodyPreservedExactly:true,pngSha256:hash(fs.readFileSync(png)),jpgSha256:hash(fs.readFileSync(jpg))});
 }
 fs.writeFileSync(path.join(root,'VALIDATION.json'),JSON.stringify({version:2,mode:'built-in image_gen + bounded header restoration',change:'Steersman x Nine Lives/Lucky Vodka brand lockup',sourceLogosUsedDirectly:true,checks},null,2));
 fs.writeFileSync(path.join(root,'README.txt'),'V2: Steersman x Nine Lives Lucky Vodka\n\nTwo logos added to the top of both approved sizes.\n1080x1080 square and 1080x1920 Story, PNG/JPG in sRGB.\nAll pixels outside the recorded header rectangles preserved exactly in PNG.\nImageGen revisions, supplied brand references and prompts included.\n');
 console.log(JSON.stringify(checks,null,2));
}
main().catch(e=>{console.error(e);process.exit(1)});

