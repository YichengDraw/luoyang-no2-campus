const path=require('path'),fs=require('fs'),{pathToFileURL}=require('url'),{chromium}=require('playwright'),assert=require('node:assert/strict'),env=process.env;
const root=env.RENDER||'tests/photo';fs.mkdirSync(root,{recursive:true});
(async()=>{
const b=await chromium.launch({headless:true,args:['--enable-gpu','--use-angle=vulkan','--enable-features=Vulkan','--ignore-gpu-blocklist','--disable-vulkan-surface','--disable-dev-shm-usage','--disable-background-timer-throttling','--disable-renderer-backgrounding']});
try{
for(const phone of (env.MODE?[env.MODE==='phone']:[false,true])){
 const prefix=phone?'touch':'desk';
 const p=await b.newPage({viewport:phone?{width:390,height:844}:{width:1560,height:890},hasTouch:phone,isMobile:phone,offline:true,acceptDownloads:true});
 p.setDefaultTimeout(14000);
 const errors=[];p.on('pageerror',e=>{console.log('ERROR',String(e).slice(0,220));errors.push(String(e))});p.on('console',m=>{if(['error','warning'].includes(m.type())&&!/GPU stall|performance warning/.test(m.text())){console.log(m.type(),m.text().slice(0,266));if(m.type()==='error')errors.push(m.text())}});
 const pic=async name=>p.screenshot({path:root+'/'+prefix+'-'+name+'.jpg',quality:92});
 const wait=async()=>p.waitForFunction(()=>document.querySelector('#finder[open]')?.dataset.ready==='1',null,{timeout:26000});
 const aim=async(u,v)=>{const B=await p.locator('.vfImage').boundingBox();await (phone?p.touchscreen.tap(B.x+B.width*u,B.y+B.height*v):p.mouse.click(B.x+B.width*u,B.y+B.height*v));await wait();return p.locator('#vfFocusValue').textContent()};
 const adjust=async(o)=>{await p.evaluate(o=>{for(const [key,val]of Object.entries(o)){let item=document.querySelector('#vf'+key);item.value=val;item.dispatchEvent(new Event(item.tagName==='SELECT'?'change':'input'));}},o);await wait()};
 const save=async name=>{
    let t=Date.now();let done=p.waitForEvent('download',{timeout:135000});await p.locator('#vfSave').click();const f=await done;const dest=root+'/'+prefix+'-'+name+'.png';
    await f.saveAs(dest);const stat=fs.readFileSync(dest),w=stat.readUInt32BE(16),h=stat.readUInt32BE(20);
    console.log('downloaded',prefix,name,w,h,Date.now()-t,'ms');
    assert.ok(stat.length>65000);await wait();return [w,h];
 };
 try{
    const loc=(env.ID||'class_desk'),q=phone?0:+(env.Q||2);
    await p.goto(pathToFileURL(path.resolve(env.HTML||'web/photo.html')).href+'?go='+loc+'&q='+q);
    await p.waitForFunction(()=>window.ready||window.failed,null,{timeout:75000});
    await p.waitForTimeout(210);
    const original=await p.evaluate(()=>[game.R.canvas.width,game.R.canvas.height,game.R.camera.position.toArray(),game.R.main.samples]);
    if(!phone)await p.keyboard.press('i');else{await p.keyboard.press('h');await pic('menu');await p.locator('#cameraButton').tap()}
    await wait();await pic('open');
    console.log('open',prefix,await p.evaluate(()=>[document.querySelector('#vfFocusValue').textContent,game.R.main.width,game.R.main.height,game.R.r.getContext().getError(),game.R.camera.position.toArray()]));
    await p.locator('#vfThird').click();await p.locator('[data-set=mm-50]').click();await adjust({Stop:0});
    const foreground=await aim(.55,.78);await pic('focus');
    if(env.QUICK){console.log('QUICK',foreground);continue}
    if(phone){
        await p.locator('[data-tab="5"]').tap();await pic('options');
        assert.deepEqual(await save('print'),[1152,1440]);
        await p.setViewportSize({width:844,height:390});await p.waitForTimeout(320);await wait();await p.locator('[data-tab="0"]').tap();await pic('turned');
        await p.locator('[data-ratio="2:3"]').tap();await wait();
        const bad=await p.evaluate(()=>[...document.querySelectorAll('#finder button')].filter(e=>e.offsetWidth>0&&e.getBoundingClientRect().right>innerWidth+.2).map(e=>e.textContent));
        assert.deepEqual(bad,[]);
        await p.locator('#vfBack').tap();await p.setViewportSize({width:390,height:844});await p.waitForTimeout(320);
    }else{
        await adjust({Size:1920,Quality:40});
        assert.deepEqual(await save('close'),[1920,1280]);
        const far=await aim(.48,.17);console.log('focus',foreground,far);
        await save('far');
        let rect=await p.locator('.vfImage').boundingBox();
        await p.mouse.move(rect.x+rect.width*.4,rect.y+rect.height*.7);await p.mouse.down();await p.mouse.move(rect.x+rect.width*.45,rect.y+rect.height*.688,{steps:4});await p.mouse.up();await wait();
        await p.locator('[data-ratio="16:9"]').click();await adjust({Mm:28,EV:1,Stop:4,Size:3840,Quality:12});
        await pic('pan');
        assert.deepEqual(await save('4k'),[3840,2160]);
        await adjust({Quality:96});await p.locator('#vfSave').click();await p.waitForTimeout(180);
        await p.locator('#vfSave').click();await wait();assert.ok(await p.locator('#vfBar').isHidden());
        await p.keyboard.press('Escape');
    }
    await p.waitForTimeout(310);assert.ok(!await p.locator('#finder').isVisible());
    const saved=await p.evaluate(()=>[game.R.canvas.width,game.R.canvas.height,game.R.camera.position.toArray(),game.R.main.samples,game.R.r.getContext().getError(),game.R.captureOpen]);
    console.log('restored',prefix,JSON.stringify(saved));
    assert.deepEqual([saved[0],saved[1],saved[3],saved[4],saved[5]],[original[0],original[1],original[3],0,false]);
    if(!phone){
        await p.keyboard.press('u');await p.keyboard.press('i');assert.equal(await p.locator('#finder').isVisible(),false);
        await p.locator('#foldSun').click();await p.keyboard.press('i');await wait();await p.keyboard.press('i');
        let key=p.waitForEvent('download');await p.keyboard.press('k');await (await key).saveAs(root+'/normal.png');
    }
    assert.equal(errors.length,0);
    await pic('back');
 }catch(e){await pic('fail').catch(()=>{});throw e}finally{await p.close()}
}
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
