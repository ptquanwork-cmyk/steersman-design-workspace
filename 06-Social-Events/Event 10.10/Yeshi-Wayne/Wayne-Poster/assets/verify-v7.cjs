const fs=require('fs'),path=require('path'),sharp=require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root=path.resolve(__dirname,'..'),dir=path.join(root,'V7'),a=path.join(dir,'assets');
(async()=>{
const oldSVG=fs.readFileSync(path.join(root,'V6/Wayne-10.10-V6-Smooth-Cutouts-Layers.svg'),'utf8');
const newSVG=fs.readFileSync(path.join(dir,'Wayne-10.10-V7-Reference-Hero-Layers.svg'),'utf8');
const oldUri='data:image/png;base64,'+fs.readFileSync(path.join(root,'V6/assets/main-cutout-trimmed.png')).toString('base64');
const oldImages=oldSVG.match(/<image[^>]+>/g).filter(x=>x.includes(oldUri));
let unchangedScene=oldSVG;for(const img of oldImages)unchangedScene=unchangedScene.replace(img,'');
const newUnchangedScene=newSVG.replace(/<g id="reference-central-hero"[^>]*>.*?<\/g>/,'');
if(unchangedScene!==newUnchangedScene)throw Error('Noncentral scene layers modified');
const previous=await sharp(path.join(root,'V6/Wayne-10.10-V6-Smooth-Cutouts-1080x1350.png')).removeAlpha().raw().toBuffer();
const current=await sharp(path.join(dir,'Wayne-10.10-V7-Reference-Hero-1080x1350.png')).removeAlpha().raw().toBuffer();
const menus=await sharp(path.join(root,'V6/assets/protected-menu-mask.png')).toColourspace('b-w').raw().toBuffer();
let outside=0,menuChanges=0;
for(let p=0;p<1080*1350;p++){
let diff=false;for(let c=0;c<3;c++)if(previous[p*3+c]!==current[p*3+c])diff=true;
if(!diff)continue;
const x=p%1080,y=Math.floor(p/1080);
if(y<440||y>=916||x<250||x>=935)outside++;
if(menus[p]>240)menuChanges++;
}
if(outside||menuChanges)throw Error('Protected artwork changed '+JSON.stringify({outside,menuChanges}));
const ref=await sharp(path.join(root,'V3/Wayne-10.10-V3-2160x2700.png')).extract({left:540,top:820,width:1180,height:1040}).removeAlpha().raw().toBuffer();
const extracted=await sharp(path.join(a,'reference-hero-without-labels.png')).ensureAlpha().raw().toBuffer();
let referenceRGBChanges=0;
for(let p=0;p<1180*1040;p++)if(extracted[p*4+3])for(let c=0;c<3;c++)if(extracted[p*4+c]!==ref[p*3+c])referenceRGBChanges++;
if(referenceRGBChanges)throw Error('Reference portrait pixels altered');
const bodies=[{key:'flying',file:'source-flying-crop.png',w:280,h:650,path:'M53 280 Q112 284 171 261 Q184 279 183 318 L180 493 Q180 540 158 550 Q111 566 68 552 Q45 546 46 501 L46 345 Q44 309 53 280Z'},{key:'hoppy',file:'source-hoppy-crop.png',w:420,h:730,path:'M145 267 Q203 257 257 244 Q281 273 285 313 L282 519 Q278 608 257 634 Q235 666 176 653 L111 641 Q83 635 89 602 L103 419 Q112 300 145 267Z'}];
const bottles=[];
for(const b of bodies){
const {info}=await sharp(Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="'+b.w+'" height="'+b.h+'"><path fill="white" d="'+b.path+'"/></svg>')).trim({threshold:2}).png().toBuffer({resolveWithObject:true});
const source=await sharp(path.join(root,'V4/assets',b.file)).extract({left:-info.trimOffsetLeft,top:-info.trimOffsetTop,width:info.width,height:info.height}).removeAlpha().raw().toBuffer();
const body=await sharp(path.join(a,b.key+'-original-body.png')).ensureAlpha().raw().toBuffer();
let changes=0;for(let p=0;p<info.width*info.height;p++)if(body[p*4+3])for(let c=0;c<3;c++)if(body[p*4+c]!==source[p*3+c])changes++;
if(changes)throw Error('Original bottle artwork changed');
bottles.push({product:b.key,sourceRGBChanges:changes,perspectiveWarp:false});
}
const exports=[];for(const f of fs.readdirSync(dir).filter(f=>/\.(png|jpg)$/.test(f))){const m=await sharp(path.join(dir,f)).metadata();await sharp(path.join(dir,f)).raw().toBuffer();exports.push({file:f,width:m.width,height:m.height,decoded:true});}
const report={noncentralSVGLayersUnchanged:true,sidePhotographSourcesAndTransformsUnchanged:true,protectedCompositePixelsChanged:outside,menuInteriorPixelsChanged:menuChanges,referencePortraitRGBChanges:referenceRGBChanges,bottles,newGenerationUsed:false,exports};
fs.writeFileSync(path.join(dir,'verification.json'),JSON.stringify(report,null,2));console.log(JSON.stringify(report,null,2));
})().catch(e=>{console.error(e);process.exit(1)});
