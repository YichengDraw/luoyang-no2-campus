const {chromium}=require('playwright'),{pathToFileURL}=require('node:url'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const e=process.env,folder=e.RENDER||'tests/climate';
fs.mkdirSync(folder,{recursive:true});
async function visit(browser,touch){
    const name=touch?'phone':'pc',errors=[];
    const context=await browser.newContext({offline:true,hasTouch:touch,isMobile:touch,
        viewport:touch?{width:390,height:844}:{width:1500,height:909}});
    const p=await context.newPage();
    p.on('pageerror',x=>errors.push(x.stack));
    p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,1900));});
    p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url());});
    const mark=tag=>p.screenshot({path:folder+'/'+name+'-'+tag+'.jpg',quality:96});
    const frames=n=>p.evaluate(k=>new Promise(resolve=>requestAnimationFrame(function f(){if(--k>0)requestAnimationFrame(f);else resolve()})),n);
    const ready=async()=>{await frames(4);if(errors.length)throw Error(errors[0])};
    const read=()=>p.evaluate(()=>{
        const {R,sim,fx}=game,{weather:w,u}=R,node=document.querySelector('#climatePanel');
        const rect=node.getBoundingClientRect(),live=R.u.localAir.value.toArray();
        return {name:w.id,wind:w.level,ref:w.ref,dir:w.angle,gust:w.gust,air:live.map(x=>+x.toFixed(3)),sky:u.overcast.value,rain:w.rain,snow:w.flakes,
           V:Math.round(u.visibilityM.value),state:[fx.rain.visible,fx.rain.traces.visible,fx.rain.flakes.visible],T:w.temp,open:!node.hidden,inside:R.indoor,
           overflow:Math.max(...[0,rect.right-innerWidth,rect.bottom-innerHeight,-rect.left,-rect.top,node.scrollWidth-node.clientWidth]),q:R.grade,mode:R.mode,place:sim.spawn.id};
    });
    const tap=x=>touch?p.tap(x):p.click(x);
    async function slider(id,x){await p.locator('#'+id).evaluate((el,v)=>{el.value=v;el.dispatchEvent(new Event('input',{bubbles:true}));},x);}
    const url=pathToFileURL(path.resolve(e.HTML||'web/dev.html'));
    url.search=new URLSearchParams({go:'spring',q:touch?0:+(e.Q||2),weather:'after',wind:4,dir:45,gust:0});
    try{
        await p.goto(url.href);await p.waitForFunction(()=>window.ready||window.failed,null,{timeout:90000});
        await ready();assert.equal((await read()).wind,4);
        if(touch)await tap('#climateButton');else await p.keyboard.press('y');
        let f=await read();assert(f.open);assert(f.overflow<2);await mark('open');
        await tap('[data-climate=storm]');await slider('windGrade',17);await slider('gustRatio',37);
        await slider('rainGauge',95);await slider('sight',32);await tap('#windRose');
        await slider('windDir',72);await ready();await mark('storm');
        f=await read();assert.equal(f.wind,17);assert.equal(f.gust,.37);assert.equal(f.dir,72);assert.equal(f.rain,95);
        assert(f.V>270&&f.V<311);assert(f.open&&f.state[0]&&f.state[1]&&!f.state[2]);assert(f.overflow<2);
        await slider('windGrade',0);await ready();f=await read();assert(f.air.every(x=>x===0));
        await tap('[data-climate=flurry]');await slider('rainGauge',6.3);await ready();f=await read();assert.equal(f.snow,6.3);
        assert(!f.rain&&f.state[2]&&!f.state[1]);await mark('flurry');
        if(touch){await p.setViewportSize({width:852,height:390});await ready();await mark('narrow');assert((await read()).overflow<2);}
        await tap('#solarLink');await ready();assert(!((await read()).open));
        assert(await p.isVisible('#dayPanel'));await tap('#foldSun');assert.equal((await read()).name,'flurry');
        await tap('#climateButton');await tap('#returnClimate');await ready();
        assert.equal((await read()).name,'clear');await tap('#foldClimate');assert(!(await read()).open);
        if(touch){await p.setViewportSize({width:320,height:600});await p.click('[data-click=settings]');await mark('settings');await tap('#wxOpen');await ready();await mark('small');assert((await read()).overflow<2);await tap('#foldClimate');}
        const snaps=[];
        if(!touch){
            const presets=await p.evaluate(()=>[...document.querySelectorAll('[data-climate]')].map(b=>b.dataset.climate));
            for(let [i,k] of presets.entries()){
                if(e.TARGET&&!e.TARGET.split(',').includes(k))continue;
                await p.evaluate(async({k,go})=>{
                    const {R}=game;
                    R.weather.userWind=false;R.weather.set(k);
                    await game.go(go);R.display(.01,true);
                    document.querySelector('#hud').classList.add('minimal');
                },{k,go:e.VIEW||'spring'});
                await ready();await mark(k+'-scene');
                let s=await read();assert.equal(s.name,k);snaps.push(s);
            }
            await p.evaluate(()=>{document.querySelector('#hud').classList.remove('minimal');});
            await p.keyboard.press('v');await ready();
        }
        assert.deepEqual(errors,[]);fs.writeFileSync(folder+'/'+name+'.json',JSON.stringify(snaps,null,2));
        console.log('PASS',name,snaps.length,'presets, local weather, direction, extreme winds, slider, clock, reset, 0 errors');
    }catch(ex){console.error(name,errors.slice(0,2));console.error(await read().catch(()=>null));await mark('error');throw ex}
    finally{await context.close()}
}
(async()=>{
 const b=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan','--ignore-gpu-blocklist','--disable-vulkan-surface','--disable-dev-shm-usage','--disable-background-timer-throttling','--disable-renderer-backgrounding']});
 try{if(!e.PHONE)await visit(b,false);if(!e.DESKTOP)await visit(b,true)}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
