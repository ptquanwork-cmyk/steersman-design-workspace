const fs=require('fs');
const path=require('path');
const {chromium}=require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const root=__dirname;
const language=process.argv.includes('--language=vi')?'vi':'en';
const tmp=path.join(root,language==='vi'?'tmp/original-a6-vi':'tmp/original-a6');
fs.mkdirSync(tmp,{recursive:true});
const sites=[['saigon','https://steersman-brochure-sg.vercel.app'],['central','https://brochure-central.vercel.app'],['northern','https://brochure-northern-prices.vercel.app']];
const overrides=`
@page{size:210mm 296mm;margin:0}
@media print{
 html,body{width:210mm!important;scroll-behavior:auto!important}
 .site-header,.primary-nav,.header-actions,.skip-link,.export-pdf,.language-switch,.lineup-toolbar,.category-intro,.packs-section,.site-footer,.hero-link{display:none!important}
 .hero,.lineup-section,.product-chapter,.product-stage{height:296mm!important;min-height:296mm!important;max-height:296mm!important;break-before:auto!important;break-after:page!important;overflow:hidden!important}
 .product-chapter:last-child{break-after:auto!important}
 .hero{display:grid!important;grid-template-columns:1.15fr .85fr!important}
 .hero-copy{align-self:center;padding:12mm 8mm 16mm!important}
 .hero-copy .eyebrow{font-size:16px;margin-bottom:6mm}
 .hero-mark{width:23mm;height:23mm;margin-bottom:8mm;padding:4mm}
 .hero-tagline{font-size:26px}
 .hero h1{font-size:53px!important;line-height:1!important}
 .hero-body{display:block!important;font-size:20px!important;line-height:1.45;margin-top:8mm!important}
 .hero-body p+p{margin-top:5mm}
 .hero-route{min-height:0!important;padding:9mm 5mm!important;transform:none!important}
 .route-head{display:block!important;font-size:14px;line-height:1.5}
 .route-head span{display:block;margin-top:3mm}
 .route-chart{min-height:0!important}
 .route-chart img{width:45mm!important;padding:6mm!important;transform:translate(-50%,-50%)!important}
 .route-ring--outer{width:104mm!important}.route-ring--inner{width:75mm!important}
 .hero-closing{font-size:15px;bottom:7mm;right:6mm;left:8mm;text-align:left}
 .lineup-section{padding:12mm 8mm 8mm!important}
 .section-heading{display:block!important;margin-bottom:8mm!important}
 .section-heading .eyebrow{font-size:15px;margin-bottom:4mm}
 .section-heading h2{font-size:54px!important;line-height:1.02}
 .section-heading>p:last-child{font-size:20px!important;line-height:1.4;margin-top:5mm!important;max-width:none}
 .lineup-grid{grid-template-columns:repeat(4,minmax(0,1fr))!important;gap:2mm!important}
 .lineup-item{height:102mm!important;min-height:0!important;padding:3mm!important}
 .lineup-item img,.lineup-grid li[data-category="hard-soda"] .lineup-item img{width:96%!important;height:61mm!important}
 .lineup-name{font-size:23px!important;line-height:1.1}
 .lineup-style,.lineup-spec{font-size:15px!important;line-height:1.3}
 .lineup-index{font-size:14px!important}
 .product-stage{display:grid!important;grid-template-columns:1fr 1fr!important;position:static!important}
 .product-visual{min-height:0!important;height:296mm!important}
 .product-visual img{width:92%!important;height:270mm!important;transform:none!important;min-height:0!important}
 .product-ghost{font-size:75px!important}
 .chapter-index{font-size:17px;top:7mm;left:7mm}
 .product-copy,.theme-horse .product-copy,.theme-space .product-copy,.theme-tropical .product-copy,.theme-guava .product-copy{padding:10mm 5mm!important;width:100%!important;align-self:center!important}
 .product-category{font-size:15px;margin-bottom:4mm}
 .product-copy h2{font-size:50px!important;line-height:.98}
 .product-style{font-size:24px!important;margin-top:3mm}
 .product-description{font-size:18px!important;line-height:1.35;margin-top:4mm}
 .product-specs{margin-top:5mm!important}
 .product-specs div{padding:3mm 2mm!important}
 .product-specs dt{font-size:14px!important;letter-spacing:.04em}
 .product-specs dd{font-size:26px!important;line-height:1.15}
 .product-prices{margin-top:3mm!important}
 .product-prices dt{min-height:0!important;font-size:14px!important;line-height:1.25}
 .product-prices dd{font-size:20px!important;line-height:1.3}
 .unit-price{display:block;font-size:13px!important;line-height:1.25;margin-top:1mm}
 .sensory-list{grid-template-columns:1fr!important;gap:3mm!important;margin-top:5mm!important}
 .sensory-list>div,.sensory-list>div+div:not(.ingredients){padding:0!important;border-left:0!important}
 .sensory-list h3{font-size:14px!important;margin-bottom:1mm;letter-spacing:.04em}
 .sensory-list p{font-size:18px!important;line-height:1.32}
 .sensory-list .ingredients{margin-top:0!important;padding-top:3mm!important}
 .sensory-list .ingredients p{font-size:17px!important}
 .claims{gap:1.5mm;margin-top:4mm}.claims li{padding:1mm 1.5mm;font-size:12px}
}
`;
(async()=>{
 const browser=await chromium.launch({headless:true});
 const qa=[];
 for(const [slug,url] of sites){
  const page=await browser.newPage({viewport:{width:1440,height:1120}});
  await page.goto(url,{waitUntil:'networkidle'});
  const source=await (await page.request.get(url+'/content.json')).json();
  fs.writeFileSync(path.join(tmp,`${slug}-content.json`),JSON.stringify(source,null,2));
  await page.locator(`[data-language="${language}"]`).click();
  await page.waitForFunction(({title,language})=>document.documentElement.lang===language&&document.querySelector('.hero h1').textContent===title,{title:source.story.title[language],language});
  await page.evaluate(async()=>{
   document.querySelectorAll('img[loading="lazy"]').forEach(i=>i.loading='eager');
   await document.fonts.ready;
   await Promise.all([...document.images].map(i=>i.decode()));
   document.querySelectorAll('.site-header,.category-intro,.packs-section,.site-footer').forEach(e=>e.remove());
   document.querySelectorAll('.product-chapter').forEach(e=>e.classList.remove('is-in-view'));
   document.querySelectorAll('.lineup-item').forEach(a=>a.href=new URL(a.getAttribute('href'),location.href).href);
  });
  await page.addStyleTag({content:overrides});
  await page.emulateMedia({media:'print'});
  const issues=await page.evaluate(()=>[...document.querySelectorAll('.product-copy,.hero-copy')].flatMap(e=>{const p=e.closest('.product-stage,.hero');const r=e.getBoundingClientRect(),pr=p.getBoundingClientRect();return r.height>pr.height-10?[{id:p.closest('section').id,height:r.height,pageHeight:pr.height}]:[]}));
  await page.pdf({path:path.join(tmp,`${slug}-large.pdf`),printBackground:true,preferCSSPageSize:true,displayHeaderFooter:false,margin:{top:0,right:0,bottom:0,left:0}});
  fs.writeFileSync(path.join(tmp,`${slug}.html`),await page.content());
  qa.push({slug,issues});console.log(JSON.stringify(qa.at(-1)));await page.close();
 }
 await browser.close();fs.writeFileSync(path.join(tmp,'qa.json'),JSON.stringify(qa,null,2));
 if(qa.some(x=>x.issues.length))process.exitCode=1;
})().catch(e=>{console.error(e);process.exitCode=1});
