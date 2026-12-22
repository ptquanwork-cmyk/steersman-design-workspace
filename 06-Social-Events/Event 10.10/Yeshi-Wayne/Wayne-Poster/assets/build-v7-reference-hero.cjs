const fs=require('fs'),path=require('path'),sharp=require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root=path.resolve(__dirname,'..'),dir=path.join(root,'V7'),a=path.join(dir,'assets');
const uri=f=>'data:image/png;base64,'+fs.readFileSync(f).toString('base64');
(async()=>{
const heroSVG='<svg xmlns="http://www.w3.org/2000/svg" width="2160" height="2700" viewBox="0 0 1080 1350"><image href="'+uri(path.join(a,'flying-original-body.png'))+'" x="332" y="712" width="98" height="210.10" transform="rotate(-15 381 712)"/><image href="'+uri(path.join(a,'hoppy-original-body.png'))+'" x="679" y="583" width="110" height="229.44"/><image href="'+uri(path.join(a,'reference-hero-without-labels.png'))+'" x="270" y="410" width="590" height="520"/></svg>';
const hero=await sharp(Buffer.from(heroSVG)).png().toBuffer();
fs.writeFileSync(path.join(a,'hero-with-original-bottles.png'),hero);
const {data:trimmed,info:crop}=await sharp(hero).trim({threshold:2}).png().toBuffer({resolveWithObject:true});
fs.writeFileSync(path.join(a,'hero-cutout-trimmed.png'),trimmed);
let svg=fs.readFileSync(path.join(root,'V6/Wayne-10.10-V6-Smooth-Cutouts-Layers.svg'),'utf8');
const oldUri=uri(path.join(root,'V6/assets/main-cutout-trimmed.png'));
// Replace precisely the central pair of image/outline layers. Side layers remain byte-for-byte identical.
const images=svg.match(/<image[^>]+>/g).filter(x=>x.includes(oldUri));
if(images.length!==2)throw Error('Expected two central image layers');
const geometry=' x="'+(-crop.trimOffsetLeft/2)+'" y="'+(-crop.trimOffsetTop/2)+'" width="'+crop.width/2+'" height="'+crop.height/2+'"';
svg=svg.replace(images[0],'<g id="reference-central-hero" transform="translate(31 52) scale(0.94)"><image href="data:image/png;base64,'+trimmed.toString('base64')+'"'+geometry+' filter="url(#sticker)"/><image href="data:image/png;base64,'+trimmed.toString('base64')+'"'+geometry+'/></g>');
svg=svg.replace(images[1],'');
fs.writeFileSync(path.join(dir,'Wayne-10.10-V7-Reference-Hero-Layers.svg'),svg);
for(const scale of [1,2]){
const w=1080*scale,h=1350*scale,name='Wayne-10.10-V7-Reference-Hero-'+w+'x'+h;
const rendered=await sharp(Buffer.from(svg),{density:72*scale}).png().toBuffer();
await sharp(rendered).withMetadata({density:scale===1?144:300}).png().toFile(path.join(dir,name+'.png'));
if(scale===1)await sharp(rendered).jpeg({quality:98,chromaSubsampling:'4:4:4'}).toFile(path.join(dir,name+'.jpg'));
console.log('Saved '+name);
if(process.argv.includes('--preview'))break;
}
fs.writeFileSync(path.join(a,'hero-composite-source.svg'),heroSVG);
fs.writeFileSync(path.join(dir,'source-and-layout-check.json'),JSON.stringify({sourcePortrait:'V3/Wayne-10.10-V3-2160x2700.png',userReference:'codex-clipboard-7a1bc594-9696-4f0c-9178-8178c3277d0f.png',bottleSource:'Wayne Picture/8204864ee33663683a2713.jpg',newGenerationUsed:false,portraitColourRetouched:false,perspectiveWarpUsed:false,bottleTransforms:'Uniform scaling and Flying Bees rotation only; original label artwork retained',mainTransform:{scale:0.94,x:31,y:52},fixedSidePortraits:true,trim:{left:-crop.trimOffsetLeft,top:-crop.trimOffsetTop,width:crop.width,height:crop.height}},null,2));
})().catch(e=>{console.error(e);process.exit(1)});

