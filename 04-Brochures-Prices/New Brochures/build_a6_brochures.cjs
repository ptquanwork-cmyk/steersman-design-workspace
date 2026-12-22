const fs = require('fs');
const path = require('path');
const { pathToFileURL } = require('url');
const { chromium } = require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const root = __dirname;
const output = path.join(root, 'output/pdf');
const tmp = path.join(root, 'tmp/a6-2026-10-04');
fs.mkdirSync(output, {recursive:true}); fs.mkdirSync(tmp, {recursive:true});
const regions = [
  ['saigon','Saigon','steersman-brochure-saigon-prices','https://steersman-brochure-sg.vercel.app'],
  ['central','Central Vietnam','steersman-brochure-central-prices','https://brochure-central.vercel.app'],
  ['northern','Northern Vietnam','steersman-brochure-northern-prices','https://brochure-northern-prices.vercel.app']
];
const imgs = ['flying-bees.webp','dark-horse.webp','hoppy-monster.webp','space-pirate.webp','hard-soda-peach.png','hard-soda-tropical-punch.png','hard-soda-mango.png','hard-soda-pink-guava.png'];
const colors = ['#f6c741','#693d32','#e95f42','#1d4c86','#f3a77b','#f4da50','#f3b329','#ec8eab'];
const ink = ['#162d25','#fff8df','#051c2c','#fff8df','#262a34','#8c263b','#27323a','#2a353b'];
const esc = x => String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const e = x => esc(x?.en ?? x);
const css = `
@font-face{font-family:Display;src:url('assets/fonts/BricolageGrotesque-Variable.woff2');font-weight:200 800}
@font-face{font-family:Body;src:url('assets/fonts/Commissioner-Regular.woff2');font-weight:400}
@font-face{font-family:Body;src:url('assets/fonts/Commissioner-SemiBold.woff2');font-weight:600}
@page{size:105mm 148mm;margin:0}*{box-sizing:border-box}body{margin:0;font-family:Body,Arial,sans-serif;color:#051c2c;background:#fffdf6;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.page{width:105mm;height:148mm;padding:6mm 6mm 9mm;position:relative;break-after:page;background:#fffdf6}.page:last-child{break-after:auto}
h1,h2,h3,p{margin:0}h1,h2,h3{font-family:Display,Arial,sans-serif}a{color:inherit;text-decoration:none}
.footer{position:absolute;bottom:3.4mm;left:6mm;right:6mm;border-top:.25mm solid #051c2c30;padding-top:1.4mm;display:flex;justify-content:space-between;font-size:6pt;line-height:1.2}
.brand{width:42mm;height:9mm;object-fit:contain;object-position:left}.kicker{font-size:6.5pt;font-weight:600;text-transform:uppercase;letter-spacing:.65pt;line-height:1.3}.region{font-size:6.4pt;margin-top:2mm;letter-spacing:.4pt}
.cover{background:#051c2c;color:#fffdf6}.cover .brand{filter:brightness(0) invert(1)}.cover .footer{border-color:#ffffff40}.cover .region{color:#fed141}
.cover .anchor{position:absolute;top:7mm;right:6mm;width:12mm;filter:brightness(0) invert(1);opacity:.8}
.cover h1{font-size:25pt;line-height:1.02;letter-spacing:-.6pt;margin:6mm 0 3mm;max-width:88mm}
.cover .tagline{color:#fed141;font-size:9.8pt;margin-top:3mm;font-weight:600}
.cover .story{font-size:8.3pt;line-height:1.4;margin-top:3mm}.cover .story p+p{margin-top:2.7mm}
.cover-strip{display:flex;align-items:center;justify-content:center;margin-top:3mm;height:30mm}.cover-strip img{width:11.4mm;height:29mm;object-fit:contain}
.cover .closing{font-size:7.3pt;margin-top:2mm;color:#fed141}
.overview h1{font-size:23pt;line-height:1.03;margin:3mm 0 2mm;letter-spacing:-.5pt}.overview .intro{font-size:8pt;line-height:1.35;margin-bottom:3mm}
.group-heading{font-size:7pt;letter-spacing:.5pt;font-weight:600;margin:2mm 0 1.5mm;text-transform:uppercase}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:2mm}.card{height:18.5mm;background:var(--bg);color:var(--ink);display:flex;align-items:center;padding:1.2mm;gap:1mm}.card img{width:12mm;height:17mm;object-fit:contain;flex:none}.card h3{font-size:9.2pt;line-height:1.02;margin-bottom:1mm}.card p{font-size:6.2pt;line-height:1.25}.card .spec{margin-top:1mm;font-size:6.1pt}
.overview-note{font-size:7pt;line-height:1.35;margin-top:3mm}
.product .topline{display:flex;justify-content:space-between;align-items:center;margin-bottom:3mm}.product .topline .brand{width:30mm;height:6mm}
.product-hero{display:grid;grid-template-columns:32mm 1fr;gap:3mm;background:var(--bg);color:var(--ink);height:43mm;padding:3mm;align-items:center;margin-bottom:3mm}.product-hero img{width:27mm;height:38mm;object-fit:contain}.product-hero h1{font-size:24pt;line-height:1;letter-spacing:-.6pt}.product-hero .style{font-size:8.7pt;line-height:1.25;margin-top:2mm}.specs{font-size:8pt;font-weight:600;line-height:1.4;margin-top:3mm}
.description{font-size:8.5pt;line-height:1.35;margin-bottom:2.6mm}.sensory{margin:0}.sensory div{display:grid;grid-template-columns:17mm 1fr;gap:1.5mm;margin-bottom:1.7mm}.sensory dt{font-size:7.5pt;font-weight:600}.sensory dd{font-size:8pt;line-height:1.3;margin:0}
.ingredients{font-size:7.4pt;line-height:1.3;margin-top:2mm}.ingredients strong{font-weight:600}
.prices{margin-top:3mm;border-top:.5mm solid #051c2c;padding-top:2mm}.prices .kicker{margin-bottom:1.2mm}.price-grid{display:grid;grid-template-columns:1fr 1fr;gap:1.7mm 3mm}.price-grid div{padding-bottom:1.1mm;border-bottom:.2mm solid #051c2c25}.price-grid span{display:block;font-size:7pt;line-height:1.2}.price-grid strong{display:block;font-family:Display;font-size:10.3pt;line-height:1.3}
`;
function html(d, region, site, url) {
  const footer = (n) => `<div class="footer"><span>STEERSMAN / ${esc(region)}</span><span>${String(n).padStart(2,'0')} / 10</span></div>`;
  const brand = `<img class="brand" src="assets/logo/steersman-logotype-horizontal-anchor.svg">`;
  const cards = (start) => d.products.slice(start,start+4).map((p,j)=>{let i=start+j;return `<a class="card" href="${url}/#${p.slug}" style="--bg:${colors[i]};--ink:${ink[i]}"><img src="assets/products/web/${imgs[i]}"><div><h3>${e(p.name)}</h3><p>${e(p.style)}</p><p class="spec">${e(p.abv)}% ABV${p.ibu ? ' / '+p.ibu+' IBU':''}<br>330 ml / p.${String(i+3).padStart(2,'0')}</p></div></a>`}).join('');
  let pages = `<section class="page cover">${brand}<img class="anchor" src="assets/logo/steersman-logomark-anchor.svg"><p class="region">PRODUCT BROCHURE / ${esc(region.toUpperCase())}</p><p class="tagline">${e(d.meta.tagline)}</p><h1>${e(d.story.title)}</h1><div class="story">${d.story.body.map(p=>`<p>${e(p)}</p>`).join('')}</div><div class="cover-strip">${imgs.map(img=>`<img src="assets/products/web/${img}">`).join('')}</div><p class="closing">${e(d.story.closing)}</p>${footer(1)}</section>`;
  pages += `<section class="page overview">${brand}<h1>${e(d.lineup.title)}</h1><p class="intro">${e(d.lineup.intro)}</p><p class="group-heading">01 - 04 / Craft Beer</p><div class="grid">${cards(0)}</div><p class="group-heading">05 - 08 / Hard Soda</p><div class="grid">${cards(4)}</div><p class="overview-note">330 ml bottles & cans / Cases of 24 / 20-liter kegs<br>Product details and ${esc(region)} prices on the following pages.</p>${footer(2)}</section>`;
  pages += d.products.map((p,i)=>`<section class="page product" style="--bg:${colors[i]};--ink:${ink[i]}"><div class="topline">${brand}<span class="kicker">${p.category==='craft-beer'?'Craft Beer':'Hard Soda'} / ${String(i+1).padStart(2,'0')}</span></div><div class="product-hero"><img src="assets/products/web/${imgs[i]}"><div><h1>${e(p.name)}</h1><p class="style">${e(p.style)}</p><p class="specs">${e(p.abv)}% ABV${p.ibu?' / '+p.ibu+' IBU':''}<br>${p.volumeMl} ml</p></div></div><p class="description">${e(p.description)}</p><dl class="sensory">${['aroma','flavor','mouthfeel'].map(k=>`<div><dt>${e(d.ui.productLabels[k])}</dt><dd>${e(p.sensory[k])}</dd></div>`).join('')}</dl>${p.ingredients?`<p class="ingredients"><strong>Ingredients / </strong>${e(p.ingredients)}</p>`:''}<div class="prices"><p class="kicker">${esc(region)} / Prices in VND</p><div class="price-grid"><div><span>${e(p.salesUnitLabel)} / 330 ml</span><strong>${e(p.bottleCanPrice)}</strong></div><div><span>Case of 24 ${p.category==='craft-beer'?'bottles':'cans'}</span><strong>${e(p.boxOf24Price)}</strong></div><div><span>Keg / 20 liters</span><strong>${e(p.kegPrice)}</strong></div><div><span>Recommended retail / ${p.category==='craft-beer'?'bottle':'can'}</span><strong>${e(p.recommendedBottleCanPrice)}</strong></div></div></div>${footer(i+3)}</section>`).join('');
  return `<!doctype html><html lang="en"><head><meta charset="utf-8"><base href="${pathToFileURL(site+path.sep).href}"><title>STEERSMAN / ${esc(region)} / A6</title><style>${css}</style></head><body>${pages}</body></html>`;
}
(async()=>{
 const browser=await chromium.launch({headless:true});
 const qa=[];
 for(const [slug,region,dir,url] of regions){
   const site=path.join(root,dir), d=JSON.parse(fs.readFileSync(path.join(site,'content.json'),'utf8'));
   const source=path.join(tmp,`${slug}.html`); fs.writeFileSync(source,html(d,region,site,url));
   const page=await browser.newPage({viewport:{width:397,height:560}});
   await page.goto(pathToFileURL(source).href,{waitUntil:'networkidle'});
   await page.evaluate(async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode()))});
   await page.emulateMedia({media:'print'});
   const problems=await page.evaluate(()=>[...document.querySelectorAll('.page')].flatMap((s,i)=>{const f=s.querySelector('.footer').getBoundingClientRect(); return [...s.children].filter(c=>!c.classList.contains('footer')).flatMap(c=>{const r=c.getBoundingClientRect();return r.bottom>f.top-3 ? [{page:i+1,element:c.className,bottom:r.bottom,footer:f.top}]:[]})}));
   const dest=path.join(output,`STEERSMAN_${slug}_A6.pdf`);
   await page.pdf({path:dest,printBackground:true,preferCSSPageSize:true,margin:{top:0,right:0,bottom:0,left:0}});
   qa.push({region,path:dest,problems}); console.log(JSON.stringify(qa.at(-1)));
   await page.close();
 }
 fs.writeFileSync(path.join(tmp,'layout-qa.json'),JSON.stringify(qa,null,2));
 await browser.close();
 if(qa.some(q=>q.problems.length))process.exitCode=1;
})().catch(e=>{console.error(e);process.exitCode=1});
