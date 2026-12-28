const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url'),assert=require('node:assert/strict');
const env=process.env,out=env.RENDER||'tests/drop',root=path.resolve(env.DEST||'delivery');
fs.mkdirSync(out,{recursive:true});
(async()=>{
 const b=await chromium.launch({channel:'chrome',headless:true,args:['--disable-dev-shm-usage']});
 try{
  const c=await b.newContext({viewport:{width:1480,height:900},offline:true,hasTouch:true,reducedMotion:'reduce'});
  const p=await c.newPage(),bad=[];
  p.on('pageerror',e=>bad.push(e.message));
  p.on('console',m=>{if(m.type()==='error')bad.push(m.text().slice(0,172))});
  p.setDefaultTimeout(10000);
  await p.goto(pathToFileURL(path.join(root,'建模依据.html')).href+'#impact');
  await p.waitForSelector('#impact[data-frame]');
  const snap=async n=>p.locator('#dropGroup').screenshot({path:path.join(out,n+'.jpg'),quality:94});
  const frame=async i=>p.locator('#dropSeek').evaluate((u,i)=>{u.value=i;u.dispatchEvent(new Event('input'))},i);
  const opts=await p.locator('#dropChoice option').count();
  assert.equal(opts,7);await snap('profile');
  let frames=0;
  for(let i=0;i<opts;i++){
    await p.selectOption('#dropChoice',i+'');
    const n=+await p.getAttribute('#dropSeek','max');
    await frame(0);
    if(i===4)await snap('start');
    assert(await p.locator('#dropGlass').evaluate(m=>{
      const ctx=m.getContext('2d');
      const rgb=x=>Array.from(ctx.getImageData(x,652,1,1).data);
      return Math.abs(rgb(680)[1]-rgb(904)[1])<=15;
    }),'initially flat pool expected under each drop');
    const r=await p.locator('#dropSeek').evaluate((u,n)=>{
      const im=document.getElementById('dropGlass').getContext('2d');
      for(let frame=0;frame<=n;frame++){
        u.value=frame;u.dispatchEvent(new Event('input'));
        if(+document.getElementById('impact').dataset.frame!==frame)return -1;
        if(frame%12===0){
          const d=im.getImageData(232,10,1,762).data;
          if(d[1]===d[d.length-3])return -2;
        }
      }
      return n+1
    },n);
    assert.equal(r,n+1);frames+=r;
    if(i===4||i===1||i===6)await snap('last'+i);
  }
  await p.click('#dropHead');await p.click('#dropNext');assert.equal(await p.inputValue('#dropSeek'),'1');
  await p.click('#dropPlay');await p.waitForFunction(()=>+document.querySelector('#dropSeek').value>6);
  await p.click('#dropPlay');assert.equal(await p.getAttribute('#dropPlay','aria-pressed'),'false');
  for(const w of [390,320,667,844,1024]){
    await p.setViewportSize({width:w,height:805});await p.tap('#dropPrev');
    const width=await p.evaluate(()=>document.documentElement.scrollWidth);
    assert.equal(width,w);
    if(w===390)await snap('mobile');
  }
  assert.deepEqual(bad,[]);console.log('PASS',opts,'profiles',frames,'frames, 6 sizes, desktop and touch')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
