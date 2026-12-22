const fs = require('fs');
const path = require('path');
const {pathToFileURL} = require('url');
const {chromium} = require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const root = __dirname;
const slug = process.argv[2] || 'central';
const regions = {
  central: {label:'Central',en:'CENTRAL VIETNAM',vi:'MIỀN TRUNG',locationEn:'Central Vietnam',locationVi:'miền Trung',url:'https://brochure-central.vercel.app/'},
  saigon: {label:'Saigon',en:'SAIGON',vi:'SÀI GÒN',locationEn:'Saigon',locationVi:'Sài Gòn',url:'https://steersman-brochure-sg.vercel.app/'},
  northern: {label:'Northern',en:'NORTHERN VIETNAM',vi:'MIỀN BẮC',locationEn:'Northern Vietnam',locationVi:'miền Bắc',url:'https://brochure-northern-prices.vercel.app/'}
};
if (!regions[slug]) throw new Error('Expected region: central, saigon or northern');
const region = regions[slug];
const site = path.join(root, `steersman-brochure-${slug}-prices`);
const work = path.join(root, `tmp/regional-short-downloads-2026-10-23/${slug}`);
const output = slug === 'central' ? path.join(root, 'output/pdf/STEERSMAN-Central-Short-2026-10-23') : path.join(root, `output/pdf/STEERSMAN-Regional-Short-2026-10-23/${region.label}`);
const d = JSON.parse(fs.readFileSync(path.join(site, 'content.json'), 'utf8'));
const images = ['flying-bees.webp','dark-horse.webp','hoppy-monster.webp','space-pirate.webp','hard-soda-peach.png','hard-soda-tropical-punch.png','hard-soda-mango.png','hard-soda-pink-guava.png'];
const colors = ['#f8e5a2','#dec4ad','#f2b39b','#a9c4d8','#f3a77b','#f4da50','#f3b329','#ecb4c7'];
const url = region.url;
const esc = x => String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const copy = {
  en: {
    region:'CENTRAL VIETNAM', title:'Eight drinks.\nYour own way.', intro:'Four craft beers and four fruit hard sodas. Discover the lineup, then find Central Vietnam prices on the following pages.',
    craft:'Craft Beer', soda:'Hard Soda', origin:'Country of origin: Vietnam', vat:'Prices exclude 10% VAT.',
    format:'330 ml bottles & cans', packs:'Cases of 24 / Kegs of 20 liters', basic:'PRODUCTS & PRICES',
    bottle:'Bottle / 330 ml', can:'Can / 330 ml', box:'Case of 24', keg:'Keg / 20 liters', money:'All prices in VND', abv:'ABV',
    notes:[
      'Gentle malt sweetness with a clean honey finish.',
      'Caramel malt, toffee and coffee notes.',
      'Citrus, grapefruit and tropical hop aromas.',
      'Light, smooth lager with tropical fruit and peach.',
      'Fresh peach, delicate florals and a crisp finish.',
      'Lychee and tropical fruit with balanced tartness.',
      'Ripe mango, a hint of citrus and medium sweetness.',
      'Pink guava, gentle sweetness and a smooth finish.'
    ]
  },
  vi: {
    region:'MIỀN TRUNG', title:'Tám hương vị.\nMột chất riêng.', intro:'Bốn dòng bia thủ công và bốn vị soda trái cây có cồn. Khám phá sản phẩm và bảng giá khu vực miền Trung ở các trang tiếp theo.',
    craft:'Bia thủ công', soda:'Soda có cồn', origin:'Xuất xứ: Việt Nam', vat:'Giá chưa bao gồm VAT 10%.',
    format:'Chai & lon 330 ml', packs:'Thùng 24 / Keg 20 lít', basic:'SẢN PHẨM & BẢNG GIÁ',
    bottle:'Chai / 330 ml', can:'Lon / 330 ml', box:'Thùng 24', keg:'Keg / 20 lít', money:'Đơn vị giá: VND', abv:'Độ cồn',
    notes:[
      'Vị malt ngọt dịu, hậu vị mật ong thanh sạch.',
      'Malt caramel, nốt kẹo bơ và cà phê.',
      'Hương hoa bia, cam chanh, bưởi và trái cây nhiệt đới.',
      'Lager nhẹ, mượt, hương trái cây nhiệt đới và đào.',
      'Đào tươi, hương hoa nhẹ và hậu vị thanh mát.',
      'Vải và trái cây nhiệt đới, vị chua ngọt cân bằng.',
      'Xoài chín, thoảng vị chanh, hậu vị ngọt vừa.',
      'Ổi hồng, vị ngọt dịu và hậu vị mượt mà.'
    ]
  }
};
const css = `
@font-face{font-family:Display;src:url('assets/fonts/BricolageGrotesque-Variable.woff2');font-weight:200 800}
@font-face{font-family:Body;src:url('assets/fonts/Commissioner-Regular.woff2');font-weight:400}
@font-face{font-family:Body;src:url('assets/fonts/Commissioner-SemiBold.woff2');font-weight:600}
@page{size:105mm 148mm;margin:0}*{box-sizing:border-box}body{margin:0;color:#051c2c;background:#fffdf6;font-family:Body,Arial,sans-serif;-webkit-print-color-adjust:exact;print-color-adjust:exact}h1,h2,h3,p{margin:0}h1,h2,h3{font-family:Display,Arial,sans-serif}a{color:inherit;text-decoration:none}
.page{width:105mm;height:148mm;padding:5.5mm 5.5mm 10mm;position:relative;break-after:page}.page:last-child{break-after:auto}
.brand{width:42mm;height:8.5mm;object-fit:contain;object-position:left}.topline{display:flex;align-items:center;justify-content:space-between}.region{font-size:6.1pt;letter-spacing:.45pt;font-weight:600;text-transform:uppercase}.footer{position:absolute;bottom:3.6mm;left:5.5mm;right:5.5mm;display:flex;justify-content:space-between;border-top:.2mm solid #051c2c55;padding-top:1.4mm;font-size:6pt;line-height:1.15}
.overview{background:#051c2c;color:#fffdf6}.overview .brand{filter:brightness(0) invert(1)}.overview .footer{border-color:#fffdf65a}.overview .region{color:#fed141}.overview h1{font-size:25pt;line-height:1.02;letter-spacing:-.65pt;margin-top:5mm;white-space:pre-line}.intro{font-size:8pt;line-height:1.4;margin-top:3mm;max-width:91mm}.lineup{margin-top:4mm;display:grid;grid-template-columns:repeat(4,1fr);gap:2mm}.tile{height:29mm;background:var(--bg);color:#051c2c;text-align:center;padding:1.2mm .8mm;display:flex;align-items:center;flex-direction:column;justify-content:flex-end}.tile img{height:21mm;width:19mm;object-fit:contain}.tile h3{font-size:7.1pt;line-height:1.1;margin-top:.6mm;white-space:nowrap}.overview .categories{font-size:7pt;color:#fed141;font-weight:600;margin-top:2mm}.pack-note{font-size:7.6pt;line-height:1.5;margin-top:3mm}.origin-note{font-weight:600}.overview .vat{font-size:7.6pt;color:#fed141;margin-top:1mm}
.catalog h1{font-size:21pt;line-height:1.1;letter-spacing:-.4pt;margin-top:3mm}.catalog .subline{font-size:6.5pt;margin-top:1.2mm;display:flex;justify-content:space-between}.rows{margin-top:3mm}.product-row{display:grid;grid-template-columns:18mm 1fr;gap:2.4mm;min-height:23mm;margin-bottom:1.3mm;border-top:.25mm solid #051c2c;padding-top:1.5mm}.product-photo{background:var(--bg);display:flex;justify-content:center;align-items:center;width:18mm;min-height:22mm}.product-photo img{width:17mm;height:21.5mm;object-fit:contain}.name-line{display:flex;align-items:baseline;justify-content:space-between;gap:1mm}.name-line h2{font-size:12pt;line-height:1.12;letter-spacing:-.2pt}.style{font-size:6.2pt;margin-top:.4mm}.specs{font-size:6.3pt;line-height:1.2;font-weight:600;margin-top:.9mm}.tasting{font-size:6.7pt;line-height:1.25;margin-top:1mm;min-height:4.6mm}.prices{width:100%;border-collapse:collapse;table-layout:fixed;margin-top:.8mm}.prices th{text-align:left;font-size:5.7pt;line-height:1.2;font-weight:400;padding:.9mm 0 .3mm;border-top:.2mm solid #051c2c45}.prices td{font-family:Display,Arial,sans-serif;font-size:7.8pt;line-height:1.2;font-weight:700;padding:0 0 .5mm;white-space:nowrap}.prices th+th,.prices td+td{padding-left:1.5mm}.catalog .notes{display:flex;justify-content:space-between;gap:2mm;font-size:6.6pt;line-height:1.4;margin-top:1.5mm}.catalog .vat{font-weight:600}.catalog .notes p+p{margin-top:0}
`;
function html(lang) {
  const t = {...copy[lang], region:region[lang], intro:copy[lang].intro.replace('Central Vietnam',region.locationEn).replace('miền Trung',region.locationVi)};
  const brand = '<img class="brand" src="assets/logo/steersman-logotype-horizontal-anchor.svg" alt="STEERSMAN">';
  const foot = n => `<footer class="footer"><a href="${url}">${new URL(url).hostname}</a><span>${String(n).padStart(2,'0')} / 03</span></footer>`;
  const top = `<div class="topline">${brand}<span class="region">${t.region}</span></div>`;
  const tiles = d.products.map((p,i)=>`<a class="tile" href="${url}#${p.slug}" style="--bg:${colors[i]}"><img src="assets/products/web/${images[i]}" alt="${esc(p.name)}"><h3>${esc(p.name)}</h3></a>`).join('');
  let pages = `<section class="page overview">${top}<h1>${t.title}</h1><p class="intro">${t.intro}</p><div class="lineup">${tiles}</div><p class="categories">${t.craft} / ${t.soda}</p><div class="pack-note"><p>${t.format} / ${t.packs}</p><p class="origin-note">${t.origin}</p></div><p class="vat">${t.vat}</p>${foot(1)}</section>`;
  for (const start of [0,4]) {
    const rows = d.products.slice(start,start+4).map((p,j)=>{
      const i = start+j;
      const style = start === 0 ? p.style[lang] : (lang === 'vi' ? ['Vị đào','Trái cây nhiệt đới','Vị xoài','Vị ổi hồng'][j] : 'Fruit Hard Soda');
      return `<article class="product-row" style="--bg:${colors[i]}"><div class="product-photo"><img src="assets/products/web/${images[i]}" alt="${esc(p.name)}"></div><div class="product-info"><div class="name-line"><h2>${esc(p.name)}</h2></div><p class="specs">${esc(style)} / ${t.abv}: ${p.abv}%${p.ibu ? ` / IBU: ${p.ibu}`:''} / ${p.volumeMl} ml</p><p class="tasting">${esc(t.notes[i])}</p><table class="prices" aria-label="${esc(p.name)}"><thead><tr><th>${start===0?t.bottle:t.can}</th><th>${t.box}</th><th>${t.keg}</th></tr></thead><tbody><tr><td>${esc(p.bottleCanPrice.replace(' VND',''))}</td><td>${esc(p.boxOf24Price.replace(' VND',''))}</td><td>${esc(p.kegPrice.replace(' VND',''))}</td></tr></tbody></table></div></article>`;
    }).join('');
    pages += `<section class="page catalog">${top}<h1>${start===0?t.craft:t.soda}</h1><div class="subline"><span>${t.basic}</span><span>${t.money}</span></div><div class="rows">${rows}</div><div class="notes"><p>${t.origin}</p><p class="vat">${t.vat}</p></div>${foot(start===0?2:3)}</section>`;
  }
  return `<!doctype html><html lang="${lang}"><head><meta charset="utf-8"><base href="${pathToFileURL(site+path.sep).href}"><title>STEERSMAN ${region.label} / ${lang.toUpperCase()} / Short Brochure</title><style>${css}</style></head><body>${pages}</body></html>`;
}
(async()=>{
  fs.mkdirSync(output,{recursive:true}); fs.mkdirSync(work,{recursive:true});
  const browser=await chromium.launch({headless:true});
  const qa=[];
  for(const lang of ['en','vi']) {
    const source=path.join(work,`${slug}-short-${lang}.html`);
    fs.writeFileSync(source,html(lang));
    const page=await browser.newPage({viewport:{width:397,height:560}});
    await page.goto(pathToFileURL(source).href,{waitUntil:'networkidle'});
    await page.evaluate(async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode()))});
    await page.emulateMedia({media:'print'});
    const problems=await page.evaluate(()=>[...document.querySelectorAll('.page')].flatMap((s,i)=>{
      const footer=s.querySelector('.footer').getBoundingClientRect();
      const box=s.getBoundingClientRect();
      const bad=[...s.children].filter(c=>!c.classList.contains('footer')).flatMap(c=>{
        const b=c.getBoundingClientRect();
        return b.bottom>footer.top-4?[{page:i+1,element:c.className,bottom:b.bottom,footer:footer.top}]:[];
      });
      for(const el of s.querySelectorAll('h1,h2,h3,td,th,p,img')){
        const b=el.getBoundingClientRect();
        if(b.left<box.left-.5||b.right>box.right+.5||b.bottom>box.bottom+.5||el.scrollWidth>el.clientWidth+1)bad.push({page:i+1,element:el.tagName,text:el.textContent,overflow:true});
      }
      return bad;
    }));
    const dest=path.join(output,`STEERSMAN_${region.label}_Short_A6_${lang.toUpperCase()}.pdf`);
    await page.pdf({path:dest,printBackground:true,preferCSSPageSize:true,margin:{top:0,right:0,bottom:0,left:0}});
    qa.push({lang,pdf:dest,problems});
    console.log(JSON.stringify(qa.at(-1)));
    await page.close();
  }
  await browser.close();
  fs.writeFileSync(path.join(output,'layout-qa.json'),JSON.stringify(qa,null,2));
  if(qa.some(q=>q.problems.length))process.exitCode=1;
})().catch(e=>{console.error(e);process.exitCode=1});


