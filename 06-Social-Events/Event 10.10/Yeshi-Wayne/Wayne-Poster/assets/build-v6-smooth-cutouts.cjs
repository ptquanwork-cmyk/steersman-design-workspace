const fs=require('fs'),path=require('path');
const sharp=require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root=path.resolve(__dirname,'..'),dir=path.join(root,'V6'),a=path.join(dir,'assets');
const uri=b=>'data:image/png;base64,'+b.toString('base64');
(async()=>{
let svg=fs.readFileSync(path.join(root,'V5/Wayne-10.10-V5-Original-Photography-Layers.svg'),'utf8');
for(const key of ['left','right','main']){
 const before=uri(fs.readFileSync(path.join(root,'V5/assets',key+'-cutout-trimmed.png'))),after=uri(fs.readFileSync(path.join(a,key+'-cutout-trimmed.png')));
 if(svg.split(before).length!==3)throw Error('Expected precisely two image instances for '+key);
 svg=svg.split(before).join(after);
}
// Round the enlarged cream matte gently without moving or resizing any layer.
svg=svg.replace('result="outline"/><feFlood','result="dilated"/><feGaussianBlur in="dilated" stdDeviation="0.5" result="outline"/><feFlood');
fs.writeFileSync(path.join(dir,'Wayne-10.10-V6-Smooth-Cutouts-Layers.svg'),svg);
for(const scale of [1,2]){
 const name='Wayne-10.10-V6-Smooth-Cutouts-'+1080*scale+'x'+1350*scale;
 const rendered=await sharp(Buffer.from(svg),{density:72*scale}).png().toBuffer();
 await sharp(rendered).withMetadata({density:scale===1?144:300}).png().toFile(path.join(dir,name+'.png'));
 if(scale===1)await sharp(rendered).jpeg({quality:98,chromaSubsampling:'4:4:4'}).toFile(path.join(dir,name+'.jpg'));
 console.log('Saved '+name);
}
})().catch(e=>{console.error(e);process.exit(1)});
