// Ubuntu workstation only. HTML=... RENDER=tests/atlas node src/atlas/verify.cjs
const {chromium}=require('playwright');
const fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url');
const assert=require('node:assert/strict');
const {HTML,RENDER='tests/atlas',SOFTWARE,CAMERA,ALL_CAMERAS,COMPARE}=process.env;
if(!HTML)throw Error('Set HTML to the packaged atlas');
const file=pathToFileURL(path.resolve(HTML));
if(CAMERA)file.hash=CAMERA;
fs.mkdirSync(RENDER,{recursive:true});
(async()=>{
  const args=SOFTWARE?['--disable-webgl']:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan','--ignore-gpu-blocklist','--disable-vulkan-surface','--enable-unsafe-webgpu','--disable-dev-shm-usage','--disable-background-timer-throttling','--disable-renderer-backgrounding'];
  const browser=await chromium.launch({headless:true,args});
  try{
    const context=await browser.newContext({viewport:{width:1440,height:864},hasTouch:true,offline:true});
    const page=await context.newPage();
    page.setDefaultTimeout(12000);
    const errors=[];
    let loadedPieces=0;
    await page.addInitScript(()=>{
      window.activeBlobs=new Set();
      const create=URL.createObjectURL.bind(URL),revoke=URL.revokeObjectURL.bind(URL);
      URL.createObjectURL=blob=>{const url=create(blob);window.activeBlobs.add(url);return url};
      URL.revokeObjectURL=url=>{window.activeBlobs.delete(url);return revoke(url)};
    });
    page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,1000))});
    page.on('pageerror',e=>errors.push(e.stack?.slice(0,1200)||String(e)));
    page.on('request',r=>{
      if(/^https?:/.test(r.url()))errors.push('network: '+r.url().slice(0,180));
      if(/^file:.*\.js$/.test(r.url()))loadedPieces++;
    });
    const shot=name=>page.screenshot({path:path.join(RENDER,name+'.jpg'),type:'jpeg',quality:91});
    const ready=async()=>{
      await page.waitForFunction(()=>document.documentElement.dataset.ready==='true');
      return page.evaluate(()=>({...document.documentElement.dataset}));
    };
    const key=name=>page.keyboard.press(name);
    const click=selector=>page.locator(selector).first().click();
    const go=async keyName=>{await key(keyName);return await ready()};
    const start=Date.now();
    await page.goto(file.href,{waitUntil:'load',timeout:90000});
    const first=await ready();
    const count=await page.locator('#progress button').count();
    const weather=await page.locator('#progress [data-lights]').evaluateAll(nodes=>nodes
      .map(b=>({camera:b.dataset.view,options:b.dataset.lights.split(' ')}))
      .filter(v=>v.options.includes('rain')&&v.options.length>1)
      .sort((a,b)=>b.options.length-a.options.length)[0]);
    console.log('Loaded '+first.camera+' · '+count+' scenes · '+first.package+' · '+first.renderer+' · '+(Date.now()-start)+' ms');
    assert.equal(first.renderer,SOFTWARE?'canvas2d':'webgl2');
    assert.equal(loadedPieces,first.package==='split'?1:0,'Initial panorama should be the only external script loaded');
    await shot('01-home');
    await key('l');await page.waitForTimeout(360);await shot('02-index');
    assert.equal(await page.locator('#entries button').count(),count);
    const filterRows=await page.locator('#filters button:visible').evaluateAll(buttons=>new Set(buttons.map(b=>b.offsetTop)).size);
    assert.equal(filterRows,1,'Desktop directory has an orphan filter');
    if(await page.locator('#filters button:visible').count()>1)await page.locator('#filters button:visible').nth(1).click();
    await click('#tab-map');await shot('03-map');
    const clusterCount=await page.locator('#markers button').count();
    assert.ok(clusterCount>0);
    if(await page.locator('#mapBase').count()){
      await click('#mapBase');
      assert.ok(await page.locator('#markers').isHidden());
      await click('#mapBase');
      assert.ok(await page.locator('#markers').isVisible());
    }
    await page.locator('#markers button').last().click();
    assert.ok(await page.locator('#locations button').count()>0);
    await click('#locations button');await ready();
    await key('i');await page.waitForTimeout(350);await shot('04-info');await key('Escape');
    await page.locator('#progress button').first().click();const base=await ready();
    if(count>1){
      const next=await go('ArrowRight');assert.notEqual(next.camera,base.camera);
      assert.equal((await go('ArrowLeft')).camera,base.camera);
    }
    if(await page.locator('.lights button:visible').count()>1){
      await page.locator('.lights button:visible:not([aria-pressed="true"])').last().click();
      const last=await ready();assert.notEqual(last.light,base.light);
      await shot('05-alt-light');
      await click('button[data-light="'+base.light+'"]');
      const original=await ready();
      assert.equal(original.light,base.light);assert.equal(original.camera,base.camera);
    }
    await key('p');
    await page.mouse.move(700,409);await page.mouse.down();
    await page.mouse.move(414,360,{steps:9});await page.mouse.up();
    await page.waitForFunction(()=>Math.abs(+document.documentElement.dataset.yaw)>.1);
    await page.mouse.wheel(0,-290);
    await page.waitForFunction(()=>+document.documentElement.dataset.zoom>1.1);
    await key('r');
    await page.waitForFunction(()=>Math.abs(+document.documentElement.dataset.yaw)<.001&&Math.abs(+document.documentElement.dataset.zoom-1)<.001);
    await key('Space');await page.waitForFunction(()=>Math.abs(+document.documentElement.dataset.yaw)>.01);
    await key('Space');await key('r');
    await key('h');assert.ok(await page.locator('#tour.clean').count());await key('h');
    await click('#full');await page.waitForFunction(()=>!!document.fullscreenElement);
    await key('f');await page.waitForFunction(()=>!document.fullscreenElement);
    await key('p');
    await page.setViewportSize({width:390,height:844});await page.waitForTimeout(290);
    await shot('06-mobile');
    await page.locator('#map').tap();await page.waitForTimeout(340);await shot('07-mobile-map');
    await page.locator('#close').tap();
    await page.locator('#list').tap();await page.waitForTimeout(335);await shot('08-mobile-index');
    await page.locator('#close').tap();
    await key('p');
    const client=await page.context().newCDPSession(page);
    const touch=(type,x1,x2)=>client.send('Input.dispatchTouchEvent',{type,touchPoints:type==='touchEnd'?[]:[{x:x1,y:345,id:1},{x:x2,y:356,id:2}]});
    await touch('touchStart',155,235);await touch('touchMove',110,280);await touch('touchEnd');
    await page.waitForFunction(()=>+document.documentElement.dataset.zoom>1.35);
    await key('r');
    await page.setViewportSize({width:844,height:390});await page.waitForTimeout(310);
    await shot('09-mobile-wide');
    await page.setViewportSize({width:1440,height:864});
    if(count>1){
      // Race the decoder with another target, then coalesce a burst of 30 changes.
      const before=loadedPieces;
      const wanted=await page.evaluate(async()=>{
        const segments=Array.from(document.querySelectorAll('#progress button'));
        const i=segments.findIndex(b=>b.getAttribute('aria-current')==='true');
        const pick=n=>segments[(i+n)%segments.length];
        pick(1).click();
        await new Promise(r=>setTimeout(r,76));
        for(let j=1;j<=30;j++)pick(j).click();
        const target=pick(segments.length-1);
        target.click();
        return target.dataset.view;
      });
      assert.equal((await ready()).camera,wanted,'Stale response overrode most recent scene');
      if(first.package==='split')assert.ok(loadedPieces-before<=2,'Held keys loaded intermediate full panoramas');
      await page.locator('#progress button').first().click();await ready();
      await key('p');
      const hotspot=await page.$('#links .pin:visible');
      if(hotspot){
        // Lock the very same node for both the label check and the pointer action.
        const to=await hotspot.getAttribute('data-view');
        await hotspot.click();
        assert.equal((await ready()).camera,to,'Hotspot jumped to wrong position');
        console.log('Hotspot activated: '+to);
      }
      console.log('Burst selection settled on '+wanted);
    }
    if(await page.locator('#routes').count()){
      await key('t');await page.waitForTimeout(350);
      await shot('11-routes');
      const pathButton=page.locator('#routeCards [data-route="essentials"]');
      if(await pathButton.count()){
        await pathButton.click();
        const beginning=await ready();
        assert.equal(beginning.route,'essentials');
        assert.equal(+beginning.position,1);
        assert.equal(+beginning.stops,await page.locator('#progress button').count());
        assert.ok(+beginning.stops<count);
        const final=await go('ArrowLeft');
        assert.equal(final.position,final.stops);
        assert.equal((await go('ArrowRight')).camera,beginning.camera);
        await go('ArrowRight');await shot('12-route-stop');
        await key('l');
        assert.equal(await page.locator('#entries .entry').count(),+beginning.stops);
        await key('Escape');
        await key('m');await page.waitForTimeout(340);
        await shot('13-route-map');
        const routePoints=await page.locator('#journeyLine polyline').first().getAttribute('points');
        assert.equal(routePoints.trim().split(/\s+/).length,+beginning.stops);
        await key('Escape');await page.setViewportSize({width:375,height:812});
        await page.locator('#routes').tap();await page.waitForTimeout(345);
        await shot('14-route-mobile');
        await page.locator('#routeCards [data-route="all"]').tap();
        assert.equal((await ready()).route,'all');
        await shot('15-full-mobile');
        await page.setViewportSize({width:1440,height:864});
        console.log('Tour navigation: '+beginning.stops+' stops · wrap · direction map · return to full atlas');
      }else await key('Escape');
      const chapter=page.locator('#chapters [data-chapter="teaching"]:visible');
      if(await chapter.count()){
        await chapter.click();await ready();
        assert.equal(await chapter.getAttribute('aria-current'),'true');
        await shot('16-full-chapters');
      }
    }
    if(ALL_CAMERAS){
      await page.setViewportSize({width:1240,height:720});
      await page.emulateMedia({reducedMotion:'reduce'});
      const inventory=[];
      for(let i=0;i<count;i++){
        await page.locator('#progress button').nth(i).click();
        const camera=await ready();
        const variants=await page.locator('.lights [data-light]:visible').evaluateAll(nodes=>nodes.map(n=>n.dataset.light));
        for(const time of variants.length?variants:[camera.light]){
          if(variants.length)await page.locator('button[data-light="'+time+'"]').click();
          const state=await ready();
          assert.equal(state.camera,camera.camera);assert.equal(state.light,time);
          const dimensions=await page.locator('#lighting').textContent();
          const [width,height]=dimensions.match(/\d+/g).map(Number);
          assert.equal(width,2*height,'Non-equirectangular frame: '+camera.camera+'-'+time);
          inventory.push({id:camera.camera,time,width,height});
          if(ALL_CAMERAS==='shots')await shot('scene-'+camera.camera+'-'+time);
        }
      }
      fs.writeFileSync(path.join(RENDER,'inventory.json'),JSON.stringify(inventory,null,2));
      console.log('Decoded '+inventory.length+' equirectangular frames, verified 2:1 dimensions');
    }
    const leftovers=await page.evaluate(()=>[document.querySelectorAll('script[src]').length,window.activeBlobs.size]);
    assert.deepEqual(leftovers,[0,0],'Script nodes or blob URLs remained after loading');
    if(first.package==='split'){
      const moved=await context.newPage();
      moved.setDefaultTimeout(12000);
      moved.on('request',r=>{if(/^https?:/.test(r.url()))errors.push('network: '+r.url().slice(0,180))});
      const dir=fs.mkdtempSync(path.join(path.resolve(RENDER),'中文 路径-'));
      const nested=path.join(dir,'校园 图册','三维重建 · 全景');
      const copy=path.join(nested,'洛阳二高 导览.html');
      try{
        fs.mkdirSync(nested,{recursive:true});
        fs.copyFileSync(HTML,copy);
        await moved.goto(pathToFileURL(copy).href);
        await moved.locator('#loadProblem').waitFor({state:'visible'});
        assert.match(await moved.locator('#loadProblem').innerText(),/全景数据/);
        await moved.screenshot({path:path.join(RENDER,'10-missing-data.jpg'),type:'jpeg',quality:90});
        fs.symlinkSync(path.resolve(path.dirname(HTML),'全景数据'),path.join(nested,'全景数据'),'dir');
        await moved.locator('#retry').click();
        await moved.waitForFunction(()=>document.documentElement.dataset.ready==='true');
        assert.equal(await moved.locator('script[src]').count(),0);
        console.log('Moved HTML warning + Chinese/space path retry passed');
        if(await moved.locator('#bookmark').count()){
          const portal=path.join(dir,'校园入口.html');
          const rel=path.relative(dir,copy).split(path.sep).map(encodeURIComponent).join('/');
          const scene=weather?.camera||first.camera,light=weather?'rain':first.light;
          const params=new URLSearchParams({scene,light,
              route:first.route,yaw:'-27.5',pitch:'17.25',zoom:'1.65'});
          fs.writeFileSync(portal,'<!doctype html><meta charset="utf-8"><a href="'+rel+'?'+
            params.toString().replaceAll('&','&amp;')+'">前往机位</a>');
          await moved.goto(pathToFileURL(portal).href);
          await moved.locator('a').click();
          await moved.waitForFunction(()=>document.documentElement.dataset.ready==='true');
          const d=await moved.evaluate(()=>({...document.documentElement.dataset}));
          assert.equal(d.camera,scene);assert.equal(d.light,light);
          assert.ok(Math.abs(+d.yaw+27.5*Math.PI/180)<.0001);
          assert.ok(Math.abs(+d.pitch-17.25*Math.PI/180)<.0001);
          assert.ok(Math.abs(+d.zoom-1.65)<.001);
          if(weather){
            const rain=moved.locator('button[data-light="rain"]');
            assert.equal(await rain.getAttribute('aria-label'),'雨后');
            assert.equal(await rain.getAttribute('aria-pressed'),'true');
            for(const width of [1061,901,866,771,611,531,390,320]){
              await moved.setViewportSize({width,height:width===771?390:844});
              const clear=await moved.evaluate(()=>{
                const rects=[...document.querySelectorAll('header button')].filter(b=>b.offsetWidth)
                  .map(b=>b.getBoundingClientRect());
                return rects.every((a,i)=>a.left>=0&&a.right<=innerWidth+.5&&rects.slice(0,i).every(b=>
                  b.bottom<=a.top||b.top>=a.bottom||b.right<=a.left+.5||b.left>=a.right-.5));
              });
              assert.ok(clear,'Weather bar clips or overlaps at '+width+'px');
            }
            await moved.screenshot({path:path.join(RENDER,'17-weather-mobile.jpg'),type:'jpeg',quality:91});
            const alternate=weather.options.find(key=>key!=='rain');
            await moved.locator('button[data-light="'+alternate+'"]').tap();
            await moved.waitForFunction(k=>document.documentElement.dataset.ready==='true'&&
              document.documentElement.dataset.light===k,alternate);
            await moved.keyboard.press('4');
            await moved.waitForFunction(()=>document.documentElement.dataset.ready==='true'&&
              document.documentElement.dataset.light==='rain');
            const restored=await moved.evaluate(()=>({...document.documentElement.dataset}));
            for(const key of ['camera','light','route','yaw','pitch','zoom'])assert.equal(restored[key],d[key]);
            await moved.setViewportSize({width:1440,height:864});
            console.log('Rain · '+scene+' · '+weather.options.length+' skies · touch and key 4 round trip');
          }
          // Exercise the actual button while leaving the workstation clipboard alone.
          await moved.evaluate(()=>Object.defineProperty(navigator,'clipboard',{value:{
            writeText:async s=>{window.savedBookmark=s}
          }}));
          await moved.keyboard.press('i');await moved.locator('#bookmark').click();
          const bookmark=await moved.evaluate(()=>window.savedBookmark);
          assert.equal(bookmark.split('#')[0],pathToFileURL(copy).href);
          assert.ok(bookmark.includes('#'+encodeURIComponent(scene)+'/'+light));
          assert.ok(bookmark.endsWith('?yaw=-27.5&pitch=17.25&zoom=1.65'));
          await moved.keyboard.press('Escape');
          await moved.keyboard.press('r');
          await moved.waitForFunction(()=>Math.abs(+document.documentElement.dataset.zoom-1)<.0002&&!location.hash.includes('zoom='));
          await moved.goto(bookmark);
          await moved.waitForFunction(()=>Math.abs(+document.documentElement.dataset.zoom-1.65)<.0001);
          assert.equal(await moved.evaluate(()=>document.documentElement.dataset.light),light);
          assert.equal(await moved.locator('script[src]').count(),0);
          console.log('Portal query · nested Chinese paths · bookmark orientation and scale passed');
        }
      }finally{await moved.close();fs.rmSync(dir,{recursive:true,force:true})}
    }
    if(COMPARE){
      const companion=pathToFileURL(path.resolve(COMPARE));
      companion.hash=first.camera+'/'+first.light;
      await page.goto(companion.href,{waitUntil:'load',timeout:90000});
      const other=await ready();
      assert.notEqual(other.package,first.package,'COMPARE must refer to the other packaging mode');
      for(const k of ['camera','light','yaw','pitch','zoom'])assert.equal(other[k],first[k]);
      console.log('Identical initial viewpoint in both packaging modes');
    }
    if(errors.length)throw Error(errors.slice(0,5).join('\n'));
    console.log('PASS · '+clusterCount+' map clusters · offline · desktop · keyboard · fullscreen · touch · '+RENDER);
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
