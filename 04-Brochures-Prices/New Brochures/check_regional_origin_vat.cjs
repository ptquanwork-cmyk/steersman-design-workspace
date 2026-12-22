const fs=require('fs');
const path=require('path');
const http=require('http');
const assert=require('assert/strict');
const {chromium}=require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const root=__dirname;
const work=path.join(root,'tmp/central-short-2026-10-23');
const qaDir=path.join(work,'web-qa');
const types={'.html':'text/html','.js':'text/javascript','.json':'application/json','.css':'text/css','.svg':'image/svg+xml','.webp':'image/webp','.png':'image/png','.woff2':'font/woff2','.pdf':'application/pdf'};
const server=http.createServer((req,res)=>{
  const file=path.join(root,decodeURIComponent(new URL(req.url,'http://localhost').pathname).replace(/^\//,''));
  const target=file.endsWith(path.sep)?path.join(file,'index.html'):file;
  if(!target.startsWith(root+path.sep)){res.writeHead(403);res.end();return;}
  fs.readFile(target,(error,body)=>{if(error){res.writeHead(404);res.end();return;}res.writeHead(200,{'Content-Type':types[path.extname(target)]||'application/octet-stream'});res.end(body);});
});
(async()=>{
  fs.mkdirSync(qaDir,{recursive:true});
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
  const port=server.address().port;
  const browser=await chromium.launch({headless:true});
  const results=[];
  for(const slug of ['saigon','central','northern']){
    const site=path.join(root,`steersman-brochure-${slug}-prices`);
    const data=JSON.parse(fs.readFileSync(path.join(site,'content.json'),'utf8'));
    const old=fs.readFileSync(path.join(work,'before',slug,'index.html'),'utf8').replaceAll('\r\n','\n');
    const current=fs.readFileSync(path.join(site,'index.html'),'utf8');
    let restored=current.replaceAll('\n          <p class="pricing-note" data-i18n="ui.priceNote">Prices exclude 10% VAT.</p>','');
    for(let i=0;i<8;i++){
      const recommendation=old.match(new RegExp(`<div><dt data-i18n="products\\.${i}\\.recommendedUnitLabel">[^<]+</dt><dd data-i18n="products\\.${i}\\.recommendedBottleCanPrice">[^<]+</dd></div>`))[0];
      restored=restored.replace('<div><dt data-i18n="ui.productLabels.origin">Country of origin</dt><dd data-i18n="meta.origin">Vietnam</dd></div>',recommendation);
    }
    assert.equal(restored,old,'Only requested HTML edits are permitted');
    for(const [kind,viewport] of [['desktop',{width:1440,height:1000}],['mobile',{width:390,height:844}]]){
      const context=await browser.newContext({viewport,reducedMotion:'reduce'});
      const page=await context.newPage();
      const errors=[];
      page.on('pageerror',e=>errors.push(String(e)));
      page.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
      await page.goto(`http://127.0.0.1:${port}/steersman-brochure-${slug}-prices/`,{waitUntil:'networkidle'});
      await page.waitForFunction(()=>document.querySelectorAll('[data-i18n="meta.origin"]').length===8);
      await page.evaluate(async()=>{await document.fonts.ready;for(const img of document.images)img.loading='eager';await Promise.all([...document.images].map(i=>i.decode()))});
      for(const lang of ['en','vi']){
        await page.locator(`[data-language="${lang}"]`).click();
        assert.equal(await page.locator('html').getAttribute('lang'),lang);
        assert.equal(await page.locator('[data-i18n="meta.origin"]').count(),8);
        assert.deepEqual(await page.locator('[data-i18n="meta.origin"]').allTextContents(),Array(8).fill(data.meta.origin[lang]));
        assert.deepEqual(await page.locator('.pricing-note').allTextContents(),Array(8).fill(data.ui.priceNote[lang]));
        assert.equal(await page.locator('[data-i18n*="recommended"]').count(),0);
        assert.doesNotMatch(await page.locator('body').innerText(),/recommended selling|giá bán lẻ đề xuất/i);
        for(let i=0;i<8;i++)for(const key of ['bottleCanPrice','boxOf24Price','kegPrice'])assert.equal(await page.locator(`[data-i18n="products.${i}.${key}"]`).innerText(),data.products[i][key]);
        assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false,'Horizontal overflow');
        await page.locator('[data-filter="craft-beer"]').click();
        assert.equal(await page.locator('.lineup-grid > li:visible').count(),4);
        await page.locator('[data-filter="hard-soda"]').click();
        assert.equal(await page.locator('.lineup-grid > li:visible').count(),4);
        await page.locator('[data-filter="all"]').click();
        assert.equal(await page.locator('.lineup-grid > li:visible').count(),8);
        await page.locator('.primary-nav a[href="#craft-beer"]').click({force:true});
        await page.locator('.product-stage').first().screenshot({path:path.join(qaDir,`${slug}-${kind}-${lang}.png`)});
        results.push({region:slug,viewport:kind,language:lang,product_prices:24,origin_count:8,vat_count:8,retail_removed:true,filters_passed:true,errors:[...errors]});
      }
      assert.deepEqual(errors,[]);
      await page.evaluate(()=>{window.__printed=false;window.print=()=>{window.__printed=true}});
      await page.locator('[data-export-pdf]').click({force:true});
      await page.waitForFunction(()=>window.__printed===true);
      await context.close();
    }
    console.log('BROWSER OK',slug);
  }
  await browser.close();
  fs.writeFileSync(path.join(qaDir,'results.json'),JSON.stringify(results,null,2));
})().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>server.close());
