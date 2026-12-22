const fs=require('fs'),path=require('path');
const sharp=require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const ot=require('./tools/node_modules/opentype.js');
const root=path.resolve(__dirname,'../..'),out=__dirname;
const fontDir=path.join(root,'output/assets/fonts');
const fonts={bold:ot.parse(fs.readFileSync(path.join(fontDir,'BricolageGrotesque-ExtraBold.ttf')).buffer),semi:ot.parse(fs.readFileSync(path.join(fontDir,'BricolageGrotesque-SemiBold.ttf')).buffer),body:ot.parse(fs.readFileSync(path.join(fontDir,'Commissioner-Regular.ttf')).buffer),price:ot.parse(fs.readFileSync(path.join(fontDir,'Commissioner-Bold.ttf')).buffer)};
const c={bg:'#191f1e',cream:'#f1ebdd',orange:'#db6436',muted:'#c5c9bc'};
let parts=[];
function text(s,x,y,size,fill=c.cream,font='body',align='left'){
 const f=fonts[font],gs=Array.from(s).map(ch=>f.charToGlyph(ch)),scale=size/f.unitsPerEm;
 const widths=gs.map((g,i)=>(g.advanceWidth+(i+1<gs.length?f.getKerningValue(g,gs[i+1]):0))*scale),w=widths.reduce((a,b)=>a+b,0);
 if(align==='center')x-=w/2;if(align==='right')x-=w;
 gs.forEach((g,i)=>{parts.push(g.getPath(x,y,size).toSVG({flipY:false}).replace('<path ','<path fill="'+fill+'" '));x+=widths[i]});
 return w;
}
function rect(x,y,w,h,fill){parts.push(`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${fill}"/>`)}
function line(x,y,x2,y2,color=c.orange,width=2){parts.push(`<path d="M${x} ${y}L${x2} ${y2}" stroke="${color}" stroke-width="${width}"/>`)}
function img(buf,x,y,w,h){parts.push(`<image x="${x}" y="${y}" width="${w}" height="${h}" preserveAspectRatio="xMidYMid meet" href="data:image/png;base64,${buf.toString('base64')}"/>`)}
function svgImage(file,x,y,w,h){const s=fs.readFileSync(file);parts.push(`<image x="${x}" y="${y}" width="${w}" height="${h}" href="data:image/svg+xml;base64,${s.toString('base64')}"/>`)}
async function product(rel){return sharp(path.join(root,'Package to understand Steerman/Products',rel)).trim({background:'#00000000',threshold:8}).png().toBuffer()}
async function main(){
 rect(0,0,1480,2100,c.bg);
 const logo=await sharp('C:/Users/quanp/Downloads/d74f0d92c6c1469f1fd0.jpg').extract({left:110,top:630,width:1700,height:675}).png().toBuffer();
 img(logo,80,55,770,300);
 svgImage(path.join(root,'Package to understand Steerman/New Logo and Font/Logo/Logotype/Vertical Version/SVG/6.Logotype_Vertical_Canvas.svg'),990,128,380,110);
 text('CRAFTED FOR GOOD COMPANY',1180,274,19,c.muted,'price','center');
 line(70,368,1410,368,c.orange,4);
 text('GOOD COMPANY.',70,437,55,c.cream,'bold');
 text('GREAT DRINKS.',1410,437,55,c.orange,'bold','right');
 text('CRAFT BEER',70,540,61,c.cream,'bold');
 text('135,000₫',1410,535,55,c.orange,'price','right');
 text('FOUR DISTINCT CHARACTERS',73,580,24,c.muted,'body');
 text('PER BOTTLE',1410,575,23,c.muted,'price','right');
 const beers=[['Dark Horse','Brown Ale','Dark Horse.png'],['Flying Bees','Honey Ale','Flying Bees.png'],['Space Pirates','Lager','Space Pirate.png'],['Hoppy Monster','Session IPA','Hoppy Monster.png']];
 for(let i=0;i<4;i++){
  const x=70+i*340,cx=x+160;
  const b=await product('Craft Beer/'+beers[i][2]);
  img(b,cx-135,623,270,505);
  text(beers[i][0],cx,1180,35,c.cream,'bold','center');
  text(beers[i][1]+' · Bottle',cx,1222,26,c.muted,'body','center');
  if(i<3)line(x+330,1160,x+330,1232,'#59605a',1);
 }
 rect(0,1290,1480,658,c.cream);
 text('HARD SODA',70,1380,63,c.bg,'bold');
 text('95,000₫',1410,1375,55,'#b84b25','price','right');
 text('FRUITY. FIZZY. FULL OF FLAVOUR.',73,1421,24,'#5b645b','body');
 text('PER CAN',1410,1415,23,'#5b645b','price','right');
 const sodas=[['Mango','4.9% ABV','Mango.png'],['Tropical Punch','6.9% ABV','Tropical Punch.png']];
 for(let i=0;i<2;i++){
  const x=70+i*700;
  img(await product('Hard Sodas/'+sodas[i][2]),x,1460,240,410);
  const tx=x+272;
  if(i===0)text('Mango',tx,1580,47,c.bg,'bold');else{text('Tropical',tx,1555,44,c.bg,'bold');text('Punch',tx,1603,44,c.bg,'bold');}
  text('Hard Soda · Can',tx,1655,28,'#4a524a','body');
  text(sodas[i][1],tx,1703,31,c.bg,'price');
  line(tx,1738,tx+275,1738,'#b84b25',2);
  text('95,000₫',tx,1805,48,'#b84b25','price');
 }
 line(740,1480,740,1880,'#c8c6b8',1);
 text('Find your favourite.',740,2018,43,c.cream,'bold','center');
 text('STAY FOR ANOTHER.',740,2062,23,c.orange,'price','center');
 const body=parts.join('\n');
 const svg=`<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="148mm" height="210mm" viewBox="0 0 1480 2100">${body}</svg>`;
 fs.writeFileSync(path.join(out,'Corner-Village-A5-Portrait-vector.svg'),svg);
 const raster=svg.replace('width="148mm" height="210mm"','width="3496" height="4961"');
 await sharp(Buffer.from(raster)).withMetadata({density:600}).png().toFile(path.join(out,'Corner-Village-A5-Portrait-600dpi.png'));
 await sharp(Buffer.from(raster)).resize(1000).png().toFile(path.join(out,'Corner-Village-A5-Portrait-preview.png'));
 const bleed=`<svg xmlns="http://www.w3.org/2000/svg" width="3638" height="5102" viewBox="-30 -30 1540 2160"><rect x="-30" y="-30" width="1540" height="2160" fill="${c.bg}"/><rect x="-30" y="1290" width="1540" height="658" fill="${c.cream}"/>${body}</svg>`;
 await sharp(Buffer.from(bleed)).withMetadata({density:600}).png().toFile(path.join(out,'Corner-Village-A5-Portrait-3mm-Bleed-600dpi.png'));
 for(const n of ['Corner-Village-A5-Portrait-600dpi.png','Corner-Village-A5-Portrait-3mm-Bleed-600dpi.png']){const m=await sharp(path.join(out,n)).metadata();console.log(n,m.width,m.height,m.density)}
}
main().catch(e=>{console.error(e);process.exit(1)});


