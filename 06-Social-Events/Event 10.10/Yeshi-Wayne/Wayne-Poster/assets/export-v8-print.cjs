const fs=require('fs'),path=require('path'),crypto=require('crypto');
const sharp=require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root=path.resolve(__dirname,'..'),dir=path.join(root,'V8-Print-54.5x74.5cm'),a=path.join(dir,'assets');
(async()=>{
fs.mkdirSync(a,{recursive:true});
const source=path.join(root,'V8/Wayne-10.10-V8-Light-and-Clarity-2160x2700.png');
const sourceMeta=await sharp(source).metadata();
if(sourceMeta.width!==2160||sourceMeta.height!==2700)throw Error('Unexpected approved source dimensions');
const W=Math.round(545/25.4*300),H=Math.round(745/25.4*300);
const art=await sharp(source).resize({width:W,kernel:'lanczos3'}).withMetadata({density:300}).png().toBuffer();
fs.writeFileSync(path.join(a,'V8-Approved-Art-300dpi.png'),art);
const m=await sharp(art).metadata(),top=Math.floor((H-m.height)/2),bottom=H-m.height-top;
const cream='#fff6dc';
const trim=await sharp(art).extend({top,bottom,left:0,right:0,background:cream}).withMetadata({density:300}).png().toBuffer();
fs.writeFileSync(path.join(dir,'Wayne-V8-PRINT-54.5x74.5cm-300dpi.png'),trim);
// Bleed is copied from the outer edge, entirely outside the finished canvas.
const BW=Math.round(551/25.4*300),BH=Math.round(751/25.4*300);
const left=Math.floor((BW-W)/2),right=BW-W-left,btop=Math.floor((BH-H)/2),bbottom=BH-H-btop;
const bleed=await sharp(trim).extend({top:btop,bottom:bbottom,left,right,extendWith:'copy'}).withMetadata({density:300}).png().toBuffer();
fs.writeFileSync(path.join(a,'V8-Print-With-Bleed-300dpi.png'),bleed);
const preview=await sharp(trim).resize({width:1000,kernel:'lanczos3'}).png().toBuffer();
fs.writeFileSync(path.join(dir,'Wayne-V8-PRINT-Preview.png'),preview);
const hash=crypto.createHash('sha256').update(fs.readFileSync(source)).digest('hex');
fs.writeFileSync(path.join(dir,'print-specification.json'),JSON.stringify({approvedSource:source,approvedSourceSHA256:hash,finishedSizeMM:[545,745],artworkSizeMM:[545,681.25],verticalPaddingMM:[31.875,31.875],bleedMM:3,bleedSheetSizeMM:[551,751],rasterDPI:300,rasterSize:[W,H],artworkRasterSize:[m.width,m.height],rasterPadding:[top,bottom],bleedRasterSize:[BW,BH],bleedRasterPadding:{left,right,top:btop,bottom:bbottom},resizeKernel:'Lanczos3',crop:false,redraw:false,retouch:false,sourceColourSpace:'sRGB',finish:'Matte laminate / no gloss',printerScale:'Actual size / 100 percent',originalMasterEffectivePPI:2160/(545/25.4)},null,2));
console.log(JSON.stringify({finished:[W,H],art:[m.width,m.height],padding:[top,bottom],bleed:[BW,BH],sourceHash:hash}));
})().catch(e=>{console.error(e);process.exit(1)});
