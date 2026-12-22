const fs=require('fs'),path=require('path'),sharp=require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const d=path.resolve(__dirname,'../V5/assets');
const protect={
main:[[215,619,391,1025],[909,507,1290,1110]],
left:[[259,428,374,660]],
right:[[905,565,1075,1012],[242,1310,444,1416]]
};
const details={
main:[[274,780,390,1021],[913,726,1058,978],[1033,730,1140,829]],
left:[[259,522,351,651]],
right:[[909,667,1019,841],[244,1318,350,1410],[1005,685,1075,790]]
};
const has=(list,x,y)=>list.some(([l,t,r,b])=>x>=l&&x<=r&&y>=t&&y<=b);
(async()=>{
const previews=[],report=[];
for(const k of ['main','left','right']){
const rgb=await sharp(d+'/'+k+'-original.jpg').removeAlpha().raw().toBuffer();
const seed=await sharp(d+'/'+k+'-seed.png').ensureAlpha().raw().toBuffer();
const model=await sharp(d+'/'+k+'-model-mask.png').greyscale().raw().toBuffer();
const rgba=Buffer.alloc(1920*2560*4),alpha=Buffer.from(model);
for(let p=0;p<alpha.length;p++){
 const x=p%1920,y=Math.floor(p/1920),nx=x*1368/1920,ny=y*1824/2560;
 const r=rgb[p*3],g=rgb[p*3+1],b=rgb[p*3+2];
 if(has(protect[k],nx,ny)){
   let add=seed[p*4+3];
   if(!has(details[k],nx,ny)&&g>=r-3&&g>b+1&&Math.max(r,g,b)>115)add=0;
   alpha[p]=Math.max(alpha[p],add);
 }
 if(k==='main'&&nx>1090&&ny>1060){
   const points=[[1090,1105],[1170,1110],[1230,1100],[1270,1085],[1290,1060]];
   let ymax=1060;
   for(let j=1;j<points.length;j++)if(nx<=points[j][0]){const u=points[j-1],v=points[j];ymax=u[1]+(v[1]-u[1])*(nx-u[0])/(v[0]-u[0]);break;}
   if(ny>ymax)alpha[p]=model[p];
 }
 for(let c=0;c<3;c++)rgba[p*4+c]=rgb[p*3+c];
 rgba[p*4+3]=alpha[p];
}
await sharp(alpha,{raw:{width:1920,height:2560,channels:1}}).png().toFile(d+'/'+k+'-final-mask.png');
await sharp(rgba,{raw:{width:1920,height:2560,channels:4}}).png().toFile(d+'/'+k+'-cutout-original.png');
previews.push({input:await sharp(rgba,{raw:{width:1920,height:2560,channels:4}}).resize(450,600).png().toBuffer(),left:previews.length*460,top:0});
let mismatches=0;for(let p=0;p<alpha.length;p++)if(alpha[p]>0)for(let c=0;c<3;c++)if(rgba[p*4+c]!==rgb[p*3+c])mismatches++;
report.push({subject:k,sourcePhotoPixelsChanged:mismatches,onlyAlphaEdited:true});
}
await sharp({create:{width:1380,height:600,channels:3,background:'#faf1d2'}}).composite(previews).png().toFile(d+'/production-cutout-review.png');
fs.writeFileSync(d+'/original-pixel-check.json',JSON.stringify(report,null,2));console.log(JSON.stringify(report,null,2));
})().catch(e=>{console.error(e);process.exit(1)});
