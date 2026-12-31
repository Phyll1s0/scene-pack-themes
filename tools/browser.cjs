/* Run against a local static server or the public site. No clicks send or install anything. */
const {chromium,webkit}=require('playwright');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const catalog=JSON.parse(fs.readFileSync(path.join(__dirname,'../docs/catalog.json'),'utf8')).themes;
const url=new URL(process.env.BASE||'http://127.0.0.1:8000/');
const quick=process.env.QUICK==='1';
const target=process.env.WEBKIT==='1'?'webkit':'chrome';
const asURL=(tail='')=>new URL(tail,url.href).href;
const layout=async (p,context)=>{
 const widths=await p.evaluate(()=>[document.documentElement.scrollWidth,window.innerWidth]);
 assert(widths[0]<=widths[1]+1,context+' overflow '+widths);
 const crop=await p.locator('a:visible,button:visible,input:visible').evaluateAll(nodes=>nodes.filter(el=>{
  const r=el.getBoundingClientRect();
  return r.x < -1 || r.right > innerWidth+1 || ((el.tagName==='BUTTON'||el.classList.contains('button')) && el.scrollWidth>el.clientWidth+2);
 }).map(e=>e.className+' '+e.textContent.trim().slice(0,30)));
 assert.deepEqual(crop,[],context+' controls '+crop.join(', '));
};
const loaded=async(p,css)=>p.waitForFunction(selector=>{
 let image=document.querySelector(selector);
 return !!image && image.complete && image.naturalWidth>0;
},css,{timeout:14000});
(async()=>{
 const browser=target==='chrome'?await chromium.launch({headless:true,channel:process.env.CHROME||'chrome'}):
   await webkit.launch({headless:true,...(process.env.WK && {executablePath:process.env.WK})});
 const fail=[],bad=[],urls=new Map();
 let views=0,video=0;
 try{
   const page=await browser.newPage({locale:'zh-CN',viewport:{width:1366,height:850}});
   page.setDefaultTimeout(9000);
   page.on('pageerror',err=>fail.push(err.message));
   page.on('request',r=>{
     const candidate=new URL(r.url());
     // WebKit materializes the native video controls as same-origin memory blobs.
     if(candidate.protocol==='blob:' && candidate.origin===url.origin)return;
     if(!r.url().startsWith(url.href) && candidate.protocol!=='data:')bad.push(r.url());
   });
   page.on('response',r=>{urls.set(r.url(),r.status());if(r.status()>=400)fail.push(r.status()+' '+r.url())});
   await page.goto(asURL());
   await loaded(page,'.slide:not([hidden]) .panorama');
   await loaded(page,'.brand img');
   assert.equal(await page.locator('.brand img').evaluate(img=>img.naturalWidth),128);
   assert.equal(await page.locator('[data-theme]:visible').count(),catalog.length);
   await page.keyboard.press('/');
   assert(await page.locator('#query').evaluate(i=>i===document.activeElement));
   await page.locator('#query').fill('水宫 Google');
   assert.equal(await page.locator('[data-theme]:visible').count(),1);
   await page.locator('#query').fill('No matches 🧭');
   assert(await page.locator('.empty').isVisible());
   await page.locator('.reset').click();
   await page.locator('[data-category-filter="原神"]').click();
   assert.equal(await page.locator('[data-theme]:visible').count(),catalog.filter(t=>t.collection==='原神').length);
   await page.locator('[data-save="fontaine"]').first().click();
   await page.reload();
   await page.locator('[data-category-filter="saved"]').click();
   assert.equal(await page.locator('[data-theme]:visible').count(),1);
   await page.locator('[data-save="fontaine"]').first().click();
   assert.equal(await page.locator('[data-theme]:visible').count(),0);
   await page.locator('.reset').click();
   assert.equal(await page.locator('.submit').getAttribute('href'),'https://github.com/Phyll1s0/scene-pack-themes/issues/new?template=theme.yml');
   const sizes=quick?[390,1440]:[320,360,375,390,430,560,590,591,720,741,768,820,920,980,1024,1180,1366,1536,1920];
   for(const width of sizes) {
     await page.setViewportSize({width,height:width>=740?880:780});
     for(const t of catalog.filter(t=>t.featured)) {
       const current=page.locator('.slide:visible');
       assert.equal(await current.getAttribute('data-slide'),t.id);
       await layout(page,'home '+width+' '+t.id);
       await page.locator('[data-move="1"]').click();
     }
   }
   await page.locator('[data-phase="night"]').click();
   await loaded(page,'.slide:not([hidden]) .panorama');
   await page.locator('.open-theme:visible').click();
   await page.waitForURL(/fontaine\/\?phase=night/);
   assert.equal(await page.locator('[data-phase="night"]').getAttribute('aria-pressed'),'true');
   await page.locator('[data-action="menu"]').first().click();
   await loaded(page,'.screen');
   assert.equal(await page.locator('[data-view="menu"]').getAttribute('aria-pressed'),'true');
   await page.keyboard.press('Escape');
   await page.keyboard.press('b');
   assert.equal(await page.locator('[data-view="inventory"]').getAttribute('aria-pressed'),'true');
   await page.keyboard.press('m');
   assert.equal(await page.locator('[data-view="atlas"]').getAttribute('aria-pressed'),'true');
   await page.locator('.expand').click();
   assert(await page.locator('dialog[open] #stage').isVisible());
   await page.keyboard.press('Escape');
   await page.waitForSelector('#inline-stage .screen');
   assert(!await page.locator('dialog').isVisible());
   assert.equal(await page.locator('[data-view="atlas"]').getAttribute('aria-pressed'),'true');
   assert(![...urls.keys()].some(u=>u.includes('/videos/') || u.endsWith('.scenepack')));
   for(const t of catalog) {
     await page.goto(asURL(t.id+'/'),{waitUntil:'domcontentloaded'});
     await loaded(page,'.screen');
     assert.equal(await page.locator('h1').innerText(),t.title);
     assert.equal(await page.locator('.download').getAttribute('href'),t.download.url);
     assert.deepEqual(await page.locator('.alt-download').evaluateAll(links=>links.map(a=>a.href)),t.alternatives.map(a=>a.url));
     await page.locator('summary').click();
     assert.deepEqual(await page.locator('code').allTextContents(),[t.download,...t.alternatives].map(p=>p.sha256));
     for (const width of quick?[390,1366]:[320,390,560,768,921,1024,1366,1920]){
        await page.setViewportSize({width,height:852});
        await layout(page,t.id+' '+width);
     }
     for(const view of t.previews) {
       const btn=page.locator('[data-view="'+view+'"]');
       await btn.click();
       if(view==='unlock'||view==='lock'){
         await page.waitForFunction(()=>{const v=document.querySelector('video'); return v.readyState>=2 && v.videoWidth>0 && v.currentTime>0},{},{timeout:18000});
         const source=(t.videoSource||t.id)+'-'+view+'.mp4';
         assert.equal(await page.locator('video').evaluate(v=>v.currentSrc),asURL('videos/'+source));
         assert(await page.locator('video').evaluate(v=>v.muted));
         assert.equal(await page.locator('video').evaluate(v=>v.loop),view==='lock');
         video++;
         continue;
       }
       for(const phase of (view==='google'?[null]:quick?[t.phase]:t.phases)){
         if(phase)await page.locator('[data-phase="'+phase+'"]').click();
         await loaded(page,'.screen');
         assert.equal(await page.locator('.media-fail').isVisible(),false);
         if(phase&&view!=='art'&&view!=='finder')assert.match(await page.locator('.screen').getAttribute('src'),new RegExp('-'+view+'\\.webp$'));
         views++;
       }
     }
     await page.locator('[data-view]').first().click();
     await page.locator('.expand').click();
     await page.locator('.shrink').click();
     await page.waitForSelector('#inline-stage .screen');
     console.log(target,t.id,views,'views,',video,'movies');
   }
   await page.goto(asURL('guide/'));
   assert(await page.locator('.guide-body').isVisible());
   for(const width of [320,820,1390]){await page.setViewportSize({width,height:800});await layout(page,'guide '+width)}
   assert.deepEqual(bad,[]);
   assert.deepEqual(fail,[]);
   console.log('PASS',target,url.hostname,'views',views,'movies',video,'responses',urls.size,'outside requests',bad.length);
 } catch(err) {
    console.error(target,'failed',String(err).slice(0,720),fail.slice(-4),bad.slice(-4));
    if(process.env.SNAPSHOT) await browser.contexts()[0].pages()[0].screenshot({path:process.env.SNAPSHOT});
    process.exitCode=1;
 } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
