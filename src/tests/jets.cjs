// Run with HTML=web/dev.html RENDER=tests/fountain node src/tests/jets.cjs
const {pathToFileURL}=require('node:url'),fs=require('node:fs'),path=require('node:path');
const env=process.env;
const out=env.RENDER||'tests/fountain';
async function run(){
    const {chromium}=require('playwright');
    fs.mkdirSync(out,{recursive:true});
    const browser=await chromium.launch({headless:true,args:['--enable-gpu','--enable-features=Vulkan','--use-angle=vulkan','--ignore-gpu-blocklist','--disable-vulkan-surface','--disable-dev-shm-usage','--disable-background-timer-throttling','--disable-renderer-backgrounding']});
    const page=await browser.newPage({viewport:{width:+(env.W||1280),height:+(env.H||768)},offline:true});
    const errors=[];
    page.on('pageerror',e=>errors.push(e.stack));
    page.on('console',m=>{if(m.type()==='error')errors.push(m.text())});
    try{
        await page.goto(pathToFileURL(path.resolve(env.HTML||'web/dev.html')).href+'?go=spring&q='+(env.Q||2));
        await page.waitForFunction(()=>window.ready||window.failed,null,{timeout:75000});
        if(await page.evaluate(()=>window.failed))throw Error('Boot failed');
        const snapshots=await page.evaluate(async({mode,camera,shots})=>{
            const {R,sim,fx}=game;
            if(R.mode!==mode)game.setPeriod(mode);
            await game.go('spring');
            const {jet}=fx,f=jet.flow,nozzles=sim.byType.jet;
            const assert=(pass,label)=>{if(!pass)throw Error(label)};
            assert(nozzles.length===9&&nozzles.filter(a=>a.height===1.35).length===1,'nozzles');
            const center=nozzles.find(a=>a.height===1.35);
            const trials=[30,60,144].map(fps=>{
                const pump=new f.constructor(nozzles);
                const log=[];
                for(const [open,seconds] of [[true,1],[false,.5],[true,.5],[false,2],[true,2]]){
                    for(let i=0;i<fps*seconds;i++)pump.update(1/fps,open);
                    log.push([pump.tick,pump.pressure,pump.impact,pump.active]);
                }
                return JSON.stringify(log);
            });
            assert(new Set(trials).size===1,'frame rate changed flow');
            if(camera){R.camera.position.set(...camera[0]);R.camera.lookAt(...camera[1]);R.setFov(camera[2]||65);}
            // Advance all trials to the same phase without resetting the live pump.
            const align=Math.ceil((f.time-5)/128)*128+5-f.time;
            fx.update(align);R.time=5;R.display(.016,true);
            const records=[];
            let prev=0;
            const record=(label,t)=>{
                const lag=t-prev;
                if(lag>0)for(let i=0,n=Math.round(lag*120);i<n;i++)fx.update(lag/n);
                prev=t;
                const state={label,t,pump:+fx.press.value.toFixed(3),visible:jet.visible,impact:+jet.impact.toFixed(4),perNozzle:Array.from(jet.impacts,x=>+x.toFixed(3))};
                if(shots){
                    R.display(lag,true);
                    state.jpeg=R.canvas.toDataURL('image/jpeg',.97).split(',')[1];
                }
                records.push(state);
            };
            record('steady',0);
            assert(sim.fountain&&Math.abs(jet.impact-1)<.0001,'steady state');
            sim.use(center);assert(!sim.fountain,'off action');
            record('stop008',.08);
            record('stop024',.24);
            assert(!fx.press.value&&jet.visible&&f.speedAt(.34)===1&&f.speedAt(.045)===0,'detached spray');
            record('stop048',.48);
            assert(f.speedAt(.58)===1&&jet.impact>.95,'old packets retained');
            record('stop083',.83);
            assert(jet.impacts[nozzles.indexOf(center)]>jet.impacts[0],'taller jet arrives later');
            record('stop104',1.04);
            record('empty',2);
            assert(!jet.visible&&jet.impact===0,'pool settled');
            sim.use(nozzles[0]);assert(sim.fountain,'on action');
            record('start012',2.12);
            assert(jet.visible&&f.speedAt(.28)===0&&jet.impact<.005,'restart starts at nozzle');
            record('start025',2.25);
            record('start047',2.47);
            record('start075',2.75);
            record('full',4);
            assert(fx.press.value===1&&Math.abs(jet.impact-1)<.0001,'fully recovered');
            return records;
        },{mode:env.MODE||'day',camera:env.CAM?JSON.parse(env.CAM):null,shots:env.SHOTS!=='0'});
        for(const [i,state] of snapshots.entries()){
            if(state.jpeg)fs.writeFileSync(path.join(out,String(i).padStart(2,'0')+'-'+state.label+'.jpg'),Buffer.from(state.jpeg,'base64'));
            delete state.jpeg;
        }
        fs.writeFileSync(path.join(out,'states.json'),JSON.stringify(snapshots,null,2));
        if(errors.length)throw Error(errors.slice(0,2).join('\n').slice(0,3800));
        console.log('Jet switch cycle OK, 30/60/144 Hz match',snapshots.map(s=>s.label+'='+s.pump+'/'+s.impact).join(' '));
    }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
