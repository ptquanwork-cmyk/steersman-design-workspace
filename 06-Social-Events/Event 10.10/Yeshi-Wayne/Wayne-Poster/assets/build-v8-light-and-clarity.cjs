const fs=require('fs'),path=require('path'),sharp=require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root=path.resolve(__dirname,'..'),dir=path.join(root,'V8'),a=path.join(dir,'assets');
const uri=b=>'data:image/png;base64,'+b.toString('base64');
const sharpening={sigma:1.0,m1:0.8,m2:2.6,x1:2,y2:12,y3:12};
async function changeRGB(source,destination,kind){
const {data:rgba,info}=await sharp(source).ensureAlpha().raw().toBuffer({resolveWithObject:true});
const out=Buffer.from(rgba),count=info.width*info.height;
if(kind==='light'){
for(let p=0;p<count;p++)for(let c=0;c<3;c++)out[p*4+c]=Math.min(255,Math.round(rgba[p*4+c]*1.06+1));
}else{
const rgb=await sharp(source).removeAlpha().sharpen(sharpening).raw().toBuffer();
for(let p=0;p<count;p++)for(let c=0;c<3;c++)out[p*4+c]=rgb[p*3+c];
}
await sharp(out,{raw:{width:info.width,height:info.height,channels:4}}).png().toFile(destination);
return {rgbaBefore:rgba,rgbaAfter:out,width:info.width,height:info.height};
}
(async()=>{
fs.mkdirSync(a,{recursive:true});
let svg=fs.readFileSync(path.join(root,'V7/Wayne-10.10-V7-Reference-Hero-Layers.svg'),'utf8');
const report=[];
for(const key of ['left','right']){
const source=path.join(root,'V6/assets',key+'-cutout-trimmed.png'),dest=path.join(a,key+'-cutout-brightened.png');
const data=await changeRGB(source,dest,'light');
const before=uri(fs.readFileSync(source)),after=uri(fs.readFileSync(dest));
if(svg.split(before).length!==3)throw Error('Expected exactly two side-image instances');
svg=svg.split(before).join(after);
report.push({subject:key,brightnessGain:1.06,brightnessOffset:1,alphaUnchanged:true,width:data.width,height:data.height});
}
let heroSVG=fs.readFileSync(path.join(root,'V7/assets/hero-composite-source.svg'),'utf8');
for(const key of ['flying','hoppy']){
const source=path.join(root,'V7/assets',key+'-original-body.png'),dest=path.join(a,key+'-body-sharpened.png');
await changeRGB(source,dest,'sharpen');
heroSVG=heroSVG.replace(uri(fs.readFileSync(source)),uri(fs.readFileSync(dest)));
}
let hero=await sharp(Buffer.from(heroSVG)).png().toBuffer();
const oldHero=await sharp(path.join(root,'V7/assets/hero-with-original-bottles.png')).ensureAlpha().raw().toBuffer();
const newHero=await sharp(hero).ensureAlpha().raw().toBuffer();
// Keep the approved transparency byte-for-byte, including the smooth outline.
for(let p=0;p<2160*2700;p++)newHero[p*4+3]=oldHero[p*4+3];
hero=await sharp(newHero,{raw:{width:2160,height:2700,channels:4}}).png().toBuffer();
fs.writeFileSync(path.join(a,'hero-with-sharpened-bottles.png'),hero);
const oldCheck=JSON.parse(fs.readFileSync(path.join(root,'V7/source-and-layout-check.json'),'utf8'));
const trim=oldCheck.trim;
const cropped=await sharp(hero).extract(trim).png().toBuffer();
fs.writeFileSync(path.join(a,'hero-cutout-trimmed.png'),cropped);
const beforeHero=uri(fs.readFileSync(path.join(root,'V7/assets/hero-cutout-trimmed.png')));
if(svg.split(beforeHero).length!==3)throw Error('Expected two hero-image instances');
svg=svg.split(beforeHero).join(uri(cropped));
fs.writeFileSync(path.join(dir,'Wayne-10.10-V8-Light-and-Clarity-Layers.svg'),svg);
fs.writeFileSync(path.join(a,'hero-composite-source.svg'),heroSVG);
fs.writeFileSync(path.join(dir,'adjustments.json'),JSON.stringify({basis:'V7',sideBrightness:report,bottleSharpening:sharpening,unchangedAlpha:true,unchangedGeometry:true,newGenerationUsed:false},null,2));
for(const scale of [1,2]){
const name='Wayne-10.10-V8-Light-and-Clarity-'+1080*scale+'x'+1350*scale;
const rendered=await sharp(Buffer.from(svg),{density:72*scale}).png().toBuffer();
await sharp(rendered).withMetadata({density:scale===1?144:300}).png().toFile(path.join(dir,name+'.png'));
if(scale===1)await sharp(rendered).jpeg({quality:98,chromaSubsampling:'4:4:4'}).toFile(path.join(dir,name+'.jpg'));
console.log('Saved '+name);
if(process.argv.includes('--preview'))break;
}
})().catch(e=>{console.error(e);process.exit(1)});
