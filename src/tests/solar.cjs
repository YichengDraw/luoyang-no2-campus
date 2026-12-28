// Linux, dev build. HTML=web/campus.html RENDER=tests/solar node src/tests/solar.cjs
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {pathToFileURL}=require('node:url'),{chromium}=require('playwright');
const env=process.env,out=env.RENDER||'tests/solar';
const url=pathToFileURL(path.resolve(env.HTML||'web/campus.html'));
url.searchParams.set('go','satellite');url.searchParams.set('q',env.Q||'1');
fs.mkdirSync(out,{recursive:true});
async function run(browser,mobile){
    const name=mobile?'touch':'desk',errors=[];
    const context=await browser.newContext({offline:true,hasTouch:mobile,isMobile:mobile,
        viewport:mobile?{width:390,height:844}:{width:1440,height:890}});
    const p=await context.newPage();p.setDefaultTimeout(30000);
    const frames=n=>p.evaluate(async n=>{while(n--)await new Promise(requestAnimationFrame);},n);
    const shot=stage=>p.screenshot({path:path.join(out,name+'-'+stage+'.jpg'),quality:96,timeout:55000});
    p.on('pageerror',e=>errors.push(e.message));
    p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,500));});
    p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url());});
    const tap=async()=>{
        if(mobile)await p.tap('#interact');else await p.keyboard.press('e');
    };
    const sample=()=>p.evaluate(()=>{
        const s=game.sim,tr=s.solar;
        if(!tr)throw Error('Missing solar desk');
        const a=tr.a,m=tr.state,proj=q=>q.clone().project(s.camera).toArray();
        return {spawn:s.spawn.id,walking:!s.flying,selected:s.selection?.kind,held:tr.held,
            label:document.querySelector('#interact').lastElementChild.textContent,
            travel:tr.travel,spot:tr.spot.visible,led:tr.indicator.visible,light:m.light,amps:m.current,rpm:m.rpm,
            positionError:a.obj.position.distanceTo(a.origin),angleError:a.obj.quaternion.angleTo(tr.restQ),
            phi:tr.blade.obj.rotation.z,angle:m.angle,fan:proj(tr.blade.obj.position),panel:proj(tr.panel),lens:proj(tr.lens)};
    });
    const inside=P=>assert.ok(Math.max(Math.abs(P[0]),Math.abs(P[1]))<1,'Camera misses exhibit '+P);
    const wait=stage=>p.waitForFunction(stage=>{
        const t=game.sim.solar,m=t.state;
        if(stage==='turn')return t.travel===1&&m.rpm>175&&m.current>.001;
        if(stage==='coast')return m.current===0&&m.rpm>0&&m.light===0;
        if(stage==='placed')return t.travel===0&&!t.held;
        if(stage==='stop')return !t.held&&m.rpm===0;
    },stage,{timeout:55000});
    try{
        await p.goto(url.href,{timeout:65000});
        await p.waitForFunction(()=>window.ready||window.failed,null,{timeout:95000});
        await p.evaluate(()=>{if(window.failed)throw Error(window.failed);});
        await frames(8);
        const start=await sample();
        assert.equal(start.spawn,'satellite');assert.ok(start.walking);
        assert.equal(start.selected,'solar');assert.equal(start.label,'拿起手电');
        assert.equal(start.rpm,0);assert.ok(!start.held&&!start.spot);
        inside(start.fan);inside(start.panel);
        await shot('rest');await tap();await wait('turn');await frames(3);
        let moving=await sample();
        assert.equal(moving.label,'放回手电');assert.ok(moving.held&&moving.spot&&moving.led);
        assert.ok(Math.abs(moving.phi-moving.angle)<1e-7);
        inside(moving.lens);inside(moving.panel);inside(moving.fan);
        await shot(mobile?'portrait-on':'full-on');
        if(mobile){
            await p.setViewportSize({width:915,height:477});await frames(7);
            moving=await sample();inside(moving.lens);inside(moving.panel);inside(moving.fan);
            assert.ok(moving.amps>0);await shot('landscape-on');
        }
        const straight=await sample();
        await p.evaluate(()=>game.sim.look(45,0));await frames(3);
        const edge=await sample();
        assert.ok(edge.light>0&&edge.light<straight.light*.8);
        await shot('partial');
        await p.evaluate(()=>game.sim.look(242,0));
        await wait('coast');
        const coast=await sample();
        assert.ok(coast.held&&coast.spot&&coast.rpm>0&&coast.amps===0);
        await frames(4);
        const decay=await sample();
        assert.ok(decay.rpm<coast.rpm);
        await p.evaluate(()=>game.sim.look(-287,0));await wait('turn');
        await tap();await wait('placed');await frames(3);
        const returned=await sample();
        assert.ok(!returned.spot&&!returned.led&&!returned.held);
        assert.ok(returned.positionError<1e-6&&returned.angleError<1e-6);
        await wait('stop');
        await shot('off');
        await tap();await wait('turn');await p.evaluate(()=>game.sim.warp('gear'));
        await frames(4);
        const warp=await sample();
        assert.equal(warp.spawn,'gear');assert.ok(!warp.spot&&!warp.led&&!warp.held&&warp.positionError<1e-6);
        assert.deepEqual(errors,[]);
        console.log(name,JSON.stringify({lens:moving.lens,panel:moving.panel,
            full:straight.light,edge:edge.light,amps:straight.amps,rpm:straight.rpm,
            coast:coast.rpm,decay:decay.rpm,returnError:returned.positionError,errors}));
    }catch(e){
        console.error(name,errors,await sample().catch(()=>null));
        await shot('failed').catch(()=>{});throw e;
    }finally{await context.close();}
}
(async()=>{
    const browser=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan',
       '--ignore-gpu-blocklist','--disable-vulkan-surface','--enable-unsafe-webgpu','--disable-dev-shm-usage',
       '--disable-background-timer-throttling','--disable-renderer-backgrounding']});
    try{for(const m of env.MOBILE===undefined?[false,true]:[env.MOBILE==='1'])await run(browser,m);}
    finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});

