// Verify the virtual studio console through the actual keyboard and touch UI.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),{chromium}=require('playwright');
const e=process.env,dir=e.RENDER||'tests/studio';
const url=pathToFileURL(path.resolve(e.HTML||'web/campus.html'));
url.searchParams.set('go','director');fs.mkdirSync(dir,{recursive:true});
async function run(browser,mobile){
    const name=mobile?'touch':'desk',errors=[];
    url.searchParams.set('q',mobile?'0':'2');
    const ctx=await browser.newContext({offline:true,hasTouch:mobile,isMobile:mobile,
        viewport:mobile?{width:390,height:844}:{width:1650,height:960}});
    const p=await ctx.newPage();p.setDefaultTimeout(22000);
    p.on('pageerror',x=>errors.push(x.stack));
    p.on('console',m=>{if(m.type()==='error'||m.text().includes('Feedback loop'))errors.push(m.text().slice(0,600));});
    p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url());});
    const act=()=>mobile?p.tap('#interact'):p.keyboard.press('e');
    const shot=tag=>p.screenshot({path:path.join(dir,name+'-'+tag+'.jpg'),quality:96,timeout:45000});
    const state=()=>p.evaluate(()=>{
        const {sim:s,R}=game,t=R.studio.live;
        const vals={count:s.byType.studio.length,prompt:s.prompt(),sel:s.selection?.kind,live:!!t,mode:R.mode};
        if(!t)return vals;
        const average=pair=>{
            const tex=pair.target;
            const arr=new Uint8Array(tex.width*tex.height*4);
            R.r.readRenderTargetPixels(tex,0,0,tex.width,tex.height,arr);
            let n=0,avg=0,sq=0;
            for(let i=0;i<arr.length;i+=4*11){n++;avg+=arr[i];sq+=arr[i]*arr[i];}
            return [Math.round(avg/n),Math.round(Math.sqrt(sq/n-(avg/n)**2))];
        };
        return {...vals,channel:t.a.channel,room:t.a.room,frames:t.pairs.map(i=>i.frames),images:t.pairs.map(average),
            preview:t.pairs.findIndex(i=>t.panels[2].material.map===i.target.texture)};
    });
    try{
        await p.goto(url.href,{timeout:90000});await p.waitForFunction(()=>window.ready||window.failed,null,{timeout:90000});
        await p.waitForFunction(()=>game.R.studio?.live?.pairs[0].frames>=2);
        const start=await state();console.log(name,'initial',JSON.stringify(start));await shot('start');
        assert.equal(start.live,true);assert.equal(start.count,3);assert.equal(start.room,1);
        assert.equal(start.sel,'studio');assert.equal(start.preview,0);assert.equal(start.channel,0);
        assert.ok(start.images.every(i=>i[1]>12));
        await act();await p.waitForFunction(()=>game.R.studio.live.a.channel===1);
        const other=await state();assert.equal(other.preview,1);await shot('second');
        await p.evaluate(()=>game.setPeriod('blue'));await p.waitForTimeout(750);
        const night=await state();assert.equal(night.mode,'blue');assert.notDeepEqual(night.images,start.images);
        assert.ok(night.frames.every((n,i)=>n>start.frames[i]));await shot('blue');
        await p.evaluate(()=>game.go('recording'));assert.equal((await state()).live,false);
        await p.evaluate(()=>game.go('director'));assert.equal((await state()).preview,1);
        await act();await p.waitForFunction(()=>game.R.studio.live.a.channel===0);assert.equal((await state()).preview,0);
        await p.evaluate(()=>game.go('gate'));assert.equal((await state()).live,false);
        assert.deepEqual(errors,[]);
        console.log(name,'verified',JSON.stringify(night));
    }catch(x){console.log(errors.slice(-3));await shot('failed').catch(()=>{});throw x;}
    finally{await ctx.close();}
}
(async()=>{
    const b=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan',
        '--ignore-gpu-blocklist','--disable-vulkan-surface','--disable-dev-shm-usage','--disable-background-timer-throttling','--disable-renderer-backgrounding']});
    try{await run(b,false);await run(b,true);}finally{await b.close();}
})().catch(x=>{console.error(x);process.exitCode=1;});
