// On Ubuntu with a DEV=1 standalone scene. Both input methods run offline.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),{chromium}=require('playwright');
const env=process.env,dir=env.RENDER||'tests/classcard';
fs.mkdirSync(dir,{recursive:true});
const url=pathToFileURL(path.resolve(env.HTML||'web/campus.html'));
url.searchParams.set('go','classcard');

async function run(browser,mobile){
    const name=mobile?'touch':'desk',errors=[];
    const viewport=mobile?{width:390,height:844}:{width:1440,height:864};
    const context=await browser.newContext({offline:true,hasTouch:mobile,isMobile:mobile,viewport});
    const page=await context.newPage();page.setDefaultTimeout(24000);
    page.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url());});
    page.on('pageerror',err=>errors.push(err.message));
    page.on('console',msg=>{if(msg.type()==='error')errors.push(msg.text().slice(0,430));});
    const shot=key=>page.screenshot({path:path.join(dir,name+'-'+key+'.jpg'),quality:94,timeout:45000});
    const frames=n=>page.evaluate(async n=>{while(n-->0)await new Promise(requestAnimationFrame);},n);
    const open=async()=>{
        await page.waitForFunction(()=>game.sim.cards.prompt()&&!document.querySelector('#interact').hidden);
        if(mobile)await page.tap('#interact');else await page.keyboard.press('e');
        await page.waitForFunction(()=>game.panel==='classcard'&&game.sim.cards.active);
        await page.waitForTimeout(230);
    };
    const closed=async()=>{
        await page.waitForFunction(()=>!game.panel&&!game.sim.cards.active);
        await frames(3);
        assert.equal(await page.locator('#classCard').isVisible(),false);
        assert.equal(await page.evaluate(()=>game.sim.cards.pick()?.card.code),'1-302');
    };
    const fit=async()=>{
        const bad=await page.evaluate(()=>{
            const dlg=document.querySelector('#classCard'),box=dlg.getBoundingClientRect(),
                btn=dlg.querySelector('button'),r=btn.getBoundingClientRect();
            return box.left<-.5||box.right>innerWidth+.5||box.top<-.5||box.bottom>innerHeight+.5||
                dlg.querySelector('.cc-body').scrollWidth>dlg.clientWidth+1||
                !btn.contains(document.elementFromPoint(r.x+r.width*.5,r.y+r.height*.5));
        });
        assert.equal(bad,false,'Schedule is clipped or close button is unavailable');
    };
    try{
        await page.goto(url.href,{timeout:95000});
        await page.waitForFunction(()=>window.ready||window.failed,null,{timeout:95000});
        await page.waitForFunction(()=>window.game?.sim?.cards?.pick());
        await frames(4);await shot('door');
        const audit=await page.evaluate(()=>{
            const s=game.sim,c=s.cards,eye=s.eye.clone(),dir=s.forward.clone(),bad=[],tot=c.data.groups.map(g=>g.cards.length);
            const first=c.pick().card.code;
            for(const g of c.data.groups)for(const b of g.cards){
                s.eye.set(b.x,b.y-1.05,b.z);s.forward.set(0,1,0);
                if(c.pick()?.card.code!==b.code)bad.push([b.code,'face']);
                s.eye.set(b.x,b.y+.9,b.z);s.forward.set(0,-1,0);
                if(c.pick())bad.push([b.code,'reverse']);
                s.eye.set(b.x+.88,b.y-1,b.z);s.forward.set(0,1,0);
                if(c.pick())bad.push([b.code,'door']);
            }
            s.eye.copy(eye);s.forward.copy(dir);
            return {bad,first,tot,eye:eye.toArray(),look:dir.toArray()};
        });
        assert.deepEqual(audit.tot,[2,6,7,7,2,6,7,7,2,6,7,7]);assert.deepEqual(audit.bad,[]);
        assert.equal(audit.first,'1-302');
        await open();await fit();await shot('schedule');
        assert.equal(await page.textContent('#ccRoom'),'1-302');
        assert.equal(await page.locator('.cc-schedule td').count(),40);
        assert.equal(await page.locator('.cc-order li').count(),6);
        assert.equal(await page.textContent('.cc-order [aria-current]'),'1-302');
        assert.ok((await page.textContent('#classCard')).includes('示例'));
        if(mobile){
            await page.setViewportSize({width:844,height:390});await fit();await shot('landscape');
            await page.setViewportSize(viewport);await page.tap('#classCard .cc-close');
        }else await page.keyboard.press('Escape');
        await closed();
        const look=await page.evaluate(()=>game.sim.forward.toArray());
        assert.ok(Math.hypot(...look.map((x,i)=>x-audit.look[i]))<.008,'Look direction changed after closing');
        await open();
        if(mobile)await page.touchscreen.tap(4,13);else await page.keyboard.press('e');
        await closed();
        await open();
        await page.evaluate(()=>game.go('affairs'));await frames(5);
        assert.ok(await page.evaluate(()=>!game.panel&&!game.sim.cards.active&&!game.sim.cards.pick()&&game.sim.spawn.id==='affairs'));
        await shot('office');
        await page.evaluate(()=>game.go('lesson_light'));await frames(5);
        assert.ok(await page.evaluate(()=>!game.sim.cards.pick()&&game.sim.selection?.kind==='switch'));
        assert.deepEqual(errors,[]);
        console.log('PASS',name,'66 screens · front, reverse and door · 40 periods · 2 close methods · switch · admissions office · offline');
    }catch(e){
        console.log(errors.slice(0,3),await page.evaluate(()=>window.failed||[window.game?.panel,window.game?.sim?.cards?.pick(),window.game?.snapshot()]).catch(()=>null));
        await shot('failed').catch(()=>{});throw e;
    }finally{await context.close();}
}
(async()=>{
    const browser=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan',
        '--ignore-gpu-blocklist','--disable-vulkan-surface','--disable-dev-shm-usage','--disable-background-timer-throttling',
        '--disable-renderer-backgrounding']});
    try{for(const mobile of env.MOBILE===undefined?[false,true]:[env.MOBILE==='1'])await run(browser,mobile);}
    finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
