const {chromium}=require('playwright'), fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url'),assert=require('node:assert/strict');
const env=process.env, dir=env.RENDER||'tests/portal',root=path.resolve(env.DEST||'web/start');
const url=name=>pathToFileURL(path.join(root,name)).href;
fs.mkdirSync(dir,{recursive:true});
(async()=>{
const b=await chromium.launch({headless:true,channel:'chrome',args:['--disable-background-timer-throttling','--disable-backgrounding-occluded-windows','--disable-renderer-backgrounding','--disable-dev-shm-usage']});
try{
 const ctx=await b.newContext({viewport:{width:1480,height:930},offline:true,hasTouch:true,reducedMotion:'reduce'});
 const p=await ctx.newPage(),errors=[],requests=[];
 let tag='desktop';
 p.on('pageerror',e=>errors.push(String(e)));
 p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,200))});
 p.on('requestfailed',r=>{if(!r.url().endsWith('.mp4')&&!r.failure()?.errorText?.includes('ABORTED'))requests.push(decodeURI(r.url()).slice(-90))});
 p.setDefaultTimeout(20000);
 const ss=async(name,sel)=>{
    const o={type:'jpeg',path:path.join(dir,tag+'-'+name+'.jpg'),quality:91,animations:'disabled'};
    if(sel)await p.locator(sel).screenshot(o);else await p.screenshot(o)
 };
 const settled=async()=>p.waitForFunction(()=>Array.from(document.images).filter(i=>{const a=i.getBoundingClientRect();return a.top<innerHeight&&a.bottom>0&&i.src}).every(i=>i.complete&&i.naturalWidth));
 async function clean(which){
    const bad=await p.evaluate(()=>[document.documentElement.scrollWidth,innerWidth].concat([...document.querySelectorAll('h1,.bar,.choices,.vTop,.vBottom,.actions,.noteNav,.projection,.tile')].filter(i=>{let r=i.getBoundingClientRect();return r.left< -2||r.right>innerWidth+2}).map(x=>x.className)));
    assert.ok(bad[0]<=bad[1]+2&&bad.length===2,which+' overflow '+bad)
 }
 async function scroll(s){await p.locator(s).evaluate(a=>a.scrollIntoView({block:'start',behavior:'instant'}));await settled()}
 await p.goto(url('打开校园.html'));
 await p.waitForSelector('#scenery .lit');await p.locator('#scenery .lit').evaluate(i=>i.decode());await p.waitForFunction(()=>+getComputedStyle(document.querySelector('#scenery .lit')).opacity>.95);
 const all=await p.locator('#photos button').count();assert.ok(all>1);
 await clean('desk');await ss('cover');
 const count=await p.locator('#period button').count();
 for(let i=0;i<count;i++){
  const k=await p.locator('#period button').nth(i).getAttribute('data-k');
  await p.click('#period button[data-k="'+k+'"]');
  await p.waitForSelector('#scenery .lit[data-scene="'+k+'"]');
  assert((await p.getAttribute('#enter360','href')).endsWith('/'+k))
 }
 await scroll('#film');await ss('film');
 if(env.VIDEO!=='0'){
  await p.click('#start');await p.waitForFunction(()=>{const m=document.getElementById('movie');return m.currentTime>.12&&m.readyState>1&&[1920,3840].includes(m.videoWidth)});
  const meta=await p.locator('video').evaluate(v=>{v.pause();return [v.duration,v.videoWidth,v.videoHeight]});
  const seeks=[];
  for(const t of [.88,.08,.65,.33]){
    const got=await p.locator('video').evaluate((v,t)=>new Promise((r,j)=>{let h=setTimeout(()=>j(Error('seek')),14000);v.addEventListener('seeked',()=>{clearTimeout(h);r(v.currentTime)},{once:true});v.currentTime=t}),meta[0]*t);
    assert(Math.abs(got-meta[0]*t)<.18,'seek failed');seeks.push(+got.toFixed(3));
  }
  if(env.FINAL){const n=await p.locator('#cuts button').count(); await p.locator('#cuts button').nth(n-1).click();await p.waitForFunction(()=>document.querySelector('#cuts button:last-child').getAttribute('aria-current')==='true');await p.locator('video').evaluate(v=>v.pause())}
  assert.equal(meta[0],240);assert.equal(meta[1]*9,meta[2]*16);console.log('H.264',meta,'seek',seeks)
 }
 await scroll('#try');await ss('practice');
 if(await p.locator('#wxScenarios button').count()){
   await p.waitForFunction(()=>document.getElementById('weatherImage').naturalWidth===2240);
   const world=await p.evaluate(async()=>{
     const q=x=>document.getElementById(x),weather=[];
     for(let item of C.moments){
        const [sky,label,go,mode,wind,dir,place]=item;
        Array.from(q('wxScenarios').children).find(b=>b.textContent===label).click();
        const uri=new URL(q('wxEnter').href),params=uri.searchParams;
        if(params.get('go')!==go||params.get('weather')!==sky||params.get('mode')!==mode||+params.get('wind')!==wind||+params.get('dir')!==dir)throw Error('Bad link '+sky);
        const img=new Image(); img.src='校园图集/预览/weather-'+sky+'.webp';await img.decode();if(!img.naturalWidth)throw Error('Missing preview '+sky);weather.push(sky);
     }
     q('wxSpeed').value=17;q('wxSpeed').dispatchEvent(new Event('input'));q('wxFrom').value=180;q('wxFrom').dispatchEvent(new Event('change'));
     if(!q('wxEnter').href.includes('wind=17&dir=180'))throw Error('wind control');
     q('restoreWx').click();q('wxScenarios').firstChild.click();
     return weather.length
   });
   assert.equal(world,12);console.log('weather',world);
   await p.waitForFunction(()=>document.getElementById('wxPlace').textContent===C.moments[0][6]);
   await scroll('#weatherDesk');await ss('weather');
   if(await p.isVisible('#sunPage')){
     await p.click('#sunPage');
     await p.waitForFunction(()=>document.getElementById('seasonWinter').naturalWidth>1200);
     await scroll('#natureSwitch');await ss('daylight');await clean('solar pair');
     await p.click('#sunAnim');
     await p.waitForFunction(()=>+document.getElementById('civilMinute').value>900);
     await p.click('#sunAnim');
     await p.locator('#sunViews button').nth(1).click();
     await p.evaluate(()=>{const t=document.getElementById('civilMinute');t.value=615;t.dispatchEvent(new Event('input'))});
     await p.waitForFunction(()=>document.getElementById('hourMark').textContent==='10:15');
     for(const [code,day] of [['Summer','2026-06-21'],['Winter','2026-12-22']]){
        const href=await p.locator('#to'+code).evaluate(a=>a.href);
        const q=new URL(href).searchParams;
        assert.equal(q.get('go'),'class_window');assert.equal(q.get('date'),day);assert.equal(q.get('minute'),'615');
        await p.locator('#season'+code).evaluate(a=>a.decode());
     }
     await p.click('#rainPage');console.log('solar pair: hours, playback, linked dates');
   }
   await p.evaluate(async()=>{const a=[...document.querySelectorAll('.tile img')];for(let i of a)i.loading='eager';await Promise.all(a.map(i=>i.decode()))});
   await scroll('#activities');await ss('places');
 }
 for(const d of await p.locator('.manual summary').all()){await d.click();assert(await d.evaluate(n=>n.parentNode.open));await d.click()}
 await scroll('#album');await ss('album');
 await p.click('#areas button:nth-child(3)');await p.fill('#search','教室');assert(await p.locator('.print').count()>0);await p.click('.print');
 await p.waitForFunction(()=>document.getElementById('viewer').open&&!document.getElementById('stage').classList.contains('waiting'));await ss('focused');
 await p.click('#zoom');assert(await p.locator('#stage').evaluate(e=>e.classList.contains('zoomed')));
 await p.keyboard.press('0');await p.keyboard.press('Escape');await p.fill('#search','');await p.click('#areas button:first-child');
 assert.equal(await p.locator('.print').count(),all);
 await p.locator('#photos button').first().click();
 await p.keyboard.press('ArrowRight');const next=await p.textContent('#num');assert(next.startsWith('02 /'));
 await p.keyboard.press('ArrowLeft');await p.waitForFunction(()=>!document.querySelector('#stage.waiting'));
 if(await p.locator('#vLights button').count()>1){await p.click('#vLights button:nth-child(2)');await p.waitForFunction(()=>!document.querySelector('#stage.waiting'))}
 await p.keyboard.press('Escape');
 await p.goto(url('建模依据.html')+'#gate_drone');
 await p.waitForFunction(()=>document.getElementById('pick').value==='gate_drone');
 await p.selectOption('#pick','class_front');await ss('find');await scroll('#align');await ss('markers');
 const buttons=await p.locator('#fitTabs button').all();
 assert(buttons.length>=9);
 let markCount=0;
 for(let bt of buttons){
   await bt.click();await p.locator('#fitImg').evaluate(img=>img.decode());
   let data=await p.evaluate(()=>{
      let key=document.querySelector('#fitTabs [aria-pressed=true]').dataset.k,q=C.projections[key],svg=document.querySelector('#dots'),img=document.querySelector('#fitImg');
      let b=img.getBoundingClientRect(),pts=svg.querySelectorAll('g').length;
      return [pts,pts===q.marks.length&&Math.abs(b.width*q.h/q.w-b.height)<.5&&Math.abs(img.naturalWidth*q.h/q.w-img.naturalHeight)<1.25&&svg.viewBox.baseVal.height===q.h&&svg.viewBox.baseVal.width===q.w,document.querySelector('#fitLarge').href]
   });
   assert(data[1]);assert(fs.existsSync(require('node:url').fileURLToPath(data[2])));
   markCount+=data[0];
 }
 console.log('alignment',buttons.length,markCount);
 const input=await p.evaluate(()=>document.getElementById('fitLarge').href);
 await p.setInputFiles('#localFile',require('node:url').fileURLToPath(input));
 await p.waitForSelector('#fitSlide');
 await p.locator('#split').evaluate(u=>{u.value=30;u.dispatchEvent(new Event('input'))});
 assert.equal(await p.locator('#projection').evaluate(e=>e.style.getPropertyValue('--cut')),'30%');
 await p.locator('#projection').scrollIntoViewIfNeeded();
 let b1=await p.locator('#projection').boundingBox();
 await p.mouse.move(b1.x+.2*b1.width,b1.y+.5*b1.height);await p.mouse.down();
 await p.mouse.move(b1.x+.65*b1.width,b1.y+.5*b1.height);await p.mouse.up();
 assert(Math.abs(+await p.inputValue('#split')-65)<.3);
 await ss('slider');
 await buttons[0].click();assert(await p.locator('#fitSlide').isHidden());
 await p.click('#markers');assert.equal(await p.getAttribute('#markers','aria-pressed'),'false');
 await p.click('summary');assert(await p.locator('.referencesList li').count()>=40);
 await clean('notes');
 if(env.FINAL){
   const local=new Set(),links=await p.evaluate(()=>[...document.links].map(x=>x.href).filter(l=>l.startsWith('file:')));
   for(const href of links)local.add(require('node:url').fileURLToPath(href));
   await p.goto(url('打开校园.html'));
   for(const f of await p.evaluate(()=>C.views.flatMap(v=>Object.values(v.file)).concat([...document.links].filter(x=>x.hasAttribute('href')).map(x=>x.href)).filter(x=>!x.startsWith('http'))))local.add(f.startsWith('file:')?require('node:url').fileURLToPath(f):path.join(root,f));
   for(const f of local)assert(fs.existsSync(f),'missing '+f);
   console.log('verified',local.size,'local destinations')
 }
 for (const [w,h] of [[390,844],[320,627],[667,375],[844,390],[1024,768]]){
   tag='w'+w;await p.setViewportSize({width:w,height:h});
   await p.goto(url('打开校园.html'));await p.waitForSelector('#scenery .lit');await p.locator('#scenery .lit').evaluate(i=>i.decode());await p.waitForFunction(()=>+getComputedStyle(document.querySelector('#scenery .lit')).opacity>.95);await clean(tag);await ss('cover');
   if(w===390&&await p.isVisible('#sunPage')){
     await p.tap('#sunPage');await p.waitForFunction(()=>document.getElementById('seasonWinter').naturalWidth>1200);
     await scroll('#natureSwitch');await ss('daylight');await clean('mobile solar');await p.tap('#rainPage');
   }
   await scroll('#album');if(w===390)await ss('album');
   await p.locator('.print').first().tap();await p.waitForFunction(()=>!document.querySelector('#stage.waiting'));await clean('viewer '+w);
   if(w!==1024)await ss('picture');await p.locator('#close').tap();
   await p.goto(url('建模依据.html'));await clean('source '+w);await scroll('#align');if(w===390)await ss('align');
   await p.goto(url('打开校园.html')+'#view/class_front/day');await p.waitForSelector('dialog[open]');assert.equal(await p.getAttribute('#vSphere','href'),'全景校园/全景校园.html#class_front/day')
 }
 if(errors.length||requests.length)throw Error(JSON.stringify({errors:errors.slice(0,5),requests:requests.slice(0,5)}));
 console.log('PASS portal',all,'images',count,'lights, 6 layouts, filters, gallery, mark comparison, guide, zoom & deep links')
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
