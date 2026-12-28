// Browser-level checks with actual pointer/keyboard and mobile CDP contacts.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {pathToFileURL}=require('node:url'),{chromium}=require('playwright');
const e=process.env,dir=e.RENDER||'tests/sandplay';
const file=pathToFileURL(path.resolve(e.HTML||'web/dev.html'));
file.searchParams.set('go','sandplay');file.searchParams.set('q',e.Q||'1');
if(e.MODE)file.searchParams.set('mode',e.MODE);
fs.mkdirSync(dir,{recursive:true});
async function run(browser,touch){
    const name=touch?'phone':'desktop',errors=[];
    const ctx=await browser.newContext({offline:true,hasTouch:touch,isMobile:touch,
        viewport:touch?{width:390,height:844}:{width:1440,height:864}});
    const p=await ctx.newPage(),cdp=touch&&await ctx.newCDPSession(p);
    p.setDefaultTimeout(30000);
    p.on('pageerror',x=>errors.push(x.stack));
    p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,900));});
    p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url());});
    const shot=tag=>p.screenshot({path:path.join(dir,name+'-'+tag+'.jpg'),quality:93,timeout:30000});
    const frames=n=>p.evaluate(k=>new Promise(resolve=>requestAnimationFrame(function frame(){
        if(--k>0)requestAnimationFrame(frame);else resolve();
    })),n);
    const read=()=>p.evaluate(()=>{
        const {sim,R}=game,t=sim.sand,f=t.state;
        const delta=f?Array.from(f.h,(h,i)=>h-f.base[i]):[0];
        return {active:t.active,trigger:t.prompt(),eye:sim.eye.toArray(),camera:R.camera.position.toArray(),fov:R.fov,
            pick:t.selected?.index,pose:f?.items.map(p=>[p.x,p.y,p.z,p.a]),mode:t.mode,thrown:!!f?.falling,
            depth:Math.max(0,-Math.min(...delta)),obstacles:f?.items.filter(p=>f.overlaps(p)).length};
    });
    const click=s=>touch?p.tap(s):p.click(s);
    const button=s=>click('[data-sp="'+s+'"]');
    const open=()=>touch?click('#interact'):p.keyboard.press('e');
    const point=(x,y,z=.725)=>p.evaluate(a=>game.sim.sand.screen(...a),[x,y,z]);
    const drag=async(a,b)=>{
        const tap=(type,x,y)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:type==='touchEnd'?[]:[{id:1,x,y}]});
        if(touch)await tap('touchStart',...a);
        else{await p.mouse.move(...a);await p.mouse.down();}
        for(let i=1;i<=9;i++){
            const xy=a.map((x,k)=>x+(b[k]-x)*i/9);
            if(touch)await tap('touchMove',...xy);else await p.mouse.move(...xy);
        }
        if(touch)await tap('touchEnd');else await p.mouse.up();
        await frames(3);
    };
    try{
        await p.goto(file.href,{timeout:65000});await p.waitForFunction(()=>window.ready||window.failed,null,{timeout:95000});
        await p.evaluate(()=>{if(window.failed)throw Error(window.failed);});await frames(6);
        const start=await read();assert.equal(start.trigger,'摆沙盘');
        await open();await frames(6);const base=await read();assert(base.active&&base.pose.length===26);
        await shot('start');
        await drag(await point(-.215,.127,.787),await point(-.143,-.032));
        await p.waitForFunction(()=>!game.sim.sand.state.falling);
        const changed=await read();assert.equal(changed.pick,0);assert.notDeepEqual(base.pose[0],changed.pose[0]);
        assert.equal(changed.obstacles,0);
        if(touch)await button('cw');else await p.keyboard.press('ArrowRight');
        await frames(4);const turned=await read();assert(Math.abs(turned.pose[0][3]-base.pose[0][3])>.2);
        await shot('moved');await button('undo');assert.deepEqual((await read()).pose,changed.pose);
        await button('draw');await drag(await point(.072,-.176),await point(.086,.186));
        const marked=await read();assert(marked.depth>.004);
        await shot('marked');await button('erase');await drag(await point(.072,-.176),await point(.086,.186));
        await button('undo');assert.equal((await read()).depth,marked.depth);
        if(touch){await p.setViewportSize({width:915,height:477});await frames(6);await shot('landscape');}
        if(touch)await button('back');else await p.keyboard.press('Escape');
        await frames(6);let left=await read();assert(!left.active);assert.equal(left.trigger,'摆沙盘');
        await open();await frames(4);assert.equal((await read()).depth,marked.depth);
        await button('reset');const clear=await read();assert.equal(clear.depth,0);assert.deepEqual(clear.pose,base.pose);
        if(touch)await button('back');else await p.keyboard.press('e');
        await frames(4);left=await read();assert(!left.active);
        assert(Math.hypot(...left.eye.map((x,i)=>x-left.camera[i]))<.06);
        assert.deepEqual(errors,[]);console.log('PASS',name,'select, move, rotate, gravity, scratch, restore, exit',marked.depth);
    }catch(err){
        console.error(errors.slice(0,4));console.error(await read().catch(()=>null));await shot('failed').catch(()=>{});throw err;
    }finally{await ctx.close();}
}
(async()=>{
    const browser=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan',
        '--ignore-gpu-blocklist','--disable-vulkan-surface','--enable-unsafe-webgpu','--disable-dev-shm-usage',
        '--disable-background-timer-throttling','--disable-renderer-backgrounding']});
    try{for(const mobile of e.MOBILE===undefined?[false,true]:[e.MOBILE==='1'])await run(browser,mobile);}
    finally{await browser.close();}
})().catch(err=>{console.error(err);process.exitCode=1;});

