const {chromium}=require('playwright');
const {pathToFileURL}=require('url'),assert=require('node:assert/strict');
const path=require('path'),fs=require('fs'),env=process.env;
const {performance}=require('node:perf_hooks');
const url=pathToFileURL(path.resolve(env.HTML||'web/campus.html')).href;
const dir=env.RENDER||'tests/game';
fs.mkdirSync(dir,{recursive:true});
const errors=[];
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan','--ignore-gpu-blocklist','--disable-vulkan-surface','--enable-unsafe-webgpu','--disable-dev-shm-usage','--disable-background-timer-throttling','--disable-renderer-backgrounding']});
 try{
 const context=await browser.newContext({acceptDownloads:true,offline:true,hasTouch:!!env.MOBILE,
  isMobile:!!env.MOBILE,viewport:{width:+(env.W||(env.MOBILE?390:1440)),height:+(env.H||(env.MOBILE?844:864))}});
 const p=await context.newPage();p.setDefaultTimeout(12000);
 p.on('console',m=>{if(m.type()==='error'&&errors.length<6){console.error('Console',m.text().slice(0,2000));errors.push(m.text().slice(0,2000));}
   if(['warning','warn'].includes(m.type())&&env.WARN)console.log('⚠',m.text().slice(0,220));});
 p.on('pageerror',e=>{if(errors.length<6){console.error('PageError',e.stack);errors.push(e.stack)}});
 p.on('crash',()=>errors.push('GPU crash'));
 p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push('External URL '+r.url())});
 const shot=async id=>{if(!env.SKIPSHOTS){await p.screenshot({path:path.join(dir,id+'.jpg'),quality:94,type:'jpeg',timeout:40000});}};
 const key=k=>p.keyboard.press(k);
 const wait=t=>p.waitForTimeout(t);
 const snapshot=()=>p.evaluate(()=>game.snapshot());
 const bench=n=>p.evaluate(async n=>{
   const R=game.R,c=R.frame,begin=performance.now(),times=[];let prev=begin;
   while(R.frame<c+n){await new Promise(requestAnimationFrame);const now=performance.now();times.push(now-prev);prev=now;}
   let t=(performance.now()-begin)/1000;times.sort((x,y)=>x-y);
   return [(n/t).toFixed(2),...([.5,.9,.99].map(k=>times[Math.floor(k*times.length)].toFixed(1))),R.drawCalls,Math.round(R.triangles/1000)];
 },n);
 const go=async id=>{await p.evaluate(id=>game.go(id),id);await wait(370);let x=await snapshot();assert.equal(x.place,id);return x;};
 let t0=performance.now();
 await p.goto(url+(env.QUERY||''),{timeout:50000});
 let t1=performance.now();console.log('open',Math.round(t1-t0),'ms',p.viewportSize());
 if(!env.QUERY){
   await wait(560);await shot('01-home');
   await p.click('#cover [data-click="map"]');await wait(300);await shot('02-map');
   await p.click('#categories button:nth-child(3)');await wait(160);await shot('03-teach');await p.click('#categories button:first-child');
   await p.click('#atlas [data-click="close"]');
   await key('h');await wait(250);await shot('04-help');
   if(env.Q)await p.click('[data-quality="'+env.Q+'"]');
   if(env.MODE)await p.click('[data-weather="'+env.MODE+'"]');
   await key('Escape');
   if(env.MOBILE)await p.tap('#cover [data-click="map"]');
   t1=performance.now();
   if(env.MOBILE)await p.tap('[data-view="class_front"]');
   else await p.click('#cover [data-click="start"]');
 }
 if(env.RELEASE){
   await p.waitForSelector('#hud:not([hidden]),#failure:not([hidden])',{state:'attached',timeout:60000});
   assert.equal(await p.locator('#failure').isVisible(),false);
 }else{
   await p.waitForFunction(()=>window.ready||window.failed,null,{timeout:60000});
   const e=await p.evaluate(()=>window.failed);if(e)throw Error(e);
 }
 console.log('boot',Math.round(performance.now()-t1),'ms');await wait(500);
 await shot('05-start');if(errors.length)throw Error('Page errors');
 if(!env.RELEASE)console.log('spawn',JSON.stringify(await snapshot()),'sound',await p.evaluate(()=>game.sound.enabled));
 if(env.NEW&&!env.RELEASE){
    const click=async sel=>env.MOBILE?p.tap(sel):p.click(sel);
    const ready=async id=>p.waitForFunction(id=>!!game.sound.beds?.[id]?.source,id,{timeout:6000});
    if(!await p.evaluate(()=>game.sound.enabled))await click('#hud [data-click=sound]');
    await go('arrival');await ready('air');
    await go('spring');await ready('wet');await wait(700);
    await p.evaluate(()=>game.setPeriod('blue'));await ready('dusk');
    await p.evaluate(()=>game.setPeriod('rain'));await ready('rain');
    await go('class_front');await ready('room');
    await p.evaluate(()=>game.setPeriod('day'));await wait(875);
    const bands=await p.evaluate(async()=>{
       const s=game.sound,a=s.ctx.createAnalyser();s.master.connect(a);a.fftSize=8192;
       await new Promise(r=>setTimeout(r,401));let arr=new Float32Array(a.fftSize);a.getFloatTimeDomainData(arr);
       const amps=Object.fromEntries(Object.entries(s.beds).map(([k,v])=>[k,[v.source.buffer.duration.toFixed(2),v.gain.value.toFixed(4)]]));
       const rms=Math.sqrt(arr.reduce((a,b)=>a+b*b,0)/arr.length);s.master.disconnect(a);return {rms,amps};
    });
    console.log('audio',JSON.stringify(bands));assert.ok(bands.rms>.00004&&bands.rms<.2);
    await click('#hud [data-click=sound]');await wait(300);assert.equal(await p.evaluate(()=>game.sound.enabled),false);
    await click('#hud [data-click=sound]');await wait(160);assert.equal(await p.evaluate(()=>game.sound.ctx.state),'running');
    await go('track');await wait(411);await shot('01-training');console.log('invite',await p.evaluate(()=>game.track.invite));
    await click('#interact');await wait(270);await shot('02-ready');
    await p.keyboard.down('Shift');await p.keyboard.down('w');
    await p.waitForFunction(()=>game.track.distance>32,null,{timeout:13500});await shot('03-running');
    await p.waitForFunction(()=>game.track.phase==='finished',null,{timeout:29500});
    await p.keyboard.up('w');await p.keyboard.up('Shift');await wait(400);await shot('04-finish');
    const time=await p.evaluate(()=>game.track.result);
    console.log('result',JSON.stringify(time));assert.ok(time.time>15&&time.time<25&&time.splits.length===2);
    await go('track');await wait(300);await click('[data-race=lap]');await wait(490);
    assert.ok(await p.evaluate(()=>game.track.active));await shot('05-lap');
    await key('r');await wait(350);assert.equal(await p.evaluate(()=>game.track.active),false);
    await go('track');await wait(240);await click('[data-race=sprint]');await wait(360);await shot('06-sprint');
    await go('class_front');assert.equal(await p.evaluate(()=>game.track.active),false);
 }else if(env.TOUCHCHECK&&!env.RELEASE){
    const rect=async sel=>{let r=await p.locator(sel).boundingBox();assert.ok(r,sel+' invisible');return r;};
    const visible=async sel=>{let r=await rect(sel),v=p.viewportSize();
        assert.ok(r.y>-.1 && r.y+r.height<=v.height+.5 && r.x>-.1 && r.x+r.width<=v.width+.5,sel+' clipped '+JSON.stringify(r));return r;};
    const check=async name=>{
        await go('arrival');await wait(180);let a=await visible('#minimap'),b=await visible('#stick');
        let space=b.y-a.y-a.height;console.log(name,'map-stick spacing',space);
        assert.ok(space>=0||a.x+a.width<=b.x);
        await shot('touchmap-'+name);
        await p.tap('#minimap');await wait(230);assert.ok(await p.isVisible('#atlas'));await p.tap('#atlas [data-click=close]');
        await go('lesson_book');await p.tap('#interact');await wait(408);assert.equal((await snapshot()).held,'book');
        await p.tap('#hud [data-click=settings]');await wait(192);
        for(let s of ['#restoreButton','#back','#settings .inkBtn'])await visible(s);
        await shot('settings-'+name);
        await p.tap('#miniToggle');await p.tap('#restoreButton');await wait(295);assert.ok(!(await snapshot()).held);
        assert.ok(!(await p.isVisible('#minimap')));
        await p.tap('#hud [data-click=settings]');await p.tap('#miniToggle');await p.tap('#settings .inkBtn');
        await go('bike');await wait(250);await p.tap('#interact');await wait(500);
        console.log('bike',name,await p.evaluate(()=>!!game.sim.riding));
        await visible('#mobBell');await visible('#mobUp');await shot('bike-'+name);
        await p.tap('#mobBell');await p.tap('#mobUp');await p.tap('#interact');await wait(400);
    };
    for(let [w,h] of [[390,844],[844,390],[667,375],[360,740]]){
        await p.setViewportSize({width:w,height:h});await wait(360);await check('w'+w);
    }
 }else if(env.EXTENDED&&!env.RELEASE){
    await go('arrival');
    const act=async selector=>env.MOBILE?p.tap(selector):p.click(selector);
    await act('#areaLabel');await wait(280);
    await p.hover('[data-walk="class_front"]');await wait(310);await shot('extended-map');
    await act('[data-walk="class_front"]');await wait(500);
    assert.equal(await p.evaluate(()=>game.nav.active),'class_front');
    const n0=await p.evaluate(()=>document.querySelector('#dest').textContent);
    await shot('extended-route');await p.keyboard.down('w');await wait(1534);await p.keyboard.up('w');await wait(186);
    await shot('extended-nav');const n1=await p.evaluate(()=>document.querySelector('#dest').textContent);
    console.log('guide',n0,n1);assert.notEqual(n0,n1);
    await act('#endRoute');await wait(70);assert.equal(await p.evaluate(()=>game.nav.active),null);
    for(let [view,kind] of [['lesson_book','book'],['sancai','artifact']]){
        await go(view);await shot('extended-'+view);
        if((await snapshot()).selection!==kind){
            console.log(view,'needs aiming',await snapshot());
            await p.evaluate(kind=>{const s=game.sim,a=s.actionAt(kind),d=a.center.clone().sub(s.eye);s.yaw=Math.atan2(-d.x,d.y);s.pitch=Math.atan2(d.z,Math.hypot(d.x,d.y));},kind);
            await wait(310);
        }
        assert.equal((await snapshot()).selection,kind);
        await act('#interact');await wait(668);
        assert.equal((await snapshot()).held,kind);
        await act('#sport');await wait(946);
        assert.ok(await p.evaluate(()=>game.sim.inspecting));
        await shot('extended-'+view+'-detail');
        const q1=await p.evaluate(()=>game.sim.holding.obj.quaternion.toArray());
        await p.mouse.move(113,310);await p.mouse.down();await p.mouse.move(290,350,{steps:6});await p.mouse.up();await wait(618);
        const q2=await p.evaluate(()=>game.sim.holding.obj.quaternion.toArray());
        const dif=+Math.abs(q1.reduce((a,x,i)=>a+x*q2[i],0)).toFixed(4);console.log('inspect',view,dif);assert.ok(dif<.95);
        await shot('extended-'+view+'-turn');await key('r');await wait(240);
        assert.equal(!!(await snapshot()).held,false);
    }
    for(let [view,type] of [['hoops','basketball'],['basket','basketball'],['football','football']]){
        await go(view);let n=await p.evaluate(t=>game.sim.score[t],type);
        if(type==='basketball'){await act('#interact');await wait(652);}
        await act('#sport');await wait(633);await shot('extended-'+view+'-flight');
        await p.waitForFunction(([t,n])=>game.sim.score[t]===n+1,[type,n],{timeout:7500});
        await shot('extended-'+view+'-score');
    }
    console.log('sports',await p.evaluate(()=>game.sim.score));
 }else if(env.MOBILE){
   await p.tap('#periodBtn');await wait(500);await shot('06-mobile-light');
   await p.tap('#areaLabel');await p.tap('[data-view="pingpong"]');await wait(800);await shot('07-tt');
   await p.tap('#interact');await wait(300);await shot('08-play');
   await p.touchscreen.tap(200,499);await wait(600);await p.tap('#interact');
   await p.tap('#areaLabel');await p.tap('[data-view="arrival"]');await wait(750);
   let handle=await p.locator('#stick').boundingBox();
   let session=await context.newCDPSession(p);
   const touch=(type,x,y)=>session.send('Input.dispatchTouchEvent',{type,touchPoints:type==='touchEnd'?[]:[{x,y,id:1}]});
   let start=handle.x+handle.width/2;
   await touch('touchStart',start,handle.y+handle.height/2);await touch('touchMove',start,handle.y+5);
   await wait(800);await touch('touchEnd');await wait(190);await shot('09-walk');
   if(!env.RELEASE){let x=await snapshot();console.log(x);assert.ok(x.eye[1]>-6.65);}
 }else if(env.RELEASE){
   await key('m');await p.click('[data-view="cradle"]');await wait(935);await shot('06-cradle');await key('e');
   await key('m');await p.click('[data-view="pingpong"]');await wait(985);await key('e');await wait(650);await shot('07-tt');await key('Space');await wait(700);await key('e');
   await key('v');await key('g');await wait(920);await shot('08-tour');await key('ArrowRight');await wait(870);await key('Escape');
 }else{
   if(!env.QUERY){
    await p.keyboard.down('w');console.log('walk benchmark fps p50 p90 p99 calls kTris',await bench(51));await wait(350);await p.keyboard.up('w');
    let a=await snapshot();console.log('walk',JSON.stringify(a));assert.ok(a.eye[1]>-6.53);await shot('06-walk');
    await p.mouse.move(430,446);await p.mouse.down();await p.mouse.move(582,470,{steps:7});await p.mouse.up();
    let b=await snapshot();assert.ok(Math.abs(a.yaw-b.yaw)>.03);
    await key('f');await p.keyboard.down('Space');await wait(560);await p.keyboard.up('Space');await wait(160);
    b=await snapshot();assert.ok(b.flying&&b.eye[2]>a.eye[2]+1);
    await key('m');await wait(235);await shot('07-me');await p.click('[data-view="cradle"]');await wait(620);
    assert.equal((await snapshot()).place,'cradle');await key('e');await wait(190);await shot('08-cradle');
    await key('h');await p.click('[data-quality="2"]');await p.click('[data-weather="blue"]');await key('h');await wait(620);
    await shot('09-blue');assert.equal((await snapshot()).mode,'blue');
    await key('v');await go('axis');await shot('10-rain');
    await key('v');await go('pingpong');await shot('11-table');await key('e');await wait(500);await shot('12-game');
    assert.ok(await p.evaluate(()=>game.table.active));await key('Space');await wait(730);await shot('13-game');
    await key('e');assert.ok(!await p.evaluate(()=>game.table.active));
    await key('g');await wait(620);await shot('14-tour');await key('ArrowRight');await wait(550);await shot('15-tour');await key('Escape');
    assert.equal(await p.evaluate(()=>game.tour),false);
    let dwn=p.waitForEvent('download');await key('k');let d=await dwn;await d.saveAs(path.join(dir,'16-shot.png'));
    console.log('Photo',d.suggestedFilename(),fs.statSync(path.join(dir,'16-shot.png')).size);
   }
   if(env.SURVEY){
     const list=await p.evaluate(()=>game.views.map(s=>s.id));
     const sweep=[];
     for(let id of list){
       await go(id);let x=await snapshot(),prompt=await p.locator('#interact span').textContent();
       let title=await p.locator('#landmark').textContent();
       if(prompt||env.FULL)console.log('•',id,JSON.stringify(x.eye.map(e=>+e.toFixed(3))),prompt);
       if(env.SURVEY==='shots'){await shot('spot-'+id);}
       sweep.push({id,title,...x,prompt});if(errors.length)throw Error('Error on '+id);
     }
     fs.writeFileSync(path.join(dir,'survey.json'),JSON.stringify(sweep,null,1));
   }
   if(env.SHOT){
    if(env.CLEAN)await key('p');
    for(let label of env.SHOT.split(',')){
     let [id,mode='day']=label.split(':');await p.evaluate(v=>game.setPeriod(v),mode);
     let snap=await go(id);
     if(env.BENCH)console.log(label,await bench(+env.BENCH),snap.selection||'-');
     if(env.FIRE)await key('e');
     await wait(150);await shot(id+'-'+mode);
    }
   }
   await key('h');await p.click('#back');await wait(260);
   assert.equal(await p.evaluate(()=>game.active),false);
   await p.click('#cover [data-click="start"]');await wait(840);assert.equal((await snapshot()).place,'arrival');
 }
 await context.close();assert.equal(errors.length,0);console.log('PASS',dir,Math.round((performance.now()-t0)/1000)+'s');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
