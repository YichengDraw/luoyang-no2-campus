// Run on Ubuntu with the DEV=1 standalone HTML, no network access.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
const {chromium}=require('playwright');
const e=process.env,dir=e.RENDER||'tests/scope';
const url=pathToFileURL(path.resolve(e.HTML||'web/campus.html'));
url.searchParams.set('go','scope');url.searchParams.set('q',e.Q||'1');
fs.mkdirSync(dir,{recursive:true});
async function run(browser,mobile){
    const name=mobile?'touch':'desk',errors=[];
    const ctx=await browser.newContext({acceptDownloads:true,offline:true,hasTouch:mobile,isMobile:mobile,
        viewport:mobile?{width:390,height:844}:{width:1440,height:864}});
    const p=await ctx.newPage();p.setDefaultTimeout(20000);
    p.on('pageerror',x=>errors.push(x.stack));
    p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,3000));});
    p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url());});
    const cdp=mobile?await ctx.newCDPSession(p):null;
    const click=s=>mobile?p.tap(s):p.click(s);
    const key=s=>p.keyboard.press(s);
    const button=k=>click('[data-scope="'+k+'"]');
    const shot=tag=>p.screenshot({path:path.join(dir,name+'-'+tag+'.jpg'),quality:94,timeout:40000});
    const state=()=>p.evaluate(()=>{
        const {scope:s,R,sim,active,panel}=game;
        return {active,panel,on:s.active,ready:s.ready,loc:sim.spawn.id,eye:sim.eye.toArray(),pos:R.camera.position.toArray(),
            fov:R.fov,off:R.camera.view?.enabled,parts:Object.keys(s.parts),pointer:!!s.pointer,
            focus:s.focusMM,x:s.shiftX,y:s.shiftY,theta:s.angle,gate:s.gate,field:s.field,sample:s.sample,
            selection:sim.selection?.kind,prompt:document.querySelector('#interact').textContent,
            hud:getComputedStyle(document.querySelector('#hud')).display,
            textures:R.r.info.memory.textures,allocated:!!s.optics};
    });
    const frames=n=>p.evaluate(async n=>{while(n--)await new Promise(requestAnimationFrame);},n);
    const enter=async()=>{
        await p.waitForFunction(()=>game.scope.aim()&&!document.querySelector('#interact').hidden);
        if(mobile)await click('#interact');else await key('e');
        await p.waitForFunction(()=>game.scope.active&&game.scope.ready);
    };
    const idle=()=>p.waitForFunction(()=>{
        const s=game.scope;
        return s.active&&s.ready&&!s.motion&&Math.abs(s.shiftX-s.x+s.sample*5.4)<.001&&Math.abs(s.shiftY-s.y)<.001
            &&Math.abs(s.focusMM-s.focus*.29)<.001;
    });
    const verifyUI=async()=>{
        const bad=await p.evaluate(()=>{
            const a=[...document.querySelectorAll('.scope-work button,.scope-work input,.scope-lens')];
            return a.filter(b=>{
                const r=b.getBoundingClientRect();
                return r.width<25||r.x<-.3||r.y<-.3||r.right>innerWidth+.3||r.bottom>innerHeight+.3||
                    !b.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2));
            }).map(b=>b.dataset.scope||b.className||b.id);
        });
        assert.deepEqual(bad,[],'Clipped or hidden microscope control');
    };
    const drag=async(selector,a,b)=>{
        const r=await p.locator(selector).boundingBox();
        const pos=t=>[r.x+r.width*(a+(b-a)*t),r.y+r.height*.50];
        if(mobile){
            const touch=(type,pt)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:pt?[{x:pt[0],y:pt[1],id:7}]:[]});
            await touch('touchStart',pos(0));for(let i=1;i<=6;i++)await touch('touchMove',pos(i/6));await touch('touchEnd');
        }else{
            await p.mouse.move(...pos(0));await p.mouse.down();await p.mouse.move(...pos(1),{steps:7});await p.mouse.up();
        }
    };
    // Independent check on the original 25-degree nosepiece. Transform each
    // selected barrel shoulder to world coordinates and test its real axis.
    const socket=async i=>{
        const o=await p.evaluate(i=>{
            const s=game.scope,t=s.parts.turret.obj;
            t.updateMatrixWorld(true);
            const a=25*Math.PI/180,c=Math.cos(a),h=Math.sin(a);
            const [x,y,z]=[[1,0,0],[0,-c,-h],[-1,0,0]][i];
            const local=t.position.clone().set(x*.0207,-.027+c*.0207+.0207*y,.17855+h*.0207+.0207*z).multiplyScalar(1/.83);
            const dir=t.position.clone().set(x*h,h*(c+y),-c*c+z*h).applyQuaternion(t.quaternion);
            return {p:t.localToWorld(local).toArray(),dir:dir.toArray(),turn:s.angle};
        },i);
        const err=Math.hypot(o.p[0]-30.608,o.p[1]-74.11,o.p[2]-1.13955);
        assert.ok(err<.000015&&Math.hypot(o.dir[0],o.dir[1],o.dir[2]+1)<.0002,'Wrong barrel on axis '+JSON.stringify(o));
    };
    // Sample the composited framebuffer, including the optical shader. The
    // lower horizontal stroke of 二 must appear on the upper RIGHT in the lens.
    const field=async()=>p.evaluate(()=>{
        const {R,scope:s}=game;R.display(0);s.draw();
        const v=R.canvas,b=s.circle,w=v.width/innerWidth,h=v.height/innerHeight;
        const c=document.createElement('canvas');c.width=c.height=288;
        const g=c.getContext('2d');g.drawImage(v,b.x*w,b.y*h,b.width*w,b.height*h,0,0,288,288);
        const d=g.getImageData(0,0,288,288).data;
        const lum=(x,y)=>d[(288*y+x)*4+1];
        const spot=(x,y)=>{
            const a=Math.round(x*288),b=Math.round(y*288);
            let t=0;
            for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++)t+=lum(a+i,b+j);
            return Math.round(t/9);
        };
        let contrast=0,lit=0,warm=0,blue=0;
        for(let y=48;y<240;y++)for(let x=48;x<240;x++){
            const i=(288*y+x)*4;
            lit+=lum(x,y);
            contrast+=(lum(x,y)-lum(x+1,y))**2+(lum(x,y)-lum(x,y+1))**2;
            warm+=d[i]-d[i+2]>30;blue+=d[i+2]-d[i]>30;
        }
        return {mean:Math.round(lit/36864),edge:Math.round(contrast/36864),
            dark:spot(.756,.397),blank:spot(.756,.505),moved:spot(.576,.397),warm,blue};
    });
    try{
        await p.goto(url.href,{waitUntil:'domcontentloaded',timeout:90000});
        await p.waitForFunction(()=>window.ready||window.failed,null,{timeout:110000});
        assert.equal(await p.evaluate(()=>window.failed||null),null);
        await frames(3);const initial=await state();
        assert.equal(initial.loc,'scope');assert.equal(initial.parts.length,6);assert.ok(!initial.allocated);
        await shot('station');await enter();await verifyUI();await button('reset');await idle();await socket(1);
        const first=await field();console.log(name,'print',first);
        await shot('print');
        assert.ok(first.mean>78&&first.blank>first.dark+55,'Print orientation or black eyepiece');
        await drag('.scope-lens',.39,.57);await idle();
        const shifted=await state();const translated=await field();
        assert.ok(shifted.x>.28&&shifted.x<.37&&translated.moved+46<first.blank,'Slide and optical field must move in opposite directions');
        await button('reset');await idle();await drag('#scope-focus',.5,.985);await idle();
        const blurry=await field();const blurredState=await state();
        console.log(name,'blur',blurry,'focus',blurredState.focus);
        assert.ok(blurredState.focus>.162&&blurry.edge<first.edge*.69,'Focus control should defocus printed edges');
        await button('reset');await idle();
        if(mobile)await button('4');else await key('1');
        await idle();await socket(0);assert.ok(Math.abs((await state()).field-4.5)<.001);
        await button('cloth');await idle();await shot('cloth40');
        const broad=await state();assert.ok(Math.abs(broad.x+5.4)<.002);
        if(mobile)await button('40');else await key('3');
        await idle();await socket(2);await verifyUI();
        const cloth=await field();console.log(name,'cloth',cloth);
        assert.ok(cloth.warm>120&&cloth.blue>120&&cloth.edge>8,'Woven fibre detail missing');
        await shot('cloth400');
        const download=p.waitForEvent('download');
        if(mobile)await button('photo');else await key('k');
        const file=path.join(dir,name+'-saved.png');await (await download).saveAs(file);
        assert.ok(fs.statSync(file).size>16000,'Missing observation image');
        if(mobile){
            await p.setViewportSize({width:844,height:390});
            await frames(4);await verifyUI();await shot('landscape');
        }else{
            await key('ArrowUp');await idle();assert.ok((await state()).y>.005);
        }
        if(mobile)await button('exit');else await key('Escape');
        await frames(4);const restored=await state();
        assert.ok(!restored.on&&!restored.allocated&&!restored.panel&&!restored.off&&restored.hud!=='none');
        assert.ok(Math.abs(restored.fov-initial.fov)<.1&&Math.hypot(...restored.pos.map((v,i)=>v-initial.eye[i]))<.045);
        await enter();await idle();
        assert.equal((await state()).sample,1,'Microscope settings lost on return');
        await p.evaluate(()=>game.go('biology'));await frames(3);
        assert.ok(!(await state()).allocated&&!(await p.evaluate(()=>game.scope.aim())));
        await p.evaluate(()=>game.go('circuit'));await frames(3);
        assert.equal((await state()).selection,'circuit');
        assert.deepEqual(errors,[]);
        console.log('PASS',name,'offline · six subassemblies · three sockets · inversion and focus · weave · saved image · walk controls restored');
    }catch(err){
        console.error(errors.slice(0,5));console.error(await state().catch(()=>null));
        await shot('failed').catch(()=>{});throw err;
    }finally{await ctx.close();}
}
(async()=>{
    const browser=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan',
        '--ignore-gpu-blocklist','--disable-vulkan-surface','--enable-unsafe-webgpu','--disable-dev-shm-usage',
        '--disable-background-timer-throttling','--disable-renderer-backgrounding']});
    try{for(const mobile of e.MOBILE===undefined?[false,true]:[e.MOBILE==='1'])await run(browser,mobile);}
    finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
