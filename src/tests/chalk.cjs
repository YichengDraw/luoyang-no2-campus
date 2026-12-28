// Ubuntu, DEV=1 build. Loads the standalone page with the browser offline.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
const {chromium}=require('playwright');
const env=process.env;
const dir=env.RENDER||'tests/chalk';
const url=pathToFileURL(path.resolve(env.HTML||'web/campus.html'));
url.searchParams.set('go','lesson');
url.searchParams.set('q',env.Q||'1');
fs.mkdirSync(dir,{recursive:true});

async function run(browser,mobile){
    const type=mobile?'touch':'desk',problems=[];
    const context=await browser.newContext({acceptDownloads:true,offline:true,hasTouch:mobile,isMobile:mobile,
        viewport:mobile?{width:390,height:844}:{width:1440,height:864}});
    const p=await context.newPage();
    p.setDefaultTimeout(18000);
    p.on('pageerror',e=>problems.push(e.stack));
    p.on('console',m=>{if(m.type()==='error')problems.push(m.text().slice(0,2000));});
    p.on('request',r=>{if(/^https?:/.test(r.url()))problems.push(r.url());});
    const cdp=mobile?await context.newCDPSession(p):null;
    const key=k=>p.keyboard.press(k);
    const press=selector=>mobile?p.tap(selector):p.click(selector);
    const tool=async k=>{
        const selector='[data-chalk="'+k+'"]';
        await press(selector);
        if(['left','right','0','1','2','3','rub'].includes(k))
            assert.equal(await p.getAttribute(selector,'aria-pressed'),'true','Tool not selected: '+k);
    };
    const shot=tag=>p.screenshot({path:path.join(dir,type+'-'+tag+'.jpg'),quality:95,timeout:40000});
    const ready=side=>p.waitForFunction(s=>game.chalk.active&&game.chalk.ready&&game.chalk.panel.side===s,side);
    const frames=n=>p.evaluate(async n=>{while(n--)await new Promise(requestAnimationFrame);},n);
    const state=()=>p.evaluate(()=>{
        const {sim,R,chalk}=game;
        return {active:chalk.active,side:chalk.panel?.side,brush:chalk.brush,n:chalk.page?.count||0,mode:sim.selection?.kind,
            body:sim.position.toArray(),eye:R.camera.position.toArray(),fov:R.fov,yaw:sim.yaw,pitch:sim.pitch,
            textures:[...chalk.pages.values()].filter(p=>p.mesh).length,where:sim.spawn.id,
            hud:getComputedStyle(document.querySelector('#hud')).display};
    });
    // Use the physical dimensions of the hero board as an independent reference.
    const uv=async (side,coords)=>p.evaluate(({side,coords})=>{
        const {R,sim}=game,canvas=R.r.domElement,b=canvas.getBoundingClientRect(),C=R.camera;
        return coords.map(([x,y])=>{
            const w=sim.eye.clone().set(-41.696,35.25-1.51125*side-(x-.5)*1.0555,10.2875+(.5-y)*1.139);
            const v=w.project(C);
            return [b.left+(v.x+1)*.5*b.width,b.top+(1-v.y)*.5*b.height];
        });
    },{side,coords});
    const drag=async(side,coords)=>{
        const xy=await uv(side,coords);
        if(!mobile){
            await p.mouse.move(...xy[0]);await p.mouse.down();
            for(const pt of xy.slice(1))await p.mouse.move(...pt,{steps:4});
            await p.mouse.up();
        }else{
            const touch=(type,pt)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:pt?[{x:pt[0],y:pt[1],id:7}]:[]});
            await touch('touchStart',xy[0]);
            for(const pt of xy.slice(1))await touch('touchMove',pt);
            await touch('touchEnd');
        }
        await frames(2);
    };
    const checkControls=async()=>{
        const clipped=await p.evaluate(()=>[...document.querySelectorAll('.chalk-chip button')].filter(btn=>{
            const r=btn.getBoundingClientRect();
            return r.width<1||r.x<-.25||r.y<-.25||r.right>innerWidth+.25||r.bottom>innerHeight+.25||
                !btn.contains(document.elementFromPoint((r.left+r.right)/2,(r.top+r.bottom)/2));
        }).map(b=>b.dataset.chalk));
        assert.deepEqual(clipped,[],'Clipped or obstructed writing controls');
    };
    const lookAt=async side=>{
        await p.evaluate(side=>{
            const {sim}=game,v=game.views.find(v=>v.id==='lesson');
            const y=35.25-1.51125*side;
            sim.warp({...v,eye:[-43.0,y+.14*side,10.20],target:[-41.696,y,10.29],fov:76,mode:'walk'});
        },side);
        await p.waitForFunction(s=>game.chalk.aim()?.side===s&&!document.querySelector('#interact').hidden,side);
        await frames(2);
    };
    // Sample the final WebGL composited image, not the editor canvas. This
    // detects texture flips, misplaced overlays and shader compilation errors.
    const light=async (side,x,y)=>{
        const [q]=await uv(side,[[x,y]]);
        return p.evaluate(([x,y])=>{
            const {R}=game;R.display(0);
            const v=R.r.domElement,canvas=document.createElement('canvas');
            canvas.width=canvas.height=5;
            const ctx=canvas.getContext('2d');
            ctx.drawImage(v,Math.round(x*v.width/innerWidth)-2,Math.round(y*v.height/innerHeight)-2,5,5,0,0,5,5);
            const d=ctx.getImageData(0,0,5,5).data;
            let hi=0;
            for(let i=0;i<d.length;i+=4)hi=Math.max(hi,.23*d[i]+.68*d[i+1]+.09*d[i+2]);
            return Math.round(hi);
        },q);
    };
    const photograph=async(tag,side,x,y)=>{
        const [q]=await uv(side,[[x,y]]);
        const view=p.viewportSize();
        const saved=p.waitForEvent('download');
        if(mobile&&await p.evaluate(()=>game.chalk.active))await tool('photo');
        else await key('k');
        const file=path.join(dir,type+'-'+tag+'.png');
        await (await saved).saveAs(file);
        assert.ok(fs.statSync(file).size>30000,'Empty photo');
        const value=await p.evaluate(async({data,u,v})=>{
            const im=new Image();im.src='data:image/png;base64,'+data;await im.decode();
            const c=document.createElement('canvas'),ctx=c.getContext('2d');
            ctx.drawImage(im,Math.round(u*im.width)-3,Math.round(v*im.height)-3,7,7,0,0,7,7);
            const pixels=ctx.getImageData(0,0,7,7).data;
            let hi=0;
            for(let j=0;j<pixels.length;j+=4)hi=Math.max(hi,.23*pixels[j]+.68*pixels[j+1]+.09*pixels[j+2]);
            return Math.round(hi);
        },{data:fs.readFileSync(file).toString('base64'),u:q[0]/view.width,v:q[1]/view.height});
        return value;
    };
    try{
        await p.goto(url.href,{timeout:60000});
        await p.waitForFunction(()=>window.ready||window.failed,undefined,{timeout:75000});
        const entry=await p.evaluate(()=>({
            fail:window.failed||'',count:window.game?.chalk?.rooms.length,webgl:!!window.game?.R?.r,
            meshes:window.game?.chalk?.pages.size,center:window.game?.chalk?.prompt()
        }));
        assert.equal(entry.fail,'');assert.ok(entry.webgl);assert.ok(entry.count>=66,'Missing classroom boards');
        await p.evaluate(()=>{
            window.chalkTouches=[];
            for(const name of ['pointerdown','pointerup','pointercancel','click'])window.addEventListener(name,e=>{
                if(!game.chalk.active)return;
                window.chalkTouches.push([name,e.pointerType,e.pointerId,e.target.closest('button')?.dataset.chalk||e.target.className]);
                if(window.chalkTouches.length>12)window.chalkTouches.shift();
            },true);
        });
        assert.equal(entry.meshes,0);assert.equal(entry.center,'');
        await p.waitForFunction(()=>game.sim.selection?.kind==='screen');
        await (mobile?press('#interact'):key('e'));await frames(2);
        assert.ok(!(await state()).active,'LCD must keep E');
        await p.evaluate(()=>game.go('lesson_light'));await frames(3);
        assert.equal((await state()).mode,'switch');
        await (mobile?press('#interact'):key('e'));await frames(2);
        assert.ok(!(await state()).active,'Light must keep E');
        await (mobile?press('#interact'):key('e'));
        await lookAt(-1);const before=await state();
        await shot('near');
        await (mobile?press('#interact'):key('e'));
        await ready(-1);await checkControls();
        assert.equal((await state()).hud,'none');
        await shot('left');
        const blank=await light(-1,.5,.76);
        await tool('1');
        await drag(-1,[[.16,.76],[.5,.76],[.83,.76]]);
        const bright=await light(-1,.5,.76);
        assert.ok(bright-blank>28,JSON.stringify({blank,bright}));
        assert.equal((await state()).n,1);
        await tool('rub');
        await drag(-1,[[.5,.68],[.5,.82]]);
        const rubbed=await light(-1,.5,.76);
        assert.ok(bright-rubbed>28,JSON.stringify({bright,rubbed}));
        if(mobile)await tool('undo');else await key('Control+z');
        await frames(2);assert.equal((await state()).n,1);
        assert.ok(await light(-1,.5,.76)>rubbed+28);
        await tool('redo');await frames(2);assert.equal((await state()).n,2);
        assert.ok(await light(-1,.5,.76)<bright-28);
        await tool('undo');
        await tool('2');await drag(-1,[[.24,.855],[.26,.895],[.34,.816]]);
        await shot('written');
        const editorShot=await photograph('writing',-1,.5,.76);
        assert.ok(editorShot>rubbed+24,JSON.stringify({editorShot,rubbed}));
        await tool('right');await ready(1);
        assert.equal((await state()).n,0);
        const dot=await light(1,.462,.483);
        await tool('clean');await frames(2);
        const clean=await light(1,.462,.483);
        assert.ok(dot-clean>20,JSON.stringify({dot,clean}));
        await tool('undo');await frames(2);
        assert.ok(await light(1,.462,.483)>clean+20);
        if(mobile){
            await p.setViewportSize({width:844,height:390});await frames(4);await checkControls();
        }
        await tool('3');await drag(1,[[.23,.86],[.51,.86],[.74,.86]]);
        await shot('right');
        assert.equal((await state()).n,1);
        if(mobile){
            await p.setViewportSize({width:390,height:844});await frames(4);await checkControls();
        }
        await (mobile?tool('finish'):key('Escape'));await frames(2);
        const after=await state();
        assert.ok(!after.active&&after.hud!=='none');
        assert.equal(await p.evaluate(()=>game.panel),null,'Finishing a touch opened the HUD beneath the button');
        assert.ok(Math.hypot(...before.body.map((v,i)=>v-after.body[i]))<.034,'Player moved while writing');
        assert.ok(Math.abs(after.yaw-before.yaw)+Math.abs(after.pitch-before.pitch)<.0001,'Look changed on exit');
        assert.ok(Math.abs(after.fov-before.fov)<.02,'FOV changed on exit');
        const walking=await photograph('walking',-1,.5,.76);
        assert.ok(walking>rubbed+16,JSON.stringify({walking,rubbed}));
        await lookAt(1);await (mobile?press('#interact'):key('e'));await ready(1);
        assert.equal((await state()).n,1);
        await (mobile?tool('finish'):key('e'));await frames(2);assert.ok(!(await state()).active);
        await p.evaluate(()=>game.go('arrival'));await frames(3);
        assert.equal((await state()).textures,0,'Far rasters must be released');
        await lookAt(-1);await frames(2);
        assert.ok(await light(-1,.5,.76)>rubbed+16,'Ink must return with the room');
        await (mobile?press('#interact'):key('e'));await ready(-1);
        assert.equal((await state()).n,2);
        await p.evaluate(()=>game.go('lesson_book'));await frames(3);
        assert.ok(!(await state()).active,'Travel must exit writing');
        assert.equal((await state()).mode,'book');
        if(entry.count>66&&await p.evaluate(()=>game.chalk.rooms.some(r=>r.display.slide==='prep'))){
            await p.evaluate(()=>{
                const v=game.views.find(v=>v.id==='prep');
                game.sim.warp({...v,eye:[45.61,28.77,6.0],target:[45.61,29.409,6.094],fov:80,mode:'walk'});
            });
            await p.waitForFunction(()=>game.chalk.aim()?.room.display.slide==='prep');
            await (mobile?press('#interact'):key('e'));await ready(1);
            assert.ok(await p.evaluate(()=>game.chalk.panel.width>1.18&&game.chalk.panel.height>1.27));
            await (mobile?tool('finish'):key('e'));await frames(2);
            assert.equal(await p.evaluate(()=>game.panel),null);
        }
        assert.deepEqual(problems,[]);
        console.log('PASS',type,entry.count,'rooms · LCD/light · ink, eraser, undo/redo · original marks · photos · navigation · cache',JSON.stringify({blank,bright,rubbed,dot,clean,editorShot,walking}));
    }catch(e){
        console.error(type,problems.slice(0,4));
        console.error(await state().catch(()=>null),await p.evaluate(()=>window.chalkTouches).catch(()=>[]));
        await shot('failure').catch(()=>{});
        throw e;
    }finally{await context.close();}
}
(async()=>{
    const browser=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan',
        '--ignore-gpu-blocklist','--disable-vulkan-surface','--enable-unsafe-webgpu','--disable-dev-shm-usage',
        '--disable-background-timer-throttling','--disable-renderer-backgrounding']});
    try{
        for(const mobile of env.MOBILE===undefined?[false,true]:[env.MOBILE==='1'])await run(browser,mobile);
    }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});

