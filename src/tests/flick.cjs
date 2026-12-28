// Verify actual keyboard / touch release input and compare with rigid body spin.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),{chromium}=require('playwright');
const env=process.env,dir=env.RENDER||'tests/flick';
const url=pathToFileURL(path.resolve(env.HTML||'web/test.html'));
url.searchParams.set('go','basket');url.searchParams.set('q',env.Q||'1');
fs.mkdirSync(dir,{recursive:true});
async function run(browser,touch){
 const ctx=await browser.newContext({offline:true,hasTouch:touch,isMobile:touch,viewport:touch?{width:390,height:844}:{width:1366,height:840}});
 const p=await ctx.newPage(),errors=[],cdp=touch&&await ctx.newCDPSession(p);
 p.setDefaultTimeout(15000);
 p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,300))});
 p.on('pageerror',m=>errors.push(m.message));
 p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url());});
 const shot=(s)=>p.screenshot({path:path.join(dir,(touch?'touch-':'desk-')+s+'.jpg'),quality:92});
 const tick=n=>p.evaluate(t=>new Promise(ok=>requestAnimationFrame(function f(){if(--t>0)requestAnimationFrame(f);else ok()})),n);
 try{
  await p.goto(url.href,{timeout:61000});await p.waitForFunction(()=>window.ready||window.failed,null,{timeout:85000});
  await p.evaluate(()=>{
     if(window.failed)throw Error(String(window.failed));
     const sim=game.sim,release=sim.release.bind(sim);
     window.log=[];
     sim.release=function(launch,spin){
         const b=sim.holding;
         release(launch,spin);
         if(launch)window.log.push({kind:b.kind,wz:b.body.angvel().z,spin});
     };
  });
  for(const [id,side] of [['basket',-1],['hoops',1],['football',0],['football',1]]){
    const k=side===1?'x':'z';
    await p.evaluate(id=>{game.sim.resetNearby();game.sim.warp(id)},id);
    await p.waitForFunction(()=>['basketball','football'].includes(game.sim.selection?.kind));
    if(touch)await p.tap('#interact');else await p.keyboard.press('e');
    await p.waitForFunction(()=>Boolean(game.sim.holding));await tick(14);
    let end;
    if(touch){
      const box=await p.locator('#mobThrow').boundingBox(),x=box.x+.5*box.width,y=box.y+.5*box.height;
      const dispatch=(type,dx)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:dx===undefined?[]:[{x:x+dx,y,id:7}]});
      await dispatch('touchStart',0);await tick(3);if(side){await dispatch('touchMove',side*38);await dispatch('touchMove',side*72);}
      end=()=>dispatch('touchEnd');
    }else{
      if(id==='basket'){await p.mouse.move(680,416);await p.mouse.down();}else await p.keyboard.down('t');
      if(side)await p.keyboard.down(k);
      end=async()=>{if(id==='basket')await p.mouse.up();else await p.keyboard.up('t');if(side)await p.keyboard.up(k);};
    }
    await p.waitForFunction(side=>{const b=document.querySelector('#bend');return !b.hidden&&b.dataset.side===(side===0?'none':side===1?'right':'left')},side);
    await tick(3);if(id!=='football'||side)await shot(id);
    await end();await p.waitForFunction(()=>!game.sim.holding&&!game.sim.charging&&document.querySelector('#bend').hidden);
    const r=await p.evaluate(()=>window.log.at(-1));
    assert.equal(r.kind,id==='football'?'football':'basketball');
    assert.ok(Math.abs(r.wz+side*(r.kind==='football'?31:17))<.0002,JSON.stringify(r));
  }
  assert.deepEqual(errors,[]);
  console.log(touch?'touch':'desktop','PASS',JSON.stringify(await p.evaluate(()=>window.log)));
 }catch(e){console.log('screenshot',errors);await shot('failure');throw e}finally{await ctx.close()}
}
(async()=>{
 const b=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan','--ignore-gpu-blocklist','--disable-vulkan-surface','--enable-unsafe-webgpu','--disable-dev-shm-usage','--disable-background-timer-throttling','--disable-renderer-backgrounding']});
 try{for(const t of env.MOBILE===undefined?[false,true]:[env.MOBILE==='1'])await run(b,t)}finally{await b.close()}
})().catch(e=>{console.error(e.stack);process.exitCode=1});
