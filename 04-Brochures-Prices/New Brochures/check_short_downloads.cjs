const fs=require('fs');
const path=require('path');
const http=require('http');
const crypto=require('crypto');
const assert=require('assert/strict');
const {chromium}=require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const root=__dirname, work=path.join(root,'tmp/regional-short-downloads-2026-10-23'), qaDir=path.join(work,'web-qa');
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const liveMode=process.argv.includes('--live');
let browser;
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
  browser=await chromium.launch({headless:true});
  const results=[];
  for(const item of JSON.parse(fs.readFileSync(path.join(work,'baseline.json'),'utf8'))){
    const slug=item.slug, site=path.join(root,`steersman-brochure-${slug}-prices`);
    const old=fs.readFileSync(path.join(work,'before',slug,'index.html'),'utf8').replaceAll('\r\n','\n');
    const current=fs.readFileSync(path.join(site,'index.html'),'utf8');
    const block=fs.readFileSync(path.join(work,`${slug}-download-block.html`),'utf8').replaceAll('\r\n','\n');
    assert.equal(current.replace(block,''),old);
    const oldData=JSON.parse(fs.readFileSync(path.join(work,'before',slug,'content.json'),'utf8'));
    const data=JSON.parse(fs.readFileSync(path.join(site,'content.json'),'utf8'));
    const restored=structuredClone(data);delete restored.ui.shortBrochure;assert.deepEqual(restored,oldData);
    for(const [rel,hash] of Object.entries(item.files))if(!['index.html','content.json','styles.css'].includes(rel))assert.equal(sha(fs.readFileSync(path.join(site,rel))),hash,rel);
    assert.ok(fs.readFileSync(path.join(site,'styles.css'),'utf8').startsWith(fs.readFileSync(path.join(work,'before',slug,'styles.css'),'utf8')));
    const viewports=liveMode ? [['mobile',{width:390,height:844}]] : [['desktop',{width:1440,height:1000}],['tablet',{width:768,height:1024}],['mobile',{width:390,height:844}]];
    for(const [kind,viewport] of viewports){
      const context=await browser.newContext({viewport,reducedMotion:'reduce',acceptDownloads:true});
      const page=await context.newPage(), errors=[];
      page.on('pageerror',e=>errors.push(String(e)));page.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
      await page.goto(liveMode ? item.url+'/' : `http://127.0.0.1:${server.address().port}/steersman-brochure-${slug}-prices/`,{waitUntil:liveMode?'domcontentloaded':'networkidle',timeout:60000});
      await page.waitForFunction(()=>document.querySelector('[data-i18n="ui.shortBrochure.title"]')?.textContent==='Download the short brochure');
      await page.evaluate(()=>document.fonts.ready);
      for(const lang of ['en','vi']){
        await page.locator(`[data-language="${lang}"]`).click();
        assert.equal(await page.locator('#short-brochure-title').innerText(),data.ui.shortBrochure.title[lang]);
        assert.equal(await page.locator('.short-brochure-actions a').count(),2);
        assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
        const overflow=await page.locator('.short-brochure-downloads').evaluate(el=>[...el.querySelectorAll('h2,p,a')].some(e=>e.scrollWidth>e.clientWidth+1));
        assert.equal(overflow,false);
        const downloads=[];
        for(const pdfLang of ['vi','en']){
          const link=page.locator(`.short-brochure-actions a[lang="${pdfLang}"]`);
          const filename=`STEERSMAN_${item.label}_Short_A6_${pdfLang.toUpperCase()}.pdf`;
          console.log(liveMode?'LIVE DOWNLOAD':'LOCAL DOWNLOAD',slug,kind,lang,pdfLang);
          const event=page.waitForEvent('download',{timeout:60000});
          await link.click();const download=await event;
          assert.equal(download.suggestedFilename(),filename);
          assert.equal(await download.failure(),null);
          assert.equal(sha(fs.readFileSync(await download.path())),sha(fs.readFileSync(path.join(site,'pdf',filename))));
          downloads.push(filename);
        }
        await page.locator('.short-brochure-downloads').screenshot({path:path.join(qaDir,`${liveMode?'live-':''}${slug}-${kind}-${lang}.png`)});
        results.push({region:slug,viewport:kind,language:lang,downloaded_and_hash_verified:downloads,other_content_unchanged:true,errors:[...errors]});
      }
      await page.locator('.short-brochure-actions a').first().focus();
      assert.equal(await page.locator('.short-brochure-actions a').first().evaluate(el=>el===document.activeElement),true);
      await page.emulateMedia({media:'print'});assert.equal(await page.locator('.short-brochure-downloads').isVisible(),false);await page.emulateMedia({media:'screen'});
      await page.locator('[data-filter="craft-beer"]').click();assert.equal(await page.locator('.lineup-grid > li:visible').count(),4);
      await page.locator('[data-filter="all"]').click();assert.equal(await page.locator('.lineup-grid > li:visible').count(),8);
      await page.evaluate(()=>{window.__printed=false;window.print=()=>{window.__printed=true}});
      await page.locator('[data-export-pdf]').click({force:true});await page.waitForFunction(()=>window.__printed===true);
      assert.deepEqual(errors,[]);await context.close();
    }
    console.log('DOWNLOADS AND PRESERVATION OK',slug);
  }
  await browser.close();fs.writeFileSync(path.join(qaDir,liveMode?'live-results.json':'results.json'),JSON.stringify(results,null,2));
})().catch(e=>{console.error(e);process.exitCode=1}).finally(async()=>{await browser?.close();server.close()});
