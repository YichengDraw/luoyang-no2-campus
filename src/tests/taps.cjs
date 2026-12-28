/* Offline DEV=1 client integration test for Ubuntu. Run with
 * HTML=web/campus.html RENDER=tests/taps node src/tests/taps.cjs
 * Optional Q=0 for low or Q=2 for high graphics quality. */
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),{chromium}=require('playwright');
const env=process.env,dir=env.RENDER||'tests/taps',q=+(env.Q||1);
const file=pathToFileURL(path.resolve(env.HTML||'web/campus.html'));
file.searchParams.set('go','dorm_wash');file.searchParams.set('mode','day');file.searchParams.set('q',String(q));
fs.mkdirSync(dir,{recursive:true});
(async()=>{
    const browser=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan',
        '--ignore-gpu-blocklist','--disable-vulkan-surface','--enable-unsafe-webgpu','--disable-dev-shm-usage',
        '--disable-background-timer-throttling','--disable-renderer-backgrounding']});
    try{
        const page=await browser.newPage({offline:true,viewport:{width:1420,height:900}}),errors=[];
        page.on('console',m=>{if(m.type()==='error'){console.error(m.text().slice(0,1000));errors.push(m.text().slice(0,180));}});
        page.on('pageerror',e=>{console.error(e.stack);errors.push(e.message);});
        page.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url());});
        await page.goto(file.href,{timeout:60000});
        await page.waitForFunction(()=>window.ready||window.failed,null,{timeout:90000});
        const result=await page.evaluate(async()=>{
            if(window.failed)throw Error(window.failed);
            const {sim:s,R,sound,fx,command}=game;
            const pair=s.taps.units.filter(v=>v.a.area.includes('六人间'));
            if(pair.length!==2)throw Error('Expected two residence taps');
            if(!sound.enabled)await sound.enable();
            const [left,right]=pair;
            const state={Q:R.grade,prompts:[],shots:{},changes:{}},cam=R.camera;
            const tick=count=>{
                while(count--){s.frame(1/60);s.taps.update(1/60);fx.update(1/60);}
            };
            const aim=a=>{
                const dx=a.p[0]-s.eye.x,dy=a.p[1]-s.eye.y,dz=a.p[2]-s.eye.z;
                s.yaw=Math.atan2(-dx,dy);s.pitch=Math.atan2(dz,Math.hypot(dx,dy));
                tick(2);
                state.prompts.push(s.prompt());
                if(s.choose()!==a)throw Error('Aim intercepted by '+s.selection?.kind+' at '+s.eye.toArray());
            };
            const {p:u}=left.a,{p:v}=right.a;
            const x=u[0]+1.24,y=(u[1]+v[1])/2;
            s.at(s.eye.clone().set(x,y,1.83));tick(3);state.standing=!s.flying;
            const canvas=document.createElement('canvas'),src=R.canvas;
            const ctx=canvas.getContext('2d',{willReadFrequently:true});
            const shot=(name,single=false)=>{
                cam.position.set(x-(single?.11:0),single?u[1]-.155:y,1.786);
                cam.up.set(0,0,1);
                cam.lookAt(u[0]+.13,single?u[1]:y,u[2]-.151);
                R.setFov(single?32:76);cam.updateMatrixWorld(true);R.display(0);
                if(canvas.width!==src.width||canvas.height!==src.height){canvas.width=src.width;canvas.height=src.height;}
                ctx.drawImage(src,0,0);
                if(name)state.shots[name]=canvas.toDataURL('image/jpeg',.97);
                return ctx.getImageData(0,0,canvas.width,canvas.height).data;
            };
            const changed=(a,b)=>{
                let count=0;for(let j=0;j<a.length;j+=4) {
                    const d=Math.max(Math.abs(a[j]-b[j]),Math.abs(a[j+1]-b[j+1]),Math.abs(a[j+2]-b[j+2]));
                    if(d>5)count++;
                }return count;
            };
            aim(left.a);
            const before=shot('closed',true);
            command('use');tick(4);
            state.half=left.flow.lever;
            state.earlyWet=left.flow.film;
            tick(39);state.oneOpen=left.a.on&&!right.a.on;
            const run=shot('tap',true);
            left.shape.mesh.visible=false;
            const dry=shot(null,true);
            state.changes.jet=changed(run,dry);state.changes.lever=changed(before,dry);
            left.shape.mesh.visible=true;
            state.openAngle=left.a.obj.rotation.x;
            state.volume=left.flow.film;
            if(!left.audio)throw Error('No live audio (Web Audio '+sound.ctx?.state+')');
            const analyser=sound.ctx.createAnalyser();analyser.fftSize=4096;
            left.audio.pan.connect(analyser);
            aim(right.a);command('use');tick(47);
            state.both=left.a.on&&right.a.on;
            shot('together');
            await new Promise(resolve=>setTimeout(resolve,185));
            const signal=new Float32Array(analyser.fftSize);analyser.getFloatTimeDomainData(signal);
            state.rms=Math.sqrt(signal.reduce((x,y)=>x+y*y,0)/signal.length);
            aim(left.a);command('use');tick(11);
            state.closing={handle:left.a.obj.rotation.x,wet:left.flow.water.at(-1),right:right.flow.water.at(-1)};
            tick(14);shot('residual',true);tick(33);
            state.lastDrops=left.flow.plops;
            aim(right.a);command('use');tick(163);
            state.finished=pair.every(v=>!v.a.on&&!v.shape.mesh.visible&&!v.flow.active&&!v.audio);
            state.rightDrops=right.flow.plops;
            const close=shot('after',true);state.changes.rest=changed(before,close);
            s.at(s.eye.clone().set(x+1.89,y,1.83));tick(3);
            state.outOfReach=s.choose()?.kind!=='tap';
            return state;
        });
        for(const [name,img] of Object.entries(result.shots)){
            fs.writeFileSync(path.join(dir,name+'.jpg'),Buffer.from(img.split(',')[1],'base64'));
        }
        delete result.shots;
        fs.writeFileSync(path.join(dir,'taps.json'),JSON.stringify(result,null,2));
        console.log(JSON.stringify(result));assert.deepEqual(errors,[]);
        assert.deepEqual(result.prompts,['打开水龙头','打开水龙头','关闭水龙头','关闭水龙头']);
        assert(result.standing&&result.oneOpen&&result.both&&result.outOfReach);
        assert(result.half>0&&result.half<1&&!result.earlyWet&&result.openAngle<-.38);
        assert(result.volume>10&&result.changes.jet>20&&result.changes.lever>10);
        assert(result.rms>.00008);
        assert(!result.closing.handle&&result.closing.wet>.3&&result.closing.right>.99);
        assert(result.finished&&result.lastDrops===2&&result.rightDrops===2);
        console.log('PASS Q='+q+' · two aim targets · lever lift · visible flow · near-field audio · residuals · shutoff');
    }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
