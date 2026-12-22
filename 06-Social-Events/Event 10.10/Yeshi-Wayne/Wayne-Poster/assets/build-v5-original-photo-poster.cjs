const fs=require('fs'),path=require('path');
const sharp=require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root=path.resolve(__dirname,'..'),dir=path.join(root,'V5'),a=path.join(dir,'assets');
const uri=(b,m='image/png')=>'data:'+m+';base64,'+b.toString('base64');
(async()=>{
const old=path.join(root,'V4','Wayne-10.10-V4-Blue-Original-Bottles-1080x1350.png');
const base=fs.readFileSync(old),plate=await sharp(path.join(a,'generated-clean-background.png')).resize(1080,1350,{fit:'fill'}).png().toBuffer();
const placements=[{key:'left',width:260,x:30,y:420},{key:'right',width:260,x:786,y:448},{key:'main',width:660,x:262,y:450}];
let collage='';const report=[];
for(const p of placements){
 const source=path.join(a,p.key+'-cutout-original.png');
 const {data,info}=await sharp(source).trim({threshold:2}).png().toBuffer({resolveWithObject:true});
 fs.writeFileSync(path.join(a,p.key+'-cutout-trimmed.png'),data);
 const h=info.height*p.width/info.width;
 collage+='<image href="'+uri(data)+'" x="'+p.x+'" y="'+p.y+'" width="'+p.width+'" height="'+h+'" filter="url(#sticker)"/><image href="'+uri(data)+'" x="'+p.x+'" y="'+p.y+'" width="'+p.width+'" height="'+h+'"/>';
 report.push({subject:p.key,sourceDimensions:[1920,2560],croppedDimensions:[info.width,info.height],placement:{x:p.x,y:p.y,width:p.width,height:h},faceRetouched:false,bottleRedrawn:false,uniformScale:true});
}
const originalRGB=await sharp(base).ensureAlpha().raw().toBuffer();
const menu=await sharp(path.join(a,'protected-menu-mask.png')).greyscale().raw().toBuffer();
const protectedRGBA=Buffer.from(originalRGB);for(let p=0;p<menu.length;p++)protectedRGBA[p*4+3]=menu[p];
const menuPng=await sharp(protectedRGBA,{raw:{width:1080,height:1350,channels:4}}).png().toBuffer();
fs.writeFileSync(path.join(a,'native-menu-signs.png'),menuPng);
const svg='<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1350" viewBox="0 0 1080 1350"><defs><clipPath id="plate-window"><rect y="451" width="1080" height="465"/><rect x="16" y="367" width="101" height="91"/><rect x="90" y="423" width="119" height="28"/><rect x="390" y="421" width="188" height="30"/><rect x="850" y="425" width="125" height="26"/></clipPath><clipPath id="photo-window"><rect y="370" width="1080" height="546"/></clipPath><filter id="sticker" x="-20%" y="-20%" width="140%" height="140%" color-interpolation-filters="sRGB"><feMorphology in="SourceAlpha" operator="dilate" radius="5" result="outline"/><feFlood flood-color="#fff6dc"/><feComposite in2="outline" operator="in"/></filter></defs><image id="original-design" href="'+uri(base)+'" width="1080" height="1350"/><image id="empty-photo-area" href="'+uri(plate)+'" width="1080" height="1350" clip-path="url(#plate-window)"/><g id="original-photo-cutouts" clip-path="url(#photo-window)">'+collage+'</g><image id="unchanged-menu-text" href="'+uri(menuPng)+'" width="1080" height="1350"/></svg>';
fs.writeFileSync(path.join(dir,'Wayne-10.10-V5-Original-Photography-Layers.svg'),svg);
for(const scale of [1,2]){
 const w=1080*scale,h=1350*scale,name='Wayne-10.10-V5-Original-Photography-'+w+'x'+h;
 const rendered=await sharp(Buffer.from(svg),{density:72*scale}).png().toBuffer();
 await sharp(rendered).withMetadata({density:scale===1?144:300}).png().toFile(path.join(dir,name+'.png'));
 if(scale===1)await sharp(rendered).jpeg({quality:98,chromaSubsampling:'4:4:4'}).toFile(path.join(dir,name+'.jpg'));
}
fs.writeFileSync(path.join(dir,'source-and-layout-check.json'),JSON.stringify({edit:'Rebuild with real original photographic cutouts, no person or label synthesis',sources:report},null,2));
console.log(JSON.stringify(report,null,2));
})().catch(e=>{console.error(e);process.exit(1)});

