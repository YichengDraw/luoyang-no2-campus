// Ubuntu DEV build. HTML=web/campus.html RENDER=tests/pane-rain Q=2 node src/tests/pane_audit.cjs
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
        await p.evaluate(()=>game.setPeriod('rain'));
        await frames(5);
        const run=await p.evaluate(()=>{
            const {R,fx}=game,C=R.camera,wr=R.lens.windowRain,W=R.weather;
            const frame=(name,grade,bearing,steps,rate)=>{
                if(rate!==null)W.setRate(rate);
                W.setWind(grade,bearing,0);
                for(let i=0;i<steps;i++){R.time+=1/60;wr.prepare();}
                fx.update(1/60);R.display(1/60,true);
                const shot=R.canvas.toDataURL('image/jpeg',.96).split(',')[1];
                const a=wr.active.map(({p,field,flux})=>{
                    const {aspect,eave,into,dropInto,side,open}=p.climate;
                    const st=field.stats();
                    return {distance:p.distance,flux,aspect,eave,into,dropInto,side,open,
                        mean_um:field.coat.total*1000/(field.w*field.h),max_um:field.coat.peak*1000,
                        droplets:st.count,running:st.running,joins:st.joins,water:st.liquid+st.glaze+st.film,error:st.error};
                });
                const {target,total}=wr,w=target.width,h=target.height;
                const arr=new Uint8Array(4*w*h);
                let water=0;
                if(R.lens.u.showWindow.value){
                    R.r.readRenderTargetPixels(target,0,0,w,h,arr);
                    for(let i=3;i<arr.length;i+=4)water+=arr[i];
                }
                return {shot,name,grade,bearing,steps,rate,panes:a,drawn:total,alpha:water/(255*w*h)};
            };
            C.position.set(22.29,20.37,11.973);
            C.up.set(0,0,1);C.lookAt(22.29,19.94,11.973);C.up.set(0,1,0);
            R.setFov(68);fx.update(1/60);R.display(1/60,true);
            const q=wr.active.slice().sort((a,b)=>a.p.distance-b.p.distance)[0];
            if(!q)throw Error('No exposed glass');
            const phi=Math.round(Math.atan2(q.p.n.x,q.p.n.y)*180/Math.PI+151.7);
            W.set('storm');
            const rows=[frame('calm',0,phi,80,68),frame('windward',7,phi,205,null)];
            const timing=[];
            for(let i=0;i<160;i++){
                const t=performance.now();
                R.time+=1/60;wr.prepare();wr.encode();
                timing.push(performance.now()-t);
            }
            timing.sort((a,b)=>a-b);
            rows.push(frame('reversing',7,phi+180,2,null),frame('lee',7,phi+180,160,null),
                frame('wind-shear',8,phi-42,125,null),frame('downpour',12,phi,120,120),frame('residual',2,phi,5,0));
            return {rows,cpu50:timing[80],cpu95:timing[152],quality:R.grade,res:[R.main.width,R.main.height],
                wetRes:[wr.target.width,wr.target.height]};
        });
        for(const row of run.rows){
            fs.writeFileSync(path.join(dir,row.name+'.jpg'),Buffer.from(row.shot,'base64'));delete row.shot;
            const q=row.panes[row.panes.length-1];
            console.log(row.name,row.drawn,'mask',row.alpha.toFixed(4),q?.aspect,q?.eave,
                'wind',q?.into.toFixed(2),'rain',q?.flux.toFixed(2),'film um',q?.mean_um.toFixed(2));
        }
        fs.writeFileSync(path.join(dir,'glass.json'),JSON.stringify(run,null,2));
        console.log('Grade',run.quality,'p50/p95 CPU ms',run.cpu50,run.cpu95,'resolution',run.res,run.wetRes);
        assert.deepEqual(errors,[]);
        for(const row of run.rows){
            assert(row.drawn>0&&row.alpha>0,row.name);
            for(const q of row.panes)assert(Math.abs(q.error)<1e-6);
        }
        const a=run.rows[1].panes.at(-1),b=run.rows[3].panes.at(-1),t=run.rows.at(-1).panes.at(-1);
        assert(a.flux>b.flux&&a.joins>0&&a.mean_um>0);
        assert(a.aspect==='迎风'&&b.aspect==='背风');
        assert(run.rows[5].alpha>.2,'Wet layer missing in downpour');
        assert(t.water>0&&t.flux===0);
        console.log('PASS · storm, shear, reversal, film flow, mass, residual');
    }finally{
        if(errors.length)console.error(errors.slice(0,3));
        await browser.close();
    }
})().catch(e=>{console.error(e);process.exitCode=1;});
