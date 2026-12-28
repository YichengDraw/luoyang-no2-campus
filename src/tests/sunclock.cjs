const {chromium}=require('playwright'), assert=require('node:assert/strict'), path=require('path'),fs=require('fs'),{pathToFileURL}=require('url'),e=process.env;
const out=e.RENDER||'tests/sunclock';fs.mkdirSync(out,{recursive:true});
(async()=>{
 const b=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan','--ignore-gpu-blocklist','--disable-vulkan-surface','--disable-dev-shm-usage','--disable-background-timer-throttling','--disable-renderer-backgrounding']});
 try{
 for(const mobile of e.DESK?[false]:[false,true]){
    const s=mobile?'phone':'desk',w=mobile?390:1520,h=mobile?844:920;
    const p=await b.newPage({viewport:{width:w,height:h},hasTouch:mobile,isMobile:mobile,offline:true});
    let err=[];
    p.on('console',m=>{if(m.type()==='error')err.push(m.text())});p.on('pageerror',n=>err.push(n.stack));
    p.on('request',r=>{if(/^https?:/.test(r.url()))err.push(r.url())});
    const pause=ms=>p.waitForTimeout(ms);
    async function shot(tag){await pause(260);await p.screenshot({path:path.join(out,s+'-'+tag+'.jpg'),quality:94,timeout:30000});if(err.length)throw Error(err.slice(0,2).join('\n').slice(0,1500))}
    const click=id=>mobile?p.tap(id):p.click(id);
    const get=id=>p.locator(id).innerText();
    await p.goto(pathToFileURL(path.resolve(e.HTML)).href+(mobile?'':'?go=teach_match&q=2'),{timeout:70000});
    if(!mobile)await p.waitForFunction(()=>window.ready||window.failed,null,{timeout:55000});
    await click(mobile?'#cover [data-click=settings]':'#hud [data-click=settings]');await shot('settings');
    await click('#solarOpen');
    await p.waitForSelector('#dayPanel',{state:'visible',timeout:70000});
    const test=async (date,time,id)=>{
      await p.locator('#sunDate').fill(date);await p.evaluate(t=>{let q=document.getElementById('sunMinute');q.value=t;q.dispatchEvent(new Event('input'));q.dispatchEvent(new Event('change'))},time);
      await pause(255);const d=await p.evaluate(()=>{let R=game.R;return [R.preset.azimuth,R.preset.elevation,game.q,R.mode,R.u.solarArc.value]});
      console.log(s,id,await get('#sunTime'),await get('#sunRise'),await get('#sunSet'),JSON.stringify(d));
      assert.equal(d[3],'day');assert.ok(d[4]>0);await shot(id)
    };
    await test('2026-09-01',535,'morning');
    await click('#sunDec');assert.equal((await p.locator('#sunDate').inputValue()).slice(5),'12-22');
    await click('#sunPlay');await p.waitForFunction(()=>+document.getElementById('sunMinute').value>538);
    await click('#sunPlay');assert.equal(await p.getAttribute('#sunPlay','aria-pressed'),'false');
    const paused=await p.locator('#sunMinute').inputValue();
    await pause(240);assert.equal(await p.locator('#sunMinute').inputValue(),paused);
    await click('#sunJune');assert.equal((await p.locator('#sunDate').inputValue()).slice(5),'06-21');
    if(!mobile){
        await test('2026-06-21',750,'noon');await test('2026-12-21',750,'winter');
        await test('2026-05-25',1054,'evening');
        await p.evaluate(()=>game.go('class_front'));await test('2026-12-21',570,'window');
        await p.evaluate(()=>game.go('gate_drone'));await test('2026-06-21',1120,'dusk');
        await p.keyboard.press('u');assert.equal(await p.isVisible('#dayPanel'),false);
        await p.keyboard.press('u');assert.equal(await p.isVisible('#dayPanel'),true);
    }else{
        await p.setViewportSize({width:844,height:390});await shot('landscape');await click('#foldSun');
        await click('#hud [data-click=settings]');await shot('wide-settings');await click('#solarOpen');
    }
    await click('#resetSun');assert.equal(await p.isVisible('#dayPanel'),false);
    assert.equal(await p.evaluate(()=>game.R.u.solarArc.value),-1);
    await click('#periodBtn');await pause(180);assert.equal(await p.evaluate(()=>game.R.mode),'gold');
    if(err.length)throw Error(err.join('\n').slice(0,1800));
    console.log(s,'pass');await p.close();
 }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
