// Linux, dev build. HTML=web/campus.html RENDER=tests/science node src/tests/science_pair.cjs
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {pathToFileURL}=require('node:url'),{chromium}=require('playwright');
const env=process.env,out=env.RENDER||'tests/science';
const url=pathToFileURL(path.resolve(env.HTML||'web/campus.html'));
url.searchParams.set('go','gear');url.searchParams.set('q',env.Q||'1');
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
        const s=game.sim,g=s.byType.hypocycloid?.[0]?.exhibit,b=s.byType.magnet?.[0]?.exhibit;
        if(!g||!b)throw Error('Missing museum mechanisms');
        const proj=q=>q.clone().project(s.camera).toArray();
        const tr=g.trace,j=tr.last*6;
        const marker=g.a.center.clone().set(g.gear.r,0,g.a.pen).applyQuaternion(g.piece.obj.quaternion).add(g.piece.obj.position);
        const edge=g.a.center.clone().set((tr.positions[j]+tr.positions[j+3])*.5,(tr.positions[j+1]+tr.positions[j+4])*.5,0);
        edge.applyQuaternion(tr.mesh.quaternion).add(tr.mesh.position);
        const sphere=b.ball;
        return {spawn:s.spawn.id,walking:!s.flying,selected:s.selection?.kind,
            label:document.querySelector('#interact').lastElementChild.textContent,
            gear:{active:g.active,angle:g.drive.angle,cycle:g.drive.turns,locus:tr.geometry.drawRange.count,
               max:tr.samples*6,proj:proj(marker),distance:edge.distanceTo(marker)},
            ball:{active:b.active,angle:b.drive.angle,angularSpeed:b.drive.velocity,
               speed:Math.hypot(sphere.vx,sphere.vy),proj:proj(b.piece.obj.position),
               xyz:b.piece.obj.position.toArray(),cap:b.a.cap,radius:Math.hypot(sphere.x,sphere.y),
               radiusError:Math.abs(Math.hypot(Math.hypot(sphere.x,sphere.y)-sphere.contact,
                  sphere.z-sphere.base-sphere.k*sphere.contact*sphere.contact)-sphere.radius)}};
    });
    const inside=P=>assert.ok(Math.max(Math.abs(P[0]),Math.abs(P[1]))<1,'Camera misses exhibit '+P);
    const wait=async(kind,stage)=>p.waitForFunction(([kind,stage])=>{
        const q=game.sim.byType[kind][0].exhibit;
        if(stage==='turn')return q.drive.angle>.64&&q.drive.request;
        if(stage==='halt')return q.drive.angle>0&&!q.active;
        if(stage==='coast')return !q.drive.request&&q.drive.velocity===0&&q.ball&&!q.ball.asleep;
        return false;
    },[kind,stage],{timeout:85000});
    try{
        await p.goto(url.href,{timeout:65000});
        await p.waitForFunction(()=>window.ready||window.failed,null,{timeout:95000});
        await p.evaluate(()=>{if(window.failed)throw Error(window.failed);});
        await frames(8);
        if(mobile){
            assert.equal((await sample()).selected,'hypocycloid');
            await shot('portrait');await p.setViewportSize({width:915,height:477});await frames(6);
        }
        const start=await sample();
        assert.equal(start.spawn,'gear');assert.ok(start.walking);
        assert.equal(start.selected,'hypocycloid');assert.equal(start.label,'转动齿轮');
        assert.equal(start.gear.locus,0);inside(start.gear.proj);
        await shot('gear-rest');
        await tap();await wait('hypocycloid','turn');
        const moving=await sample();
        assert.ok(moving.gear.locus>0&&moving.gear.locus<moving.gear.max);
        assert.ok(moving.gear.distance<1e-5);inside(moving.gear.proj);
        await tap();await wait('hypocycloid','halt');
        const paused=await sample();
        assert.ok(paused.gear.angle>moving.gear.angle&&paused.gear.locus<paused.gear.max);
        await shot('gear-paused');
        await tap();await wait('hypocycloid','halt');await frames(3);
        const complete=await sample();inside(complete.gear.proj);
        assert.equal(complete.gear.locus,complete.gear.max);assert.equal(complete.label,'重新描画');
        assert.ok(complete.gear.distance<1e-5);
        assert.equal(complete.ball.angle,0);
        await shot('gear-full');
        await tap();await wait('hypocycloid','turn');const replay=await sample();
        assert.equal(replay.gear.cycle,1);assert.ok(replay.gear.locus<complete.gear.max);
        await p.evaluate(()=>game.sim.warp('magnet'));await frames(8);
        const rest=await sample();inside(rest.ball.proj);
        assert.equal(rest.spawn,'magnet');assert.equal(rest.selected,'magnet');
        assert.equal(rest.label,'转动磁盘');assert.ok(rest.walking);
        await shot('ball-rest');
        await tap();await wait('magnet','turn');
        const rolling=await sample();inside(rolling.ball.proj);
        const displacement=Math.hypot(...rolling.ball.xyz.map((v,i)=>v-rest.ball.xyz[i]));
        assert.ok(displacement>.004);
        assert.ok(rolling.ball.radius<=rolling.ball.cap&&rolling.ball.radiusError<1e-6);
        await shot('ball-rolling');
        await wait('magnet','coast');const released=await sample();
        assert.equal(released.ball.angularSpeed,0);assert.ok(released.ball.speed>.0001);
        await wait('magnet','halt');await frames(3);
        const still=await sample();assert.equal(still.ball.speed,0);
        assert.equal(still.ball.angle,Math.PI*4);
        assert.equal(still.selected,'magnet');assert.ok(still.ball.radiusError<1e-6);
        await shot('ball-stop');
        assert.deepEqual(errors,[]);
        console.log(name,JSON.stringify({moved:displacement,markerError:moving.gear.distance,
          traceTriangles:complete.gear.locus/3,coasting:released.ball.speed,ballError:rolling.ball.radiusError,errors}));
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

