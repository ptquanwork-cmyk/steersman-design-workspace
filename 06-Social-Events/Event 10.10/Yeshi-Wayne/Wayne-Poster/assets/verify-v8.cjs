const fs=require('fs'),path=require('path'),sharp=require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root=path.resolve(__dirname,'..'),dir=path.join(root,'V8'),a=path.join(dir,'assets');
const uri=f=>'data:image/png;base64,'+fs.readFileSync(f).toString('base64');
(async()=>{
const oldSVG=fs.readFileSync(path.join(root,'V7/Wayne-10.10-V7-Reference-Hero-Layers.svg'),'utf8');
let newSVG=fs.readFileSync(path.join(dir,'Wayne-10.10-V8-Light-and-Clarity-Layers.svg'),'utf8');
for(const key of ['left','right'])newSVG=newSVG.split(uri(path.join(a,key+'-cutout-brightened.png'))).join(uri(path.join(root,'V6/assets',key+'-cutout-trimmed.png')));
newSVG=newSVG.split(uri(path.join(a,'hero-cutout-trimmed.png'))).join(uri(path.join(root,'V7/assets/hero-cutout-trimmed.png')));
if(newSVG!==oldSVG)throw Error('Layout, graphics or source-layer geometry changed');
const mattes=[];
for(const [subject,oldFile,newFile] of [
['left','V6/assets/left-cutout-trimmed.png','V8/assets/left-cutout-brightened.png'],
['right','V6/assets/right-cutout-trimmed.png','V8/assets/right-cutout-brightened.png'],
['central','V7/assets/hero-with-original-bottles.png','V8/assets/hero-with-sharpened-bottles.png'],
['flying','V7/assets/flying-original-body.png','V8/assets/flying-body-sharpened.png'],
['hoppy','V7/assets/hoppy-original-body.png','V8/assets/hoppy-body-sharpened.png']]){
const old=await sharp(path.join(root,oldFile)).ensureAlpha().raw().toBuffer(),now=await sharp(path.join(root,newFile)).ensureAlpha().raw().toBuffer();
if(old.length!==now.length)throw Error('Image dimensions changed');
let alphaChanges=0;for(let p=0;p<old.length/4;p++)if(old[p*4+3]!==now[p*4+3])alphaChanges++;
if(alphaChanges)throw Error('Cutout shape or outline changed');
mattes.push({subject,alphaPixelsChanged:alphaChanges});
}
const oldHero=await sharp(path.join(root,'V7/assets/hero-with-original-bottles.png')).ensureAlpha().raw().toBuffer();
const newHero=await sharp(path.join(a,'hero-with-sharpened-bottles.png')).ensureAlpha().raw().toBuffer();
const ref=await sharp(path.join(root,'V7/assets/reference-hero-without-labels.png')).ensureAlpha().raw().toBuffer();
let opaqueReferenceRGBChanges=0,faceRGBChanges=0;
for(let y=0;y<1040;y++)for(let x=0;x<1180;x++){
const p=y*1180+x,q=(y+820)*2160+x+540;
if(ref[p*4+3]===255)for(let c=0;c<3;c++)if(oldHero[q*4+c]!==newHero[q*4+c])opaqueReferenceRGBChanges++;
}
for(let y=856;y<1358;y++)for(let x=790;x<1246;x++){
const q=y*2160+x;for(let c=0;c<3;c++)if(oldHero[q*4+c]!==newHero[q*4+c])faceRGBChanges++;
}
if(faceRGBChanges||opaqueReferenceRGBChanges)throw Error('Central portrait, hands or shirt altered');
const original=await sharp(path.join(root,'V7/Wayne-10.10-V7-Reference-Hero-1080x1350.png')).removeAlpha().raw().toBuffer();
const result=await sharp(path.join(dir,'Wayne-10.10-V8-Light-and-Clarity-1080x1350.png')).removeAlpha().raw().toBuffer();
const menu=await sharp(path.join(root,'V6/assets/protected-menu-mask.png')).toColourspace('b-w').raw().toBuffer();
let outside=0,menus=0,changed=0;
for(let p=0;p<1080*1350;p++){
let diff=false;for(let c=0;c<3;c++)if(original[p*3+c]!==result[p*3+c])diff=true;
if(!diff)continue;changed++;
const y=Math.floor(p/1080);if(y<367||y>=916)outside++;if(menu[p]>240)menus++;
}
if(outside||menus)throw Error('Header, footer or menu artwork altered');
const exports=[];for(const f of fs.readdirSync(dir).filter(f=>/\.(png|jpg)$/.test(f))){const m=await sharp(path.join(dir,f)).metadata();await sharp(path.join(dir,f)).raw().toBuffer();exports.push({file:f,width:m.width,height:m.height,decoded:true});}
const report={sourceSceneAndGeometryUnchanged:true,cutoutMattes:mattes,centralFaceRGBChanges:faceRGBChanges,opaqueCentralPortraitRGBChanges:opaqueReferenceRGBChanges,headerFooterPixelsChanged:outside,menuInteriorPixelsChanged:menus,compositePixelsAdjusted:changed,newGenerationUsed:false,exports};
fs.writeFileSync(path.join(dir,'verification.json'),JSON.stringify(report,null,2));console.log(JSON.stringify(report,null,2));
})().catch(e=>{console.error(e);process.exit(1)});
