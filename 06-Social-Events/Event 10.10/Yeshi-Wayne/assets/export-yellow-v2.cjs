const fs = require('fs');
const path = require('path');
const sharp = require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root = path.resolve(__dirname, '..');
const out = path.join(root, 'output-v2-yellow');
fs.mkdirSync(out, {recursive:true});
const uri = (file, mime) => `data:${mime};base64,${fs.readFileSync(file).toString('base64')}`;
const yeshi = uri(path.join(root, 'YESHI LOGO.svg'), 'image/svg+xml');
const steersman = uri(path.join(__dirname, 'Steersman-current-horizontal-black.svg'), 'image/svg+xml');
const round = uri(path.join(__dirname, 'Steersman-current-round-anchor.svg'), 'image/svg+xml');
const cream = '#fff6dc';
function sign(x,y,w,h) {
  const yh=h*.57, yw=yh*233/218, circle=h*.74;
  return `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="10" fill="${cream}"/>
  <image href="${yeshi}" x="${x+w*.085}" y="${y+h*.15}" width="${yw}" height="${yh}"/>
  <text x="${x+w*.475}" y="${y+h*.51}" text-anchor="middle" font-family="Arial" font-size="${h*.16}" fill="#051c2c">×</text>
  <image href="${round}" x="${x+w*.56}" y="${y+h*.025}" width="${circle}" height="${circle}"/>
  <text x="${x+w/2}" y="${y+h*.93}" text-anchor="middle" font-family="Arial" font-weight="700" font-size="${w*.046}" letter-spacing=".3" fill="#051c2c">YESHI × STEERSMAN</text>`;
}
function footer(x,y,w,h) {
 return `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${cream}"/>
 <image href="${steersman}" x="${x+8}" y="${y+8}" width="${w-16}" height="${(w-16)*39.41/554.83}"/>`;
}
function ticket(x,y,w,h) {
 const lw=w*.70;
 return `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="14" fill="${cream}"/>
 <text x="${x+w/2}" y="${y+h*.35}" text-anchor="middle" font-family="Arial" font-weight="900" font-size="${w*.078}" letter-spacing=".2" fill="#bd1010">SATURDAY, 10/10</text>
 <path d="M${x+w*.19} ${y+h*.43} Q${x+w*.5} ${y+h*.39} ${x+w*.81} ${y+h*.43}" stroke="#f573ab" stroke-width="5" fill="none" stroke-linecap="round"/>
 <image href="${steersman}" x="${x+(w-lw)/2}" y="${y+h*.49}" width="${lw}" height="${lw*39.41/554.83}"/>
 <text x="${x+w/2}" y="${y+h*.91}" text-anchor="middle" font-family="Arial" font-weight="700" font-size="${w*.032}" fill="#bd1010">84 PHẠM VIẾT CHÁNH, BÌNH THẠNH</text>`;
}
async function build(name,w,h,body) {
 const svg=`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${body}</svg>`;
 fs.writeFileSync(path.join(out, name+'-source.svg'),svg);
 await sharp(Buffer.from(svg)).png().toFile(path.join(out,name+'.png'));
 await sharp(Buffer.from(svg)).jpeg({quality:98,chromaSubsampling:'4:4:4'}).toFile(path.join(out,name+'.jpg'));
 await sharp(Buffer.from(svg),{density:144}).png().toFile(path.join(out,name+'-2x.png'));
}
(async()=>{
 const feed=uri(path.join(__dirname,'Feed-yellow-generated-v2.png'),'image/png');
 const story=uri(path.join(__dirname,'Story-yellow-generated-v2.png'),'image/png');
 await build('YESHI-x-STEERSMAN-Yellow-v2-Feed-1080x1350',1080,1350,
 `<desc>Traditional Chinese menu names: 麻辣炸雞排; 特製炸雞排; 煎餃; 滷肉飯. Brand yellow #FED141. Original SVG logos preserved.</desc><image href="${feed}" width="1080" height="1350" preserveAspectRatio="none"/>${sign(645,41,310,154)}
 ${ticket(95,1119,880,194)}`);
 let grid='';for(let x=0;x<=1080;x+=103)grid+=`<path d="M${x} 0V1920"/>`;for(let y=0;y<=1920;y+=103)grid+=`<path d="M0 ${y}H1080"/>`;
 // The entire original Story is uniformly scaled; all key copy falls inside y=220..1650.
 const sx=98,sy=154,sw=884,sh=1672*884/941;
 const scale=884/941;
 await build('YESHI-x-STEERSMAN-Yellow-v2-Story-1080x1920',1080,1920,
 `<defs><filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".68" numOctaves="3" seed="10"/><feColorMatrix type="saturate" values="0"/></filter></defs>
 <rect width="1080" height="1920" fill="#FED141"/>
 <g stroke="#051c2c" stroke-opacity=".6" stroke-width="1.8">${grid}</g>
 <rect width="1080" height="1920" opacity=".075" filter="url(#grain)"/>
 <image href="${story}" x="${sx}" y="${sy}" width="${sw}" height="${sh}"/>
 ${sign(sx+560*scale,sy+121*scale,310*scale,160*scale)}
 ${ticket(sx+71*scale,sy+1287*scale,798*scale,231*scale)}`);
 const report=[];for(const f of fs.readdirSync(out)){if(/\.(png|jpg)$/.test(f)){const m=await sharp(path.join(out,f)).metadata();report.push({file:f,width:m.width,height:m.height,bytes:fs.statSync(path.join(out,f)).size});}}
 fs.writeFileSync(path.join(out,'export-check.json'),JSON.stringify(report,null,2));console.log(JSON.stringify(report,null,2));
})().catch(e=>{console.error(e);process.exit(1)});
