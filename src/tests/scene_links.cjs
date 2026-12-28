/* Follow film frames into the corresponding local scene, with no network. */
const fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url');
const {chromium}=require('playwright'),assert=require('node:assert/strict');
const root=path.resolve(process.env.DEST||'delivery'),shots=process.env.RENDER||'tests/sceneLinks';
fs.mkdirSync(shots,{recursive:true});
(async()=>{
 const b=await chromium.launch({headless:true,channel:'chrome',args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan','--ignore-gpu-blocklist','--disable-vulkan-surface','--disable-dev-shm-usage','--disable-background-timer-throttling','--disable-renderer-backgrounding']});
 const err=[];
 try{
   const ctx=await b.newContext({offline:true,viewport:{width:1548,height:980},hasTouch:true,reducedMotion:'reduce'});
   const p=await ctx.newPage();
   p.setDefaultTimeout(65000);
   p.on('pageerror',e=>err.push(e.stack));p.on('console',m=>{if(m.type()==='error')err.push(m.text().slice(0,300))});
   p.on('request',r=>{if(/^https?:/.test(r.url()))err.push('network '+r.url())});
   const home=pathToFileURL(path.join(root,'打开校园.html')).href;
   const shot=label=>p.screenshot({path:path.join(shots,label+'.jpg'),quality:92});
   await p.goto(home+'#film');
   await p.click('#start');await p.waitForFunction(()=>document.querySelector('video').currentTime>.12);
   await p.evaluate(()=>document.querySelector('video').pause());
   const result=await p.evaluate(async()=>{
     const movie=document.getElementById('movie'),at=id=>document.getElementById(id);
     const bad=[];
     for(const [a,b,id,name,k] of C.shots){
        movie.currentTime=(a+b)/48;
        movie.dispatchEvent(new Event('timeupdate'));
        const pan=new URL(at('panHere').href),walk=new URL(at('walkHere').href);
        if(walk.searchParams.get('go')!==id||pan.hash!=='#'+id+'/'+k||at('placeTitle').textContent!==name||!C.spheres[id].includes(k))bad.push([a,id,name,k,walk.href,pan.hash]);
     }
     return {n:C.shots.length,bad};
   });
   assert.equal(result.n,58);assert.deepEqual(result.bad,[]);
   const seek=async t=>p.evaluate(t=>new Promise(res=>{
     const movie=document.querySelector('video');
     movie.addEventListener('seeked',()=>res(movie.currentTime),{once:true});movie.currentTime=t;
   }),t);
   await seek(38.6);assert.equal(await p.locator('#panHere').evaluate(a=>a.hash),'#spring/day');
   await seek(79.75);
   const minute=await p.locator('#walkHere').evaluate(a=>+new URL(a.href).searchParams.get('minute'));
   assert.ok(Math.abs(minute-763)<=4,minute);
   const focus=()=>p.locator('#onLocation').evaluate(e=>e.scrollIntoView({block:'end',behavior:'instant'}));
   await focus();await shot('film');
   await p.setViewportSize({width:390,height:844});await focus();await shot('phone');
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
   await p.setViewportSize({width:1548,height:980});await p.click('#walkHere');
   await p.waitForSelector('#dayPanel');await p.waitForSelector('#hud');
   assert.equal(await p.inputValue('#sunDate'),'2026-12-22');
   assert.equal(+(await p.inputValue('#sunMinute')),minute);
   assert.equal(await p.evaluate(()=>typeof game),'undefined');
   await p.waitForTimeout(950);await shot('enter');
   await p.goto(home+'#daylight');
   await p.waitForFunction(()=>document.querySelector('#seasonSummer').naturalWidth===1920);
   await p.locator('#natureSwitch').evaluate(e=>e.scrollIntoView({block:'start'}));
   await shot('pair');
   if(err.length)throw Error(err.slice(0,3).join('\n'));
   console.log('PASS',result.n,'links, winter date 2026-12-22, minute',minute,', live walk, linked comparison');
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
