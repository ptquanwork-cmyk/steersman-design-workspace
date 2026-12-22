const fs = require('fs');
const path = require('path');
const sharp = require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root = path.resolve(__dirname, '..');
const out = path.join(root, 'output');
const uri = (file, mime) => `data:${mime};base64,${fs.readFileSync(file).toString('base64')}`;
const yeshi = uri(path.join(root, 'YESHI LOGO.svg'), 'image/svg+xml');
const steersman = uri(path.join(__dirname, 'Steersman-current-horizontal-black.svg'), 'image/svg+xml');
const cream = '#fff6dc';
function sign(x,y,w,h) {
  const yh=h*.56, yw=yh*233/218;
  return `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="10" fill="${cream}"/>
  <image href="${yeshi}" x="${x+(w-yw)/2}" y="${y+3}" width="${yw}" height="${yh}"/>
  <text x="${x+w/2}" y="${y+h*.66}" text-anchor="middle" font-family="Arial" font-size="${h*.12}" fill="#111">×</text>
  <image href="${steersman}" x="${x+12}" y="${y+h*.71}" width="${w-24}" height="${(w-24)*39.41/554.83}"/>
  <text x="${x+w/2}" y="${y+h*.94}" text-anchor="middle" font-family="Arial" font-weight="700" font-size="${w*.043}" letter-spacing=".3" fill="#111">YESHI × STEERSMAN</text>`;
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
 const feed=uri(path.join(__dirname,'Feed-generated-artwork.png'),'image/png');
 const story=uri(path.join(__dirname,'Story-generated-artwork.png'),'image/png');
 await build('YESHI-x-STEERSMAN-Feed-1080x1350',1080,1350,
 `<image href="${feed}" width="1080" height="1350" preserveAspectRatio="none"/>${sign(648,39,312,160)}
 ${ticket(95,1119,880,194)}`);
 let grid='';for(let x=0;x<=1080;x+=103)grid+=`<path d="M${x} 0V1920"/>`;for(let y=0;y<=1920;y+=103)grid+=`<path d="M0 ${y}H1080"/>`;
 // The entire original Story is uniformly scaled; all key copy falls inside y=220..1650.
 const sx=98,sy=154,sw=884,sh=1672*884/941;
 const scale=884/941;
 await build('YESHI-x-STEERSMAN-Story-1080x1920',1080,1920,
 `<defs><filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".68" numOctaves="3" seed="10"/><feColorMatrix type="saturate" values="0"/></filter></defs>
 <rect width="1080" height="1920" fill="#005440"/>
 <g stroke="#fff6dc" stroke-opacity=".55" stroke-width="1.3">${grid}</g>
 <rect width="1080" height="1920" opacity=".10" filter="url(#grain)"/>
 <image href="${story}" x="${sx}" y="${sy}" width="${sw}" height="${sh}"/>
 ${sign(sx+575*scale,sy+93*scale,307*scale,167*scale)}
 ${ticket(sx+47*scale,sy+1317*scale,847*scale,251*scale)}`);
 const report=[];for(const f of fs.readdirSync(out)){if(/\.(png|jpg)$/.test(f)){const m=await sharp(path.join(out,f)).metadata();report.push({file:f,width:m.width,height:m.height,bytes:fs.statSync(path.join(out,f)).size});}}
 fs.writeFileSync(path.join(out,'export-check.json'),JSON.stringify(report,null,2));console.log(JSON.stringify(report,null,2));
})().catch(e=>{console.error(e);process.exit(1)});
