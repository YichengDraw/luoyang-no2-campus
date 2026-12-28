// Run against a DEV=1 offline build on Ubuntu. Q=0 also exercises the path
// without a planar reflection target. The same physics advances at 90 Hz.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),{chromium}=require('playwright');
const env=process.env,dir=env.RENDER||'tests/splash',q=+(env.Q||1);
const file=pathToFileURL(path.resolve(env.HTML||'web/campus.html'));
file.searchParams.set('go','axis');file.searchParams.set('mode','rain');file.searchParams.set('q',String(q));
fs.mkdirSync(dir,{recursive:true});
(async()=>{
    const browser=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan',
        '--ignore-gpu-blocklist','--disable-vulkan-surface','--enable-unsafe-webgpu','--disable-dev-shm-usage',
        '--disable-background-timer-throttling','--disable-renderer-backgrounding']});
    try{
        const context=await browser.newContext({offline:true,viewport:{width:1280,height:800}});
        const p=await context.newPage(),errors=[];
        p.on('console',m=>{if(m.type()==='error'){console.error(m.text().slice(0,3600));errors.push(m.text().slice(0,240));}});
        p.on('pageerror',e=>{console.error(e.stack);errors.push(e.message);});
        p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url());});
        await p.goto(file.href,{timeout:60000});
        await p.waitForFunction(()=>window.ready||window.failed,null,{timeout:80000});
        const result=await p.evaluate(()=>{
            if(window.failed)throw Error(window.failed);
            const {sim:s,R,splash:f,fx}=game;
            if(!f)throw Error('Expose splash on window.game in the DEV build');
            const result={patched:f.patched.length,mask:{},shots:{},visual:{},counts:{},quality:R.grade};
            const tick=(dt=1/60)=>{s.frame(dt);f.update(dt);fx.update(dt);};
            const wait=n=>{while(n--)tick();};
            const go=id=>{s.warp(id);wait(9);};
            const round=n=>Math.round(n*1000)/1000;
            const sample=(tag,x,y)=>{
                const floor=s.floorAt(x,y,1.18,1.58),height=floor?.z??0;
                const face=f.ground.at(x,y),wet=f.waterAt(x,y,height);
                result.mask[tag]={wet:!!wet,surface:face?.wet,z:face?.z,floor:round(height),sky:round(R.probe(x,y,.25))};
            };
            const capture=(key,e,age)=>{
                const horizon=key==='bike'?1.68:1;
                const c=R.camera;
                c.position.set(e.x+.27*horizon,e.y-.829*horizon,e.z+.466*horizon);
                if(key==='bike')c.position.set(e.x+1.395,e.y+.574,e.z+.457);
                c.lookAt(e.x,e.y,e.z+.054);R.setFov(key==='bike'?73:67);c.updateMatrixWorld(true);
                R.display(0,true);
                const src=R.r.domElement;
                const canvas=document.createElement('canvas');canvas.width=src.width;canvas.height=src.height;
                const ctx=canvas.getContext('2d',{willReadFrequently:true});
                const pixels=()=>{
                    ctx.drawImage(src,0,0);return ctx.getImageData(0,0,src.width,src.height).data;
                };
                const diff=(a,b)=>{
                    let n=0,peak=0;
                    for(let i=0;i<a.length;i+=4){
                        const delta=Math.max(Math.abs(a[i]-b[i]),Math.abs(a[i+1]-b[i+1]),Math.abs(a[i+2]-b[i+2]));
                        if(delta>4)n++;peak=Math.max(peak,delta);
                    }
                    return {n,peak};
                };
                const all=pixels();
                result.shots[key]=canvas.toDataURL('image/jpeg',.964);
                const count=f.flow.touchCount.value,was=f.points.visible;
                f.points.visible=false;R.display(0);const waves=pixels();
                f.flow.touchCount.value=0;R.display(0);const original=pixels();
                result.shots[key+'-before']=canvas.toDataURL('image/jpeg',.954);
                f.flow.touchCount.value=count;f.points.visible=was;
                result.visual[key]={speed:round(e.speed),energy:round(e.energy),material:e.material,
                    age:round(age),radius:round(e.radius),drops:f.points.geometry.drawRange.count,
                    beads:diff(all,waves),wave:diff(waves,original)};
                R.setFov(s.nativeFov);
            };
            const first=(kind,n,predicate=()=>true)=>{
                for(let i=0;i<n;i++){
                    tick();
                    const e=f.events.find(e=>e.kind===kind&&predicate(e));
                    if(e)return e;
                }
            };
            const drop=(id,tag)=>{
                go(id);
                const a=s.actionAt('basketball'),p=a.center.clone(),before=f.counts.ball;
                a.body.setTranslation(p.clone().setZ(p.z+1.14),true);
                a.body.setLinvel({x:.114,y:.16,z:-1.76},true);
                const e=first('ball',58);
                result.counts[tag]=f.counts.ball-before;
                if(e){
                    const start=e.radius;
                    wait(6);result.expansion=[round(start),round(e.radius)];
                    capture(tag,e,s.time-e.birth);
                }
                s.resetProp(a);
            };
            go('axis');
            for(const [k,x,y] of [
                ['axis',2.5,20.2],['bike',6.52,14.40],['court',100.88,96.54],['grass',7,35],
                ['pitch',126.73,238.82],['fountain',0,12.76],['gym',46.1,233.3],
                ['bridge',0,32],['canopy',-.97,.6],['hall',-43,36.62]
            ])sample(k,x,y);
            result.mask.desk={wet:!!f.waterAt(-43.0,36.62,9.34)};
            result.mask.cup={wet:!!f.waterAt(44.32,26.9,5.39)};
            const n=f.counts.step;
            s.keys.KeyW=true;
            const step=first('step',64);
            if(step){wait(5);capture('step',step,s.time-step.birth);}
            wait(28);result.counts.walk=f.counts.step-n;
            s.quietInput();
            go('football');const grass=f.counts.step;
            s.keys.KeyW=true;wait(42);s.quietInput();result.counts.pitch=f.counts.step-grass;
            drop('basket','basket');
            drop('hoops','indoor');
            go('bike');
            const cycle=s.actionAt('bicycle');
            s.mount(cycle);s.keys.KeyW=true;s.keys.ShiftLeft=true;
            const wheel=first('wheel',114,e=>e.speed>2.3);
            if(wheel){
                const pair=f.events.filter(e=>e.kind==='wheel'&&Math.abs(e.birth-wheel.birth)<.000001);
                if(pair.length===2)result.axle=round(Math.hypot(pair[0].x-pair[1].x,pair[0].y-pair[1].y));
                wait(4);capture('bike',wheel,s.time-wheel.birth);
            }
            result.counts.wheels=f.counts.wheel;
            s.quietInput();s.dismount(true);
            game.setPeriod('day');tick();
            result.dry={count:f.events.length,visible:!!f.points?.visible,mask:!!f.waterAt(2.5,20.2,0)};
            game.setPeriod('rain');go('axis');wait(66);
            result.expired={count:f.events.length,visible:!!f.points?.visible};
            return result;
        });
        for(const [name,img] of Object.entries(result.shots)){
            fs.writeFileSync(path.join(dir,name+'.jpg'),Buffer.from(img.split(',')[1],'base64'));
        }
        delete result.shots;
        fs.writeFileSync(path.join(dir,'splash.json'),JSON.stringify(result,null,2));
        console.log(JSON.stringify(result));
        assert.deepEqual(errors,[]);assert.ok(result.patched>=2);
        for(const [name,r] of Object.entries(result.mask))
            assert.equal(r.wet,['axis','bike','court'].includes(name),'Unexpected mask '+name);
        assert.ok(result.counts.walk>0&&result.counts.wheels>=2);
        assert.equal(result.counts.basket,1);assert.equal(result.counts.pitch,0);assert.equal(result.counts.indoor,0);
        assert.equal(result.axle,1.086);assert.ok(result.expansion[1]>result.expansion[0]);
        assert.deepEqual(result.dry,{count:0,visible:false,mask:false});
        assert.deepEqual(result.expired,{count:0,visible:false});
        for(const k of ['step','bike','basket']){
            const v=result.visual[k];
            assert.ok(v&&v.drops>0&&v.beads.n>3&&v.wave.n>16,'Missing visible effect: '+k);
        }
        console.log('PASS Q='+q+' · wet mask · footfalls · both wheels · basketball bounce · indoor and dry suppression · visible waves and spray');
    }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});

