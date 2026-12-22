const sharp=require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp'),fs=require('fs'),path=require('path');
const d=path.resolve(__dirname,'../V5/assets');
const areas={
main:[[472,586,733,971],[267,619,389,1024],[910,520,1068,987],[1046,730,1133,814]],
left:[[422,592,593,799],[259,428,374,655],[660,978,744,1061]],
right:[[592,582,804,831],[906,565,1061,842],[241,1299,446,1414],[1004,687,1074,784]]
};
const detailBoxes={
 main:[[510,708,694,904],[273,780,389,1020],[913,726,1057,975]],
 left:[[450,641,580,789],[259,522,351,648],[597,1010,751,1191]],
 right:[[617,632,787,804],[909,667,1017,840],[244,1318,350,1410]]
};
function edge(y,points){for(let i=1;i<points.length;i++)if(y<=points[i][0]){const a=points[i-1],b=points[i];return a[1]+(b[1]-a[1])*(y-a[0])/(b[0]-a[0]);}return points[points.length-1][1];}
(async()=>{
const previews=[];
for(let k of ['main','left','right']){
const original=await sharp(d+'/'+k+'-original.jpg').ensureAlpha().raw().toBuffer();
const seed=await sharp(d+'/'+k+'-seed.png').ensureAlpha().raw().toBuffer();
const gc=await sharp(d+'/'+k+'-segmentation-mask.png').greyscale().raw().toBuffer();
const rgba=Buffer.from(original),mask=Buffer.alloc(1920*2560);
for(let p=0;p<mask.length;p++){
 const x=(p%1920)*1368/1920,y=Math.floor(p/1920)*1824/2560,i=p*4,r=original[i],g=original[i+1],b=original[i+2];
 let a=Math.min(seed[i+3],gc[p]);
 const critical=areas[k].some(([l,t,rr,bb])=>x>=l&&x<=rr&&y>=t&&y<=bb);
 if(critical)a=seed[i+3];
 // Preserve original skin in the manually bounded pose; do not alter any RGB.
 if(r>g+14&&g>b+7&&r>125)a=seed[i+3];
 // Reject neutral pale wall fragments along hand-traced boundaries.
 const detail=detailBoxes[k].some(([l,t,rr,bb])=>x>=l&&x<=rr&&y>=t&&y<=bb);
 if(!detail&&Math.max(r,g,b)>138&&Math.max(r,g,b)<226&&Math.max(r,g,b)-Math.min(r,g,b)<42)a=0;
 if(k==='main'&&y>1120){
   const left=edge(y,[[1120,468],[1165,477],[1250,481],[1400,468],[1550,463],[1735,475]]);
   const right=edge(y,[[1120,961],[1140,942],[1165,932],[1250,916],[1300,912],[1450,915],[1550,923],[1690,951],[1755,951]]);
   if(x<left||x>right)a=0;
 }
 if(k==='left'&&y>790){
   const left=edge(y,[[790,291],[830,335],[880,442],[900,456],[940,478],[1000,489],[1100,494],[1200,497],[1230,485],[1280,485]]);
   if(x<left)a=0;
   if(y>1040&&x>edge(y,[[1040,746],[1120,749],[1180,773],[1240,788],[1280,788]]))a=0;
 }
 if(k==='right'&&y>1044&&y<1310){
   const gapL=edge(y,[[1044,344],[1130,349],[1210,368],[1260,390],[1300,423],[1310,430]]);
   const gapR=edge(y,[[1044,471],[1140,480],[1230,461],[1290,442],[1310,430]]);
   if(x>gapL&&x<gapR)a=0;
 }
 if(k==='right'&&y>1100&&x>edge(y,[[1100,811],[1180,803],[1300,828],[1400,836],[1430,836]]))a=0;
 mask[p]=a;rgba[i+3]=a;
}
await sharp(mask,{raw:{width:1920,height:2560,channels:1}}).png().toFile(d+'/'+k+'-final-mask.png');
await sharp(rgba,{raw:{width:1920,height:2560,channels:4}}).png().toFile(d+'/'+k+'-cutout-original.png');
let errors=0;for(let p=0;p<mask.length;p++)if(mask[p]>0)for(let c=0;c<3;c++)if(rgba[p*4+c]!==original[p*4+c])errors++;
if(errors)throw Error('RGB was altered');
previews.push({input:await sharp(rgba,{raw:{width:1920,height:2560,channels:4}}).resize(450,600).png().toBuffer(),left:previews.length*460,top:0});
}
await sharp({create:{width:1380,height:600,channels:3,background:'#faf1d2'}}).composite(previews).png().toFile(d+'/cutout-review-final.png');
console.log('All three cutouts retain original RGB exactly.');
})().catch(e=>{console.error(e);process.exit(1)});
