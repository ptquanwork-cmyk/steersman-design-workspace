const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const sharp = require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root = __dirname;
const yellow = '#FED141';
const black = '#101010';
const uri = (file, mime) => `data:${mime};base64,${fs.readFileSync(path.join(root, 'sources', file)).toString('base64')}`;
const photograph = uri('Claszy-B-original.png', 'image/png');
const logo = uri('Steersman-round-logo.svg', 'image/svg+xml');
const sha = file => crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const esc = text => text.replaceAll('&', '&amp;').replaceAll('<', '&lt;');
const records = [];
const lettering = [];

// All lettering remains editable; the portrait and official mark are embedded source assets.
function type(text, x, y, width, height, {font='Impact', fill=black, weight=400}={}) {
  const id = lettering.length;
  lettering.push({text,x,y,width,height,font,fill,weight});
  return `<!--lettering:${id}-->`;
}
async function fitLettering(spec) {
  const {text,x,y,width,height,font,fill,weight} = spec;
  const element = `<text x="20" y="260" font-family="${font}" font-weight="${weight}" font-size="200" fill="${fill}">${esc(text)}</text>`;
  const {data,info} = await sharp(Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="5000" height="350">${element}</svg>`)).ensureAlpha().raw().toBuffer({resolveWithObject:true});
  let left=info.width, top=info.height, right=-1, bottom=-1;
  for(let py=0;py<info.height;py++) for(let px=0;px<info.width;px++) {
    if(data[(py*info.width+px)*4+3]>0) {
      left=Math.min(left,px);right=Math.max(right,px);top=Math.min(top,py);bottom=Math.max(bottom,py);
    }
  }
  if(right<left) throw Error('Missing text glyphs: '+text);
  return `<g transform="translate(${x} ${y}) scale(${width/(right-left+1)} ${height/(bottom-top+1)}) translate(${-left} ${-top})">${element}</g>`;
}
function star(cx, cy, r=10) {
  const pts = Array.from({length:10}, (_,i) => {
    const a = -Math.PI/2 + i*Math.PI/5, radius = i%2 ? r*.41 : r;
    return `${cx+Math.cos(a)*radius},${cy+Math.sin(a)*radius}`;
  }).join(' ');
  return `<polygon points="${pts}" fill="${black}"/>`;
}
function border(w,h,step=37) {
  let out = `<rect x="14" y="14" width="${w-28}" height="${h-28}" rx="29" fill="none" stroke="${black}" stroke-width="2.5"/>`;
  for(let y=50;y<h-30;y+=step) out += star(32,y,10)+star(w-32,y,10);
  return out;
}
function mark(x,y,size) {
  return `<image x="${x}" y="${y}" width="${size}" height="${size}" href="${logo}"/>`;
}
function photo(x,y,w,h,crop) {
  const points = `${x+80},${y} ${x+w-100},${y} ${x+w-145},${y+90} ${x+w},${y+39} ${x+w},${y+h-45} ${x+w-130},${y+h-93} ${x+w-80},${y+h} ${x+85},${y+h} ${x+139},${y+h-95} ${x},${y+h-45} ${x},${y+40} ${x+140},${y+94}`;
  return `<defs><clipPath id="photo"><polygon points="${points}"/></clipPath></defs><g clip-path="url(#photo)"><svg x="${x}" y="${y}" width="${w}" height="${h}" viewBox="${crop.join(' ')}" preserveAspectRatio="xMidYMid slice"><image href="${photograph}" width="1708" height="2560"/></svg></g>`;
}
function square() {
  return border(1080,1080) +
    type('SAT 24.10',665,58,350,44) + type('STARTING 8PM',650,128,375,38) +
    type('DJ NIGHT',55,70,365,128) + mark(467.5,28,145) +
    photo(55,214,970,635,[0,800,1708,1118]) +
    type('DJ CLASZY B',55,865,970,123) +
    `<rect x="55" y="995" width="970" height="65" fill="${black}"/>` +
    type('STEERSMAN BREWERY',76,1003,357,40,{fill:yellow}) +
    `<line x1="454" y1="1008" x2="454" y2="1047" stroke="${yellow}" stroke-width="2"/>` +
    type('84 Phạm Viết Chánh, Bình Thạnh',478,1012,525,28,{font:'Arial',weight:700,fill:yellow});
}
function story() {
  return border(1080,1920,40) +
    mark(465,45,150) +
    type('DJ NIGHT',190,220,700,130) +
    type('SAT 24.10',420,364,240,34) +
    type('STARTING 8PM',380,410,320,34) +
    photo(60,461,960,945,[260,790,1260,1240]) +
    type('DJ CLASZY B',60,1450,960,156) +
    `<rect x="60" y="1640" width="960" height="137" fill="${black}"/>` +
    type('STEERSMAN BREWERY',200,1658,680,48,{fill:yellow}) +
    type('84 Phạm Viết Chánh, Bình Thạnh',154,1720,772,37,{font:'Arial',weight:700,fill:yellow});
}
function cover() {
  return border(1920,1005,37) +
    type('SAT 24.10',84,107,329,51) +
    type('DJ NIGHT',80,195,852,175) +
    type('DJ CLASZY B',82,401,853,132) +
    `<rect x="84" y="586" width="849" height="94" fill="${black}"/>` +
    type('STARTING 8PM',243,600,529,64,{fill:yellow}) +
    mark(889,16,142) +
    type('STEERSMAN BREWERY',270,769,650,56) +
    type('84 Phạm Viết Chánh, Bình Thạnh',271,842,654,36,{font:'Arial',weight:700}) +
    photo(1001,104,835,798,[220,790,1320,1261]);
}
async function main() {
  for (const [name,w,h,art] of [
    ['Post-1080x1080',1080,1080,square()],
    ['Story-1080x1920',1080,1920,story()],
    ['Facebook-Event-Cover-1920x1005',1920,1005,cover()]
  ]) {
    let fitted = art;
    for(const match of art.matchAll(/<!--lettering:(\d+)-->/g)) fitted = fitted.replace(match[0],await fitLettering(lettering[Number(match[1])]));
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}"><title>Steersman DJ Night — DJ Claszy B — Sat 24.10 — Starting 8pm</title><rect width="${w}" height="${h}" fill="${yellow}"/>${fitted}</svg>`;
    fs.writeFileSync(path.join(root,name+'.svg'),svg);
    const png = path.join(root,name+'.png');
    await sharp(Buffer.from(svg)).png().toFile(png);
    await sharp(png).jpeg({quality:97,chromaSubsampling:'4:4:4'}).toFile(path.join(root,name+'.jpg'));
    const meta = await sharp(png).metadata();
    if(meta.width!==w || meta.height!==h) throw Error('Incorrect export dimensions');
    records.push({file:name+'.png',width:w,height:h,sha256:sha(png),portrait:'Original photograph embedded directly; crop and proportional scale only. No AI portrait or face pixels in final artwork.',logo:'Exact official round SVG embedded',grainAdded:false});
  }
  const photoSha = sha(path.join(root,'sources/Claszy-B-original.png'));
  fs.writeFileSync(path.join(root,'VALIDATION.json'),JSON.stringify({copy:['DJ NIGHT','DJ CLASZY B','SAT 24.10','STARTING 8PM','STEERSMAN BREWERY','84 Phạm Viết Chánh, Bình Thạnh'],palette:{yellow,black},sourcePhotoSha256:photoSha,sourceLogoSha256:sha(path.join(root,'sources/Steersman-round-logo.svg')),files:records},null,2));
  console.log(JSON.stringify(records,null,2));
}
main().catch(error=>{console.error(error);process.exit(1)});
