// Exercise the standalone offline build. The keyboard is driven through
// browser key and pointer events only. The test stores pictures, no audio.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {pathToFileURL}=require('node:url');
const {chromium}=require('playwright');
const e=process.env,dir=e.RENDER||'tests/piano';
const file=pathToFileURL(path.resolve(e.HTML||'web/dev.html'));
file.searchParams.set('go','piano');file.searchParams.set('q',e.Q||'1');
if(e.MODE)file.searchParams.set('mode',e.MODE);
fs.mkdirSync(dir,{recursive:true});
async function run(browser,touch){
    const name=touch?'phone':'desktop',errors=[];
    const ctx=await browser.newContext({offline:true,hasTouch:touch,isMobile:touch,
        viewport:touch?{width:390,height:844}:{width:+e.WIDTH||1440,height:+e.HEIGHT||864}});
    const p=await ctx.newPage();
    const cdp=touch&&await ctx.newCDPSession(p);
    p.setDefaultTimeout(20000);
    p.on('pageerror',x=>errors.push(x.stack));
    p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,1500));});
    p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url());});
    const shot=tag=>p.screenshot({path:path.join(dir,name+'-'+tag+'.jpg'),quality:93,timeout:30000});
    const frames=n=>p.evaluate(k=>new Promise(resolve=>requestAnimationFrame(function frame(){
        if(--k>0)requestAnimationFrame(frame);else resolve();
    })),n);
    const state=()=>p.evaluate(()=>{
        const {sim,R,sound}=game,q=sim.piano;
        return {on:q.active,sound:sound.enabled,loc:sim.spawn.id,focus:document.activeElement.id,
            eye:sim.eye.toArray(),cam:R.camera.position.toArray(),fov:R.fov,
            prompt:document.getElementById('interact').textContent.trim(),near:q.prompt(),
            keys:q.keys.size,register:q.register,held:[...q.contacts.values()].map(k=>k.midi),
            voices:[...q.sound.voices].map(v=>[v.midi,v.force]),pedal:q.pedal.obj.rotation.x,
            moving:[...q.keys.values()].filter(k=>k.depth>.001).map(k=>[k.midi,k.obj.rotation.x])};
    });
    const click=s=>touch?p.tap(s):p.click(s);
    const button=s=>click('[data-pn="'+s+'"]');
    const key=k=>p.keyboard.press(k);
    const point=midi=>p.evaluate(n=>{
        const q=game.sim.piano,k=q.keys.get(n),r=k.label.getBoundingClientRect();
        const x=r.left+r.width*.5,y=r.top+r.height*.5;
        return {x,y,midi:q.hit(x,y)?.key?.midi};
    },midi);
    try{
        await p.goto(file.href);
        await p.waitForFunction(()=>window.ready||window.failed,null,{timeout:90000});
        await frames(8);
        const initial=await state();
        assert.equal(initial.near,'弹钢琴');assert.equal(initial.keys,88);
        await shot('room');
        if(touch)await click('#interact');else await key('e');
        await frames(5);
        assert((await state()).on);
        await shot('playing');
        const white=await point(60),black=await point(61);
        
        assert.equal(white.midi,60);assert.equal(black.midi,61);
        if(touch){
            await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[
                {id:1,x:white.x,y:white.y},{id:2,x:black.x,y:black.y}]});
        }else{
            await p.keyboard.down('a');await p.keyboard.down('w');
        }
        await frames(7);await shot('pressed');
        const both=await state();
        assert.deepEqual(both.held.sort(),[60,61]);assert.deepEqual(both.moving,[[60,.035],[61,.061]]);
        assert.equal(both.voices.length,0);
        if(touch)await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
        else {await p.keyboard.up('a');await p.keyboard.up('w');}
        await frames(10);
        assert.deepEqual((await state()).moving,[]);
        if(!touch){
            // The quiet standalone link respects the original volume button.
            await button('sound');
            await p.waitForFunction(()=>game.sound.ctx?.state==='running');
            assert.equal((await state()).voices.length,0);
            await p.keyboard.down('Space');
            await p.keyboard.down('a');
            const rms=()=>p.evaluate(()=>{
                const x=new Float32Array(meter.fftSize);
                meter.getFloatTimeDomainData(x);
                return Math.sqrt(x.reduce((sum,v)=>sum+v*v,0)/x.length);
            });
            await p.evaluate(()=>{
                const {sound,sim}=game,a=window.analysis=sound.ctx.createAnalyser();
                a.fftSize=16384;a.smoothingTimeConstant=0;
                const r=window.meter=sound.ctx.createAnalyser();
                r.fftSize=2048;
                const v=[...sim.piano.sound.voices][0];
                v.gate.connect(a);v.gate.connect(r);
            });
            await p.waitForTimeout(94);
            const early=await rms();await p.waitForTimeout(378);
            const metrics=await p.evaluate(()=>{
                const a=window.analysis,b=new Float32Array(a.frequencyBinCount);
                a.getFloatFrequencyData(b);
                const peak=Math.max(...b),hz=b.indexOf(peak)*a.context.sampleRate/a.fftSize;
                return {peak,hz};
            });
            const normal=await state();
            const held=await rms();
            assert(Math.abs(metrics.hz-261.63)<4);assert(metrics.peak>-55);
            await p.keyboard.up('a');await frames(6);
            const sustained=await state();
            assert.deepEqual(sustained.held,[]);assert.equal(sustained.voices.length,1);
            assert.equal(sustained.pedal,.134);
            const ring=await rms();
            await p.keyboard.up('Space');await frames(13);
            await p.waitForTimeout(265);
            const damped=await rms();
            console.log(name,'C4',JSON.stringify({...metrics,early,held,ring,damped}));
            assert(early>held&&ring>0&&damped<ring*.01);
            const released=await state();assert.equal(released.pedal,0);
            assert.equal(released.voices.length,0);
            await p.keyboard.down('Shift');await p.keyboard.down('a');
            const strong=await state();assert(strong.voices[0][1]>normal.voices[0][1]);
            await p.evaluate(()=>{[...game.sim.piano.sound.voices][0].gate.connect(window.meter);});
            await p.waitForTimeout(94);
            const heavy=await rms();
            assert(heavy>1.25*early);
            console.log(name,'force',normal.voices[0][1],strong.voices[0][1],'RMS ratio',(heavy/early).toFixed(2));
            await p.keyboard.up('a');await p.keyboard.up('Shift');
            // Hold the same key with two controllers. Lifting one leaves
            // the other in control of the key and damper.
            await p.mouse.move(white.x,white.y);await p.mouse.down();
            await p.keyboard.down('a');await p.mouse.up();
            assert.deepEqual((await state()).held,[60]);await p.keyboard.up('a');
            await p.keyboard.down('Space');await p.keyboard.down('a');
            await p.evaluate(()=>window.dispatchEvent(new Event('blur')));
            await p.keyboard.up('a');await p.keyboard.up('Space');
            const blurred=await state();
            assert.equal(blurred.held.length,0);assert.equal(blurred.voices.length,0);
            await button('sound');assert.equal((await state()).sound,false);
            await p.mouse.move(white.x,white.y);await p.mouse.down();
            await p.mouse.move(black.x,black.y);assert.deepEqual((await state()).held,[61]);await p.mouse.up();
        }else{
            await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{id:1,x:white.x,y:white.y}]});
            await cdp.send('Input.dispatchTouchEvent',{type:'touchCancel',touchPoints:[]});
            assert.deepEqual((await state()).held,[]);
            await button('pedal');await frames(13);assert.equal((await state()).pedal,.134);
            await button('pedal');
            await button('force');
            await p.setViewportSize({width:844,height:390});await frames(4);await shot('landscape');
        }
        // Check the 3D hit at every displayed label without producing notes.
        const mapped=new Set();
        for(let i=0;i<4;i++)await button('lower');
        for(let i=0;i<8;i++){
            if(i>0)await button('higher');
            await frames(2);
            const hits=await p.evaluate(()=>{
                const q=game.sim.piano;
                return [...q.mapping.values()].map(k=>{
                    const r=k.label.getBoundingClientRect(),x=r.left+r.width*.5,y=r.top+r.height*.5;
                    return [k.midi,q.hit(x,y)?.key?.midi,x>0&&x<innerWidth&&y>0&&y<innerHeight];
                });
            });
            assert.equal(hits.length,13);
            for(const [a,b,visible] of hits){assert(visible,'offscreen '+a);assert.equal(a,b);mapped.add(a);}
            if(i===0||i===7)await shot('end'+i);
        }
        assert.equal(mapped.size,88);
        if(touch)await button('back');
        else {await p.keyboard.down('a');await key('Escape');await p.keyboard.up('a');}
        await frames(3);
        const end=await state();
        assert(!end.on);assert.equal(end.focus,'view');
        assert.equal(end.fov,initial.fov);assert.deepEqual(end.held,[]);assert.deepEqual(end.moving,[]);
        assert.equal(end.pedal,0);assert.equal(end.voices.length,0);
        assert(Math.hypot(...end.cam.map((x,i)=>x-initial.cam[i]))<.018);
        if(!touch){
            await p.keyboard.down('w');await frames(8);
            const walking=await state();
            assert(Math.hypot(...walking.eye.map((x,i)=>x-end.eye[i]))>.03);
            await p.keyboard.up('w');
        }
        assert.deepEqual(errors,[]);
        console.log('PASS',name,'88 ray hits, white and black key travel, pedal, mute, exit and focus');
    }catch(err){
        console.error(errors.slice(0,4));console.error(await state().catch(()=>null));
        await shot('failed').catch(()=>{});throw err;
    }finally{await ctx.close();}
}
(async()=>{
    const browser=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan',
        '--ignore-gpu-blocklist','--disable-vulkan-surface','--enable-unsafe-webgpu','--disable-dev-shm-usage',
        '--disable-background-timer-throttling','--disable-renderer-backgrounding']});
    try{for(const mobile of e.MOBILE===undefined?[false,true]:[e.MOBILE==='1'])await run(browser,mobile);}
    finally{await browser.close();}
})().catch(err=>{console.error(err);process.exitCode=1;});
