const {chromium}=require('playwright'), fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url'),assert=require('node:assert/strict');
const env=process.env, dir=env.RENDER||'tests/flow',root=path.resolve(env.DEST||'delivery');
const url=pathToFileURL(path.join(root,'建模依据.html')).href+'#water';
fs.mkdirSync(dir,{recursive:true});
(async()=>{
 const b=await chromium.launch({headless:true,channel:'chrome',args:['--disable-dev-shm-usage']});
 try {
  const ctx=await b.newContext({viewport:{width:1510,height:971},offline:true,hasTouch:true,reducedMotion:'reduce'});
  const p=await ctx.newPage(),bad=[];
  p.on('pageerror',e=>bad.push(e.message));
  p.on('console',m=>{if(m.type()==='error')bad.push(m.text().slice(0,222))});
  p.setDefaultTimeout(9000);
  await p.goto(url);
  const wait=i=>p.waitForFunction(i=>document.querySelector('#water').dataset.frame===i+'',i);
  const snap=name=>p.locator('#water').screenshot({path:path.join(dir,name+'.jpg'),quality:91});
  const scrub=async i=>{await p.locator('#jetRange').evaluate((e,i)=>{e.value=i;e.dispatchEvent(new Event('input'))},i);await wait(i)};
  await wait(0);
  await p.click('#waterPanel');await p.waitForSelector('#waterLevel');
  assert.equal(await p.textContent('#jetDepth'),'+0.13 mm');
  await snap('fountain');
  await p.click('#jetStep');await wait(1);await p.click('#jetBack');await wait(0);
  for(let i of [17,35,71]){
    await scrub(i);
    const size=await p.evaluate(()=>Array.from(document.querySelectorAll('.jetPair img')).map(im=>[im.naturalWidth,im.naturalHeight,im.src.slice(-6)]));
    assert.deepEqual(size,[[1920,1080,i+'.jpg'],[2560,1440,i+'.jpg']]);
    console.log(i,await p.textContent('#jetTime'),await p.textContent('#jetDepth'))
  }
  assert.equal(await p.textContent('#jetDepth'),'+0.88 mm');
  await p.click('#waterLevel');await p.keyboard.press('ArrowLeft');
  assert.notEqual(await p.textContent('#jetDepth'),'+0.88 mm');
  const r=await p.locator('#waveChart').boundingBox();
  assert(Math.abs(r.width/r.height-530/141)<.02);
  await p.click('#waveChart',{position:{x:r.width*(15+36/71*500)/530,y:r.height*.5}});await wait(36);
  await p.selectOption('#jetRate','24');await scrub(0);
  await p.evaluate(()=>{window.seen=[];new MutationObserver(()=>window.seen.push(+document.getElementById('water').dataset.frame)).observe(document.getElementById('water'),{attributes:true,attributeFilter:['data-frame']})});
  const at=Date.now();
  await p.click('#jetPlay');
  try{await p.waitForFunction(()=>document.querySelector('#water').dataset.frame==='71',null,{timeout:20000})}
  catch(e){console.log(await p.evaluate(()=>[window.seen?.length,document.querySelector('#water').dataset.frame,document.querySelector('#jetPlay').textContent,document.getElementById('jetIssue').textContent]),bad.slice(0,2));throw e}
  console.log('elapsed',Date.now()-at);assert.equal(await p.textContent('#jetPlay'),'重播');
  assert.deepEqual(await p.evaluate(()=>window.seen),Array.from({length:71},(_,i)=>i+1));
  await p.click('#jetPlay');await p.waitForTimeout(195);await p.click('#jetPlay');assert.equal(await p.getAttribute('#jetPlay','aria-pressed'),'false');
  for(const w of [390,320,667,820,1024]){
    await p.setViewportSize({width:w,height:798});await p.tap('#waterLevel');
    const width=await p.evaluate(()=>document.documentElement.scrollWidth);
    assert.equal(width,w,'overflow at '+w+', was '+width);
    if(w===390)await snap('phone');
  }
  assert.deepEqual(bad,[]);console.log('PASS synchronized pair 72 x 2, probe, autoplay, pause, step, replay, touch and 6 layouts');
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
