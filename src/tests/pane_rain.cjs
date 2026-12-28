// Ubuntu DEV build. HTML=web/campus.html RENDER=tests/pane-rain Q=2 node src/tests/pane_rain.cjs
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url'),{chromium}=require('playwright');
const env=process.env,dir=env.RENDER||'tests/pane-rain';
const url=pathToFileURL(path.resolve(env.HTML||'web/campus.html'));
url.searchParams.set('go','class_window');url.searchParams.set('q',env.Q||'2');
fs.mkdirSync(dir,{recursive:true});
(async()=>{
    const browser=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan',
        '--ignore-gpu-blocklist','--disable-vulkan-surface','--disable-dev-shm-usage',
        '--disable-background-timer-throttling','--disable-renderer-backgrounding']});
    const p=await browser.newPage({offline:true,viewport:{width:+(env.W||1560),height:+(env.H||928)}});
    const errors=[];
    p.on('pageerror',e=>errors.push(e.stack));p.on('console',m=>{if(m.type()==='error')errors.push(m.text());});
    const frames=n=>p.evaluate(async n=>{while(n--)await new Promise(requestAnimationFrame);},n);
    const shot=async (name,angle=0)=>{
        const result=await p.evaluate(angle=>{
            const {R,sim,fx}=game,C=R.camera,wr=R.lens.windowRain;
            if(angle){
                C.position.set(...(angle===1?[-46.538,39.55,10.36]:[-46.516,38.971,10.48]));
                C.up.set(0,0,1);C.lookAt(-46.54,39.20,10.37);C.up.set(0,1,0);R.setFov(72);fx.update(1/60);
            }
            R.display(1/60,true);
            const jpg=R.canvas.toDataURL('image/jpeg',.98).split(',')[1];
            const {target,active,total}=wr;
            const w=target.width,h=target.height,arr=new Uint8Array(w*h*4);
            if(R.lens.u.showWindow.value)R.r.readRenderTargetPixels(target,0,0,w,h,arr);
            let weight=0,strong=0,centre=0,peak=0;
            for(let y=0;y<h;y++)for(let x=0;x<w;x++){
                const a=arr[(y*w+x)*4+3];
                weight+=a;
                if(a>85){strong++;if(Math.abs(x/w-.5)<.14&&Math.abs(y/h-.5)<.21)centre++;}
                peak=Math.max(a,peak);
            }
            const moving=active.map(m=>[m.p.center.x,m.p.center.y,m.field.drops.length,m.field.films.length,m.flux,m.field.stats().running]);
            const near=wr.pending.slice(0,4).map(p=>[p.sky,p.climate.open,p.distance]);
            return {jpg,total,weight,strong,centre,peak,moving,near,eye:C.position.toArray(),rain:R.weather?.rain??(R.mode==='rain'?9:0)};
        },angle);
        fs.writeFileSync(path.join(dir,name+'.jpg'),Buffer.from(result.jpg,'base64'));delete result.jpg;
        fs.writeFileSync(path.join(dir,name+'.json'),JSON.stringify(result,null,2));
        console.log(name,'instances',result.total,'visible px',result.strong,'centre',result.centre,'rain',result.rain,
            'first',JSON.stringify(result.moving[0]||result.near));
        return result;
    };
    try{
        await p.goto(url.href,{timeout:60000});
        await p.waitForFunction(()=>window.ready||window.failed,null,{timeout:95000});
        await p.evaluate(()=>{
            if(window.failed)throw Error(window.failed);
            const {sim:s,views}=game;
            s.warp({...views.find(v=>v.id==='class_window'),eye:[-46.48,38.742,10.20],
                target:[-46.368,39.20,10.236],mode:'walk',fov:78});
        });
        await frames(4);
        const dry=await shot('dry');
        await p.evaluate(()=>game.setPeriod('rain'));
        await frames(8);
        const wet=await shot('wet');
        await frames(9);const later=await shot('running');
        const ok=await p.evaluate(()=>game.windows.use());assert(ok,'Could not slide the sample sash');
        await p.waitForFunction(()=>!game.windows.moving.size,null,{timeout:20000});
        const open=await shot('open');
        assert(await p.evaluate(()=>game.windows.use()));
        await p.waitForFunction(()=>!game.windows.moving.size,null,{timeout:20000});
        await shot('macro',2);await shot('exterior',1);
        await p.evaluate(()=>game.setPeriod('day'));
        await frames(2);const tail=await shot('after-rain');
        assert.deepEqual(errors,[]);
        assert.equal(dry.weight,0);
        assert(wet.strong>18&&wet.centre>2,'Expected liquid on exposed classroom glass');
        assert(later.weight!==wet.weight,'Glass did not animate');
        assert(open.centre<Math.max(2,wet.centre*.1),'Droplets remained in the empty opening');
        assert(tail.strong>2,'Water vanished immediately after rain');
        console.log('PASS · closed / running / open / macro / outside / residual');
    }finally{
        if(errors.length)console.error(errors.slice(0,3));
        await browser.close();
    }
})().catch(e=>{console.error(e);process.exitCode=1;});

